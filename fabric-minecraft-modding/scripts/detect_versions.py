#!/usr/bin/env python3
"""Detect the Minecraft version and toolchain of a Fabric mod project, then pick the rule set.

Usage: python detect_versions.py [PROJECT_DIR]

Reads gradle.properties, gradle/libs.versions.toml, settings/build scripts (root and one
level of subprojects) and fabric.mod.json files. It never runs Gradle and never edits files.

The last lines print the decision:
  REGIME: pre-26.1     -> references/pre-26.1.md (obfuscated game, Yarn or Mojang mappings)
  REGIME: 26.1+        -> references/26.1-and-newer.md (unobfuscated game, no mappings)
  REGIME: UNRESOLVED   -> resolve the version as described in SKILL.md before writing code
Exit code: 0 when resolved, 2 when unresolved or the signals conflict.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROPERTY_KEYS = {
    "minecraft": ["minecraft_version", "mc_version", "minecraftVersion", "minecraft"],
    "loader": ["loader_version", "fabric_loader_version", "loaderVersion", "fabric-loader", "loader"],
    "fabric_api": ["fabric_version", "fabric_api_version", "fabricVersion", "fabric_api", "fabric-api"],
    "loom": ["loom_version", "loomVersion", "loom", "fabric-loom"],
    "yarn": ["yarn_mappings", "yarn_version", "yarnMappings"],
    "parchment": ["parchment_version", "parchment_mappings", "parchmentVersion"],
    "java": ["java_version", "javaVersion"],
}
BUILD_FILES = ["build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts"]
SKIP_DIRS = {".git", ".gradle", "build", "run", "out", ".idea", "node_modules"}


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def parse_properties(text: str) -> dict[str, str]:
    props = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "!")):
            continue
        match = re.match(r"([^=:\s]+)\s*[=:]\s*(.*)", line)
        if match:
            props[match.group(1)] = match.group(2).strip()
    return props


def parse_toml_versions(text: str) -> dict[str, str]:
    """Very small reader for the [versions] table and inline library versions."""
    values, section = {}, ""
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if line.startswith("["):
            section = line.strip("[]").strip()
            continue
        match = re.match(r'([\w.-]+)\s*=\s*"([^"]+)"', line)
        if match and section == "versions":
            values[match.group(1)] = match.group(2)
        lib = re.match(r'([\w.-]+)\s*=\s*\{.*?(?:module|group)\s*=\s*"([^"]+)".*?version\s*=\s*"([^"]+)"', line)
        if lib:
            values[f"lib:{lib.group(2)}"] = lib.group(3)
    return values


def expand(value: str, props: dict[str, str]) -> str:
    def sub(match: re.Match[str]) -> str:
        key = match.group(1).split(".")[-1]
        return props.get(key, match.group(0))

    return re.sub(r"\$\{?(?:project\.)?([\w.]+)\}?", sub, value)


def first(mapping: dict[str, str], keys: list[str]) -> str | None:
    for key in keys:
        if mapping.get(key):
            return mapping[key]
    return None


def version_tuple(version: str) -> tuple[int, ...] | None:
    match = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", version)
    return tuple(int(part) for part in match.groups() if part is not None) if match else None


def classify_version(version: str | None) -> tuple[str, str]:
    """Return (regime, reason) from the version string alone."""
    if not version or "$" in version:
        return "unknown", "Minecraft version not found or still a placeholder"
    if re.match(r"^\d{2}w\d{2}[a-z]", version):
        return "unknown", (f"'{version}' is an old-style weekly snapshot; decide from the build "
                           "signals (unobfuscated snapshots use the 26.1+ toolchain)")
    numbers = version_tuple(version)
    if not numbers:
        return "unknown", f"'{version}' is not a recognised version string"
    if numbers[0] == 1:
        return "pre-26.1", f"{version} uses the 1.x scheme; 1.21.11 was the last obfuscated release"
    if numbers[:2] >= (26, 1):
        return "26.1+", f"{version} is 26.1 or newer (year.drop scheme, unobfuscated)"
    return "unknown", f"'{version}' is neither 1.x nor 26.1+"


def scan_build(text: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {"plugins": [], "mappings": [], "mod_configs": [], "java": [],
                                   "minecraft_dep": [], "loom_dsl": []}
    for match in re.finditer(r"""id\s*\(?\s*["']((?:net\.fabricmc\.)?fabric-loom(?:-remap)?)["']\s*\)?"""
                             r"""(?:\s*version\s*\(?\s*["']([^"']+)["'])?""", text):
        found["plugins"].append(match.group(1) + (f" {match.group(2)}" if match.group(2) else ""))
    for match in re.finditer(r"^\s*mappings\s*\(?(.+)$", text, re.M):
        found["mappings"].append(match.group(1).strip())
    for match in re.finditer(r"^\s*(mod(?:Implementation|CompileOnly|Api|RuntimeOnly|LocalRuntime|"
                             r"CompileOnlyApi))\b", text, re.M):
        found["mod_configs"].append(match.group(1))
    for pattern in [r"JavaVersion\.VERSION_(\d+)", r"options\.release\s*=\s*(\d+)", r"release\.set\((\d+)\)",
                    r"JavaLanguageVersion\.of\((\d+)\)", r"jvmToolchain\((\d+)\)"]:
        found["java"] += re.findall(pattern, text)
    found["minecraft_dep"] += re.findall(r"""minecraft\s*\(?\s*["']com\.mojang:minecraft:([^"']+)["']""", text)
    for key in ["configureDataGeneration", "configureTests", "accessWidenerPath", "splitEnvironmentSourceSets",
                "officialMojangMappings", "layered", "parchment"]:
        if key in text:
            found["loom_dsl"].append(key)
    return found


def main() -> int:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure:
        reconfigure(encoding="utf-8")
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    props = parse_properties(read(root / "gradle.properties"))
    toml = parse_toml_versions(read(root / "gradle" / "libs.versions.toml"))

    dirs = [root] + sorted(d for d in root.iterdir() if d.is_dir() and d.name not in SKIP_DIRS
                           and any((d / f).exists() for f in BUILD_FILES + ["gradle.properties"]))
    builds: dict[str, dict[str, list[str]]] = {}
    for directory in dirs:
        sub_props = parse_properties(read(directory / "gradle.properties"))
        for key, value in sub_props.items():
            props.setdefault(key, value)
        for name in BUILD_FILES:
            text = read(directory / name)
            if text:
                builds[str((directory / name).relative_to(root))] = scan_build(text)

    found = {name: first(props, keys) for name, keys in PROPERTY_KEYS.items()}
    for name, keys in PROPERTY_KEYS.items():
        if not found[name]:
            found[name] = first(toml, keys + [k.replace("_version", "") for k in keys])
    if not found["fabric_api"]:
        found["fabric_api"] = toml.get("lib:net.fabricmc.fabric-api:fabric-api")
    if not found["minecraft"]:
        found["minecraft"] = toml.get("lib:com.mojang:minecraft")
    if not found["minecraft"]:
        for info in builds.values():
            if info["minecraft_dep"]:
                found["minecraft"] = expand(info["minecraft_dep"][0], props)
                break
    found = {k: expand(v, props) if v else v for k, v in found.items()}

    mod_jsons = [p for p in root.rglob("fabric.mod.json") if not (set(p.relative_to(root).parts) & SKIP_DIRS)]

    print(f"Project: {root}")
    print("\n== Versions ==")
    labels = {"minecraft": "Minecraft", "loader": "Fabric Loader", "fabric_api": "Fabric API", "loom": "Loom",
              "yarn": "Yarn mappings", "parchment": "Parchment", "java": "Java (property)"}
    for key, label in labels.items():
        print(f"{label:16} {found[key] or '-'}")

    plugins, mappings, mod_configs, java, dsl = set(), [], set(), set(), set()
    print("\n== Build scripts ==")
    for name, info in builds.items():
        plugins.update(info["plugins"])
        mappings += [expand(m, props) for m in info["mappings"]]
        mod_configs.update(info["mod_configs"])
        java.update(info["java"])
        dsl.update(info["loom_dsl"])
        details = {k: sorted(set(v)) for k, v in info.items() if v and k != "minecraft_dep"}
        print(f"{name}: {details or 'no Loom-related lines found'}")
    print(f"Java level in scripts: {', '.join(sorted(java)) or '-'}")
    plugin_versions = [p.split()[1] for p in plugins if len(p.split()) > 1]
    if not found["loom"] and plugin_versions:
        print(f"Loom (plugin):   {expand(plugin_versions[0], props)}")

    print("\n== fabric.mod.json ==")
    for path in mod_jsons:
        try:
            data = json.loads(read(path))
        except json.JSONDecodeError as err:
            print(f"{path.relative_to(root)}: invalid JSON ({err})")
            continue
        print(f"{path.relative_to(root)}: id={data.get('id')} environment={data.get('environment', '*')} "
              f"entrypoints={sorted((data.get('entrypoints') or {}).keys())} mixins={data.get('mixins', [])} "
              f"accessWidener={data.get('accessWidener', '-')} depends.minecraft="
              f"{(data.get('depends') or {}).get('minecraft', '-')}")
    if not mod_jsons:
        print("none found")

    regime, reason = classify_version(found["minecraft"])
    legacy_signals, modern_signals = [], []
    for plugin in plugins:
        plugin_id = plugin.split()[0]
        if plugin_id in ("fabric-loom", "net.fabricmc.fabric-loom-remap"):
            legacy_signals.append(f"remapping Loom plugin '{plugin_id}'")
        elif plugin_id == "net.fabricmc.fabric-loom":
            modern_signals.append("non-remapping Loom plugin 'net.fabricmc.fabric-loom'")
    if mappings:
        legacy_signals.append(f"mappings line: {mappings[0]}")
    elif builds:
        modern_signals.append("no mappings line")
    if mod_configs:
        legacy_signals.append(f"mod* configurations: {', '.join(sorted(mod_configs))}")
    if found["yarn"]:
        legacy_signals.append("yarn_mappings property")

    mapping_mode = "-"
    joined = (" ".join(mappings) + " " + " ".join(dsl)).lower() if mappings else ""
    if "yarn" in joined or (found["yarn"] and not joined):
        mapping_mode = "Yarn"
    elif "officialmojangmappings" in joined or "layered" in joined:
        mapping_mode = "Mojang" + (" + Parchment" if "parchment" in joined or found["parchment"] else "")
    elif mappings:
        mapping_mode = "custom: " + mappings[0]

    print("\n== Decision ==")
    print(f"Version rule: {reason}")
    print(f"Pre-26.1 build signals: {', '.join(legacy_signals) or 'none'}")
    print(f"26.1+ build signals:    {', '.join(modern_signals) or 'none'}")

    conflict = None
    if regime == "unknown":
        if legacy_signals and not modern_signals:
            regime = "pre-26.1"
        elif modern_signals and not legacy_signals and plugins:
            regime = "26.1+"
    elif regime == "pre-26.1" and modern_signals and not legacy_signals and plugins:
        conflict = "1.x version but a 26.1+ toolchain: the build is probably mid-port"
    elif regime == "26.1+" and legacy_signals:
        conflict = "26.1+ version but pre-26.1 build lines remain: the port is unfinished"

    if conflict:
        print(f"REGIME: UNRESOLVED ({conflict}; follow the 'Signals disagree' step in SKILL.md)")
        return 2
    if regime == "pre-26.1":
        print(f"REGIME: pre-26.1 (mappings: {mapping_mode}) -> read references/pre-26.1.md")
        return 0
    if regime == "26.1+":
        print("REGIME: 26.1+ (no mappings) -> read references/26.1-and-newer.md")
        return 0
    print("REGIME: UNRESOLVED (resolve the real version as described in SKILL.md)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
