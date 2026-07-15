"""
PesaFlow Retention Intelligence Dashboard
A Streamlit analytics app for the Chief Growth Officer: where should we
focus retention spend to reduce churn and grow transaction volume?
"""
import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from datetime import datetime

st.set_page_config(page_title="PesaFlow Retention Intelligence", layout="wide", page_icon="📊")

# ---------- Load data ----------
@st.cache_data
def load_data():
    customers = pd.read_csv("customers.csv", parse_dates=["signup_date", "last_active_date"])
    transactions = pd.read_csv("transactions.csv", parse_dates=["txn_date"])
    return customers, transactions

customers, transactions = load_data()

# ---------- Header ----------
st.title("📊 PesaFlow Retention Intelligence Dashboard")
st.caption("Prepared for the Chief Growth Officer — Q2 2026 Retention Strategy Review")

st.markdown(
    "**The decision on the table:** PesaFlow has a fixed retention budget for Q3. "
    "This dashboard identifies which customer segments, regions, and channels are "
    "losing customers fastest — and what early warning signs precede churn — so "
    "spend can be targeted where it will save the most revenue."
)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
region_filter = st.sidebar.multiselect("Region", sorted(customers["region"].unique()), default=list(customers["region"].unique()))
segment_filter = st.sidebar.multiselect("Segment", sorted(customers["segment"].unique()), default=list(customers["segment"].unique()))

cust_f = customers[customers["region"].isin(region_filter) & customers["segment"].isin(segment_filter)]
txn_f = transactions[transactions["region"].isin(region_filter) & transactions["segment"].isin(segment_filter)]

# ---------- KPI row ----------
total_customers = len(cust_f)
churn_rate = cust_f["churned"].mean() if total_customers else 0
total_volume = txn_f["amount_ngn"].sum()
avg_txn = txn_f["amount_ngn"].mean() if len(txn_f) else 0
at_risk = cust_f[(cust_f["churned"] == 0) & (cust_f["days_since_last_active"] > 45)].shape[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Customers in view", f"{total_customers:,}")
k2.metric("Churn rate", f"{churn_rate:.1%}")
k3.metric("Total transaction volume", f"₦{total_volume/1e6:,.1f}M")
k4.metric("At-risk (active but inactive 45+ days)", f"{at_risk:,}")

st.divider()

# ---------- Row 1: Churn by segment & region ----------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Churn rate by customer segment")
    seg_churn = cust_f.groupby("segment")["churned"].mean().reset_index().sort_values("churned", ascending=False)
    chart = alt.Chart(seg_churn).mark_bar(color="#e74c3c").encode(
        x=alt.X("churned:Q", axis=alt.Axis(format="%"), title="Churn rate"),
        y=alt.Y("segment:N", sort="-x", title=None),
        tooltip=[alt.Tooltip("segment:N"), alt.Tooltip("churned:Q", format=".1%")]
    ).properties(height=280)
    st.altair_chart(chart, use_container_width=True)
    st.caption("Rural Agent Customers and Students churn well above the base rate — signals a mobile-first retention nudge may be missing rural/student touchpoints.")

with c2:
    st.subheader("Churn rate by region")
    reg_churn = cust_f.groupby("region")["churned"].mean().reset_index().sort_values("churned", ascending=False)
    chart = alt.Chart(reg_churn).mark_bar(color="#2980b9").encode(
        x=alt.X("churned:Q", axis=alt.Axis(format="%"), title="Churn rate"),
        y=alt.Y("region:N", sort="-x", title=None),
        tooltip=[alt.Tooltip("region:N"), alt.Tooltip("churned:Q", format=".1%")]
    ).properties(height=280)
    st.altair_chart(chart, use_container_width=True)

st.divider()

# ---------- Row 2: Transaction trend over time ----------
st.subheader("Monthly transaction volume trend")
txn_f["month"] = txn_f["txn_date"].dt.to_period("M").dt.to_timestamp()
monthly = txn_f.groupby("month").agg(volume=("amount_ngn", "sum"), txns=("amount_ngn", "count")).reset_index()
line = alt.Chart(monthly).mark_line(point=True, color="#27ae60").encode(
    x=alt.X("month:T", title="Month"),
    y=alt.Y("volume:Q", title="Transaction volume (₦)"),
    tooltip=[alt.Tooltip("month:T", format="%b %Y"), alt.Tooltip("volume:Q", format=",.0f"), alt.Tooltip("txns:Q")]
).properties(height=300)
st.altair_chart(line, use_container_width=True)

st.divider()

# ---------- Row 3: Channel breakdown & early warning signal ----------
c3, c4 = st.columns(2)

with c3:
    st.subheader("Churn rate by signup channel")
    chan_churn = cust_f.groupby("signup_channel")["churned"].mean().reset_index().sort_values("churned", ascending=False)
    chart = alt.Chart(chan_churn).mark_bar(color="#8e44ad").encode(
        x=alt.X("signup_channel:N", title=None, sort="-y"),
        y=alt.Y("churned:Q", axis=alt.Axis(format="%"), title="Churn rate"),
        tooltip=[alt.Tooltip("signup_channel:N"), alt.Tooltip("churned:Q", format=".1%")]
    ).properties(height=280)
    st.altair_chart(chart, use_container_width=True)
    st.caption("Agent-Assisted signups churn most — these customers may never fully self-serve on the app, leaving them without habit-forming touchpoints.")

with c4:
    st.subheader("Days since last activity (active customers)")
    active_cust = cust_f[cust_f["churned"] == 0]
    hist = alt.Chart(active_cust).mark_bar(color="#f39c12").encode(
        x=alt.X("days_since_last_active:Q", bin=alt.Bin(maxbins=20), title="Days since last transaction"),
        y=alt.Y("count():Q", title="Customers"),
        tooltip=[alt.Tooltip("count():Q")]
    ).properties(height=280)
    st.altair_chart(hist, use_container_width=True)
    st.caption("Customers crossing ~45 days of inactivity are the highest-value retention-outreach target — early enough to still win back.")

st.divider()

# ---------- At-risk customer table ----------
st.subheader("🎯 Priority retention list: active customers going quiet")
priority = cust_f[(cust_f["churned"] == 0) & (cust_f["days_since_last_active"] > 30)].copy()
priority = priority.sort_values("days_since_last_active", ascending=False)
priority_display = priority[["customer_id", "region", "segment", "signup_channel", "days_since_last_active"]].head(25)
st.dataframe(priority_display, use_container_width=True, hide_index=True)

st.markdown(
    "**Recommendation:** Prioritize retention spend on Rural Agent Customers and Students, "
    "particularly those onboarded via Agent-Assisted and USSD channels, once they cross the "
    "45-day inactivity mark — this is the segment/channel combination with the highest churn "
    "and the largest addressable at-risk population."
)

st.divider()
st.caption("PesaFlow is a fictional company created for academic purposes (Quantic MSBA — Communicating with Data). All data is synthetic.")
