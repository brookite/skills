---
name: manage-app-project
description: Maintain the project state of software application projects so work can be resumed and handed off between sessions, agents, and developers. Use when resuming or handing off multi-session work in an application codebase; when the user asks to write a handoff, record a finding, save an approved plan or specification, explain how something works, or update project state, TODO, backlog, milestones, notices, or memory; when a repository contains IDEA.md, STATE.md, TODO.md, PROJECT_LOG.md, NOTICES.md, milestones/, notes/, or a .project_state/ folder; or when setting up or migrating such a structure. Do not use for trivial one-off edits, non-application projects, or public documentation unrelated to project state.
---

# Manage an application project

Treat the repository, its code, tests, history, and project state as one shared memory. Use this skill to restore an agent's understanding of the project between sessions and to keep that state accurate for the next session, agent, or developer. Optimize first for reliable handoff and second for a clear specification.

## Principles

- **One home per fact.** The project state is a linked set of files without duplication. Every fact lives in the one document that owns it; other documents link to it with relative Markdown links. Index files (`STATE.md`, `TODO.md`, an index `SPEC.md` or `PROJECT_LOG.md`, `memory/README.md`) stay short. When something needs explaining, create a file in the folder meant for it and link to it.
- **A menu, not a scaffold.** Create a file or folder only when it has content. Empty placeholders reduce trust.
- **Respect existing conventions.** Do not impose this structure on a project that works differently. Offer to adapt it when that would clearly help, and adapt it when the user asks.
- **Keep state current as you work.** When a change affects a document, update the document in the same piece of work. When you cannot, mark it `needs_updating: true` with a `reason`.
- **Do not hide ambiguity.** Estimate the size of the work yourself and plan within the user's stated constraints. When the request is ambiguous, underspecified, or larger than those constraints allow, ask before deciding and offer concrete options. Do not ask permission for routine upkeep of state documents.
- **Scale the process.** Skip it for trivial one-off edits (a typo, a single-line fix, a question about the code) unless the user asks for documentation or a handoff.

Write state documents in English unless the user's instructions require another language, and preserve an established project language. Frontmatter keys and values stay in English, and `memory/` is always in English, whatever the document language.

## Find or set up the state root

The state root is `docs/` or `.project_state/`. Recognize it by `STATE.md`, or by `PROJECT_LOG.md` in projects that predate this layout. Read the agent instruction files first (`AGENTS.md`, `CLAUDE.md`, and their local variants): they may already name the state root, layout, and constraints.

### Projects without state

If nothing in the project mentions a state (no `STATE.md`, `PROJECT_LOG.md`, or `IDEA.md`, and no `Project state` section or mention of this skill in the agent instructions), work without the structure. Do the task; do not create state documents or ask setup questions up front.

Later, at a natural moment, offer the setup once, in one unobtrusive line: for example when the work clearly spans sessions, when a session ends with unfinished work, or when the user asks for a handoff, a saved plan, or a recorded finding. Do not repeat the offer in the same session after the user declines. If the user declines while asking for a handoff, ask where it should go instead.

`IDEA.md` at the repository root or in a state root without `STATE.md` counts as a mention: treat it as the start of a new project and go through the setup without waiting. `IDEA.md` is informal and not normative. Leave it where the user put it, or move it into the state root with their agreement, and keep it hidden whenever the rest of the state is hidden or the user wants the idea private.

### Set up the state

When the user accepts the setup, or the project starts from `IDEA.md`:

