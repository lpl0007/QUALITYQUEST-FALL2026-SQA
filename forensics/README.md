# Forensic Evidence

Running `python run_forensic_demo.py` creates `forensics/forensic_log.jsonl` (ignored by Git) with 10 scan events plus one intentional error event.

On GitHub Actions, the `forensic-evidence` artifact contains the JSONL audit log, the five unit-test results, and the demo console output. Download the artifact from a successful workflow run to inspect real execution evidence.

The demonstration uses synthetic input for secret detection and patches the external `yq` line lookup. It tests the forensic logging layer, not SARIF line-position accuracy.

**Verified CI:** [Successful branch run](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46298575055) (November 29, 2026). An excerpt of the runner output is preserved in `forensics/verified_ci_output.txt`. The original JSONL log remains available in the run's `forensic-evidence` artifact.
