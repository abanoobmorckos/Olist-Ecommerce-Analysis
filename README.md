# Olist E-Commerce Analysis (SQL + Python)

An end-to-end analysis of about 100,000 orders from Olist, a Brazilian e-commerce marketplace. I load the raw CSV files into SQLite, answer business questions with SQL, and turn the results into charts and recommendations.

## Business questions

1. How did revenue and orders develop month by month, and how fast did they grow?
2. Which product categories bring the most revenue?
3. Who are the most valuable customers, and how do customers split into RFM segments?
4. How long does delivery take, how often is it late, and in which states?
5. How does late delivery affect review scores?
6. Which payment methods do customers use?
7. How many customers buy again?

## Key findings

Revenue below = item price + freight of delivered orders, January 2017 to August 2018, in Brazilian reais (BRL).

| Metric | Value |
| --- | --- |
| Delivered orders | 96,211 |
| Revenue | BRL 15.37M |
| Average order value | BRL 159.79 |
| Revenue growth, Jan-Aug 2018 vs Jan-Aug 2017 | +143.4% |
| Average delivery time | 12.6 days |
| Orders delivered late | 6.8% |
| Average review, on time vs late | 4.29 vs 2.27 |
| Customers with more than one order | 3.0% |

- **Late delivery is the main driver of bad reviews:** 62.4% of late orders get 1-2 stars, against 9.3% of on-time orders.
- **Delivery problems are regional:** Alagoas has 21.4% late orders, while São Paulo has 4.5%.
- **Retention is very low:** 97% of customers ordered only once. "High-value at risk" customers are 14.8% of customers but 27.5% of revenue.
- **Black Friday matters:** November 2017 revenue was 53.6% above October.

The full write-up with charts and 3 business recommendations is in [reports/findings.md](reports/findings.md).

![Delay vs review](reports/figures/04_delay_vs_review.png)

## SQL concepts used

- `JOIN` across 7 tables (orders, items, customers, products, category translation, payments, reviews)
- `GROUP BY` aggregations and conditional aggregation with `CASE`
- CTEs (`WITH`) to build queries in steps
- Window functions: `LAG` for month-over-month growth, `NTILE` for RFM scores, `SUM(...) OVER ()` for shares of total
- Date handling with `strftime`, `date` and `julianday`
- `UNION ALL` to add a national total row
- Indexes on join keys to keep the queries fast

## Project structure

```
├── src/
│   ├── load_data.py        # CSV files -> SQLite (data/olist.db), dates parsed, indexes added
│   └── run_queries.py      # runs every sql/*.sql file and saves reports/<name>.csv
├── sql/                    # one file per business question, each with a comment
├── app/
│   └── dashboard.py        # Streamlit dashboard
├── analysis/
│   └── olist_analysis.py   # charts (reports/figures/*.png) and reports/key_metrics.csv
├── reports/
│   ├── *.csv               # query results
│   ├── figures/            # charts
│   └── findings.md         # findings and recommendations
├── data/                   # not committed: raw CSV files and the SQLite database
└── requirements.txt
```

## Dataset

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle: 9 CSV tables with about 100,000 orders placed between 2016 and 2018. Customer and seller identities are anonymized by Olist.

License: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The data belongs to Olist and is not included in this repository.

Row counts after loading (matching the official dataset): orders 99,441, customers 99,441, order items 112,650, payments 103,886, reviews 99,224, products 32,951, sellers 3,095, geolocation 1,000,163, category translations 71.

## How to run

1. Download the dataset zip from the Kaggle link above and unzip the 9 CSV files into `data/raw/`.
2. Run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/load_data.py           # build data/olist.db
python src/run_queries.py         # run the SQL files -> reports/*.csv
python analysis/olist_analysis.py # charts + key metrics
```

It runs in under a minute on a normal laptop and needs no GPU.

## Dashboard

![Dashboard](docs/dashboard.png)

An interactive Streamlit dashboard reads `data/olist.db` (read-only) and reuses the queries in `sql/`:

- KPI row: delivered orders, revenue, average order value, % delivered late, average review score
- Monthly revenue with a purchase-month range filter (the KPIs follow the same filter)
- Average review score by delivery delay (the key finding)
- Late-delivery % by state, with a minimum-orders filter
- Top 10 categories by revenue
- RFM customer segment table

```bash
streamlit run app/dashboard.py
```

Then open http://localhost:8501. With the full date range, the KPIs match the SQL results in `reports/`: 96,211 orders, BRL 15.37M revenue, BRL 159.79 average order value, 6.8% late, average review 4.16.

## Limitations

- Revenue counts only delivered orders. Orders still in transit at the end of the data (August 2018) are left out, so the last month may be slightly low.
- 2016 and September-October 2018 have very few orders and are left out of the monthly analysis.
- About 97% of customers ordered once, so frequency hardly separates customers. RFM scores use NTILE for recency and monetary value, and the real order count for frequency.
- 610 products have no category, and 2 categories have no English translation; they keep their original name or show as "unknown".
- The data covers one marketplace in 2016-2018, so the results describe that period, not the market today.
