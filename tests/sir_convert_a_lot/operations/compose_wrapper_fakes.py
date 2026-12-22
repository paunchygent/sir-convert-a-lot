"""Shared executable fakes for the compose wrapper test modules.

Purpose:
    Provide the fake docker/sudo/agent-secrets binaries shared by the local,
    production and remote-proof compose wrapper tests.

Relationships:
    - Imported by the compose wrapper tests and the lane fixtures in
      `tests.sir_convert_a_lot.operations.compose_wrapper_fixtures`.
"""

from __future__ import annotations

import stat
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DEV_COMPOSE_SCRIPT = REPO_ROOT / "scripts" / "devops" / "dev-compose.sh"
PROD_COMPOSE_SCRIPT = REPO_ROOT / "scripts" / "devops" / "prod-compose.sh"
REMOTE_PROOF_COMPOSE_SCRIPT = REPO_ROOT / "scripts" / "devops" / "remote-proof-compose.sh"


def _mark_fake_bin(script_dir: Path) -> None:
    (script_dir / ".fake-bin").write_text("", encoding="utf-8")


def _write_fake_docker(script_dir: Path) -> None:
    fake_docker = script_dir / "docker"
    fake_docker.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "${script_dir}/fake-env" ]]; then
  # shellcheck source=/dev/null
  source "${script_dir}/fake-env"
fi

case "${1:-}" in
  compose)
    shift
    ;;
  image)
    case "${2:-}" in
      inspect)
        if [[ "${FAKE_DOCKER_IMAGE_EXISTS:-0}" != "1" ]]; then
          exit 1
        fi
        if [[ "${3:-}" == "--format" ]]; then
          case "${4:-}" in
            *sir-convert-a-lot.dependency-hash*)
              echo "${FAKE_DOCKER_LABEL_DEPENDENCY_HASH:-}"
              ;;
            *sir-convert-a-lot.recipe-hash*)
              echo "${FAKE_DOCKER_LABEL_RECIPE_HASH:-}"
              ;;
            *sir-convert-a-lot.dependency-image-hash*)
              echo "${FAKE_DOCKER_LABEL_DEPENDENCY_IMAGE_HASH:-}"
              ;;
            *)
              echo ""
              ;;
          esac
        fi
        exit 0
        ;;
      ls)
        if [[ -n "${FAKE_DOCKER_LOG:-}" && "${FAKE_DOCKER_LOG_BUILDS:-0}" == "1" ]]; then
          printf "image ls %s\\n" "${*:3}" >>"${FAKE_DOCKER_LOG}"
        fi
        exit 0
        ;;
      rm)
        if [[ -n "${FAKE_DOCKER_LOG:-}" && "${FAKE_DOCKER_LOG_BUILDS:-0}" == "1" ]]; then
          printf "image rm %s\\n" "${*:3}" >>"${FAKE_DOCKER_LOG}"
        fi
        exit 0
        ;;
    esac
    echo "fake-docker: unsupported image command: $*" >&2
    exit 90
    ;;
  ps)
    if [[ -n "${FAKE_DOCKER_LOG:-}" && "${FAKE_DOCKER_LOG_BUILDS:-0}" == "1" ]]; then
      printf "ps %s\\n" "${*:2}" >>"${FAKE_DOCKER_LOG}"
    fi
    exit 0
    ;;
  build)
    shift
    if [[ -n "${FAKE_DOCKER_LOG:-}" && "${FAKE_DOCKER_LOG_BUILDS:-0}" == "1" ]]; then
      printf "build %s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
    fi
    exit 0
    ;;
  buildx)
    if [[ "${2:-}" != "build" ]]; then
      echo "fake-docker: unsupported buildx command: $*" >&2
      exit 90
    fi
    shift 2
    if [[ -n "${FAKE_DOCKER_LOG:-}" && "${FAKE_DOCKER_LOG_BUILDS:-0}" == "1" ]]; then
      printf "buildx build %s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
    fi
    exit 0
    ;;
  tag)
    shift
    if [[ -n "${FAKE_DOCKER_LOG:-}" && "${FAKE_DOCKER_LOG_BUILDS:-0}" == "1" ]]; then
      printf "tag %s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
    fi
    exit 0
    ;;
  *)
    echo "fake-docker: expected compose/buildx/build/image/tag command, got: $*" >&2
    exit 90
    ;;
