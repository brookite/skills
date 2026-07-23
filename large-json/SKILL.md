---
name: large-json
description: Safely inspect, query, summarize, transform, validate, and diff large JSON or JSON Lines files without flooding the context window. Use when working with .json, .jsonl, or .ndjson files whose size or content volume is unknown or large; when comparing JSON documents; when discovering an unfamiliar JSON schema; or when a task can be answered with jq, streaming filters, or a focused temporary Python extractor instead of reading whole documents.
---

# Work with large JSON

## Guard the context first

1. Before reading JSON content, measure it without printing it:

   ```sh
   wc -c -m -- file.json
   # Portable fallback: wc -c file.json; LC_ALL=C.UTF-8 wc -m file.json
   ```

   Use `du -h` or `stat` only as supplementary byte-size checks. `wc -m` measures decoded characters in the active locale; a failed or suspicious result may indicate invalid encoding. For reusable streaming statistics, run `python scripts/json_text_stats.py file.json` from this skill.

2. Estimate the output of a proposed command before emitting it. Prefer counts, keys, types, bounded samples, and selected fields. Pipe uncertain query output into `wc -c -m` or save it under `/tmp`, measure it, and only then display a bounded portion.

3. Do not use `cat`, an editor, `sed` over broad ranges, or a generic file-read tool on an unbounded JSON file. Do not assume a small byte count always means safe context: minified JSON may contain extremely long lines, and a query can expand its input.

4. Treat roughly 20,000 output characters as already expensive unless the task genuinely requires them. For larger or uncertain output, summarize or extract further. This is a heuristic, not a context-window guarantee; preserve room for instructions, code, and reasoning.

5. Validate syntax without printing data:

   ```sh
   jq empty file.json
   jq -e 'type' file.json >/dev/null
   ```

   For JSON Lines, parse each record with `jq -c . file.jsonl >/dev/null`; use `jq --stream` when ordinary parsing would consume too much memory.

## Discover before extracting

Use `jq` to learn the shape, then narrow the query. Never pretty-print the whole document merely to understand it.

```sh
jq -r 'type' file.json
jq -r 'if type=="object" then keys_unsorted[] elif type=="array" then "array length=\(length)" else type end' file.json
jq 'if type=="array" then {length, sample_types: ([limit(100; .[] | type)] | group_by(.) | map({type:.[0], count:length}))} else {type, keys:(keys_unsorted? // [])} end' file.json
jq 'limit(3; .[])' file.json                    # bounded array sample
jq -c 'to_entries[:20] | map({key, type:(.value|type)})' file.json
```

Generate a schema-like structural inventory when values are irrelevant:

```sh
jq '[paths(scalars) as $p | {path:$p, type:(getpath($p)|type)}] | unique_by(.path,.type)' file.json
jq -r '. as $root | paths(scalars) as $p | [($p|map(if type=="number" then "[]" else tostring end)|join(".")), ($root|getpath($p)|type)] | @tsv' file.json | sort -u
```

The second command collapses array indexes to `[]`, producing a compact field/type map. It may still enumerate every scalar; measure or aggregate its output rather than displaying it blindly.

Read [references/jq-patterns.md](references/jq-patterns.md) when choosing or composing filters. It covers navigation, bounded sampling, aggregation, recursive paths, streaming, JSON Lines, transformations, safe shell output, and canonicalization.

## Extract only what answers the task

Prefer a single focused `jq` filter. Pass external values with `--arg`, `--argjson`, or `--slurpfile`; never interpolate untrusted values into jq source.

```sh
jq --arg id "$id" '.items[] | select(.id == $id) | {id, name, status}' file.json
jq '[.items[] | select(.active)] | {count:length, total:(map(.amount // 0)|add // 0)}' file.json
jq -r '.items[] | [.id, .name, .status] | @tsv' file.json
```

Use `-c` for compact machine-readable output and `-r` for raw strings/TSV. Add `limit(n; ...)`, array slices, `first`, or aggregation before allowing output into context. Write large derived artifacts to the requested destination or `/tmp`, not to the terminal.

## Escalate to streaming or Python

Ordinary `jq` builds the parsed document in memory. Use `jq --stream` for very large documents when path/value events are sufficient:

```sh
jq --stream 'select(length==2 and .[0][-1]=="status") | .[1]' file.json
jq -n --stream 'reduce (inputs | select(length==2 and .[0][-1]=="amount") | .[1] | numbers) as $n (0; . + $n)' file.json
```

Use a temporary Python script when jq becomes contorted, domain logic needs state, records must be joined, encoding is unusual, or a streaming parser is needed. The script must:

- accept paths and criteria as arguments rather than embedding them;
- emit only a bounded result or write a measured artifact;
- process JSON Lines line by line;
- for one huge JSON document, prefer an available incremental parser such as `ijson`; do not call `json.load()` unless the measured size is safely within memory;
- report counts/summaries separately from samples;
- be placed under `/tmp` and removed when no longer useful, unless the user wants it retained.

Do not install a dependency without authorization. If no streaming parser is available, reconsider `jq --stream`, split upstream data, or explain the limitation.

## Diff JSON semantically

Do not read two full JSON files to compare them. Validate first, canonicalize object keys, produce a unified diff into a temporary file, and inspect its size and summary before displaying it:

```sh
jq -S . before.json > /tmp/before.canonical.json
jq -S . after.json  > /tmp/after.canonical.json
diff -u /tmp/before.canonical.json /tmp/after.canonical.json > /tmp/json.diff || test $? -eq 1
wc -c -m -l /tmp/json.diff
diffstat /tmp/json.diff 2>/dev/null || true
```

Array order remains significant. Sort arrays only when domain semantics say order is irrelevant, using a stable identity such as `sort_by(.id)`; never sort blindly. For a targeted change summary, compare selected paths or use jq set operations rather than emitting the complete diff:

```sh
jq -n --slurpfile a before.json --slurpfile b after.json \
  '{added:($b[0].items|map(.id)) - ($a[0].items|map(.id)), removed:($a[0].items|map(.id)) - ($b[0].items|map(.id))}'
```

Use `--slurpfile` only when both documents fit comfortably in memory. For huge datasets, extract sorted `key<TAB>canonical-value` records and compare those files with `diff -u`, `comm`, or `join`. Inspect only bounded diff hunks relevant to the task.

## Preserve data and verify

- Keep source files unchanged unless modification is explicitly requested.
- Write transformations to a new file, validate with `jq empty`, then move atomically if replacement is authorized.
- Quote paths and use `--arg`; avoid `eval` and fragile shell interpolation.
- Distinguish JSON from JSON Lines before choosing `--slurp` or per-record filters.
- Report the commands/filter used, the bounded findings, and any assumptions about array order, duplicate keys, numbers, or encoding.
