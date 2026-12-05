#!/bin/sh
# PallorShift privacy guard. Uses the project venv explicitly (plain "python" may be the MS Store stub).
root="$(git rev-parse --show-toplevel)"
py="$root/.venv/Scripts/python.exe"
[ -x "$py" ] || py="$root/.venv/bin/python"
if [ ! -x "$py" ]; then echo "pre-commit: project venv python not found; refusing to commit." >&2; exit 1; fi
exec "$py" "$root/scripts/check_no_private_data.py"
