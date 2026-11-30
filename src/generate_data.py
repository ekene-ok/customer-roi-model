"""1,500 made-up Fieldnote customers: plan, size, usage, which features they use, and whether they renewed.

Fieldnote is a fictional scheduling and invoicing app for trades businesses (plumbers, electricians, HVAC).
Planted facts the analysis has to find:
  - Customers who get more value renew more: renewal depends on the likely-case ROI the customer receives
  - Text reminders and pay links carry most of the value, but many customers never turn them on
  - A group of small customers on the larger plan pays more than they get back
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model.value_model import for_accounts

SEED = 2026
N = 1_500
OUT = Path(__file__).resolve().parents[1] / "data"
PLANS = {"Solo": 588, "Team": 1_788, "Business": 4_188}   # yearly prices


def main():
    rng = np.random.default_rng(SEED)
    trade = rng.choice(["Plumbing", "Electrical", "HVAC", "Cleaning", "Landscaping"], N, p=[0.24, 0.2, 0.2, 0.2, 0.16])
    techs = np.clip(np.round(rng.lognormal(1.1, 0.75, N)), 1, 40).astype(int)
    plan = np.where(techs <= 2, "Solo", np.where(techs <= 8, "Team", "Business"))
    # Some small teams were sold the bigger plan
    oversold = (plan == "Team") & (techs <= 4) & (rng.random(N) < 0.35)
    plan = np.where(oversold, "Business", plan)
    job_value = {"Plumbing": 340, "Electrical": 380, "HVAC": 460, "Cleaning": 160, "Landscaping": 220}
    df = pd.DataFrame({
        "account_id": np.arange(1001, 1001 + N),
        "trade": trade,
        "technicians": techs,
        "plan": plan,
        "annual_price": pd.Series(plan).map(PLANS).to_numpy(),
        "jobs_per_month": np.round(techs * rng.gamma(6, 4.2, N)).astype(int).clip(4),
        "avg_job_value": np.round(pd.Series(trade).map(job_value).to_numpy() * rng.uniform(0.75, 1.3, N)),
        "uses_reminders": (rng.random(N) < 0.48).astype(int),
        "uses_pay_links": (rng.random(N) < 0.55).astype(int),
        "uses_online_booking": (rng.random(N) < 0.22).astype(int),
        "months_as_customer": rng.integers(13, 48, N),
    })
    roi = for_accounts(df, "likely")["roi"]
    logit = -0.2 + 0.85 * np.log(roi.clip(lower=0.2)) + 0.012 * df["months_as_customer"]
    df["renewed"] = (rng.random(N) < 1 / (1 + np.exp(-logit))).astype(int)
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / "accounts.csv", index=False)
    print(f"{N:,} accounts, renewal rate {df.renewed.mean():.1%}, median likely ROI {roi.median():.1f}x")


if __name__ == "__main__":
    main()
