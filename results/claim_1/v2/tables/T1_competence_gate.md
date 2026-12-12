# T1 Competence gate per source model (registration §2)

| source_model | gate_auroc | gate_ci_low | gate_ci_high | gate_passed | gate_rule | source_note |
|---|---|---|---|---|---|---|
| A-primary: Eyes-Defy (combined mask, Hb<12.5) | 0.889 | 0.843 | 0.928 | True | home AUROC lower 95% CI >= 0.65 | scripts/phase12_claim1_v2.py verdict @ 063cf2c; numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, pandas 3.1.2 |
| A-secondary: Girija eye (class Hb<12.5) | 0.754 | 0.718 | 0.788 | True | home AUROC lower 95% CI >= 0.65 | scripts/phase12_claim1_v2.py verdict @ 063cf2c; numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, pandas 3.1.2 |
| B: Collings LX5 EI (10-fold CV) | 0.811 | 0.712 | 0.896 | True | home AUROC lower 95% CI >= 0.65 | scripts/phase12_claim1_v2.py verdict @ 063cf2c; numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, pandas 3.1.2 |
| C: Eyes-Defy pooled Phase 4 model (20 seeds; median) | 0.788 | 0.725 |  | 20/20 seeds | home AUROC lower 95% CI >= 0.65 | scripts/phase12_claim1_v2.py verdict @ 063cf2c; numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, pandas 3.1.2 |
| D: India -> Italy pilot (Phase 11c, not re-run) | 0.505 | 0.373 | 0.634 | False | home AUROC lower 95% CI >= 0.65 | scripts/phase12_claim1_v2.py verdict @ 063cf2c; numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, pandas 3.1.2 |
