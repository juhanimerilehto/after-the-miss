# Preregistration: After the miss: does a failed squat carry over to the bench press?

Version 1.0. This plan was written before the locked data were opened. The date that counts is the date of the public release that contains this file, as recorded by Zenodo. Later changes appear as new versions, with the reason stated, and never replace this one.

## Metadata

### Description

Powerlifters who miss a squat are less likely to make the bench press opener that follows. The miss may carry over, or both may reflect a bad day. We separate the two by comparing missed squats with missed deadlifts, which come after the bench press and cannot influence it. The hypotheses come from a random 30% of lifters. The other 70% have not been analysed and are used for the test.

### Contributors

Juhani Merilehto; Samuli Oja

### License

CC-BY 4.0

### Subject

Sports Sciences; Social and Behavioral Sciences; Applied Statistics

### Tags

powerlifting; carry-over; failure; negative control; causal inference; open data

## Study information

### Research questions

1.  Does missing a squat lower the chance of making the bench press opener beyond what a bad day explains?

2.  How much of the link between missed lifts reflects shared form on the day?

### Hypotheses

- H1 (directional, primary): missing the last squat goes with a larger drop in bench openers made than missing the last deadlift does. A carry-over is claimed only if the same holds for first and second attempts.

- H2 (directional, secondary): missing the last deadlift, which comes later, goes with fewer bench openers made.

- H3 (method): the TabICLv2 estimate for H1 lies inside the 95% interval of gradient boosting.

## Data description

### Datasets used

OpenPowerlifting, export of 19 December 2026 (revision ff7206c5; 4,100,791 entries). We use full meets in raw equipment from 2012 to 2019 with an opening attempt on record in all three lifts. Meets from 2005 on are used only for a lifter’s earlier bests and number of meets.

### Data availability

Publicly available

### Data access

No restrictions. The maintainers place the data in the public domain. The download link always gives the newest export, so the file used is identified by checksum: SHA-256 of the CSV 6e85342577b39ab55f0bf732592428185a59d7d67d00b6f481795c2232d42259.

### Data identifiers

<https://www.openpowerlifting.org>

### Access date

December 2026 (export dated 19 December 2026)

### Data collection procedures

Volunteers collect published meet results from federations worldwide. Coverage varies by country, federation and year. The sample is competitive lifters, not the public.

### Data collection procedures documentation

<https://gitlab.com/openpowerlifting/opl-data>

### Codebook

<https://openpowerlifting.gitlab.io/opl-csv/bulk-csv-docs.html>. Fields used: Name, Sex, Event, Equipment, Age, BodyweightKg, all nine attempts, TotalKg, Date, MeetCountry, Tested.

## Variables

### Manipulated variables

Not applicable. This is an observational study.

### Measured variables

- **Outcome:** the first bench press attempt is made.

- **Exposure:** the last squat is missed.

- **Control exposure:** the last deadlift is missed.

- **Second check:** the same pair for first attempts and for second attempts.

- **Covariates, main comparison:** sex, age, body weight, year, USA, drug-tested meet, number of earlier meets, first and second squat made or not, step to the last squat, last squat and bench opener relative to body weight and to earlier bests, and the ratios of the bench and deadlift openers to the squat opener.

- **Covariates, second check:** the same, with the squat of that attempt number and without results of later squats.

### Missing data

Missing age and missing earlier bests are flagged with a value of −1. Lifters who passed one of the squats, the first bench press or the last deadlift are left out. The second check also needs the first two deadlifts.

### Unit of analysis

One meet per lifter, picked by a fixed hash. The exploration sample held 31,493 lifters, so the locked 70% should hold about 73,500.

### Statistical outliers

None are removed. Ratios to earlier bests are limited to 0.7 to 1.3.

### Sampling weights

None exist and none are used.

## Knowledge of data

### Prior publication or dissemination

None published by us. Exploratory technical reports on this and other questions in the same archive are drafted.

### Prior knowledge

Both authors know all results from the exploration sample, given here for the main method in percentage points of bench openers made.

