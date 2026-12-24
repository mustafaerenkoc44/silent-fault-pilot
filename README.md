# Silent-fault pilot

If an analysis were quietly wrong, would its tests notice?

This is a rough prototype from December 2026. It puts one plausible research mistake at a time into a private copy of a package, recomputes a few results on example data, and runs the package's own tests. The interesting case is a fault that **changes a result while every test still passes**.

## What we found

We tried 26 hand-written faults on two established packages we did not write: [`inequality`](https://github.com/pysal/inequality) (commit `d913de6`) and [`powerlaw`](https://github.com/jeffalstott/powerlaw) (commit `8eb3b79`).

- 15 faults were caught and 11 were missed.
- 7 of the 11 missed faults changed at least one watched result by more than 0.1%. The other 4 did not.

**None of this is a bug in either package.** The faults exist only in our modified copies.

| Fault | Package | Largest relative change in a watched result | Tests |
|---|---|---|---|
| Sorting removed from the Gini coefficient | inequality | `wolfson` 0.136 → 0.57 | caught |
| Self-pairs counted in the denominator | inequality | `spatial_polarization` 1.129 → 1.085 | caught |
| Each neighbour link counted twice | inequality | `spatial_polarization` 1.129 → 3.061 | caught |
| Zero-weight links counted as neighbours | inequality | none seen | **missed** |
| Permutation p-value without the +1 correction | inequality | `spatial_p` 0.103 → 0.102 | caught |
| Off-by-one sample size in Theil | inequality | `theil` 0.107 → 0.075 | caught |
| Zero incomes replaced by one | inequality | none seen | caught |
| Group size ignored in between-group inequality | inequality | `theil_p` 0.028 → 0.98 | caught |
| Permutation p-value with the wrong denominator | inequality | `theil_p` 0.02800 → 0.02803 | caught |
| Median used in place of the mean | inequality | `atkinson` 0.052 → -0.134 | caught |
| Sorting removed from the Lorenz curve | inequality | `wolfson` 0.136 → -0.44 | caught |
| Ratio turned upside down | inequality | `wolfson` 0.136 → 0.095 | caught |
| Top 20% used in place of top 10% | inequality | `palma` 0.866 → 1.495 | caught |
| Unclassified units kept in the denominator | inequality | none seen | **missed** |
| Ties dropped from the permutation p-value | inequality | `S_p` 0.502 → 0.018 | **missed** |
| Sorting removed before cumulative shares | inequality | `schutz` 0.195 → 0 | **missed** |
| Sorting removed from the empirical CDF | powerlaw | none seen | **missed** |
| Tied values placed on the wrong side of the CDF | powerlaw | `terrorism_lognormal_R` -0.172 → -0.289 | caught |
| Values equal to the lower cut-off dropped | powerlaw | stops with an error | caught |
| Mean not subtracted in the variance | powerlaw | `blackouts_lognormal_p` 0.487 → 0.489 | **missed** |
| Factor of two missing from the likelihood-ratio test | powerlaw | `blackouts_truncated_power_law_p` 0.237 → 0.403 | **missed** |
| Density not rescaled after changing units | powerlaw | `pdf_first_bin` 14.218 → 0.014 | **missed** |
| Boundary values dropped from the fitted tail | powerlaw | none seen | caught |
| Values above the maximum left out of the tail count | powerlaw | `capped_tail` 44 → 34 | **missed** |
| Failed fits allowed to win | powerlaw | none seen | **missed** |
| Continuous formula used for count data | powerlaw | `terrorism_truncated_power_law_R` -0.073 → -0.537 | **missed** |

One example shows why such gaps are hard to see. `inequality` has a test for the Schutz distance, but its five example values give 0.15 whether or not they are sorted first. Removing the sort therefore passes, while the value for the 2000 income data of Mexican states falls from 0.195 to 0.

## Limits

- We chose the faults and the watched results, so the counts say nothing about how common these gaps are.
- The fault list was fixed before any test was run against it. It was not registered publicly in advance.
- "None seen" means none of our watched results moved. Another result might.
- Two `powerlaw` results use settings chosen to exercise specific code: a maximum value of 1,000,000 and data rescaled to millions.
- The two slow `powerlaw` test files use random numbers. They were run once on each fault that passed the fast files.

## Files

- `faults.py`: the 26 edits
- `headline_inequality.py`, `headline_powerlaw.py`: the watched results
- `run_pilot.py`, `run_slow_powerlaw.py`: the runners
- `results/`: raw output

## Run it

```bash
mkdir work
git clone https://github.com/pysal/inequality work/inequality
git -C work/inequality checkout d913de6
git clone https://github.com/jeffalstott/powerlaw work/powerlaw
git -C work/powerlaw checkout 8eb3b79
python3.12 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python run_pilot.py "$PWD/work" "$PWD/venv/bin/python" inequality.json inequality 4 fast
venv/bin/python run_pilot.py "$PWD/work" "$PWD/venv/bin/python" powerlaw.json powerlaw 3 fast
```

The code was written with help from Claude. MIT licence.
