"""Step 7a: write small, clean CSVs for the Tableau dashboard."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import params as P
from analyze import primary_result
from deep_dive import segment_results
from guardrails import MARGINS, adjust_segments, decision, guardrail_result
from power import n_per_arm_formula, weeks_needed


def arm_summary(df):
    rows = []
    for arm, part in df.groupby("arm"):
        n, p = len(part), part["recovered_30d"].mean()
        half = 1.959964 * np.sqrt(p * (1 - p) / n)
        rows.append({"arm": arm, "n": n, "recovery_rate": p,
                     "ci_low": p - half, "ci_high": p + half})
    return pd.DataFrame(rows)


def headline(df):
    r = primary_result(df)
    gs = [guardrail_result(df, m, mg) for m, mg in MARGINS.items()]
    return pd.DataFrame([{
        "diff_pp": r["diff"] * 100, "ci_low_pp": r["ci_low"] * 100,
        "ci_high_pp": r["ci_high"] * 100, "p_value": r["p_value"],
        "relative_lift_pct": r["relative_lift"] * 100,
        "extra_recoveries_per_1000": r["diff"] * 1000,
        "decision": decision(r, gs),
    }])


def weekly(df):
    d = df.copy()
    d["week"] = (pd.to_datetime(d["failure_date"]) - pd.Timestamp(P.START_DATE)).dt.days // 7 + 1
    out = (d.groupby(["week", "arm"])["recovered_30d"]
             .agg(n="size", recovery_rate="mean").reset_index())
    return out


def power_sensitivity():
    rows = []
    for base in (0.35, 0.45, 0.55):
        for mde in (0.02, 0.03, 0.04, 0.05):
            n = n_per_arm_formula(base, mde)
            rows.append({"baseline": base, "mde_pp": mde * 100,
                         "n_per_arm": n, "weeks_at_1000_per_week": weeks_needed(n, 1000)})
    return pd.DataFrame(rows)


def export_all(df, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    gs = pd.DataFrame([guardrail_result(df, m, mg) for m, mg in MARGINS.items()])
    tables = {
        "arm_summary": arm_summary(df),
        "headline": headline(df),
        "segments": adjust_segments(segment_results(df)),
        "guardrails": gs,
        "weekly": weekly(df),
        "power_sensitivity": power_sensitivity(),
    }
    for name, t in tables.items():
        t.to_csv(out_dir / f"{name}.csv", index=False)
    return tables


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    df = pd.read_csv(root / "data" / "processed" / "experiment.csv")
    tables = export_all(df, root / "data" / "processed" / "tableau")
    for name, t in tables.items():
        print(f"{name}.csv: {len(t)} rows, {len(t.columns)} columns")
    print("\nweekly.csv (first 4 rows):")
    print(tables["weekly"].head(4).round(4).to_string(index=False))