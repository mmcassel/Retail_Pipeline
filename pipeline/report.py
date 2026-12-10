import logging
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent.parent
DB_PATH = BASE / "data" / "pipeline.db"
LOG_PATH = BASE / "logs" / "pipeline.log"
REPORTS = BASE / "reports"

logging.basicConfig(
    filename = LOG_PATH,
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(message)s"
)

def build_reports():
    """Export KPI and summary tables for Excel, and write the latest week's text report"""
    conn = sqlite3.connect(DB_PATH)
    REPORTS.mkdir(exist_ok=True)
    try:
        kpis = pd.read_sql_query("SELECT * FROM weekly_kpis ORDER BY week_start", conn)
        summaries = pd.read_sql_query("SELECT * FROM ai_summaries ORDER BY week_start", conn)

        kpis.to_csv(REPORTS / "weekly_kpis.csv", index=False, encoding="utf-8-sig")
        summaries.to_csv(REPORTS / "ai_summaries.csv", index=False, encoding="utf-8-sig")

        latest = kpis.iloc[-1]
        week = latest["week_start"]

        match = summaries[summaries["week_start"] == week]
        summary_text = match.iloc[0]["summary"] if not match.empty else "No AI summary for this week" 

        change = latest["revenue_change_pct"]
        change_text = "n/a (first week)" if pd.isna(change) else f"{change:+.1f}%"

        report = f"""WEEKLY SALES REPORT
Week starting {week}
==============================

KEY NUMBERS
Revenue:              £{latest["revenue"]:,.2f}
Change vs last week:  {change_text}
Orders:               {latest["orders"]:,}
Customers:            {latest["customers"]:,}
Units Sold:           {latest["units"]:,}
Avg order value:      £{latest["avg_order_value"]:,.2f}

AI BRIEFING
{summary_text}
"""
        report_path = REPORTS / f"weekly_report_{week}.txt"
        report_path.write_text(report, encoding="utf-8")
        logging.info(f"Reports written: 2 CSVs and {report_path.name}")
    except Exception as e:
        logging.error(f"Report build failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    build_reports()
    print("Reports finished. Check reports folder and logs/pipeline.log.")

   
  



