
# Quality Quest - Fall 2026 SQA Project

## Team Members
- Lanie Louque
- Fabiya Mustari
- Nathan Evans

## Project Overview
Our team selected KubeSec, an existing Python-based project, to apply software quality assurance techniques.

The goal of this project is to practice software testing, identify potential issues, and improve software quality using different SQA activities.

## Completion Status and Reproduction

All three required technical activities are implemented: fuzzing 10 methods, adding forensic logging to 10 methods, and GitHub Actions continuous integration. The public repository, team README, report, and execution screenshots are present; the team has confirmed its spreadsheet entry. A teammate must still confirm submission of the repository URL on Canvas.

To reproduce our tests, use Python 3.11 and run these commands from the repository root:

```bash
python -m pip install pyyaml ruamel.yaml pandas numpy sarif-om jschema-to-python
python fuzz.py
python -m unittest test_forensics -v
python run_forensic_demo.py
```

The first command installs the same Python packages used in GitHub Actions. The remaining commands run 10,000 fuzzing cases, execute the five forensic unit tests, and create `forensics/forensic_log.jsonl` with ten successful scan records and one deliberately triggered error record. For automated reproduction, open the GitHub **Actions** tab, select **SQA Continuous Integration**, and use **Run workflow** on `main`. The workflow uploads `fuzzing-results` and `forensic-evidence` artifacts. The forensic demonstration substitutes the external `yq` line-number lookup, so it verifies forensic logging rather than complete scanner behavior.

## 1. Fuzz Testing
We used a Python fuzzing script (fuzz.py) to test the project with generated inputs.

Fuzz testing helps identify unexpected behavior, crashes, and potential software defects.

The script executes **1,000 generated cases for each of 10 methods** (10,000 total) with a fixed random seed. In the [verified merged-branch CI run](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46784972538), it recorded **1,227 exceptions**:

| Method | Tests | Exceptions |
| --- | ---: | ---: |
| `parser.checkIfWeirdYAML` | 1,000 | 612 |
| `parser.checkIfValidHelm` | 1,000 | 615 |
| The other eight tested methods | 8,000 | 0 |
| **Total** | **10,000** | **1,227** |

Sample error messages include `TypeError: argument of type 'NoneType' is not iterable` and equivalent messages for `bool` and `int` inputs. Both methods assume an iterable path-like input. Their handling of unexpected types could be improved by validating inputs or returning a controlled error. These are **exception occurrences, not 1,227 separate confirmed software bugs**; some malformed inputs may be outside the intended function contracts. No existing scanner behavior was changed to conceal these results.

The fuzzing results are saved in `fuzz-results.log` during GitHub Actions and uploaded as the `fuzzing-results` artifact.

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
- Uploads the fuzzing results as an artifact.
- Runs five forensic unit tests and the 10-method audit demo.
- Uploads a separate forensic-evidence artifact with logs and test output.

### CI Results
Our first workflow executions failed because of missing Python dependencies.

We reviewed the error messages and updated the dependency installation step.

After fixing the missing dependencies, the workflow ran successfully.

Verified merged-main workflow: [GitHub Actions run 46784972538](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46784972538).

Status: **Success**. Both `fuzzing-results` and `forensic-evidence` are uploaded. All five forensic unit tests passed. The audit demo generated 10 success records and one intentionally triggered error event.

The configured CI checks passed. The repository does not currently run the complete upstream KubeSec test suite because original `TEST_ARTIFACTS` fixtures are missing.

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

Fuzzing taught us to distinguish repeated exceptions caused by unexpected input types from separate confirmed software defects. Adding forensic logging to ten scanner methods taught us to record timestamps, findings, and errors without exposing configuration secrets or changing normal scanner results. Automating both activities with GitHub Actions taught us to troubleshoot dependencies, repeat tests consistently, and preserve execution evidence while recognizing that passing targeted checks does not prove the entire original application works.

## Conclusion
Our team integrated automated fuzzing for 10 methods, forensic logging for 10 scanner methods, and continuous integration using GitHub Actions. The merged workflow completed successfully with recorded test and audit evidence.

This project helped us understand how fuzzing, forensic logging, and CI support software quality assurance, while highlighting the difference between targeted tests and full application validation.
