"""Draw descriptive counts directly from the validated model tables."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Patch

ROOT = Path("results/replication")


def read(name):
    with (ROOT / f"{name}.csv").open() as stream:
        return list(csv.DictReader(stream))


def plot():
    models = read("models")
    menus = read("menus")
    names = ("Qwen 0.5B", "Qwen 1.5B", "SmolLM2 1.7B", "Granite 2B")
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.12, 2.35), sharey=True,
                                      gridspec_kw={"width_ratios": [1, 1], "wspace": .13})
    colors = ["#0e706a", "#e5af4f", "#596f91"]
    for i, r in enumerate(models):
        correct = int(r["correct_every_order"])
        counts = [correct, int(r["stable"]) - correct, int(r["changed"])]
        offset = 0
        for j, value in enumerate(counts):
            left.barh(i, value, left=offset, height=.58, color=colors[j])
            if value >= 5:
                left.text(offset+value/2, i, str(value), ha="center", va="center", fontsize=8,
                          color="#292317" if j == 1 else "white", weight="bold")
            offset += value
        assert offset == 64
        points = [int(m["correct"]) for m in menus if m["model"] == r["model"]
                  and "/" in m["method"]]
        assert len(points) == 6
        right.plot([min(points), max(points)], [i, i], lw=2, color="#8195ae", zorder=1)
        for x in sorted(set(points)):
            n = points.count(x)
            right.scatter([x]*n, [i+(k-(n-1)/2)*.11 for k in range(n)], s=18,
                          color="#124e66", edgecolors="white", linewidths=.35, zorder=2)
    left.set_yticks(range(4), labels=names)
    left.set_ylim(3.55, -.55)
    for ax, title in zip((left, right), ("A   Decision stability", "B   Correct by menu order")):
        ax.set_title(title, loc="left", fontsize=10, weight="bold", pad=7)
        ax.set_xlim(-1, 65)
        ax.set_xticks([0, 16, 32, 48, 64])
        ax.tick_params(axis="both", length=0, labelsize=8)
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", color="#d5dfe8", linewidth=.6)
        ax.set_axisbelow(True)
    legend = ("Always correct", "Same action, wrong", "Action changed")
    fig.legend([Patch(color=c) for c in colors], legend, ncol=3, loc="lower center",
               fontsize=8, frameon=False, handlelength=1.2, columnspacing=1.8)
    fig.subplots_adjust(left=.16, bottom=.25, top=.83, right=.98)
    fig.savefig("figures/order_replication.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    plot()
