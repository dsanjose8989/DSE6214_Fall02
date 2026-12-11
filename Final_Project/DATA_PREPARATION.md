# Data source and preparation
Source: Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021), UCI Predict Students' Dropout and Academic Success, dataset 697. https://doi.org/10.24432/C5MC89 . License: CC BY 4.0; attribution retained. Dataset page: https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success . Download the official data.csv only if the included copy is unavailable, and verify its hash before use.

The audited semicolon-delimited data have 4,424 rows, 36 original predictors plus Target, zero missing entries and zero exact duplicate rows. Eight enrollment predictors are selected in src/common.py. Semester outcomes and timing-ambiguous status/financial predictors are excluded. No private institutional student data are included.

Run `python prepare_data.py --raw data/raw/data.csv --output data` to reproduce the original split. The code checks raw SHA-256, shape, targets, missingness and duplicates, then uses stratified seed-42 splits of 3,096 training, 664 validation and 664 test rows. source_row_id is provenance, never a predictor. The data/split_manifest.json records hashes and disjoint original row IDs. Existing splits are included.

Every model fits imputation, category discovery, scaling and classifier only on training rows. Four one-hot categorical features produce 54 outputs and four numeric features remain numeric (58 total). No validation refit or test-driven tuning occurred. The saved final test is reused, not repeated for report assembly.
