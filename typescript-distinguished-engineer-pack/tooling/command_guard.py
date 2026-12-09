#!/usr/bin/env python3
"""Best-effort command guard: it rejects common external or destructive mutations.

This is a blocklist of known forms, not deny-by-default. A command it does not recognise passes, so a
pass is never approval: the repository's and the host's approval policy still apply. Command names
are matched in any letter case; single-letter flags are matched case-sensitively, because `-d` and
`-D`, or `-f` and `-F`, mean different things.
"""
from __future__ import annotations

import argparse
import re

# `git`, then global options (only -C, -c, --git-dir, --work-tree and --namespace take a separate value),
# then the subcommand as a whole token: `merge-base` and `push-notes.md` are not `merge` and `push`.
VALUE = r"""(?:'[^']*'|"[^"]*"|\S+)"""  # an option value, possibly quoted
GIT = (r"(?i:\bgit(?:\.exe)?)(?:\s+(?:-[Cc]\s+" + VALUE + r"|--(?:git-dir|work-tree|namespace)\s+" + VALUE + r"|-\S+))*\s+"
       r"(?i:{sub})(?![\w.-])")
REST = r"[^;&|]*\s"  # the rest of the same command, up to a flag
# Requests: short curl flags may be clustered after flags that take no value (`-sd x=1`) and may carry
# their value attached (`-dname=value`, `-XPOST`).
CLUSTER = r"(?<!\S)-[sSLkfiIvgGnNOqJRalp#0-9]*"
WRITE_METHOD = r"[\"']?(?i:PUT|POST|PATCH|DELETE)\b"

PATTERNS = [
    GIT.format(sub="push|merge"),
    GIT.format(sub="reset") + rf"(?={REST}--hard(?![\w-]))",
    GIT.format(sub="clean") + rf"(?={REST}(?:-[a-zA-Z]*f[a-zA-Z]*|--force)(?![\w-]))",
    GIT.format(sub="branch") + rf"(?={REST}-[a-zA-Z]*D[a-zA-Z]*(?![\w-]))",
    GIT.format(sub="branch") + rf"(?={REST}(?:-[a-zA-Z]*d[a-zA-Z]*|--delete)(?![\w-]))(?={REST}(?:-[a-zA-Z]*f[a-zA-Z]*|--force)(?![\w-]))",
    r"(?i)\b(gh\s+(pr\s+(merge|approve|close)|release\s+create|workflow\s+run))\b",
    r"(?i)\b(terraform|tofu)\s+apply\b",
    r"(?i)\b(az|aws|gcloud)\s+.*\b(deploy|apply|delete|create|update|set)\b",
    r"(?i)\b(npm|pnpm|yarn)\s+publish\b",
    r"(?i)\b(kubectl|helm)\s+.*\b(apply|delete|upgrade)\b",
    r"(?i:\bcurl(?:\.exe)?)(?![\w-]).*(?:"
    + CLUSTER + r"[dFT]"
    + r"|(?<!\S)--(?:data[\w-]*|json|form[\w-]*|upload-file)(?![\w-])"
    + r"|" + CLUSTER + r"X\s*" + WRITE_METHOD
    + r"|(?<!\S)--request[=\s]\s*" + WRITE_METHOD
    + r")",
    r"(?i:\bwget(?:\.exe)?)(?![\w-]).*(?<!\S)--(?:(?:post|body)-(?:data|file)(?![\w-])|method[=\s]\s*" + WRITE_METHOD + r")",
    r"(?i)\b(?:Invoke-WebRequest|Invoke-RestMethod|iwr|irm|curl|wget)\b.*(?<!\S)(?:-Method\s+[\"']?(?:PUT|POST|PATCH|DELETE)\b|-(?:Body|InFile|Form)(?![\w-]))",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command")
    args = parser.parse_args()
    hits = [pattern for pattern in PATTERNS if re.search(pattern, args.command)]
    if hits:
        print("blocked by default command guard; approval is required")
        for hit in hits:
            print(f"matched: {hit}")
        return 3
    print("command is not in the default blocked set; still follow repository and host approval policy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
