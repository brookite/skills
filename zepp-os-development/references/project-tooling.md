# Project and tooling guide

## Environment and creation

Official documentation currently states Node.js 14+ as the CLI floor; prefer an actively supported Node LTS unless the project pins another version.

```sh
npm install --global @zeppos/zeus-cli
zeus create hello-world
cd hello-world
```

Use the interactive template to choose APP versus Watchface, optional App Service/Settings modules, and device platforms. For an existing project, do not recreate it; install its dependencies and inspect its manifest.

## Core Zeus workflow

```sh
zeus status          # login and Simulator connection status
zeus dev             # watch, build, and install in connected Simulator
zeus login           # authenticate for account-backed commands
zeus preview         # build QR for installation through Zepp App Developer Mode
zeus build           # produce .zab package under dist/
```

Additional diagnostics/configuration:

```sh
zeus config list
zeus config get <key>
zeus bridge
```

Run commands at the directory containing `app.json`. Check `zeus --help` and the current CLI docs before assuming flags, because CLI releases change.

## npm packages

Run `npm install` when `package.json` exists. Official packages commonly include:

- `@zeppos/device-types`: editor/type support; match the intended API generation.
- `@zeppos/zml`: optional library for messaging/network-oriented application architecture; use only when the project already adopts it or its tradeoffs are desired.

Third-party Zepp OS packages execute in a constrained runtime, not Node.js or a browser. Confirm they avoid unsupported globals and are compatible with the target API. A package authored for Zepp OS should declare `"zeppos": true` in its own `package.json` and use supported ES2015/Zepp OS APIs.

Never add a dependency when a small platform API call suffices. Verify current versions through npm rather than hard-coding versions from recipes.

## `app.json` invariants

- Use `configVersion: "v3"` for current manifests unless maintaining an older project.
- Set `app.appType` to `app` or `watchface`.
- Increment numeric `app.version.code` for every distributed build; keep a human-readable semantic `name`.
- Set `runtime.apiVersion.minVersion`, `compatible`, and `target` intentionally.
- Make each `targets` key equal its `assets/<target>/` directory name.
- Configure `module.page.pages` for apps or `module.watchface.path` for watchfaces.
- Set `platforms` and `designWidth` from the actual device family/design, not guesswork.
- Keep i18n keys and `defaultLanguage` consistent.

## Simulator and device loop

Install the current Simulator from the official Simulator guide. Start Device Simulator and enable its bridge before `zeus dev`. Select the same target/device family in manifest, Simulator, and physical-device testing.

Use Simulator controls to exercise sensor values, battery, language, and edge states. Simulator success does not prove hardware permissions, sensor availability, power behavior, or touch/crown behavior; use `zeus preview` and Zepp App Developer Mode for final device validation.

When connection fails, check in order: `zeus status`, Simulator Device Simulator/Bridge state, selected target, local virtual-network setup/firewall, and Zepp App developer mode/account for physical preview.
