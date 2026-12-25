"""python rates.py openpowerlifting.parquet output/rates.csv     (exploration sample; group-level rates only)"""
import sys
import numpy as np
import pandas as pd
import am_common as u

q = u.table(u.meets(sys.argv[1], "after-the-miss")); rows = []
for col, name in (("miss_s3", "last squat (before the bench)"), ("miss_d3", "last deadlift (after the bench)")):
    for v in (0, 1):
        k = q[q[col] == v].made_b1; p = k.mean()
        rows.append(dict(other_lift=name, missed=v, lifters=len(k), bench_opener_made=100 * p, half_width=196 * np.sqrt(p * (1 - p) / len(k))))
pd.DataFrame(rows).to_csv(sys.argv[2], index=False); print(pd.DataFrame(rows).round(2).to_string(index=False))
