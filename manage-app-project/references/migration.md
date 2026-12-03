# Migrating older project state

Projects set up with earlier versions of this skill keep `Current state` inside `PROJECT_LOG.md`, may have `MILESTONES.md`, and use the old frontmatter. Other projects already plan work in their own format. Migrate lazily: change a document to the new form when you next change it for real work, not in one sweeping rewrite. Never delete history without the user's authorization.

## When the old structure is touched

| Found | When to migrate | Do |
| --- | --- | --- |
| `Current state` in `PROJECT_LOG.md` | Next time the state changes | Move the section into `STATE.md`, rewrite it as links, and delete it from the log. |
| `MILESTONES.md` | Next time a milestone changes | Create `milestones/M<n>-<topic>.md` for the current and future stages (goal, key decisions, done-when); show the current one in `STATE.md` and their work in `TODO.md`. Keep completed stages as short files with `status: done`, or leave the old file with `archive: true` if the user prefers. |
| `BACKLOG.md` with `Enhancements` / `Future stages` | Optional | Keep it. Committed items belong in `TODO.md`; large stages become milestones once accepted. |
| No `TODO.md` | When tasks are committed | Create it from active plans and the current milestone. |
| No `Project state` section in agent instructions | First session using this skill | Ask the versioning question if it is still open, infer the closest layout from existing files, and record it. |
| Planning documents in another format: `TODO.md` at the repository root, `ROADMAP.md`, `CHANGELOG.md`, decision records, another tool's plans | During setup | Offer two options. Keep them in place and name them in the `Project state` section, so the state links to them instead of duplicating them. Or move their content into the matching state documents (`TODO.md`, `BACKLOG.md`, `NOTICES.md`, `milestones/`) and leave a link at the old location. A `CHANGELOG.md` for users stays where it is. Never keep two active copies. |

## Old frontmatter

Convert a document's frontmatter when you edit that document:

| Old | New |
| --- | --- |
| `status: active`, `implementation_status: not-started` | `status: awaits_implementation` |
| `status: active`, `implementation_status: in-progress` | `status: implementing` |
| `status: active`, `implementation_status: complete` | `status: done` |
| `status: archived` | the matching new `status` plus `archive: true` |
| `status: superseded` | unchanged, with `superseded_by` |

Drop `implementation_status` after conversion. Keep `progress` and `implementation_paths`.
