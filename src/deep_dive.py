"""Step 5: a sharper estimate (CUPED) and who the treatment helps (segments)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import primary_result


def cuped_result(df, metric="recovered_30d", covariate="prior_late_payments", alpha=0.05):
    """Remove the part of the outcome that the pre-test covariate already explains."""
    y = df[metric].astype(float)
    x = df[covariate].astype(float)
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    y_adj = y - theta * (x - x.mean())

    t = y_adj[df["arm"] == "treatment"]
    c = y_adj[df["arm"] == "control"]
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c))
    z = norm.ppf(1 - alpha / 2)
    return {
        "theta": theta,
        "corr": np.corrcoef(y, x)[0, 1],
        "diff": diff, "ci_low": diff - z * se, "ci_high": diff + z * se,
        "se": se,
        "variance_reduction": 1 - y_adj.var(ddof=1) / y.var(ddof=1),
    }


def regression_check(df, metric="recovered_30d", covariate="prior_late_payments"):
    """Same adjustment done as a regression, to confirm CUPED."""
    d = df.assign(treated=(df["arm"] == "treatment").astype(int))
    return smf.ols(f"{metric} ~ treated + {covariate}", data=d).fit().params["treated"]


def segment_results(df, by="decline_type"):
    """Primary analysis repeated inside each segment."""
    rows = []
    for name, part in df.groupby(by):
        r = primary_result(part)
        rows.append({
            by: name, "n": len(part),
            "control": r["rate_control"], "treatment": r["rate_treatment"],
            "diff_pp": r["diff"] * 100,
            "ci_low_pp": r["ci_low"] * 100, "ci_high_pp": r["ci_high"] * 100,
            "p_raw": r["p_value"],
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "data" / "processed" / "experiment.csv"
    df = pd.read_csv(path)

    plain = primary_result(df)
    plain_se = (plain["ci_high"] - plain["ci_low"]) / (2 * 1.959964)
    cu = cuped_result(df)

    print("A. Plain vs CUPED-adjusted estimate")
    print(f"   plain: {plain['diff'] * 100:+.2f} pts "
          f"(95% CI {plain['ci_low'] * 100:+.2f} to {plain['ci_high'] * 100:+.2f})")
    print(f"   CUPED: {cu['diff'] * 100:+.2f} pts "
          f"(95% CI {cu['ci_low'] * 100:+.2f} to {cu['ci_high'] * 100:+.2f})")
    print(f"   correlation of covariate with outcome: {cu['corr']:.3f}")
    print(f"   variance reduction: {cu['variance_reduction']:.1%}")
    print(f"   standard error: {plain_se * 100:.3f} -> {cu['se'] * 100:.3f} pts")
    print(f"   regression cross-check: {regression_check(df) * 100:+.2f} pts")

    print("\nB. Effect by decline type (unadjusted p-values)")
    seg = segment_results(df)
    out = seg.assign(
        control=(seg["control"] * 100).round(1),
        treatment=(seg["treatment"] * 100).round(1),
        diff_pp=seg["diff_pp"].round(2),
        ci_low_pp=seg["ci_low_pp"].round(2),
        ci_high_pp=seg["ci_high_pp"].round(2),
        p_raw=seg["p_raw"].round(4),
    )
    print(out.to_string(index=False))