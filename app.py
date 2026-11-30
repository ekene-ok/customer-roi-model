"""Customer value calculator: what Fieldnote is worth to one customer, and what would raise it.

Run locally:  streamlit run app.py
"""
from pathlib import Path
import sys
import pandas as pd
import altair as alt
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from model.value_model import yearly_value, SOURCES, A
import brand_style as b

st.set_page_config(page_title="What is Fieldnote worth to this customer?", page_icon="🧰", layout="centered",
                   initial_sidebar_state="collapsed")
HL, GREY, GHOST, INK, MUTED, RULE = b.PROJECT["customer-roi-model"], "#c9c6bf", "#e6e4df", "#1f2a26", "#5e6763", "#e3e6e4"
FONTS = "'Figtree', Helvetica, Arial, sans-serif"
VFONT = "Figtree, Helvetica, Arial, sans-serif"
PLANS = {"Solo ($588 a year)": 588, "Team ($1,788 a year)": 1788, "Business ($4,188 a year)": 4188}
FEATURES = {"Text reminders": "uses_reminders", "Pay links on invoices": "uses_pay_links", "Online booking": "uses_online_booking"}
FEATURE_SOURCE = {"Text reminders": "Fewer no-shows", "Pay links on invoices": "Faster payment", "Online booking": "Online booking"}
CASES = {"Cautious": "low", "Likely": "likely", "Optimistic": "high"}
PRESETS = {
    "Solo plumber": dict(jobs=55, job_value=320, plan="Solo ($588 a year)", features=["Pay links on invoices"]),
    "5-person HVAC team": dict(jobs=150, job_value=420, plan="Team ($1,788 a year)", features=["Text reminders"]),
    "3-person cleaning crew on Business": dict(jobs=120, job_value=160, plan="Business ($4,188 a year)", features=[]),
}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap');
html, body, .stApp, .stMarkdown p, h1, h2, h3, label, button p, input {{ font-family: {FONTS}; }}
header[data-testid="stHeader"], [data-testid="stToolbar"], footer {{ display: none; }}
.block-container {{ padding-top: 2.5rem; max-width: 820px; }}
h1 {{ font-weight: 700; letter-spacing: -0.02em; font-size: 2.35rem; line-height: 1.1; color: {INK}; }}
h2 {{ font-weight: 600; font-size: 1.35rem; color: {INK}; margin-top: 2rem; }}
p, li {{ color: {INK}; font-size: 1.02rem; line-height: 1.55; }}
.sub {{ color: {MUTED}; font-size: 1.1rem; margin-top: -0.6rem; max-width: 62ch; }}
.verdict {{ border-left: 4px solid {HL}; padding: 0.4rem 0 0.4rem 1.1rem; margin: 1.6rem 0 1.2rem; }}
.verdict .big {{ font-size: 1.6rem; font-weight: 600; line-height: 1.25; color: {INK}; }}
.verdict .why {{ color: {MUTED}; margin-top: 0.4rem; }}
.figs {{ display: flex; gap: 2.5rem; flex-wrap: wrap; margin: 0.4rem 0 1rem; }}
.fig .n {{ font-size: 1.7rem; font-weight: 600; color: {INK}; font-variant-numeric: tabular-nums; }}
.fig .l {{ color: {MUTED}; font-size: 0.9rem; max-width: 22ch; line-height: 1.35; }}
.note {{ color: {MUTED}; font-size: 0.9rem; }}
.letter {{ background: #f4f6f5; border-radius: 6px; padding: 1rem 1.2rem; line-height: 1.6; color: {INK}; }}
.foot {{ border-top: 1px solid {RULE}; margin-top: 3rem; padding-top: 1rem; color: {MUTED}; font-size: 0.92rem; }}
.foot a {{ color: {INK}; }}
</style>""", unsafe_allow_html=True)

for k, v in PRESETS["5-person HVAC team"].items():
    st.session_state.setdefault(k, v)


def use_preset():
    p = PRESETS.get(st.session_state.preset)
    if p:
        for k, v in p.items():
            st.session_state[k] = v


st.title("What is Fieldnote worth to this customer?")
st.markdown("<p class='sub'>Enter how a customer uses Fieldnote to see what it's worth to them each year, how that "
            "compares with what they pay, and what would raise it. Built for customer success calls.</p>",
            unsafe_allow_html=True)

st.segmented_control("Start from an example", list(PRESETS), key="preset", default="5-person HVAC team",
                     on_change=use_preset)
c1, c2 = st.columns(2)
jobs = c1.number_input("Jobs per month", 1, 3000, key="jobs", step=5)
job_value = c2.number_input("Average job value ($)", 50, 5000, key="job_value", step=10)
plan = c1.selectbox("Plan", list(PLANS), key="plan")
case_label = c2.segmented_control("How cautious?", list(CASES), default="Likely",
                                  help="Cautious uses the low end of every assumption, the kind a finance reviewer would accept.") or "Likely"
features = st.pills("Features turned on", list(FEATURES), selection_mode="multi", key="features")
case, price = CASES[case_label], PLANS[plan]


def value(feats):
    return yearly_value(jobs, job_value, "Text reminders" in feats, "Pay links on invoices" in feats,
                        "Online booking" in feats, case)


now = {k: float(v) for k, v in value(features).items()}
roi = now["Total"] / price
missing = [f for f in FEATURES if f not in features]
gains = {f: float(value(features + [f])["Total"]) - now["Total"] for f in missing}
# Recommend the feature with the biggest gain even in the cautious case, so the advice survives a finance review
cautious_gain = {f: float(yearly_value(jobs, job_value, "Text reminders" in features + [f], "Pay links on invoices" in features + [f],
                                       "Online booking" in features + [f], "low")["Total"]) for f in missing}
best = max(cautious_gain, key=cautious_gain.get) if cautious_gain else None
payback_weeks = price / now["Total"] * 52 if now["Total"] > 0 else float("inf")

if roi >= 3:
    big = f"Fieldnote returns {roi:.1f} times what this customer pays."
    why = f"About ${now['Total']:,.0f} a year in value against ${price:,.0f} in fees. Customers above 3x renew 85% of the time or more."
elif roi >= 1:
    big = f"Worth it, but only {roi:.1f} times what they pay."
    why = "Customers between 1x and 3x renew about 70% of the time. " + (
        f"Turning on {best.lower()} would add about ${gains[best]:,.0f} a year." if best and gains[best] > 0 else
        "A smaller plan may suit them better.")
else:
    big = "This customer pays more than they get back."
    why = "Customers below 1x renew less than half the time. " + (
        f"Turning on {best.lower()} would add about ${gains[best]:,.0f} a year." if best and gains[best] > 0 else
        "Check whether a smaller plan fits.")
st.markdown(f"<div class='verdict'><div class='big'>{big}</div><div class='why'>{why}</div></div>", unsafe_allow_html=True)
st.markdown(f"""<div class='figs'>
<div class='fig'><div class='n'>${now['Total']:,.0f}</div><div class='l'>value to the customer each year</div></div>
<div class='fig'><div class='n'>{roi:.1f}x</div><div class='l'>times what they pay for Fieldnote</div></div>
<div class='fig'><div class='n'>{payback_weeks:.0f} weeks</div><div class='l'>to earn back a year of fees</div></div>
</div>""", unsafe_allow_html=True)

# Value by source: what they get now, plus faint bars for what switching on each missing feature would add
rows = [{"source": s, "value": now[s], "kind": "Now"} for s in SOURCES if now[s] > 0 or s == "Admin time saved"]
for f in missing:
    if gains[f] > 0:
        rows.append({"source": FEATURE_SOURCE[f], "value": gains[f], "kind": "If turned on"})
d = pd.DataFrame(rows)
d["label"] = d.apply(lambda r: ("+" if r.kind == "If turned on" else "") + f"${r.value:,.0f}", axis=1)
order = [s for s in SOURCES if s in set(d.source)]
st.markdown("<p style='font-weight:600;font-size:1.1rem;margin:1.2rem 0 0'>Where the value comes from</p>"
            "<p class='note'>Yearly value by source. Pale bars (+) show what each feature they haven't turned on would add.</p>",
            unsafe_allow_html=True)
bars = alt.Chart(d).mark_bar(height=24, cornerRadiusEnd=2).encode(
    y=alt.Y("source:N", sort=order, title=None, axis=alt.Axis(domain=False, ticks=False, labelFontSize=13,
                                                                labelColor=INK, labelPadding=8, labelFont=VFONT, labelLimit=200)),
    x=alt.X("value:Q", axis=None, scale=alt.Scale(domain=[0, max(d.value) * 1.55])),
    color=alt.Color("kind:N", scale=alt.Scale(domain=["Now", "If turned on"], range=[HL, GHOST]), legend=None),
    tooltip=[alt.Tooltip("source:N", title=""), alt.Tooltip("value:Q", title="Per year", format="$,.0f")])
txt = bars.mark_text(align="left", dx=6, fontSize=13, font=VFONT).encode(text="label:N", color=alt.value(INK))
st.altair_chart((bars + txt).properties(height=46 * len(order) + 10).configure_view(stroke=None), width="stretch")

# A summary the CS manager can paste into a follow-up email
lines = [f"Based on about {jobs:,} jobs a month at an average of ${job_value:,}, Fieldnote is worth around "
         f"${now['Total']:,.0f} a year to your business ({case_label.lower()} estimate), about {roi:.1f} times your plan.",
         f"Most of that comes from {max(SOURCES, key=lambda s: now[s]).lower()}."]
if best and gains[best] > 0:
    lines.append(f"Turning on {best.lower()} could add about ${gains[best]:,.0f} a year. Happy to set it up with you.")
st.header("Summary for the customer")
st.markdown(f"<div class='letter'>{' '.join(lines)}</div>", unsafe_allow_html=True)
st.markdown("<p class='note'>Copy this into a follow-up email. Use the cautious case when the customer's finance team will review it.</p>",
            unsafe_allow_html=True)

with st.expander(f"The assumptions behind the {case_label.lower()} case"):
    t = pd.DataFrame([{"Assumption": k.replace("_", " ").capitalize(), "Value": v[case], "Why": v["why"]} for k, v in A.items()])
    st.dataframe(t, hide_index=True, width="stretch")

st.markdown("""<div class='foot'>Made by Ekene Okafor. Read the <a href="https://github.com/ekene-ok/customer-roi-model">full analysis and code on GitHub</a>,
or <a href="https://linkedin.com/in/cnokafor">connect on LinkedIn</a>.<br>Fieldnote is a fictional company and every figure here is made up.</div>""",
            unsafe_allow_html=True)