1. Ask everything in one round of questions, each with a recommendation: whether to version the state in git (skip this when the project is not a git repository), which layout fits (see [Choose a layout](#choose-a-layout), based on your inventory of the project), and, when the project has neither `AGENTS.md` nor `CLAUDE.md`, whether to create `AGENTS.md`.
   - **Versioned:** use `docs/`, or `.project_state/` when `docs/` holds the project's public documentation.
   - **Hidden:** use `.project_state/` and add it to `.git/info/exclude`. Explain that the exclusion applies only to this clone. Offer to initialize a separate git repository inside the hidden root so its history is kept.
2. If the project already plans work in another format (a `TODO.md` at the repository root, `ROADMAP.md`, `CHANGELOG.md`, decision records, another tool's plans), list what you found and offer to keep it in place or move it into the state, as [references/migration.md](references/migration.md) describes.
3. Create only the initial documents that have content: `STATE.md` from what the code, tests, and history prove, with uncertainty marked; `TODO.md` only with tasks the user named or confirmed; `SPEC.md` only on request or from `IDEA.md`.
4. Record the setup as described below.

Hidden state may link to public `docs/`; public documents never link into hidden state.

## Choose a layout

Pick the smallest layout that fits, propose it to the user in one line with the reason, and grow it when the project outgrows it. Paths are relative to the state root; [references/layout.md](references/layout.md) defines every file and folder.

| Layout | Fits | Uses |
| --- | --- | --- |
| Minimal | Small application, a few sessions | `STATE.md`, `TODO.md`; when needed `SPEC.md`, `NOTICES.md`, `notes/` |
| Standard | Personal application over many sessions | Minimal plus `PROJECT_LOG.md` with entries inline, `BACKLOG.md`, `milestones/`, `notes/`, `guides/`, `briefs/`, `memory/` when needed, and `SPEC.md` as a single file when needed |
| Extended | Large or long-lived application, complex logic, many stages, or a team | Standard plus `plans/`, `specs/`, `logs/`; `SPEC.md` becomes an index of `specs/` and `PROJECT_LOG.md` an index of `logs/` |

Independently of the layout, choose a history mode: no log (git history and `STATE.md` are enough; the Minimal default), a project log (the Standard and Extended default), or `memory/` instead of a log when topical knowledge matters more than chronology. In Extended, use `superpowers/plans/` and `superpowers/specs/` instead of `plans/` and `specs/` when the project already uses them; never keep active duplicates in both. `README.md` stays at the repository root, user-facing and outside the state.

## Record the setup

Add a short `Project state` section to the project's agent instruction file, preferring an existing `AGENTS.md`, then `CLAUDE.md`. It names `manage-app-project`, the state root and whether it is versioned, the layout and history mode, the document language, and any other constraints the user set for the state. See the template in [references/templates.md](references/templates.md). When the state is hidden but the instruction file is versioned, put the section in a local instruction file that is also excluded from git (for example `CLAUDE.local.md`), or at the top of `STATE.md`, so the versioned file does not reveal hidden state. When the project has no instruction file and the user declined to create one, put the section at the top of `STATE.md`. Update the section when the layout or constraints change.

If you keep your own memory outside the project (such as Claude's auto-memory), store project facts in the project state and keep only a pointer to this project's state root in your own memory. Never copy secrets or personal details into the project state.

## Restore context at the start of a session

For non-trivial work, build an evidence-based view of the project before changing it. Read only what exists and what the task needs:

1. Locate the repository root and read the applicable agent instructions, including the `Project state` section.
2. Inspect the working tree before editing. Preserve unrelated user changes and identify unfinished work.
3. Inventory the application structure, manifests, build configuration, tests, and `README.md`.
4. Read the state in this order: `STATE.md`; the current milestone; `TODO.md`; the active plans and specifications linked from `STATE.md` (through the `SPEC.md` index when there is one); `NOTICES.md`; `memory/README.md` and the memory files relevant to the task; the latest log entry or daily log; open notes linked from `STATE.md`. Read `IDEA.md`, `BACKLOG.md`, guides, and briefs when the task needs them.
5. If the project predates this layout, migrate lazily as described in [references/migration.md](references/migration.md).
6. Inspect recent history and the implementation paths of active documents. Check tests or other verification evidence before accepting an implementation claim.
7. Reconcile documents with the code. Record contradictions, stale links, and undocumented behavior. Treat executable behavior as evidence of what exists, but do not silently redefine intended behavior when the specification differs; ask which one is right.
8. Before substantial changes, state the recovered phase, current milestone, working capabilities, active work, constraints, relevant uncommitted changes, and the next concrete task.

If core documents are missing, recover what can be proven from code, tests, history, and the user's request. Mark uncertainty explicitly; do not invent product decisions to fill a template.

## Keep document metadata consistent

Specifications, plans, notes, milestones, briefs, guides, and daily logs may carry YAML frontmatter; index files and `memory/` do not need it. Follow [references/frontmatter.md](references/frontmatter.md) for fields, values, and examples. The rules that matter most:

- `status` follows `draft` → `awaits_approval` → `awaits_implementation` → `implementing` → `awaits_testing` → `awaits_feedback` → `done`. `superseded` requires `superseded_by`; `rejected` and `delayed` require a `reason`.
- Never set `done` because the prose is finished. Confirm that the implementation and its verification exist.
- Derive `progress: "N/M"` from the document's checkboxes rather than keeping a separate count.
- Set `archive: true` on retained documents that are no longer active, and leave them in place so links keep working.
- Write every path relative to the document that contains it.

## Update the state on events

| Event | Update |
| --- | --- |
| Plan approved | Follow [Work from specification to verified code](#work-from-specification-to-verified-code). |
| Verified task completed | Plan checkbox, `progress`, and `commits`; the `TODO.md` checkbox; `STATE.md` if the focus changed; history. |
| The user asks for a handoff | One note `notes/<topic>.md` with what was done, findings, open questions, and next steps (an approved plan goes where plans go instead). Link it under `Open notes` in `STATE.md` and give the user the path. |
| Finding or bug | `notes/<topic>.md` with `type: finding`; link it from `STATE.md` while it needs attention. Put agent-only detail in `memory/`. |
| Durable decision or constraint | `NOTICES.md`; also the milestone's key decisions when it shapes the milestone. |
| Product contract changed | `SPEC.md` or the owning file in `specs/`. |
| Idea for later | `BACKLOG.md`. |
| Milestone started or finished | The milestone's `status`; the current milestone in `STATE.md`; `TODO.md`. |
| Non-trivial procedure worked out | `guides/` when people need it too; `memory/` when only agents do. |
| The user asks how something works or what was done | `briefs/<topic>.md`. |
| A document is stale and cannot be fixed now | `needs_updating: true` with a `reason`. |
| User-visible setup or behavior changed | `README.md` or the relevant guide. |

History means the chosen history mode: a dated entry in `PROJECT_LOG.md` (Standard); a daily file `logs/YYYY-MM-DD.md` plus a one-sentence index line in `PROJECT_LOG.md` (Extended); updated facts in `memory/` (memory mode); nothing in no-log mode. Record material events only.

## Work from specification to verified code

While a plan is under review, including in Plan mode, keep it in the planning interface or conversation. Approval of the plan is not authorization to implement it. After approval and before any implementation:

1. Save the plan. In Extended, use the established plans folder. In Minimal and Standard, save it as `notes/<topic>.md` with `type: plan`. Set `status: awaits_implementation`, `approved`, `progress: "0/N"`, and `milestone` when one applies.
2. Create or update the governing specification: `SPEC.md` in Minimal and Standard, or a file in `specs/` linked from the `SPEC.md` index in Extended. Capture accepted requirements and acceptance criteria, link the plan to them, and reuse existing specifications that already cover the work. Do not turn unresolved proposals into requirements.
3. Add a top-level item linking the plan to `TODO.md`, show the plan as active and awaiting an implementation decision in `STATE.md`, and record the approval in history.
4. Report the saved paths, stop, and ask whether to implement now or defer. If the user has already explicitly authorized implementation as well as approving the plan, proceed without asking again.

If the active mode forbids file edits, wait until edits are allowed, then complete this handoff before implementing. Do not claim documents were saved while they exist only in the conversation. If the user postpones the work, set `status: delayed` with a `reason` and reflect it in `STATE.md`.

For each implementation task:

1. Identify the governing specification, plan, milestone, `TODO.md` item, notices, and relevant memory.
2. Resolve material ambiguity in intended behavior with the user before encoding it. Update the specification when the product contract changes.
3. Implement the smallest coherent slice and add or update verification appropriate to the codebase.
4. Compare the result with the acceptance criteria and documented limitations.
5. Update the state from verified results as the event table describes, and repair affected links.

## Leave a handoff-ready state

Before ending a session:

1. Inspect the final working tree and distinguish completed, pre-existing, and unfinished changes.
2. Run relevant tests, linters, builds, or focused checks, and record what passed, failed, or was not run.
3. Make sure active specifications, plans, and notes have accurate `status`, `progress`, and `implementation_paths`.
4. Refresh `STATE.md`: current milestone, active work, verification status, blockers, open notes, and the next action. Tick finished items in `TODO.md`.
5. Update history according to the history mode.
6. Surface contradictions, blockers, assumptions awaiting confirmation, and the single best next action.

Do not claim a clean handoff while the code, document statuses, `STATE.md`, and `TODO.md` disagree.
