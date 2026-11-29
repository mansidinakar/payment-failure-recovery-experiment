"""Step 2: every assumption in one place, with where it came from.

SOURCED  = anchored to a published benchmark (see README for links)
ASSUMED  = my own modelling choice; changing it changes the results
"""

# --- Customers ---------------------------------------------------------
N_CUSTOMERS = 9000          # ASSUMED: ~9 weeks x 1,000 first-time failures (Step 1)
TREATMENT_SHARE = 0.5       # ASSUMED: 50/50 split
START_DATE = "2026-01-05"   # ASSUMED: first Monday of the test
N_DAYS = 63                 # ASSUMED: 9 weeks

# --- Why did the payment fail? ----------------------------------------
# insufficient_funds: SOURCED (42.3% of declines in Churnkey's 6M-payment dataset)
# the other three shares are ASSUMED and sum to the remaining 57.7%
DECLINE_MIX = {
    "insufficient_funds": 0.42,
    "generic_decline":    0.30,   # e.g. "do not honor"
    "needs_new_card":     0.18,   # expired / lost / stolen
    "technical":          0.10,   # issuer outage, timeout
}

# --- 30-day recovery rate under the CONTROL flow -----------------------
# ASSUMED, chosen so the overall control rate lands near 45%
CONTROL_RECOVERY = {
    "insufficient_funds": 0.57,
    "generic_decline":    0.45,
    "needs_new_card":     0.12,
    "technical":          0.50,
}

# --- TRUE effect of the treatment flow (absolute, percentage points) ---
# ASSUMED. The experiment can only "find" what we build in here.
TREATMENT_LIFT = {
    "insufficient_funds": 0.04,   # payday-timed retries
    "generic_decline":    0.01,
    "needs_new_card":     0.07,   # immediate one-click "update card" link
    "technical":          0.00,
}

# --- A pre-experiment covariate (used for CUPED in Step 5) -------------
PRIOR_LATE_MEAN = 1.2          # ASSUMED: avg late payments in prior 12 months
PRIOR_LATE_EFFECT = -0.03      # ASSUMED: each extra late payment lowers recovery by 3pp

# --- Guardrail baselines ----------------------------------------------
TICKET_RATE_CONTROL = 0.040      # ASSUMED
TICKET_RATE_TREATMENT = 0.044    # ASSUMED: more emails -> slightly more tickets
UNSUB_RATE_CONTROL = 0.010       # ASSUMED
UNSUB_RATE_TREATMENT = 0.012     # ASSUMED