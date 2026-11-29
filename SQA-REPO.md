
# Quality Quest - Fall 2026 SQA Project

## Team Members
- Lanie Louque
- Fabiya Mustari
- Nathan Evans

## Project Overview
Our team selected KubeSec, an existing Python-based project, to apply software quality assurance techniques.

The goal of this project is to practice software testing, identify potential issues, and improve software quality using different SQA activities.

## 1. Fuzz Testing
We used a Python fuzzing script (fuzz.py) to test the project with generated inputs.

Fuzz testing helps identify unexpected behavior, crashes, and potential software defects.

The fuzzing results are saved in fuzz-results.log during the GitHub Actions workflow.

## 2. Continuous Integration (CI)
We implemented continuous integration using GitHub Actions.

The workflow file is located at:
.github/workflows/sqa-ci.yml

Our workflow performs the following tasks:
- Checks out the repository.
- Sets up Python 3.11.
- Installs the required dependencies.
- Runs the fuzzing script.
- Saves the fuzzing output.
- Uploads the results as an artifact.

### CI Results
Our first workflow executions failed because of missing Python dependencies.

We reviewed the error messages and updated the dependency installation step.

After fixing the missing dependencies, the workflow ran successfully.

Successful workflow run: #4

Status: Success

Execution time: 21 seconds

Artifact generated: fuzzing-results

## 3. Software Forensics

We added structured forensic logging to **10 existing methods** in `KubeSec-master/scanner.py`. Each method uses the `@forensic_scan` decorator in `KubeSec-master/forensic_logger.py`. This records evidence after a scan completes or raises an exception without changing its original return value or error behavior.

### Instrumented methods

| Method | Security check |
| --- | --- |
| `scanForSecrets` | Hard-coded credentials and secrets |
| `scanForOverPrivileges` | Privileged containers |
| `scanForMissingSecurityContext` | Missing security contexts |
| `scanForDefaultNamespace` | Default namespace usage |
| `scanForResourceLimits` | Missing resource limits |
| `scanForRollingUpdates` | Missing rolling update settings |
| `scanForMissingNetworkPolicy` | Missing network policies |
| `scanDockerSock` | Docker socket mounts |
| `scanForHostNetwork` | Host networking |
| `scanForHTTP` | HTTP without TLS |

### Evidence and audit records

The JSON Lines audit log records an ISO-8601 UTC timestamp, method name, YAML filename (or `in-memory YAML`), execution status, number of findings, and elapsed milliseconds. Failed scans also record the exception type. It does not store YAML contents, secret values, full local paths, or exception messages.

`run_forensic_demo.py` runs the 10 instrumented methods on examples and writes `forensics/forensic_log.jsonl`. Secret detection uses an entirely synthetic in-memory dictionary rather than real credentials. Other checks use original project YAML fixtures. The demo also produces one intentionally triggered `FileNotFoundError` event.

To isolate the forensic logging layer from the scanner's external `yq` line-number lookup, tests and the demo patch only that helper with a fixed value. They do **not** test the accuracy of SARIF line locations or verify all scanner detection behavior.

### Verification

- **Local forensic unit tests:** 5/5 passed.
- **Local original parser regression tests:** 23/23 passed in the complete source archive, including its original sample fixtures.
- **Forensic demo:** 10 successful events and 1 expected missing-file error; finding counts of 2, 1, 1, 1, 0, 1, 1, 1, 1, 0 in method order above.
- **Scanner behavior:** The tests compare each wrapped method's return value against its original implementation on the same fixture.
- **Audit privacy and resilience:** Tests confirm secret contents are not recorded and audit-file write errors do not interrupt scans.

The offline local test environment lacked `sarif-om` and `jschema-to-python`; temporary SARIF stand-ins were used to run the local tests. These stand-ins are not included in the repository. GitHub Actions installs the real packages, executes the forensic unit tests and demonstration, and uploads the generated log and console output as a `forensic-evidence` artifact. **GitHub Actions verification (November 29, 2026):** Both the [branch push run](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46298575055) and [pull request run](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46298595347) completed successfully with real installed dependencies. The branch run passed all five forensic tests and produced 10 successful audit events plus 1 intentionally triggered `FileNotFoundError` event. Both `forensic-evidence` and `fuzzing-results` artifacts were uploaded. The `forensic-evidence` artifact contains the original generated JSONL log.

### Lessons learned

We learned to capture reproducible execution evidence from security methods without exposing credentials, to isolate logging from core scanner behavior, and to distinguish isolated forensic tests from end-to-end application testing.

## 4. Lessons Learned
Through this project, we learned how to:
- Configure a GitHub Actions workflow.
- Automate testing using continuous integration.
- Identify and fix missing dependency errors.
- Read GitHub Actions logs to troubleshoot failures.
- Save test results as workflow artifacts.
- Collaborate using a shared GitHub repository.

## Conclusion
Our team successfully configured a GitHub Actions workflow and executed automated fuzz testing.

This project helped us understand how continuous integration and software testing can support software quality assurance.
