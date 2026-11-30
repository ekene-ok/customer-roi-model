"""What Fieldnote is worth to one customer per year, by source of value, in a low, likely or high case.

Four sources, each tied to something the product data can see:
  admin time      jobs scheduled x minutes saved per job x hourly cost
  fewer no-shows  jobs x baseline no-show rate x share avoided with reminders x average job value x margin
                  (only for customers who have text reminders turned on)
  faster payment  invoiced revenue x (days faster / 365) x cost of cash + invoiced revenue x bad debt avoided
                  (only for customers who send invoices with a pay link)
  online booking  jobs x extra share booked online x average job value x margin (only if online booking is on)
ROI = total yearly value / yearly subscription price.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

A = yaml.safe_load((Path(__file__).resolve().parent / "assumptions.yaml").read_text())
CASES = ["low", "likely", "high"]
SOURCES = ["Admin time saved", "Fewer no-shows", "Faster payment", "Online booking"]


def a(name, case):
    return A[name][case]


def yearly_value(jobs_per_month, avg_job_value, uses_reminders, uses_pay_links, uses_online_booking, case="likely"):
    """Works on single values or pandas Series. Returns a dict of yearly value by source."""
    jobs = np.asarray(jobs_per_month, float) * 12
    job_value = np.asarray(avg_job_value, float)
    invoiced = jobs * job_value
    out = {
        "Admin time saved": jobs * a("admin_minutes_saved_per_job", case) / 60 * a("admin_hourly_cost", case),
        "Fewer no-shows": np.asarray(uses_reminders, float) * jobs * a("baseline_no_show_rate", case)
        * a("no_show_reduction_with_reminders", case) * job_value * a("margin_on_recovered_job", case),
        "Faster payment": np.asarray(uses_pay_links, float) * invoiced
        * (a("days_faster_payment", case) / 365 * a("cost_of_cash_per_year", case) + a("bad_debt_reduction", case)),
        "Online booking": np.asarray(uses_online_booking, float) * jobs * a("online_booking_extra_jobs", case)
        * job_value * a("margin_on_recovered_job", case),
    }
    out["Total"] = sum(out[s] for s in SOURCES)
    return out


def for_accounts(df: pd.DataFrame, case="likely") -> pd.DataFrame:
    v = yearly_value(df["jobs_per_month"], df["avg_job_value"], df["uses_reminders"], df["uses_pay_links"],
                     df["uses_online_booking"], case)
    out = pd.DataFrame({k: np.round(val, 2) for k, val in v.items()}, index=df.index)
    out["roi"] = (out["Total"] / df["annual_price"]).round(2)
    return out
