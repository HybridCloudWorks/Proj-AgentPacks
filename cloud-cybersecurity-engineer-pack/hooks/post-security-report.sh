#!/usr/bin/env bash
# Check a completion report against the pack's report contract before the work is declared done.
# Usage: hooks/post-security-report.sh path/to/completion.json
# Exit 0: the report conforms. Exit 1: it does not. Exit 2: usage error, unreadable report or no usable Python.
set -euo pipefail
script_dir="$(cd "$(dirname "$0")" && pwd)"
checker="$script_dir/../tooling/completion_contract.py"
if [ "$#" -ne 1 ]; then
  echo "usage: post-security-report.sh REPORT (a JSON file, a Markdown file with a fenced json block, or - for standard input)" >&2
  exit 2
fi
python_bin=""
for candidate in "${PYTHON:-}" python3 python; do
  if [ -n "$candidate" ] && "$candidate" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >/dev/null 2>&1; then
    python_bin="$candidate"
    break
  fi
done
if [ -z "$python_bin" ] || [ ! -f "$checker" ]; then
  echo "post-security-report: Python 3.10 or later, or the checker beside this script, was not found; the report was not checked" >&2
  exit 2
fi
exec "$python_bin" -I -B "$checker" --report "$1"
