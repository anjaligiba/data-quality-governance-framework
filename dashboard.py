import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

report = pd.read_csv('data_quality_report.csv')
dim = pd.read_csv('dimension_summary.csv')

NAVY = "#000060"   # Rabobank-ish
ORANGE = "#FF6600"
TEAL = "#1F8A8A"

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle("Data Quality Dashboard — Customer & Transaction Domain", fontsize=15, fontweight='bold', color=NAVY)

# 1. Quality score by rule
ax1 = axes[0,0]
colors = [ORANGE if s < 95 else TEAL for s in report['quality_score_pct']]
ax1.barh(report['column'] + " (" + report['dimension'].str[:4] + ")", report['quality_score_pct'], color=colors)
ax1.set_xlim(70, 101)
ax1.set_xlabel("Quality Score %")
ax1.set_title("Quality Score by Rule", fontweight='bold', color=NAVY)
ax1.axvline(95, color='red', linestyle='--', linewidth=0.8, label='95% threshold')
ax1.legend(fontsize=8)

# 2. Avg score by dimension
ax2 = axes[0,1]
ax2.bar(dim['dimension'], dim['avg_score'], color=NAVY)
ax2.set_ylim(80, 101)
ax2.set_ylabel("Avg Score %")
ax2.set_title("Quality by DAMA Dimension", fontweight='bold', color=NAVY)
ax2.tick_params(axis='x', rotation=30, labelsize=8)

# 3. Records failed by dimension
ax3 = axes[1,0]
ax3.bar(dim['dimension'], dim['total_failed'], color=ORANGE)
ax3.set_ylabel("Records Failed")
ax3.set_title("Records Failing Checks by Dimension", fontweight='bold', color=NAVY)
ax3.tick_params(axis='x', rotation=30, labelsize=8)

# 4. Overall gauge-style
ax4 = axes[1,1]
overall = report['quality_score_pct'].mean()
ax4.pie([overall, 100-overall], colors=[TEAL, '#E0E0E0'], startangle=90,
        counterclock=False, wedgeprops={'width':0.35})
ax4.text(0, 0, f"{overall:.1f}%", ha='center', va='center', fontsize=26, fontweight='bold', color=NAVY)
ax4.set_title("Overall Data Quality Score", fontweight='bold', color=NAVY)

plt.tight_layout(rect=[0,0,1,0.96])
plt.savefig('dashboard.png', dpi=130, bbox_inches='tight')
print("Dashboard saved")
