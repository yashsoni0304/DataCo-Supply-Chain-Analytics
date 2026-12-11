"""Load DataCo data into the MySQL schema."""
import argparse
from pathlib import Path
import pandas as pd
from sqlalchemy import text
from src.db import ROOT_DIR, get_engine
from src.transform import prepare_tables

DEFAULT_CSV = ROOT_DIR / "data" / "raw" / "DataCoSupplyChainDataset.csv"
LOAD_ORDER = ["dim_customers","dim_departments","dim_products","fact_orders","fact_fulfillment","fact_order_items"]
DELETE_ORDER = ["fact_order_items","fact_fulfillment","fact_orders","dim_products","dim_departments","dim_customers"]

def main():
    parser = argparse.ArgumentParser(description="Load DataCo CSV into MySQL.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Path to the DataCo CSV")
    parser.add_argument("--replace", action="store_true", help="Delete existing project data before loading")
    args = parser.parse_args()
    if not args.csv.exists():
        raise FileNotFoundError(f"Dataset not found: {args.csv}. Put it in data/raw/ or pass --csv PATH.")
    raw = pd.read_csv(args.csv, encoding="latin1", low_memory=False)
    print(f"Raw dataset: {raw.shape[0]:,} rows x {raw.shape[1]:,} columns")
    tables = prepare_tables(raw)
    for name, frame in tables.items():
        print(f"Prepared {name}: {len(frame):,} rows")
    engine = get_engine()
    with engine.begin() as connection:
        if args.replace:
            for table in DELETE_ORDER:
                connection.execute(text(f"DELETE FROM {table}"))
        for table in LOAD_ORDER:
            frame = tables[table]
            if not frame.empty:
                frame.to_sql(table, con=connection, if_exists="append", index=False, chunksize=1000, method="multi")
                print(f"Loaded {len(frame):,} rows into {table}")
    print("Data load completed. Run the SQL queries or launch Streamlit.")

if __name__ == "__main__":
    main()