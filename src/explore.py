"""python explore.py openpowerlifting.parquet exploration_table.csv [methods ...]     (30% of lifters)

Does missing the last squat lower the chance of making the bench opener, the next lift on the platform? Control: missing the last
deadlift, which comes after the bench and so cannot affect it. Both share the lifter's form on the day; only the squat came first."""
import sys
import pandas as pd
import am_common as u

q = u.table(u.meets(sys.argv[1], "after-the-miss")); rows = []
print(len(q), "lifters; missed last squat", round(q.miss_s3.mean(), 3), "missed last deadlift", round(q.miss_d3.mean(), 3), "bench opener made", round(q.made_b1.mean(), 3), flush=True)
for m in sys.argv[3:] or ["unadjusted", "standard", "boosting", "TabICL"]:
    r = u.past_and_future(q[u.X].to_numpy(float), q.miss_s3.to_numpy(), q.miss_d3.to_numpy(), q.made_b1.to_numpy(), m)
    rows += [dict(method=m, answer=k, lifters=len(q), effect=e, lo=lo, hi=hi) for k, (e, lo, hi) in r.items()]
    pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
print(pd.DataFrame(rows).round(4).to_string(index=False))
