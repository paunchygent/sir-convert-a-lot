---
type: task
id: TASK-SIRCON-REP-0050
title: Sir Convert-a-Lot takes the kind of its GPU workloads from the central card rules
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2027-01-01'
status: done
closeout_review:
  record: inline
  status: approved
  reviewer: ruthless-reviewer adb9ae89-930c-4bb2-a8ca-21d26fe80657
  decided_at: '2027-01-01T09:57:01+00:00'
  approval_protocol: agent-overseer:approved-review-closeout
  approval_evidence: TASK-SIRCON-REP-0050#closeout
acceptance_criteria:
  - Sir Convert-a-Lot sets no rule for the GPU cards on Hemma itself. The kind of its GPU workloads comes from `resources/hemma-workload.toml` in the skill repository.
task_kind: repository
backlog_document_profile: contract-derived
admission:
  host: hemma
  session: b8d50df3-2999-560b-a6bb-c68f5f55fc04
  turn: toolu_01LuqswP3F61Wpu8vMRYD5sQ
  quote: 'TASK-SIRCON-REP-0050: Sir Convert-a-Lot sets no rule for the GPU cards on Hemma itself. The kind of its GPU workloads comes from `resources/hemma-workload.toml` in the skill repository.'
  text_sha256: fafb54e84ff2905ed7ffe04869783607114ab61b1d0a893e3683e36b47c86997
---

## Implementation Contract

`resources/hemma-workload.toml` in the skill repository holds the kind of each GPU workload on Hemma
(TASK-SKILL-REP-1014). The composed host registry sets that kind on the declarations of every product.

1. `scripts/sir_convert_a_lot/devops/hemma_workload.py` declares no `kind` for `sir-production` and `sir-stt-sidecar`.
2. `tests/sir_convert_a_lot/operations/test_hemma_workload_declarations.py` expects that the declarations set no kind.

Non-goals: any change of a container, a service or a card.

## Contract Inputs

- Olof, 1 January 2027: D2 of TASK-SKILL-REP-1014 in the skill repository, and D1 below.

## Core Vertical And Performance

The host registry reads the declarations of Sir Convert-a-Lot, takes the kind from the central file and admits
`sir-production` as a service, as before. There is no performance concern.

## Validation

- `tests/sir_convert_a_lot/operations/test_hemma_workload_declarations.py`.
- On Hemma, after the landing: `hemma-services claims` shows `sir-production` with the kind `service`.

## Stop Conditions

- The installed card rules have no kind for a workload of Sir Convert-a-Lot.

## Decided Contract Terms

| ID  | Decided contract term                                                                                                                                               |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1  | Sir Convert-a-Lot sets no rule for the GPU cards on Hemma itself. The kind of its GPU workloads comes from `resources/hemma-workload.toml` in the skill repository. |

## Closeout

- Review `adb9ae89-930c-4bb2-a8ca-21d26fe80657` approved `cbcdb22` with no findings. The declaration test passes.
- The card rules of TASK-SKILL-REP-1014 run on Hemma since 1 January 2027, 13:39 UTC.
- Not done: the check that `hemma-services claims` shows `sir-production` with the kind `service`. Olof keeps this
  service switched off, so it has no claim.
