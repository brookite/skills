---
name: manage-temporary-files
description: "Create, use, and clean up temporary files and directories during a Codex session. Use only when running in Codex, and only when the task needs real scratch space: several files or a working directory for intermediate artifacts, extracted data, generated diagnostics, transient downloads, or caches that are not project deliverables. Do not use in Claude Code or any other agent that provides its own scratch directory. Prefer a project-local .tmp directory, keep it out of Git through .git/info/exclude, and fall back to the operating system's standard temporary directory when project-local temporary storage is unavailable."
compatibility: "Designed for Codex only; other agents provide their own scratch directory and should not use it."
---

# Manage Temporary Files

Keep transient work separate from project sources and final deliverables. Track every temporary path created during the session so it can be cleaned safely.

## Applicability

This skill is written for Codex, which does not assign a per-session scratch directory. Use it only when running in Codex. Other agents, such as Claude Code, designate their own scratch or temporary directory; in them, follow that mechanism and do not apply this skill, in particular do not create `.tmp` or change any ignore rules.

If the Codex session explicitly designates a scratch directory for the task, use that directory and skip the project-local `.tmp` and ignore-rule steps below. The safety and cleanup rules still apply.

For a single short-lived file, skip the subdirectory ceremony: create it with the system temporary-file mechanism (see below), use it, and delete it.

## Select The Location

Identify the project root before creating temporary files. Prefer the applicable repository or workspace root rather than an arbitrary current subdirectory.

Use locations in this order:

1. `<project-root>/.tmp/` when a writable project root exists.
2. The operating system's standard temporary directory when `.tmp` cannot be created, written, or safely used.

Treat permission errors, a read-only project, path conflicts, policy restrictions, insufficient space, or `.tmp` being an unsafe symlink as reasons to use the system temporary directory. Do not weaken permissions or bypass sandbox restrictions to force use of `.tmp`.

Create a uniquely named session or task subdirectory inside the selected location. Include a recognizable task label plus a collision-resistant suffix when practical. Keep all related intermediate files inside that subdirectory instead of mixing them directly into `.tmp`.

Do not place final user deliverables in temporary storage. Move or create anything the user must retain in an appropriate persistent project path before cleanup.

## Keep .tmp Out Of Git

Do this only when using the project-local `.tmp` inside a Git worktree, before creating the directory. Do nothing outside a Git worktree.

Use the worktree root's `.tmp`. If `git check-ignore -q .tmp/` (run from the worktree root) shows it is already ignored by any rule, change nothing. Otherwise ignore it with the first option that works:

1. Preferred: add `/.tmp/` to the repository's local exclude file, `.git/info/exclude`. Resolve its path with `git rev-parse --git-path info/exclude`, which is correct in linked worktrees and for `.git` files. Create the file or its directory if missing, append the rule on its own line, and keep existing content. This keeps the change out of the project's tracked files, but it is local to this clone.
2. Fallback: when the exclude file cannot be written (for example, the sandbox protects `.git`), add `/.tmp/` to the worktree root's `.gitignore`, preserving its formatting and content, and creating it if it does not exist. This is a tracked change, so report it in the final response.

Either ignore rule is persistent project hygiene, not a temporary artifact: do not remove it during cleanup.

## Use System TEMP As Fallback

Use the runtime's platform-independent temporary-file mechanism rather than hard-coding a path or reading an operating-system-specific environment variable. In a shell, prefer `mktemp -d` (or `mktemp` for one file). In Python, prefer `tempfile.TemporaryDirectory()` or `tempfile.NamedTemporaryFile()`, which also handle cleanup.

Still use a unique task-specific directory or file within system TEMP. Record its exact path for cleanup. Never assume that the entire shared system temporary directory belongs to the current task.

## Work Safely

- Create only the temporary paths needed for the task.
- Avoid secrets in temporary files when possible. Restrict access appropriately if sensitive transient data is unavoidable.
- Do not follow unexpected symlinks during creation or cleanup.
- Do not overwrite or delete a pre-existing file merely because it is located under `.tmp`.
- Keep a clear distinction between paths created by this session and paths that were already present or may belong to another process.

## Clean Up

Clean temporary artifacts as soon as the operation that needs them is complete; do not wait until the end of a long session unnecessarily.

During cleanup:

1. Remove files and directories created by the current session.
2. Remove the session-specific directory after verifying it contains no unrelated files.
3. Remove the project `.tmp` directory only when it is empty and was created by the current session.
4. Leave pre-existing or concurrently created content untouched.
5. Apply the same ownership rules to system TEMP fallback paths.

Before any recursive deletion, verify the resolved target path exactly matches the recorded session-specific path and is not the project root, `.tmp` parent, system TEMP root, filesystem root, or another broad directory. Prefer scoped cleanup mechanisms such as Python temporary-directory context managers when available.

If cleanup fails or an artifact must be retained for debugging or follow-up work, report its exact path and the reason. Never claim cleanup succeeded without verifying that the intended paths are gone.

## Report Material Outcomes

Normally omit uneventful temporary-file mechanics from the final response. Report them when `.gitignore` changed, system TEMP fallback was required, cleanup was incomplete, or retained temporary artifacts matter to the user's next step.
