"""Step 1: how many failed-payment customers do we need in each arm?"""
import math

import pandas as pd
from scipy.stats import norm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize


def n_per_arm_formula(p0, mde, alpha=0.05, power=0.80):
    """Classic two-proportion sample size (unpooled variance), by hand."""
    p1 = p0 + mde
    z_alpha = norm.ppf(1 - alpha / 2)   # two-sided test
    z_beta = norm.ppf(power)
    variance = p0 * (1 - p0) + p1 * (1 - p1)
    return math.ceil((z_alpha + z_beta) ** 2 * variance / mde**2)


def n_per_arm_statsmodels(p0, mde, alpha=0.05, power=0.80):
    """Same question, answered by a library (arcsine effect size)."""
    effect = proportion_effectsize(p0 + mde, p0)
    n = NormalIndPower().solve_power(effect, alpha=alpha, power=power, ratio=1.0)
    return math.ceil(n)


def weeks_needed(n_per_arm, failures_per_week):
    """Weeks to enrol both arms, rounded up, never less than 4 (one full pay cycle)."""
    return max(4, math.ceil(2 * n_per_arm / failures_per_week))


if __name__ == "__main__":
    P0 = 0.45             # assumed baseline 30-day recovery rate
    WEEKLY = 1000         # assumed first-time failed invoices per week

    print(f"Baseline recovery {P0:.0%}, alpha 0.05 two-sided, power 80%\n")
    rows = []
    for mde in (0.02, 0.03, 0.05):
        by_hand = n_per_arm_formula(P0, mde)
        lib = n_per_arm_statsmodels(P0, mde)
        rows.append({
            "MDE (abs, pp)": f"+{mde * 100:.0f}",
            "n/arm (formula)": by_hand,
            "n/arm (statsmodels)": lib,
            "total n": 2 * by_hand,
            "weeks @1,000/wk": weeks_needed(by_hand, WEEKLY),
        })
    print(pd.DataFrame(rows).to_string(index=False))