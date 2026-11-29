"""Step 3: is the experiment data trustworthy BEFORE we look at any results?"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import params as P

BINARY_COLS = ["recovered_30d", "churned_30d", "support_ticket", "email_unsubscribe"]


def integrity_problems(df):
    """Return a list of plain-English problems (empty list = clean)."""
    problems = []
    if df["customer_id"].duplicated().any():
        problems.append("duplicate customer_id values")
    if df.isna().any().any():
        problems.append("missing values")
    for col in BINARY_COLS:
        if not df[col].isin([0, 1]).all():
            problems.append(f"{col} has values other than 0/1")
    start = pd.Timestamp(P.START_DATE)
    end = start + pd.Timedelta(days=P.N_DAYS - 1)
    dates = pd.to_datetime(df["failure_date"])
    if dates.min() < start or dates.max() > end:
        problems.append("failure_date outside the planned test window")
    if set(df["arm"].unique()) != {"control", "treatment"}:
        problems.append("unexpected arm labels")
    return problems


def srm_check(df, expected_treatment_share=P.TREATMENT_SHARE):
    """Sample ratio mismatch: is the split different from what we planned?"""
    n_t = int((df["arm"] == "treatment").sum())
    n_c = int((df["arm"] == "control").sum())
    n = n_t + n_c
    expected = [n * (1 - expected_treatment_share), n * expected_treatment_share]
    chi2, p = stats.chisquare([n_c, n_t], f_exp=expected)
    return {"n_control": n_c, "n_treatment": n_t, "chi2": chi2, "p_value": p}


def balance_numeric(df, col):
    """Standardised mean difference and t-test for a pre-experiment number."""
    t = df.loc[df["arm"] == "treatment", col]
    c = df.loc[df["arm"] == "control", col]
    pooled_sd = np.sqrt((t.var(ddof=1) + c.var(ddof=1)) / 2)
    smd = (t.mean() - c.mean()) / pooled_sd
    p = stats.ttest_ind(t, c, equal_var=False).pvalue
    return {"mean_control": c.mean(), "mean_treatment": t.mean(), "smd": smd, "p_value": p}


def balance_categorical(df, col):
    """Chi-square test: is the mix of `col` the same in both arms?"""
    table = pd.crosstab(df[col], df["arm"])
    chi2, p, _, _ = stats.chi2_contingency(table)
    return {"chi2": chi2, "p_value": p}


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "data" / "processed" / "experiment.csv"
    df = pd.read_csv(path)

    print("1. Integrity")
    problems = integrity_problems(df)
    print("   clean" if not problems else "   PROBLEMS: " + "; ".join(problems))

    print("\n2. Sample ratio mismatch (planned 50/50)")
    s = srm_check(df)
    print(f"   control {s['n_control']}, treatment {s['n_treatment']}, "
          f"chi2 {s['chi2']:.2f}, p = {s['p_value']:.3f}")
    print("   FLAG" if s["p_value"] < 0.001 else "   OK (p above 0.001)")

    print("\n3. Balance on things known BEFORE the test")
    b = balance_numeric(df, "prior_late_payments")
    print(f"   prior_late_payments: control {b['mean_control']:.3f}, "
          f"treatment {b['mean_treatment']:.3f}, SMD {b['smd']:.3f}, p = {b['p_value']:.3f}")
    d = balance_categorical(df, "decline_type")
    print(f"   decline_type mix: chi2 {d['chi2']:.2f}, p = {d['p_value']:.3f}")
    df["week"] = (pd.to_datetime(df["failure_date"]) - pd.Timestamp(P.START_DATE)).dt.days // 7
    w = balance_categorical(df, "week")
    print(f"   enrolment week mix: chi2 {w['chi2']:.2f}, p = {w['p_value']:.3f}")