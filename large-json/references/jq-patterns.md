# jq patterns for large JSON

Use this reference selectively. Every filter can still produce excessive output; estimate, aggregate, or bound it.

## Input modes and control

| Need | Pattern |
|---|---|
| Compact / raw output | `jq -c FILTER`; `jq -r FILTER` |
| Exit status from predicate | `jq -e 'PREDICATE' file.json` |
| Safe string / JSON argument | `--arg name "$value"`; `--argjson cfg "$json"` |
| Multiple JSON inputs | `jq -s FILTER files...` (loads all; avoid when large) |
| JSON Lines | `jq -c FILTER file.jsonl` (filter runs per record) |
| Raw text lines | `jq -R FILTER file` or `jq -Rn FILTER` |
| Streaming parse | `jq --stream FILTER file.json` |
| Stop early | `first(EXPR)`, `limit(20; EXPR)`, `label $x | ... break $x` |

`--stream` emits `[path,value]` for scalar/empty leaves and `[path]` end markers. Filter on path before retaining values. `truncate_stream`, `fromstream`, and `tostream` can rebuild selected subtrees but are advanced and easy to misuse; test them on a small fixture first.

## Shape and schema discovery

```jq
type
keys_unsorted
to_entries | map({key, type:(.value|type)})
paths(scalars) as $p | {path:$p, type:(getpath($p)|type)}
path(.. | scalars)                         # paths without values
[.. | objects | keys_unsorted[]] | unique # keys at all object levels
```

Collapse numeric indexes when inventorying heterogeneous arrays:

```jq
. as $root
| paths(scalars) as $p
| [($p | map(if type == "number" then "[]" else tostring end) | join(".")),
   ($root | getpath($p) | type)]
| @tsv
```

For approximate schema discovery, apply `limit` to records before collecting paths. Full `paths(scalars)` is exact but proportional to scalar count.

## Navigation and bounded samples

```jq
.users[]? | select(.active == true) | {id, name}
.items[0:10]
limit(10; .items[])
first(.items[] | select(.id == $id))
getpath(["nested", "field"])
.["key with spaces"]
.missing // "default"
```

`?` suppresses structural errors; use it only when absent/mismatched data is acceptable. `//` also replaces `false`, not only null/missing values.

## Counts, groups, and statistics

```jq
.items | length
[.items[] | select(.active)] | length
.items | group_by(.status) | map({status:.[0].status, count:length})
.items | sort_by(.status) | group_by(.status) | map({key:.[0].status, count:length})
[.items[].amount | numbers] | {count:length, sum:(add // 0), min:min, max:max}
reduce .items[] as $x ({}; .[$x.status] += 1)
reduce .items[].amount as $n (0; . + ($n // 0))
```

`group_by` sorts and materializes its input. Prefer `reduce` for a one-pass aggregation. `unique_by`, `min_by`, `max_by`, `any`, and `all` are useful for compact answers.

## Transformations

```jq
map({id, label:(.name // .title)})
with_entries(select(.key | startswith("internal_") | not))
walk(if type == "object" then del(.debug, .trace) else . end)
setpath(["meta", "processed"]; true)
delpaths([["secret"], ["auth", "token"]])
.items |= map(select(.enabled))
INDEX(.items[]; .id)                       # object keyed by identity
JOIN(INDEX(.users[]; .id); .orders[]; .user_id; {order:.[0], user:.[1]})
```

`walk`, recursive descent (`..`), `INDEX`, and `JOIN` can retain or visit substantial data. Prefer precise paths and project fields early.

## Recursive queries

```jq
.. | objects | select(has("target")) | .target
paths as $p | select($p[-1] == "target") | {path:$p, value:getpath($p)}
recurse(.children[]?) | {id, name}
```

Use recursive descent only when the schema is genuinely unknown; it can multiply work and output.

## JSON Lines and large arrays

```sh
jq -c 'select(.status == "error") | {id,message}' events.jsonl
jq -s 'group_by(.status) | map({status:.[0].status,count:length})' events.jsonl
jq -n 'reduce inputs as $x ({}; .[$x.status] += 1)' events.jsonl
```

Avoid `-s` for large JSON Lines. `-n` plus `inputs` supports incremental reduction, though the accumulator itself must remain bounded.

For a huge top-level array, streaming events typically have paths like `[index,"field"]`:

```sh
jq --stream 'select(length==2 and (.[0]|length)==2 and .[0][1]=="id") | .[1]' file.json
```

Check actual paths with a strictly bounded probe: `jq --stream 'limit(20; .)' file.json`.

## Safe interchange

```jq
[.id, .name, .status] | @tsv
{id, name} | @json
@base64
```

Use `@tsv`/`@csv` rather than manual delimiters. Use NUL-delimited output only if the local jq supports `--raw-output0`; otherwise avoid piping arbitrary strings into `xargs`.

## Canonicalization and comparison

```sh
jq -S -c . file.json                 # recursively sort object keys
jq -S '.items |= sort_by(.id)' file.json
jq -n --argfile a a.json --argfile b b.json '$a == $b'
```

`-S` does not sort arrays or normalize equivalent numeric spellings. `--argfile` may be unavailable in some jq versions; `--slurpfile` is more portable and exposes an array of parsed inputs. Both materialize data.

Set-style patterns for scalar arrays:

```jq
($a - $b)              # values only in a
($a + $b | unique)     # union
($a | unique) == ($b | unique)
```

For object arrays, create `INDEX(...; .id)` and compare key sets or selected records. Decide how duplicate identities should be handled before indexing.

## Defensive filters

```jq
try EXPR catch {error:., input:input_filename}
if type == "array" then ... else error("expected array") end
select(.amount | type == "number")
numbers, strings, objects, arrays, values
```

Remember that JSON permits duplicate object keys syntactically but jq retains only the last value. If duplicate-key detection matters, use a parser that exposes pairs and state this limitation.
