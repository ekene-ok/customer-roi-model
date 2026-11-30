# Customer ROI Model: What Is Our Product Worth to Each Customer, and Does It Keep Them?

**In one line:** the typical customer gets back about 4 times what they pay, and customers who get back less than 3 times are the ones who leave.

**[Try the live app](https://customer-roi-model.streamlit.app/)**: enter how a customer uses the product and get their yearly value, what would raise it, and a summary to send them.

Customer success teams are asked to "show the value" at renewal, but few can put a dollar figure on it. For Fieldnote, a fictional scheduling app for trades like plumbers, I turned each customer's usage into yearly savings, in a cautious, likely and optimistic case. Then I checked 1,500 made-up customers: does value predict who renews?

## What I found

- **The typical customer gets about $5,200 a year, 4.2 times their price.** Even in the cautious case it's 1.6 times
- **Value predicts renewal.** Customers who get back under 3 times their price renew 45% to 70% of the time, against 85% to 93% above that
- **Two features carry a third of all value, yet about half of customers never turn them on:** text reminders (fewer no-shows) and pay links on invoices (faster payment)
- **Some small teams are on a plan that's too big.** 138 of them get back only 1.5 times their price, and 64% renew (80% overall)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/01_renewal_by_value_dark.png">
  <img alt="Customers who get back less than 3x what they pay renew far less often" src="images/01_renewal_by_value.png">
</picture>

**How to read it:** customers are grouped by value as a multiple of their price. The green bars are the groups most at risk.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/02_value_by_source_dark.png">
  <img alt="Reminders and pay links add a third of all value" src="images/02_value_by_source.png">
</picture>

## What I'd do

1. Before each renewal, have customer success show the customer their own value figure, using the cautious case if finance will review it
2. Help the 403 customers under 3 times switch on reminders and pay links. Their typical value rises from 2 to 3 times their price, keeping about 43 more customers a year
3. Offer the small teams on the top plan a move to the plan that fits them

## Why it matters

The feature push alone could keep about $85,000 a year in subscriptions. The bigger win: renewal talks built on each customer's own numbers.

## Words used here

- **ROI (return on investment):** the yearly value a customer gets, divided by what they pay
- **Renewal:** a customer choosing to pay for another year

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

## The value model

[model/value_model.py](model/value_model.py) computes four sources of yearly value from usage the product can see. Every assumption, with its low, likely and high value and the reason for it, is in [model/assumptions.yaml](model/assumptions.yaml).

| Source | Formula | Counts when |
|---|---|---|
| Admin time saved | jobs x minutes saved per job x hourly cost | Always |
| Fewer no-shows | jobs x no-show rate x share avoided x job value x margin | Text reminders are on |
| Faster payment | invoiced revenue x (days faster / 365 x cost of cash + bad debt avoided) | Pay links are on |
| Online booking | jobs x extra share booked online x job value x margin | Online booking is on (zero in the cautious case) |

ROI = total yearly value / yearly subscription price. The cautious case uses the low end of every assumption, the kind of figure a sceptical finance reviewer would accept.

## Results

| Case | Typical yearly value | Typical ROI | Customers under 1x |
|---|---|---|---|
| Cautious | $2,000 | 1.6x | 25.3% |
| Likely | $5,160 | 4.2x | 3.1% |
| Optimistic | $10,070 | 8.0x | 0.8% |

Renewal by likely-case ROI ([results/renewal_by_roi.csv](results/renewal_by_roi.csv)): under 1x, 44.7% (47 customers); 1x to 3x, 69.6% (437); 3x to 10x, 85.0% (868); 10x or more, 92.6% (148).

**The feature play** ([results/feature_play.csv](results/feature_play.csv)): 403 customers under 3x are missing text reminders, pay links or both (83% of all customers under 3x). Turning both on raises their typical ROI from 1.95x to 3.14x and moves 55% of them above 3x. Applying the observed renewal rate for each ROI band, expected renewal rises from 66.8% to 77.3%, about 43 more renewals and $84,900 in kept subscriptions a year.

**Plan fit** ([results/oversold.csv](results/oversold.csv)): 138 customers with four or fewer technicians are on the Business plan; their typical ROI is 1.5x and 63.8% renewed, against 80.0% for all customers.

## What would change the answer

- **The made-up data was built so that value drives renewal.** With real data, the link would need testing, for example by comparing renewal before and after a feature is switched on
- **Admin time is 55% of the value and the hardest to verify.** Customer interviews or a short time study would firm it up
- **Band renewal rates are averages.** The feature play estimate assumes a customer who moves to a higher band renews like the customers already there

## Run it

```bash
pip install -r requirements.txt
python src/generate_data.py     # data/accounts.csv
python src/run_analysis.py      # results/
python src/make_charts.py       # images/
python -m pytest tests          # value model checks
streamlit run app.py            # the calculator
```

## What's in the repo

| Path | What it is |
|---|---|
| [model/](model/) | The value model and its assumptions |
| [app.py](app.py) | The customer value calculator |
| [src/generate_data.py](src/generate_data.py) | 1,500 made-up customers with usage, features and renewal |
| [sql/](sql/) | DuckDB queries for the case summary, renewal by ROI and ROI by plan |
| [src/run_analysis.py](src/run_analysis.py) | Values every customer and sizes the feature play |
| [tests/](tests/) | Checks on the value formulas |

## Tools

Python (pandas, numpy, PyYAML), DuckDB SQL, matplotlib, Streamlit and Altair, pytest. Fieldnote is fictional and all data is made up.

</details>
