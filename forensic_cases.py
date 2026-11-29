"""Test fixtures for the 10 instrumented scanner methods."""

CASES = [
    ("scanForSecrets", "synthetic in-memory YAML"),
    ("scanForOverPrivileges", "test.sample.pod.yaml"),
    ("scanForMissingSecurityContext", "tp_secu_context_miss.yaml"),
    ("scanForDefaultNamespace", "present.deployment.default.yaml"),
    ("scanForResourceLimits", "nginx.deployment.result.yaml"),
    ("scanForRollingUpdates", "gcr.deployment.yaml"),
    ("scanForMissingNetworkPolicy", "nginx.deployment.result.yaml"),
    ("scanDockerSock", "docker.sock.yaml"),
    ("scanForHostNetwork", "host-net-tp.yaml"),
    ("scanForHTTP", "fp.http.yaml"),
]
