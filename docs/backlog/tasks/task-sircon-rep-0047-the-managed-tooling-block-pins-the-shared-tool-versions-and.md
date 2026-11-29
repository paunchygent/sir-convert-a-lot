---
type: task
id: TASK-SIRCON-REP-0047
title: The managed tooling block pins the shared tool versions and the repository passes check on them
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
  approval_evidence: Review 022182c4 (changes_requested; one high, the relock moved 123 root and 119 qwen package versions) and rereview 89632bee (approved, 437659d), retained under /home/paunchygent/apps/sir-convert-a-lot/.orchestration/context/sessions/01a2280b-2126-7155-9db4-de7b5689f5be/reviews/.
task_kind: repository
acceptance_criteria:
  - pdm run setup and pdm run check pass under runtime 0.11.492 with the managed block pinning pytest 9.2.0 and ruff 0.17.4, and ruff 0.17.4 reports no finding.
backlog_document_profile: contract-derived
---

## Implementation Contract

Runtime 0.11.492 (TASK-SKILL-REP-0729) refuses `pdm run setup` and `pdm run check` when a managed tooling pin differs
from the shared manifest without a declared version exception. A `[tool.repository-governance.exceptions.<tool>]`
entry now keeps only the repository's own settings table and no longer removes the tool's pin. This repository's
managed block (`dependency-groups.repository-governance-tooling`) dropped the pins of its excepted tools, so the gate
refuses it. The task runs `repository-governance-bindings sync --project-file pyproject.toml`, relocks every project
the sync changed, and fixes what ruff 0.17.4 reports.

## Contract Inputs

- Olof, 29 Nov 2026: the utility repositories move to the shared pins (pytest 9.2.0, ruff 0.17.4) rather than declaring
  version exceptions.
- skill-repository TASK-SKILL-REP-0729, decided terms D1-D4; runtime 0.11.492.

## Core Vertical And Performance

The managed block, the lock files and ruff fixes; no product behaviour changes.

## Validation

`pdm run setup` and `pdm run check` pass; the land check runs the whole suite.

## Stop Conditions

- A ruff 0.17.4 finding whose fix would change product behaviour.
- A resolver refusal for a shared pin.

## Decided Contract Terms

| ID  | Decided contract term                                                                                             |
| --- | ----------------------------------------------------------------------------------------------------------------- |
| D1  | The repository takes the shared pins pytest 9.2.0 and ruff 0.17.4, with no version exception (Olof, 29 Nov 2026). |

## Closeout

U1 (`a21d856`) synced the managed blocks of `.` and `qwen`, adding `pytest==9.2.0` and `ruff==0.17.4`; before it
`pdm run setup` and `pdm run check --plan` refused with exit 2 naming both pins in both projects. R1 (`437659d`)
relocked both projects from the `main` locks with `pdm lock --update-reuse`, so only ruff moved (0.15.22 to 0.17.4).
Setup, check plan, lint and typecheck exit 0 on pytest 9.2.0 and ruff 0.17.4. A bare root `ruff check` reports four
I001 findings in `qwen/tests` that `pdm run lint` does not; that configuration mismatch is outside this task.
