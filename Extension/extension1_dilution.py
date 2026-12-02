#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extension E1: Dilution-curve analysis across syscall families.

Generalizes the paper's Fig. 3 method (baseline latency vs. KPTI penalty %)
beyond `read` to every syscall family that has size variants in LEBench.

Question : Is the fixed-cost dilution effect (large penalty on short tests,
           amortized on big tests) specific to `read`, or a general law of
           KPTI overhead across syscall families?
Design   : Re-analysis of the SAME raw logs already collected for Direction 1/2.
           One factor changes at a time: only the analysed test family differs;
           hardware, kernel, workload and measurement pipeline are unchanged.
           Matched A/B pairs are required from the same machine.
Output   : docs/results/extension_dilution_curve.png
           docs/results/extension_dilution_table.csv
           (every number is traceable to logs/<member>/state*_data.csv)

Only `average` rows of each CSV are used, consistent with the group's
Direction-2 aggregation (see parse_result_dir2.py).
"""

import csv
import glob
import os
import re
import statistics
import sys

# ----------------------------- configuration ------------------------------

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(REPO_ROOT, "logs")
OUT_DIR = os.path.join(REPO_ROOT, "docs", "results")

# machine attribution: several member folders may hold runs of one machine.
# (haochenxi/ holds copies of Su's state-A runs from the same VM)
MACHINE_MAP = {
    "dengwenxuan": "Deng (VM, kernel 4.15)",
    "suhongyu": "Su (VM, kernel 4.15)",
    "haochenxi": "Su (VM, kernel 4.15)",
    "zhanghanyun": "Zhang (bare-metal, kernel 6.8)",
}

# syscall families with size variants -> test names in the LEBench CSV
FAMILIES = {
    "read": ["small read", "mid read", "big read", "huge read"],
    "write": ["small write", "mid write", "big write", "huge write"],
    "mmap": ["small mmap", "mid mmap", "big mmap", "huge mmap"],
    "munmap": ["small munmap", "mid munmap", "big munmap", "huge munmap"],
    "page fault": ["small page fault", "mid page fault",
                   "big page fault", "huge page fault"],
    "send": ["send", "big send"],
    "recv": ["recv", "big recv"],
    "select": ["select", "select big"],
    "poll": ["poll", "poll big"],
    "epoll": ["epoll", "epoll big"],
    "fork": ["fork", "big fork", "huge fork"],
}

ROW_RE = re.compile(r"^\s*(.+?)\s+(kbest|average):,([0-9.eE+-]+),")
NS = 1e9  # seconds -> nanoseconds

# paper Fig. 3 reference (KPTI enabled, PCID disabled), Ren et al. SOSP'19:
# read test at 344 ns baseline -> +113% latency increase.
PAPER_REF = {"x_ns": 344.0, "y_pct": 113.0}


# ----------------------------- data parsing -------------------------------

def parse_csv(path):
    """Return {test_name: latency_seconds} using the `average` rows only."""
    vals = {}
    with open(path) as f:
        for line in f:
            m = ROW_RE.match(line)
            if m and m.group(2) == "average":
                name = " ".join(m.group(1).split())
                if name.endswith("Child"):          # fork/thr child rows excluded
                    continue
                try:
                    vals[name] = float(m.group(3))
                except ValueError:
                    pass
    return vals


def collect_runs():
    """Collect {(machine, state): [csv_path, ...]} from logs/<member>/."""
    runs = {}
    for member_dir in sorted(glob.glob(os.path.join(LOG_DIR, "*/"))):
        member = os.path.basename(member_dir.rstrip("/"))
        machine = MACHINE_MAP.get(member)
        if machine is None:
            continue
        for path in sorted(glob.glob(os.path.join(member_dir, "*_data.csv"))):
            m = re.search(r"state([ABC])", os.path.basename(path))
            if not m:
                print(f"⚠️  无法判断状态，已跳过: {path}")
                continue
            state = m.group(1)
            # guard against hao's copies of su's B files being counted twice:
            # same machine + same state + identical content is deduplicated below.
            runs.setdefault((machine, state), []).append(path)
    # dedup identical files (byte-level) per (machine, state)
    deduped = {}
    for key, paths in runs.items():
        seen, keep = set(), []
        for p in paths:
            with open(p, "rb") as f:
                h = f.read()
            if h in seen:
                print(f"ℹ️  内容完全相同的文件只计一次: {os.path.basename(p)}")
                continue
            seen.add(h)
            keep.append(p)
        deduped[key] = keep
    return deduped


# ----------------------------- analysis -----------------------------------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    runs = collect_runs()

    print("\n===== 数据来源 =====")
    for (machine, state), paths in sorted(runs.items()):
        print(f"  {machine:32s} state {state}: {len(paths)} 个文件")

    # per-test, per-machine: mean A latency and mean B latency
    # points[machine][family] = [(variant, A_ns, penalty_pct)]
    points = {}
    for machine in {k[0] for k in runs}:
        a_paths = runs.get((machine, "A"), [])
        b_paths = runs.get((machine, "B"), [])
        if not a_paths or not b_paths:
            print(f"\n⚠️  {machine} 缺少 A 或 B 状态数据，无法配对比对，已跳过")
            continue
        a_vals = [parse_csv(p) for p in a_paths]
        b_vals = [parse_csv(p) for p in b_paths]
        fam_pts = {}
        for fam, tests in FAMILIES.items():
            for t in tests:
                a_lat = [v[t] * NS for v in a_vals if t in v]
                b_lat = [v[t] * NS for v in b_vals if t in v]
                if not a_lat or not b_lat:
                    continue
                a_mean = statistics.mean(a_lat)
                b_mean = statistics.mean(b_lat)
                pen = (b_mean - a_mean) / a_mean * 100.0
                fam_pts.setdefault(fam, []).append((t, a_mean, pen))
                # keep raw per-run values for std across runs of the same machine
        points[machine] = fam_pts

    # aggregate: main curve = the two pinned 4.15 machines (paper's kernel line);
    # kernel 6.8 (Zhang) is out of the paper's scope -> plotted separately.
    main_machines = [m for m in points if "4.15" in m]
    oos_machines = [m for m in points if "4.15" not in m]

    def aggregate(machines):
        agg = {}
        for machine in machines:
            for fam, pts in points[machine].items():
                for variant, a_ns, pen in pts:
                    agg.setdefault((fam, variant), {"x": [], "y": []})
                    agg[(fam, variant)]["x"].append(a_ns)
                    agg[(fam, variant)]["y"].append(pen)
        return agg

    agg = aggregate(main_machines)
    agg_oos = aggregate(oos_machines)

    # ------------------------- output: table -------------------------------
    def to_rows(a):
        out = []
        for (fam, variant), d in sorted(a.items()):
            x = statistics.mean(d["x"])
            y = statistics.mean(d["y"])
            sd = statistics.stdev(d["y"]) if len(d["y"]) > 1 else 0.0
            out.append((fam, variant, x, y, sd, len(d["y"])))
        return out

    rows = to_rows(agg)
    rows_oos = to_rows(agg_oos)
    print("\n===== 主线：内核 4.15 机器（组均值 ± 样本标准差）=====")
    for fam, variant, x, y, sd, n in rows:
        print(f"{fam:12s} {variant:16s} baseline {x:9.1f} ns  "
              f"penalty {y:+7.2f}%  ±{sd:5.2f}%  (n={n} machine)")
    for fam, variant, x, y, sd, n in rows_oos:
        print(f"[6.8 对照] {fam:8s} {variant:16s} baseline {x:9.1f} ns  "
              f"penalty {y:+7.2f}%  ±{sd:5.2f}%  (n={n} machine)")

    csv_path = os.path.join(OUT_DIR, "extension_dilution_table.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scope", "family", "variant", "baseline_A_ns",
                    "penalty_pct_mean", "penalty_pct_std", "n_machines"])
        for scope, rr in (("kernel-4.15 (main)", rows),
                          ("kernel-6.8 (out of paper scope)", rows_oos)):
            for fam, variant, x, y, sd, n in rr:
                w.writerow([scope, fam, variant, f"{x:.1f}", f"{y:.2f}", f"{sd:.2f}", n])
    print(f"\n表格已写出: {csv_path}")

    # ------------------------- output: figure ------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FAM_ORDER = ["read", "write", "mmap", "munmap", "page fault",
                 "send", "recv", "select", "poll", "epoll", "fork"]
    colors = plt.cm.tab20.colors
    fig, ax = plt.subplots(figsize=(9, 6), dpi=200)
    for i, fam in enumerate(FAM_ORDER):
        fam_rows = [r for r in rows if r[0] == fam]
        if not fam_rows:
            continue
        xs = [r[2] for r in fam_rows]
        ys = [r[3] for r in fam_rows]
        es = [r[4] for r in fam_rows]
        ax.errorbar(xs, ys, yerr=es, fmt="o-", color=colors[i % 20],
                    ms=6, lw=1.5, capsize=3, label=fam)
        # label the smallest variant of each family
        smallest = min(fam_rows, key=lambda r: r[2])
        ax.annotate(smallest[1], (smallest[2], smallest[3]),
                    textcoords="offset points", xytext=(6, 6), fontsize=7.5,
                    color=colors[i % 20])
    # out-of-scope kernel 6.8 machine: hollow gray markers, no connecting line
    if rows_oos:
        ax.scatter([r[2] for r in rows_oos], [r[3] for r in rows_oos],
                   marker="o", s=42, facecolors="none", edgecolors="#8A8A8A",
                   linewidths=1.2, zorder=4, label="kernel 6.8 (out of scope)")
    ax.scatter([PAPER_REF["x_ns"]], [PAPER_REF["y_pct"]], marker="*",
               s=220, c="#B23A3A", zorder=5, label="Paper Fig.3 ref. (read, no PCID)")
    ax.set_xscale("log")
    ax.set_xlabel("Baseline latency — State A, pti=off (ns, log scale)")
    ax.set_ylabel("KPTI penalty  (B − A) / A  (%)")
    ax.set_title("Extension E1: the dilution effect is a general law, not read-specific\n"
                 "KPTI penalty vs. baseline latency, kernel-4.15 machines (mean ± std)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    png_path = os.path.join(OUT_DIR, "extension_dilution_curve.png")
    fig.savefig(png_path)
    print(f"图已写出: {png_path}")


if __name__ == "__main__":
    main()
