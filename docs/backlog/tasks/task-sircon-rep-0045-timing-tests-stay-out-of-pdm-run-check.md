---
type: task
id: TASK-SIRCON-REP-0045
title: Timing tests stay out of pdm run check
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2026-11-29'
status: in_progress
closeout_review:
  record: inline
  status: not_started
task_kind: repository
acceptance_criteria:
  - The test producers that `pdm run check` runs deselect tests marked `timing`; `test_wait_zero_replay_succeeds_without_generic_worker_delay` carries the marker; `pdm run test-timing` runs it.
backlog_document_profile: contract-derived
---

## Implementation Contract

User decision (Olof, 29 Nov 2026): `pdm run check` runs no timing test in any repository. A test that asserts an
upper wall-clock bound fails on a loaded host, so it never belongs in an automatic check. skill-repository applies
the same decision in TASK-SKILL-REP-0723.

`test_wait_zero_replay_succeeds_without_generic_worker_delay`
(`tests/sir_convert_a_lot/speech/test_transcript_formatter_replay_fast_lane_v2.py:44`) asserts
`elapsed_seconds < 1.0` and runs in the `root-test` producer (`pytest-root`, `pytest -s`) that `pdm run check` uses.

Outcome (D1): `[tool.pytest.ini_options]` registers a `timing` marker and its `addopts` becomes
`-s -v -m "not timing"`, so every run without its own `-m` deselects timing tests. A script `test-timing` runs
`pytest -s -m timing {args}`; a later `-m` replaces the default.

Outcome (D2): every test that asserts an upper wall-clock bound carries `@pytest.mark.timing`; today that is the
test named above. A test that waits for an outcome under a deadline stays unmarked.

## Contract Inputs

- `pyproject.toml`: `[tool.pytest.ini_options]`, `[tool.pdm.scripts]`.
- `tests/sir_convert_a_lot/speech/test_transcript_formatter_replay_fast_lane_v2.py`.

## Core Vertical And Performance

`pdm run check` on a change to that test file deselects the marked test; `pdm run test-timing <file>` runs it.

## Validation

- `pdm run pytest-root <file>` deselects the marked test; `pdm run test-timing <file>` runs it.

## Stop Conditions

- None beyond the decided terms.

## Decided Contract Terms

| ID  | Decided contract term                                                                                   |
| --- | ------------------------------------------------------------------------------------------------------- |
| D0  | User decision (Olof, 29 Nov 2026): `pdm run check` runs no timing test in any repository.               |
| D1  | `timing` marker registered; default `addopts` deselects it; `test-timing` runs timing tests on request. |
| D2  | Every test that asserts an upper wall-clock bound carries `@pytest.mark.timing`.                        |
