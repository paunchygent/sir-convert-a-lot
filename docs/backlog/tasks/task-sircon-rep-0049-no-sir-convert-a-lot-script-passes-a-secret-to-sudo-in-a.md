---
type: task
id: TASK-SIRCON-REP-0049
title: No Sir Convert-a-Lot script passes a secret to sudo in a form that sudo logs
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2026-12-22'
status: done
closeout_review:
  record: inline
  status: approved
  reviewer: ruthless-reviewer
  decided_at: '2026-12-22T21:06:31+00:00'
  approval_protocol: agent-overseer:approved-review-closeout
  approval_evidence: 'Review b6a68168 (changes_requested, three medium) at a24fc4f; all three mediums admitted on repair commit 2c9c5c8 with focused proof: the changed test files pass one at a time, lint and typecheck pass, and git diff --check is clean. Retained review: session 01a29f6d-0b37-7441-be07-a99f44dac791 evidence/reviews/b6a68168-9df2-437c-99a5-0cba3dbbc1d8/review.md.'
task_kind: repository
acceptance_criteria:
  - Every sudo call that carried named secret variables has the form sudo [-n] -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG <command>.
  - HOME stays /root under these calls, and they reach only the production Docker daemon.
  - One test fails when a script uses --preserve-env= again.
  - Only the intended variables reach sudo, and the two HF_TOKEN subprocess paths carry only HF_TOKEN and PATH.
  - The secrets keep their values, and no secret value enters code, tests, documents or output.
backlog_document_profile: contract-derived
---

## Implementation Contract

sudo 1.9.15p5 on Hemma writes the value of each variable named in `--preserve-env=<names>` to its log. Sir
Convert-a-Lot scripts use this form to carry secrets to root. The form comes from skill-repository `EPIC-SKILL-18`
decided terms D8 and D18. HuleEdu makes the same change in `TASK-HULE-REP-0366`.

### Change

Each such call becomes:

```text
sudo [-n] -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG <command>
```

`[-n]` stays where the call has it now. `-E` carries the environment without names on the sudo command line. `-H` keeps
HOME at `/root`. `env -u` removes the three Docker variables, so that only the production daemon is reached. The secrets
keep their values.

`sudo -E` also passes every other variable of the caller, so a caller `COMPOSE_PROJECT_NAME`, `DOCKER_TLS_VERIFY` or
`DOCKER_CERT_PATH` changes what a production command does. Where `agent-secrets` supplies the secrets
(`scripts/devops/compose-actions.sh`, `scripts/sir_convert_a_lot/devops/bounded_production_startup_runtime.py`), start it
with a clean environment:

```text
env -i HOME="$HOME" PATH="$PATH" agent-secrets run --set <set> -- ... sudo [-n] -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG <command>
```

or pass that environment to the Python subprocess. The two HF_TOKEN paths
(`tts_sidecar_benchmark_runtime.py` and `audio_transcription_sidecar_live_observation_runtime.py`) run the subprocess
with only `HF_TOKEN` and `PATH`. Other variables that a command needs today stay as explicit assignments. No secret
value becomes a command argument.

## Contract Inputs

- Olof approved the work on 22 December 2026.
- Code:
  - `scripts/devops/compose-actions.sh:194`
  - `scripts/sir_convert_a_lot/devops/bounded_production_startup_runtime.py:128`
  - `scripts/sir_convert_a_lot/devops/tts_sidecar_benchmark_runtime.py:83-93`, `248`, `271`, `313` and `336`
  - `scripts/sir_convert_a_lot/devops/audio_transcription_sidecar_live_observation_runtime.py:403`
- Tests in `tests/sir_convert_a_lot`:
  - `operations/compose_wrapper_fakes.py`
  - `operations/test_bounded_production_startup.py`
  - `operations/test_prod_compose_wrapper.py`
  - `operations/test_remote_proof_compose_wrapper.py`
  - `operations/test_compose_secrets_overlay_contract.py`
  - `speech/test_tts_sidecar_hemma_benchmark.py`
  - `speech/test_audio_transcription_sidecar_live_observation_runtime.py`
- A repository search for `preserve-env` and `preserve_env` on 22 December 2026 found no other script. It left out
  generated, data and environment directories. The closed tasks `TASK-SIRCON-REP-0039` to `0041` quote the old form and
  stay unchanged.

## Core Vertical And Performance

A production compose action and each sidecar run get their secrets through sudo, and the sudo log holds no secret value.

## Validation

- Run the unit's own test files, which are the test files above and the file that holds the new test.
- The new test fails when a script uses `--preserve-env=` again.
- Do not put a secret value in code, tests, documents or output. Do not read the sudo log to prove the change, because
  old entries hold secret values.

## Stop Conditions

- A call that cannot use the decided form.
- A call that needs HOME other than `/root`, or a Docker daemon other than the production daemon.
- A secret value that would enter code, tests, documents or output.

## Decided Contract Terms

| ID  | Decided contract term                                                                                                                                                                                                            |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1  | Each such call becomes `sudo [-n] -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG <command>`, with `agent-secrets` started under `env -i HOME="$HOME" PATH="$PATH"` or the equivalent Python subprocess environment. |
| D2  | HOME stays `/root`, only the production Docker daemon is reached, and caller variables other than the intended ones do not reach sudo.                                                                                           |
| D3  | One test fails when a script uses `--preserve-env=` again.                                                                                                                                                                       |
| D4  | The secrets keep their values.                                                                                                                                                                                                   |
| D5  | The two HF_TOKEN subprocess paths carry only `HF_TOKEN` and `PATH`; other needed variables stay explicit assignments.                                                                                                            |

## Closeout

Done 22 December 2026. Review: changes_requested at `a24fc4f` (ruthless-reviewer
`b6a68168-9df2-437c-99a5-0cba3dbbc1d8`); all three medium findings admitted on repair commit
`2c9c5c8` with focused proof.

- Medium 1: `run_compose_wrapped` duplicated the snapshot key list and started `agent-secrets` with
  caller variables on the direct Docker branch, violating D1 and D2. Repair: `COMPOSE_DYNAMIC_KEYS`
  is the single key list for the snapshot and the explicit assignments, and both branches start one
  clean `env -i HOME="$HOME" PATH="$PATH" agent-secrets` command, with only the elevation prefix
  different.
- Medium 2: the STT live observation made the Docker token decision in three places and grew the
  runtime to 503 lines, so `-E` safety depended on a separate predicate. Repair:
  `audio_transcription_sidecar_live_observation_commands.runtime_probe_transport` decides the
  prefix, the `-e HF_TOKEN` flag and the restricted `HF_TOKEN`/`PATH` mapping together; the runtime
  uses that result once and is 473 lines.
- Medium 3: `compose_wrapper_fakes.py` added a second executable fake set that did not model `-E`
  and only observed Docker after `env -u`, and the remote-proof fake supplied only one secret.
  Repair: the second set is removed; the existing fakes log one presence-only `sudo_env_present`
  observation at the secret-bearing sudo entry, the remote-proof fake supplies both dummy secrets
  with the real set names, and lane fixtures moved to `compose_wrapper_fixtures.py`. The fakes
  module is 428 lines.
