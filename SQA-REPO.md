# Quality Quest - Fall 2026 SQA Project

## Completion

All required repository activities are implemented: the original KubeSec project is included, team information is listed in [README.md](README.md), and the repository contains fuzz testing, forensic instrumentation, GitHub Actions CI, test results, logs, and screenshots. Team names and emails appear in the README; registration in the course's external team spreadsheet cannot be verified from this repository.

## Identify the Implementation

- [KubeSec-master/](KubeSec-master/) contains the original Python project and its tests.
- [fuzz.py](fuzz.py) fuzzes ten selected parser and scanner methods.
- [KubeSec-master/scanner.py](KubeSec-master/scanner.py) applies forensic instrumentation to ten scanner methods; [KubeSec-master/forensic_logger.py](KubeSec-master/forensic_logger.py) implements the audit logger.
- [test_forensics.py](test_forensics.py) tests the instrumentation, and [run_forensic_demo.py](run_forensic_demo.py) reproduces the demonstration.
- [.github/workflows/sqa-ci.yml](.github/workflows/sqa-ci.yml) runs fuzzing, forensic tests, the demo, and artifact uploads.
- [evidence/](evidence/) contains the run summary and labeled screenshots; [forensics/forensic_log.jsonl](forensics/forensic_log.jsonl) is the local demonstration log.

## Fuzz Testing and Findings

The script runs 1,000 cases against each of ten methods (10,000 executions total). The successful [GitHub Actions run 46797003307](https://github.com/lpl0007/QUALITYQUEST-FALL2026-SQA/actions/runs/46797003307), on implementation commit `db3f49f`, uploaded the `fuzzing-results` artifact with these results:

| Method(s) | Exception occurrences |
| --- | ---: |
| `parser.checkIfWeirdYAML` | 612 |
| `parser.checkIfValidHelm` | 615 |
| `parser.keyMiner`, `parser.getKeyRecursively`, `parser.getValuesRecursively`, `parser.getValsFromKey`, `scanner.isValidUserName`, `scanner.isValidPasswordName`, `scanner.checkIfValidSecret`, `scanner.checkIfValidKeyValue` | 0 |
| **Total** | **1,227** |

Both reported methods raise `TypeError` when given non-string, non-iterable values such as `None`, booleans, or integers: they perform substring-membership checks on their input. These methods are intended to check path strings; the input validation behavior remains unchanged. The 1,227 figure counts repeated exception occurrences, not unique or independently confirmed bugs.

## Forensic Instrumentation

The `@forensic_scan` decorator is applied to ten scanner methods: `scanForSecrets`, `scanForOverPrivileges`, `scanForMissingSecurityContext`, `scanForDefaultNamespace`, `scanForResourceLimits`, `scanForRollingUpdates`, `scanForMissingNetworkPolicy`, `scanDockerSock`, `scanForHostNetwork`, and `scanForHTTP`.

The audit log records a UTC timestamp, method, source filename (basename only), status, finding count, and duration; errors also record the exception type. It does not record configuration contents or secret values. The five forensic unit tests passed, including checks that results are unchanged, exceptions are re-raised, and secret values are absent from logs. The demo creates ten success records and one intentionally triggered `FileNotFoundError` record. Its optional `yq` line-number lookup is stubbed.

## Continuous Integration and Evidence

The workflow at [.github/workflows/sqa-ci.yml](.github/workflows/sqa-ci.yml) uses Python 3.11, installs dependencies, runs the fuzz script and forensic unit tests, generates the forensic demo, and uploads `fuzzing-results` and `forensic-evidence` artifacts. The successful implementation run linked above completed every step; its downloaded artifacts confirm the results reported here. Subsequent changes in this branch are limited to this report, evidence summary, and the reproduced demo log. [evidence/ci-run-summary.txt](evidence/ci-run-summary.txt) records the execution details, and [evidence/screenshots/README.md](evidence/screenshots/README.md) identifies the five screenshots and their source run.

## How to Replicate the Work

From the repository root, using Python 3.11:

```bash
python -m pip install pyyaml ruamel.yaml pandas numpy sarif-om jschema-to-python
python fuzz.py
python -m unittest test_forensics -v
python run_forensic_demo.py
```

The fuzz results print to the terminal. The forensic demo writes `forensics/forensic_log.jsonl`; the Actions workflow also makes both named artifacts downloadable from its run page. To run the original KubeSec test suite separately, use:

```bash
cd KubeSec-master
python -m unittest discover -s . -p 'TEST_*.py' -v
```

That inherited suite was not part of the SQA workflow and is not green in this environment: 96 of 166 tests errored, mostly because tests expect external fixtures at hard-coded paths; some also require the `yq` executable. These legacy test limitations do not affect the successful fuzzing and forensic checks above.

## Three Sentences on What We Learned

1. We learned to configure GitHub Actions to install dependencies, run automated checks, and preserve their outputs as downloadable artifacts.
2. We learned that fuzzing can reveal repeated type-related exceptions and that exception occurrences must not be presented as distinct confirmed bugs.
3. We learned to add useful forensic execution metadata while protecting secret contents and verifying that instrumentation preserves scanner results.
