"""AI-assisted course harness for a disposable local Paperless snapshot."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEST = "src/documents/tests/test_renamer_rehearsal.py"
CHECKS = {
    "basic": ["src/documents/tests/test_management.py::TestRenamer"],
    "failure": [
        TEST + "::test_failed_batch_is_visible_to_caller",
        TEST + "::test_command_line_failure_exits_nonzero",
    ],
    "recovery": [TEST + "::test_archive_failure_exposes_actual_recovery_state"],
    "suite": [
        TEST,
        "src/documents/tests/test_management.py::TestRenamer",
        "src/documents/tests/test_file_handling.py",
    ],
}


def source_hashes():
    return {
        name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in [
            "src/documents/management/commands/document_renamer.py",
            "src/documents/signals/handlers.py",
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("status")
    check = sub.add_parser("check")
    check.add_argument("group", choices=CHECKS)
    ops = sub.add_parser("ops")
    ops.add_argument("step", choices=["init", "preflight", "inspect", "run", "check", "retry"])
    args = parser.parse_args()
    manifest = json.loads((ROOT / "course_snapshot.json").read_text())
    if args.action == "status":
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True,
        ).stdout.strip()
        print(json.dumps({**manifest, "snapshot_revision": revision, "source_hashes": source_hashes()}, indent=2))
        return 0
    if args.action == "check":
        command = [sys.executable, "-m", "pytest", "-o", "addopts=", *CHECKS[args.group], "-q"]
    else:
        if manifest["lab"] != "C":
            parser.error("The operations fixture is available in Lab C.")
        command = [sys.executable, str(ROOT / "course_operations.py"), args.step]
    return subprocess.run(command, cwd=ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
