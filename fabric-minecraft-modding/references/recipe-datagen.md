# Recipe: Fabric data generation

Datagen produces the mod's JSON (recipes, loot tables, tags, models, translations, advancements, dynamic registry entries) from Java code that runs against the real registries. Compared with hand-written JSON, a typo in an id fails at generation time instead of silently in game, files stay consistent when content is renamed, and a feature's data sits next to its code.

The provider classes and their method signatures change between Minecraft versions. Write them against the docs and sources for the project's version, never from memory or from this file.

## When to use it

| Situation | Decision |
|---|---|
| The project already has a `fabric-datagen` entrypoint | Use it for all new data. Never hand-edit the generated output folder (shown in the `configureDataGeneration` block; `src/main/generated` by default), because the next run overwrites it. |
| The feature adds content that needs several data files (a block usually needs a blockstate, a model, an item model, a loot table, a recipe, tags and a translation) | Set up datagen if it is missing. |
| A family of similar content (wood sets, tiers, colour variants) | Datagen with a loop. Hand-written JSON does not scale. |
| One small file in a project that writes all its resources by hand | Hand-write it, and mention that datagen would help as the mod grows. |
| Data that datagen cannot express (custom formats, textures) | Hand-write it under `src/main/resources`, outside the generated folder. |

## Where to find the current way to do it

- Setup and the Gradle DSL: `python scripts/fabric_docs.py fetch data-generation/setup --version <mc>` and `fetch loom/fabric-api --version <mc>`. The second page lists every `configureDataGeneration` option (output folder, a separate source set, client providers, strict validation).
- One docs page per data type: `python scripts/fabric_docs.py search data generation --version <mc>`.
- The provider classes in the project's Fabric API: search the `fabric-data-generation-api-v1` sources jar ([minecraft-sources.md](minecraft-sources.md#fabric-api-and-helper-library-sources)) with `rg "class Fabric\w*Provider"`.
- Vanilla's own data providers in the decompiled game (`rg "implements DataProvider"`) show how each JSON type is built for this version.

## What a setup consists of

These parts are stable in concept, but take the exact syntax from the docs for your version:

1. A `fabricApi { configureDataGeneration { ... } }` block in the build script. Enable the client option when you generate models or other client-side data.
2. An entrypoint class implementing `DataGeneratorEntrypoint` that creates a pack and adds one provider per data type. Dynamic registry content (enchantments, damage types, worldgen features) is also bootstrapped from this class.
3. A `"fabric-datagen"` entry under `entrypoints` in `fabric.mod.json`. With split source sets and client providers, the class lives in the client source set.
4. The `runDatagen` task, plus an IDE run configuration.

## Workflow per feature

1. Register the content in code first. Datagen reads the real registries, so it cannot generate data for unregistered content.
2. Extend the existing providers, keeping one provider per data type, rather than creating a provider per feature.
3. Run `{gradle-wrapper} runDatagen`.
4. Review the generated diff. Expect only the files for your feature. Unrelated changes usually mean a stale generated folder or a changed datagen setup, so check before you commit them.
5. Commit the generated files if the project already tracks them (most do), then run `{gradle-wrapper} build`.

When `runDatagen` fails, read the first exception. Common causes are content registered only on the client, a registered block without a model or loot table under strict validation, and provider code written against another version's API.
