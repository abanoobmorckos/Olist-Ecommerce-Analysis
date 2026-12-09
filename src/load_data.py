"""Load the Olist CSV files from data/raw/ into a SQLite database (data/olist.db).

Usage:  python src/load_data.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "olist.db"

# table name -> (csv file, date columns)
TABLES = {
    "customers": ("olist_customers_dataset.csv", []),
    "geolocation": ("olist_geolocation_dataset.csv", []),
    "order_items": ("olist_order_items_dataset.csv", ["shipping_limit_date"]),
    "order_payments": ("olist_order_payments_dataset.csv", []),
    "order_reviews": (
        "olist_order_reviews_dataset.csv",
        ["review_creation_date", "review_answer_timestamp"],
    ),
    "orders": (
        "olist_orders_dataset.csv",
        [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    ),
    "products": ("olist_products_dataset.csv", []),
    "sellers": ("olist_sellers_dataset.csv", []),
    "category_translation": ("product_category_name_translation.csv", []),
}

# Keep zip-code prefixes as text so leading zeros are not lost
TEXT_COLUMNS = {
    "customer_zip_code_prefix": str,
    "seller_zip_code_prefix": str,
    "geolocation_zip_code_prefix": str,
}

INDEXES = [
    "CREATE INDEX idx_orders_order ON orders(order_id)",
    "CREATE INDEX idx_orders_customer ON orders(customer_id)",
    "CREATE INDEX idx_customers_customer ON customers(customer_id)",
    "CREATE INDEX idx_customers_unique ON customers(customer_unique_id)",
    "CREATE INDEX idx_items_order ON order_items(order_id)",
    "CREATE INDEX idx_items_product ON order_items(product_id)",
    "CREATE INDEX idx_items_seller ON order_items(seller_id)",
    "CREATE INDEX idx_payments_order ON order_payments(order_id)",
    "CREATE INDEX idx_reviews_order ON order_reviews(order_id)",
    "CREATE INDEX idx_products_product ON products(product_id)",
    "CREATE INDEX idx_sellers_seller ON sellers(seller_id)",
    "CREATE INDEX idx_translation_name ON category_translation(product_category_name)",
]


def load_table(name, filename, date_columns):
    df = pd.read_csv(RAW / filename, dtype=TEXT_COLUMNS)
    for column in date_columns:
        # Store dates as ISO text ('YYYY-MM-DD HH:MM:SS'), which SQLite date functions understand
        df[column] = pd.to_datetime(df[column], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
    return df


def main():
    missing = [f for f, _ in TABLES.values() if not (RAW / f).exists()]
    if missing:
        raise SystemExit(f"Missing files in {RAW}: {', '.join(missing)} (see README for download steps)")

    DB_PATH.unlink(missing_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for name, (filename, date_columns) in TABLES.items():
            df = load_table(name, filename, date_columns)
            df.to_sql(name, conn, index=False)
            print(f"{name:22s} {len(df):>9,} rows")
        for statement in INDEXES:
            conn.execute(statement)
    print(f"Saved {DB_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
