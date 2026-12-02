#!/usr/bin/env python3
"""Generate the 'Deviations from SOSP'19 LEBench Setup' markdown table.

Usage:
    python3 generate_deviation_table.py                  # writes ./Deviations_from_SOSP19_LEBench.md
    python3 generate_deviation_table.py out.md           # writes to out.md

To update the table, edit ROWS / DECISIONS / EVIDENCE below and re-run.
"""
import sys

HEADER = """# Deviations from SOSP'19 LEBench Setup

Maintainer: Member Suhongyu.
Rule: add a row before changing any experimental condition; after running, attach evidence path and update status.

Severity: high = may change Figure 1/Table 3 direction or verdict; medium = may change magnitude/variance; low = documentation risk.
Status: expected / confirmed / controlled / accepted-risk.

"""

# Each row: (ID, Item, Paper original setting, Our setting used, Reason,
#            Affects, Controlled check / evidence, Severity, Status)
ROWS = [
    ("D01", "Claim-figure linkage",
     "Main latency/root-cause claim supported by Figure 1, Table 3, Figure 2; security details in §4.1",
     "same",
     "group note incorrectly used Figure 4 as main evidence",
     "report structure",
     "this deviation note",
     "high", "confirmed"),
    ("D02", "Architecture scope",
     "paper focuses x86 server; sensitivity on Intel laptop only",
     "x86-64 only",
     "course/group scope",
     "all",
     "report scope statement",
     "low", "confirmed"),
    ("D03", "Runner OS",
     "Linux with /boot, GRUB, sudo, reboot-based kernel switching",
     "Machines 1-2: Windows 11 host + VMware VM running Ubuntu 18.04.6; Machine 3: Windows/Ubuntu 22.04.5 bare-metal dual-boot (per OS setup doc)",
     "LEBench requires Linux root/GRUB/reboot; host Windows cannot run it",
     "feasibility; toolchain differences (glibc/gcc 18.04 vs 22.04)",
     "machines 1-2: `lsb_release -a`; machine 3 measured 2026-12-02: `systemd-detect-virt` -> none; `lsb_release -a` -> Ubuntu 22.04.5 LTS (jammy); machine 3 dual-boot steps in OS setup doc",
     "high", "confirmed"),
    ("D04", "Machine type",
     "HP DL160G9 bare-metal server for main results",
     "Machines 1-2: VMware virtual machine (systemd-detect-virt = vmware); Machine 3: bare-metal dual-boot, no hypervisor (lscpu shows no Hypervisor vendor line)",
     "bare-metal server unavailable for machines 1-2; machine 3 uses physical dual-system",
     "absolute latency; variance",
     "machine 3: `systemd-detect-virt` -> none (2026-12-02); `lscpu` has no Hypervisor vendor line (2026-12-02); machines 1-2: `systemd-detect-virt` -> vmware",
     "high", "confirmed"),
    ("D05", "CPU model",
     "Intel Xeon E5-2630v3 Haswell-EP, 2.40GHz, L1 512KB/L2 2MB/L3 20MB",
     "Machines 1-2: host 13th Gen Intel Core i9-13900H exposed as VMware vCPU (flags pti ssbd ibrs ibpb ibrs_enhanced, no pcid); Machine 3: Intel(R) Core(TM) Ultra 5 125H, Meteor Lake hybrid P/E cores, native (flags include invpcid ibrs ibpb stibp ibrs_enhanced; see note on pcid in D10)",
     "available hardware; ~10-generation gap vs paper Haswell-EP; machine 3 heterogeneous vs machines 1-2",
     "all; especially idle-state/TLB/PCID claims",
     "`lscpu` per machine; machine 3 measured 2026-12-02: Model name Intel(R) Core(TM) Ultra 5 125H",
     "high", "confirmed"),
    ("D06", "Memory/storage",
     "128GB 1866MHz DDR4; 960GB SSD",
     "Machine 3 (measured 2026-12-02): 30 GiB RAM + 2.0 GiB swap; 953.9G NVMe SSD (nvme0n1), Ubuntu root `/` on 50G partition nvme0n1p6; Machines 1-2: TBD from VM `free -h` / `lsblk`",
     "VM allocated resources differ from paper server",
     "big-read/big-fork/select variance",
     "machine 3: `free -h` and `lsblk` recorded 2026-12-02; machines 1-2: `free -h`; `lsblk`",
     "medium", "confirmed (machine 3) / expected (machines 1-2)"),
    ("D07", "Kernel version set",
     "36 versions: majors 3.0-3.19 and 4.0-4.20, latest minor before next major",
     "Machines 1-2: 4.15.0-213-generic (Ubuntu bionic GA) + mainline 4.14.15-041415; Machine 3: 6.8.0-149-generic (Ubuntu 22.04.5) — outside paper's 3.0-4.20 scope",
     "full set too heavy; machine 3 installed per OS setup doc; KPTI/PCID states controlled per machine",
     "Figure 1 evolution claim; C2 boundary; cross-machine comparability",
     "`uname -r` machines 1-2 = 4.15.0-213-generic; machine 3 `uname -r` = 6.8.0-149-generic (2026-12-02); machine 3 BOOT_IMAGE lines in logs/zhanghanyun/*.log = vmlinuz-6.8.0-149-generic",
     "high", "confirmed"),
    ("D08", "Kernel config source",
     "Ubuntu distribution kernels, not vanilla default",
     "Running kernel 4.15.0-213-generic IS the Ubuntu 18.04 distribution GA kernel (package linux-image-generic 4.15.0.213.196); mainline 4.14.15-041415 installed separately via .deb",
     "4.15.0-213 available directly from Ubuntu archive; mainline 4.14.15 added for comparison",
     "all root-cause attributions; C2",
     "`dpkg -l`: linux-image-generic 4.15.0.213.196; linux-image-4.15.0-213-generic signed Ubuntu package",
     "high", "confirmed"),
    ("D09", "Security mitigations",
     "KPTI after 4.14; Retpoline in 4.14; usercopy since 4.8; SLAB randomization since 4.7; PCID used for Fig1/Table3",
     "Boot pins mitigation state per machine: machines 1-2 GRUB \"quiet splash pti=on nopcid nomodeset\", flags pti ssbd ibrs ibpb ibrs_enhanced, no pcid; machine 3 measured 2026-12-02: flags pti ssbd ibrs ibpb stibp ibrs_enhanced invpcid; vulnerabilities/*: meltdown Not affected; spectre_v1 Mitigation: usercopy/swapgs barriers and __user pointer sanitization; spectre_v2 Mitigation: Enhanced / Automatic IBRS, IBPB conditional, BHI: BHI_DIS_S; spec_store_bypass Mitigation: Speculative Store Bypass disabled via prctl; all others Not affected",
     "mitigation state must be fixed and recorded before verdicts",
     "security claim; KPTI/Retpoline verdict",
     "machine 3: `lscpu` flags + `/sys/devices/system/cpu/vulnerabilities/*` recorded 2026-12-02; machines 1-2: `/etc/default/grub`; `lscpu` flags",
     "high", "confirmed"),
    ("D10", "PCID optimization",
     "paper Figure1/Table3 obtained with PCID optimization; Fig3 shows with/without PCID",
     "Machines 1-2: no pcid flag (invpcid only) + boot nopcid -> KPTI WITHOUT PCID arm only; Machine 3: physical CPU has invpcid (INVPCID requires PCID support) -> both arms reproducible via pti=on nopcid (PCID off) vs pti=on (PCID on), as paper Fig3",
     "VMware masks pcid on machines 1-2; machine 3 bare metal retains PCID",
     "KPTI magnitude; Direction-2 arm coverage",
     "machine 3 `lscpu` Flags contains invpcid (2026-12-02); machines 1-2 pcid absent",
     "high", "confirmed"),
    ("D11", "Repetitions/statistics",
     "10,000 repetitions; K-best K=5 tolerance=5%",
     "same if repo config allows; at least 3 full benchmark runs for course",
     "must match paper estimator",
     "all reported numbers",
     "runner config; raw logs; summary script",
     "high", "expected"),
    ("D12", "Reduced workload scale",
     "Figure1/Table3 cover full LEBench matrix",
     "proposal for C2: read/recv tests (KPTI) + select/poll/epoll tests (Retpoline); final list pending B/D confirmation",
     "time/compute constraints; C2 focuses on KPTI/Retpoline affected tests",
     "claim scope",
     "included/excluded table tied to Fig1 rows",
     "high", "expected"),
    ("D13", "Table1 workload selection",
     "Spark/PostgreSQL/Chromium/kernel-build used with strace to select syscalls",
     "skipped",
     "selection workloads are heavy and not needed to run microbench",
     "setup provenance",
     "state as limitation",
     "medium", "confirmed"),
    ("D14", "Macrobenchmark validation",
     "Redis/Apache/Nginx 100k requests, 50/100 concurrency; disable 11 causes for impact",
     "optional/later",
     "time",
     "extension/real-world impact only",
     "benchmark configs if run",
     "medium", "expected"),
    ("D15", "Python version",
     "repo uses Python 2 style print in run.py",
     "Machine 3 (measured 2026-12-02): Python 3.10.12 (`python3 --version`); Machines 1-2: TBD `python --version`; if python2 missing, plan py3 conversion",
     "modern systems lack Python 2",
     "runner feasibility",
     "machine 3 `python3 --version` recorded 2026-12-02; machines 1-2 `python --version`",
     "medium", "confirmed (machine 3) / expected (machines 1-2)"),
    ("D16", "Paths/hard-coding",
     "repo expects Linux paths such as /boot and /iteration",
     "keep relative paths in our scripts; document absolute OS paths",
     "reproducibility grading",
     "clean-machine build",
     "README/commands; no hard-coded user paths in our docs",
     "medium", "expected"),
    ("D17", "Log/trace retention",
     "paper reports trends; course requires traceability",
     "logs/<date>_kernel_<ver>_<test>.txt + summary.csv; large logs not committed",
     "repo size and grading",
     "traceability",
     ".gitignore; log naming convention",
     "low", "expected"),
    ("D18", "Safety note for disabling mitigations",
     "paper disables/configures features for analysis",
     "we only do controlled local tests if needed; do not recommend disabling security mitigations in production",
     "ethics/security",
     "security claim wording",
     "explicit note in report",
     "medium", "confirmed"),
    ("D19", "Virtualization software version",
     "Paper runs on bare-metal HP DL160G9 server",
     "Machines 1-2: VMware virtual machine on Windows host (Workstation, Pro; version per VM settings); Machine 3: no virtualization, bare-metal dual-boot",
     "bare-metal unavailable for machines 1-2; VMware gives repeatable VM environment; machine 3 physical",
     "absolute latency; device emulation overhead; timer/TLB behavior",
     "machine 3: `systemd-detect-virt` -> none (2026-12-02); machines 1-2: `systemd-detect-virt` -> vmware",
     "high", "confirmed"),
    ("D20", "VM hardware compatibility",
     "Paper uses physical Haswell-EP server hardware",
     "Machines 1-2: VM hardware compatibility set to Workstation 25H2 or later (per setup notes); not applicable to machine 3",
     "required by upgraded VMware version; changes virtual hardware presentation to guest",
     "CPU feature exposure; benchmark stability",
     "VMware VM Settings -> Compatibility",
     "medium", "confirmed"),
    ("D21", "Kernel install method",
     "Paper uses released Ubuntu distribution kernels selected per major version",
     "Mixed: 4.15.0-213 from Ubuntu bionic archive (standard package); mainline 4.14.15-041415 installed via downloaded .deb; earlier note claiming 4.15.0-041500 was inaccurate and is corrected here; machine 3 uses distribution kernel 6.8.0-149-generic from Ubuntu 22.04 archive",
     "obtain near-4.14/4.15 boundary kernels; reduced-scale C2 reproduction",
     "kernel config provenance; module compatibility; reproducibility",
     "`dpkg -l` output distinguishes Ubuntu signed packages (4.15.0-213) from mainline naming (4.14.15-041415); machine 3 `uname -r` = 6.8.0-149-generic (2026-12-02)",
     "high", "confirmed"),
    ("D22", "GRUB menu exposed",
     "Paper/repository expects booting selected kernels via GRUB",
     "/etc/default/grub: GRUB_TIMEOUT_STYLE=menu, GRUB_TIMEOUT=10, so non-default kernels can be selected at boot",
     "multiple kernels installed; manual selection needed",
     "experiment procedure; boot consistency",
     "`grep` of /etc/default/grub",
     "medium", "confirmed"),
    ("D23", "Boot cmdline: mitigation pinning + nomodeset",
     "Setup note documented nomodeset for black screen; actual grub file shows GRUB_CMDLINE_LINUX_DEFAULT=\"quiet splash pti=on nopcid\" (no nomodeset present)",
     "corrected record: states redefined to include nomodeset uniformly — A: pti=off nopcid nomodeset; B: pti=on nopcid nomodeset; C: pti=on nomodeset; cmdline confirmed in per-machine logs",
     "actual runtime condition differs from earlier setup note; must record true cmdline",
     "all latency results depend on this",
     "`grep GRUB_CMDLINE_LINUX_DEFAULT /etc/default/grub`; BOOT_IMAGE lines in logs/*/*.log (machine 3 logs show \"...quiet splash nomodeset pti=on nopcid\")",
     "high", "confirmed"),
    ("D24", "VMware Tools",
     "Paper server environment does not use VMware Tools",
     "open-vm-tools 11.0.5 and open-vm-tools-desktop installed (machines 1-2); not applicable to machine 3",
     "operator convenience between Windows host and Ubuntu VM",
     "operator workflow only; not expected to affect LEBench metrics",
     "`dpkg -l`: open-vm-tools 2:11.0.5-4ubuntu0.18.04.3",
     "low", "confirmed"),
    ("D25", "Controlled-condition opportunity from cmdline",
     "Paper measures KPTI with/without PCID by hardware capability (Fig3)",
     "Machines 1-2: no pcid flag, so hardware-switched arms impossible; boot parameter is the single-factor control (pti=on nopcid vs pti=off, same kernel, same VM); Machine 3: has real PCID -> paper-style with/without-PCID comparison (state B vs C) is directly reproducible",
     "VM lacks pcid on machines 1-2; machine 3 bare metal keeps PCID",
     "C2 KPTI/PCID verdict",
     "per-machine logs; direction-2 parse script source-attribution table",
     "high", "confirmed"),
    ("D26", "Cross-machine data pooling",
     "paper: single homogeneous server environment",
     "group pools runs from heterogeneous machines: machines 1-2 = VMware VM on i9-13900H, no PCID flag, kernel 4.15; machine 3 = bare-metal Ultra 5 125H, PCID present, kernel 6.8; absolute latency and variance differ systematically by machine",
     "only available student machines; each member runs assigned states on own machine",
     "pooled mean/stdev; B-vs-A / C-vs-A magnitudes",
     "per-member log dirs logs/<member>/; parse_result_dir2.py attribution table (member/state/samples); report must state per-machine composition of each state group",
     "high", "confirmed"),
    ("D27", "Machine 3 hardware baseline (recorded 2026-11-22, re-verified 2026-12-02)",
     "paper main results on Haswell-EP",
     "machine 3: Intel Core Ultra 5 125H (Meteor Lake hybrid), bare metal, no hypervisor (systemd-detect-virt -> none); flags include invpcid / ibrs / ibpb / stibp / ibrs_enhanced; 30 GiB RAM, 2 GiB swap, 953.9G NVMe SSD (root on 50G partition); kernel 6.8.0-149-generic; expected lower and more stable absolute latency than VM-based machines",
     "physical machine + newer CPU vs paper; modern hardware mitigations form the baseline",
     "baseline for machine 3 numbers; cross-machine comparability",
     "machine 3 `lscpu` excerpt; `free -h`; `lsblk`; `systemd-detect-virt`; logs/zhanghanyun/*.log BOOT_IMAGE cmdline (all measured 2026-12-02)",
     "medium", "confirmed"),
]

