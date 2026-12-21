---
type: task
id: TASK-SIRCON-REP-0048
title: The root environment installs the CPU builds of torch
repository: sir-convert-a-lot
owners:
  - kind: service
    id: sir-convert-a-lot
created: '2026-12-21'
status: done
closeout_review:
  record: inline
  status: approved
  reviewer: ruthless-reviewer 26604d58-8d14-4798-88fe-daae77cad761
  decided_at: '2026-12-21T22:22:53+00:00'
task_kind: repository
acceptance_criteria:
  - The root environment on Linux holds no NVIDIA, CUDA or triton package.
  - Only torch and torchvision change their build, and no package changes its version.
  - The Qwen project's lock and every ROCm and CPU torch pin of a container stay unchanged.
  - The committed service image inputs equal a new export, change no package version and name no package index.
  - The docling conversions, with and without OCR, give the same Markdown before and after.
  - The repository tests give the same result before and after, and a new worktree setup succeeds.
backlog_document_profile: contract-derived
---

## Implementation Contract

Docling and EasyOCR need torch and torchvision. The root lock took them from PyPI, where the Linux builds are the NVIDIA
builds. They brought 19 NVIDIA, CUDA and triton packages. No host has an NVIDIA card.

GPU work runs in the ROCm containers, which install their own torch. The service itself refuses to run docling without a
GPU. `hemma-repair-rocm-runtime` installs the ROCm torch in a host environment after `pdm install`, as before.

### Change

1. `pyproject.toml` declares the source `https://download.pytorch.org/whl/cpu`, which serves only torch and torchvision.
2. The Linux entries name `+cpu`, because the NVIDIA builds have the same version numbers and a sync compares only
   versions.
3. `pdm.lock` names its platforms: Linux x86-64, Linux arm64 and macOS 14 arm64. Linux and macOS have separate torch and
   torchvision entries.
4. `pdm.toml` and `qwen/pdm.toml` stop PDM from installing packages as links into the shared cache. PDM 2.29.2 cannot
   update a linked package, and cannot install two packages that share files. Because of this, `pdm run setup` failed in
   each new worktree on Hemma before this task: first on `opencv-python`, then on `mlflow`.
5. `export_service_requirements.py` drops the line for the PyTorch CPU index. PDM now writes that line into the export.
   Without this, the image build would search that index for all its packages.
6. `repair-hemma-rocm-runtime.sh` runs `ensurepip` before it uses pip. A new PDM environment has no pip. The older
   environment in the main checkout had it, so remaking that environment would break the script.

An environment made before this change must be made again: remove `.venv` and `qwen/.venv` and run `pdm run setup`.

### Containers

- `containers/`, the Dockerfiles, `rocm-runtime.env`, `cpu-runtime.env`, `qwen/pyproject.toml` and `qwen/pdm.lock` did
  not change. Each container keeps its torch build.
- The files `service-requirements.txt` and `service-dependency-inputs-*.json` in `docker/service-deps` come from the root
  lock, so they are generated again. They lose `cuda-toolkit`, `cuda-pathfinder` and the Windows-only `colorama` and
  `pywin32`, and two version markers become simpler. The image installs with `--no-deps`, so `cuda-toolkit` brought no
  NVIDIA library into it. No other package and no version changes.
- `test_prod_compose_wrapper.py` runs the generator on these files. It passes only when they agree with the lock.
- The inputs name the dependency image, so the next production build makes a new one. On 21 December 2026 Hemma had only
  `sir-convert-a-lot-deps-rocm:local` from July and no production container, so a build was needed before this task also.
  This task builds no image.

## Contract Inputs

- Olof, 21 December 2026, on trimming unused packages: "huleedu, then the other two".
- Olof, 21 December 2026, on pushing the finished trims to `main`: "Push all three when reviewed".
- TASK-HULE-REP-0352 and TASK-HULE-REP-0354 in huleedu made the same change there.

## Core Vertical And Performance

A new worktree gets a working environment with `pdm run setup`, and docling gives the same Markdown as before.

## Validation

Measured on Hemma on 21 December 2026, in one worktree with a new environment each time. The "before" environment used the
old lock with the new `pdm.toml` files, because setup failed without them.

| Measure                       | Before                 | After                  |
| ----------------------------- | ---------------------- | ---------------------- |
| Size of `.venv`               | 5732 MB                | 1903 MB                |
| Installed packages            | 191                    | 172                    |
| NVIDIA, CUDA, triton packages | 19                     | 0                      |
| torch, torchvision            | `+cu130`               | `+cpu`                 |
| Size of `qwen/.venv`          | 5771 MB                | 5771 MB                |
| Root tests                    | 1283 passed, 5 skipped | 1284 passed, 5 skipped |

- Docling ran on four PDFs without OCR and on one of them with EasyOCR. The Markdown matched byte for byte. The backend
  refuses to run without a GPU, so the probe replaced its device choice with the CPU. Two runs before the change also
  matched.
- `pdm run setup` succeeded for both projects in new environments, and `pdm lock --check` succeeded.
- The Qwen tests gave 426 passed after the change. The new test of the exporter is included in the root tests.
- 22 packages left the lock for the NVIDIA builds or for platforms that the lock does not name. No other package changed
  its version.
- In a new environment `python -m pip` failed. After `python -m ensurepip` it ran and found torch.
- Not tested: an image build, a conversion on the GPU, `hemma-repair-rocm-runtime`, and an installation on macOS or Linux
  arm64.

## Stop Conditions

- A use of CUDA in this environment.
- A changed torch build in a GPU container.
- A changed docling output, or a test that passes before and fails after.

## Decided Contract Terms

| ID  | Decided contract term                                                                                             |
| --- | ----------------------------------------------------------------------------------------------------------------- |
| D1  | Decided by the user, 2026-12-21: remove the unused heavy packages in sir-convert-a-lot, and push after the review |

## Closeout

Done 21 December 2026. Review: approved at `c91dc754` (ruthless-reviewer `26604d58-8d14-4798-88fe-daae77cad761`). No image was built and nothing
was deployed.
