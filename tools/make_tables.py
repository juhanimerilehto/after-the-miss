"""Writes every table and quoted number of the report from results/*.csv, so that text and data cannot drift apart.

    python tools/make_tables.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R, T = ROOT / "results", ROOT / "paper" / "tables"
T.mkdir(parents=True, exist_ok=True)
END = "\n\\bottomrule%\n"
num = lambda v, d=1: f"{v:.{d}f}".replace("-", "$-$") if round(v, d) != 0 else f"{0:.{d}f}"
big = lambda v: f"{int(v):,}".replace(",", "\\,")


def save_numbers(v):
    (T / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{x}}}\n" for k, x in v.items()))
    print("\n".join(f"{k}: {x}" for k, x in v.items()))


e, r, s = (pd.read_csv(R / f"{f}.csv") for f in ("exploration_table", "rates", "simulation_results"))
M = [("unadjusted", "Unadjusted", "Un"), ("standard", "Regression", "Reg"), ("boosting", "Boosting", "Bo"), ("TabICL", "TabICLv2", "Tab")]
Q = [("earlier miss", "Missed last squat", "Early"), ("later miss", "Missed last deadlift", "Late"), ("earlier minus later", "Difference", "Diff")]
L, v = [], {"NLifters": big(e.lifters.iloc[0])}
for m, lab, mm in M:
    row = [lab]
    for k, _, kk in Q:
        w = e[(e.method == m) & (e.answer == k)].iloc[0]; row.append(f"{num(100 * w.effect)} [{num(100 * w.lo)}, {num(100 * w.hi)}]")
        v[kk + mm], v[kk + mm + "Ci"] = num(100 * w.effect), f"{num(100 * w.lo)} to {num(100 * w.hi)}"
    L.append(" & ".join(row) + r" \\")
(T / "effects.tex").write_text("\n".join(L) + END)
for (lift, miss), k in zip([(l, x) for l in r.other_lift.unique() for x in (0, 1)], ("SqMade", "SqMiss", "DlMade", "DlMiss")):
    w = r[(r.other_lift == lift) & (r.missed == miss)].iloc[0]; v[k], v[k + "N"] = f"{w.bench_opener_made:.1f}", big(w.lifters)
s["err"], s["hit"] = 100 * (s.est - s.truth), (s.lo <= s.truth) & (s.truth <= s.hi)
t = s.groupby(["world", "answer", "method"]).agg(reps=("rep", "nunique"), truth=("truth", lambda x: 100 * x.mean()), bias=("err", "mean"), med=("err", "median"), rmse=("err", lambda x: np.sqrt((x ** 2).mean())), worst=("err", lambda x: x.abs().max()), cov=("hit", "mean"))
L = []
for w, name, ww in (("bad day", "Bad day only", "Bad"), ("carry-over", "Carry-over only", "Carry"), ("both", "Both", "Both")):
    for i, (m, lab, mm) in enumerate(M):
        a, b = t.loc[(w, "earlier miss", m)], t.loc[(w, "earlier minus later", m)]
        L.append(" & ".join([f"{name}" if i == 0 else (f"(truth {num(a.truth)})" if i == 1 else ""), lab, num(a.bias), num(a.rmse), f"{100 * a['cov']:.0f}", num(b.bias), num(b.rmse), num(b.worst), f"{100 * b['cov']:.0f}"]) + r" \\")
        v[f"{ww}Early{mm}"], v[f"{ww}Diff{mm}"], v[f"{ww}Rmse{mm}"], v[f"{ww}Worst{mm}"] = num(a.bias), num(b.bias), num(b.rmse), num(b.worst, 0)
    v[f"{ww}Truth"] = num(a.truth); L.append(r"\addlinespace")
(T / "simulation.tex").write_text("\n".join(L[:-1]) + END)
v["SimReps"] = int(t.reps.min())
save_numbers(v)


# the rehearsal of the registered analysis (src/confirm.py --rehearsal), run on the exploration sample
q = pd.read_csv(R / "confirm_rehearsal.csv")


def plan(name, quantity, d=1, f=1, share=0.3, **where):
    """Estimate, interval, and the half-width expected in the locked sample, which is (1 - share) / share times as large."""
    w = q[q.quantity == quantity]
    for k, x in where.items(): w = w[w[k] == x]
    w = w.iloc[0]; half = f * (w.hi - w.lo) / 2 * np.sqrt(share / (1 - share))
    p[name], p[name + "Ci"], p[name + "Half"], p[name + "Power"] = num(f * w.estimate, d), f"{num(f * w.lo, d)} to {num(f * w.hi, d)}", num(half, d), num(half * 2.8 / 1.96, d)


p = {}
plan("PlanDiff", "H1 difference (carry-over)", method="boosting"); plan("PlanTab", "H1 difference (carry-over)", method="TabICL"); plan("PlanSecond", "H1 second check: mean difference, first and second attempts")
for k, n in (("One", "first"), ("Two", "second")):
    plan(f"Sq{k}", f"missed {n} squat"); plan(f"Dl{k}", f"missed {n} deadlift"); plan(f"Df{k}", f"difference, {n} attempts")
with open(T / "numbers.tex", "a") as h: h.write("".join(f"\\newcommand{{\\{k}}}{{{x}}}\n" for k, x in p.items()))
