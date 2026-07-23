---
name: fabric-minecraft-modding
description: "Use when adding features to Minecraft Fabric mods, updating Fabric mod code, investigating version-specific Minecraft behavior, reading Fabric Loom/Gradle caches for deobfuscated Minecraft sources, handling Yarn mappings for versions before 26.1 or mappingless projects for 26.1 and newer, checking Fabric Loader, Fabric API, Mod Menu or helper library versions, and implementing changes that must work on the project's current Minecraft version."
---

# Fabric Minecraft Modding

Use this skill when the user asks to add, change, debug, or port a feature in a Minecraft Fabric mod. The core rule: implement against the exact Minecraft, mapping mode, Fabric Loader, Fabric API, Loom, and helper library versions used by the project, not against memory of another version.

## Ground Rules

- Start in the mod project directory and read the build configuration before writing code.
- Never assume Minecraft APIs are stable across versions; verify names, signatures, behavior, and side/client-server constraints from project-local sources or caches.
- Determine mapping mode early: use Yarn mappings for versions before 26.1; for 26.1 and newer, treat the project as not needing Yarn mappings unless the build explicitly declares them.
- Prefer Fabric API events and extension points when they exist. Use Mixins when the feature requires changing vanilla behavior or no stable Fabric hook exists.
- Treat generated/decompiled Minecraft source as reference material. Do not edit cached Minecraft sources.
- Keep client-only code out of common/server entrypoints. Use `ClientModInitializer`, environment annotations, and source sets correctly.
- When the feature touches gameplay state, networking, registries, commands, data components, worldgen, rendering, or screens, verify the project version's exact API shape before implementing.

## First Pass

Read the project files that determine versions and structure:

```bash
ls
rg -n "minecraft_version|yarn_mappings|loader_version|fabric_version|loom|mod_version|maven|modImplementation|include|api|implementation" gradle.properties build.gradle build.gradle.kts settings.gradle settings.gradle.kts libs.versions.toml
rg -n "fabric.mod.json|entrypoints|mixins|accessWidener|environment|depends|breaks|suggests" .
find src -maxdepth 4 -type f | sed -n '1,120p'
```

PowerShell equivalents:

```powershell
Get-ChildItem
rg -n "minecraft_version|yarn_mappings|loader_version|fabric_version|loom|mod_version|maven|modImplementation|include|api|implementation" gradle.properties build.gradle build.gradle.kts settings.gradle settings.gradle.kts libs.versions.toml
rg -n "fabric.mod.json|entrypoints|mixins|accessWidener|environment|depends|breaks|suggests" .
Get-ChildItem src -Recurse -File -Depth 4 | Select-Object -First 120
```

Capture:

- Minecraft version.
- Mapping mode: Yarn for versions before 26.1, or no mappings needed for 26.1 and newer unless Gradle explicitly configures mappings.
- Yarn mappings version and namespace only when the project version is before 26.1 or the build explicitly declares Yarn.
- Fabric Loader version.
- Fabric API version.
- Fabric Loom version.
- Java language level.
- Mod ID, entrypoints, mixin config files, access widener file.
- Extra helper libraries such as Mod Menu, Cloth Config, Architectury, Cardinal Components, Trinkets, GeckoLib, Sodium API integration, or custom included jars.

Use the Gradle wrapper when available:

```bash
./gradlew -version
./gradlew projects
./gradlew dependencies --configuration modImplementation
```

On Windows PowerShell or cmd, use the wrapper batch file when present:

```powershell
.\gradlew.bat -version
.\gradlew.bat projects
.\gradlew.bat dependencies --configuration modImplementation
```

If Gradle commands require network and fail due to sandbox/network limits, continue from local files and caches, and state the limitation.

## Mapping Policy

Use the project's configured version to decide how to treat mappings:

