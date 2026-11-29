"""Step 2: simulate customers whose first invoice just failed, and randomise them."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import params as P


def simulate(n=P.N_CUSTOMERS, seed=42):
    rng = np.random.default_rng(seed)

    types = list(P.DECLINE_MIX)
    decline_type = rng.choice(types, size=n, p=list(P.DECLINE_MIX.values()))
    arm = np.where(rng.random(n) < P.TREATMENT_SHARE, "treatment", "control")
    is_treat = (arm == "treatment").astype(float)

    start = pd.Timestamp(P.START_DATE)
    failure_date = start + pd.to_timedelta(rng.integers(0, P.N_DAYS, size=n), unit="D")

    prior_late = rng.poisson(P.PRIOR_LATE_MEAN, size=n)

    base = np.array([P.CONTROL_RECOVERY[t] for t in decline_type])
    lift = np.array([P.TREATMENT_LIFT[t] for t in decline_type])
    p = base + P.PRIOR_LATE_EFFECT * (prior_late - P.PRIOR_LATE_MEAN) + lift * is_treat
    p = np.clip(p, 0.01, 0.99)
    recovered = rng.random(n) < p

    ticket_p = np.where(is_treat == 1, P.TICKET_RATE_TREATMENT, P.TICKET_RATE_CONTROL)
    unsub_p = np.where(is_treat == 1, P.UNSUB_RATE_TREATMENT, P.UNSUB_RATE_CONTROL)

    return pd.DataFrame({
        "customer_id": np.arange(1, n + 1),
        "arm": arm,
        "failure_date": failure_date,
        "decline_type": decline_type,
        "prior_late_payments": prior_late,
        "recovered_30d": recovered.astype(int),
        "churned_30d": (~recovered).astype(int),   # unrecovered -> subscription ends
        "support_ticket": (rng.random(n) < ticket_p).astype(int),
        "email_unsubscribe": (rng.random(n) < unsub_p).astype(int),
    })


if __name__ == "__main__":
    df = simulate()
    out = Path(__file__).resolve().parents[1] / "data" / "processed" / "experiment.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)

    print(f"Saved {len(df):,} customers to {out.name}\n")
    print("Customers per arm:")
    print(df["arm"].value_counts().to_string(), "\n")
    print("Decline mix (share of customers):")
    print(df["decline_type"].value_counts(normalize=True).round(3).to_string(), "\n")
    print("30-day recovery rate by arm:")
    print(df.groupby("arm")["recovered_30d"].mean().round(4).to_string())