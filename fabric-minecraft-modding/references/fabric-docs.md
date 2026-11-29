# Fabric docs, blog and minecraft.wiki

## Fabric docs

- Site: https://docs.fabricmc.net/develop
- Live index of all pages: https://docs.fabricmc.net/sitemap.xml

Pages are added, moved and versioned, so always search the live sitemap and do not guess URLs. The sitemap is about 670 KB with every locale, so never read it whole:

```text
python scripts/fabric_docs.py search <words> [--version <mc>] [--check]
python scripts/fabric_docs.py fetch <path-or-url> [--version <mc>] [--outline | --section <heading>]
python scripts/fabric_docs.py versions
```

- `search` keeps the English `/develop/` pages and ranks them by your words. `--check` confirms that a page exists in an older docs version.
- `fetch --outline` lists a page's headings. `--section` prints only the matching part, so read a long page this way instead of whole.
- **Versions:** unprefixed `/develop/` documents the latest Minecraft version, and older ones live under prefixes such as `/1.21.11/develop/`. `--version` picks the docs for the same release, or else the closest older one and names the next newer one, or the latest docs when the project is newer than every docs version (then read the blog too).
- Code on a docs page uses that docs version's names. Older docs may use Yarn, so translate the names if the project uses Mojang names.
- Without the script: `curl -s https://docs.fabricmc.net/sitemap.xml | rg -o "https://docs.fabricmc.net/develop/[^<]*" | rg -i <word>`, and read pages with WebFetch.

Pages you will need often: project structure, fabric.mod.json, Loom (the `fabric-api` DSL, tasks, options), data generation, automatic testing, debugging, and porting (the guide for each drop sits under that drop's version prefix, plus the mappings migration guide). Porting steps come only from these pages and the blog.

Recommended Loader, Loom and Fabric API versions: https://fabricmc.net/develop/, or https://meta.fabricmc.net/v2/versions/loader/<mc> for machine-readable data.

## Fabric blog

https://fabricmc.net/blog/ (`fabric_docs.py blog`, then `post <url>`). Around each release there is a "Fabric for Minecraft <version>" post with the required Loom, Gradle, Loader and Java versions, toolchain changes, and removed or renamed Fabric API modules. Announcements about how mods are built appear here too.

## minecraft.wiki

https://minecraft.wiki explains intended vanilla behaviour: numbers, tick timings, mob behaviour, redstone rules, and the change history by version (`Java Edition <version>` pages). It is community-written, can lag behind or mix Java and Bedrock, and does not describe the code. Use it for orientation, then confirm in the decompiled source.

```text
https://minecraft.wiki/api.php?action=query&list=search&srsearch=<words>&format=json&srlimit=5
https://minecraft.wiki/api.php?action=parse&page=<Title>&prop=wikitext&format=json&formatversion=2
```

## Without network access

Say that the docs could not be reached. Continue from the cached game and Fabric API sources ([minecraft-sources.md](minecraft-sources.md)) and the project's own code, which already shows working patterns for its version.
