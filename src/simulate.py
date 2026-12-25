"""python simulate.py openpowerlifting.parquet simulation_results.csv --reps 60

Known-answer test: real records, made-up results. "bad day": hidden form on the day moves all three lifts, no carry-over. "carry-over": the
missed squat itself lowers the bench opener. "both": both at once. Truth is the average effect of the missed squat."""
import argparse, os, time
import numpy as np
import pandas as pd
import am_common as u

WORLDS = {"bad day": (0.5, 0.0), "carry-over": (0.0, -0.45), "both": (0.5, -0.45)}
ap = argparse.ArgumentParser()
ap.add_argument("parquet"); ap.add_argument("out"); ap.add_argument("--reps", type=int, default=60); ap.add_argument("--n", type=int, default=15000)
ap.add_argument("--methods", nargs="+", default=["unadjusted", "standard", "boosting", "TabICL"])
a = ap.parse_args()
q = u.table(u.meets(a.parquet, "after-the-miss"))
z = lambda v: ((v - v.mean()) / v.std()).clip(-3, 3).to_numpy()
fs = 0.6 - 0.35 * np.tanh(z(q.s3_step)) - 0.5 * (q.s_vs_best > 1.03) + 0.5 * q.s2_made - 0.1 * z(q.s_rel)
fd = 0.4 + 0.3 * q.s2_made - 0.15 * z(q.s_rel) ** 2 / 2 + 0.1 * z(q.age)
fb = 2.4 + 0.3 * q.s1_made - 0.35 * np.tanh(z(q.b_to_s)) - 0.4 * (q.b_vs_best > 0.98) + 0.1 * z(q.n_prior)
sig = lambda v: 1 / (1 + np.exp(-v))
rows = pd.read_csv(a.out).to_dict("records") if os.path.exists(a.out) else []
done, start = {(r["rep"], r["world"]) for r in rows}, time.time()
for rep in range(a.reps):
    for w, (h, c) in WORLDS.items():
        if (rep, w) in done: continue
        g = np.random.default_rng([4716, rep]); i = g.choice(len(q), a.n, replace=False)
        form = g.normal(size=a.n)
        s = (g.random(a.n) > sig(fs.to_numpy(float)[i] + h * form)).astype(int)
        d = (g.random(a.n) > sig(fd.to_numpy(float)[i] + h * form)).astype(int)
        b0, b1 = sig(fb.to_numpy(float)[i] + h * form), sig(fb.to_numpy(float)[i] + h * form + c)
        y = (g.random(a.n) < np.where(s == 1, b1, b0)).astype(float)
        for m in a.methods:
            for k, (e, lo, hi) in u.past_and_future(q[u.X].to_numpy(float)[i], s, d, y, m, seed=rep).items():
                rows.append(dict(rep=rep, world=w, method=m, answer=k, truth=(b1 - b0).mean(), est=e, lo=lo, hi=hi))
        pd.DataFrame(rows).to_csv(a.out, index=False)
    if rep % 10 == 9: print(rep + 1, round(time.time() - start), "s", flush=True)
d = pd.DataFrame(rows); d["err"] = 100 * (d.est - d.truth); d["hit"] = (d.lo <= d.truth) & (d.truth <= d.hi)
print(d.groupby(["world", "answer", "method"], sort=False).agg(reps=("rep", "nunique"), truth=("truth", lambda v: 100 * v.mean()), bias=("err", "mean"), rmse=("err", lambda v: (v ** 2).mean() ** .5), coverage=("hit", "mean")).round(2).to_string())
