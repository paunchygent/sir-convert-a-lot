"""Tests for the sudo environment-passing script contract.

Purpose:
    Fail when a repository script passes `--preserve-env=` to sudo again,
    because sudo 1.9.15p5 writes the named variable values to its log.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from tests.sir_convert_a_lot.operations.compose_wrapper_fakes import (
    _write_clean_environment_proof_stubs,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"
COMPOSE_ACTIONS_SCRIPT = REPO_ROOT / "scripts" / "devops" / "compose-actions.sh"


def test_no_script_uses_sudo_preserve_env() -> None:
    offending = sorted(
        path.relative_to(REPO_ROOT).as_posix()
        for path in SCRIPTS_DIR.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and "--preserve-env=" in path.read_text(encoding="utf-8", errors="ignore")
    )

    assert offending == []


def test_compose_wrapper_keeps_caller_variables_out_of_sudo_and_carries_secret(
    tmp_path: Path,
) -> None:
    fake_bin = tmp_path / "fake-bin"
    fake_bin.mkdir()
    log_path = tmp_path / "docker.log"
    _write_clean_environment_proof_stubs(fake_bin, log_path)

    env = os.environ.copy()
    env.update(
        {
            "PATH": f"{fake_bin}:{env['PATH']}",
            "COMPOSE_PROJECT_NAME": "caller-project",
            "DOCKER_TLS_VERIFY": "1",
            "DOCKER_CERT_PATH": "/caller/certs",
            "DOCKER_HOST": "tcp://caller:2376",
            "DOCKER_CONTEXT": "caller-context",
            "DOCKER_CONFIG": "/caller/docker-config",
            "SIR_CONVERT_A_LOT_DOCKER_USE_SUDO": "1",
            "SIR_CONVERT_A_LOT_COMPOSE_LABEL": "proof-compose",
            "SIR_CONVERT_A_LOT_COMPOSE_FILE": str(REPO_ROOT / "compose.yaml"),
            "SIR_CONVERT_A_LOT_COMPOSE_SECRETS_FILE": str(REPO_ROOT / "compose.secrets.yaml"),
            "SIR_CONVERT_A_LOT_AGENT_SECRETS_SET": "proof-set",
            "SIR_CONVERT_A_LOT_SERVICE_REVISION": "proof_rev",
            "SIR_CONVERT_A_LOT_EXPECTED_REVISION": "proof_rev",
        }
    )
    for key in (
        "SIR_CONVERT_A_LOT_COMPOSE_ENV_FILE",
        "SIR_CONVERT_A_LOT_COMPOSE_ENV_SNAPSHOT_DIR",
        "SIR_CONVERT_A_LOT_COMPOSE_RECREATE_CLAIM",
        "SIR_CONVERT_A_LOT_DEPS_RUNTIME",
    ):
        env.pop(key, None)

    result = subprocess.run(
        ["/bin/bash", str(COMPOSE_ACTIONS_SCRIPT), "build"],
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr
    log_text = log_path.read_text(encoding="utf-8")
    assert "secret=present" in log_text
    assert "compose_project_name=absent" in log_text
    assert "docker_tls_verify=absent" in log_text
    assert "docker_cert_path=absent" in log_text
    assert "docker_host=absent" in log_text
    assert "docker_context=absent" in log_text
    assert "docker_config=absent" in log_text
    assert "docker_buildkit=1" in log_text
