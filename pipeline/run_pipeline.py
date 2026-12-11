import logging

from clean import clean_sales
from ingest import ingest_new_files
from kpis import build_kpis
from report import build_reports
from summarize import summarize_latest_week

def run_pipeline():
    """run every pipeline step in order"""
    logging.info("==== Pipeline run started ====")

    loaded = ingest_new_files()
    if loaded == 0:
        logging.info("No new data loaded; skipping the remaining steps.")
        return

    clean_sales()
    build_kpis()
    summarize_latest_week()
    build_reports()

    logging.info("==== Pipeline run finished ====")

if __name__ == "__main__":
    run_pipeline()
    print("Pipeline finished. Check logs/pipeline.log")
    
