"""Run the 10 instrumented methods against supplied YAML fixtures and save audit evidence."""

import contextlib
import io
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "KubeSec-master"))

import parser
import scanner
from forensic_cases import CASES
from test_forensics import get_input


def main():
    output = ROOT / "forensics" / "forensic_log.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.unlink(missing_ok=True)
    os.environ["SQA_FORENSIC_LOG"] = str(output)

    print("Forensic demonstration: original line-number lookup is stubbed (yq not required).")
    # Only external SARIF line-location lookup is stubbed, not the scanner's detectors.
    with patch.object(parser, "show_line_for_paths", return_value=[1]):
        for name, fixture in CASES:
            value = get_input(name, fixture)
            with contextlib.redirect_stdout(io.StringIO()):
                result = getattr(scanner, name)(value)
            print(f"{name}: {len(result)} findings")

    # Intentionally trigger a missing-file error to demonstrate failure evidence.
    try:
        scanner.scanForHostNetwork(str(ROOT / "missing-example.yaml"))
    except FileNotFoundError:
        print("scanForHostNetwork: expected FileNotFoundError recorded")

    records = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    success = [r for r in records if r["status"] == "success"]
    errors = [r for r in records if r["status"] == "error"]
    if len(success) != 10 or len(errors) != 1 or errors[0].get("error_type") != "FileNotFoundError":
        raise SystemExit("Expected 10 successful forensic events and one controlled error")
    print(f"Forensic audit log created: {output.relative_to(ROOT)} ({len(records)} entries)")


if __name__ == "__main__":
    main()