| Attempt | Missed squat        | Missed deadlift     | Difference          |
|---------|---------------------|---------------------|---------------------|
| Last    | −3.4 (−4.1 to −2.7) | −1.7 (−2.4 to −1.0) | −1.7 (−2.7 to −0.8) |
| Second  | −3.9 (−4.8 to −2.9) | −3.1 (−4.3 to −1.8) | −0.8 (−2.3 to 0.7)  |
| First   | −5.5 (−6.6 to −4.3) | −5.8 (−7.8 to −3.8) | +0.3 (−1.9 to 2.5)  |

The exploration sample therefore suggests a carry-over for last attempts only, and the rule below would not have claimed one.

Our other studies used overlapping lifters for other questions, including the choice and success of third attempts. The link between squats, deadlifts and the bench opener has not been looked at in the locked lifters. The analysis script refuses to open them without the link of this registration.

Two parts of the design changed after exploratory results were seen. The first control used the same two lifts with their roles swapped, which tests nothing, and was replaced by the last deadlift. The second check was added on 26 December 2026. A comparison of the last squat with the first deadlift was also seen then (difference +1.0, −1.1 to 3.0) and dropped, because the two attempts are not alike.

## Analyses

### Statistical models

Each link is a doubly robust average effect. Models for the miss and for the outcome are fitted on one half of the lifters and applied to the other. The main method is gradient boosting (scikit-learn: 120 iterations, learning rate 0.05, 15 leaves, at least 40 records per leaf, seed 0). Estimated chances of a miss are limited to 0.02 to 0.98.

- **H1:** the link with the missed last squat minus the link with the missed last deadlift. Its interval takes into account that both come from the same lifters.

- **Second check:** the same difference for first attempts and for second attempts, and the mean of the two.

- **H2:** the link with the missed last deadlift.

All settings are fixed in src/confirm.py in this repository.

### Effect size

The smallest effect that matters is 1 percentage point, or one more missed opener per 100 lifters. About 91% of openers are made.

### Statistical power

Precision is scaled from the exploration sample to one 7/3 as large. The expected half-widths are 0.6 points for the main difference and 0.9 for the second check. With 80% power, we would detect 0.9 and 1.3 points. If a carry-over of 1.7 points existed at every attempt, both conditions would be met in about 95% of studies.

### Inference criteria

Two-sided 95% intervals.

| Main difference                       | Second check       | What the paper will say                    |
|---------------------------------------|--------------------|--------------------------------------------|
| Wholly below 0                        | Not wholly below 0 | Not robust; no carry-over is claimed       |
| Wholly below −1                       | Wholly below 0     | A carry-over that matters                  |
| Below 0, but reaching above −1        | Wholly below 0     | A carry-over, possibly too small to matter |
| Wholly between −1 and +1, including 0 | Any                | No meaningful carry-over                   |
| Anything else                         | Any                | The data cannot settle it                  |

H2 is supported if its interval lies wholly below 0. H1 is the only primary test, so no correction for multiple tests is made.

### Assumption violation or model non-convergence

The comparison assumes that form on the day links the bench opener equally strongly to missed squats and to missed deadlifts of the same attempt number. This cannot be tested directly. The second check looks at it from another side. If TabICLv2 cannot be run, H3 is reported as not tested. Any other departure from the code is listed in the paper with its reason.

### Reliability and robustness testing

- **Other estimators:** plain difference, regression with splines, and TabICLv2 (tabicl 2.2.1, at most 25,000 training rows per fit, in random order with a fixed seed). They are reported whatever they show.

- **Known-answer test, done:** the comparison without a control reported a carry-over of about 1.7 points when none existed. With the control, the bias was close to zero. TabICLv2 was the least reliable.

The complete script has been run on the exploration sample and gives the results of the report, apart from changes for TabICLv2, whose answers depend on the order of its training rows (H1 estimate −1.4 in file order, −1.9 shuffled).

### Exploratory analysis

Results by sex, experience and size of the last step may be shown. They are labelled exploratory.
