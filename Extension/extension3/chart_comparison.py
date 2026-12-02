import matplotlib.pyplot as plt
import numpy as np

# Publication / Presentation style settings
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial']
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8

# ==========================================
# 1. Experimental Data
# ==========================================
labels = [
    'LEBench\nSmall Read',
    'fio psync\n(sync, d=1)',
    'fio io_uring\n(async, d=32)'
]
x = np.arange(len(labels))

# Left Y-axis: KPTI latency increase (%) [State B vs. State A]
lat_slowdown = [155.85, 2.29, 18.13]

# Right Y-axis: Single-core CPU utilization (%)
# LEBench is a single-threaded pure-CPU microbenchmark (~100%);
# fio values are measured usr + sys utilization
cpu_util = [100.0, 10.06, 99.78]
cpu_tags = ['~100% CPU\n(Pure Syscall)', '10.1% CPU\n(I/O-bound)', '99.8% CPU\n(CPU-bound)']

# ==========================================
# 2. Figure and Dual Y-Axis Setup
# ==========================================
fig, ax1 = plt.subplots(figsize=(9.2, 5.6), dpi=300)
fig.patch.set_facecolor('white')

colors = ['#D14949', '#55A84F', '#2E6B9E']

# ---------- Left Y-Axis: KPTI Latency Slowdown Bars ----------
bars = ax1.bar(x, lat_slowdown, width=0.45, color=colors,
               edgecolor='white', linewidth=0.8, zorder=3, label='Latency Increase (%)')

ax1.axvline(x=0.5, color='#777777', linestyle='--', linewidth=1.2, zorder=2)
ax1.text(0.0, 224, 'Microbenchmark', ha='center', va='top',
         fontsize=9.5, fontweight='bold', color='#555555')
ax1.text(1.5, 224, 'fio 4KB RandRead (Real NVMe I/O Path)', ha='center', va='top',
         fontsize=9.5, fontweight='bold', color='#555555')

ax1.set_title('KPTI Latency Slowdown vs. CPU Utilization\n(State B: pti=on nopcid vs. State A: nopti)',
              fontsize=12.5, fontweight='bold', pad=14)
ax1.set_ylabel('Latency Increase (%)', fontsize=11, fontweight='bold', color='#222222')
ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=10.5)
ax1.set_ylim(0, 235)
ax1.grid(axis='y', linestyle='--', alpha=0.45, zorder=0)
ax1.spines['top'].set_visible(False)

# Annotate bar values
for bar in bars:
    h = bar.get_height()
    ax1.annotate(f'+{h:.2f}%',
                 xy=(bar.get_x() + bar.get_width() / 2, h),
                 xytext=(0, 4), textcoords='offset points',
                 ha='center', va='bottom', fontsize=10.5, fontweight='bold', color='#222222')

# ---------- Right Y-Axis: CPU Utilization Line ----------
ax2 = ax1.twinx()
c_cpu = '#E67E22'

ax2.plot(x, cpu_util, color=c_cpu, marker='D', markersize=8,
         markerfacecolor='white', markeredgewidth=2.2, linewidth=2.2,
         linestyle='-', zorder=5, label='Single-Core CPU Utilization (%)')

ax2.set_ylabel('Single-Core CPU Utilization (%)', fontsize=11, fontweight='bold', color='#C05600')
ax2.tick_params(axis='y', labelcolor='#C05600')
ax2.set_ylim(0, 125)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_color('#C05600')

# Annotate CPU utilization tags (offset to avoid overlap)
y_offsets = [12, 16, 12]
for i in range(len(x)):
    ax2.annotate(cpu_tags[i],
                 xy=(x[i], cpu_util[i]),
                 xytext=(0, y_offsets[i]), textcoords='offset points',
                 ha='center', va='bottom', fontsize=9, fontweight='bold', color='#A04000',
                 bbox=dict(boxstyle='round,pad=0.22', facecolor='#FEF5E7', edgecolor=c_cpu, lw=0.8),
                 zorder=6)

# Legend
ax2.legend(loc='upper right', bbox_to_anchor=(0.99, 0.90), frameon=True,
           facecolor='white', edgecolor='#DDDDDD', fontsize=9.5)

plt.tight_layout()
plt.savefig('kpti_latency_and_cpu.png', dpi=300, bbox_inches='tight')
print('Saved chart to kpti_latency_and_cpu.png')
plt.show()