- Versions before 26.1: expect Yarn mappings. Read `gradle.properties`, version catalogs, and Gradle files for the Yarn mapping coordinate/version. Use the Yarn namespace that the project is configured for.
- Versions 26.1 and newer: do not assume Yarn is needed. Prefer the project's direct deobfuscated Minecraft sources/classes from Loom/Gradle caches. Only use Yarn if the build explicitly declares a Yarn mapping dependency.
- If the version comparison is ambiguous because the project uses a custom version string, snapshot, branch name, or generated property, resolve the actual value from Gradle configuration or lock files before deciding.
- When inspecting sources, match the source namespace to the code being edited. Do not mix Yarn names, intermediary names, and official/unmapped names in the same implementation without verifying remapping behavior.
- For Mixins, access wideners, and descriptors, verify target names and descriptors in the namespace used by the current build, not from old tutorials.

## Find Minecraft Sources

Look for current-version deobfuscated/remapped Minecraft code in local Gradle/Loom caches before using external docs. For versions before 26.1, include Yarn mapping artifacts in the search. For 26.1 and newer, prioritize mappingless/current deobfuscated Minecraft artifacts and only search Yarn artifacts if the build declares Yarn.

Common places to inspect:

```text
./.gradle/loom-cache/
./.gradle/loom-cache/minecraftMaven/
./.gradle/caches/
~/.gradle/caches/fabric-loom/
~/.gradle/caches/modules-2/files-2.1/
~/.gradle/caches/loom-cache/
~/.gradle/loom-cache/
.idea/libraries/
build/.gradle/
```

Search by Minecraft version, mapping mode, and likely class names:

```bash
find .gradle "$HOME/.gradle" -path '*loom*' -o -path '*minecraftMaven*' 2>/dev/null
find .gradle "$HOME/.gradle" -type f \( -name '*minecraft*source*.jar' -o -name '*minecraft*sources*.jar' -o -name '*mapped*.jar' -o -name '*intermediary*.jar' -o -name '*yarn*.jar' \) 2>/dev/null
find .idea/libraries -type f 2>/dev/null | rg 'Minecraft|Yarn|fabric|loom|sources'
```

PowerShell cache search:

```powershell
$gradleRoots = @(".gradle", "$env:USERPROFILE\.gradle") | Where-Object { Test-Path $_ }
Get-ChildItem $gradleRoots -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match "loom|minecraftMaven" }
Get-ChildItem $gradleRoots -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*minecraft*source*.jar" -or $_.Name -like "*minecraft*sources*.jar" -or $_.Name -like "*mapped*.jar" -or $_.Name -like "*intermediary*.jar" -or $_.Name -like "*yarn*.jar" }
Get-ChildItem .idea/libraries -Recurse -File -ErrorAction SilentlyContinue | Select-String -Pattern "Minecraft|Yarn|fabric|loom|sources"
```

Loom cache layout varies by Loom and Gradle versions. `./.gradle/loom-cache/minecraftMaven` is a good first place, but not the only one. Also inspect generated IDE libraries and Gradle module cache entries for attached `-sources.jar`.

If only jars exist, inspect them:

```bash
jar tf path/to/sources.jar | rg 'net/minecraft/.+\\.java$'
jar xf path/to/sources.jar net/minecraft/path/ClassName.java
```

On Windows, `jar` accepts forward slashes inside jar paths; quote filesystem paths that contain spaces.

If sources are not present but compiled mapped jars are present, use the best available local decompiler only when needed, and record that the source is decompiled. Prefer reading cached sources over producing a fresh decompile.

## Find Relevant Vanilla Code

For a requested feature, identify the vanilla classes and methods it will touch before proposing implementation.

Good anchors:

- Blocks/items/entities: registry classes, `Block`, `Item`, `Entity`, `BlockEntity`, `ScreenHandler`, `Recipe`, model/render classes.
- Player/gameplay events: `PlayerEntity`, `ServerPlayerEntity`, `LivingEntity`, `DamageSource`, `World`, `ServerWorld`, advancement/stat classes.
- Commands: Brigadier command registration, `CommandManager`, server command source classes.
- Networking: `ClientPlayNetworking`, `ServerPlayNetworking`, payload classes for the current version, packet codecs.
- Client UI/rendering: screen classes, HUD/render callbacks, key bindings, client tick events.
- Data/components/tags: data component APIs, NBT APIs, tag keys, registries.
- Worldgen/loot/recipes: bootstrap/datagen APIs, JSON schemas, registry keys.

