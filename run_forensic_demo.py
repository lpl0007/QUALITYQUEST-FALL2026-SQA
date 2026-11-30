"""Generate forensic audit evidence from ten scanner methods."""

import contextlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "KubeSec-master"))

import parser
import scanner
from test_forensics import METHODS, SAMPLE_YAML, sample_input


def main():
    output = ROOT / "forensics" / "forensic_log.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.unlink(missing_ok=True)
    os.environ["SQA_FORENSIC_LOG"] = str(output)

    print("Forensic demonstration: yq line-number lookup is stubbed.")
    with tempfile.TemporaryDirectory() as tmp:
        yaml_path = Path(tmp) / "forensic-sample.yaml"
        yaml_path.write_text(SAMPLE_YAML, encoding="utf-8")
        with patch.object(parser, "show_line_for_paths", return_value=[1]):
            for name in METHODS:
                with contextlib.redirect_stdout(io.StringIO()):
                    result = getattr(scanner, name)(sample_input(name, yaml_path))
                print(f"{name}: {len(result)} findings")

    try:
        scanner.scanForHostNetwork(str(ROOT / "missing-example.yaml"))
    except FileNotFoundError:
        print("scanForHostNetwork: expected FileNotFoundError recorded")

    records = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    if (len(records) != 11 or
            sum(record["status"] == "success" for record in records) != 10 or
            sum(record.get("error_type") == "FileNotFoundError" for record in records) != 1):
        raise SystemExit("Expected ten successes and one recorded file-not-found error")
    print(f"Forensic audit log created: forensics/forensic_log.jsonl ({len(records)} entries)")


if __name__ == "__main__":
    main()
