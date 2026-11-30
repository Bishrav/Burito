#!/usr/bin/env bash
set -euo pipefail
state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/burito"
repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
pid_file="$state_dir/web.pid"
if [[ ! -s "$pid_file" ]]; then
  echo "No Burito desktop server PID file found."
  exit 0
fi
pid="$(cat "$pid_file")"
if kill -0 "$pid" 2>/dev/null \
  && [[ "$(readlink -f -- "/proc/$pid/cwd" 2>/dev/null || true)" == "$repo_root" ]] \
  && tr '\0' ' ' <"/proc/$pid/cmdline" | grep -Fq -- '-m burito web'; then
  group="$(ps -o pgid= -p "$pid" | tr -d ' ')"
  if [[ "$group" == "$pid" ]]; then kill -- "-$group"; else kill "$pid"; fi
  echo "Stopped Burito desktop server."
else
  echo "The saved PID does not identify a Burito web server; refusing to signal it."
fi
rm -f "$pid_file"
