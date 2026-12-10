"""Shared helpers for the pack's unit tests. Everything runs offline and writes only to temporary folders."""
from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import subprocess  # nosec B404 - runs the pack's own scripts with this interpreter and argument lists
import sys
from pathlib import Path

# Importing a skill script must not leave a __pycache__ folder inside the installed content.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".apm" / "skills"
FIXTURES = ROOT / "tests" / "fixtures"
TOOLING = ROOT / "tooling"
HOOKS = ROOT / "hooks"
SCRIPTS = {
    "scope_guard": SKILLS / "security-engagement-scoping-and-authorization" / "scripts" / "scope_guard.py",
    "risk_score": SKILLS / "security-risk-assessment-and-treatment" / "scripts" / "risk_score.py",
    "control_coverage": SKILLS / "control-framework-mapping" / "scripts" / "control_coverage.py",
    "findings_register": SKILLS / "security-findings-and-reporting" / "scripts" / "findings_register.py",
    "evidence_manifest": SKILLS / "audit-evidence-and-attestation" / "scripts" / "evidence_manifest.py",
    "completion_contract": TOOLING / "completion_contract.py",
    "security_command_guard": TOOLING / "security_command_guard.py",
}


def load(name: str):
    """Import one script by path, without adding its folder to sys.path."""
    spec = importlib.util.spec_from_file_location(f"pack_{name}", SCRIPTS[name])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def fixture(name: str):
    """Return a deep copy of a JSON fixture, so a test can change it freely."""
    return copy.deepcopy(json.loads((FIXTURES / name).read_text(encoding="utf-8")))


def write_json(folder: str | Path, name: str, document: object) -> str:
    path = Path(folder) / name
    path.write_text(json.dumps(document), encoding="utf-8")
    return str(path)


def call(module, argv: list[str]) -> tuple[int, str, str]:
    """Run a script's main() in this process. Returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main(argv)
        except SystemExit as exc:  # argparse reports usage errors this way
            code = exc.code if isinstance(exc.code, int) else 1
    return code, out.getvalue(), err.getvalue()


def call_legacy_console(module, argv: list[str], encoding: str = "cp1252") -> tuple[int, str, str]:
    """Run a script's main() with stdout and stderr as strict text streams in a legacy encoding, the way a Windows
    console or a pipe can be. Returns (exit code, stdout, stderr), each decoded from the bytes that were written."""
    raw_out, raw_err = io.BytesIO(), io.BytesIO()
    out = io.TextIOWrapper(raw_out, encoding=encoding, errors="strict", newline="\n")
    err = io.TextIOWrapper(raw_err, encoding=encoding, errors="strict", newline="\n")
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main(argv)
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
    out.flush()
    err.flush()
    return code, raw_out.getvalue().decode(encoding), raw_err.getvalue().decode(encoding)


def run(name: str, *args: str, stdin: str | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """Run a script as a separate, isolated interpreter, the way a user or a hook would."""
    # The program is this interpreter by absolute path and the script is one of the pack's own; no shell is used.
    return subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS[name]), *args],  # noqa: S603  # nosec B603
                          input=stdin, capture_output=True, text=True, encoding="utf-8", timeout=60, env=env)
