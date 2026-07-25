# Project document patterns

Use these patterns as adaptable schemas, not as a reason to create empty documents. Keep entries concise, evidence-based, and linked to their authoritative source.

## Contents

- [Frontmatter for specifications and plans](#frontmatter-for-specifications-and-plans)
- [MVP milestones](#mvp-milestones)
- [Post-MVP backlog](#post-mvp-backlog)
- [Project log](#project-log)
- [Notices and limitations](#notices-and-limitations)
- [Specification index](#specification-index)
- [Implementation plan](#implementation-plan)
- [README and guides](#readme-and-guides)

## Frontmatter for specifications and plans

Use one shared schema across the repository:

```yaml
---
status: active # active | archived | superseded
implementation_status: in-progress # not-started | in-progress | complete
progress: "2/5"
implementation_paths:
  - ../../src/example/
  - ../../tests/test_example.py
---
```

Paths must be relative to the document containing the frontmatter. Omit `implementation_paths` only when no implementation location exists yet. If a repository already uses equivalent field names or more states, preserve its convention.

When another document replaces a specification or plan, use:

```yaml
---
status: superseded
superseded_by:
  - ./replacement-specification.md
implementation_status: complete
progress: "5/5"
implementation_paths:
  - ../../src/example/
---
```

`superseded_by` is required when `status` is `superseded` and must contain one or more paths relative to the superseded document. Omit it for `active` and `archived` documents. Use `archived` when a document is retained for history but has no direct replacement; use `superseded` only when the listed document or documents take over its role. Preserve the last accurate implementation status and progress when marking a document superseded.

For a specification, count independently verifiable requirements or delivery stages. For a plan, count its explicit implementation tasks. Keep the denominator stable unless scope changes; when it changes, explain the scope change in the document or project log.

## MVP milestones

`docs/MILESTONES.md` should make the current MVP stage obvious:

```markdown
# MVP milestones

Current stage: **M2 — Persist application data**

## M1 — Establish the usable application shell

Status: Complete

Why: Give users one end-to-end path and establish the architecture needed by later work.

## M2 — Persist application data

Status: In progress

Why: Preserve user work across restarts and enable realistic workflows.

## M3 — Make the MVP distributable

Status: Not started

Why: Provide a repeatable installation and release path for initial users.
```

Prefer outcome-oriented stages over lists of low-level code tasks. Put detailed execution steps in `docs/plans/` or `docs/superpowers/plans/`, following the project's established location.

## Post-MVP backlog

`docs/BACKLOG.md` should separate near-term improvements from large, underspecified stages:

```markdown
# Backlog

## Enhancements

- Improve empty-state guidance in the project view.
- Add an export shortcut to the main menu.

## Future stages

### F1 — Multi-device synchronization

Why: Let users continue work across devices.

Needs specification for conflict handling, identity, storage, privacy, and migration.
```

Do not disguise large product questions as enhancement bullets. Promote them to a future stage and create a focused specification before implementation.

## Project log

Use one of these two forms. Keep both required sections in `docs/PROJECT_LOG.md` in either form.

For a small project, keep dated entries directly in the file:

```markdown
# Project log

## Log

### 2026-07-23 — Added local project persistence

- Implemented storage for projects and recent-file metadata.
- Chose atomic file replacement to avoid partial writes; see `NOTICES.md`.
- Verified with unit tests and a manual restart scenario.
- Remaining: surface recovery errors in the UI.

## Current state

- Phase: MVP, M2 in progress.
- Working: create, edit, save, and reopen a local project.
- Active work: recovery-error UI from `docs/plans/project-persistence.md`.
- Constraints: local storage only; see `NOTICES.md#local-only-storage`.
- Verification: persistence unit tests pass; packaging is not yet tested.
- Next action: implement and test the recovery-error state.
```

Append log entries for material implementation, specification changes, migrations, releases, and decisions that alter future work. Do not log trivial formatting or every command. Keep `Current state` short, current, and directly actionable.

For a large project with many stages or complex logic, use `PROJECT_LOG.md` as an index and keep detailed daily records in `docs/logs/YYYY-MM-DD.md`:

```markdown
# Project log

## Log

- [2026-07-23](logs/2026-07-23.md) — Implemented local project persistence, verified its core flows, and documented the remaining recovery-error UI work.
- [2026-07-24](logs/2026-07-24.md) — Added recovery-error UI and tests; packaging validation remains outstanding.

## Current state

- Phase: MVP, M2 in progress.
- Working: create, edit, save, reopen, and recover a local project.
- Active work: packaging validation from `docs/plans/project-persistence.md`.
- Constraints: local storage only; see `NOTICES.md#local-only-storage`.
- Verification: persistence and recovery UI unit tests pass; packaging is not yet tested.
- Next action: run the packaged-application smoke test.
```

Name each daily file exactly `YYYY-MM-DD.md`. Keep each index description to one sentence and make it describe the linked file, not merely repeat its date. Read the latest linked log and logs relevant to active work when restoring context; do not load the entire historical archive unless needed.

When establishing project instructions, put a short statement in the applicable `AGENTS.md`, `CLAUDE.md`, or `docs/SPEC.md` naming `manage-app-project` as the skill used to organize agent work and restore context between sessions. Prefer `AGENTS.md` or `CLAUDE.md` when present, and keep a single authoritative statement.

## Notices and limitations

Structure `docs/NOTICES.md` around the project rather than a fixed template. A useful notice explains:

- the surprising constraint or deliberate decision;
- why it exists;
- its user or developer impact;
- what must remain true while changing related code;
- the condition under which it can be reconsidered;
- links to the relevant specification and implementation.

Use notices for accepted realities, not speculative risks. Keep unaccepted proposals in specs, plans, milestones, or backlog as appropriate.

## Specification index

For a small project, `docs/SPEC.md` may contain the whole normative contract. When split, keep the top-level file as an index and shared contract; place detailed files in either `docs/specs/` or `docs/superpowers/specs/`, following the project's established location:

```markdown
# Project specification

## Scope

State the product boundary and primary user outcomes.

## Shared requirements

List project-wide invariants, supported environments, and quality constraints.

## Detailed specifications

- [Project persistence](specs/project-persistence.md) — storage behavior, recovery, and migration.
- [Export](specs/export.md) — supported formats and failure behavior.
```

Write requirements in observable terms. Include scope, non-goals, behavior, error cases, compatibility constraints, acceptance criteria, and unresolved questions when relevant. Do not put implementation sequencing in a normative specification.

## Implementation plan

A plan should be traceable to an accepted specification and executable by another developer:

```markdown
---
status: active
implementation_status: in-progress
progress: "1/4"
implementation_paths:
  - ../../src/storage/
---

# Project persistence implementation plan

Specification: [Project persistence](../specs/project-persistence.md)

## Tasks

- [x] Define the storage boundary and serialized model.
- [ ] Implement atomic writes and recovery behavior.
- [ ] Integrate storage with application lifecycle events.
- [ ] Add automated tests and run the packaging smoke test.

## Verification

- Unit tests for round trips, invalid input, interrupted writes, and migration.
- Manual restart and recovery scenario in the packaged application.
```

Store implementation plans in either `docs/plans/` or `docs/superpowers/plans/`, following the project's established location. Do not duplicate active plans between those paths. Make dependencies, migrations, compatibility concerns, and verification steps explicit when they affect execution. Archive the plan when its implementation is complete. Mark it `superseded` and link its replacement when another plan takes over the work.

## README and guides

Keep `README.md` centered on a new or returning user:

1. What the application does and who it is for.
2. Current support or maturity statement when needed.
3. Installation or setup.
4. A minimal successful usage path.
5. Common workflows or links to `docs/guides/`.
6. Troubleshooting and known user-visible limitations.
7. Development setup only when contributors need it.

Create a guide when a user task needs sustained explanation, multiple variants, or troubleshooting that would obscure the README. Keep developer-only implementation plans out of user guides.
