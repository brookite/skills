# Document frontmatter

One YAML schema for specifications, plans, notes, milestones, briefs, guides, and daily logs in `logs/`. Index files (`STATE.md`, `TODO.md`, `BACKLOG.md`, `NOTICES.md`, `PROJECT_LOG.md`, an index `SPEC.md`) and `memory/` do not need frontmatter. Keys and values are always English, whatever language the document is written in. If the repository already uses an equivalent schema, keep it.

## Fields

Every field is optional, except `status` on specifications and plans whenever the project uses frontmatter. Omit fields that carry no information.

| Field | Value | Meaning |
| --- | --- | --- |
| `status` | see [Status](#status) | Where the document is in its lifecycle. |
| `type` | `spec`, `plan`, `milestone`, `brief`, `guide`, `log`, `reminder`, `finding`, `idea`, `discussion` | What the document is. Required in `notes/`; elsewhere the folder implies it. |
| `progress` | quoted `"N/M"` | Completed and total tasks, derived from the document's checkboxes. |
| `archive` | `true` / `false` | Retained for history but no longer active. Independent of `status`. |
| `milestone` | `M2` or the milestone's title | The milestone or larger plan the document belongs to. |
| `section` | `ui/editor` | The affected component or subsystem, as a `/`-separated hierarchy. |
| `implementation_paths` | list of relative paths | Modules, folders, or files that implement the document. |
| `superseded_by` | list of relative paths | Replacement documents. Required with `status: superseded`. |
| `needs_updating` | `true` / `false` | The document is known to be stale. Requires `reason`. |
| `reason` | short string | Why the document was superseded, rejected, or delayed, or why it needs updating. |
| `date` | `YYYY-MM-DD` or `YYYY-MM-DD..YYYY-MM-DD` | A date or interval the document refers to. |
| `approved` | `true` / `false` / git user name | Whether, and in a team by whom, the document was approved. |
| `commits` | list of short hashes | Commits that implemented or changed what the document describes. |

Write every path relative to the document that contains it.

## Status

The first seven values are consecutive stages; skip the ones that do not apply to a document.

| Value | Meaning |
| --- | --- |
| `draft` | Being written; not ready for review. |
| `awaits_approval` | Ready for the user's decision. |
| `awaits_implementation` | Approved; implementation has not started. |
| `implementing` | Implementation in progress. |
| `awaits_testing` | Implemented; verification is missing or incomplete. |
| `awaits_feedback` | Verified by the agent; waiting for the user's check or answer. |
| `done` | Implemented and verified, or, for a note, resolved. |
| `superseded` | Replaced by the documents in `superseded_by`. |
| `rejected` | Decided against. Give a `reason`. |
| `delayed` | Postponed. Give a `reason`. |

- Never set `done` because the prose is finished: confirm that the implementation and relevant verification exist.
- When marking a document `superseded`, keep its last accurate `progress` and `implementation_paths`.
- `approved` records who approved; the stage itself is always in `status`.
- Typical use by type: specifications and plans use the whole sequence; `finding` goes `draft` → `awaits_implementation` → `implementing` → `done`; `idea` and `discussion` usually end as `done`, `rejected`, or `delayed`; `milestone` uses the whole sequence from `awaits_implementation`; `brief` and `guide` use `draft`, `done`, and `needs_updating`.

## Progress

Count a plan's explicit tasks, or a specification's independently verifiable requirements or delivery stages, from checkboxes. Omit `progress` when the document has no task list. Keep the denominator stable unless the scope changes, and explain a scope change in the document or in history.

## Examples

A plan in progress:

```yaml
---
type: plan
status: implementing
milestone: M2
section: storage
progress: "2/5"
approved: true
date: 2026-11-28
implementation_paths:
  - ../../src/storage/
  - ../../tests/test_storage.py
commits:
  - 3f9c2ab
  - 81d07e4
---
```

A superseded specification:

```yaml
---
status: superseded
superseded_by:
  - ./project-persistence-v2.md
reason: "Moved from a single file to an append-only journal."
progress: "5/5"
archive: true
---
```

A finding that waits for the user:

```yaml
---
type: finding
status: awaits_feedback
section: storage/recovery
date: 2026-12-01
reason: "Needs a decision on whether network drives are supported."
---
```
