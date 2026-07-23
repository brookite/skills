---
name: manage-temporary-files
description: "Create, use, and clean up temporary files and directories needed during an agent session. Use whenever Codex needs scratch space, intermediate artifacts, extracted data, generated diagnostics, transient downloads, caches, or other files that are not intended to remain as project deliverables. Prefer a project-local .tmp directory, maintain Git ignore rules, and fall back to the operating system TEMP directory on Windows or Linux when project-local temporary storage is unavailable."
---

# Manage Temporary Files

Keep transient work separate from project sources and final deliverables. Track every temporary path created during the session so it can be cleaned safely.

## Select The Location

Identify the project root before creating temporary files. Prefer the applicable repository or workspace root rather than an arbitrary current subdirectory.

Use locations in this order:

1. `<project-root>/.tmp/` when a writable project root exists.
2. The operating system's standard temporary directory when `.tmp` cannot be created, written, or safely used.

Treat permission errors, a read-only project, path conflicts, policy restrictions, insufficient space, or `.tmp` being an unsafe symlink as reasons to use the system temporary directory. Do not weaken permissions or bypass sandbox restrictions to force use of `.tmp`.

Create a uniquely named session or task subdirectory inside the selected location. Include a recognizable task label plus a collision-resistant suffix when practical. Keep all related intermediate files inside that subdirectory instead of mixing them directly into `.tmp`.

Do not place final user deliverables in temporary storage. Move or create anything the user must retain in an appropriate persistent project path before cleanup.

## Maintain Git Ignore Rules

When the project is inside a Git worktree, use the worktree root's `.tmp` directory and inspect the root `.gitignore` before creating it. Ensure the root `.gitignore` contains a rule that ignores the root temporary directory:

```gitignore
/.tmp/
```

If an existing rule already ignores the same root directory, do not add a duplicate. Otherwise, add `/.tmp/` while preserving the file's formatting and existing content. Create the root `.gitignore` if it does not exist. This ignore-rule change is persistent project hygiene, not a temporary artifact, so do not remove it during cleanup.

Do not modify `.gitignore` outside a Git worktree. Do not use Git's local exclude file as a substitute for the project rule.

## Use System TEMP As Fallback

Use the platform API or environment rather than hard-coding a temporary path:

- On Linux and other POSIX systems, use `$TMPDIR` when set and valid; otherwise use the platform temporary-directory API, which commonly resolves to `/tmp`.
- On Windows, use `%TEMP%`, `$env:TEMP`, or the platform temporary-directory API such as `[System.IO.Path]::GetTempPath()`.
- In Python, prefer `tempfile.TemporaryDirectory()` or `tempfile.NamedTemporaryFile()` so platform selection and cleanup are handled correctly.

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