DECISIONS = [
    ("x", "Adopt corrected evidence linkage: Figure 1/Table 3/Figure 2 for main claim; KPTI §4.1.1/Figure 3; Retpoline §4.1.2/Figures 5-6. Do not use Figure 4 as main evidence."),
    ("x", "Runner: VMware VM on Windows host, Ubuntu 18.04.6. D04-D06 limitations accepted."),
    ("x", "Running kernel: 4.15.0-213-generic with pti=on nopcid (= paper's KPTI-without-PCID condition)."),
    ("x", "Record machine 3 environment: bare-metal dual-boot, Ultra 5 125H, PCID present, kernel 6.8.0-149-generic (measured 2026-11-22)."),
    ("x", "Machine 3 evidence filled 2026-12-02 from machine3_lscpu(1).txt: systemd-detect-virt = none; lsb_release = Ubuntu 22.04.5 LTS; free -h = 30 GiB RAM + 2 GiB swap; lsblk = 953.9G NVMe SSD, root on 50G nvme0n1p6; python3 = 3.10.12; lscpu flags = pti ssbd ibrs ibpb stibp ibrs_enhanced invpcid; vulnerabilities/* recorded (D03/D04/D06/D09/D15/D27 done)."),
    (" ", "Optional verification: run `lscpu | grep -w pcid` on machine 3 for an exact pcid-flag line (current evidence is invpcid, which architecturally requires PCID; word-boundary grep removes any doubt for the report)."),
    (" ", "Machines 1-2 to fill remaining evidence: `free -h`, `lsblk`, `python --version` (cells D06/D15)."),
    (" ", "Final report must disclose per-machine composition of each state group (D26) when quoting pooled numbers."),
    (" ", "Confirm C2 test subset: proposal = read/recv (KPTI) + select/poll/epoll (Retpoline). B/D to confirm before first run."),
    (" ", "Decide KPTI controlled experiment: proposed design is same kernel 4.15.0-213, run A with pti=on nopcid (current), run B with pti=off, one variable only; local test only, no production recommendation."),
    (" ", "Retpoline controlled experiment: TBD whether 4.15.0-213 retpoline can be disabled via spectre_v2 boot parameter; machine 3 reference: `spectre_v2` shows \"Enhanced / Automatic IBRS\" (2026-12-02); check `cat /sys/devices/system/cpu/vulnerabilities/spectre_v2` on machines 1-2 too."),
]