esac

if [[ "${1:-}" == "version" ]]; then
  echo "Docker Compose version v2.fake"
  exit 0
fi

if [[ -n "${FAKE_DOCKER_LOG:-}" ]]; then
  compose_env_files=()
  compose_args=("$@")
  for index in "${!compose_args[@]}"; do
    if [[ "${compose_args[index]}" == "--env-file" ]]; then
      compose_env_files+=("${compose_args[index + 1]}")
    fi
  done

  service_revision="${SIR_CONVERT_A_LOT_SERVICE_REVISION:-}"
  expected_revision="${SIR_CONVERT_A_LOT_EXPECTED_REVISION:-}"
  # Compose semantics: a process-environment variable wins over every env file;
  # among env files a later file overrides an earlier one.
  for compose_env_file in "${compose_env_files[@]}"; do
    while IFS= read -r env_line || [[ -n "${env_line}" ]]; do
      case "${env_line}" in
        SIR_CONVERT_A_LOT_SERVICE_REVISION=*)
          if [[ -z "${SIR_CONVERT_A_LOT_SERVICE_REVISION:-}" ]]; then
            service_revision="${env_line#*=}"
          fi
          ;;
        SIR_CONVERT_A_LOT_EXPECTED_REVISION=*)
          if [[ -z "${SIR_CONVERT_A_LOT_EXPECTED_REVISION:-}" ]]; then
            expected_revision="${env_line#*=}"
          fi
          ;;
      esac
    done <"${compose_env_file}"
  done

  printf "%s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
  printf "service_revision=%s expected_revision=%s\\n" \
    "${service_revision}" \
    "${expected_revision}" >>"${FAKE_DOCKER_LOG}"
  if [[ "${FAKE_DOCKER_LOG_SECRETS:-0}" == "1" ]]; then
    secret_probe_names=(
      SIR_CONVERT_A_LOT_V2_API_KEY
      HF_TOKEN
    )
    for secret_name in "${secret_probe_names[@]}"; do
      if [[ -n "${!secret_name:-}" ]]; then
        printf "secret_env %s=present\\n" "${secret_name}" >>"${FAKE_DOCKER_LOG}"
      else
        printf "secret_env %s=absent\\n" "${secret_name}" >>"${FAKE_DOCKER_LOG}"
      fi
    done
    env_secret_regex='^(SIR_CONVERT_A_LOT_V2_API_KEY|HF_TOKEN)='
    for compose_env_file in "${compose_env_files[@]}"; do
      printf "env_file_secret_lines %s=%s\\n" \
        "${compose_env_file}" \
        "$(grep -cE "${env_secret_regex}" "${compose_env_file}" || true)" \
        >>"${FAKE_DOCKER_LOG}"
      env_file_key_names="$(
        sed -n 's/^\\([A-Za-z_][A-Za-z0-9_]*\\)=.*/\\1/p' "${compose_env_file}" | paste -sd, -
      )"
      printf "env_file_keys %s=%s\\n" \
        "${compose_env_file}" \
        "${env_file_key_names}" \
        >>"${FAKE_DOCKER_LOG}"
    done
  fi
fi

