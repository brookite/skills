# Recipe: automated tests (game tests and unit tests)

Manual play-testing is slow, and the user has to repeat it after every change. Fabric can run three kinds of tests without a human: JUnit **unit tests**, **server game tests** inside a real level, and **client game tests** that drive a real client. For any non-trivial feature, cover the main behaviour with an automated test, run it yourself and report the result.

The test APIs have changed several times across Minecraft versions: annotations, the test context class, how structures and environments are declared, and the Gradle setup. Take code shapes from the docs and sources for the project's version, never from memory or from this file.

## Choosing the kind of test

| What you need to prove | Test kind | Example |
|---|---|---|
| Pure logic with no world: codecs, maths, parsing, config, data transforms | Unit test (`fabric-loader-junit`) | a codec round-trips an item stack with custom components |
| Behaviour in a level: blocks, block entities, redstone, ticking machines, entity AI and attributes, inventories and menus, recipes and loot, commands, multiblocks | Server game test | a machine turns input into output within N ticks |
| Something only the client shows or does: screens, HUD, key mappings, rendering, client-server sync, the join flow | Client game test | open the config screen, click a button, take a screenshot |
| A fixed bug | Whatever kind reproduces it | a regression test that failed before the fix |

Check outcomes (block states, item counts, entity health, received payloads), not implementation details. For a complex feature, cover at least the main path and the riskiest edge case: empty input, a full inventory, unloaded neighbours, or a player without permission.

## Where to find the current way to do it

- Everything about tests for the project's version: `python scripts/fabric_docs.py fetch automatic-testing --version <mc> --outline`, then `--section <heading>` for the part you need. The page covers unit tests, server and client game tests, running them, and CI. It is long, so do not read it whole.
- The Gradle DSL (`configureTests` and its options): `python scripts/fabric_docs.py fetch loom/fabric-api --version <mc>`. Older Loom versions set up game test runs differently, and the page for that docs version shows how.
- The test API in the project's Fabric API: the `fabric-gametest-api-v1` and `fabric-client-gametest-api-v1` sources jars ([minecraft-sources.md](minecraft-sources.md#fabric-api-and-helper-library-sources)). The vanilla `gametest` package in the decompiled game holds the helper's assertion and wait methods.
- Existing tests in the project are the best template when it has any.

## What a setup consists of

These parts are stable in concept, but take the exact syntax from the docs:

- **Unit tests:** the `fabric-loader-junit` test dependency, JUnit Platform enabled in the `test` task, and tests in `src/test/java`. Tests that touch registries (items, blocks, components) must bootstrap the game once before they run. The docs give the exact calls; the typical symptom of a missing bootstrap is a `Not bootstrapped` exception.
- **Game tests:** a `fabricApi { configureTests { ... } }` block, preferably with its own source set (`src/gametest`) so tests stay out of the release jar. That source set gets its own small `fabric.mod.json` with a separate mod id and `fabric-gametest` / `fabric-client-gametest` entrypoints that list the test classes. Running game tests needs the Minecraft EULA accepted in the test config; tell the user when you turn that on.
- **Server game test classes** hold test methods that receive the game's test helper. They set up blocks and entities relative to the test structure, wait for ticks to pass, and assert or succeed. Use the helper's "succeed when" or delayed checks for anything that takes ticks.
- **Client game test classes** implement Fabric's client game test interface. They create a singleplayer world or connect to a server, drive the client, and take screenshots.

## Running

```text
{gradle-wrapper} tasks --all | rg -i "test"   # the test tasks this build really defines
{gradle-wrapper} test                         # unit tests
{gradle-wrapper} build                        # unit tests and, when configured, server game tests
{gradle-wrapper} runGameTest                  # server game tests only (task name per the build)
{gradle-wrapper} runClientGameTest            # client game tests (opens a game window)
```

A failing game test reports the test name, the position and the assertion message. Fix the feature, not the test, unless the test itself is wrong. Client game tests need a display. For headless environments and CI, the docs describe a production run task under a virtual display. If you cannot run them, say so and leave the exact command for the user. Client tests write screenshots under the build's run directory; look at them, or show them to the user, when the test checks visuals.

## CI

When the project has a CI workflow that runs `build`, it already runs unit tests and server game tests. To add client game tests, follow the CI section of the `automatic-testing` page for the project's version. Change CI only when the user asks.
