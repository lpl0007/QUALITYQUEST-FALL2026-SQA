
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

We instrumented **10 existing methods** in `KubeSec-master/scanner.py` using the `@forensic_scan` decorator defined in `KubeSec-master/forensic_logger.py`. This leaves the original detection logic unchanged.

| Method | Check |
| --- | --- |
| `scanForSecrets` | Hard-coded secrets |
| `scanForOverPrivileges` | Privileged containers |
| `scanForMissingSecurityContext` | Missing security contexts |
| `scanForDefaultNamespace` | Default namespace |
| `scanForResourceLimits` | Missing resource limits |
| `scanForRollingUpdates` | Rolling updates |
| `scanForMissingNetworkPolicy` | Network policies |
| `scanDockerSock` | Docker socket access |
| `scanForHostNetwork` | Host networking |
| `scanForHTTP` | HTTP addresses |

Every JSONL audit record includes a UTC timestamp, method name, input filename, result status, finding count, and runtime. Failed scans also record the exception type. Secret values and configuration contents are not logged.

Run `python -m unittest test_forensics -v` to verify all 10 methods retain their original return values, errors are logged and re-raised, and secret contents are excluded. Run `python run_forensic_demo.py` to generate `forensics/forensic_log.jsonl`. The demo runs all 10 methods using **synthetic YAML data** and records one expected `FileNotFoundError`. External `yq` line-number lookup is stubbed for these forensic-only tests, so they do not verify end-to-end SARIF locations.

GitHub Actions runs the original fuzzing step plus these forensic checks and uploads the `forensic-evidence` artifact containing the JSONL audit log and execution output. Evidence and CI status are available under the repository's **Actions** tab.

**Lessons learned:** Structured auditing enables repeatable forensic evidence without exposing secrets. Checking wrapped methods against their original behavior helps ensure that instrumentation does not change the scanner.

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
