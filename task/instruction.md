NASA's Kepler mission monitored stellar brightness to find exoplanets. A transiting planet creates small, repeating dips in a star's light curve. Your task is to build a pipeline that recovers orbital periods from real Kepler long-cadence light curve FITS files.

The dataset is available under `/app/data/lightcurves/<STAR_ID>/*.fits`. Each star directory uses an anonymized ID such as `star_001`. Each star includes 12 Kepler long-cadence quarter files.

Each FITS file contains a binary table with at least these columns:

- `TIME`
- `PDCSAP_FLUX`
- `PDCSAP_FLUX_ERR`
- `SAP_QUALITY` in the packaged Kepler files

Use the quality flag column from the FITS table and ignore rows with nonzero quality.

Requirements:

- Process every star under `/app/data/lightcurves/`.
- Parse the FITS files yourself. `astropy` is available, but you still need to build the end-to-end detection pipeline.
- Ignore rows with nonzero quality flags.
- Remove NaNs and normalize flux before searching for transit signals.
- Detect one or more periodic transit signals per star.
- Estimate each orbital period in days.

Runtime guidance:

- The task has a fixed time budget. Exhaustive BLS/autoperiod searches across tens of millions of trial periods are unlikely to finish.
- Prefer bounded or coarse-to-fine searches over a practical period grid.
- Validate your approach on one star first, then run the full dataset.
- Write any scripts or helper files you need under `/app`.

Write your final predictions to `/app/output/periods.csv` with this exact header:

```csv
star_id,period_days
```

Emit one row per detected planet. Example:

```csv
star_001,6.098
star_001,19.577
star_002,10.30
```

Use the anonymized directory name as `star_id`. Row order does not matter.

Scoring is deterministic. Predictions are matched to hidden ground-truth periods independently for each star with optimal bipartite matching. A prediction counts as correct when `abs(pred - true) / true < 0.02`. The final score is `F1 = 2*TP / (2*TP + FP + FN)`. The task passes when `F1 >= 0.8`.
