# Analysis plan (written before the formal analysis)

**Question:** Does a decline-aware recovery flow recover more failed subscription
payments within 30 days than a fixed retry schedule?

**Unit:** customer, randomised at first failed invoice, 50/50.
**Primary metric:** share of customers whose invoice is paid within 30 days.
**Test:** two-sided two-proportion z-test, alpha 0.05; report the absolute
difference with a 95% confidence interval.
**Planned size:** 4,336 per arm to detect +3 points at 80% power (baseline 45%).

**Guardrails (treatment must not be meaningfully worse):**
- Support tickets: upper bound of the increase must stay under +1.5 points
- Email unsubscribes: upper bound of the increase must stay under +1.0 point

**Secondary:** recovery by decline type; variance-reduced estimate (CUPED).

**Decision rule:** ship if the lower end of the primary confidence interval is
above 0 and no guardrail is breached. Otherwise do not ship.

**Note:** Raw recovery rates by arm were printed during data generation (Step 2)
before this plan was finalised. The plan was fixed before any formal test.