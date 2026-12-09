"""Make the charts and key metrics from the SQL results in reports/*.csv.

Usage:  python analysis/olist_analysis.py   (after src/run_queries.py)
Writes: reports/figures/*.png and reports/key_metrics.csv
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

BLUE = "#2b6cb0"
RED = "#c53030"
GREY = "#a0aec0"

plt.rcParams.update({
    "figure.dpi": 120,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
})


def read(name):
    return pd.read_csv(REPORTS / f"{name}.csv")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight")
    plt.close(fig)
    print(f"saved reports/figures/{name}.png")


def monthly_revenue(df):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(df["month"], df["revenue"] / 1e6, marker="o", color=BLUE)
    ax.set_title("Monthly revenue, delivered orders (Jan 2017 - Aug 2018)")
    ax.set_ylabel("Revenue (million BRL)")
    ax.tick_params(axis="x", rotation=60)
    peak = df.loc[df["revenue"].idxmax()]
    ax.annotate(f"Black Friday month\n{peak['month']}",
                xy=(peak["month"], peak["revenue"] / 1e6),
                xytext=(-110, -10), textcoords="offset points",
                arrowprops={"arrowstyle": "->", "color": "black"})
    ax.grid(axis="y", alpha=0.3)
    save(fig, "01_monthly_revenue")


def top_categories(df):
    df = df.sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(df["category"].str.replace("_", " "), df["revenue"] / 1e6, color=BLUE)
    for y, (rev, share) in enumerate(zip(df["revenue"], df["share_pct"])):
        ax.text(rev / 1e6 + 0.01, y, f"{share}%", va="center", fontsize=9)
    ax.set_title("Top 10 categories by revenue (share of all revenue)")
    ax.set_xlabel("Revenue (million BRL)")
    save(fig, "02_top_categories")


def late_by_state(df):
    overall = df.loc[df["state"] == "ALL", "late_pct"].iloc[0]
    df = df[(df["state"] != "ALL") & (df["orders"] >= 300)].sort_values("late_pct")
    colors = [RED if v > overall else BLUE for v in df["late_pct"]]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(df["state"], df["late_pct"], color=colors)
    ax.axhline(overall, color="black", linestyle="--", linewidth=1)
    ax.text(0, overall + 0.4, f"All Brazil: {overall}%", fontsize=9)
    ax.set_title("Share of orders delivered late, by state (states with 300+ orders)")
    ax.set_ylabel("Late orders (%)")
    save(fig, "03_late_delivery_by_state")


def delay_vs_review(df):
    labels = df["delivery_bucket"].str.split(". ", n=1).str[1]
    colors = [BLUE, BLUE, RED, RED, RED, RED]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(labels, df["avg_review_score"], color=colors)
    for x, v in enumerate(df["avg_review_score"]):
        ax.text(x, v + 0.05, f"{v:.2f}", ha="center", fontsize=9)
    ax.set_ylim(0, 5)
    ax.set_title("Average review score by delivery time vs. estimate")
    ax.set_ylabel("Average review score (1-5)")
    ax.tick_params(axis="x", rotation=20)
    save(fig, "04_delay_vs_review")


def payment_mix(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = df["payment_type"].str.replace("_", " ")
    ax.bar(labels, df["value_share_pct"], color=[BLUE, GREY, GREY, GREY])
    for x, v in enumerate(df["value_share_pct"]):
        ax.text(x, v + 1, f"{v}%", ha="center", fontsize=9)
    ax.set_title("Payment methods, share of payment value")
    ax.set_ylabel("Share of value (%)")
    save(fig, "05_payment_mix")


def rfm_segments(df):
    df = df.sort_values("revenue_pct")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    y = range(len(df))
    ax.barh([i + 0.2 for i in y], df["customers_pct"], height=0.4, color=GREY, label="% of customers")
    ax.barh([i - 0.2 for i in y], df["revenue_pct"], height=0.4, color=BLUE, label="% of revenue")
    ax.set_yticks(list(y))
    ax.set_yticklabels(df["segment"])
    ax.set_title("RFM segments: share of customers vs. share of revenue")
    ax.set_xlabel("%")
    ax.legend(frameon=False)
    save(fig, "06_rfm_segments")


def key_metrics(monthly, states, review, repeat, payments):
    m = monthly.set_index("month")
    jan_aug_2017 = m.loc["2017-01":"2017-08", "revenue"].sum()
    jan_aug_2018 = m.loc["2018-01":"2018-08", "revenue"].sum()
    on_time = review.iloc[:2]
    late = review.iloc[2:]

    metrics = {
        "revenue_jan2017_aug2018": m["revenue"].sum(),
        "orders_jan2017_aug2018": m["orders"].sum(),
        "avg_order_value": m["revenue"].sum() / m["orders"].sum(),
        "revenue_growth_jan_aug_2018_vs_2017_pct": 100 * (jan_aug_2018 / jan_aug_2017 - 1),
        "peak_month": m["revenue"].idxmax(),
        "peak_month_revenue": m["revenue"].max(),
        "late_delivery_pct_all": states.loc[states["state"] == "ALL", "late_pct"].iloc[0],
        "avg_delivery_days_all": states.loc[states["state"] == "ALL", "avg_delivery_days"].iloc[0],
        "avg_review_on_time": (on_time["avg_review_score"] * on_time["orders"]).sum() / on_time["orders"].sum(),
        "avg_review_late": (late["avg_review_score"] * late["orders"]).sum() / late["orders"].sum(),
        "low_score_pct_on_time": (on_time["low_score_pct"] * on_time["orders"]).sum() / on_time["orders"].sum(),
        "low_score_pct_late": (late["low_score_pct"] * late["orders"]).sum() / late["orders"].sum(),
        "repeat_customer_pct": 100 - repeat.loc[repeat["orders_per_customer"].astype(str) == "1", "customers_pct"].iloc[0],
        "credit_card_value_share_pct": payments.loc[payments["payment_type"] == "credit_card", "value_share_pct"].iloc[0],
    }
    out = pd.DataFrame({"metric": metrics.keys(), "value": metrics.values()})
    out["value"] = out["value"].apply(lambda v: round(v, 2) if isinstance(v, float) else v)
    out.to_csv(REPORTS / "key_metrics.csv", index=False)
    print(out.to_string(index=False))


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    monthly = read("01_monthly_revenue")
    states = read("05_delivery_by_state")
    review = read("06_delay_vs_review")
    payments = read("07_payment_mix")
    repeat = read("08_repeat_purchase")

    monthly_revenue(monthly)
    top_categories(read("02_top_categories"))
    late_by_state(states)
    delay_vs_review(review)
    payment_mix(payments)
    rfm_segments(read("04_rfm_segments"))
    key_metrics(monthly, states, review, repeat, payments)


if __name__ == "__main__":
    main()
