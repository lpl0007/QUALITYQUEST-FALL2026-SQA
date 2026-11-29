# Quality Quest Fall 2026

## Team

**Team Name:** Quality Quest

**Team Members:** Lanie Louque, Fabiya Mustari, Nathan Evans

## Project

This repository contains the KubeSec project used for the Fall 2026 Software Quality Assurance assignment.

The project applies software quality assurance activities to an existing Python project, including fuzz testing, forensic analysis, and continuous integration with GitHub Actions.

## Repository Structure

- `KubeSec-master/` - Original KubeSec Python project and its existing tests.
- `fuzz.py` - Automated fuzzing for selected Python methods.
- `SQA-REPO.md` - SQA activities, results, and lessons learned.
- `.github/workflows/` - GitHub Actions fuzzing and forensic checks.
- `KubeSec-master/forensic_logger.py` - Structured forensic logger used by 10 scanner methods.
- `test_forensics.py` - Five forensic unit tests.
- `run_forensic_demo.py` - Demo that generates forensic audit records.
- `forensics/` - Explanation of audit evidence and generated log location.

## SQA Activities

The project will include:

1. Automated fuzzing of 10 Python methods.
2. Forensic analysis integrated into 10 Python methods.
3. GitHub Actions for continuous integration.
4. Documentation of bugs discovered, SQA activities, and lessons learned.

## Course

Software Quality Assurance - Fall 2026

## Verify Forensics

Install the dependencies listed in the GitHub Actions workflow, then run:

```bash
python -m unittest test_forensics -v
python run_forensic_demo.py
```

The demo creates `forensics/forensic_log.jsonl`. GitHub Actions uploads it and the test output in the `forensic-evidence` artifact.
