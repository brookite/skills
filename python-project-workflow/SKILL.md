---
name: python-project-workflow
description: "Develop, modify, debug, review, and verify Python projects and standalone Python scripts. Use when working with .py files or Python repositories, especially projects managed by uv or configured through pyproject.toml, and when Ruff linting, import sorting, Pyright type checking, Python-version-aware implementation, or type annotations are required."
---

# Python Project Workflow

Inspect the repository before choosing commands or implementation details. Preserve the project's established toolchain and conventions.

## Discover The Project

Read the applicable agent instructions and inspect at least:

- `pyproject.toml`, `uv.lock`, `.python-version`, and nearby tool configuration files.
- `requires-python`, dependency groups, build-system settings, and package layout.
- `[project.scripts]` and tool-specific user scripts or tasks declared anywhere in `pyproject.toml`.
- Existing Ruff and Pyright configuration.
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
- Run project tools and scripts through `uv run`, including Ruff, Pyright, tests, and declared entry points.
- Update `pyproject.toml` and `uv.lock` together when dependency changes are in scope.

Do not introduce uv merely because Python is present. For a standalone script without project metadata or an established managed environment, use the globally available `python` and globally installed pip packages. Invoke tools directly in that environment. Do not create a virtual environment, dependency manifest, or lockfile unless the user asks for project setup or isolation is necessary and approved.

If the repository uses another explicit environment manager, follow that project configuration while retaining the Ruff, Pyright, and annotation requirements below.

## Write Typed Python

- Require type annotations in every Python file within the requested or verification scope; do not consider an untyped Python file complete.
- Add accurate annotations to every new or modified Python file. Annotate functions, methods, parameters, return values, and structurally significant variables so Pyright can infer precisely.
- Bring unannotated code in the task's affected scope up to the same standard when needed for sound type checking. Do not expand into an unrelated repository-wide rewrite unless requested.
- Prefer precise types, protocols, generics, typed mappings, and explicit narrowing over `Any`, broad casts, blanket ignores, or assertions that only silence the checker.
- Preserve runtime behavior and use version-appropriate typing features.

## Run Ruff

Resolve Ruff configuration in this order:

1. Project configuration in `pyproject.toml`, `ruff.toml`, or `.ruff.toml`.
2. This skill's bundled `ruff.toml` when the project has no Ruff configuration.

Resolve the fallback file relative to this `SKILL.md`, not relative to the target project's working directory. Its path is `<skill-directory>/ruff.toml`. Verify that the bundled file exists before using it; if it is missing or invalid, report that configuration is unavailable rather than silently using Ruff defaults.

For uv projects, prefix the following commands with `uv run`. For standalone scripts or global environments, invoke `ruff` directly. Add `--config "<skill-directory>/ruff.toml"` only when using the fallback configuration.

Run Ruff after implementation:

```bash
ruff check --fix PATHS
ruff check --select I --fix PATHS
ruff check PATHS
```

Use the project's intended paths or the smallest complete affected scope. Ruff owns all safe fixes it can perform, including import ordering: let it apply them before manually analyzing those findings. Review the diff after automatic fixes. If Ruff leaves violations, analyze and correct the underlying code manually, then repeat Ruff until it passes. Do not hide findings with `noqa`, rule suppression, or configuration changes unless the finding is genuinely intentional and the exception is narrowly justified.

## Run Pyright

Run Pyright only after Ruff passes. Use `typeCheckingMode = "standard"`. Preserve other relevant project Pyright settings, but set or update this mode in `[tool.pyright]` or `pyrightconfig.json` when necessary so the actual check runs in standard mode.

Use the established project command when one exists. Otherwise run:

```bash
pyright PATHS
```

Prefix it with `uv run` in uv-managed projects. Analyze every reported error and fix the code or annotations yourself. Do not use `Any`, casts, ignores, exclusions, or relaxed checker settings merely to make the check pass. Repeat Pyright until the affected scope passes.

## Verify And Report

After Ruff and Pyright, run the relevant project tests or user-defined verification scripts through the selected environment. In the final response, state:

- The detected Python version and environment strategy.
- Which project scripts and tool configurations governed the work.
- The Ruff, Pyright, and test commands run and their results.
- Any check not run, with the concrete reason.
