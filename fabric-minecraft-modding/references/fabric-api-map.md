# What Fabric API covers

Check this before writing a mixin. Fabric API renames and removes classes between versions, so treat the names as search terms. Find the current class in the Fabric API sources jar (`rg "class \w*<Term>\w*"`), and the docs page with `scripts/fabric_docs.py search <words> --version <mc>`. Docs paths are relative to `/develop/`.

| Need | Search terms | Docs |
|---|---|---|
| Lifecycle, ticks, joins, block breaking, attacks, use actions | `ServerLifecycleEvents`, `ServerTickEvents`, `ServerPlayConnectionEvents`, `PlayerBlockBreakEvents`, `AttackBlockCallback`, `Use{Item,Block,Entity}Callback` | `events/` |
| Items, tools, armour, food, creative tabs | item registration, creative tab events, data components | `items/*` |
| Blocks, block entities, renderers, menus | block entity types, extended menu types, block entity renderers | `blocks/*` |
| Entities, attributes, effects, damage types, projectiles | `FabricDefaultAttributeRegistry`, entity type builders | `entities/*` |
| Fluids and item/fluid transfer | fluid API, `FluidVariant`, transfer API | `fluids/*` |
| Commands (server and client) | `CommandRegistrationCallback`, `ClientCommandRegistrationCallback` | `commands/*` |
| Networking | `PayloadTypeRegistry`, `ServerPlayNetworking`, `ClientPlayNetworking`, configuration networking | `networking` |
| Data on entities, chunks and worlds | data attachments (`AttachmentRegistry`), saved data, codecs | `serialization/*` |
| Loot table changes | `LootTableEvents` | `events/loot-tables` |
| Custom or extended recipes | recipe serializers, recipe types | `recipes/*` |
| Conditional data | resource conditions | `resource-conditions` |
| Game rules, statistics, sounds, particles | game rule, stat, sound and particle registration | `game-rules`, `statistics`, `sounds/*`, `rendering/particles/*` |
| Key bindings | key mapping helper | `key-mappings` |
| HUD, screens, widgets, world rendering | HUD element registry, screen events, world render events | `rendering/*` |
| Biome and worldgen changes | `BiomeModifications`, feature datagen | `data-generation/features` |
| Tags shared with other mods | convention tags | `data-generation/tags` |
| Access, interface injection, enum extension | class tweakers | `class-tweakers/*` |
