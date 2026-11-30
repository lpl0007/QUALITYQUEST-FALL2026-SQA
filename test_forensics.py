"""Tests and sample input for forensic logging of ten scanner methods."""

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
sys.path.insert(0, str(ROOT / "KubeSec-master"))

import parser
import scanner

METHODS = (
    "scanForSecrets",
    "scanForOverPrivileges",
    "scanForMissingSecurityContext",
    "scanForDefaultNamespace",
    "scanForResourceLimits",
    "scanForRollingUpdates",
    "scanForMissingNetworkPolicy",
    "scanDockerSock",
    "scanForHostNetwork",
    "scanForHTTP",
)

SAMPLE_YAML = """apiVersion: v1
kind: Pod
metadata:
  name: forensic-sample
  namespace: default
spec:
  hostNetwork: true
  containers:
    - name: app
      image: nginx
      securityContext:
        privileged: true
      command: ["sh", "-c", "curl http://example.org"]
      volumeMounts:
        - name: docker-sock
          mountPath: /var/run/docker.sock
  volumes:
    - name: docker-sock
      hostPath:
        path: /var/run/docker.sock
"""


def sample_input(name, yaml_path):
    if name == "scanForSecrets":
        return {"username": "example-user", "password": "placeholder-not-real"}
    return str(yaml_path)


class TestForensicInstrumentation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.yaml_path = Path(self.tmp.name) / "forensic-sample.yaml"
        self.yaml_path.write_text(SAMPLE_YAML, encoding="utf-8")
        self.log_path = Path(self.tmp.name) / "forensic_log.jsonl"
        env = patch.dict(os.environ, {"SQA_FORENSIC_LOG": str(self.log_path)})
        env.start()
        self.addCleanup(env.stop)

    def records(self):
        return [json.loads(line) for line in self.log_path.read_text(encoding="utf-8").splitlines()]

    def test_ten_methods_are_instrumented(self):
        self.assertEqual(10, len(METHODS))
        for name in METHODS:
            with self.subTest(name=name):
                self.assertTrue(hasattr(getattr(scanner, name), "__wrapped__"))

    def test_scanner_results_unchanged_and_ten_records_written(self):
        # Skip external yq line lookup, which is unrelated to forensic logging.
        with patch.object(parser, "show_line_for_paths", return_value=[1]):
            for name in METHODS:
                with self.subTest(name=name):
                    value = sample_input(name, self.yaml_path)
                    function = getattr(scanner, name)
                    with contextlib.redirect_stdout(io.StringIO()):
                        original_result = function.__wrapped__(value)
                        logged_result = function(value)
                    self.assertEqual(original_result, logged_result)

        records = self.records()
        self.assertEqual(10, len(records))
        self.assertEqual(set(METHODS), {record["function"] for record in records})
        self.assertTrue(any(record["findings"] > 0 for record in records))
        for record in records:
            self.assertEqual("success", record["status"])
            self.assertIn("+00:00", record["timestamp_utc"])
            self.assertIsInstance(record["findings"], int)
            self.assertGreaterEqual(record["duration_ms"], 0)
            self.assertNotIn("error_type", record)
            self.assertNotIn(str(ROOT), json.dumps(record))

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
        self.assertNotIn("SHOULD_NEVER_BE_IN_LOG_98523", self.log_path.read_text(encoding="utf-8"))
        self.assertEqual("in-memory YAML", self.records()[0]["source_file"])

    def test_logging_io_error_does_not_interrupt_scanning(self):
        with patch.dict(os.environ, {"SQA_FORENSIC_LOG": self.tmp.name}):
            with self.assertLogs("forensic_logger", level="WARNING"):
                self.assertEqual({}, scanner.scanForSecrets({}))


if __name__ == "__main__":
    unittest.main()
