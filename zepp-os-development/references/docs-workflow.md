# Official-source workflow

Use current official material because Zepp OS APIs, supported devices, CLI behavior, and package versions evolve.

## Source priority

1. Local clone of `zepp-health/zeppos-docs` for searchable MD/MDX.
2. Local clone of `zepp-health/zeppos-samples` for version-matched runnable patterns.
3. Published docs for rendered tables, images, downloads, and recent changes not yet obvious locally.

Canonical entry points:

- Documentation: <https://docs.zepp.com/docs/intro/> (the older `docs.huami.com` URL may redirect)
- API reference: <https://docs.zepp.com/docs/reference/app-json/>
- Design guidance: <https://docs.zepp.com/docs/designs/>
- Watchface quick start: <https://docs.zepp.com/docs/watchface/watchface-quick-start/>
- Documentation repository: <https://github.com/zepp-health/zeppos-docs>
- Official samples: <https://github.com/zepp-health/zeppos-samples>

## Create or refresh local sources

From the user's project root:

```sh
<skill-path>/scripts/sync-zepp-resources.sh
<skill-path>/scripts/sync-zepp-resources.sh --with-samples
```

The default destination is `.tmp/zepp-os-reference/`. Override it with `--dest <path>`. This directory is transient and must not be committed or treated as application source.

## Search recipes

Set a short task-local variable and search only relevant trees:

```sh
ZEPP_REF=.tmp/zepp-os-reference
rg -n "createWidget|permission|apiVersion" "$ZEPP_REF/zeppos-docs/docs"
rg -n "createWidget" "$ZEPP_REF/zeppos-samples/application/4.0"
find "$ZEPP_REF/zeppos-samples" -path '*/app.json' -print
```

Useful documentation paths:

- `docs/reference/app-json.mdx`: manifest schema and modules
- `docs/reference/device-api/`: API 2.0+ Device App modules
- `docs/reference/app-service-api/`: background service APIs
- `docs/reference/app-settings-api/`: Settings App APIs
- `docs/guides/architecture/`: runtime and folder structure
- `docs/guides/version-info/`: version selection and migrations
- `docs/guides/tools/{cli,npm,simulator}/`: tooling
- `docs/guides/best-practice/`: adaptation, messaging, storage, debug
- `docs/watchface/`: programmable watchface guide and APIs
- `docs/designs/`: layout, safe area, input, typography, AOD, accessibility

## Evidence rule

Before implementing a version-sensitive feature, confirm all four items: import/module name, minimum API version, permission requirement, and a sample matching the project's API generation. If sources disagree, prefer the most recent official reference/release note and state the compatibility assumption.
