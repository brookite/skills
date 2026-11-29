# Rules for Minecraft before 26.1 (1.x.y, up to 1.21.11)

This regime is closed: 1.21.11 was the last obfuscated release, so these rules do not change. What differs between 1.x versions is the game and Fabric API code. Take that from the cached sources, the docs for the matching version (`fabric_docs.py search <topic> --version <mc>`) and the project's own working code, not from remembered "changed in 1.21.x" facts.

## Toolchain

- The game is **obfuscated**. Loom deobfuscates it for development with a mapping set, and `remapJar` remaps the mod to **intermediary** names (`class_1234`, `method_5678`), which is all that compiled mods and production logs ever show.
- Plugin `fabric-loom` or `net.fabricmc.fabric-loom-remap`, plus a `mappings` line. Mod dependencies use `modImplementation` / `modCompileOnly` / `modApi` / `modLocalRuntime` so they are remapped. Plain `implementation` is for non-mod libraries only.
- Keep the Java level from the build. Change it only as part of a port.

## Mapping set: read the `mappings` line

| Build line | Set | Example names |
|---|---|---|
| `"net.fabricmc:yarn:<ver>:v2"` | Yarn | `PlayerEntity`, `ServerWorld`, `Identifier` |
| `loom.officialMojangMappings()` | Mojang | `Player`, `ServerLevel`, `ResourceLocation` |
| `loom.layered { officialMojangMappings(); parchment(...) }` | Mojang + Parchment | Mojang names, plus parameter names |

All code, mixin targets and the access widener use this one set. Translate names from other sets for the exact version with https://mappings.dev or Linkie (https://linkie.shedaniel.dev) and verify them in the cached sources. Do not switch the project's mappings unless asked.

| Concept | Yarn | Mojang |
|---|---|---|
| Level | `World`, `ServerWorld`, `ClientWorld` | `Level`, `ServerLevel`, `ClientLevel` |
| Player | `PlayerEntity`, `ServerPlayerEntity` | `Player`, `ServerPlayer` |
| Client | `MinecraftClient` | `Minecraft` |
| Text | `Text`, `MutableText` | `Component`, `MutableComponent` |
| Menu | `ScreenHandler`, `ScreenHandlerType` | `AbstractContainerMenu`, `MenuType` |
| Creative tab | `ItemGroup` | `CreativeModeTab` |
| NBT | `NbtCompound`, `NbtList` | `CompoundTag`, `ListTag` |
| GUI drawing | `DrawContext` | `GuiGraphics` |
| Registry lookup / entry | `RegistryWrapper.WrapperLookup`, `RegistryEntry<T>` | `HolderLookup.Provider`, `Holder<T>` |
| Game test context | `TestContext` | `GameTestHelper` |
| Packet buffer | `PacketByteBuf` | `FriendlyByteBuf` |

## Mixins and access wideners

- Mixin targets are written in the dev mapping set. Loom's **refmap** translates them to intermediary. Targets outside Minecraft need `remap = false`. When a mixin fails, check the name and descriptor in the dev set, the `remap` flags, the environment, and the refmap in the built jar.
- The access widener or class tweaker header uses the namespace `named` (for example `accessWidener v2 named`). Run `{gradle-wrapper} validateAccessWidener` after edits.

## Porting to 26.1 or newer

The Yarn → Mojang migration (Loom's migrate tasks or the Ravel IntelliJ plugin) must happen **on the current version, before** the build is bumped. Take the steps from the docs (`search porting mappings`, `search porting --version <target>`) and the target's blog post.
