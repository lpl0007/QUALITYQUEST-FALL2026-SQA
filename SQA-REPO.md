# Quality Quest - Fall 2026 SQA Project

## Team Members
- Lanie Louque
- Fabiya Mustari
- Nathan Evans

## Project Overview
Our team used KubeSec, an existing Python project, to practice software quality assurance through fuzz testing, software forensics, and continuous integration. We completed all three technical activities and included the code, results, and screenshots in our public GitHub repository.

## 1. Fuzz Testing
We created `fuzz.py` to automatically test **10 methods** in `parser.py` and `scanner.py`. Each method receives 1,000 generated test cases, for **10,000 executions** total.

| Tested methods | Executions | Exceptions |
| --- | ---: | ---: |
| `parser.checkIfWeirdYAML` | 1,000 | 612 |
| `parser.checkIfValidHelm` | 1,000 | 615 |
| Other eight methods | 8,000 | 0 |
| **Total** | **10,000** | **1,227** |

**Finding:** Both methods raise `TypeError` when given unexpected types such as `None`, booleans, or integers instead of path-like values. Input validation could make their error handling more reliable. These are **1,227 exception occurrences, not 1,227 unique confirmed bugs**, since some inputs may be outside the intended requirements.

GitHub Actions saves the output as the `fuzzing-results` artifact.

## 2. Software Forensics
We added the `@forensic_scan` decorator to **10 existing methods** in `KubeSec-master/scanner.py`. The decorator is implemented in `KubeSec-master/forensic_logger.py` and records information without changing the original scanning logic.

The instrumented methods are `scanForSecrets`, `scanForOverPrivileges`, `scanForMissingSecurityContext`, `scanForDefaultNamespace`, `scanForResourceLimits`, `scanForRollingUpdates`, `scanForMissingNetworkPolicy`, `scanDockerSock`, `scanForHostNetwork`, and `scanForHTTP`.

Each audit entry records the time, method, input filename, status, finding count, and execution time. Errors include their exception type. Configuration contents and secret values are not logged.

All **five forensic unit tests passed**. The demo in `run_forensic_demo.py` produced **11 audit entries**: 10 normal scan records and one intentionally triggered error. The demo uses synthetic YAML data and substitutes the external `yq` lookup.

## 3. Continuous Integration
We configured GitHub Actions in `.github/workflows/sqa-ci.yml`. On pushes and pull requests, the workflow installs Python 3.11 dependencies, runs fuzzing and forensic tests, generates an audit log, and uploads the `fuzzing-results` and `forensic-evidence` artifacts.

Our first runs encountered missing dependencies. After updating the installation step, the workflow passed.

**Verified result:** [Successful GitHub Actions run](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46792963309). Execution screenshots are in [`evidence/screenshots/`](evidence/screenshots/).

## 4. How to Reproduce Our Work
Using Python 3.11, run these commands from the repository root:

```bash
python -m pip install pyyaml ruamel.yaml pandas numpy sarif-om jschema-to-python
python fuzz.py
python -m unittest test_forensics -v
python run_forensic_demo.py
cd KubeSec-master
python -m unittest TEST_PARSING -v
```

The fuzzing output appears in the terminal, and the forensic demo creates `forensics/forensic_log.jsonl`. You can also open the repository's **Actions** tab to review or rerun the automated workflow and download its artifacts.

We additionally verified **23 original parser tests** and **3 original scanner tests** locally; all passed. The complete original KubeSec test suite is not included in our GitHub Actions workflow.

## 5. Lessons Learned

Through this project, we learned how to:

- Configure a GitHub Actions workflow.
- Automate testing using continuous integration.
- Identify and fix missing dependency errors.
- Read GitHub Actions logs to troubleshoot failures.
- Save test results as workflow artifacts.
- Collaborate using a shared GitHub repository.
- Fuzzing taught us to identify errors from unexpected inputs and distinguish repeated exceptions from separate bugs.
- Software forensics taught us to record useful execution details without exposing sensitive data or changing scanner behavior.
- Testing the original project taught us to verify that existing functionality still works after adding new features.

## Conclusion
We completed the required fuzzing, software forensics, and CI activities, and verified their results both locally and through GitHub Actions.
