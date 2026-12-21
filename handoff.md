## Current

- `TASK-SIRCON-REP-0034` (owner: implementation lead `01a13ff5-237b`) repairs
  Qwen producer and installed-home backing equivalence and the stale `.agents`
  private-route codemap. Source proof passes 14 producer and 13 consumer tests,
  focused lint/format and types. Next: parent `081d9763-a35c` routes independent
  review of the branch commit. Hemma storage-migration hold:
  no Hemma commands until explicit parent-relayed release. Deferred CONV
  references remain parent-owned. [Contract](docs/backlog/tasks/task-sircon-rep-0034-accept-equivalent-qwen-bind-backing-and-correct-private.md).

- `TASK-SIRCON-06-01-04` (owner: parent `081d9763-a35c`) removes the retired
  Sir public edge. Source changes await independent review on
  `fix/retire-convert-public-edge`; no live mutation has run. Next: independent
  review, main integration, then user-approved live retirement. Apply and prove
  the Skill Repository default-host override before removing the Sir container
  and certificate. The parent owns the shared source and two deferred reference
  edits blocked by the shared docs hook. Namecheap CNAME deletion follows vhost
  retirement proof. [Authority](docs/decisions/adr-sircon-0014-retire-the-direct-sir-convert-public-hostname.md)
  and [task](docs/backlog/tasks/task-sircon-06-01-04-retire-the-sir-convert-public-edge-and-decouple-the-reserved.md).

- Shared `TASK-SKILL-REP-0316` activation remains parent `01a13b6a-7e50`-owned.
  Sir source task `TASK-SIRCON-REP-0033` is done after independent code and prose
  approval; 52 operations and 28 Qwen tests, focused types and named operations
  checks pass. Parent owns merge-only integration/main-only publication.
  Next: publish the shared procedure, then admit actual Hot backing and Docker
  binds through the held migration boundary. This source closeout establishes no
  host, GPU or service activation. The hourly scratch timer is retired
  (TASK-SIRCON-REP-0036).
  [Source task and review pointers](docs/backlog/tasks/task-sircon-rep-0033-adapt-sir-storage-maintenance-to-hot-ownership-and-shared.md).

- [TASK-SIRCON-REP-0029](docs/backlog/tasks/task-sircon-rep-0029-repair-exam-net-qti-export-to-the-confirmed-import-contract.md)
  is `done` and live-proven: integrated head `20797ab5` emits an
  `assessmentTest` with manifest dependency wiring, confirmed item lanes
  (`map_response`, exact-sum positive mappings, per-gap score split,
  single-criterion free text, stems inside interaction prompts,
  item-relative images), and fail-closed preflight validators with
  probe-derived fixtures. A teacher-overlay migration bundle imported live
  into Exam.net as seven flat questions with keys and points intact; the
  user confirmed closure on 2026-08-29. The empirical contract is governed
  as `REF-SIRCON-GENERAL-exam-net-qti-import-contract-empirical-observations`
  (stems-in-prompt rule included), superseding the vendor-reported strategy
  reference. Four narrow empirical unknowns stay open in that reference.
  The Sir exam runtime, including Exam.net export, has since been retired
  under TASK-SIRCON-07-04-01.

- [TASK-SIRCON-08-01-07](docs/backlog/tasks/task-sircon-08-01-07-adopt-remote-answer-key-model-profiles-with-a-daily-token.md)
  is `done` as history: published revision `a1319739` ran GPT-5.6 Luna as the
  exam-lane low-effort default with GLM-5.3-flash (OpenRouter) as a
  failover-only backup under one 5,000,000 token/day non-refundable UTC lease,
  with credentialed Hemma proofs of Luna success, one-shot GLM failover, and
  fail-closed exhaustion. TASK-SIRCON-07-04-01 removed the Sir exam lane and
  its answer-key provider runtime; exam conversion is Skriptoteket-owned.

