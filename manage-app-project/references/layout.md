# State layout

What each file and folder of the project state owns, and how the state root is set up. Paths are relative to the state root (`docs/` or `.project_state/`). Templates are in [templates.md](templates.md); metadata in [frontmatter.md](frontmatter.md).

## Contents

- [Files and folders](#files-and-folders)
- [Where "what next" lives](#where-what-next-lives)
- [Naming](#naming)
- [Notes](#notes)
- [Memory](#memory)
- [Briefs and guides](#briefs-and-guides)
- [Size limits](#size-limits)
- [State root and versioning](#state-root-and-versioning)

## Files and folders

| Path | Layout | Owns |
| --- | --- | --- |
| `STATE.md` | all | Where the project is now: current milestone, active specifications and plans, working capabilities, verification status, blockers, open notes, the next action. Mostly links. Rewritten, never appended to. |
| `TODO.md` | all | Committed work as hierarchical task lists, ticked as it is done and grouped however reads best (by milestone, area, or priority). Almost no prose; links to other documents are welcome. Ends with a `Notes` section for remarks about the list, as bulleted or numbered lists, nested if needed. |
| `SPEC.md` | all, when needed | The normative contract: scope, non-goals, observable behavior, error cases, compatibility, acceptance criteria, open questions. A single file in Minimal and Standard; in Extended an index of `specs/` plus project-wide requirements. |
| `NOTICES.md` | all, when needed | Accepted, non-obvious constraints, deliberate limitations, and project-wide decisions that must not surprise a future developer. Not a task list or issue dump. Long explanations go to `guides/` or `memory/` and are linked. |
| `notes/` | all, when needed | Informal working documents: handoffs, findings and bugs, reminders, ideas, discussions, and plans in Minimal and Standard. See [Notes](#notes). |
| `PROJECT_LOG.md` | Standard, Extended | Chronological history of material events. Entries inline in Standard; in Extended an index of `logs/` with one line per day. May link to `memory/`. Holds no current-state snapshot. |
| `BACKLOG.md` | Standard, Extended | Uncommitted ideas and future work that has no decision yet. |
| `milestones/` | Standard, Extended | One human-readable file per stage: goal, key decisions, exit criteria, links to the specifications and plans of the stage. No task lists. |
| `guides/` | Standard, Extended | How to do something non-trivial in the project, for people and agents alike: setup variants, release steps, debugging procedures. |
| `briefs/` | Standard, Extended | Explanations written for a person on request. See [Briefs and guides](#briefs-and-guides). |
| `memory/` | Standard, Extended, when needed | The agent's own topical knowledge of the project. See [Memory](#memory). |
| `specs/` | Extended | Focused normative specifications for features, subsystems, interfaces, or cross-cutting behavior, linked from `SPEC.md`. |
| `plans/` | Extended | Implementation plans traceable to accepted specifications: tasks, dependencies, migrations, verification. How to deliver, not what the product means. |
| `logs/` | Extended | Daily detail files `YYYY-MM-DD.md`: that day's implementation, decisions, verification, blockers, and next steps. |
| `IDEA.md` | optional | The informal starting idea: motivation, rough direction, possible technical choices. Not normative. May sit at the repository root. |

`README.md` stays at the repository root. It serves users: what the application does and for whom, maturity, installation, a minimal successful usage path, common workflows or links to guides, troubleshooting and user-visible limitations, and development setup only when contributors need it. Keep session history and internal planning out of it.

In Extended, a project that already uses `superpowers/specs/` and `superpowers/plans/` keeps them in place of `specs/` and `plans/`.

## Where "what next" lives

Four documents describe future work. Keep them apart, or the same item ends up in three places:

| Document | Contains | Never contains |
| --- | --- | --- |
| `STATE.md` | Where we are: current milestone, what is active, the next action | Task lists |
| `TODO.md` | Committed tasks, ticked as they finish | A plan's own steps: link the plan and show its `progress` |
| `BACKLOG.md` | Ideas without a decision | Anything already in `TODO.md` |
| `milestones/` | Goal, key decisions, exit criteria of a stage | Tasks |

Progress has one source: the plan's checkboxes. `progress` in frontmatter and `(N/M)` next to a `TODO.md` link are derived from them. When a backlog item is accepted, move it to `TODO.md` (and to a milestone if it starts one); do not copy it.

## Naming

- Use short kebab-case topic names: `notes/save-crash-on-network-drive.md`, `briefs/sync-engine.md`.
- Do not put dates in file names, except `logs/YYYY-MM-DD.md`. Put dates in the `date` frontmatter field.
- Name milestones `M<n>-<topic>.md` (`milestones/M2-persistence.md`) and keep the identifier stable.
- Keep one name per role: `TODO.md`, not also `ROADMAP.md`. Accept `ROADMAP.md` only when the project already uses it.

## Notes

`notes/` is the lightweight, informal alternative to plans and specifications, and the place for a handoff. Each note is one topic with frontmatter `type` (`plan`, `finding`, `reminder`, `idea`, `discussion`), `status`, and usually `date` and `section`.

- **Handoff.** When the user asks to "write a handoff" or similar, write one note on the topic: what was done, what was found, open questions, next steps, and links to code. If a note on that topic already exists, update it instead of creating another. Link it under `Open notes` in `STATE.md` so it can be found later.
- **Bugs and findings** use `type: finding` with `section` naming the affected component. There is no separate bugs folder.
- **Plans** in Minimal and Standard are notes with `type: plan` and the same rules as plans in Extended: checkboxes, `progress`, a link to `SPEC.md`.
- **Closing a note.** Set `status` (`done`, `rejected`, `superseded`), add `archive: true` when it is no longer useful day to day, and remove its link from `Open notes`. Move lasting conclusions to their owner (`NOTICES.md`, `SPEC.md`, `memory/`) and link back.

## Memory

`memory/` is the agent's second brain for this project. People rarely read it. It exists because agent-local memory (such as Claude's auto-memory) is invisible to other agents, machines, and developers, and because a log forces a reader through history to find a fact.

- English only. Free format inside files; no frontmatter required.
- `memory/README.md` is the index: one line per file with a short hook.
- One topic per file. Correct facts in place, and delete facts that turn out wrong.
- Good content: build and tooling quirks, approaches that failed and why, where things live, non-obvious behavior of dependencies, the user's working preferences for this project.
- If a fact belongs to `NOTICES.md`, `SPEC.md`, or a guide, link to it instead of copying it.
- No secrets, credentials, or personal details.
- In memory history mode, `memory/` replaces the log: record what a future session must know, not what happened when.

## Briefs and guides

A **brief** answers "how does this work?" or "what was done?" for a person who asked. Write it for that reader: clear structure, a logical order, no filler. It need not be short. Create one only on request, set `type: brief`, and link it from `STATE.md` or the relevant milestone when it stays relevant.

A **guide** is a reusable procedure for people and agents. Prefer a guide over a long notice; link it from `NOTICES.md` or `README.md` when that helps.

## Size limits

- `STATE.md`: about 40 lines. When it grows, move detail into the document that owns it and link to it.
- `TODO.md`: at most three levels of nesting; one line per item; remarks go in the final `Notes` list.
- Index lines (`SPEC.md` index, `PROJECT_LOG.md` index, `memory/README.md`, `Open notes`): one line each.

## State root and versioning

Settle versioning once, with the user, and record it in the `Project state` section of the agent instructions.

- **Versioned, `docs/` free:** use `docs/`.
- **Versioned, `docs/` holds public documentation:** use `.project_state/`; it may link to public pages in `docs/`.
- **Hidden:** use `.project_state/` and add a line `/.project_state/` to `.git/info/exclude`. The exclusion is local to the clone and is not shared. To keep history of hidden state, run `git init` inside `.project_state/`; the outer repository ignores it because the folder is excluded. Hidden state may link out to versioned files; versioned files never link in.

`IDEA.md` follows the same decision. If the user wants only the idea private, exclude just that file.
