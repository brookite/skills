---
name: zepp-os-development
description: Develop, debug, review, and package Zepp OS mini apps and programmable watch faces for Amazfit watches and bands. Use for Zepp OS project setup, app.json and target configuration, Device App/App Service/Settings modules, watchface code and resources, device API selection, Zeus CLI, npm packages, Simulator or physical-device preview, screen adaptation, permissions, and consultation of official Zepp OS documentation or samples.
---

# Zepp OS development

Treat the target device, Zepp OS/API version, and artifact type (`app` or `watchface`) as compatibility constraints, not afterthoughts.

## Start every task

1. Inspect `app.json`, `package.json`, source layout, and assets before editing an existing project.
2. Identify target devices, screen shapes/sizes, `designWidth`, and `runtime.apiVersion`. Ask only when they materially change the implementation and cannot be inferred.
3. Prefer the newest API supported by every requested device. Do not silently raise `minVersion` or drop a target.
4. Consult current official sources before using unfamiliar or version-sensitive APIs. Run `scripts/sync-zepp-resources.sh` from the user's project root, then search the local clone as described in [references/docs-workflow.md](references/docs-workflow.md). Do not copy the documentation into the skill.
5. Use modern `@zos/*` APIs for API 2.0+ projects when official version-specific docs and samples support them. Preserve legacy `hm*` APIs in 1.0 projects unless migration is requested.

## Route the work

- Read [references/project-tooling.md](references/project-tooling.md) for environment setup, Zeus CLI, npm, Simulator, preview, build, and troubleshooting.
- Read [references/app-recipes.md](references/app-recipes.md) for Device App pages, modules, permissions, services, storage, networking, i18n, and multi-device layouts.
- Read [references/watchface-recipes.md](references/watchface-recipes.md) for programmable watch faces, AOD, editable faces, sensors, assets, and watchface testing.
- Read [references/docs-workflow.md](references/docs-workflow.md) whenever an API signature, device capability, permission, version, or official example must be verified.

## Implement safely

- Keep `app.json` paths extensionless where official samples do so and make target keys match `assets/<target>/` directories exactly.
- Declare every required permission and no speculative permissions.
- Separate layout constants from behavior; adapt dimensions with `px()` and/or target-specific layouts consistent with the project's API generation.
- Pair every acquired sensor/listener/timer with lifecycle cleanup. Avoid expensive redraws and polling on constrained devices.
- Keep Device App, App Service, and Settings code within their runtime boundaries; use documented messaging instead of importing across runtimes.
- Reuse the project's conventions and nearest official sample for the same API generation. Do not mix snippets from different generations merely because names look similar.
- Preserve user assets and unrelated changes. Generate only the smallest necessary scaffolding.

## Verify

1. Validate JSON and confirm every configured source/asset path exists.
2. Install dependencies with the project's package manager.
3. Run the available lint/tests, then `zeus build` for a deterministic packaging check.
4. Use `zeus dev` with Simulator for interaction, sensor-state, shape, and lifecycle checks; use `zeus preview` for a real device when available.
5. Test each requested target, normal and edge states, permissions denied/unavailable, and watchface normal/AOD/edit modes when applicable.
6. Report what was verified locally and what still requires Simulator or physical hardware.
