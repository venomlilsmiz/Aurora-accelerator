#!/usr/bin/env bash
# MIT — Aurora contributors
set -euo pipefail
here="$(cd -- "$(dirname -- "$0")" && pwd)"
if ! command -v python3 >/dev/null; then
  printf '%s\n' 'Aurora requires Python 3.' >&2
  exit 1
fi
if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
  printf '%s\n' 'Aurora requires Python Tkinter. Install the package provided by your Linux distribution.' >&2
  exit 1
fi
if [[ "${1:-}" == "--check" ]]; then
  exec python3 -B -c 'import tkinter; import sys; from pathlib import Path; sys.path.insert(0, str(Path(sys.argv[1]))); import manager, target_install, diagnostics; print("Aurora preview dependencies available")' "$here"
fi
exec python3 -B "$here/manager.py" "$@"
