# T3 Intercept decomposition and ICI reduction

- Source: scripts/phase11c_claim1.py transfer @ 98d7c45; input data/processed/phase4p_features_eyes_defy.csv

| direction | target | component | condition | quantity | value | ci_method | label |
|---|---|---|---|---|---|---|---|
| India_to_Italy | pooled | prior |  | predicted_intercept_shift | -2.383 [-3.019, -1.747] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | prior |  | observed_intercept_shift | -2.208 [-2.876, -1.540] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | prior |  | unexplained_intercept_remainder | 0.175 [-0.747, 1.098] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | covariate |  | calibration_slope | -22.645 [-36.224, -9.066] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | residual |  | ici_after_linear_recalibration | 0.055 | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | residual |  | E50_after_linear_recalibration | 0.042 | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | residual |  | E90_after_linear_recalibration | 0.130 | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | waterfall |  | ici_as_deployed | 0.534 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | waterfall |  | ici_after_prior_correction | 0.147 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | waterfall |  | ici_after_linear_recalibration | 0.055 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | waterfall |  | residual_null_floor | 0.076 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | waterfall |  | prior_part | 0.387 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | waterfall |  | linear_part | 0.092 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | pooled | residual |  | residual_null_p | 0.220 | parametric bootstrap, 200 replicates | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | prior |  | predicted_intercept_shift | -0.182 [-1.057, 0.693] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | prior |  | observed_intercept_shift | -0.267 [-1.167, 0.633] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | prior |  | unexplained_intercept_remainder | -0.085 [-1.341, 1.170] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | covariate |  | calibration_slope | -12.878 [-31.686, 5.930] | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | residual |  | ici_after_linear_recalibration | 0.137 | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | residual |  | E50_after_linear_recalibration | 0.135 | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | residual |  | E90_after_linear_recalibration | 0.234 | Wald (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | waterfall |  | ici_as_deployed | 0.177 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | waterfall |  | ici_after_prior_correction | 0.193 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | waterfall |  | ici_after_linear_recalibration | 0.137 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | waterfall |  | residual_null_floor | 0.217 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | waterfall |  | prior_part | -0.017 | point (attribute_shift) | PRE-SPECIFIED |
| India_to_Italy | Italy_1_31 | waterfall |  | linear_part | 0.056 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | prior |  | predicted_intercept_shift | 2.383 [1.747, 3.019] | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | prior |  | observed_intercept_shift | 3.805 [2.813, 4.798] | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | prior |  | unexplained_intercept_remainder | 1.422 [0.243, 2.601] | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | covariate |  | calibration_slope | 0.327 [0.151, 0.503] | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | residual |  | ici_after_linear_recalibration | 0.045 | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | residual |  | E50_after_linear_recalibration | 0.045 | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | residual |  | E90_after_linear_recalibration | 0.082 | Wald (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | waterfall |  | ici_as_deployed | 0.545 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | waterfall |  | ici_after_prior_correction | 0.334 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | waterfall |  | ici_after_linear_recalibration | 0.045 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | waterfall |  | residual_null_floor | 0.089 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | waterfall |  | prior_part | 0.211 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | waterfall |  | linear_part | 0.289 | point (attribute_shift) | PRE-SPECIFIED |
| Italy_to_India | pooled | residual |  | residual_null_p | 0.530 | parametric bootstrap, 200 replicates | PRE-SPECIFIED |
| India_to_Italy | pooled | ici_bootstrap | B | ici | 0.534 [0.474, 0.601] | participant bootstrap percentile | PRE-SPECIFIED |
| India_to_Italy | pooled | ici_bootstrap | C | ici | 0.147 [0.090, 0.240] | participant bootstrap percentile | PRE-SPECIFIED |
| India_to_Italy | pooled | ici_bootstrap | D | ici | 0.059 [0.033, 0.164] | participant bootstrap percentile | EXPLORATORY |
| India_to_Italy | pooled | ici_bootstrap | Lin | ici | 0.055 [0.019, 0.156] | participant bootstrap percentile | PRE-SPECIFIED |
| India_to_Italy | pooled | ici_bootstrap | contrast | ici_reduction_B_to_C | 0.387 [0.262, 0.499] | participant bootstrap percentile | EXPLORATORY |
| India_to_Italy | pooled | ici_bootstrap | contrast | ici_reduction_B_to_C_fraction | 0.724 [0.529, 0.843] | participant bootstrap percentile | EXPLORATORY |
| Italy_to_India | pooled | ici_bootstrap | B | ici | 0.545 [0.453, 0.636] | participant bootstrap percentile | PRE-SPECIFIED |
| Italy_to_India | pooled | ici_bootstrap | C | ici | 0.334 [0.254, 0.422] | participant bootstrap percentile | PRE-SPECIFIED |
| Italy_to_India | pooled | ici_bootstrap | D | ici | 0.034 [0.028, 0.143] | participant bootstrap percentile | EXPLORATORY |
| Italy_to_India | pooled | ici_bootstrap | Lin | ici | 0.045 [0.021, 0.137] | participant bootstrap percentile | PRE-SPECIFIED |
| Italy_to_India | pooled | ici_bootstrap | contrast | ici_reduction_B_to_C | 0.211 [0.139, 0.289] | participant bootstrap percentile | EXPLORATORY |
| Italy_to_India | pooled | ici_bootstrap | contrast | ici_reduction_B_to_C_fraction | 0.387 [0.271, 0.509] | participant bootstrap percentile | EXPLORATORY |
