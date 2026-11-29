---
type: task
id: TASK-SIRCON-REP-0045
title: Timing tests stay out of pdm run check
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
  - The test producers that `pdm run check` runs deselect tests marked `timing`; `test_wait_zero_replay_succeeds_without_generic_worker_delay` carries the marker; `pdm run test-timing` runs it.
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
