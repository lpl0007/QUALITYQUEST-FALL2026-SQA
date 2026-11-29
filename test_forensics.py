"""Tests for forensic instrumentation, without changing the scanner logic."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "KubeSec-master"
sys.path.insert(0, str(SOURCE))

import parser
import scanner
from forensic_cases import CASES


def get_input(name, fixture):
    path = SOURCE / "TEST_ARTIFACTS" / fixture
    if name == "scanForSecrets":
        return {"password": "placeholder-not-real", "username": "example-user"}
    return str(path)


class TestForensicInstrumentation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.log = Path(self.tmp.name) / "events.jsonl"
        override = patch.dict(os.environ, {"SQA_FORENSIC_LOG": str(self.log)})
        override.start()
        self.addCleanup(override.stop)

    def records(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def test_ten_methods_are_instrumented(self):
        self.assertEqual(10, len(CASES))
        for name, _ in CASES:
            with self.subTest(name=name):
                self.assertTrue(hasattr(getattr(scanner, name), "__wrapped__"))

    def test_scanner_results_unchanged_and_ten_records_written(self):
        # Isolate yq line lookup, which is unrelated to forensic logging.
        with patch.object(parser, "show_line_for_paths", return_value=[1]):
            for name, fixture in CASES:
                with self.subTest(name=name):
                    value = get_input(name, fixture)
                    function = getattr(scanner, name)
                    with contextlib.redirect_stdout(io.StringIO()):
                        original_result = function.__wrapped__(value)
                        logged_result = function(value)
                    self.assertEqual(original_result, logged_result)

        records = self.records()
        self.assertEqual(10, len(records))
        self.assertEqual({name for name, _ in CASES}, {r["function"] for r in records})
        self.assertTrue(any((r["findings"] or 0) > 0 for r in records))
        for r in records:
            self.assertEqual("success", r["status"])
            self.assertIn("+00:00", r["timestamp_utc"])
            self.assertIsInstance(r["findings"], int)
            self.assertGreaterEqual(r["duration_ms"], 0)
            self.assertNotIn("error_type", r)
            self.assertNotIn(str(ROOT), json.dumps(r))

    def test_exception_is_logged_and_reraised(self):
        with self.assertRaises(FileNotFoundError):
            scanner.scanForHostNetwork(str(Path(self.tmp.name) / "missing.yaml"))
        record = self.records()[0]
        self.assertEqual("error", record["status"])
        self.assertIsNone(record["findings"])
        self.assertEqual("FileNotFoundError", record["error_type"])
        self.assertEqual("missing.yaml", record["source_file"])

    def test_secret_contents_are_not_written_to_audit_log(self):
        with contextlib.redirect_stdout(io.StringIO()):
            scanner.scanForSecrets({"password": "SHOULD_NEVER_BE_IN_LOG_98523"})
        content = self.log.read_text(encoding="utf-8")
        self.assertNotIn("SHOULD_NEVER_BE_IN_LOG_98523", content)
        self.assertEqual("in-memory YAML", self.records()[0]["source_file"])

    def test_logging_io_error_does_not_interrupt_scanning(self):
        with patch.dict(os.environ, {"SQA_FORENSIC_LOG": self.tmp.name}):
            with self.assertLogs("forensic_logger", level="WARNING"):
                self.assertEqual({}, scanner.scanForSecrets({}))


if __name__ == "__main__":
    unittest.main()
