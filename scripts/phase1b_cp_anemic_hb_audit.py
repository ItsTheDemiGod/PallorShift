"""Phase 1b: CP-AnemiC haemoglobin and label audit, full cohort vs deduplicated subset. AGGREGATE OUTPUTS ONLY.

DATASET DROPPED: this is the permanent record of why (docs/phase_reports/phase1_cp_anemic_closeout.md). No modelling.
Inputs: data/processed/cp_anemic_{participants,image_properties}.csv from scripts/phase1_cp_anemic_audit.py.
Deduplicated subset = IDs whose decoded pixels are shared with no other ID.
Outputs: results/tables/phase1b_cp_anemic_*.csv, results/figures/phase1b_cp_anemic_hb_hist.{svg,pdf},
logs/phase1b_hb_audit_summary.json. Strata with fewer than MIN_CELL participants have their statistics suppressed.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pallorshift import config
from pallorshift.data.hb_audit import describe_hb, granularity, near_threshold
from pallorshift.utils.figures import save_figure

THRESHOLD, MARGIN, MIN_CELL = 11.0, 0.5, 10
PUBLISHED = {"anaemic": 424, "non_anaemic": 286}


def age_band(a):
    return "6-23" if a <= 23 else "24-41" if a <= 41 else "42-59" if a <= 59 else "60 (out of range)"


def strata(df, cohort):
    rows = []
    for keys, g in [(("all", "all"), df)] + [(("sex=" + k, "all"), g) for k, g in df.groupby("sex")] + \
            [(("all", "age=" + k), g) for k, g in df.groupby("age_band")] + \
            [(("sex=" + s, "age=" + a), g) for (s, a), g in df.groupby(["sex", "age_band"])]:
        r = {"cohort": cohort, "sex": keys[0], "age_band": keys[1], "n": len(g)}
        if len(g) >= MIN_CELL:
            d = describe_hb(g["hb_g_dl"])
            r.update({k: round(v, 2) for k, v in d.items() if k != "n"})
            r["prevalence_hb_lt_11"] = round(float((g["hb_g_dl"] < THRESHOLD).mean()), 3)
        else:
            r["mean"] = f"suppressed (n<{MIN_CELL})"
        rows.append(r)
    return rows


def main():
    parts = pd.read_csv(config.DATA_PROCESSED / "cp_anemic_participants.csv")
    props = pd.read_csv(config.DATA_PROCESSED / "cp_anemic_image_properties.csv")
    assert parts["participant_id"].is_unique and len(parts) == len(props)
    df = parts.merge(props[["participant_id", "sha256", "pixel_sha256", "width", "height", "file_bytes",
                            "frac_transparent"]], on="participant_id", validate="one_to_one")
    df["hb_g_dl"] = pd.to_numeric(df["hb_g_dl"], errors="raise")
    df["age_band"] = df["age_months"].map(age_band)
    shared = df["pixel_sha256"].map(df["pixel_sha256"].value_counts()) > 1
    cohorts = {"full": df, "dedup_unique_image": df[~shared]}

    summary, rows, strat = {}, [], []
    for name, c in cohorts.items():
        n_an = int((c["hb_g_dl"] < THRESHOLD).sum())
        s = {"n": len(c), "n_anaemic": n_an, "n_non_anaemic": len(c) - n_an,
             "prevalence": n_an / len(c), "n_male": int((c["sex"] == "Male").sum()),
             "n_female": int((c["sex"] == "Female").sum()), "age_mean": float(c["age_months"].mean()),
             "n_age_60": int((c["age_months"] == 60).sum()),
             "label_agrees_remark": int((c["anaemic_derived"] == c["anaemic_remark"]).sum()),
             "label_agrees_folder": int((c["anaemic_derived"] == c["anaemic_folder"]).sum()),
             "n_hospitals": int(c["hospital"].nunique()),
             "hb": describe_hb(c["hb_g_dl"]), "near_threshold": near_threshold(c["hb_g_dl"], THRESHOLD, MARGIN),
             "granularity": granularity(c["hb_g_dl"]),
             "severity": c["severity_derived"].value_counts().to_dict()}
        summary[name] = s
        strat += strata(c, name)
        flat = {k: v for k, v in s.items() if not isinstance(v, dict)}
        flat.update({f"hb_{k}": v for k, v in s["hb"].items() if k != "n"})
        flat.update({f"near_threshold_{k}": v for k, v in s["near_threshold"].items()})
        flat.update({f"granularity_{k}": v for k, v in s["granularity"].items() if k != "tenths_digit_counts"})
        flat.update({f"severity_{k}": v for k, v in s["severity"].items()})
        rows.append(pd.Series(flat, name=name))
    f, d = summary["full"], summary["dedup_unique_image"]
    summary["published"] = PUBLISHED
    summary["dedup_shift"] = {
        "ids_removed": f["n"] - d["n"],
        "anaemic_retained": f"{d['n_anaemic']}/{f['n_anaemic']}",
        "non_anaemic_retained": f"{d['n_non_anaemic']}/{f['n_non_anaemic']}",
        "prevalence_full": f["prevalence"], "prevalence_dedup": d["prevalence"],
        "prevalence_change_pp": 100 * (d["prevalence"] - f["prevalence"]),
    }
    summary["shared_pixel_groups"] = int(df.loc[shared, "pixel_sha256"].nunique())

    T = config.TABLES
    pd.DataFrame(rows).T.to_csv(T / "phase1b_cp_anemic_dataset_summary.csv", index_label="metric")
    pd.DataFrame(strat).to_csv(T / "phase1b_cp_anemic_hb_by_sex_ageband.csv", index=False)
    pd.DataFrame({name: summary[name]["granularity"]["tenths_digit_counts"] for name in cohorts}) \
        .rename_axis("tenths_digit").to_csv(T / "phase1b_cp_anemic_hb_tenths_digit.csv")
    # duplicate-group size distribution: file-level and pixel-level
    out = []
    for key in ("sha256", "pixel_sha256"):
        sizes = df[key].value_counts()
        dist = sizes[sizes > 1].value_counts().sort_index()
        out += [{"hash": key, "group_size": int(k), "n_groups": int(v), "n_ids": int(k * v)} for k, v in dist.items()]
        out.append({"hash": key, "group_size": "distinct images", "n_groups": int(len(sizes)), "n_ids": len(df)})
    pd.DataFrame(out).to_csv(T / "phase1b_cp_anemic_duplicate_group_sizes.csv", index=False)
    q = [0, 0.05, 0.25, 0.5, 0.75, 0.95, 1]
    ip = pd.DataFrame({"width_px": df["width"].quantile(q), "height_px": df["height"].quantile(q),
                       "megapixels": (df["width"] * df["height"] / 1e6).quantile(q).round(4),
                       "file_bytes": df["file_bytes"].quantile(q), "frac_transparent": df["frac_transparent"].quantile(q).round(4)})
    ip.index = [f"q{int(x * 100):02d}" for x in q]
    ip.loc["mean"] = [df["width"].mean(), df["height"].mean(), (df["width"] * df["height"] / 1e6).mean(),
                      df["file_bytes"].mean(), df["frac_transparent"].mean()]
    ip.loc["n_distinct_resolutions"] = [df.groupby(["width", "height"]).ngroups] + [np.nan] * 4
    ip.round(4).to_csv(T / "phase1b_cp_anemic_image_property_summary.csv", index_label="statistic")

    bins = np.arange(3.0, 15.6, 0.25)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for a, (name, c) in zip(ax, cohorts.items()):
        a.hist(c["hb_g_dl"], bins=bins, color="#4c72b0", edgecolor="white", linewidth=0.4)
        a.axvline(THRESHOLD, color="#c44e52", lw=1, ls="--")
        a.axvspan(THRESHOLD - MARGIN, THRESHOLD + MARGIN, color="#c44e52", alpha=0.08)
        a.set(title=f"{name} (n={len(c)})", xlabel="Hb (g/dL)")
        a.spines[["top", "right"]].set_visible(False)
    ax[0].set_ylabel("participants")
    fig.tight_layout()
    save_figure(fig, "phase1b_cp_anemic_hb_hist", contains_imagery=False)
    plt.close(fig)

    text = json.dumps(summary, indent=1, default=str)
    (config.LOGS / "phase1b_hb_audit_summary.json").write_text(text, encoding="utf-8")
    print(text)
    print(pd.DataFrame(strat).to_string())


if __name__ == "__main__":
    main()
