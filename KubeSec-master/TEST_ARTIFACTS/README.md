# Original KubeSec test fixtures

This folder restores 71 YAML/YML sample files from the instructor-provided `slikube.zip`, corresponding to the public upstream KubeSec test fixtures. No existing Python code was modified.

Five files from the original ZIP were intentionally not published because of embedded private-key material, encoded secrets, or credential-like content previously flagged by GitHub:
- `hello.values.yaml`
- `sni.values.yaml`
- `helm.values.yaml`
- `helm.stackgres.yaml`
- `special.secret1.yaml`

**Verification:** Running `python -m unittest TEST_PARSING -v` from `KubeSec-master/` with these 71 fixtures passed all 23 original parser tests in a local Python environment.

The current GitHub Actions workflow still runs the assignment's fuzzing and forensic tests. It does not automatically run all original KubeSec test modules. For tests that specifically require one of the five excluded fixtures, use the instructor-provided original archive locally and handle its credentials securely.
