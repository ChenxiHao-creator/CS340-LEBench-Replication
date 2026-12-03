# E2 Analysis: Two LEBench Instances Sharing One Core (with perf evidence)

Data: `Extension/extension_log/suhongyu/state{X}_shared_run{N}_inst{i1,i2}.{log,_data.csv,_perf_stat.txt}` (B/C x 2 rounds x 2 instances = 24 files).
Solo baselines: `logs/suhongyu/stateX_*_data.csv`; group aggregated solo values from
`results/KPTI Latency & PCID Mitigation Results for Various Read Working Set Sizes.xlsx` (Dir2 Latency).

## Table 1. Shared-core Small Read vs solo baselines (this extension vs last time)

| Test | Baseline | Solo B Mean (s) | Shared B Mean (s) | B Amplif. | Solo C Mean (s) | Shared C Mean (s) | C Amplif. | Shared C vs B (PCID %) |
|---|---|---|---|---|---|---|---|---|
| Small Read | our solo | 0.000002417 | 0.000004342 | 1.80x | 0.000001027 | 0.000002448 | 2.38x | -43.62% |
| Small Read | group solo | 0.000001167 | 0.000004342 | 3.72x | 0.000000538 | 0.000002448 | 4.55x | -43.62% |

- Shared B mean (n=4): 4,342 ns ± 391 ns; Shared C mean (n=4): 2,448 ns ± 132 ns.
- Absolute PCID advantage under sharing: **1,894 ns per round trip** (solo B-C was ~1390 ns), i.e. the absolute
  saving survives core sharing almost intact, while the *relative* C-vs-B gap narrows from ~-57% (solo) to -43.62%
  because sharing adds a contention component that hits the already-cheap state C proportionally harder (C amplification 2.38x > B 1.80x).
- kbest (interference-free bound): B 2,004 ns, C 906 ns, C vs B -54.80% — even the quietest iterations
  keep a >1 us gap, so the B/C difference is systematic, not scheduling noise.

## Table 2. Hardware evidence from perf stat (whole-run totals, shared scenario)

| Metric | B Mean | B Stdev | C Mean | C Stdev | C vs B (PCID %) |
|---|---|---|---|---|---|
| CPU Cycles (total per run) | 3,917,201,828,370 | 38,872,016,911 | 2,784,776,868,372 | 58,803,440,825 | -28.91% |
| dTLB-load-misses event=0xcb,umask=0x01 (total per run) | 3,452,362 | 85,575 | 2,587,483 | 307,674 | -25.05% |
| Wall Time (s per run) | 5,939.91 | 67.30 | 4,279.04 | 83.59 | -27.96% |

- Cuts cycles by ~29% and dTLB misses by ~25% under *core sharing*: PCID is not only a single-workload optimization,
  it also reduces the TLB-flush traffic two competing address spaces inflict on each other.
- E3 dTLB counts use the raw PMU event 0xcb/0x01; compare B vs C within E3 only (group Dir2 sheet used a different
  aggregation of the architectural event, absolute levels not comparable).

## Appendix. Per-sample detail (traceability)

| State | Round | Instance | Small Read avg (s) | Small Read kbest (s) | Cycles | dTLB 0xcb | Wall (s) |
|---|---|---|---|---|---|---|---|
| B | 1 | i1 | 0.000003899 | 0.000001987 | 3,876,601,944,623 | 3,373,151 | 5,882.11 |
| B | 1 | i2 | 0.000004396 | 0.000001999 | 3,892,614,373,910 | 3,383,897 | 5,881.16 |
| B | 2 | i1 | 0.000004839 | 0.000001999 | 3,958,613,464,583 | 3,533,393 | 5,999.88 |
| B | 2 | i2 | 0.000004235 | 0.000002032 | 3,940,977,530,365 | 3,519,006 | 5,996.48 |
| C | 1 | i1 | 0.000002268 | 0.000000898 | 2,760,130,544,073 | 2,867,679 | 4,222.91 |
| C | 1 | i2 | 0.000002458 | 0.000000912 | 2,731,809,319,288 | 2,837,722 | 4,199.95 |
| C | 2 | i1 | 0.000002481 | 0.000000903 | 2,868,016,758,658 | 2,355,288 | 4,381.41 |
| C | 2 | i2 | 0.000002586 | 0.000000911 | 2,779,150,851,469 | 2,289,244 | 4,311.88 |

Notes:
- State definitions (Table 4 of Sec. 2): B = `pti=on nopcid nomodeset`, C = `pti=on nomodeset`; both instances bound to core 0 via taskset.
- Both rounds of a state ran as a pair (~70-100 min wall per round); 0xcb/cycles are per-invocation totals from `perf stat -o`.
- Solo C CSVs carry a mislabeled kernel string (kern_list typo); state C proven by logs/suhongyu/stateC_precheck.txt.
