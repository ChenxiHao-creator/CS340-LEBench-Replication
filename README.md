# CS340 LEBench Replication: KPTI & PCID Overhead Analysis

> **Course Project**: CS340 Operating Systems — Paper Replication
> **Reference Paper**: Xiang (Jenny) Ren, Kirk Rodrigues, Luyuan Chen, Camilo Vega, Michael Stumm, Ding Yuan. *An Analysis of Performance Evolution of Linux's Core Operations*. SOSP 2019.
> **Upstream Benchmark**: [LinuxPerfStudy/LEBench](https://github.com/LinuxPerfStudy/LEBench), pinned at commit `6aa7801a107d26e45eb65c7d827c7ea08059a3d3` (recorded in [`original_commit.txt`](./original_commit.txt), fetched automatically by [`code/setup_lebench.sh`](./code/setup_lebench.sh)).
> **Final version**: tagged `v1.0`.

---

## 1. Group Members

| Name | Student ID | GitHub | Main contributions |
|---|---|---|---|
| 郝晨熙 (Hao Chenxi) | 1240014126 | @ChenxiHao-creator | Repo setup, README, Extension E1 (KPTI dilution curve), logs |
| 邓雯煊 (Deng Wenxuan) | 1240000381 | @dengwenxuan2024 | Benchmark runners (`run1_local.sh`, `run2_local.sh`, E2 concurrent runner), raw logs |
| 苏弘雨 (Su Hongyu) | 1240001242 | @suhongyu1220 | Aggregation/plotting pipeline, deviations tracking, Extension E2 analysis |
| 张涵韵 (Zhang Hanyun) | 1240000650 | @hanyun820 | State A/B/C runs on bare-metal machine, Extension E3 data, charts |

Every member pushed substantive commits from their own GitHub account, consistent with the contribution statement in the Final Report.

---

## 2. Project Overview

This repository replicates the **LEBench** syscall microbenchmark (SOSP 2019) to quantify the performance overhead caused by **Kernel Page-Table Isolation (KPTI)** and evaluate the hardware mitigation provided by **Process-Context Identifiers (PCID)**.

All experiments run with a single kernel version per machine under strict single-variable control, varying **only** kernel boot parameters:

### Direction 1 — KPTI latency penalty across read working-set sizes (paper Fig. 1 & §4.1.1)

* **Comparison**: State A (`pti=off`) vs. State B (`pti=on nopcid`)
* **Workloads**: `small-read` (1 page), `med-read` (10 pages), `big-read` (10,000 pages)
* **Mechanism (Amdahl dilution effect)**: the fixed ~400–500-cycle `CR3`-switching cost of each KPTI boundary crossing severely inflates `small-read` latency, while its relative impact is diluted in `big-read` workloads where bulk data copying dominates.

### Direction 2 — PCID hardware mitigation for KPTI overhead (paper Fig. 3)

Three kernel boot states, same kernel, same machine — boot parameter is the only variable:

| State | Boot parameters | Meaning |
|---|---|---|
| **A** | `pti=off nopcid nomodeset` | Baseline without KPTI |
| **B** | `pti=on nopcid nomodeset` | KPTI on, PCID disabled (TLB flush on every address-space switch) |
| **C** | `pti=on nomodeset` | KPTI on, PCID hardware optimization active |

* **Hardware-level evidence**: `perf stat` collects `cycles` and `dTLB-load-misses` (`cpu/event=0xcb,umask=0x01/`) alongside latency measurements, connecting syscall overhead with microarchitectural TLB behavior.

### Extensions

* **E1 — KPTI dilution curve** (`Extension/extension_dilution.py`): sweep of read working-set sizes with per-machine attribution; outputs `Extension/extension_result/extension1_dilution_curve.png` and `extension1_dilution_table.csv`.
* **E2 — Two LEBench instances sharing one core**: `Extension/extension2_run_one_concurrent.sh` runs one LEBench instance pinned to a chosen core (`taskset`) under `perf stat`; two copies launched concurrently produce the shared-core scenario. Raw logs live in `Extension/extension_log/`; analysis write-up in `Extension/extension_result/extension2_analysis.md`.
* **E3 — I/O path comparison (io_uring vs. psync)** (`Extension/extension3/`): raw `fio`/`perf` outputs and environment records under states A/B.

---

## 3. Repository Structure

```text
CS340-LEBench-Replication/
├── code/                                   # All benchmark & analysis code
│   ├── setup_lebench.sh                    # Fetch upstream LEBench at the pinned commit and build it
│   ├── precheck.sh                         # Environment validation before every run
│   ├── run1_local.sh                       # Direction 1 runner
│   ├── run2_local.sh                       # Direction 2 runner (adds perf stat collection)
│   ├── plot_result.py                      # Single-run log parser / plotter
│   ├── direction_combined_table_code.py    # Group aggregation -> Excel workbook
│   └── direction_combined_barchart_code.py # Workbook -> comparison charts
├── Extension/
│   ├── extension_dilution.py               # E1 dilution-curve generator
│   ├── extension2_run_one_concurrent.sh    # E2 single-instance shared-core runner
│   ├── extension3/                         # E3 raw inputs (fio/perf outputs, env records)
│   ├── extension_log/                      # E2 shared-core run logs (stateB/stateC × run × instance)
│   └── extension_result/                   # Extension outputs & analysis write-ups
│       ├── extension1_dilution_curve.png
│       ├── extension1_dilution_table.csv
│       └── extension2_analysis.md
├── logs/                                   # Raw run logs, per-member CSVs and perf stat outputs
│   ├── dengwenxuan/  haochenxi/  suhongyu/  zhanghanyun/
│   └── perf_All/                           # Pooled perf stat outputs
├── results/                                # Final tables, charts & documentation
│   ├── Direction2_PCID_Analysis.xlsx       # Regenerated by code/direction_combined_table_code.py
│   ├── KPTI Latency & PCID Mitigation Results for Various Read Working Set Sizes.xlsx
│   ├── dir1_ab_kpti_dilution_chart.png
│   ├── dir2_bc_hw_counters.png
│   ├── dir2_bc_read_latency.png
│   ├── deviations.md                       # Every deviation from the paper setup, with evidence
│   ├── env_checklist.md                    # What each precheck item records and why
│   └── reading_notes.md                    # Paper reading notes
├── .gitignore
├── LICENSE                                 # License of this repository's own work
├── Makefile
├── NOTICE.md                               # Upstream LEBench credit & Apache-2.0 notice
├── original_commit.txt                     # Exact upstream commit hash
└── README.md
```

---

## 4. Pinned Environment

Benchmark results are highly sensitive to the environment; the following configuration is the one all reported numbers were produced on. Reproduce on the same pinned setup wherever possible.

| Item | Machines 1–2 (VM) | Machine 3 (bare metal) |
|---|---|---|
| Role | States A, B, C runs (members Deng/Su/Hao) | States A, B, C runs (member Zhang) |
| OS | Ubuntu 18.04.6 LTS (bionic) | Ubuntu 22.04.5 LTS (jammy) |
| Kernel | `4.15.0-041500-generic` (mainline-style build) | `6.8.0-149-generic` |
| Hypervisor | VMware Workstation on Windows 11 host; `systemd-detect-virt` → `vmware` | none (`systemd-detect-virt` → `none`) |
| CPU | 13th Gen Intel Core i9-13900H exposed as vCPU; flags include `pcid invpcid invpcid_single pti` | Intel Core Ultra 5 125H (Meteor Lake); flags include `pti invpcid` |
| Memory / disk | VM allocated (see `results/deviations.md` D06) | 30 GiB RAM + 2 GiB swap; 953.9 GB NVMe SSD |
| Python | 3.x (analysis scripts only) | 3.10.12 |
| Compiler / build flags | upstream `TEST_DIR/makefile`: `gcc -pthread -O0` (optimization deliberately off, as upstream) | same |
| Tools | `perf` (linux-tools matching the running kernel), `taskset`, `fio` | same |

Environment evidence (cmdline, KPTI status, PCID status, CPU flags, vulnerabilities) is recorded per run inside every `*.log` by `code/precheck.sh`, and per machine in `results/deviations.md` (D03–D10, D27) and `Extension/extension3/env_{A,B}.txt`.

---

## 5. Setup on a Clean Machine

### 5.1 Prerequisites

* A Linux machine (or VM) with GRUB and sudo, bootable into the target kernel(s).
* `git`, `gcc`, `make`, `perf` (package `linux-tools-<kernel-version>`), `taskset` (util-linux), `fio` (Extension E3 only).
* Python 3 with `pandas` and `openpyxl` (analysis only):

```bash
pip3 install pandas openpyxl
```

### 5.2 Kernel boot states

Edit `/etc/default/grub`, set `GRUB_TIMEOUT_STYLE=menu`, `GRUB_TIMEOUT=10`, and pin the boot command line for each state (then `sudo update-grub` and reboot into the state):

| State | `GRUB_CMDLINE_LINUX_DEFAULT` |
|---|---|
| A | `quiet splash pti=off nopcid nomodeset` |
| B | `quiet splash pti=on nopcid nomodeset` |
| C | `quiet splash pti=on nomodeset` |

Verify after each boot with `bash code/precheck.sh` (records kernel, cmdline, KPTI/PCID status into the run log).

### 5.3 Obtain and build the benchmark (scripted)

Workloads and inputs are obtained entirely by script — nothing is committed from upstream:

```bash
bash code/setup_lebench.sh        # clones LinuxPerfStudy/LEBench at the pinned commit, builds OS_Eval
```

`LEBENCH_DIR` (default `~/LEBench`) and `LEBENCH_COMMIT` are overridable via environment variables.

---

## 6. How to Run

All commands are relative paths from the repository root — no path is hard-coded; every directory is overridable via environment variables (`LEBENCH_DIR`, `WORKSPACE_DIR`, `LOG_DIR`, `KVERSION`; `KVERSION` defaults to the running kernel's `uname -r`).

### 6.1 Benchmark runs (requires sudo; run once per boot state)

```bash
# Boot into the desired state (A/B/C, see §5.2), then:
bash code/precheck.sh                       # sanity-check the environment
bash code/run1_local.sh stateA_run1         # Direction 1 run (state A)
bash code/run2_local.sh stateB_run1         # Direction 2 run (state B, with perf stat)
bash code/run2_local.sh stateC_run1         # Direction 2 run (state C, with perf stat)
```

Repeat each state at least twice (paper: 10,000 repetitions per test inside one run, K-best K=5 tolerance 5%; we use ≥2 full runs per state per machine, see `results/deviations.md` D11).

* **Outputs per run**: `logs/<member>/<tag>.log` (full LEBench output + precheck + perf report), `logs/<member>/<tag>_data.csv` (per-test latencies), `logs/<member>/<tag>_perf_stat.txt` (Direction 2).
* **Expected runtime**: one full `OS_Eval` run takes **≈ 90–100 minutes** wall clock (measured: 5,880–6,000 s); `precheck.sh` takes seconds.

### 6.2 Aggregate group results and generate charts

```bash
python3 code/direction_combined_table_code.py     # logs/ -> results/*.xlsx (Latency + HW Counters)
python3 code/direction_combined_barchart_code.py  # xlsx -> results/dir1_ab_*.png, dir2_bc_*.png
```

* **Outputs**: `results/Direction2_PCID_Analysis.xlsx` (regenerated workbook with `Dir2 Latency` and `Dir2 HW Counters` sheets), plus `dir1_ab_kpti_dilution_chart.png`, `dir2_bc_read_latency.png`, `dir2_bc_hw_counters.png`. The curated combined workbook `KPTI Latency & PCID Mitigation Results for Various Read Working Set Sizes.xlsx` is kept in the same directory.
* **Expected runtime**: under 1 minute. The aggregation script determines each run's true state from the recorded kernel cmdline inside its `.log`, deduplicates by `(member, state)`, and emits group mean / stdev with `B-vs-A`, `C-vs-A`, `C-vs-B` comparisons.

### 6.3 Extensions

```bash
python3 Extension/extension_dilution.py                 # E1: dilution curve -> Extension/extension_result/
# E2 shared-core experiment (per instance; run two concurrently, bound to the same core):
bash Extension/extension2_run_one_concurrent.sh stateB_shared_run1 i1 0
```

Analysis write-up: `Extension/extension_result/extension2_analysis.md`.

### 6.4 Makefile shortcuts

```bash
make setup       # = code/setup_lebench.sh
make precheck
make run1 TAG=stateA_run1
make run2 TAG=stateB_run1
make aggregate   # table aggregation
make charts      # chart generation
```

---

## 7. Results

Final aggregated results are in [`results/`](./results/):

* **Direction 1** (`dir1_ab_kpti_dilution_chart.png`): KPTI inflates `small-read` latency by roughly an order of magnitude, and the relative penalty shrinks as the working set grows — the Amdahl dilution effect, matching the paper's Fig. 1 direction.
* **Direction 2** (`dir2_bc_read_latency.png`, `dir2_bc_hw_counters.png`): enabling PCID (C vs B) restores most of the KPTI penalty on small reads (group C-vs-B ≈ −55% latency), cutting whole-run `cycles` by ~29% and `dTLB-load-misses` by ~25% — consistent with the paper's Fig. 3.
* **Extension E2**: under two-instance core sharing, PCID's absolute advantage survives (~1.9 µs/round-trip) while contention narrows the relative C-vs-B gap; details in `Extension/extension_result/extension2_analysis.md`.

All differences between our setup and the paper (hardware generation gap, VM vs. bare metal, kernel version outside 3.0–4.20, cross-machine pooling) are documented with evidence in [`results/deviations.md`](./results/deviations.md).

---

## 8. Upstream Credit & License

* The benchmark under test is **LEBench** by Xiang (Jenny) Ren, Kirk Rodrigues, Luyuan Chen and Camilo Vega (University of Toronto), from the SOSP 2019 paper *An Analysis of Performance Evolution of Linux's Core Operations*.
* Upstream repository: <https://github.com/LinuxPerfStudy/LEBench>, pinned at commit `6aa7801a107d26e45eb65c7d827c7ea08059a3d3` (see [`original_commit.txt`](./original_commit.txt)).
* Upstream is licensed under the **Apache License, Version 2.0** (copyright University of Toronto); upstream code is **not** redistributed in this repository — it is fetched at the pinned commit by `code/setup_lebench.sh`. Full notice: [`NOTICE.md`](./NOTICE.md).
* This repository's own scripts, docs and results are licensed under the MIT License (see [`LICENSE`](./LICENSE)).

## 9. Files Added / Modified Relative to Upstream

Upstream LEBench sources are used **unmodified**; this repository contains only our own tooling and data on top of it:

* `code/` — all benchmark runners, precheck, aggregation and plotting scripts (ours).
* `Extension/` — E1/E2/E3 extension code, shared-core run logs and analysis (ours).
* `logs/` — raw run logs, per-member CSVs and perf stat outputs (ours).
* `results/` — final tables/charts, deviation records and notes (ours).
* `Makefile`, `README.md`, `LICENSE`, `NOTICE.md`, `.gitignore`, `original_commit.txt` (ours).

---

## 10. References

1. Ren, Rodrigues, Chen, Vega, Stumm, Yuan. *An Analysis of Performance Evolution of Linux's Core Operations.* SOSP 2019. <https://dl.acm.org/doi/10.1145/3341301.3359640>
2. LEBench upstream: <https://github.com/LinuxPerfStudy/LEBench>