EVIDENCE = """Machine 3, measured 2026-12-02 (from machine3_lscpu(1).txt):

- `systemd-detect-virt` -> none
- `lsb_release -a` -> Ubuntu 22.04.5 LTS (jammy)
- `uname -r` -> 6.8.0-149-generic
- `free -h` -> Mem 30Gi total / 28Gi available; Swap 2.0Gi
- `lsblk` -> nvme0n1 953.9G; nvme0n1p6 50G mounted at /
- `python3 --version` -> Python 3.10.12
- `lscpu` -> Model name: Intel(R) Core(TM) Ultra 5 125H; Flags include pti ssbd ibrs ibpb stibp ibrs_enhanced invpcid (no Hypervisor vendor line)
- `cat /sys/devices/system/cpu/vulnerabilities/*` -> meltdown: Not affected; spectre_v1: Mitigation: usercopy/swapgs barriers and __user pointer sanitization; spectre_v2: Mitigation: Enhanced / Automatic IBRS; IBPB: conditional; BHI: BHI_DIS_S; spec_store_bypass: Mitigation: Speculative Store Bypass disabled via prctl; all remaining entries Not affected
"""


def md_escape(text):
    """Escape characters that would break the markdown table cells."""
    return text.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")


def render(rows, decisions):
    lines = []
    lines.append("| ID | Item | Paper original setting | Our setting used | Reason | Affects | Controlled check / evidence | Severity | Status |")
    lines.append("|---:|---|---|---|---|---|---|---|---|")
    for r in rows:
        lines.append("| " + " | ".join(md_escape(c) for c in r) + " |")
    lines.append("")
    lines.append("## Decisions needed from group")
    lines.append("")
    for mark, text in decisions:
        lines.append("- [{}] {}".format(mark, text))
    lines.append("")
    lines.append("## Evidence commands already run (outputs recorded in this file's cells)")
    lines.append("")
    lines.append(EVIDENCE.rstrip())
    lines.append("")
    return "\n".join(lines)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "Deviations_from_SOSP19_LEBench.md"
    content = HEADER + render(ROWS, DECISIONS)
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)
    print("written: {} ({} rows)".format(out, len(ROWS)))


if __name__ == "__main__":
    main()
```bash
uname -a                        # 4.15.0-213-generic
lsb_release -a                  # Ubuntu 18.04.6 LTS bionic
systemd-detect-virt             # vmware
dpkg -l | grep -E 'linux-image|open-vm-tools'
