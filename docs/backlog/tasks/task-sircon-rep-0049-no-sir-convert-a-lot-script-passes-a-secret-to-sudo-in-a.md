---
type: task
id: TASK-SIRCON-REP-0049
title: No Sir Convert-a-Lot script passes a secret to sudo in a form that sudo logs
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2026-12-22'
status: ready
closeout_review:
  record: inline
  status: not_started
task_kind: repository
acceptance_criteria:
  - Every sudo call that carried named secret variables has the form sudo [-n] -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG <command>.
  - HOME stays /root under these calls, and they reach only the production Docker daemon.
  - One test fails when a script uses --preserve-env= again.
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

| ID  | Decided contract term                                                                                     |
| --- | --------------------------------------------------------------------------------------------------------- |
| D1  | Each such call becomes `sudo [-n] -E -H env -u DOCKER_HOST -u DOCKER_CONTEXT -u DOCKER_CONFIG <command>`. |
| D2  | HOME stays `/root`, and only the production Docker daemon is reached.                                     |
| D3  | One test fails when a script uses `--preserve-env=` again.                                                |
| D4  | The secrets keep their values.                                                                            |
