"""Lane fixtures for the compose wrapper test modules.

Purpose:
    Provide wrapper execution, fake environment propagation and lane
    environment builders shared by the local, production and remote-proof
    compose wrapper tests.

Relationships:
    - Uses the executable fakes from
      `tests.sir_convert_a_lot.operations.compose_wrapper_fakes`.
    - Imported by the compose wrapper and bounded startup test modules.
"""

from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path

from scripts.sir_convert_a_lot.devops.service_dependency_inputs import (
    build_project_dependency_image_identity_payload,
)
from tests.sir_convert_a_lot.operations.compose_wrapper_fakes import REPO_ROOT

SERVICE_REQUIREMENTS = REPO_ROOT / "docker" / "service-deps" / "service-requirements.txt"


def _write_fake_env_files(env: dict[str, str]) -> None:
    fake_values = {key: value for key, value in env.items() if key.startswith("FAKE_")}
    if not fake_values:
        return
    content = "".join(f"{key}={shlex.quote(value)}\n" for key, value in sorted(fake_values.items()))
    for directory in env.get("PATH", "").split(os.pathsep):
        if not directory:
            continue
        path = Path(directory)
        if (path / ".fake-bin").is_file():
            (path / "fake-env").write_text(content, encoding="utf-8")


def _run_wrapper(
    script_path: Path, args: list[str], env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    _write_fake_env_files(env)
    return subprocess.run(
        ["/bin/bash", str(script_path), *args],
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
    )


def _with_fake_hemma_env(env: dict[str, str]) -> dict[str, str]:
    """Return env values that satisfy the production-wrapper Hemma guard."""
    updated = dict(env)
    updated["SIR_CONVERT_A_LOT_CURRENT_HOSTNAME"] = "test-hemma"
    updated["SIR_CONVERT_A_LOT_HEMMA_LOCAL_HOSTNAME"] = "test-hemma"
    updated["SIR_CONVERT_A_LOT_HEMMA_ROOT"] = str(REPO_ROOT)
    updated["SIR_CONVERT_A_LOT_CURRENT_SKILL_REPOSITORY"] = str(REPO_ROOT / ".test-skills")
    updated["SIR_CONVERT_A_LOT_HEMMA_SKILL_REPOSITORY"] = str(REPO_ROOT / ".test-skills")
    return updated


def _with_fake_prod_compose_env(env: dict[str, str], tmp_path: Path) -> dict[str, str]:
    """Provide isolated source and snapshot directories for production Compose tests."""
    updated = dict(env)
    source_env = tmp_path / "prod-compose.env"
    source_env.write_text(
        "\n".join(
            (
                "SIR_CONVERT_A_LOT_SERVICE_REVISION=source_service_revision",
                "SIR_CONVERT_A_LOT_EXPECTED_REVISION=source_expected_revision",
                "SIR_CONVERT_A_LOT_V2_API_KEY=source-env-api-key",
                "HF_TOKEN=source-env-hf-token",
                "UNRELATED_SOURCE_VALUE=not-observed",
                "",
            )
        ),
        encoding="utf-8",
    )
    snapshot_dir = tmp_path / "compose-env-snapshots"
    updated["SIR_CONVERT_A_LOT_COMPOSE_ENV_FILE"] = str(source_env)
    updated["SIR_CONVERT_A_LOT_COMPOSE_ENV_SNAPSHOT_DIR"] = str(snapshot_dir)
    return updated


def _with_fake_remote_proof_trust_env(env: dict[str, str], tmp_path: Path) -> dict[str, str]:
    updated = dict(env)
    trust_dir = tmp_path / "remote-proof-trust"
    trust_dir.mkdir(parents=True)
    (trust_dir / "gateway-internal-identity-public-key.pem").write_text(
        "-----BEGIN PUBLIC KEY-----\nfake-test-key\n-----END PUBLIC KEY-----\n",
        encoding="utf-8",
    )
    remote_proof_env = tmp_path / "remote-proof.env"
    remote_proof_env.write_text(
        "\n".join(
            (
                (
                    "HULEEDU_INTERNAL_IDENTITY_REMOTE_PROOF_TRUST_PROFILE_JSON="
                    '\'{"key_id":"gateway-identity-rs256-v1"}\''
                ),
                "",
            )
        ),
        encoding="utf-8",
    )
    updated["SIR_CONVERT_A_LOT_REMOTE_PROOF_ENV_FILE"] = str(remote_proof_env)
    updated["SIR_CONVERT_A_LOT_REMOTE_PROOF_TRUST_DIR"] = str(trust_dir)
    updated.pop("HULEEDU_INTERNAL_IDENTITY_REMOTE_PROOF_TRUST_PROFILE_JSON", None)
    updated.pop("HULEEDU_INTERNAL_IDENTITY_REMOTE_PROOF_PUBLIC_KEY_HOST_PATH", None)
    return updated


def _current_rocm_identity() -> dict[str, str]:
    payload = build_project_dependency_image_identity_payload(
        project_root=REPO_ROOT,
        requirements_text=SERVICE_REQUIREMENTS.read_text(encoding="utf-8"),
        runtime_kind="rocm",
    )
    return {
        "dependency_hash": str(payload["dependency_hash"]),
        "dependency_image_hash": str(payload["dependency_image_hash"]),
        "recipe_hash": str(payload["recipe_hash"]),
    }
