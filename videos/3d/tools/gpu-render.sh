#!/usr/bin/env bash
# Runs `bob-gpu render "$@"`, at most 3 at a time across all agents (about 22 GB of the card is free).
export PATH="$HOME/.local/bin:$PATH"
base="/c/Users/PC/Nokkomo-3D/tools/.gpu.slot"
slot=""
while [ -z "$slot" ]; do
  for n in 1 2 3; do
    d="$base$n"
    if mkdir "$d" 2>/dev/null; then echo $$ > "$d/pid"; slot="$d"; break; fi
    owner=$(cat "$d/pid" 2>/dev/null)
    # Clear a slot only if the script that took it is gone.
    if [ -n "$owner" ] && ! kill -0 "$owner" 2>/dev/null; then rm -rf "$d"; fi
  done
  [ -z "$slot" ] && sleep 2
done
trap 'rm -rf "$slot"' EXIT
trap 'exit 130' INT TERM
bob-gpu render "$@"
