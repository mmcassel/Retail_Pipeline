# Retail Pipeline: Automated Weekly Sales Reporting with AI Briefings

An end-to-end data pipeline that takes in a weekly sales file, checks and cleans it, calculates weekly KPIs, asks Claude (Anthropic's AI model) to write a plain-English briefing, and feeds an Excel dashboard that updates with one click. It runs on its own every week through Windows Task Scheduler.

![Excel dashboard](dashboard/dashboard.png)

## What it does

```
Weekly sales file
   → ingest     (3 data checks: duplicate, missing columns, empty file)
   → clean      (removes cancellations, returns, fees and test rows)
   → KPIs       (revenue, orders, customers, units, AOV, week-over-week change)
   → AI summary (Claude writes a short briefing and flags anomalies)
   → reports    (CSV exports + a one-page text report)
   → Excel dashboard (Power Query; Refresh All updates everything)
```

Each run takes about 8 seconds. Every step writes to a shared log (`logs/pipeline.log`), so each run can be traced from start to finish.

## Tools

- **Python:** pandas, sqlite3, pathlib, logging, anthropic, python-dotenv
- **SQL (SQLite):** cleaning rules, a CTE with `GROUP BY` for weekly KPIs, and `LAG()` for week-over-week change
- **Claude API:** `claude-haiku-5-5` for the weekly briefing
- **Excel:** Power Query, structured table references, `INDEX`/`ROWS`, `XLOOKUP`, custom number formats
- **Automation:** a batch file run weekly by Windows Task Scheduler
- **Git/GitHub:** version control, with bugs tracked as GitHub Issues

## How the AI step works

`pipeline/summarize.py` sends the last four weeks of KPIs to Claude as context and asks for a briefing on the latest week: a 2–3 sentence summary, plus bullet points for any KPI that moved more than 20% from the week before.

The safeguards:

- **Grounded output:** the system prompt tells Claude to use only the numbers provided and not to invent figures. I checked the AI's percentages against the KPI table, and they matched.
- **Controlled length and format:** the prompt sets plain text (no Markdown) and a word limit (160), so the briefing fits the dashboard panel.
- **Response checks:** the code keeps only text blocks (skipping thinking blocks), raises an error if no text comes back, and logs a warning if `stop_reason` is `max_tokens` (a cut-off reply).
- **Cost tracking:** input and output tokens are logged on every run. Each briefing costs well under a cent.
- **Key security:** the API key lives in a `.env` file that `.gitignore` excludes. It never appears in code or on GitHub. The account uses prepaid credit with auto-reload off, plus a monthly spending limit.
- **Idempotent:** `INSERT OR REPLACE` means rerunning a week overwrites its briefing instead of duplicating it.

## Project structure

```
Retail_Pipeline/
├── pipeline/
│   ├── config.py          shared paths and logging setup
│   ├── ingest.py          loads new files, with 3 data checks
│   ├── clean.py           builds clean_sales
│   ├── kpis.py            builds weekly_kpis
│   ├── summarize.py       Claude API briefing → ai_summaries
│   ├── report.py          CSV exports + weekly text report
│   └── run_pipeline.py    runs every step in order
├── reports/               CSVs for Excel + weekly text reports
├── dashboard/             Retail_Dashboard.xlsx
├── make_weekly_files.py   (simulation) splits the dataset into weekly files to simulate weekly input
├── deliver_weekly.py      (simulation) "delivers" the next week's file 
└── run_weekly.bat         what Task Scheduler runs
```

The two simulation scripts stand in for a supplier sending a new file each week. They aren't part of the pipeline itself.

## Design choices

- **Every step is idempotent.** Clean, KPIs and reports rebuild their tables from scratch, and ingest tracks loaded files in a `processed_files` table, so running anything twice gives the same result.
- **Bad files are set aside, not loaded.** Duplicates, files with missing columns and empty files move to `data/rejected` with a logged reason, and the pipeline keeps going.
- **The pipeline stops early when there's nothing new.** If no new file arrived, it skips the remaining steps, so it doesn't make an unnecessary API call.
- **One shared config.** Paths and logging are defined once in `config.py` (a refactor from five copies of the same setup).

## Bug tracking

Every bug found while building this is logged as a closed [GitHub Issue](../../issues?q=is%3Aissue), with what happened, the cause, the fix, and how to prevent it. Examples:

- An AI briefing cut off mid-sentence because the model's thinking used most of the token budget. Fixed by checking `stop_reason`.
- The code assumed the first block of the API reply was text, but it was a thinking block.
- Rejected files would have been re-delivered forever. Caught by tracing the logic before running.

## How to run it

1. Download the dataset (below) and place `online_retail_II.xlsx` in `data/raw/`.
2. Install the packages: `python -m pip install pandas anthropic python-dotenv openpyxl`
3. Create a `.env` file in the project folder containing `ANTHROPIC_API_KEY=your-key-here`.
4. Create the weekly files: `python make_weekly_files.py`
5. Deliver a week and run the pipeline:
   ```
   python deliver_weekly.py
   python pipeline/run_pipeline.py
   ```
6. Open `dashboard/Retail_Dashboard.xlsx` and click **Data → Refresh All**.

## Data

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. Licensed under CC BY 4.0.

Transactions from a UK-based online gift retailer, December 2009 to December 2011. The raw data and database aren't included in this repo.