"""Step 4: the primary analysis, exactly as written in docs/analysis_plan.md."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.proportion import proportions_ztest

sys.path.insert(0, str(Path(__file__).resolve().parent))


def primary_result(df, metric="recovered_30d", alpha=0.05):
    """Two-proportion z-test plus a confidence interval for the difference."""
    t = df.loc[df["arm"] == "treatment", metric]
    c = df.loc[df["arm"] == "control", metric]
    n_t, n_c = len(t), len(c)
    p_t, p_c = t.mean(), c.mean()
    diff = p_t - p_c

    # Test: pooled variance, because the null says both arms share one rate
    p_pool = (t.sum() + c.sum()) / (n_t + n_c)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / n_t + 1 / n_c))
    z = diff / se_pool
    p_value = 2 * (1 - norm.cdf(abs(z)))

    # Confidence interval: unpooled variance, because we are estimating the gap
    se = np.sqrt(p_t * (1 - p_t) / n_t + p_c * (1 - p_c) / n_c)
    z_crit = norm.ppf(1 - alpha / 2)

    # Cohen's h: effect size for a difference between two proportions
    h = 2 * np.arcsin(np.sqrt(p_t)) - 2 * np.arcsin(np.sqrt(p_c))

    return {
        "n_control": n_c, "n_treatment": n_t,
        "rate_control": p_c, "rate_treatment": p_t,
        "diff": diff, "ci_low": diff - z_crit * se, "ci_high": diff + z_crit * se,
        "z": z, "p_value": p_value,
        "relative_lift": diff / p_c, "cohens_h": h,
    }


def statsmodels_check(df, metric="recovered_30d"):
    """Same test via the library, to confirm the hand calculation."""
    t = df.loc[df["arm"] == "treatment", metric]
    c = df.loc[df["arm"] == "control", metric]
    z, p = proportions_ztest([t.sum(), c.sum()], [len(t), len(c)])
    return z, p


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "data" / "processed" / "experiment.csv"
    df = pd.read_csv(path)
    r = primary_result(df)

    print("PRIMARY METRIC: recovered within 30 days\n")
    print(f"Control   {r['rate_control']:.2%}  (n = {r['n_control']:,})")
    print(f"Treatment {r['rate_treatment']:.2%}  (n = {r['n_treatment']:,})")
    print(f"\nDifference: {r['diff'] * 100:+.2f} points "
          f"(95% CI {r['ci_low'] * 100:+.2f} to {r['ci_high'] * 100:+.2f})")
    print(f"Relative lift: {r['relative_lift']:+.1%}")
    print(f"z = {r['z']:.2f}, p = {r['p_value']:.4f}, Cohen's h = {r['cohens_h']:.3f}")
    print(f"About {r['diff'] * 1000:.0f} extra recoveries per 1,000 failed payments")

    z2, p2 = statsmodels_check(df)
    print(f"\nLibrary cross-check: z = {z2:.2f}, p = {p2:.4f}")
    verdict = "above" if r["ci_low"] > 0 else "NOT above"
    print(f"Decision rule part 1: lower end of CI is {verdict} 0")