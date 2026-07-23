# Programmable watchface recipes

Zepp OS offers both the browser-based Watchface Maker and code-based watchfaces. Use a programmable project when behavior or APIs require code; do not conflate Maker export instructions with Zeus source projects.

## Manifest and structure

- Set `app.appType` to `watchface`.
- Under each target, configure `module.watchface.path` to the extensionless entry path.
- Confirm optional `main`, `editable`, and `lockscreen` flags against the current manifest reference and desired modes.
- Keep each target's resources under the matching `assets/<target>/` tree and use the target's `designWidth`.
- Use the closest official watchface sample for the chosen API generation; official samples currently include legacy 1.0 examples and a 3.0 timer.

## Build a face

1. Start with background and time; verify image dimensions, anchor/pivot, and z-order.
2. Add date/health/system data one source at a time, checking availability and refresh behavior.
3. Load static assets once. Prefer image-number or supported text widgets according to design and localization needs.
4. Update only widgets whose data changed; avoid recreating the full widget tree on ticks.
5. Pair listeners/sensors/timers with cleanup and minimize wakeups to protect battery life.

## Analog hands

Use transparent, tightly cropped hand assets. Verify the widget's pivot/origin and source image orientation from the applicable API reference/sample. Test 00:00, 03:15, 06:30, and 09:45 to expose pivot and angle errors.

## Always-on display and lockscreen

Treat AOD as a distinct low-power presentation. Reduce lit pixels and refresh frequency, respect burn-in/screen-off guidance, and avoid unsupported animations or high-frequency sensor work. Test transitions both directions and verify widgets intended for normal, AOD, or editable states are created only in their supported state.

## Editable faces

Confirm device/API support before setting `editable`. Define edit groups and defaults using the current watchface widget reference. Ensure every selectable variant has complete assets and that persisted selections survive normal/AOD transitions.

## Design and test checklist

- Follow safe area, typography, contrast, touch/crown, and screen-off design guidance.
- Test round and rectangular targets independently; never scale a single raster layout blindly.
- Exercise minute/hour/day rollover, month/year boundaries, 12/24-hour format, locale, missing sensor data, low battery, and complications/data extremes.
- Inspect asset size, transparency, color depth, and package size before distribution.
- Verify in Simulator with controllable data, then on hardware for AOD appearance, power use, sensor behavior, and installation.