Use `rg` on extracted sources or cached source directories for method names, strings, field names, and class names from the feature request. Read enough surrounding code to understand call order, side effects, and version-specific constraints.

## Fabric And Helper Libraries

Use the project's resolved dependencies or Gradle files to understand Fabric and helper libraries. Search local Gradle caches for their source jars:

```bash
find "$HOME/.gradle/caches/modules-2/files-2.1" .gradle -type f \( -name '*fabric-api*sources*.jar' -o -name '*fabric-loader*sources*.jar' -o -name '*modmenu*sources*.jar' -o -name '*cloth-config*sources*.jar' \) 2>/dev/null
```

PowerShell:

```powershell
$moduleRoots = @("$env:USERPROFILE\.gradle\caches\modules-2\files-2.1", ".gradle") | Where-Object { Test-Path $_ }
Get-ChildItem $moduleRoots -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*fabric-api*sources*.jar" -or $_.Name -like "*fabric-loader*sources*.jar" -or $_.Name -like "*modmenu*sources*.jar" -or $_.Name -like "*cloth-config*sources*.jar" }
```

When source jars exist, inspect APIs directly. When they do not, read official docs or upstream source if network is available and the user/task needs it. Always match documentation to the project's dependency version or closest compatible version.

Check Fabric API event availability before writing a Mixin. If an event exists for the feature, prefer it unless the event cannot provide the required data or timing.

## Implementation Workflow

1. Read version/build metadata.
2. Locate and inspect relevant Minecraft/Fabric/helper library source for this project version.
3. Explain the candidate integration point briefly: event, registry, Mixin target, access widener, networking, config, datagen, or client entrypoint.
4. Implement the smallest coherent feature in the repo's existing package/style.
5. Update `fabric.mod.json`, mixin config, access widener, resources, datagen, or build files only when required.
6. Compile or run focused Gradle tasks:

```bash
./gradlew compileJava
./gradlew build
./gradlew runClient
./gradlew runServer
```

Windows:

```powershell
.\gradlew.bat compileJava
.\gradlew.bat build
.\gradlew.bat runClient
.\gradlew.bat runServer
```

Choose the smallest meaningful verification first. Do not run a full client/server if compilation already exposes the issue and the user did not ask for runtime testing.

## Mixins And Access Wideners

Use Mixins deliberately:

- Confirm the target class and method descriptor from current-version sources and the active mapping mode.
- Prefer stable injection points such as method head/tail only when behavior allows it.
- For fragile injections, verify bytecode or mapped descriptors when possible.
- Keep injected methods small and side-aware.
- Use access wideners for access problems when they are cleaner than accessor mixins and supported by the project.
- Update mixin JSON and `fabric.mod.json` access widener entries carefully.

When a Mixin fails to apply, inspect the exact target name, descriptor, remap setting, environment side, Minecraft version, and active mapping mode.

## Client, Server, And Networking

- Client-only: rendering, screens, HUD, key bindings, client tick, model loading, client config UI.
- Server/common: gameplay logic, registries, commands, loot, recipes, world data, persistence.
- Networking: verify current Fabric API packet registration and payload APIs for the Minecraft version. Packet APIs changed across versions; do not use old examples blindly.
- Multiplayer features must validate authority: server owns gameplay state, client owns presentation/input.

## Version-Specific Notes

Before using examples from memory or the internet, check whether the project uses modern APIs for:

- Registry keys and dynamic registries.
- Item/data components versus older NBT patterns.
- Text/Identifier constructors and factory methods.
- Networking payload codecs and packet registration.
- Rendering callback signatures.
- Command registration callback signatures.
- Datagen provider constructors and registry wrapper APIs.

If an API changed recently, prefer code patterns from local sources and dependency source jars over old tutorials.

## Final Response

Report:

- Detected Minecraft version, mapping mode, Yarn version if used, Fabric Loader, Fabric API, Loom, and Java versions.
- Which Minecraft/Fabric/helper source files or cached jars were inspected.
- The chosen integration point and why it matches this version.
- Files changed and verification run.
- Any remaining uncertainty, especially if sources/docs were missing, Gradle could not resolve dependencies, or runtime testing was not performed.
