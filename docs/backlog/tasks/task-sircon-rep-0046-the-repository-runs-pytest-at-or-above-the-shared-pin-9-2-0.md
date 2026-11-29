---
type: task
id: TASK-SIRCON-REP-0046
title: The repository runs pytest at or above the shared pin 9.2.0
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
  approval_evidence: Review 2c038aca (approved), retained at /home/paunchygent/apps/power-platform-emulator/.orchestration/context/sessions/01a2280b-15cd-7fec-8e1c-f024d30a062f/evidence/reviews/TASK-SIRCON-REP-0046.md.
task_kind: repository
acceptance_criteria:
  - pyproject declares pytest>=9.2.0 with no upper cap, pdm.lock and the venv hold pytest 9.2.0 or newer, and pdm run test passes on it in this repository.
backlog_document_profile: contract-derived
---

## Implementation Contract

The repository runs pytest at or above the shared pin 9.2.0, as a floor with no upper cap. Before this task pyproject.toml:46 and qwen/pyproject.toml:42 declared `pytest>=8.4.2` in their dev groups; 9.1.1 was locked and installed in both projects. The `[tool.repository-governance.exceptions.pytest]` entry and the managed tooling block stay unchanged; TASK-SKILL-REP-0729 changes what that exception covers.

## Contract Inputs

- Olof, 29 Nov 2026: the utility repositories must not lag the shared pytest pin; at least 9.2.0, not a pin forever.
- Explorer 0b825939 (skill-repository retained root 01a22448-3078-74dd-8e34-33074a468811): declared, locked and installed pytest versions; no installed plugin caps pytest below 9.2.

## Core Vertical And Performance

One requirement line and its lock; no runtime behaviour changes.

## Validation

`.venv/bin/python -m pytest --version` shows 9.2.0; `pdm run test` passes; the land check runs the whole suite.

## Stop Conditions

A resolver refusal, or a failure not caused by pytest 9 changes.

## Decided Contract Terms

| ID  | Decided contract term                                                          |
| --- | ------------------------------------------------------------------------------ |
| D1  | The repository declares `pytest>=9.2.0` with no upper cap (Olof, 29 Nov 2026). |

## Closeout

U1 (1f951aa) set the floor and relocked: pytest 9.2.0 installed in both projects; root suite 1283 passed, qwen suite 426 passed; the generated docker/service-deps files are byte-identical to the generator output from the new lock. Review 2c038aca approved it.