exit 0
""",
        encoding="utf-8",
    )
    fake_docker.chmod(fake_docker.stat().st_mode | stat.S_IXUSR)
    _mark_fake_bin(script_dir)


def _write_fake_docker_without_compose_plugin(script_dir: Path) -> None:
    fake_docker = script_dir / "docker"
    fake_docker.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "${script_dir}/fake-env" ]]; then
  # shellcheck source=/dev/null
  source "${script_dir}/fake-env"
fi

if [[ "${1:-}" == "compose" && "${2:-}" == "version" ]]; then
  echo "fake-docker: compose plugin missing" >&2
  exit 1
fi
exit 0
""",
        encoding="utf-8",
    )
    fake_docker.chmod(fake_docker.stat().st_mode | stat.S_IXUSR)
    _mark_fake_bin(script_dir)


def _write_fake_sudo(script_dir: Path) -> None:
    fake_sudo = script_dir / "sudo"
    fake_sudo.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "${script_dir}/fake-env" ]]; then
  # shellcheck source=/dev/null
  source "${script_dir}/fake-env"
fi

if [[ -n "${FAKE_DOCKER_LOG:-}" ]]; then
  printf "sudo %s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
  if [[ -n "${SIR_CONVERT_A_LOT_V2_API_KEY:-}" || -n "${HF_TOKEN:-}" ]]; then
    observed_names=(
      SIR_CONVERT_A_LOT_V2_API_KEY
      HF_TOKEN
      COMPOSE_PROJECT_NAME
      DOCKER_TLS_VERIFY
      DOCKER_CERT_PATH
      DOCKER_HOST
      DOCKER_CONTEXT
      DOCKER_CONFIG
    )
    present_names_csv=""
    for observed_name in "${observed_names[@]}"; do
      if [[ -n "${!observed_name:-}" ]]; then
        if [[ -z "${present_names_csv}" ]]; then
          present_names_csv="${observed_name}"
        else
          present_names_csv="${present_names_csv},${observed_name}"
        fi
      fi
    done
    printf "sudo_env_present=%s\\n" "${present_names_csv}" >>"${FAKE_DOCKER_LOG}"
  fi
fi
sudo_args=("$@")
preserve_environment="0"
while [[ "${#sudo_args[@]}" -gt 0 ]]; do
  case "${sudo_args[0]}" in
    -n)
      sudo_args=("${sudo_args[@]:1}")
      ;;
    -E)
      preserve_environment="1"
      sudo_args=("${sudo_args[@]:1}")
      ;;
    -H)
      sudo_args=("${sudo_args[@]:1}")
      ;;
    --preserve-env=*)
      echo "fake-sudo: --preserve-env is retired; use -E" >&2
      exit 91
      ;;
    *)
      break
      ;;
  esac
done
if [[ "${preserve_environment}" != "1" ]]; then
  unset SIR_CONVERT_A_LOT_SERVICE_REVISION
  unset SIR_CONVERT_A_LOT_EXPECTED_REVISION
  unset SIR_CONVERT_A_LOT_V2_API_KEY
  unset HF_TOKEN
fi
exec "${sudo_args[@]}"
""",
        encoding="utf-8",
    )
    fake_sudo.chmod(fake_sudo.stat().st_mode | stat.S_IXUSR)
    _mark_fake_bin(script_dir)


def _write_fake_agent_secrets(script_dir: Path) -> None:
    fake_agent_secrets = script_dir / "agent-secrets"
    fake_agent_secrets.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "${script_dir}/fake-env" ]]; then
  # shellcheck source=/dev/null
  source "${script_dir}/fake-env"
fi

if [[ -n "${FAKE_DOCKER_LOG:-}" ]]; then
  printf "agent-secrets %s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
fi
set_name=""
args=("$@")
while [[ "${#args[@]}" -gt 0 ]]; do
  case "${args[0]}" in
    --set)
      set_name="${args[1]}"
      args=("${args[@]:2}")
      ;;
    --)
      args=("${args[@]:1}")
      break
      ;;
    *)
      args=("${args[@]:1}")
      ;;
  esac
done
case "${set_name}" in
  sir-convert-a-lot-prod)
    export SIR_CONVERT_A_LOT_V2_API_KEY="test-store-prod-key"
    export HF_TOKEN="test-store-hf-token"
    ;;
  sir-convert-a-lot-remote-proof)
    export SIR_CONVERT_A_LOT_V2_API_KEY="test-store-remote-proof-key"
    export HF_TOKEN="test-store-remote-proof-hf-token"
    ;;
  *)
    echo "fake-agent-secrets: unknown set: ${set_name}" >&2
    exit 3
    ;;
esac
exec "${args[@]}"
""",
        encoding="utf-8",
    )
    fake_agent_secrets.chmod(fake_agent_secrets.stat().st_mode | stat.S_IXUSR)
    _mark_fake_bin(script_dir)


