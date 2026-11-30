"""Value and ROI for every account in three cases, how value relates to renewal, and what turning on the
two features that pay back most would be worth. Writes results/*.csv."""
from pathlib import Path
import sys
import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model.value_model import for_accounts, SOURCES, CASES

RES = ROOT / "results"


def sql(con, name):
    return con.execute((ROOT / "sql" / name).read_text()).df()


def main():
    RES.mkdir(exist_ok=True)
    acc = pd.read_csv(ROOT / "data" / "accounts.csv")
    for case in CASES:
        v = for_accounts(acc, case)
        acc[f"value_{case}"], acc[f"roi_{case}"] = v["Total"], v["roi"]
    likely = for_accounts(acc, "likely")
    for s in SOURCES:
        acc[s] = likely[s]
    acc.to_csv(RES / "account_values.csv", index=False)

    con = duckdb.connect()
    con.register("accounts", acc)
    summary = sql(con, "01_summary_by_case.sql")
    bands = sql(con, "02_renewal_by_roi.sql")
    plans = sql(con, "03_roi_by_plan.sql")
    sources = pd.DataFrame({"source": SOURCES, "share_of_value": [round(acc[s].sum() / likely["Total"].sum(), 3) for s in SOURCES],
                            "share_of_accounts_using": [1.0, acc.uses_reminders.mean(), acc.uses_pay_links.mean(),
                                                        acc.uses_online_booking.mean()]}).round(3)
    for name, d in [("summary_by_case", summary), ("renewal_by_roi", bands), ("roi_by_plan", plans), ("value_by_source", sources)]:
        d.to_csv(RES / f"{name}.csv", index=False)

    # The play: turn on text reminders and pay links for accounts under 3x that don't use them
    target = (acc["roi_likely"] < 3) & ((acc.uses_reminders == 0) | (acc.uses_pay_links == 0))
    after = acc.copy()
    after.loc[target, ["uses_reminders", "uses_pay_links"]] = 1
    new_roi = for_accounts(after, "likely")["roi"]
    rate = dict(zip(bands["roi_band"], bands["renewal_rate"]))
    to_band = lambda r: pd.cut(r, [-1, 1, 3, 10, 1e9], labels=list(rate)).astype(str)
    before_rate = to_band(acc.loc[target, "roi_likely"]).map(rate)
    after_rate = to_band(new_roi[target]).map(rate)
    play = pd.DataFrame([{
        "accounts_targeted": int(target.sum()),
        "share_of_under_3x_targeted": round(target.sum() / (acc["roi_likely"] < 3).sum(), 3),
        "median_roi_before": round(acc.loc[target, "roi_likely"].median(), 2),
        "median_roi_after": round(new_roi[target].median(), 2),
        "share_reaching_3x": round((new_roi[target] >= 3).mean(), 3),
        "expected_renewal_before": round(before_rate.mean(), 3),
        "expected_renewal_after": round(after_rate.mean(), 3),
        "extra_renewals_per_year": round((after_rate - before_rate).sum(), 1),
        "retained_revenue_per_year": round(((after_rate - before_rate) * acc.loc[target, "annual_price"]).sum(), -2),
    }])
    play.to_csv(RES / "feature_play.csv", index=False)

    # Oversold accounts: small teams on the Business plan
    small_business = acc[(acc.plan == "Business") & (acc.technicians <= 4)]
    pd.DataFrame([{"accounts": len(small_business), "median_roi": small_business.roi_likely.median(),
                   "renewal_rate": round(small_business.renewed.mean(), 3),
                   "renewal_rate_all": round(acc.renewed.mean(), 3)}]).to_csv(RES / "oversold.csv", index=False)
    for f in ["summary_by_case", "renewal_by_roi", "roi_by_plan", "value_by_source", "feature_play", "oversold"]:
        print(f"\n{f}\n" + pd.read_csv(RES / f"{f}.csv").to_string(index=False))


if __name__ == "__main__":
    main()
