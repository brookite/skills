# Mini app recipes

## Choose runtime boundaries

- Device App (`app.js`, `page/`): watch UI, sensors, device storage, navigation.
- App Service (`app-service/`): supported background/event work; no UI assumptions.
- App-side service (`app-side/` in older terminology/examples): companion-side networking or phone integration.
- Settings (`setting/`): phone-side configuration UI.

Confirm the exact module names and messaging APIs for the target generation before coding. Code in one runtime cannot directly share its globals or imports with another.

## Add a Device App page

1. Create a page entry using the existing naming convention, commonly `page/<target>/<name>/index.page.js` plus `index.layout.js`.
2. Add the extensionless entry path to `targets.<target>.module.page.pages`; the first page is the entrance.
3. Import only APIs available at `runtime.apiVersion.minVersion`.
4. Create widgets in the page build lifecycle and release listeners/sensors/timers in teardown.
5. Extract dimensions into layout code and use `px()`/target layouts consistently.

For multiple targets, share behavior where practical but keep target-specific assets and geometry explicit. Do not assume a round 480px layout fits rectangular bands.

## Add an API or sensor

1. Search the official Device API reference and a version-matched sample.
2. Record minimum API and required permission from the reference.
3. Add the permission to the top-level `permissions` array only when required.
4. Handle unsupported/denied/unavailable states without crashing.
5. Start observation only while needed and stop it during lifecycle teardown.

## Persistence

Use the documented storage API for the project's API generation. Define stable keys, serialize deliberately, handle missing/corrupt values, and avoid writes on every frame or sensor callback. For settings synchronized from the phone, use runtime messaging/storage patterns rather than assuming shared memory.

## Network request

Device-side networking capabilities depend on OS generation and device connectivity. Confirm whether the feature belongs in Device App, App Service, or companion side. Follow the nearest official `fetch-api` sample for the selected generation, add required permissions, validate status/data, handle timeout/offline cases, and keep secrets out of the watch package.

## Internationalization

Keep locale files under the module's `i18n/` directory using locale names such as `en-US.po`. Add matching application names under top-level `app.json.i18n` and set a valid `defaultLanguage`. Test long translations and fonts on every screen shape.

## Review checklist

- Manifest paths and asset directories exist.
- API generation, imports, permissions, and device platforms agree.
- Navigation has a valid entry page and back behavior.
- Listeners, sensors, and timers have symmetric teardown.
- Layout respects safe area, crown/touch behavior, font size, contrast, and localization.
- Offline, empty, denied, and unavailable states are visible and recoverable.
