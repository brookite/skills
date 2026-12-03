# Templates

Adaptable examples, not files to create in advance. Paths are relative to the state root unless noted. The examples use the Extended layout; in Minimal and Standard, plans are notes with `type: plan` and the specification is the single `SPEC.md`. Roles and limits are defined in [layout.md](layout.md).

## Contents

- [Project state section in agent instructions](#project-state-section-in-agent-instructions)
- [STATE.md](#statemd)
- [TODO.md](#todomd)
- [BACKLOG.md](#backlogmd)
- [Milestone](#milestone)
- [Note](#note)
- [Plan](#plan)
- [SPEC.md](#specmd)
- [PROJECT_LOG.md](#project_logmd)
- [NOTICES.md](#noticesmd)
- [memory/README.md](#memoryreadmemd)

## Project state section in agent instructions

In `AGENTS.md` or `CLAUDE.md` at the repository root (or in a local, excluded instruction file when the state is hidden):

```markdown
## Project state

This project uses the `manage-app-project` skill to organize agent work and restore context between sessions.

- State root: `docs/`, versioned in git.
- Layout: standard. History: project log.
- Language: Russian. Frontmatter and `docs/memory/` stay in English.
- Constraints: do not create plans; record informal plans as notes.
```

## STATE.md

```markdown
# State

Current milestone: [M2 — Persist application data](milestones/M2-persistence.md)

## Now

- Active: [Project persistence plan](plans/project-persistence.md) — implementing, 2/5.
- Specification: [Persistence](specs/project-persistence.md).
- Working: create, edit, save, and reopen a local project.
- Verification: storage unit tests pass; packaging not tested.
- Blockers: none.

## Next

Implement and test the recovery-error UI.

## Open notes

- [Save crash on network drives](notes/save-crash-on-network-drive.md) — finding, awaits feedback.
- [Handoff: settings dialog](notes/settings-dialog.md) — half done, see open questions.
```

## TODO.md

```markdown
# TODO

## M2 — Persist application data

- [x] Define the storage boundary
- [ ] [Project persistence](plans/project-persistence.md) (2/5)
- [ ] Packaging smoke test
  - [ ] Windows
  - [ ] Linux

## M3 — Make the application distributable

- [ ] Installer
- [ ] Release checklist

## Notes

- Packaging needs a code-signing certificate; see [NOTICES](NOTICES.md#code-signing).
```

## BACKLOG.md

```markdown
# Backlog

- Export shortcut in the main menu.
- Better empty-state guidance in the project view.
- Multi-device synchronization — needs a specification for conflicts, identity, and privacy.
```

Large, underspecified items stay marked as such; give them a milestone and a specification before implementation.

## Milestone

`milestones/M2-persistence.md`:

```markdown
---
status: implementing
date: 2026-11-20..2026-12-10
---

# M2 — Persist application data

## Goal

Users keep their work across restarts and can recover from interrupted saves.

## Key decisions

- Projects are stored as local files; there is no server. See [NOTICES](../NOTICES.md#local-only-storage).
- Writes replace files atomically, so a crash never leaves a half-written project.

## Done when

- A project survives a restart and a killed process during save.
- Recovery errors are shown to the user.

## Documents

- [Persistence specification](../specs/project-persistence.md)
- [Persistence plan](../plans/project-persistence.md)
```

## Note

`notes/settings-dialog.md`, written as a handoff:

```markdown
---
type: plan
status: implementing
section: ui/settings
date: 2026-12-02
progress: "1/3"
---

# Settings dialog

## Done

- Dialog layout and theme switch ([`src/ui/settings.py`](../../src/ui/settings.py)).

## Findings

- The config loader silently drops unknown keys; saving rewrites the file without them.

## Open questions

1. Should unknown keys be preserved? Options: keep them verbatim, or warn and drop.

## Next

- [x] Layout and theme switch
- [ ] Persist settings
- [ ] Validation messages
```

## Plan

```markdown
---
type: plan
status: implementing
milestone: M2
progress: "1/4"
implementation_paths:
  - ../../src/storage/
---

# Project persistence implementation plan

Specification: [Project persistence](../specs/project-persistence.md)

## Tasks

- [x] Define the storage boundary and serialized model.
- [ ] Implement atomic writes and recovery.
- [ ] Integrate storage with application lifecycle events.
- [ ] Add automated tests and run the packaging smoke test.

## Verification

- Unit tests for round trips, invalid input, interrupted writes, and migration.
- Manual restart and recovery scenario in the packaged application.
```

## SPEC.md

A single file in Minimal and Standard contains the whole contract. In Extended it becomes an index:

```markdown
# Project specification

## Scope

The product boundary and primary user outcomes.

## Shared requirements

Project-wide invariants, supported environments, and quality constraints.

## Detailed specifications

- [Project persistence](specs/project-persistence.md) — storage, recovery, migration.
- [Export](specs/export.md) — formats and failure behavior.
```

Write requirements in observable terms. Include scope, non-goals, behavior, error cases, compatibility, acceptance criteria, and open questions where relevant. Keep implementation sequencing out of specifications.

## PROJECT_LOG.md

Standard, entries inline (newest last):

```markdown
# Project log

### 2026-11-28 — Local project persistence

- Implemented storage for projects and recent files.
- Chose atomic replacement; see [NOTICES](NOTICES.md#atomic-writes).
- Verified with unit tests and a manual restart.
```

Extended, as an index of `logs/`:

```markdown
# Project log

- [2026-11-28](logs/2026-11-28.md) — Implemented local persistence and verified its core flows.
- [2026-11-29](logs/2026-11-29.md) — Added recovery-error UI; packaging validation remains.
```

Log material implementation, specification changes, migrations, releases, and decisions that alter future work. Do not log formatting or every command. Each index line describes its file in one sentence rather than repeating the date.

## NOTICES.md

Structure it around the project. A useful notice states the constraint or decision, why it exists, its impact, what must stay true when changing related code, when it can be reconsidered, and links to the specification, implementation, or a guide or memory file for the long version. Keep speculative risks and unaccepted proposals in notes, the backlog, or specifications.

## memory/README.md

```markdown
# Memory

- [build-quirks.md](build-quirks.md) — the Windows build needs a clean `dist/` after dependency changes.
- [failed-approaches.md](failed-approaches.md) — what was tried for file watching and why it was dropped.
- [user-preferences.md](user-preferences.md) — how the user wants changes reviewed and committed here.
```
