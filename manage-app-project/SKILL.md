---
name: manage-app-project
description: Maintain implementation context and project documentation for personal software application projects. Use when resuming or handing off multi-session work in an application codebase; when reconstructing project state across sessions or developers; when saving an approved plan with its specification; or when creating and synchronizing README.md, docs/IDEA.md, docs/SPEC.md, specs, plans, project log, notices, user guides, and optional milestone or backlog trackers. Do not use for trivial one-off edits, non-application projects, or documentation work unrelated to an application codebase.
---

# Manage an application project

Treat the repository, its code, tests, history, and project documents as one shared project memory. Use this skill to restore an agent's understanding of the project reliably between sessions, then to keep that memory accurate for the next session or developer. Optimize first for reliable handoff and second for a clear specification for users and developers.

Write project documents in English unless the user or repository explicitly requires another language. Preserve an established project language instead of translating documents incidentally.

## Scale the process to the task

Do not run the full process for every request. Skip it for trivial one-off edits (a typo, a single-line fix, a question about the code) unless the user asks for documentation or handoff.

For a small project, a lightweight setup is enough: `README.md`, `docs/PROJECT_LOG.md` with `Current state`, and optionally `docs/SPEC.md`. Add other documents only when the project's size or complexity makes them pay for themselves. Respect the project's existing documentation conventions and do not impose this structure on a project that already works differently.

## Start a work session by restoring context

For non-trivial work, do not begin implementation from a single prompt or one document in isolation. First build a concise, evidence-based view of the project. Read only what exists and what the task needs:

1. Locate the repository or workspace root and read applicable agent instructions.
2. Inspect the working tree before editing. Preserve unrelated user changes and identify unfinished work.
3. Inventory the application structure, manifests, build configuration, tests, and documentation. Locate at least:
   - `README.md`;
   - `docs/IDEA.md` and `docs/SPEC.md`;
   - `docs/specs/` or `docs/superpowers/specs/`; `docs/plans/` or `docs/superpowers/plans/`; and `docs/guides/`;
   - `docs/MILESTONES.md` or `docs/BACKLOG.md`, if the project keeps a tracker;
   - `docs/PROJECT_LOG.md`, `docs/logs/`, and `docs/NOTICES.md`.
4. Read the documents in this order when present: `IDEA.md`; `PROJECT_LOG.md` (start with `Current state`; if it is an index, read the latest linked daily log and any entry relevant to active work); the milestone or backlog tracker; `SPEC.md` and linked specifications; active plans; `NOTICES.md`; then the user-facing `README.md` and relevant guides.
5. Inspect recent version-control history and the implementation paths named by active specifications and plans. Check tests or other verification evidence before accepting an implementation claim.
6. Reconcile documents with the code. Record contradictions, stale links, undocumented behavior, and uncertain claims. Treat executable behavior and current verification as evidence of what exists, but do not silently redefine intended behavior when the specification differs.
7. State the recovered current phase, implemented capabilities, active work, constraints, relevant uncommitted changes, and the next concrete task before making substantial changes.

When establishing or repairing project documentation, add a short statement in the applicable `AGENTS.md`, `CLAUDE.md`, or `docs/SPEC.md` that names `manage-app-project` and says it is used to organize agent work and restore project context between sessions. Prefer an existing agent-instruction file; use the specification only when it is the project's established place for agent workflow guidance. Do not duplicate the statement across files without a project-specific reason.

If core documents are missing, recover what can be proven from code, tests, history, and the user's request. Mark uncertainty explicitly; do not invent product decisions merely to complete a template.

## Optionally keep a project tracker

A tracker is optional. Create and maintain one on your own initiative when the project has enough staged or deferred work to justify it; do not ask the user for permission, and do not create one for a project whose work fits in the plan and `Current state`. Once a tracker exists, keep it current as part of normal work.

Determine whether the application is still implementing its MVP:

- During MVP implementation, use `docs/MILESTONES.md`. Give each stage a stable identifier (`M1`, `M2`, and so on), a short outcome-oriented title, a concise explanation of why it is needed, and an explicit state. Clearly identify the current stage.
- After the MVP is implemented, use `docs/BACKLOG.md` for expected future changes. Keep exactly the useful sections:
  - `Enhancements` for small improvements expected in the near future.
  - `Future stages` for large feature stages that require their own discovery, specification, and planning.

Do not maintain two competing sources of current priorities. When the MVP transition occurs, preserve useful milestone history, move unfinished future work to the backlog, and make the active tracker unambiguous. Do not delete historical material without authorization; archive or clearly mark it superseded when preservation matters.

## Keep each document responsible for one concern

Use [references/project-documents.md](references/project-documents.md) when creating, restructuring, or substantially updating project documents. Follow these ownership boundaries:

