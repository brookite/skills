---
name: fabric-minecraft-modding
description: "Build, change, debug, test and port Minecraft Fabric mods (Fabric Loader, Fabric API, Loom). Use for any work in a project with fabric.mod.json or Loom, even if Fabric is not named: blocks, items, entities, screens, networking, mixins, class tweakers, datagen (recipes, loot, tags, models, lang), game tests, Yarn/Mojang mappings, porting between Minecraft versions, crashes and bug hunting, or how a vanilla mechanic works in a given version."
---

# Fabric Minecraft Modding

Minecraft code changes with every release, and at 26.1 the game stopped being obfuscated, which changed Fabric's whole toolchain. Code written from memory of another version breaks. Always work in this order: **find the exact game version → load that regime's rules → understand the mod → research and implement against that version's sources and docs.**

Paths `scripts/...` and `references/...` are relative to this skill. `{gradle-wrapper}` means `./gradlew` or `gradlew.bat`, run from the mod root.

## 1. Determine the game version (always first)

Do not pick rules, docs, API names or examples before this step is done.

```text
python scripts/detect_versions.py <mod-root>
```

It reads the Gradle properties, version catalog, build scripts and `fabric.mod.json` files without running Gradle. Its last line is `REGIME: pre-26.1`, `REGIME: 26.1+` or `REGIME: UNRESOLVED`.

- **Version rule:** `1.x.y` (up to 1.21.11) → pre-26.1. `year.drop[.hotfix]` such as 26.1, 26.1.2 or 26.3, including `-snapshot-N`, `-pre-N` and `-rc-N`, → 26.1+. Compare the numbers, not the strings. An old-style snapshot (`25w45a`) is decided by the build signals.
- **Build signals** for 26.1+: plugin `net.fabricmc.fabric-loom`, no `mappings` line, plain `implementation` and no `mod*` configurations, `jar` instead of `remapJar`.
- **Without Python**, read `minecraft_version` (or its catalog entry) and those signals by hand. `depends.minecraft` in `fabric.mod.json` is only a range to cross-check against.

If the result is UNRESOLVED:

- **Placeholder version:** resolve it with `{gradle-wrapper} properties -q` or `dependencies --configuration compileClasspath`.
- **Signals disagree:** the port is unfinished. Use the rules for the version the code must compile against after your change, state that assumption, and ask if the request does not make it clear.
- **Multi-project repo:** run the detector on the subproject you will edit.

Note the version, regime, mapping set, and the Loader, Fabric API, Loom and Java versions. The final report needs them.

## 2. Load the regime rules

Read one file: [references/pre-26.1.md](references/pre-26.1.md) or [references/26.1-and-newer.md](references/26.1-and-newer.md). They hold only what is true for the whole regime. Changes in specific releases are looked up live (step 4). For a port, read the target regime's file as well, and take the steps from the target version's porting guide and blog post, never from memory.

## 3. Understand the mod

Find the entrypoints, source sets, registry holders, mixin configs, class tweaker, datagen and tests. Then put new code next to its closest existing relative, in the project's style. When the layout is unfamiliar, read [references/mod-structure.md](references/mod-structure.md).

**Bug, crash or review task:** continue with [references/debugging.md](references/debugging.md), then use steps 4-7 for the fix.

## 4. Research in this order

1. **The project's code and the game and Fabric API sources for the exact version** from the Loom and Gradle caches (`{gradle-wrapper} genSources`; see [references/minecraft-sources.md](references/minecraft-sources.md)). This is the ground truth, including for how game mechanics work.
2. **Fabric docs**, https://docs.fabricmc.net/develop, in the docs version that matches the project. Find pages through the live sitemap https://docs.fabricmc.net/sitemap.xml:
   `python scripts/fabric_docs.py search <words> --version <mc>`, then `fetch <path> --version <mc> [--section <heading>]`.
3. **Fabric blog**, https://fabricmc.net/blog/ (`fabric_docs.py blog`). A post for each release lists the toolchain and Fabric API changes, often before the docs catch up. Read it for ports, for versions you do not know well, and for missing APIs.
4. **minecraft.wiki**, only for what a mechanic is meant to do. It can be incomplete or wrong, so confirm in the source.

Memory and tutorials come last, and only after checking them against 1-2. Details and fallbacks without network access: [references/fabric-docs.md](references/fabric-docs.md).

## 5. Choose the integration point

- Use a **Fabric API** hook when one exists; [references/fabric-api-map.md](references/fabric-api-map.md) shows what it covers. Use a **Mixin** only when you must change vanilla behaviour and no hook exists. Before writing one, read [references/mixins.md](references/mixins.md) (choosing an injector, targeting, hard cases), and verify the target in this version's sources.
- Use the **class tweaker** for access, interface injection and enum extension.
- Keep **client-only code** in the client source set or entrypoint. The server owns game state; the client owns presentation and input.

Tell the user the integration point you chose and why.

## 6. Plan datagen and tests before coding

- **Datagen** ([recipe](references/recipe-datagen.md)) when the feature adds data files: recipes, loot tables, tags, models, blockstates, lang, advancements, dynamic registry entries. Extend existing datagen; never hand-edit the generated output.
- **Automated tests** ([recipe](references/recipe-gametest.md)) when the behaviour would otherwise need repeated manual testing: game tests for world logic, client game tests for UI and rendering, unit tests for pure logic. For a complex feature, cover the main path and the riskiest edge case, run the tests yourself, and say when you skipped tests for a trivial change.

## 7. Implement and verify

Make the smallest coherent change. Touch `fabric.mod.json`, mixin configs, the class tweaker and build files only when the change requires it. Verify with the cheapest check first (`compileJava`, `runDatagen`), then `build` and the test tasks; `{gradle-wrapper} tasks --all` lists what exists. Use `runClient` or `runServer` only on request, or when nothing automated can check the change. If Gradle needs network access and cannot get it, continue from caches and say so.

## Final report

Report the version and regime (with the mapping set) and the Loader, Fabric API, Loom and Java versions. Then list the sources used (docs URLs with their version; wiki facts marked as confirmed in code or not), the integration point, files changed, datagen and tests with the tasks run and their results, and for a bug its cause and reproduction. End with what remains uncertain or untested.
