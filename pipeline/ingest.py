import logging
import shutil
import sqlite3
from pathlib import Path

import pandas as pd

#Project folders and files
BASE = Path(__file__).parent.parent
INCOMING = BASE / "data" / "incoming"
PROCESSED = BASE / "data" / "processed"
DB_PATH = BASE / "data" / "pipeline.db"
LOG_PATH = BASE / "logs" / "pipeline.log"
REJECTED = BASE / "data" / "rejected"
#Every weekly files must have these columns
EXPECTED_COLUMNS = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer_ID", "Country"]

#timestamp and a level for every message
logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
def ingest_new_files():
    """Load every weekly file waiting in incoming into the database"""
    files = sorted(INCOMING.glob("sales_*.csv"))
    if not files:
        logging.warning("No new files in incoming.")
        return

    conn = sqlite3.connect(DB_PATH)
    REJECTED.mkdir(exist_ok=True)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS processed_files (
            file_name TEXT PRIMARY KEY,
            row_count INTEGER,
            loaded_at TEXT
        )
    """)
    for f in files:
        try:
            #Check 1 skip files already loaded
            already_loaded = conn.execute(
                "SELECT 1 FROM processed_files WHERE file_name = ?", (f.name,)
            ).fetchone()
            if already_loaded:
                logging.warning(f"{f.name} was already loaded; moved to rejected.")
                shutil.move(f, REJECTED / f.name)
                continue

            df = pd.read_csv(f)
            #Check 2 ensure all expected columns are present
            missing = set(EXPECTED_COLUMNS) - set(df.columns)
            if missing:
                logging.error(f"{f.name} is missing columns: {sorted(missing)}; moved to rejected.")
                shutil.move(f, REJECTED / f.name)
                continue
            #Check 3 the file must have rows
            if df.empty:
                logging.warning(f"{f.name} has no rows; moved to rejected.")
                shutil.move(f, REJECTED / f.name)
                continue

            df.to_sql("raw_sales", conn, if_exists="append", index=False)
            conn.execute(
                "INSERT INTO processed_files VALUES (?, ?, datetime('now'))",
                (f.name, len(df)),
            )
            conn.commit()
            shutil.move(f, PROCESSED / f.name)
            logging.info(f"Loaded {f.name} with {len(df)} rows.")
        except Exception as e:
            logging.error(f"Failed to load {f.name}: {e}")
    conn.close()

if __name__ == "__main__":
    ingest_new_files()
    print("Ingest finished. Check logs/pipeline.log")
    
            