"""Checks on the value model. Run: python -m pytest tests"""
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model.value_model import yearly_value, for_accounts


def test_admin_time_by_hand():
    v = yearly_value(100, 300, 0, 0, 0, "likely")
    assert round(float(v["Admin time saved"]), 2) == round(1200 * 7 / 60 * 32, 2)
    assert float(v["Fewer no-shows"]) == 0 and float(v["Online booking"]) == 0


def test_features_only_count_when_on():
    off = yearly_value(100, 300, 0, 0, 0)["Total"]
    on = yearly_value(100, 300, 1, 1, 1)["Total"]
    assert on > off


def test_cases_are_ordered():
    totals = [float(yearly_value(100, 300, 1, 1, 1, c)["Total"]) for c in ["low", "likely", "high"]]
    assert totals == sorted(totals)


def test_cautious_case_gives_online_booking_no_credit():
    assert float(yearly_value(100, 300, 0, 0, 1, "low")["Online booking"]) == 0


def test_roi_divides_by_price():
    df = pd.DataFrame([dict(jobs_per_month=100, avg_job_value=300, uses_reminders=1, uses_pay_links=1,
                            uses_online_booking=0, annual_price=1788)])
    out = for_accounts(df)
    assert abs(out.roi[0] - out.Total[0] / 1788) < 0.01
