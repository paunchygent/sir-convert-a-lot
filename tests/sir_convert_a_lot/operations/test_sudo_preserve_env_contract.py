"""Tests for the sudo environment-passing script contract.

Purpose:
    Fail when a repository script passes `--preserve-env=` to sudo again,
    because sudo 1.9.15p5 writes the named variable values to its log.
"""

from __future__ import annotations

import os
from pathlib import Path

from tests.sir_convert_a_lot.operations.compose_wrapper_fakes import (
    _write_fake_agent_secrets,
    _write_fake_docker,
    _write_fake_sudo,
)
from tests.sir_convert_a_lot.operations.compose_wrapper_fixtures import _run_wrapper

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
    _write_fake_docker(fake_bin)
    _write_fake_sudo(fake_bin)
    _write_fake_agent_secrets(fake_bin)
    log_path = tmp_path / "docker.log"

    env = os.environ.copy()
    env.update(
        {
            "PATH": f"{fake_bin}:{env['PATH']}",
            "FAKE_DOCKER_LOG": str(log_path),
            "FAKE_DOCKER_LOG_SECRETS": "1",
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
            "SIR_CONVERT_A_LOT_AGENT_SECRETS_SET": "sir-convert-a-lot-prod",
            "SIR_CONVERT_A_LOT_SERVICE_REVISION": "proof_rev",
            "SIR_CONVERT_A_LOT_EXPECTED_REVISION": "proof_rev",
        }
    )
    for key in (
        "SIR_CONVERT_A_LOT_V2_API_KEY",
        "HF_TOKEN",
        "SIR_CONVERT_A_LOT_COMPOSE_ENV_FILE",
        "SIR_CONVERT_A_LOT_COMPOSE_ENV_SNAPSHOT_DIR",
        "SIR_CONVERT_A_LOT_COMPOSE_RECREATE_CLAIM",
        "SIR_CONVERT_A_LOT_DEPS_RUNTIME",
    ):
        env.pop(key, None)

    result = _run_wrapper(COMPOSE_ACTIONS_SCRIPT, ["build"], env)

    assert result.returncode == 0, result.stderr
    log_lines = log_path.read_text(encoding="utf-8").splitlines()
    sudo_compose_line = next(
        line
        for line in log_lines
        if line.startswith("sudo -n -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG ")
        and " docker compose " in line
    )
    assert "DOCKER_BUILDKIT=1" in sudo_compose_line
    assert "COMPOSE_DOCKER_CLI_BUILD=1" in sudo_compose_line
    assert "SIR_CONVERT_A_LOT_SERVICE_REVISION=proof_rev" in sudo_compose_line
    assert "SIR_CONVERT_A_LOT_EXPECTED_REVISION=proof_rev" in sudo_compose_line
    sudo_env_present = next(line for line in log_lines if line.startswith("sudo_env_present="))
    assert set(sudo_env_present.split("=", maxsplit=1)[1].split(",")) == {
        "SIR_CONVERT_A_LOT_V2_API_KEY",
        "HF_TOKEN",
    }
    assert "secret_env SIR_CONVERT_A_LOT_V2_API_KEY=present" in log_lines
    assert "secret_env HF_TOKEN=present" in log_lines
