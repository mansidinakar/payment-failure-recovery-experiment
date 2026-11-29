"""Step 6: guardrails (did we break anything?), multiple-comparison fix, final call."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import primary_result
from deep_dive import segment_results

# From docs/analysis_plan.md: the most the treatment may raise each rate (points)
MARGINS = {"support_ticket": 1.5, "email_unsubscribe": 1.0}


def guardrail_result(df, metric, margin_pp, alpha=0.05):
    """One-sided check: is the upper bound of the INCREASE below the margin?"""
    t = df.loc[df["arm"] == "treatment", metric]
    c = df.loc[df["arm"] == "control", metric]
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c))
    upper = diff + norm.ppf(1 - alpha) * se          # one-sided 95% upper bound
    return {
        "metric": metric,
        "control_pct": c.mean() * 100, "treatment_pct": t.mean() * 100,
        "diff_pp": diff * 100, "upper_pp": upper * 100,
        "margin_pp": margin_pp, "passes": bool(upper * 100 < margin_pp),
    }


def adjust_segments(seg):
    """Holm correction across the segment p-values."""
    out = seg.copy()
    out["p_holm"] = multipletests(out["p_raw"], method="holm")[1]
    out["p_bonferroni"] = multipletests(out["p_raw"], method="bonferroni")[1]
    out["significant_after_holm"] = out["p_holm"] < 0.05
    return out


def decision(primary, guardrails):
    if primary["ci_low"] <= 0:
        return "DO NOT SHIP: primary interval includes 0"
    failed = [g["metric"] for g in guardrails if not g["passes"]]
    if failed:
        return "DO NOT SHIP: guardrail breached (" + ", ".join(failed) + ")"
    return "SHIP: primary interval above 0 and all guardrails pass"


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "data" / "processed" / "experiment.csv"
    df = pd.read_csv(path)

    print("A. Guardrails (treatment minus control, one-sided 95% upper bound)")
    gs = [guardrail_result(df, m, mg) for m, mg in MARGINS.items()]
    for g in gs:
        print(f"   {g['metric']}: {g['control_pct']:.2f}% -> {g['treatment_pct']:.2f}% "
              f"(diff {g['diff_pp']:+.2f} pts, upper bound {g['upper_pp']:+.2f}, "
              f"margin {g['margin_pp']:.1f}) {'PASS' if g['passes'] else 'FAIL'}")

    print("\nB. Segment p-values after multiple-comparison correction")
    adj = adjust_segments(segment_results(df))
    show = adj[["decline_type", "diff_pp", "p_raw", "p_holm", "p_bonferroni",
                "significant_after_holm"]].round(4)
    print(show.to_string(index=False))

    print("\nC. Decision")
    print("   " + decision(primary_result(df), gs))