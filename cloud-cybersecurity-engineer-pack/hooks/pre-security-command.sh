#!/usr/bin/env bash
# Classify a proposed shell command as read-only inspection, active testing or change, without running it.
# Usage: hooks/pre-security-command.sh aws ec2 describe-instances --region us-east-1
#        hooks/pre-security-command.sh "nmap -sV 192.0.2.10"
#        echo "nmap -sV 192.0.2.10" | hooks/pre-security-command.sh
# Exit 0: the command passes. Exit 2: blocked (active testing or a change without rules of engagement named in
# SECURITY_ROE_FILE, or a class that is never permitted). Exit 3: the input or the Python interpreter is unusable.
set -euo pipefail
script_dir="$(cd "$(dirname "$0")" && pwd)"
guard="$script_dir/../tooling/security_command_guard.py"
python_bin=""
for candidate in "${PYTHON:-}" python3 python; do
  if [ -n "$candidate" ] && "$candidate" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >/dev/null 2>&1; then
    python_bin="$candidate"
    break
  fi
done
if [ -z "$python_bin" ] || [ ! -f "$guard" ]; then
  echo "pre-security-command: Python 3.10 or later, or the classifier beside this script, was not found; treat the command as blocked" >&2
  exit 3
fi
if [ "$#" -eq 0 ]; then
  exec "$python_bin" -I -B "$guard" classify --stdin
fi
exec "$python_bin" -I -B "$guard" classify -- "$@"
