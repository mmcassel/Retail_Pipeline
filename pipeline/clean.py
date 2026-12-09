import logging
import sqlite3
from pathlib import Path

BASE = Path(__file__).parent.parent
DB_PATH = BASE / "data" / "pipeline.db"
LOG_PATH = BASE / "logs" / "pipeline.log"

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

CLEAN_SQL = """
CREATE TABLE clean_sales AS 
SELECT DISTINCT 
    Invoice,
    StockCode,
    Description,
    Quantity,
    InvoiceDate,
    Price,
    CAST(Customer_ID AS INTEGER) AS Customer_ID,
    Country,
    Quantity * Price AS Revenue
FROM raw_sales
WHERE Invoice NOT LIKE 'C%'
AND Invoice NOT IN ('581483', '541431')
AND Quantity > 0
AND Price > 0
AND StockCode NOT IN ('BANK CHARGES', 'AMAZONFEE', 'B', 'ADJUST', 'ADJUST2', 'C2', 'CRUK',
                      'DOT', 'D', 'gift_0001_10', 'gift_0001_20', 'gift_0001_30',
                      'gift_0001_40', 'gift_0001_50', 'gift_0001_70', 'gift_0001_80',
                      'M', 'm', 'POST', 'S', 'TEST001', 'TEST002')
"""

def clean_sales():
    """Rebuild clean_sales from raw_sales using the cleaing rules."""
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("DROP TABLE IF EXISTS clean_sales")
        conn.execute(CLEAN_SQL)
        conn.commit()
        raw_rows = conn.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0]
        clean_rows = conn.execute("SELECT COUNT(*) FROM clean_sales").fetchone()[0]
        pct = (clean_rows / raw_rows * 100)
        logging.info(f"Cleaned raw_sales: kept {clean_rows} of {raw_rows} rows ({pct:.1f}%).")
    except Exception as e:
        logging.error(f"cleaning failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    clean_sales()
    print("Clean finished. Check logs/pipeline.log")
