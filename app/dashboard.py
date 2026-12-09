"""Interactive dashboard for the Olist e-commerce analysis.

Run:  streamlit run app/dashboard.py
Needs data/olist.db (build it with python src/load_data.py).
"""

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "olist.db"
SQL_DIR = ROOT / "sql"

BLUE = "#2b6cb0"
RED = "#c53030"

st.set_page_config(page_title="Olist E-Commerce Dashboard", layout="wide")


def connect():
    # Open the database read-only
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


@st.cache_data
def run_sql_file(name):
    """Run one of the analysis queries in sql/ and return the result."""
    with connect() as conn:
        return pd.read_sql_query((SQL_DIR / f"{name}.sql").read_text(), conn)


@st.cache_data
def kpis(start_month, end_month):
    """Headline numbers for delivered orders purchased between two months (inclusive)."""
    query = """
        WITH order_totals AS (
            SELECT o.order_id,
                   SUM(oi.price + oi.freight_value) AS order_value,
                   MAX(CASE WHEN date(o.order_delivered_customer_date)
                                 > date(o.order_estimated_delivery_date) THEN 1 ELSE 0 END) AS is_late,
                   MAX(o.order_delivered_customer_date IS NOT NULL) AS has_delivery_date
            FROM orders AS o
            JOIN order_items AS oi ON oi.order_id = o.order_id
            WHERE o.order_status = 'delivered'
              AND strftime('%Y-%m', o.order_purchase_timestamp) BETWEEN :start AND :end
            GROUP BY o.order_id
        ),
        order_review AS (
            SELECT order_id, AVG(review_score) AS score
            FROM order_reviews
            GROUP BY order_id
        )
        SELECT
            COUNT(*)                                       AS orders,
            SUM(t.order_value)                             AS revenue,
            SUM(t.order_value) / COUNT(*)                  AS avg_order_value,
            100.0 * SUM(CASE WHEN t.has_delivery_date THEN t.is_late END)
                  / SUM(t.has_delivery_date)               AS late_pct,
            AVG(r.score)                                   AS avg_review
        FROM order_totals AS t
        LEFT JOIN order_review AS r ON r.order_id = t.order_id
    """
    with connect() as conn:
        return pd.read_sql_query(query, conn, params={"start": start_month, "end": end_month}).iloc[0]


if not DB_PATH.exists():
    st.error("data/olist.db not found. Run `python src/load_data.py` first (see README).")
    st.stop()

monthly = run_sql_file("01_monthly_revenue")
categories = run_sql_file("02_top_categories")
rfm = run_sql_file("04_rfm_segments")
states = run_sql_file("05_delivery_by_state")
review = run_sql_file("06_delay_vs_review")

# ---------- Header and filter ----------
st.title("Olist E-Commerce Dashboard")
st.caption(
    "Brazilian marketplace, delivered orders. Revenue = item price + freight, in Brazilian reais (BRL). "
    "Data: Olist, CC BY-NC-SA 4.0."
)

months = monthly["month"].tolist()
start_month, end_month = st.select_slider(
    "Purchase month range", options=months, value=(months[0], months[-1])
)

# ---------- KPI row ----------
k = kpis(start_month, end_month)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Delivered orders", f"{int(k['orders']):,}")
c2.metric("Revenue", f"BRL {k['revenue'] / 1e6:,.2f}M")
c3.metric("Avg order value", f"BRL {k['avg_order_value']:,.2f}")
c4.metric("Delivered late", f"{k['late_pct']:.1f}%")
c5.metric("Avg review score", f"{k['avg_review']:.2f} / 5")

# ---------- Monthly revenue ----------
in_range = monthly[(monthly["month"] >= start_month) & (monthly["month"] <= end_month)]
fig = px.line(in_range, x="month", y="revenue", markers=True,
              labels={"month": "Month", "revenue": "Revenue (BRL)"},
              hover_data={"orders": True, "revenue_growth_pct": True})
fig.update_traces(line_color=BLUE)
fig.update_layout(title="Monthly revenue", height=360, margin={"t": 50, "b": 10})
st.plotly_chart(fig, width="stretch")

st.caption("The charts below use all delivered orders, not the month filter above.")

# ---------- Key finding: delay vs review ----------
left, right = st.columns(2)

review_plot = review.assign(bucket=review["delivery_bucket"].str.split(". ", n=1).str[1])
review_plot["status"] = ["On time", "On time", "Late", "Late", "Late", "Late"]
fig = px.bar(review_plot, x="bucket", y="avg_review_score", color="status",
             color_discrete_map={"On time": BLUE, "Late": RED}, text="avg_review_score",
             labels={"bucket": "Delivery vs. estimated date", "avg_review_score": "Avg review score"},
             hover_data={"orders": True, "low_score_pct": True, "status": False})
fig.update_layout(title="Late delivery drives bad reviews", yaxis_range=[0, 5], height=400,
                  showlegend=False, margin={"t": 50})
left.plotly_chart(fig, width="stretch")

# ---------- Late delivery by state ----------
overall_late = states.loc[states["state"] == "ALL", "late_pct"].iloc[0]
min_orders = right.slider("Minimum orders per state", 0, 2000, 300, step=50)
state_plot = states[(states["state"] != "ALL") & (states["orders"] >= min_orders)].sort_values("late_pct")
state_plot = state_plot.assign(above=state_plot["late_pct"] > overall_late)
fig = px.bar(state_plot, x="state", y="late_pct", color="above",
             color_discrete_map={True: RED, False: BLUE},
             labels={"state": "State", "late_pct": "Late orders (%)"},
             hover_data={"orders": True, "avg_delivery_days": True, "above": False})
fig.add_hline(y=overall_late, line_dash="dash", annotation_text=f"All Brazil {overall_late}%")
fig.update_layout(title="Late deliveries by state", height=330, showlegend=False, margin={"t": 50})
right.plotly_chart(fig, width="stretch")

# ---------- Categories and RFM ----------
left, right = st.columns(2)

fig = px.bar(categories.sort_values("revenue"), x="revenue", y="category", orientation="h",
             text="share_pct", labels={"revenue": "Revenue (BRL)", "category": ""},
             hover_data={"orders": True, "avg_item_price": True})
fig.update_traces(marker_color=BLUE, texttemplate="%{text}%")
fig.update_layout(title="Top 10 categories by revenue", height=420, margin={"t": 50})
left.plotly_chart(fig, width="stretch")

right.subheader("RFM customer segments")
right.dataframe(
    rfm.rename(columns={
        "segment": "Segment", "customers": "Customers", "customers_pct": "% customers",
        "avg_recency_days": "Avg days since last order", "avg_orders": "Avg orders",
        "avg_spent": "Avg spent (BRL)", "revenue_pct": "% revenue",
    }),
    hide_index=True, width="stretch",
)
right.caption("Recency and spend are scored 1-5 with NTILE(5); 97% of customers ordered once.")
