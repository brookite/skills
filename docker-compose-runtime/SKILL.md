---
name: docker-compose-runtime
description: "Use when working with running Docker Compose projects: inspecting containers with Docker and Compose, reading logs, entering Linux containers, diagnosing services and dependencies, copying files, making temporary runtime changes, and deciding when changes belong in Dockerfiles, Compose files, volumes, or project source. Also adapt when the user explicitly identifies Windows containers."
---

# Docker Compose Runtime

Inspect a live Compose project primarily through Docker and Compose, then enter containers for focused diagnostics. Keep host commands portable. Assume a Linux container unless the user says it is a Windows container or runtime evidence clearly contradicts the assumption.

## Ground Rules

- Work from the directory containing the project's Compose files and use the same file set, profiles, environment, and project name as the repository workflow.
- Prefer `docker compose`; use legacy `docker-compose` only when the plugin is unavailable and the legacy client is compatible.
- Treat container-layer changes as temporary unless they affect a bind mount or are deliberately incorporated into an image.
- Do not restart, recreate, stop, remove, prune, or rebuild without user authorization or clear necessity within the requested fix.
- Before changing a container path, identify whether it is a bind mount, named volume, image layer, generated file, or runtime state.
- Never expose secrets from configuration, environment, mounts, or logs unless explicitly required and authorized.
- Prefer Docker and Compose features over reimplementing inspection with host utilities.
- Pass Docker arguments directly. Avoid host-shell pipelines and quoting tricks when Docker or Compose already exposes the needed operation.

## First Pass

Locate Compose files with platform-neutral workspace/file APIs rather than assuming host commands. Infer additional files, profiles, and the project name from repository scripts, task runners, documentation, environment configuration, and CI.

Start with:

```text
docker compose config --services
docker compose ps --all
docker compose ls
docker compose images
docker compose top
docker compose config
```

Use resolved `docker compose config` to understand services, images, commands, environment sources, ports, volumes, networks, healthchecks, and dependencies. Redact secrets before displaying resolved configuration.

If Docker is unavailable or the daemon is unreachable, distinguish among a missing CLI, missing Compose plugin, daemon/desktop not running, wrong context, and denied socket/pipe access. Do not install Docker or switch contexts without authorization.

## Select And Inspect Containers

Map services to containers and account for replicas:

```text
docker compose ps SERVICE
docker compose ps -q SERVICE
docker inspect CONTAINER_ID
docker inspect --format {{json .State}} CONTAINER_ID
docker inspect --format {{json .Mounts}} CONTAINER_ID
docker inspect --format {{json .NetworkSettings.Networks}} CONTAINER_ID
```

Pass format templates as one argument rather than relying on a particular shell's quoting. When replicas exist, target the exact container ID or Compose index and report it.

Do not infer the container OS from the host because the Docker engine may be remote. Default to Linux-container commands; switch to a Windows-container workflow only when the user explicitly says so or metadata/errors provide clear evidence.

## Logs

Begin with bounded output:

```text
docker compose logs --tail 200 SERVICE
docker compose logs --since 30m SERVICE
```

Use `--follow` only while reproducing or observing a live event. Correlate logs with health, exit code, restart count, process state, dependencies, and recent configuration changes. Prefer application timestamps, request IDs, exception names, status codes, healthcheck output, and startup markers over unbounded text filtering. Redact secrets.

## Execute Inside Containers

For a single program, prefer direct invocation:

```text
docker compose exec SERVICE <program> <arg1> <arg2>
```

Use `-T` when the execution environment has no interactive terminal. Use an interactive TTY only when interaction is genuinely needed.

For normal Linux containers, start with `sh -lc`; try `bash` or `ash` only when needed:

```text
docker compose exec SERVICE sh -lc 'pwd; id; ps aux'
docker compose exec SERVICE sh
docker compose exec SERVICE bash
docker compose exec SERVICE ash
```

Use these high-value Linux checks as a practical starting set:

