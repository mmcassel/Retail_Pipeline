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

KPI_SQL = """
CREATE TABLE weekly_kpis AS
WITH weekly AS (
SELECT
    date(InvoiceDate, 'weekday 0','-6 days') AS week_start,
    ROUND(SUM(Revenue), 2) AS revenue,
    COUNT(DISTINCT Invoice) AS orders,
    COUNT(DISTINCT Customer_ID) AS customers,
    SUM(Quantity) AS units, 
    ROUND(SUM(Revenue) / COUNT(DISTINCT Invoice), 2) AS avg_order_value
FROM clean_sales
GROUP BY week_start
)
SELECT *,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY week_start))  * 100 
        / LAG(revenue) OVER (ORDER BY week_start), 1) AS revenue_change_pct
FROM weekly;
"""

def build_kpis():
    """Rebuild weekly_kpis from clean_sales."""
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("DROP TABLE IF EXISTS weekly_kpis")
        conn.execute(KPI_SQL)
        conn.commit()
        latest = conn.execute(
            "SELECT week_start, revenue, orders FROM weekly_kpis ORDER BY week_start DESC LIMIT 1"
        ).fetchone()
        logging.info(f"Built weekly_kpis. Latest week {latest[0]}: revenue {latest[1]:,.2f}, {latest[2]} orders.")
    except Exception as e:
        logging.error(f"KPI build failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    build_kpis()
    print("KPIs finished. Check logs/pipeline.log")
    