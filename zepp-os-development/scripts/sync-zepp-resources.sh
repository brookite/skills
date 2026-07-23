#!/bin/sh
set -eu

destination=".tmp/zepp-os-reference"
with_samples=false

usage() {
  printf '%s\n' "Usage: $0 [--dest PATH] [--with-samples]"
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --dest)
      [ "$#" -ge 2 ] || { usage >&2; exit 2; }
      destination=$2
      shift 2
      ;;
    --with-samples)
      with_samples=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf 'Unknown argument: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

command -v git >/dev/null 2>&1 || {
  printf '%s\n' 'git is required' >&2
  exit 1
}

mkdir -p "$destination"

sync_repo() {
  repository=$1
  target=$2

  if [ -d "$target/.git" ]; then
    git -C "$target" pull --ff-only
  elif [ -e "$target" ]; then
    printf 'Refusing to overwrite non-repository path: %s\n' "$target" >&2
    exit 1
  else
    git clone --depth 1 "$repository" "$target"
  fi
}

sync_repo https://github.com/zepp-health/zeppos-docs.git "$destination/zeppos-docs"

if [ "$with_samples" = true ]; then
  sync_repo https://github.com/zepp-health/zeppos-samples.git "$destination/zeppos-samples"
fi

printf 'Zepp OS references are ready at %s\n' "$destination"
