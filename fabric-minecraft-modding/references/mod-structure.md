# How a Fabric mod is built

## Find your way around quickly

```text
rg --files src | rg -v "/(textures|sounds)/"
rg -n "implements (ModInitializer|ClientModInitializer|DataGeneratorEntrypoint|FabricClientGameTest)|@GameTest" src
rg -n "Registry\.register|BuiltInRegistries\.|Registries\." src --glob "*.java"
```

Note the entrypoints, registry holders, mixin packages, payloads, datagen providers and tests. New code goes next to its closest existing relative.

## Typical layout

```text
build.gradle(.kts)          Loom plugin, dependencies, fabricApi { configureDataGeneration / configureTests }
gradle.properties           minecraft_version, loader_version, loom_version, fabric API version, (yarn_mappings)
src/main/java               common code: runs on the client and the dedicated server
src/main/resources          fabric.mod.json, <modid>.mixins.json, class tweaker,
                            assets/<modid>/ (client: lang, models, textures, sounds, item model definitions)
                            data/<modid>/ (server: recipes, loot tables, tags, advancements, worldgen)
src/main/generated          datagen output (default); never hand-edit
src/client/java|resources   client-only code and client mixin config (split source sets)
src/gametest/java|resources game tests with their own fabric.mod.json
src/test/java               JUnit unit tests
```

- **Split source sets** (`splitEnvironmentSourceSets()`): `main` cannot see `client`. A missing client class in `main` means the code is in the wrong set. Without split sets, client classes may only be reached from the client entrypoint or code marked `@Environment(EnvType.CLIENT)`.
- **Multi-loader repos** (Architectury, MultiLoader, Stonecutter): Fabric code and `fabric.mod.json` live in the Fabric subproject, and shared code must not use Fabric API.

## fabric.mod.json

- `id` is the namespace for identifiers, assets and data. `environment` is `*`, `client` or `server`.
- `entrypoints`, `mixins` (optionally per environment), and `accessWidener` (the class tweaker file; the key keeps its old name).
- `depends` / `recommends` / `breaks` hold version ranges for `minecraft`, `fabricloader`, Fabric API, `java` and other mods. Update them when you change versions or start using a new API.

Full schema: `loader/fabric-mod-json` in the docs.

## Entrypoints

| Key | Interface | Use |
|---|---|---|
| `main` | `ModInitializer` | both sides: register content and common events |
| `client` | `ClientModInitializer` | renderers, screens, key mappings, HUD, client receivers |
| `server` | `DedicatedServerModInitializer` | dedicated server only |
| `preLaunch` | `PreLaunchEntrypoint` | before the game loads; rarely needed |
| `fabric-datagen` | `DataGeneratorEntrypoint` | the datagen run |
| `fabric-gametest`, `fabric-client-gametest` | test classes | game test runs |
| `modmenu` | `ModMenuApi` | Mod Menu config screen |

Registries freeze after initialisation. Register all content (blocks, items, entity and block entity types, menus, sounds, components, payload types) from `onInitialize` on both sides, never later and never from the client entrypoint alone.

## Registration style

Usually there is one holder class per registry (`ModBlocks`, `ModItems`, ...) with static fields, a `register` helper that builds `<modid>:<path>` keys, and an `init()` called from the main entrypoint. Follow the project's variant. When there is none, copy the pattern from `items/first-item` or `blocks/first-block` in the docs for the project's version, because constructor and settings requirements change between versions.

## Helper libraries

For each library the project uses (Mod Menu, config libraries, Cardinal Components, GeckoLib, Architectury, and others), read its exact version from the build, find its `-sources.jar` ([minecraft-sources.md](minecraft-sources.md#fabric-api-and-helper-library-sources)), confirm it targets the project's Minecraft version, and follow the project's existing integration before adding new libraries.
