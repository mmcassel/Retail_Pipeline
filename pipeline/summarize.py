import logging
import sqlite3
from pathlib import Path

import anthropic
import pandas as pd
from dotenv import load_dotenv

BASE = Path(__file__).parent.parent
DB_PATH = BASE / "data" / "pipeline.db"
LOG_PATH = BASE / "logs" / "pipeline.log"
MODEL = "claude-haiku-5-5"

load_dotenv(BASE / ".env")

logging.basicConfig(
    filename = LOG_PATH,
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(message)s"
)

SYSTEM_PROMPT = """You are a retail data analyst writing a weekly KPI briefing for a small UK online gift wholesaler.
Write in plain English for a business owner, not a data scientist.
Use only the numbers provided. Do not invent figures.
Revenue is in pounds sterling (£).Use plain text only, with no markdown or special formatting (no ** or #).Keep the whole briefing under 160 words.
"""

def summarize_latest_week():
    """Send recent weekly kpis to Claude and save the summary."""   
    conn = sqlite3.connect(DB_PATH)
    latest_week = None
    try:
        kpis = pd.read_sql_query("SELECT * FROM weekly_kpis ORDER BY week_start DESC LIMIT 4", conn)
        if kpis.empty:
            logging.warning("No weekly KPIs found in the database.")
            return
        latest_week = kpis["week_start"].iloc[0]

        prompt = f"""Here are the KPIs for the most recent weeks (newest first):

    {kpis.to_string(index=False)}

    Write a briefing for the week starting {latest_week}:
    1. SUMMARY: 2-3 sentences on how the week went compared to recent weeks.
    2. ANOMALIES: bullet points for any KPI that changed more than 20% from the previous week, with a likely reason if one is obvious (for example a holiday). Write "None" if there are none."""

        client = anthropic.Anthropic()
        message = client.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}]
        )
        summary = ""
        for block in message.content:
            if block.type == "text":
                summary += block.text
        if not summary:
            raise ValueError(f"No text in Claude's reply (stop_reason: {message.stop_reason})")
        if message.stop_reason == "max_tokens":
            logging.warning(f"AI Summary for week {latest_week} was truncated due to max_tokens.")

        conn.execute(
            "CREATE TABLE IF NOT EXISTS ai_summaries (week_start TEXT PRIMARY KEY, summary TEXT, model TEXT, created_at TEXT)"
        )
        conn.execute(
            "INSERT OR REPLACE INTO ai_summaries VALUES (?, ?, ?, datetime('now'))",
            (latest_week, summary, MODEL)   
        )
        conn.commit()
        logging.info(
            f"AI Summary saved for week {latest_week} "
            f"({message.usage.input_tokens} in / {message.usage.output_tokens} out tokens)"
        )
        print(summary)
    except Exception as e:
        logging.error(f"AI Summary failed for week {latest_week}: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    summarize_latest_week()
    print("\nSummary complete. Check logs/pipeline.log")

    

