"""The registered analysis of missed squats. The locked 70% of lifters open only with a link to the registration.

    python src/confirm.py data/openpowerlifting_2026-12-19.parquet --rehearsal --out results_new                               (exploration sample, as a test)
    python src/confirm.py data/openpowerlifting_2026-12-19.parquet --registration https://doi.org/10.5281/zenodo.XXXXXXX --out results_confirm   (locked sample)
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

import am_common as u

MAIN, MATTERS = "boosting", 0.01               # a change of 1 point in openers made is the smallest that matters
CAP = 25000                                  # training rows that TabICLv2 reads per fit; a fixed random draw if there are more
_models = u.models


class Capped:
    def __init__(self, model): self.model = model

    def fit(self, X, y):
        i = np.random.default_rng(0).permutation(len(X))[:CAP]      # always shuffled: TabICLv2's answers depend on the row order
        self.model.fit(X[i], y[i]); return self.model


u.models = lambda kind, seed: tuple(Capped(m) for m in _models(kind, seed)) if kind == "TabICL" else _models(kind, seed)


def arguments(what):
    """The locked sample opens only with the link of the registration; --rehearsal uses the exploration sample."""
    ap = argparse.ArgumentParser(); ap.add_argument("data", type=Path, help=what); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rehearsal", action="store_true"); ap.add_argument("--registration"); ap.add_argument("--without-gpu", action="store_true")
    a = ap.parse_args()
    if a.rehearsal == bool(a.registration):
        raise SystemExit("Give either --rehearsal or --registration LINK.")
    if a.registration and not re.fullmatch(r"https://doi\.org/10\.5281/zenodo\.\d+|https://github\.com/juhanimerilehto/after-the-miss/releases/tag/v[\w.-]+", a.registration):
        raise SystemExit("The locked sample stays closed: give the link of the published plan, such as https://doi.org/10.5281/zenodo.1234567")
    a.out.mkdir(parents=True, exist_ok=True)
    return a


def save(a, rows, verdicts):
    t, name = pd.DataFrame(rows), "rehearsal" if a.rehearsal else "confirm"
    t.to_csv(a.out / f"{name}.csv", index=False)
    (a.out / f"{name}.json").write_text(json.dumps(dict(sample="exploration" if a.rehearsal else "locked", registration=a.registration, verdicts=verdicts), indent=1))
    print(t.round(3).to_string(index=False)); print(json.dumps(verdicts, indent=1))


def like_for_like(q):
    """Second check: a missed first squat against a missed first deadlift, the same for second attempts, and the average of the two."""
    q = q[q.d1.notna() & (q.d1 != 0) & q.d2.notna() & (q.d2 != 0)].reset_index(drop=True); y, n, P, E, out = q.made_b1.to_numpy(), len(q), [], [], []
    base = ["male", "age", "bw", "year", "usa", "tested", "n_prior", "b_rel", "b_to_s", "d_to_s", "b_vs_best"]
    for k, name in ((1, "first"), (2, "second")):
        s = q[f"s{k}"].abs(); F = np.column_stack([q[base].to_numpy(float), s / q.bw, (s / q.s_best.where(q.s_best > 0)).clip(.7, 1.3).fillna(-1)] + ([q.s1_made] if k == 2 else []))
        (a, pa), (b, pb) = [u.effect(F, (q[f"{l}{k}"] < 0).astype(int).to_numpy(), y, np.arange(n), MAIN, full=True) for l in "sd"]
        E.append(a - b); P.append(pa - pb); out += [(f"missed {name} squat", a, pa), (f"missed {name} deadlift", b, pb), (f"difference, {name} attempts", a - b, pa - pb)]
    out.append(("H1 second check: mean difference, first and second attempts", np.mean(E), np.mean(P, axis=0)))
    return [dict(quantity=w, method=MAIN, control="same attempt number", estimate=100 * e, lo=100 * (e - 1.96 * np.sqrt((p ** 2).sum()) / n), hi=100 * (e + 1.96 * np.sqrt((p ** 2).sum()) / n), lifters=n) for w, e, p in out]


if __name__ == "__main__":
    a = arguments("OpenPowerlifting file"); q = u.table(u.meets(a.data, "after-the-miss", exploration=a.rehearsal)); rows, R = [], {}
    X, s, y = q[u.X].to_numpy(float), q.miss_s3.to_numpy(), q.made_b1.to_numpy()
    for k in [MAIN, "unadjusted", "standard"] + ([] if a.without_gpu else ["TabICL"]):
        R[k] = u.past_and_future(X, s, q.miss_d3.to_numpy(), y, k)
        for n, w in (("earlier minus later", "H1 difference (carry-over)"), ("later miss", "H2 missed last deadlift"), ("earlier miss", "missed last squat")):
            rows.append(dict(quantity=w, method=k, control="last deadlift", **dict(zip(("estimate", "lo", "hi"), 100 * np.array(R[k][n]))), lifters=len(q)))
    second = like_for_like(q); rows += second; other = second[-1]
    (_, lo, hi), (_, _, h2) = R[MAIN]["earlier minus later"], R[MAIN]["later miss"]
    v = {"H1": "not robust: earlier attempts do not show it, so no carry-over is claimed" if hi < 0 and other["hi"] >= 0 else "a carry-over that matters" if hi < -MATTERS else "a carry-over, possibly too small to matter" if hi < 0 else "no meaningful carry-over" if lo > -MATTERS and hi < MATTERS else "the data cannot settle it",
         "H2": "supported: form on the day links the lifts" if h2 < 0 else "not supported"}
    if "TabICL" in R: v["H3"] = "supported" if lo <= R["TabICL"]["earlier minus later"][0] <= hi else "not supported"
    save(a, rows, v)
