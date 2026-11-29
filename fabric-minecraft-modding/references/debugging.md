# Debugging and finding bugs

A stack trace only makes sense once you know its version and mapping set, so do SKILL.md steps 1-3 first. For IDE steps, read the docs' debugging page for the project's version (`fabric_docs.py search debugging --version <mc>`).

## Workflow

1. **Collect evidence** before you edit: the crash report or log, the exact steps, single-player or server, the mod list. For a user's crash, ask for `crash-reports/*.txt` or `logs/latest.log` rather than guessing.
2. **Reproduce**, ideally as a failing automated test ([recipe-gametest.md](recipe-gametest.md)), so the fix is proven and the bug cannot come back silently. If that is impractical, write down steps that reproduce it every time.
3. **Locate the cause** from the first exception and its `Caused by:` chain (later errors are usually consequences), and read the vanilla code involved in this version's sources.
4. **Fix the cause.** A null check that hides a desync or a wrong-side call is not a fix.
5. **Verify** on the side and in the environment where the bug appeared, and keep the regression test.

Dev evidence lives in the run directory (`run/`, or `build/run/...` for test runs): `logs/latest.log`, `logs/debug.log` and `crash-reports/`. Test reports are in `build/reports/` and `build/test-results/`.

## Reading errors

- **Intermediary names** (`class_1234`, `method_5678`) in pre-26.1 production logs: translate them for the exact version (https://mappings.dev, Linkie) before you search the code.
- **Mixin errors** (`Mixin apply failed`, `InvalidInjectionException`, `Critical injection failure`, `@Shadow ... not located`): the target, descriptor or injection point does not exist in this version. Compare with the current source ([mixins.md](mixins.md)). Pre-26.1, also check the refmap and `remap` flags.
- **Wrong side** (`Cannot load class ... in environment type SERVER`, a client `ClassNotFoundException`): common code touches client classes.
- **Registries** (`Registry is already frozen`, `Not bootstrapped`, unknown or duplicate ids, registry sync disconnects): content is registered too late, on one side only, or under a wrong or duplicate id.
- **Networking** (decoder or payload errors on disconnect): the codecs differ between sides, or a payload type or receiver is not registered on the right side.
- **Data and assets** (parse errors at world load, purple-black textures, `Unable to load model`): bad JSON or wrong paths. With datagen, fix the provider. Compare against a vanilla file of the same kind in this version's jar.

## Classify before fixing

- **This mod**: the trace or behaviour leads to its code or mixins. This is the usual case.
- **Another mod**: the bug only happens alongside it, or mixins collide. Shrink the mod set by halves until it disappears.
- **Vanilla**: it also happens without the mod. Confirm in the decompiled source and search Mojira (https://bugs.mojang.com, project `MC`). Fixing a vanilla bug is a feature decision; ask the user first.
- **Toolchain**: wrong Java, stale caches (`--refresh-dependencies`, `genSources`), IDE run configs that differ from Gradle, or dependencies built for another version. Check these early when an error makes no sense.

## Looking inside the game

- **Debugger**: the IDE debug run, or `{gradle-wrapper} runClient --debug-jvm` and attach on port 5005. Breakpoints work in the decompiled game sources, and method bodies hot-swap.
- **JVM flags**: `-Dmixin.debug.export=true` (transformed classes in `.mixin.out/`), `-Dmixin.debug.verbose=true`, `-Dfabric.log.level=debug`.
- **In game**: the F3 screen, `/data get`, `/tick freeze` / `step`, `/reload`. Check that a command exists in this version.
- **Temporary logs** that show the side (`level.isClientSide()`) and the tick reveal desyncs fastest. Remove them afterwards.
- **Bugs only in the built jar** (typically remapping, pre-26.1): use Loom's production run tasks (`loom/production-run-tasks` in the docs).

## Bug classes to hunt for in a review

- **Wrong side**: client classes reachable from common code; logic that runs only on the client; missing `isClientSide()` checks, so effects happen twice.
- **Untrusted client input**: payload handlers that skip checks on reach, permissions, the open menu or the packet's values.
- **Threading**: world access from network or async code off the main thread. Check which thread receivers run on in this version.
- **Unsaved or unsynced state**: block entity or attachment data that is not marked dirty, missing from the codec, or never sent to clients that render it.
- **Shared mutable objects**: stacks or components mutated instead of copied; static state shared between worlds or between the integrated server and the client.
- **Registration timing**: registering after the registries freeze, from the client only, or from static initialisers with an unpredictable order.
- **Unchecked world access**: neighbours in unloaded chunks, entities removed during iteration, a level or player that can be null.
- **Fragile mixins**: ordinal or local-index targeting where a stable point exists, `@Overwrite`, or a cancel that skips more than needed.
- **Data**: ids outside the mod namespace, missing translations or loot tables (datagen strict validation catches these).

Report each finding with the file and line, the triggering scenario and the fix. Add a test for each one you can reproduce.
