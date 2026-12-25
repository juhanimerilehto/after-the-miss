"""Estimators shared with the round-number study: cross-fitted doubly robust effect of a yes/no exposure, clustered by lifter."""
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


def models(kind, seed):
    if kind == "standard":
        from sklearn.linear_model import LogisticRegression, Ridge
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import SplineTransformer, StandardScaler
        pre = lambda: (StandardScaler(), SplineTransformer(n_knots=4, degree=3, extrapolation="linear"), StandardScaler())
        return make_pipeline(*pre(), LogisticRegression(C=0.1, max_iter=2000)), make_pipeline(*pre(), Ridge(100.0))
    if kind == "boosting":
        from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
        kw = dict(max_iter=120, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=40, random_state=seed)
        return HistGradientBoostingClassifier(**kw), HistGradientBoostingRegressor(**kw)
    from tabicl import TabICLClassifier, TabICLRegressor
    return TabICLClassifier(random_state=seed), TabICLRegressor(random_state=seed)


def effect(X, t, y, ids, kind, seed=0, full=False):
    """Average effect of t on y: (estimate, low, high). kind 'unadjusted' is the plain difference."""
    t, y = t.astype(float), y.astype(float)
    if kind == "unadjusted":
        phi, e = t * (y - y[t == 1].mean()) / t.mean() - (1 - t) * (y - y[t == 0].mean()) / (1 - t.mean()), y[t == 1].mean() - y[t == 0].mean()
    else:
        u = np.unique(ids)
        f = np.random.default_rng(seed).integers(0, 2, len(u))[np.searchsorted(u, ids)]
        p, m0, m1 = np.empty(len(y)), np.empty(len(y)), np.empty(len(y))
        binary = set(np.unique(y)) <= {0.0, 1.0}
        for k in (0, 1):
            tr, te = f != k, f == k
            p[te] = models(kind, seed)[0].fit(X[tr], t[tr]).predict_proba(X[te])[:, 1]
            for v, m in ((0, m0), (1, m1)):
                c, r = models(kind, seed); q = tr & (t == v)
                m[te] = c.fit(X[q], y[q]).predict_proba(X[te])[:, 1] if binary else r.fit(X[q], y[q]).predict(X[te])
        p = np.clip(p, 0.02, 0.98)
        phi = m1 - m0 + t * (y - m1) / p - (1 - t) * (y - m0) / (1 - p)
        e = phi.mean(); phi = phi - e
    if full:
        return e, phi
    se = np.sqrt((pd.Series(phi).groupby(ids).sum() ** 2).sum()) / len(y)
    return e, e - 1.96 * se, e + 1.96 * se


def meets(parquet, salt, exploration=True):
    """Raw full meets 2012 to 2019 with nine attempts on record; one meet per lifter, by a fixed hash; 30% of lifters."""
    import duckdb, hashlib
    h = lambda s: int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    c = duckdb.connect()
    cols = ", ".join(f"{l}{i}Kg as {l[0].lower()}{i}" for l in ("Squat", "Bench", "Deadlift") for i in (1, 2, 3))
    d = c.sql(f"""select Name, Sex, Date, Age age, BodyweightKg bw, TotalKg total, MeetCountry='USA' usa, coalesce(Tested,false) tested, {cols}
        from '{parquet}' where Event='SBD' and Equipment='Raw' and BodyweightKg>0 and Sex in ('M','F') and Date>='2005-01-01' and Date<'2020-01-01'
          and Squat1Kg is not null and Bench1Kg is not null and Deadlift1Kg is not null
        qualify row_number() over (partition by Name, Date order by TotalKg desc nulls last)=1 order by Name, Date""").df()
    keep = {n: (h(f"{salt}|{n}") < 0.30) == exploration for n in d.Name.unique()}
    d = d[d.Name.map(keep)].reset_index(drop=True)
    for l in "sbd":                                         # best made so far, before this meet
        best = d[[f"{l}{i}" for i in (1, 2, 3)]].clip(lower=0).max(axis=1)
        d[f"{l}_best"] = best.groupby(d.Name).transform(lambda v: v.shift().cummax())
    d["n_prior"] = d.groupby("Name").cumcount()
    d = d[d.Date >= "2012-01-01"].copy()
    d["pick"] = [h(f"{n}|{x}") for n, x in zip(d.Name, d.Date)]
    d = d.sort_values("pick").drop_duplicates("Name").sort_values(["Name"]).reset_index(drop=True)
    d["id"], d["male"], d["year"], d["usa"], d["tested"] = np.arange(len(d)), (d.Sex == "M").astype(int), d.Date.dt.year, d.usa.astype(int), d.tested.astype(int)
    d["age"] = d.age.fillna(-1)
    return d.drop(columns=["Name", "pick"])


def table(d):
    """One row per lifter who took all squat and bench openers: last squat missed (exposure), bench opener made (outcome)."""
    k = (d.s1 != 0) & (d.s2 != 0) & (d.s3 != 0) & (d.b1 != 0) & d[["s1", "s2", "s3", "b1"]].notna().all(axis=1)
    q = d[k].copy(); A = q[["s1", "s2", "s3", "b1", "d1"]].abs()
    q["miss_s3"], q["miss_b1"] = (q.s3 < 0).astype(int), (q.b1 < 0).astype(int)
    q["made_b1"] = 1 - q.miss_b1
    q["s1_made"], q["s2_made"] = (q.s1 > 0).astype(int), (q.s2 > 0).astype(int)
    q["s3_step"], q["s_rel"], q["b_rel"] = 100 * (A.s3 / A.s2 - 1), A.s3 / q.bw, A.b1 / q.bw
    q["b_to_s"], q["d_to_s"] = A.b1 / A.s1, (A.d1 / A.s1).fillna(-1)
    q["s_vs_best"] = (A.s3 / q.s_best.where(q.s_best > 0)).clip(.7, 1.3).fillna(-1)
    q["b_vs_best"] = (A.b1 / q.b_best.where(q.b_best > 0)).clip(.7, 1.3).fillna(-1)
    q = q[q.d3.notna() & (q.d3 != 0)]                       # the control miss: the last deadlift, taken after the bench
    q["miss_d3"] = (q.d3 < 0).astype(int)
    return q.reset_index(drop=True)


def past_and_future(X, past, future, y, kind, seed=0):
    """Effect of the earlier miss, of the later miss, and their difference, each as (estimate, low, high)."""
    n, ids = len(y), np.arange(len(y))
    a, pa = effect(X, past, y, ids, kind, seed, full=True)
    b, pb = effect(X, future, y, ids, kind, seed, full=True)
    out = {}
    for k, e, phi in (("earlier miss", a, pa), ("later miss", b, pb), ("earlier minus later", a - b, pa - pb)):
        se = np.sqrt((phi ** 2).sum()) / n
        out[k] = (e, e - 1.96 * se, e + 1.96 * se)
    return out


X = ["male", "age", "bw", "year", "usa", "tested", "n_prior", "s1_made", "s2_made", "s3_step", "s_rel", "b_rel", "b_to_s", "d_to_s", "s_vs_best", "b_vs_best"]
