"""python figure.py output after_the_miss.png     (reads rates.csv, exploration_table.csv and simulation_results.csv)"""
import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, GREY, OR, GREEN = "#0B63B5", "#6B6B6B", "#B8500B", "#2A7F62"
METHODS = [("unadjusted", "Unadjusted", GREY, "o"), ("standard", "Regression", OR, "s"), ("boosting", "Boosting", GREEN, "^"), ("TabICL", "TabICLv2 (new)", BLUE, "D")]
ANSWERS = [("earlier miss", "Missed last squat\n(before the bench)"), ("later miss", "Missed last deadlift\n(after the bench)"), ("earlier minus later", "Difference:\ncarry-over")]
WORLDS = [("bad day", "Bad day only"), ("carry-over", "Carry-over only"), ("both", "Both")]


def draw(folder):
    r, e, s = (pd.read_csv(f"{folder}/{f}.csv") for f in ("rates", "exploration_table", "simulation_results"))
    fig = plt.figure(figsize=(7.08, 5.3), layout="constrained")
    T, B = fig.subfigures(2, 1, height_ratios=[1, 1.05])
    a, b = T.subplots(1, 2, width_ratios=[1, 1.7])
    for i, (k, w) in enumerate(r.groupby("other_lift", sort=False)):
        for v, c, mk, lab in ((0, GREY, "o", "made"), (1, BLUE, "D", "missed")):
            q = w[w.missed == v].iloc[0]
            x = i + (v - .5) * .25
            a.errorbar(x, q.bench_opener_made, yerr=q.half_width, fmt=mk, color=c, ms=5, lw=1.3)
            a.annotate(lab, (x, q.bench_opener_made), xytext=(-7 if v == 0 else 7, 0), textcoords="offset points", ha="right" if v == 0 else "left", va="center", fontsize=8, color=c)
    a.set(xticks=[0, 1], xticklabels=["Last squat\n(before)", "Last deadlift\n(after)"], xlim=(-.75, 1.75), ylim=(87.5, 93), ylabel="Bench openers made (%)")
    a.grid(axis="y", color="#E3E3E3", lw=.6); a.set_axisbelow(True)
    for i, (k, _) in enumerate(ANSWERS):
        for j, (m, name, c, mk) in enumerate(METHODS):
            w = e[(e.answer == k) & (e.method == m)].iloc[0]
            b.errorbar(100 * w.effect, i + (j - 1.5) * .17, xerr=[[100 * (w.effect - w.lo)], [100 * (w.hi - w.effect)]], fmt=mk, color=c, ms=4, lw=1.1, label=name if i == 0 else None)
    b.axvline(0, color="black", lw=.8, zorder=0); b.set(yticks=range(3), yticklabels=[n for _, n in ANSWERS], ylim=(2.5, -.5), xlim=(-5, .5), xlabel="Change in bench openers made (points)")
    b.grid(axis="x", color="#E3E3E3", lw=.6); b.set_axisbelow(True)
    ax = B.subplots(1, 3, sharey=True)
    s["err"] = 100 * (s.est - s.truth)
    for x, (w, title) in zip(ax, WORLDS):
        for i, k in enumerate(("earlier miss", "earlier minus later")):
            for j, (m, name, c, mk) in enumerate(METHODS):
                v = s[(s.world == w) & (s.answer == k) & (s.method == m)].err
                p = np.percentile(v, [5, 50, 95])
                x.errorbar(i + (j - 1.5) * .17, p[1], yerr=[[p[1] - p[0]], [p[2] - p[1]]], fmt=mk, color=c, ms=4, lw=1.1)
        x.axhline(0, color="black", lw=.8, zorder=0); x.set(xticks=[0, 1], xticklabels=["Missed squat\nalone", "Difference to\nlater miss"], xlim=(-.5, 1.5), ylim=(-5, 4))
        x.set_title(title, loc="left"); x.grid(axis="y", color="#E3E3E3", lw=.6); x.set_axisbelow(True)
    ax[0].set_ylabel("Simulated lifters:\nerror (points)")
    fig.legend(*b.get_legend_handles_labels(), loc="outside lower center", ncols=4, handletextpad=.3)
    return fig, (a, b, ax[0])


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = draw(sys.argv[1])
    for ax, t, x in zip(axes, "abc", (-.3, -.42, -.32)): ax.text(x, 1.03, t, transform=ax.transAxes, fontsize=10, fontweight="bold")
    fig.savefig(sys.argv[2], dpi=400, bbox_inches="tight")
