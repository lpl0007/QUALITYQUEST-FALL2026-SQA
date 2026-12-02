# Quality Quest - Fall 2026 SQA Project

## Team Members
- Lanie Louque
- Fabiya Mustari
- Nathan Evans

## Project Overview
Our team selected KubeSec, an existing Python-based project, to apply software quality assurance techniques.

The goal of this project is to practice software testing, identify potential issues, and improve software quality using different SQA activities.

We completed fuzz testing, software forensics, and continuous integration. The code, results, and screenshots are included in this repository.

## 1. Fuzz Testing
We used a Python fuzzing script (`fuzz.py`) to test the project with generated inputs.

Fuzz testing helps identify unexpected behavior, crashes, and potential software defects.

Our script tests **10 Python methods**, running 1,000 test cases per method for **10,000 executions** total.

| Tested methods | Executions | Exceptions |
| --- | ---: | ---: |
| `parser.checkIfWeirdYAML` | 1,000 | 612 |
| `parser.checkIfValidHelm` | 1,000 | 615 |
| Other eight methods | 8,000 | 0 |
| **Total** | **10,000** | **1,227** |

**Bugs discovered:** Both methods raise `TypeError` when given unexpected inputs such as `None`, booleans, or integers. Input validation could improve how these methods handle invalid input types. The 1,227 exceptions are repeated occurrences, not 1,227 separate confirmed bugs.

The fuzzing results are saved in `fuzz-results.log` during the GitHub Actions workflow and uploaded as the `fuzzing-results` artifact.

## 2. Continuous Integration (CI)
We implemented continuous integration using GitHub Actions.

The workflow file is located at:
`.github/workflows/sqa-ci.yml`

Our workflow performs the following tasks:
- Checks out the repository.
- Sets up Python 3.11.
- Installs the required dependencies.
- Runs the fuzzing script.
- Saves the fuzzing output.
- Uploads the results as an artifact.
- Runs the forensic unit tests and audit demonstration.
- Uploads the forensic logs as a separate artifact.

### CI Results
Our first workflow executions failed because of missing Python dependencies.

We reviewed the error messages and updated the dependency installation step.

After fixing the missing dependencies, the workflow ran successfully.

Successful workflow run: [GitHub Actions results](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46796227559).

Status: **Success**

Artifacts generated: `fuzzing-results` and `forensic-evidence`.

Screenshots of our results are available in [`evidence/screenshots/`](evidence/screenshots/).

## 3. Software Forensics
We added the `@forensic_scan` decorator to **10 existing methods** in `KubeSec-master/scanner.py`. The decorator is implemented in `KubeSec-master/forensic_logger.py` and records information without changing the original scanning logic.

The instrumented methods are `scanForSecrets`, `scanForOverPrivileges`, `scanForMissingSecurityContext`, `scanForDefaultNamespace`, `scanForResourceLimits`, `scanForRollingUpdates`, `scanForMissingNetworkPolicy`, `scanDockerSock`, `scanForHostNetwork`, and `scanForHTTP`.

Each audit entry records the time, method, input filename, status, finding count, and execution time. Errors also include their exception type. Configuration contents and secret values are not logged.

All **five forensic unit tests passed**. The demonstration in `run_forensic_demo.py` produced **11 audit entries**: 10 normal scan records and one intentionally triggered error. It uses sample YAML data and substitutes the external `yq` lookup.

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

The fuzzing output appears in the terminal, and the forensic demo creates `forensics/forensic_log.jsonl`. You can also use the repository's **Actions** tab to rerun the workflow and download its artifacts.

We also verified **23 original parser tests** and **3 original scanner tests** locally; all passed. The complete original KubeSec test suite is not part of our GitHub Actions workflow.

## 5. Lessons Learned

Through this project, we learned how to:

- Configure a GitHub Actions workflow.
- Automate testing using continuous integration.
- Identify and fix missing dependency errors.
- Read GitHub Actions logs to troubleshoot failures.
- Save test results as workflow artifacts.
- Collaborate using a shared GitHub repository.
- Use fuzz testing to find errors caused by unexpected inputs and distinguish repeated exceptions from separate bugs.
- Record forensic evidence without exposing sensitive data or changing scanner behavior.
- Verify that original features still work after adding new functionality.

## Conclusion
Our team successfully configured a GitHub Actions workflow, executed automated fuzz testing, and integrated software forensics into 10 Python methods.

This project helped us understand how continuous integration and software testing can support software quality assurance.
