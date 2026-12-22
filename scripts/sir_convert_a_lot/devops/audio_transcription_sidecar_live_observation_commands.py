"""Audio transcription sidecar observation command execution.

Purpose:
    Provide the bounded subprocess command boundary used by live STT
    observation producers and their tests.

Relationships:
    - Shared by the live observation runtime and CLI runner.
    - Keeps command capture separate from observation projection and backend
      probe semantics.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, Protocol

RuntimeMode = Literal["host", "docker"]


@dataclass(frozen=True, slots=True)
class RuntimeProbeTransport:
    """Docker runtime probe token transport decided once for a probe command."""

    command_prefix: tuple[str, ...]
    token_environment_args: tuple[str, ...]
    environment: Mapping[str, str] | None


def runtime_probe_transport(
    *,
    runtime_mode: RuntimeMode,
    environment: Mapping[str, str],
) -> RuntimeProbeTransport:
    """Decide the probe command prefix, Docker token flag and subprocess environment."""

    if runtime_mode == "host":
        return RuntimeProbeTransport((), (), None)
    hf_token = environment.get("HF_TOKEN", "")
    if not hf_token.strip():
        return RuntimeProbeTransport(("sudo", "-n"), (), None)
    return RuntimeProbeTransport(
        (
            "sudo",
            "-n",
            "-E",
            "-H",
            "env",
            "-u",
            "DOCKER_HOST",
            "-u",
            "DOCKER_CONTEXT",
            "-u",
            "DOCKER_CONFIG",
        ),
        ("-e", "HF_TOKEN"),
        {
            "HF_TOKEN": hf_token,
            "PATH": environment.get("PATH", os.environ.get("PATH", "")),
        },
    )


@dataclass(frozen=True, slots=True)
class CompletedCommand:
    """Completed subprocess output used by the observation producer."""

    returncode: int
    stdout: str
    stderr: str


class CommandRunner(Protocol):
    """Command execution boundary for host and Docker runtime probes."""

    def run(
        self,
        command: Sequence[str],
        *,
        timeout_seconds: float,
        environment: Mapping[str, str] | None = None,
    ) -> CompletedCommand:
        """Run one command and return captured output."""


@dataclass(frozen=True, slots=True)
class SubprocessCommandRunner:
    """Subprocess-backed command runner for operator CLI execution."""

    environment: Mapping[str, str] | None = None

    def run(
        self,
        command: Sequence[str],
        *,
        timeout_seconds: float,
        environment: Mapping[str, str] | None = None,
    ) -> CompletedCommand:
        """Run a command without stdin and return bounded captured output."""

        effective_environment = environment if environment is not None else self.environment
        try:
            result = subprocess.run(
                list(command),
                check=False,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                stdin=subprocess.DEVNULL,
                env=dict(effective_environment) if effective_environment is not None else None,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            return CompletedCommand(returncode=127, stdout="", stderr=str(exc))
        return CompletedCommand(
            returncode=result.returncode,
            stdout=result.stdout,
            stderr=result.stderr,
        )
