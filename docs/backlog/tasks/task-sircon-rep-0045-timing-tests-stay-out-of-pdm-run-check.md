---
type: task
id: TASK-SIRCON-REP-0045
title: Timing tests stay out of pdm run check
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2026-11-29'
status: done
closeout_review:
  record: inline
  status: approved
  reviewer: ruthless-reviewer
  decided_at: '2026-11-29'
  approval_protocol: agent-overseer:approved-review-closeout
  approval_evidence: Review 6a9a2666 (changes requested, two medium) at aaf5a02; both mediums admitted on repair commit 42d8972 with focused proof (check plan shows -m 'not timing' on root-test and qwen-test; PYTEST_ADDOPTS='-m timing' no longer selects timing tests; two more timing marks) and pdm run check passing at 42d8972; retained under sir-convert-a-lot .orchestration/context/sessions/01a2254c-203f-7528-8139-299758464ba1/evidence/reviews/task-sircon-rep-0045-aaf5a02.md.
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

Outcome (D1): the `root-test` and `qwen-test` producers pass `-m "not timing"` as declared arguments, so `PYTEST_ADDOPTS` cannot re-enable timing tests in `pdm run check`. `[tool.pytest.ini_options]` and `qwen/pyproject.toml` register a `timing` marker and its `addopts` becomes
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

## Closeout

aaf5a02 registers `timing`, deselects it in root `addopts`, adds `test-timing` and marks the replay test. 42d8972
repairs review findings F1 and F2: both check producers pass `-m "not timing"`, qwen registers the marker, and
`test_child_process_timeout_kills_long_running_replay` and `test_run_benchmark_writes_expected_payload` carry the
marker. `pdm run check` passed at 42d8972.