def _write_fake_python(script_dir: Path) -> None:
    real_python = sys.executable
    fake_python = script_dir / "python"
    fake_python.write_text(
        f"""#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
if [[ -f "${{script_dir}}/fake-env" ]]; then
  # shellcheck source=/dev/null
  source "${{script_dir}}/fake-env"
fi

if [[ "${{1:-}}" == "-m" \\
  && "${{2:-}}" == "scripts.sir_convert_a_lot.devops.bounded_production_startup" \\
  && "${{3:-}}" == "prepare-image" ]]; then
  if [[ "${{FAKE_PREPARE_IMAGE_EXIT:-0}}" == "0" ]]; then
    printf "image_tag=%s\\n" "${{FAKE_PREPARE_IMAGE_TAG:-fake_prepared_head}}"
    printf "outcome=succeeded\\n"
  else
    printf "outcome=failed\\n"
    exit "${{FAKE_PREPARE_IMAGE_EXIT:-0}}"
  fi
  exit 0
fi
exec "{real_python}" "$@"
""",
        encoding="utf-8",
    )
    fake_python.chmod(fake_python.stat().st_mode | stat.S_IXUSR)
    _mark_fake_bin(script_dir)


def _write_fake_hemma_services(script_dir: Path) -> None:
    """Fake the operator `hemma-services` wrapper: log argv, print one claim result, exit.

    `FAKE_HEMMA_SERVICES_EXIT` selects one result the real command can produce:
    `0` is `succeeded` and `3` is `queued`, each with a transaction id, and `1`
    is the claim-lock `refused` result, which precedes a transaction and so has
    a `null` transaction id.
    """
    fake_hemma_services = script_dir / "hemma-services"
    fake_hemma_services.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "${script_dir}/fake-env" ]]; then
  # shellcheck source=/dev/null
  source "${script_dir}/fake-env"
fi

if [[ -n "${FAKE_DOCKER_LOG:-}" ]]; then
  printf "hemma-services %s\\n" "$*" >>"${FAKE_DOCKER_LOG}"
fi
exit_code="${FAKE_HEMMA_SERVICES_EXIT:-0}"
case "${exit_code}" in
  0)
    outcome="succeeded"
    reason=""
    transaction_id='"fake-transaction-id"'
    ;;
  3)
    outcome="queued"
    reason="queued position 1 awaiting fake-holder"
    transaction_id='"fake-transaction-id"'
    ;;
  1)
    outcome="refused"
    reason="host claim lock is held by another transaction"
    transaction_id="null"
    ;;
  *)
    printf "unsupported FAKE_HEMMA_SERVICES_EXIT %s\\n" "${exit_code}" >&2
    exit 64
    ;;
esac
printf '{"outcome": "%s", "reason": "%s", "target_identity": "%s", "transaction_id": %s}\\n' \\
  "${outcome}" "${reason}" "${2:-}" "${transaction_id}"
exit "${exit_code}"
""",
        encoding="utf-8",
    )
    fake_hemma_services.chmod(fake_hemma_services.stat().st_mode | stat.S_IXUSR)
    _mark_fake_bin(script_dir)