- `docs/IDEA.md`: informal entry point describing the idea, motivation, rough direction, and possible technical choices. It is not normative. When creating a new Git repository, add this path to `.git/info/exclude` unless the user intends to share and version the idea; explain that this exclusion is local to one clone.
- `docs/SPEC.md`: normative, project-wide specification. Keep it precise and testable. When it becomes large, move bounded topics to `docs/specs/` or `docs/superpowers/specs/` and link them from `SPEC.md` as the specification index.
- `docs/specs/` or `docs/superpowers/specs/`: focused normative specifications for features, subsystems, interfaces, or cross-cutting behavior.
- `docs/plans/` or `docs/superpowers/plans/`: implementation plans derived from accepted specifications. Plans describe how to deliver work, not what the product means.
- `docs/PROJECT_LOG.md`: durable handoff memory with `Log` and `Current state` sections. For a small project, append dated, material events to `Log`. For a large project with many stages or complex logic, make `Log` an index to `docs/logs/YYYY-MM-DD.md`: each index entry must link to its daily file and summarize its contents in one sentence. Rewrite `Current state` so it remains a concise snapshot rather than a second history.
- `docs/logs/YYYY-MM-DD.md`: daily detailed handoff record used only when `PROJECT_LOG.md` is an index. Record that day's material implementation, specification, decision, verification, blocker, and next-step details without duplicating the snapshot in `Current state`.
- `docs/NOTICES.md`: non-obvious accepted constraints, deliberate limitations, compatibility caveats, and tradeoffs that must not surprise a future developer. Do not use it as a task list or generic issue dump.
- `README.md`: concise user-facing description, setup, usage, and tutorials. Avoid session history and internal planning detail.
- `docs/guides/`: optional, task-focused user guides that would make the README too long.

Create only documents that serve the current project. Empty directories and placeholder files reduce trust.

Use the project's established specifications and plans location. Do not create duplicate active documents across the standard and `docs/superpowers/` paths; if both exist, follow their documented ownership and links.

## Track specification and plan state

Specifications and plans may use YAML frontmatter. It is optional: add it when the repository benefits from machine-readable handoff state, and keep field names consistent across the project. Track:

- whether the document is active, archived, or superseded;
- relative links to the replacement document or documents when it is superseded;
- whether implementation is not started, in progress, or complete;
- optionally, progress as quoted `N/M`, where `N` is completed stages or tasks and `M` is the total; derive it from the plan's task checkboxes rather than keeping a separate count, and omit it when the document has no explicit task list;
- relative links from the document to implementation modules, directories, packages, or files.

Use `archived` for a retained document that is no longer active and has no direct replacement. Use `superseded` when another specification or plan replaces it, and require `superseded_by` to identify the replacement with paths relative to the superseded document. Never mark a document complete solely because its prose is finished. Confirm that the described implementation and relevant verification exist. Archive completed plans and mark replaced plans or specifications as superseded rather than letting them appear active.

## Work from specification to verified code

When preparing a plan, including in Plan mode, keep it in the planning interface or conversation while it is under review. Approval of the plan alone is not authorization to implement it. After approval, perform this documentation handoff before any implementation:

1. Save the approved plan in the project's established plan directory. If no location is established, use `docs/superpowers/plans/` when that directory exists; otherwise use `docs/plans/`. Follow the project's naming and metadata conventions.
2. Create or update the governing specifications in `docs/SPEC.md` and, when needed, the established `docs/specs/` or `docs/superpowers/specs/` directory. Capture accepted requirements and acceptance criteria, link the plan to its specifications, and follow [references/project-documents.md](references/project-documents.md). Reuse existing specifications when they already cover the approved work; do not turn unresolved proposals into accepted requirements.
3. Record the approval and saved document links in the project log. Refresh `Current state` to show that the plan is approved and implementation is awaiting the user's decision. Preserve actual implementation status and progress; for new, unimplemented work, use `not-started` and `"0/N"` when the project uses frontmatter.
4. Report the saved document paths, stop, and ask the user whether to implement the plan now or defer implementation. Explain that this skill requires a separate implementation decision after the documentation handoff. Wait for the answer before starting implementation. If the user has already explicitly authorized implementation as well as approving the plan, complete the documentation handoff first, then proceed without asking for the same authorization again.

If the active mode forbids file edits, wait until edits are permitted, then complete this handoff before implementation. Do not claim the documents were saved while they exist only in the planning interface or conversation. If implementation is deferred, keep the approved documents available for a later session and record the deferral in the project log and `Current state`.

For each implementation task:

1. Identify the governing specification, active plan, milestone or backlog item, and notices.
2. Resolve material ambiguity in intended behavior before encoding it in code. Update the specification when the product contract changes.
3. Implement the smallest coherent slice and add or update verification appropriate to the codebase.
4. Compare the result with acceptance criteria, relevant specs, and documented limitations.
5. Update document state and progress only from verified results. Repair affected relative links.
6. Record material work in the project log and refresh `Current state` with the actual phase, working capabilities, active work, known blockers, verification status, and next step. If `PROJECT_LOG.md` is an index, update that day's `docs/logs/YYYY-MM-DD.md` and add or update one linked, one-sentence index entry; otherwise append a concise event directly to `PROJECT_LOG.md`.
7. Update `NOTICES.md` only when a durable, non-obvious constraint or tradeoff was introduced or changed.
8. Update `README.md` or a guide when user-visible setup or behavior changed.

Avoid duplicating the same requirement across several files. Link to the authoritative document and summarize only the context needed locally.

## Leave a handoff-ready state

Before ending a session:

1. Inspect the final working tree and distinguish completed changes from pre-existing or unfinished changes.
2. Run relevant tests, linters, builds, or focused checks; record what passed, failed, or was not run.
3. Ensure active specs and plans have accurate status, progress, and implementation links.
4. If the project keeps a tracker, ensure it identifies the current milestone or prioritized backlog work.
5. Refresh `PROJECT_LOG.md` so another developer can resume without reconstructing the session from chat. When it is an index, also ensure the current `docs/logs/YYYY-MM-DD.md` file is accurate and linked with a one-sentence description.
6. Surface contradictions, blockers, assumptions awaiting confirmation, and the single best next action.

Do not claim a clean handoff when the code, plan state, `Current state`, and any tracker disagree.
