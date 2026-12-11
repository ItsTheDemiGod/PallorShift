# Reproduction check (STEP 0.3), India → Italy pilot

- Source: scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706

| set | quantity | logged_phase4 | regenerated | abs_diff | tolerance | pass | source |
|---|---|---|---|---|---|---|---|
| India_source_out_of_fold | auroc | 0.505 | 0.505 | 0.000 | 0.005 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| India_source_out_of_fold | calibration_intercept | -0.000 | -0.000 | 0.000 | 0.020 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| India_source_out_of_fold | calibration_slope | 1.000 | 1.000 | 0.000 | 0.020 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| Italy_pooled_target_PRIMARY | auroc | 0.204 | 0.204 | 0.000 | 0.005 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| Italy_pooled_target_PRIMARY | calibration_intercept | 19.638 | 19.638 | 0.000 | 0.020 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| Italy_pooled_target_PRIMARY | calibration_slope | -22.645 | -22.645 | 0.000 | 0.020 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| Italy_1_31_target_SENSITIVITY | auroc | 0.262 | 0.262 | 0.000 | 0.005 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| Italy_1_31_target_SENSITIVITY | calibration_intercept | 12.555 | 12.555 | 0.000 | 0.020 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
| Italy_1_31_target_SENSITIVITY | calibration_slope | -12.878 | -12.878 | 0.000 | 0.020 | True | scripts/phase11c_claim1.py transfer; logged: results/tables/phase4p_pilot_metrics.csv @ 167e706 |
