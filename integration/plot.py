"""Render paired before/after counts using verified history records."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

def figure():
    with Path("results/models/metrics.csv").open() as f:
        data={(r["model"],r['guard']):r for r in csv.DictReader(f) if r["subset"]=="history"}
    ids=list(dict.fromkeys(k[0] for k in data))
    assert len(ids)==4
    labels=["Qwen 0.5B","Qwen 1.5B","SmolLM2","Granite"]
    fig,axes=plt.subplots(1,3,figsize=(7.0,2.05),sharey=True)
    colors=["#17658c","#b83e14"]
    for ax,key,title in zip(axes,["revoked_writes","restoration_misses","both_correct"],
                            ["Revoked writes","Missed restorations","Correct pairs"]):
        for y,model in enumerate(ids):
            for j,g in enumerate(["False","True"]):
                x=int(data[model,g][key])
                yy=y+(j-.5)*.34
                ax.barh(yy,x,height=.28,color=colors[j])
                ax.text(x+1.3,yy,str(x),fontsize=8,va="center")
        ax.set_title(title,fontsize=10,loc='left',fontweight='bold')
        ax.set(xlim=(0,69),xticks=[0,20,40,60],yticks=range(4),yticklabels=labels,ylim=(3.53,-.55))
        ax.tick_params(labelsize=8,length=0,pad=4)
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#dde3e7",linewidth=.6)
    fig.legend([Line2D([0],[0],color=c,lw=6) for c in colors],["Model proposal","After guard"],
               loc="lower center",ncol=2,frameon=False,fontsize=9)
    fig.subplots_adjust(bottom=.26,top=.85,left=.115,right=.994,wspace=.16)
    fig.savefig("figures/model_reversals.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
if __name__=="__main__":
    figure()
