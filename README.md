# After the miss

**Does missing the last squat hurt the bench press, or is it just a bad day?**

![A missed squat predicts a missed bench opener better than a missed deadlift does](paper/figures/after_the_miss.png)

Lifters who miss their last squat make the bench opener 3.5 percentage points less often. But a missed last deadlift, which has not happened yet, already goes with 1.4 to 2.1 points. The difference, 1.4 to 2.1 points, is what a carry-over could explain. First and second attempts show no such difference, so we do not claim one.

The report is in [`paper/after-the-miss.pdf`](paper/after-the-miss.pdf).

> **Exploratory stage.** These results use 30% of lifters. The other 70% stay locked until the analysis plan is registered.

## Findings so far

- Roughly half of the apparent effect reflects something shared, such as form on the day.
- The rest is not robust. Comparing first attempts with first attempts and second with second leaves a mean difference of −0.2 points (−1.6 to 1.2).
- In a simulation with a known answer, adjusting for the lifter's record does not remove a hidden bad day, whatever the method. Comparing with the later lift does, if form weighs equally on all lifts.
- TabICLv2, a tabular foundation model, is the least reliable estimator here: a few estimates are off by up to 16 points.

## Reproduce

```powershell
conda env create -f environment.yml
conda activate after-the-miss
python src/run_all.py data/openpowerlifting_2026-12-19.parquet --quick
python src/run_all.py data/openpowerlifting_2026-12-19.parquet
```

`--quick` runs two simulation repetitions and the two simplest estimators on the real data. The full run needs an NVIDIA GPU for TabICLv2 and takes hours. Add `--without-tabicl` to skip that model. New results go to `results_new`, so the deposited ones stay untouched. See [`data/README.md`](data/README.md) for the data.

The registered analysis can be rehearsed on the exploration sample. It refuses the locked sample without the link of the published plan, [`PREREGISTRATION.md`](PREREGISTRATION.md):

```powershell
python src/confirm.py data/openpowerlifting_2026-12-19.parquet --rehearsal --out results_new
```

To rebuild the report's tables and numbers from the deposited results, no data or GPU needed:

```powershell
python tools/make_tables.py
cd paper
latexmk -pdf after-the-miss.tex
```

## Contents

| Path | What it holds |
|---|---|
| `PREREGISTRATION.md` | The analysis plan, fixed before the locked data are opened |
| `src/am_common.py` | Sample and estimators |
| `src/rates.py` | Bench openers made, by the result of the squat and the deadlift |
| `src/explore.py` | Adjusted links and their difference |
| `src/simulate.py` | Known-answer simulation |
| `src/confirm.py` | The registered analysis; locked until registration |
| `src/figure.py` | The figure |
| `tools/csv_to_parquet.py` | Converts an OpenPowerlifting CSV export |
| `src/run_all.py` | Runs everything in order |
| `results/` | Result files behind every estimate in the report |
| `tools/make_tables.py` | Writes the report's tables and quoted estimates from `results/` |
| `paper/` | LaTeX source, bibliography and PDF |
| `data/README.md` | How to get the data |

## Citing and licence

See `CITATION.cff`. Code is under the MIT licence. The report, figure and result tables are under CC BY 4.0.