- Skriptoteket `EPIC-SKRIPT-39` (active, with accepted `ADR-SKRIPT-0090`) is
  porting the exam-conversion domain into Skriptoteket by incremental
  strangler. Its walking skeleton `TASK-SKRIPT-39-01-01` is `done`
  (2026-08-29): the exam domain chain ported from this repo at `41be61a6`
  produces a byte-identical QTI package (sha256 `f36a4ae3…`) behind a lane
  switch defaulting to the Sir Convert path, proven through the authenticated
  HuleEdu ceremony. The cutover has happened: Skriptoteket executes exam
  conversion locally, and the Sir exam runtime is retired under
  TASK-SIRCON-07-04-01 (`done` 2026-09-30, with REP-0030 and REP-0032).
  Sir Convert keeps generic OCR/STT; production and STT stay offline by user
  decision. Before any restart, run the one-time retired-spec-fields migration
  per the service-operations runbook.

- [TASK-SIRCON-REP-0025](docs/backlog/tasks/task-sircon-rep-0025-complete-operations-handoff-and-parity-gated-governance.md)
  completed the shared-governance cutover. Product, Hemma, GPU, conversion,
  deployment, and Qwen behavior remain unchanged.

- `TASK-SIRCON-01-05-04` has published its bounded API/GPU-worker startup
  implementation. Its separately authorized Hemma current/stale-image proof
  has not run, so the task remains `in_progress`.

- `TASK-SIRCON-01-05-05` was introduced with `repository-governance` `0.11.25` at
  `1548765abc4f81e54cbe13f6112163da96fa8842` and contains the static
  Sir workload registry, adapters, inventory, CLI, focused tests, and operator
  contract. The repository-declared `operations` scope and coverage gate pass.
  No Hemma switching or production mutation ran; the task remains
  `in_progress` pending separately authorized live acceptance.
  Current state (TASK-SIRCON-REP-0043): Sir's static registry controller,
  inventory and CLI are deleted. Claims go through
  `hemma-services claim|redeploy|release sir-production` in skill-repository;
  Sir keeps the workload declarations and adapters. The retired public edge
  container must be stopped before Sir production is activated
  (service-operations runbook).

- Root quality has six Git-derived scopes: `service`, `conversion`, `speech`,
  `operations`, `research`, and `repository`. Select the owning scope;
  do not use the broad root aggregate as a routine commit gate.

- Active product authority remains in the current backlog, ADRs, references,
  and runbooks reached through the generated documentation doorway.

## Recent

- [TASK-SIRCON-REP-0048](docs/backlog/tasks/task-sircon-rep-0048-the-root-environment-installs-the-cpu-builds-of-torch.md#closeout)
  done 21 Dec 2026: the root environment holds CPU torch and no NVIDIA packages.
  Remake an older `.venv` with `pdm run setup`. The next production build makes
  a new dependency image with the same ROCm torch.
- [TASK-SIRCON-REP-0036](docs/backlog/tasks/task-sircon-rep-0036-retire-the-stale-sir-qwen-scratch-maintenance-user-timer.md)
  retired the Qwen scratch maintenance user timer and service on Hemma on
  2026-10-22 through the new `qwen-scratch-policy uninstall-timer`; code and
  prose reviews approved. On the user's instruction the same day, the unused
  `/srv/scratch/sir-convert-a-lot` leftovers (`task-347` 8.9G, `tools`, `bin`,
  `data`) and the July `.timer.task205-onactive.bak` were deleted; the directory
  itself remains empty.
- TASK-SIRCON-REP-0024 adopted the seven derived quality scopes while keeping
  Qwen as a separate PDM project.
- TASK-SIRCON-REP-0021 organized the root tests by behavior ownership and
  preserved the 1,444-test collection without running it as a cutover gate.
- The current governed corpus uses the shared Docs-as-Code contract; terminal
  records live under the canonical archive and remain historical.

## Facts

- Commits format staged Markdown automatically; the Markdown pre-commit hook only checks.
- Local commands use `pdm run run-local-pdm ...` when the repository wrapper is
  required.
- Hemma commands use the product-owned `pdm run run-hemma -- ...` transport.
- Qwen owns its separate project, Python constraint, dependencies, lock, and
  product commands.
- Production, deployment, conversion, GPU, training, and remote mutation require
  explicit task authority.

## Roots

- [Documentation](docs/index.md)
- [Backlog](docs/backlog/INDEX.md)
- [References](docs/reference/INDEX.md)
- [Runbooks](docs/runbooks/INDEX.md)
- [Durable session history](.codex/long-term-memory/index.md)
