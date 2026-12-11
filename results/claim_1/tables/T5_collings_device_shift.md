# T5 Collings paired-device shift (SUPPORTING)

- Source: results/tables/phase9_collings_model.csv (scripts/phase9_collings.py, commit 80f07db)

| device | quantity | estimate | ci_method | label |
|---|---|---|---|---|
| Panasonic LX5 (source) | AUROC (model-free, lower EI = paler) | 0.819 [0.725, 0.901] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| Panasonic LX5 (source) | calibration intercept a (joint), LX5 model | -0.000 [-0.000, 0.000] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| Panasonic LX5 (source) | calibration slope b, LX5 model | 1.000 [1.000, 1.000] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| Panasonic LX5 (source) | calibration-in-the-large, LX5 model | -0.000 [-0.000, 0.000] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| Panasonic LX5 (source) | ICI, LX5 model | 0.050 [0.025, 0.133] | bootstrap percentile, LX5 model refitted per resample | EXPLORATORY |
| iPhone 5S (transferred) | AUROC (model-free, lower EI = paler) | 0.817 [0.722, 0.894] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| iPhone 5S (transferred) | calibration intercept a (joint), LX5 model | 1.713 [1.031, 2.660] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| iPhone 5S (transferred) | calibration slope b, LX5 model | 0.459 [0.284, 0.713] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| iPhone 5S (transferred) | calibration-in-the-large, LX5 model | 3.907 [2.393, 6.728] | bootstrap percentile, LX5 model refitted per resample | PRE-SPECIFIED |
| iPhone 5S (transferred) | ICI, LX5 model | 0.320 [0.250, 0.391] | bootstrap percentile, LX5 model refitted per resample | EXPLORATORY |
| lx5 | sens at lx5 Youden (apparent) (EI < 17.95) | 0.684 [0.525, 0.809] | Wilson | PRE-SPECIFIED |
| lx5 | spec at lx5 Youden (apparent) (EI < 17.95) | 0.839 [0.722, 0.913] | Wilson | PRE-SPECIFIED |
| iph | sens at lx5 Youden, transferred (EI < 17.95) | 0.132 [0.058, 0.273] | Wilson | PRE-SPECIFIED |
| iph | spec at lx5 Youden, transferred (EI < 17.95) | 1.000 [0.936, 1.000] | Wilson | PRE-SPECIFIED |
| iph | sens at iph own Youden (descriptive, apparent) (EI < 30.36) | 0.816 [0.666, 0.908] | Wilson | EXPLORATORY |
| iph | spec at iph own Youden (descriptive, apparent) (EI < 30.36) | 0.696 [0.567, 0.801] | Wilson | EXPLORATORY |
| both | device-mean ratio iPhone / LX5 | 1.636 [1.573, 1.703] | bootstrap percentile | PRE-SPECIFIED |
| both | mean EI LX5 | 18.793 [18.033, 19.536] | bootstrap percentile | PRE-SPECIFIED |
| both | mean EI iPhone | 30.737 [28.938, 32.578] | bootstrap percentile | PRE-SPECIFIED |
| both | ICC(A,1) | 0.205 [0.156, 0.257] | bootstrap percentile | PRE-SPECIFIED |
| both | ICC(C,1) | 0.524 [0.440, 0.600] | bootstrap percentile | PRE-SPECIFIED |
| both | Spearman rho | 0.749 [0.646, 0.824] | bootstrap percentile | PRE-SPECIFIED |
