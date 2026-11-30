"""Charts for the README, from results/."""
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_style as b

ROOT = Path(__file__).resolve().parents[1]
RES, IMG = ROOT / "results", ROOT / "images"
COLOR = b.PROJECT["customer-roi-model"]


def main():
    IMG.mkdir(exist_ok=True)
    r = pd.read_csv(RES / "renewal_by_roi.csv")
    fig, ax = b.chart(height=4.0, label_in=0.2, xaxis=True)
    b.titles(fig, "Customers who get back less than 3x what they pay renew far less often",
             "Renewal rate by yearly value as a multiple of the subscription price (likely case)")
    labels = [f"{band}\n{n:,} customers" for band, n in zip(r.roi_band, r.accounts)]
    b.vbar(ax, labels, list(r.renewal_rate), {0, 1}, lambda v: f"{v:.0%}", COLOR, ymax=1.0)
    b.credit(fig, "made-up Fieldnote data, 1,500 customers")
    b.note(ax, 0.5, 1.0, f"these {r.accounts.iloc[0] + r.accounts.iloc[1]:,} customers are {(r.accounts.iloc[0] + r.accounts.iloc[1]) / r.accounts.sum():.0%} of the base", ha="center")
    b.save(fig, IMG / "01_renewal_by_value.png")

    s = pd.read_csv(RES / "value_by_source.csv")
    subs = ["Every customer" if u == 1 else f"Turned on by {u:.0%} of customers" for u in s.share_of_accounts_using]
    fig, ax = b.chart(height=3.9, label_in=2.6)
    b.titles(fig, "Reminders and pay links add a third of all value",
             "Share of all customer value by source (likely case). About half of customers never turn them on")
    names = {"Fewer no-shows": "Fewer no-shows (text reminders)", "Faster payment": "Faster payment (pay links)"}
    b.hbar(ax, [names.get(x, x) for x in s.source], list(s.share_of_value), {1, 2}, lambda v: f"{v:.0%}", COLOR, sublabels=subs)
    b.credit(fig, "made-up Fieldnote data, 1,500 customers")
    b.save(fig, IMG / "02_value_by_source.png")


if __name__ == "__main__":
    main()
