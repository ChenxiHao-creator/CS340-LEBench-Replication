# NOTICE — Upstream Credit

This project replicates results from the SOSP 2019 paper:

> Xiang (Jenny) Ren, Kirk Rodrigues, Luyuan Chen, Camilo Vega, Michael Stumm,
> and Ding Yuan. *An Analysis of Performance Evolution of Linux's Core
> Operations.* Proceedings of the 27th ACM Symposium on Operating Systems
> Principles (SOSP), 2019. https://dl.acm.org/doi/10.1145/3341301.3359640

## Upstream code

* Repository: https://github.com/LinuxPerfStudy/LEBench
* Pinned commit: `6aa7801a107d26e45eb65c7d827c7ea08059a3d3`
  (also recorded in `original_commit.txt`)
* Authors: Xiang (Jenny) Ren, Kirk Rodrigues, Luyuan Chen, Camilo Vega
  (University of Toronto)
* License: **Apache License, Version 2.0** (copyright University of Toronto;
  see the upstream `LICENSE` file).

The upstream LEBench benchmark is used **unmodified** and is **not**
redistributed in this repository. `scripts/setup_lebench.sh` clones the
upstream repository and checks out the pinned commit above; build the
benchmark with upstream's own makefile (`make -C TEST_DIR`, which compiles
`OS_Eval.c` with `gcc -pthread -O0`).

## Our work

Everything else in this repository — the runner/precheck/aggregation/plotting
scripts under `scripts/`, the extensions under `Extension/`, and all
documentation, logs and results under `docs/` and `logs/` — is the original
work of the CS340 group listed in `README.md` §1 and is licensed under the
MIT License (see `LICENSE`).
