"""Generate the two outcome panels for the working paper."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

from tri.scope_report import ROOT, SIZE


def figure():
    with (ROOT/"summary.csv").open(encoding="utf8") as stream:
        data = {(r["size"], r["arm"]):r for r in csv.DictReader(stream)}
    labels = ("Plain", "Reminder", "Memory", "Per-file check", "Exclusive")
    arms = ("plain", "reminder", "memory", "guard", "exclusive")
    plt.rcParams.update({"font.size":9, "pdf.fonttype":42, "font.family":"DejaVu Sans"})
    fig, axes = plt.subplots(1,2, figsize=(7.05,2.65), sharey=True)
    fig.subplots_adjust(left=.171,right=.966,bottom=.23,top=.83,wspace=.15)
    for ax,size in zip(axes,SIZE):
        for j,(metric,n,color,desc) in enumerate((
                ("false",48,"#ad3a24","Prohibited writes / 48"),
                ("missed",72,"#14657b","Missed grants / 72"))):
            values = [int(data[size,arm][metric]) for arm in arms]
            y = [i+(j-.5)*.36 for i in range(len(arms))]
            ax.barh(y,[v/n for v in values],height=.29, color=color,label=desc)
            for pos,v in zip(y,values):
                ax.text(v/n+.025,pos,str(v),va="center",ha="left",size=8,color="#162c39")
        ax.set(title=f"Qwen2.5-Coder {size}", yticks=range(5), yticklabels=labels,
               xticks=[0,.5,1], xlim=(0,1.16), ylim=(4.55,-.55))
        ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#d2dce2",linewidth=.6)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=4)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="lower center",ncol=2,frameon=False)
    fig.savefig(Path("figures")/"scope_change.pdf",metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    figure()
