---
type: task
id: TASK-SIRCON-REP-0046
title: The repository runs pytest at or above the shared pin 9.2.0
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2026-11-29'
status: proposed
closeout_review:
  record: inline
  status: not_started
task_kind: repository
acceptance_criteria:
  - pyproject declares pytest>=9.2.0 with no upper cap, pdm.lock and the venv hold pytest 9.2.0 or newer, and pdm run test passes on it in this repository.
backlog_document_profile: contract-derived
---

## Implementation Contract

## Contract Inputs

## Core Vertical And Performance

## Validation

## Stop Conditions

## Decided Contract Terms

| ID  | Decided contract term |
| --- | --------------------- |
