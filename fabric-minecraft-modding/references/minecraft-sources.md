# Finding Minecraft, Fabric API and library sources for the project's version

The decompiled game code for the exact version in the build is the best evidence of how a mechanic works and what an API looks like. Read it before docs, tutorials, the wiki or memory. Never edit cached sources.

## Generate or locate the sources

The simplest path is to let Loom produce them:

```text
{gradle-wrapper} genSources
```

For 26.1+, this decompiles the unobfuscated game with its real names and parameter names. For pre-26.1 projects, it decompiles in the project's mapping set (Yarn or Mojang).

Where the results and related jars live (the layout differs between Loom and Gradle versions, so search rather than assume):

```text
./.gradle/loom-cache/                      project-local Loom cache (minecraftMaven/ inside is a good first look)
<gradle-user-home>/caches/fabric-loom/     shared Loom cache: game jars, mapped jars, -sources.jar
<gradle-user-home>/caches/modules-2/files-2.1/   Maven artifacts with attached -sources.jar (Fabric API, libraries)
.idea/libraries/                           IDE library definitions that point at the jars in use
```

`{gradle-wrapper} -version` prints the Gradle user home, which defaults to `~/.gradle`. Search for the jars by version:

```text
rg --files --hidden --no-ignore .gradle "<gradle-user-home>/caches/fabric-loom" | rg "<mc-version>" | rg "sources|merged|mapped|minecraft-(common|client)"
```

Pre-26.1: also expect intermediary and Yarn artifacts (`intermediary-*.jar`, `yarn-*.jar`), but read the jar that matches the dev mapping set. For 26.1+ there are no mapping artifacts. Look for the plain game jars and their sources.

If only jars exist:

```text
jar tf path/to/minecraft-sources.jar | rg "net/minecraft/.+/ClassName\.java$"
jar xf path/to/minecraft-sources.jar net/minecraft/path/ClassName.java
```

Extract into a scratch directory, never into the project. Quote paths that contain spaces. Inside a jar, use forward slashes on every OS. If no sources jar exists and `genSources` cannot run, decompile the mapped class jar with a local decompiler (Vineflower or CFR) and note in the report that the source is a fresh decompile. For 26.1+, https://mcsrc.dev also lets you browse the source online.

## Search the sources

Once you have a directory of `.java` files:

```text
rg -n "class HopperBlockEntity" <src-dir>
rg -n "pushItemsTick|suckInItems" <src-dir>          # methods named in the feature
rg -n "\"block.minecraft.hopper\"" <src-dir>         # translation keys, registry ids, strings
```

Read enough of the surrounding code to understand call order, which side it runs on (`level.isClientSide()`), tick timing and side effects. For a game mechanic question, follow the code from its entry point: the block's `use`/`tick` methods, the entity's `tick`/`aiStep`, the menu's `quickMoveStack`, and so on. To pin down the intended behaviour, compare with minecraft.wiki and resolve any disagreement in favour of the code.

## Vanilla anchors for common features

Mojang names first, Yarn names in brackets for pre-26.1 Yarn projects:

- Blocks and items: `Block`, `BlockBehaviour` [`AbstractBlock`], `Item`, `BlockItem`, `Blocks`, `Items`, `BlockEntity`, `BlockEntityType`.
- Entities: `Entity`, `LivingEntity`, `Mob` [`MobEntity`], `EntityType`, goal classes in `entity.ai.goal`, `Attributes` [`EntityAttributes`].
- Players and gameplay: `Player` [`PlayerEntity`], `ServerPlayer` [`ServerPlayerEntity`], `DamageSource`, `ServerLevel` [`ServerWorld`], `GameRules`.
- Menus and screens: `AbstractContainerMenu` [`ScreenHandler`], `MenuType` [`ScreenHandlerType`], `AbstractContainerScreen` [`HandledScreen`], `Screen`.
- Commands: `Commands` [`CommandManager`], `CommandSourceStack` [`ServerCommandSource`].
- Networking: `CustomPacketPayload` [`CustomPayload`], `StreamCodec` [`PacketCodec`], `FriendlyByteBuf` / `RegistryFriendlyByteBuf` [`PacketByteBuf` / `RegistryByteBuf`].
- Data: `DataComponents` [`DataComponentTypes`], `CompoundTag` [`NbtCompound`], `TagKey`, `Registries` / `BuiltInRegistries` [`RegistryKeys` / `Registries`].
- Worldgen, loot, recipes: `Feature`, `PlacedFeature`, `LootTable`, `RecipeSerializer`, `Recipe`.

## Fabric API and helper library sources

```text
rg --files --hidden --no-ignore "<gradle-user-home>/caches/modules-2/files-2.1" | rg "(fabric-api|fabric-.*-v[0-9]|fabric-loader|modmenu|cloth-config).*sources\.jar$" | rg "<fabric-api-version-or-mc-version>"
```

Fabric API is split into modules (`fabric-networking-api-v1`, `fabric-data-generation-api-v1`, `fabric-gametest-api-v1`, ...), each with its own `-sources.jar`. Read the interface you will use and its Javadoc. Match the module version to the project's resolved Fabric API version. If no sources jar is present, use the Fabric docs for the project's version (see [fabric-docs.md](fabric-docs.md)), or the upstream repository at the tag for that version.
