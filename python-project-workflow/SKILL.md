---
name: python-project-workflow
description: "Develop, modify, debug, review, and verify Python projects and standalone Python scripts. Use when working with .py files or Python repositories, especially projects managed by uv or configured through pyproject.toml, and when Ruff linting and formatting, type checking with ty or the project's checker, Python-version-aware implementation, or type annotations are required."
---

# Python Project Workflow

Inspect the repository before choosing commands or implementation details. Respect the project's established toolchain, configuration, and conventions: the defaults in this skill apply only where the project defines nothing.

## Scale The Process To The Task

For a small edit (a few lines in existing files, a bug fix, a rename), keep the process light:

- Read only the configuration the edit depends on: tool settings in `pyproject.toml` or equivalent, the target Python version, and how the project runs its tools.
- Run Ruff and the type checker on the touched files only.
- Run tests only when directly relevant tests exist.
- Report in one or two lines: which checks ran, their results, and anything not run.

Use the full process below for new modules or projects, multi-file changes, dependency or configuration changes, and whenever the user asks for verification or review.

## Discover The Project

Read the applicable agent instructions and inspect at least:

- `pyproject.toml`, `uv.lock`, `.python-version`, and nearby tool configuration files.
- `requires-python`, dependency groups, build-system settings, and package layout.
- `[project.scripts]` and tool-specific user scripts or tasks declared anywhere in `pyproject.toml`.
- Existing Ruff, formatter, and type-checker configuration.
- README, CI, Makefile, and project scripts when they define the intended development commands.

Use project-defined scripts when they represent the requested workflow. Do not bypass meaningful project settings with generic commands.

Determine the target Python version in this order:

1. Explicit user or applicable project instructions.
2. `project.requires-python`, `.python-version`, uv configuration or lock metadata, then CI/runtime configuration.
3. The interpreter selected by the established project environment.

Base syntax, standard-library APIs, typing syntax, and compatibility decisions on that version. When the project instructions do not declare another target, use all appropriate features available in the detected version rather than coding for older Python versions unnecessarily. If version signals conflict, identify the effective runtime before editing.

## Choose The Environment

Treat `uv.lock`, a `[tool.uv]` section, or established repository commands using `uv` as evidence that uv manages the project. In a uv-managed project:

- Use `uv sync`, `uv run`, `uv add`, and other uv commands instead of invoking `pip`, environment executables, or alternative dependency managers directly.
- Honor uv dependency groups, extras, indexes, sources, environments, and Python selection from `pyproject.toml` and related files.
- Run project tools and scripts through `uv run`, including Ruff, the type checker, tests, and declared entry points.
- Update `pyproject.toml` and `uv.lock` together when dependency changes are in scope.

If the repository uses another explicit environment manager (Poetry, PDM, Hatch, conda, an existing virtual environment, and so on), follow that project configuration.

A standalone script has no project metadata and no established managed environment. Do not introduce uv merely because Python is present. Before choosing an environment for a new standalone script, ask the user which they want, offering:

- the globally available `python` with globally installed packages (suggest this as the default);
- `uv run --script` with PEP 723 inline metadata;
- a dedicated virtual environment.

Skip the question when the user already stated a preference, or when the script lives inside an existing project (then follow that project). If the user cannot be asked, use the global `python`. Do not create a virtual environment, dependency manifest, lockfile, or inline metadata unless the user chose it. In a global environment, invoke tools directly.

If a required tool is not available in the selected environment, do not install it silently. Ask before adding it to a project's dependencies or installing it globally. In a project that already uses uv, running it ephemerally with `uvx` is acceptable. Otherwise report the check as not run, with the reason.

## Write Typed Python

- Annotate every new Python file completely.
- In modified files, add accurate annotations to everything you add or change, plus whatever the type checker needs to check that change soundly. Annotate functions, methods, parameters, return values, and structurally significant variables so the checker can infer precisely.
- Do not expand into an unrelated repository-wide or whole-module rewrite unless requested.
- Prefer precise types, protocols, generics, typed mappings, and explicit narrowing over `Any`, broad casts, blanket ignores, or assertions that only silence the checker.
- Preserve runtime behavior and use version-appropriate typing features.

## Run Ruff

Resolve Ruff configuration in this order:

1. Project configuration in `pyproject.toml`, `ruff.toml`, or `.ruff.toml`.
2. This skill's bundled `ruff.toml` when the project has no Ruff configuration.

Resolve the fallback file relative to this `SKILL.md`, not relative to the target project's working directory. Its path is `<skill-directory>/ruff.toml`. Verify that the bundled file exists before using it; if it is missing or invalid, report that configuration is unavailable rather than silently using Ruff defaults. Add `--config "<skill-directory>/ruff.toml"` only when using the fallback, and also pass `--target-version pyXY` with the detected target version, because the bundled file's own `target-version` is only a last-resort default.

For uv projects, prefix the following commands with `uv run`. For standalone scripts or global environments, invoke `ruff` directly.

Run Ruff after implementation:

```bash
ruff check --fix PATHS
ruff format PATHS
ruff check PATHS
```

Use the project's intended paths or the smallest complete affected scope.

- Lint and import order: Ruff applies the rules the active configuration selects. Do not force extra rules, such as import sorting, onto a project whose configuration does not select them. If the project uses a separate tool for that purpose (for example isort), run that tool instead.
- Formatting: use the project's established formatter. If the project configures another formatter (Black, for example), run it instead of `ruff format`. Otherwise use `ruff format`. Format only files you created or modified. If formatting would rewrite substantial unrelated code in an existing file, skip it for that file and say so in the report.
- Let Ruff apply the safe fixes it can perform before analyzing those findings manually, and review the diff after automatic fixes.
- If Ruff leaves violations, analyze and correct the underlying code manually, then repeat until the final `ruff check` passes. Do not hide findings with `noqa`, rule suppression, or configuration changes unless the finding is genuinely intentional and the exception is narrowly justified.

## Run The Type Checker

Run the type checker only after Ruff passes.

Use the project's established command or configured checker with its existing settings and mode. Never relax project settings or change checker configuration just to select a mode.

If the project has no established type-checking workflow, use ty:

```bash
ty check PATHS
```

Resolve ty configuration like Ruff's: use the project's `ty.toml` or `[tool.ty]` in `pyproject.toml` when present; otherwise use this skill's bundled `<skill-directory>/ty.toml`. Verify that the bundled file exists, then add `--config-file "<skill-directory>/ty.toml" --python-version X.Y` with the detected target version. If the file is missing or invalid, report that configuration is unavailable instead of silently using ty defaults.

If ty is unavailable and Pyright is already available in the selected environment, use `pyright PATHS` as the fallback. Prefix these commands with `uv run` in uv-managed projects.

Analyze every reported error and fix the code or annotations yourself. Do not use `Any`, casts, ignores, exclusions, or relaxed checker settings merely to make the check pass. Repeat until the affected scope passes.

## Verify And Report

After Ruff and the type checker, run the relevant project tests or user-defined verification scripts through the selected environment. In the final response, state:

- The detected Python version and environment strategy.
- Which project scripts and tool configurations governed the work.
- The Ruff (check and format), type-checker, and test commands run and their results.
- Any check not run, with the concrete reason.

For a small edit, shorten this to the checks run, their results, and anything not run.
