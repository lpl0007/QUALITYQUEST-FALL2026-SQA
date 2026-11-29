"""Small forensic audit logger for selected SLI-KUBE scanning functions."""

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

_LOCK = threading.Lock()
_DEFAULT_LOG = Path(__file__).resolve().parent.parent / "forensics" / "forensic_log.jsonl"


def _audit_record(function_name, source_file, findings, status, start, error_type=None):
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "function": function_name,
        "source_file": source_file,
        "status": status,
        "findings": findings,
        "duration_ms": round((time.perf_counter() - start) * 1000, 3),
    }
    if error_type is not None:
        record["error_type"] = error_type

    try:
        destination = Path(os.environ.get("SQA_FORENSIC_LOG") or _DEFAULT_LOG)
        with _LOCK:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("a", encoding="utf-8") as log:
                log.write(json.dumps(record) + "\n")
    except OSError:
        logging.getLogger(__name__).warning("Unable to write forensic audit log")


def forensic_scan(function):
    """Record a method's result without changing its arguments or return value."""
    @wraps(function)
    def wrapper(*args, **kwargs):
        value = args[0] if args else next(iter(kwargs.values()), None)
        source_file = Path(value).name if isinstance(value, (str, os.PathLike)) else "in-memory YAML"
        start = time.perf_counter()
        try:
            result = function(*args, **kwargs)
        except Exception as error:
            _audit_record(function.__name__, source_file, None, "error", start,
                          type(error).__name__)
            raise
        else:
            findings = len(result) if isinstance(result, (dict, list, tuple, set)) else None
            _audit_record(function.__name__, source_file, findings, "success", start)
            return result

    return wrapper
