#!/usr/bin/env python3
"""Search and read the official Fabric documentation and blog from the command line.

The page list is never stored in the skill: every search reads the live sitemap at
https://docs.fabricmc.net/sitemap.xml (cached locally for a few hours, see --refresh).

Subcommands:
  versions                     List documentation versions (version dropdown of /develop/).
  search WORDS... [--version V] Find /develop/ pages whose path matches the words.
  fetch PATH_OR_URL [--version V] [--outline | --section WORDS] [--max N]
                               Print the readable text of one docs page, only its
                               headings, or only the section whose heading matches WORDS.
  blog [--limit N]             List recent posts from https://fabricmc.net/blog/.
  post URL [--max N]           Print the readable text of one blog post.

Standard library only. Works on Windows, macOS and Linux.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

DOCS = "https://docs.fabricmc.net"
SITEMAP = f"{DOCS}/sitemap.xml"
BLOG = "https://fabricmc.net/blog/"
USER_AGENT = "fabric-docs-helper/1.0"
CACHE_DIR = Path(tempfile.gettempdir()) / "fabric-docs-cache"
CACHE_TTL_SECONDS = 6 * 3600
LOCALE_PREFIX = re.compile(r"^/[a-z]{2}_[a-z]{2}/")


def http_get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", errors="replace")


def http_status(url: str) -> int:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as err:
        return err.code


def cached_get(url: str, name: str, refresh: bool) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / name
    if not refresh and path.exists() and time.time() - path.stat().st_mtime < CACHE_TTL_SECONDS:
        return path.read_text(encoding="utf-8")
    text = http_get(url)
    path.write_text(text, encoding="utf-8")
    return text


def html_to_text(page: str) -> str:
    main = re.search(r"<main.*?</main>", page, re.S)
    page = main.group(0) if main else page
    # Drop the version dropdown that precedes the page heading.
    heading = re.search(r"<h1", page)
    page = page[heading.start():] if heading else page
    page = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", page, flags=re.S)
    # Line-number gutters of code blocks.
    page = re.sub(r'<div class="line-numbers-wrapper".*?</div>', "", page, flags=re.S)
    # Language labels and copy buttons of code blocks.
    page = re.sub(r'<span class="lang">.*?</span>|<button[^>]*>.*?</button>', "", page, flags=re.S)
    page = re.sub(r"<br\s*/?>|</(p|div|li|h\d|pre|tr|summary)>", "\n", page)
    page = re.sub(r"<h(\d)[^>]*>", lambda m: "\n" + "#" * int(m.group(1)) + " ", page)
    page = re.sub(r"<[^>]+>", "", page)
    page = html.unescape(page).replace("​", "")
    return re.sub(r"\n\s*\n+", "\n", page).strip()


def parse_version(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", text.split("-")[0])[:3])


def release_line(version: tuple[int, ...]) -> tuple[int, ...]:
    """Versions that share one docs version: 26.1 and 26.1.2, but not 1.21.4 and 1.21.5."""
    return version[:3] if version[:1] == (1,) else version[:2]


def docs_versions(refresh: bool) -> tuple[list[str], str | None]:
    """Return (versioned docs prefixes, label of the latest unversioned docs)."""
    page = cached_get(f"{DOCS}/develop/", "develop-index.html", refresh)
    versions = sorted(set(re.findall(r'href="/(\d+(?:\.\d+)+)/develop/"', page)), key=parse_version)
    latest = None
    try:
        porting = cached_get(f"{DOCS}/develop/porting/", "porting-index.html", refresh)
        match = re.search(r"Porting to (\d+(?:\.\d+)+)", porting)
        latest = match.group(1) if match else None
    except urllib.error.URLError:
        pass
    return versions, latest


def pick_docs_prefix(project_version: str, refresh: bool) -> tuple[str, str]:
    """Map a Minecraft version to a docs path prefix ('' means latest docs)."""
    versions, latest = docs_versions(refresh)
    want = parse_version(project_version)
    if not want:
        return "", f"could not parse '{project_version}', using latest docs"
    if latest and release_line(parse_version(latest)) == release_line(want):
        return "", f"latest docs ({latest}) match {project_version}"
    same_line = [v for v in versions if release_line(parse_version(v)) == release_line(want)]
    if same_line:
        return f"/{same_line[-1]}", f"docs {same_line[-1]} cover the {project_version} line"
    older = [v for v in versions if parse_version(v) <= want]
    newer = [v for v in versions if parse_version(v) > want]
    if latest and want > parse_version(latest):
        return "", f"{project_version} is newer than the latest docs ({latest}); check the blog too"
    if not newer and latest:
        return "", f"no versioned docs above {project_version}; using latest docs ({latest})"
    if older:
        note = f"closest older docs {older[-1]}"
        if newer:
            note += f"; next newer docs /{newer[0]}/develop/ may also apply"
        return f"/{older[-1]}", note
    return f"/{versions[0]}" if versions else "", "project is older than all versioned docs"


def sitemap_paths(refresh: bool) -> list[str]:
    xml = cached_get(SITEMAP, "sitemap.xml", refresh)
    paths = set()
    for loc in re.findall(r"<loc>([^<]+)</loc>", xml):
        path = loc.replace(DOCS, "")
        if path.startswith("/develop") and not LOCALE_PREFIX.match(path):
            paths.add(path)
    return sorted(paths)


def cmd_versions(args: argparse.Namespace) -> None:
    versions, latest = docs_versions(args.refresh)
    print(f"latest (unversioned {DOCS}/develop/): {latest or 'unknown'}")
    for version in reversed(versions):
        print(f"{version:>10}  {DOCS}/{version}/develop/")


def cmd_search(args: argparse.Namespace) -> None:
    words = [w.lower() for w in args.words]
    scored = []
    for path in sitemap_paths(args.refresh):
        hay = path.lower().replace("-", " ").replace("/", " ")
        score = sum(hay.count(word) for word in words)
        if score:
            scored.append((score, path))
    scored.sort(key=lambda item: (-item[0], item[1]))
    prefix, note = ("", "")
    if args.version:
        prefix, note = pick_docs_prefix(args.version, args.refresh)
        print(f"# version {args.version}: {note}")
    if not scored:
        print("No matching pages. Try other words, or list everything with: search develop")
        return
    for _, path in scored[: args.limit]:
        url = f"{DOCS}{prefix}{path}"
        status = f"  [{http_status(url)}]" if args.check else ""
        print(url + status)


def resolve_url(target: str, version: str | None, refresh: bool) -> str:
    if target.startswith("http"):
        return target
    path = "/" + target.lstrip("/")
    if not path.startswith("/develop") and not re.match(r"^/\d", path):
        path = "/develop" + path
    if version:
        prefix, note = pick_docs_prefix(version, refresh)
        print(f"# version {version}: {note}", file=sys.stderr)
        path = prefix + path
    return DOCS + path


def cmd_fetch(args: argparse.Namespace) -> None:
    url = resolve_url(args.target, args.version, args.refresh)
    try:
        page = http_get(url)
    except urllib.error.HTTPError as err:
        sys.exit(f"{url}: HTTP {err.code}. The page may not exist for this docs version; "
                 "try without --version or search again.")
    text = html_to_text(page)
    print(f"# {url}\n")
    if args.outline:
        print("\n".join(line for line in text.splitlines() if line.startswith("#")))
        return
    if args.section:
        text = extract_section(text, " ".join(args.section))
    print(text[: args.max])


def extract_section(text: str, words: str) -> str:
    """Return the first section whose heading contains all words, up to the next heading of its level."""
    lines = text.splitlines()
    wanted = words.lower().split()

    def level(line: str) -> int:
        return len(line) - len(line.lstrip("#"))

    for start, line in enumerate(lines):
        if level(line) and all(word in line.lower() for word in wanted):
            end = next((i for i in range(start + 1, len(lines)) if 0 < level(lines[i]) <= level(line)), len(lines))
            return "\n".join(lines[start:end])
    return f"No heading matches '{words}'. Use --outline to list the headings."


def cmd_blog(args: argparse.Namespace) -> None:
    page = http_get(BLOG)
    posts = re.findall(r'class="post-link" href="([^"]+)">\s*(.*?)\s*</a>', page, re.S)
    for href, title in posts[: args.limit]:
        date = "/".join(href.strip("/").split("/")[:3])
        print(f"{date}  {html.unescape(title)}  https://fabricmc.net{href}")


def cmd_post(args: argparse.Namespace) -> None:
    page = http_get(args.url)
    body = re.search(r'<article.*?</article>', page, re.S)
    print(html_to_text(body.group(0) if body else page)[: args.max])


def main() -> None:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure:
        reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", action="store_true", help="ignore the local cache")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("versions").set_defaults(func=cmd_versions)

    search = sub.add_parser("search")
    search.add_argument("words", nargs="+")
    search.add_argument("--version", help="project Minecraft version, maps results to versioned docs")
    search.add_argument("--limit", type=int, default=15)
    search.add_argument("--check", action="store_true", help="HEAD each URL and show its status")
    search.set_defaults(func=cmd_search)

    fetch = sub.add_parser("fetch")
    fetch.add_argument("target", help="URL, /develop/... path, or a path like data-generation/setup")
    fetch.add_argument("--version")
    fetch.add_argument("--max", type=int, default=20000)
    fetch.add_argument("--outline", action="store_true", help="print only the headings")
    fetch.add_argument("--section", nargs="+", help="print only the section whose heading contains these words")
    fetch.set_defaults(func=cmd_fetch)

    blog = sub.add_parser("blog")
    blog.add_argument("--limit", type=int, default=10)
    blog.set_defaults(func=cmd_blog)

    post = sub.add_parser("post")
    post.add_argument("url")
    post.add_argument("--max", type=int, default=20000)
    post.set_defaults(func=cmd_post)

    args = parser.parse_args()
    try:
        args.func(args)
    except urllib.error.URLError as err:
        sys.exit(f"Network error: {err}. Continue from local sources and say the docs were unavailable.")


if __name__ == "__main__":
    main()