```text
docker compose exec SERVICE sh -lc 'ls -la /app; find /app -maxdepth 2 -type f | head -100'
docker compose exec SERVICE sh -lc 'ps aux; df -h; mount'
docker compose exec SERVICE sh -lc 'ss -lntup || netstat -lntup'
docker compose exec SERVICE sh -lc 'getent hosts OTHER_SERVICE || nslookup OTHER_SERVICE'
docker compose exec SERVICE sh -lc 'curl -fsS -v http://OTHER_SERVICE:PORT/health'
docker compose exec SERVICE sh -lc 'tail -n 200 PATH_TO_LOG'
```

Adapt paths, service names, ports, and commands to the resolved Compose configuration. Prefer bounded output. Do not print the full environment; query only required variables and redact secrets.

If `sh`, `ps`, `curl`, `ss`, or another command is missing, do not loop through guesses. Check one likely alternative, then use an executable already present in the image, the application runtime, `docker inspect`, `docker cp`, an application endpoint, or an authorized diagnostic container. Distroless and minimal images legitimately lack common utilities.

For an explicitly identified Windows container, discover and use its available native shell and tools instead of applying the Linux commands above. Keep this as a conditional branch rather than duplicating every example.

## Files And Persistence

Before modifying a path:

1. Inspect mounts.
2. Determine whether the source exists in the workspace as a bind mount.
3. Edit the workspace copy when bind-mounted.
4. If the file exists only in the container, copy it to an explicitly chosen local path before editing.

```text
docker compose cp SERVICE:/path/in/container ./container-snapshot-file
docker diff CONTAINER_ID
```

Record the service/container ID, changed path, storage type, exact modification, and persistent equivalent.

Place durable changes appropriately:

- Application source in project files.
- Build-time packages and tools in the Dockerfile or image build.
- Runtime configuration in Compose files, environment configuration, secrets/config objects, or mounted config.
- Stateful data in its intended volume or external service, changed only with explicit care.

## Diagnostic Workflow

1. Read `ps --all` and bounded logs.
2. Inspect state, health, exit code, restart count, configured command, and image.
3. Inspect resolved mounts, networks, ports, environment sources, healthchecks, and dependencies.
4. Enter the Linux container with `sh` or run the smallest useful direct diagnostic.
5. Test a dependency from the same container/network namespace when possible; a host-only test does not prove container reachability.
6. Make the smallest change that proves or fixes the issue.
7. Recheck the original symptom, health, and logs.
8. Move ephemeral changes into project/image configuration when they must survive recreation.

Use the Linux command set above first because it is fast and commonly available. When a utility is absent, an application runtime already in the image can often perform DNS or HTTP checks without installing another client.

When the target image lacks tools and deeper inspection is necessary, consider an ephemeral diagnostic container sharing only the required network or namespace. Explain its scope and obtain authorization before pulling an image or attaching privileged/sensitive namespaces.

## Temporary Runtime Installation

Avoid installing into a running container unless the user requested live modification or it is a narrowly scoped diagnostic. For Linux containers, inspect `/etc/os-release` and detect the available package manager before installing:

```text
docker compose exec SERVICE sh -lc 'cat /etc/os-release; command -v apk apt-get dnf yum microdnf'
```

If temporary installation is justified:

- State that it may disappear after recreation.
- Use the image's actual package mechanism and non-interactive options appropriate to that mechanism.
- Install only the required package and avoid broad upgrades.
- Prefer a Dockerfile change when the tool is required repeatedly.

Never modify database files, queues, uploads, named volumes, or mounted production data without explicit authorization.

## Copy Data

```text
docker compose cp SERVICE:/container/path ./local-path
docker compose cp ./local-path SERVICE:/container/path
```

After copying into a container, verify destination, ownership/access, storage type, and whether the application observed the change. Treat host path parsing carefully on platforms where drive-letter paths can resemble Compose's `SERVICE:path` syntax; use an unambiguous resolved path supported by the installed Docker client.

## Handoff

Report the Compose project and services inspected, relevant container IDs, evidence found, redacted errors, every changed file/path, whether each change is persistent, and verification performed. Clearly identify any runtime-only workaround and the project change needed to preserve it.
