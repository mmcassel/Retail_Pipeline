import logging
from pathlib import Path

BASE = Path(__file__).parent.parent
DATA = BASE / "data"
STAGED = DATA / "staged"
INCOMING = DATA / "incoming"
PROCESSED = DATA / "processed"
REJECTED = DATA / "rejected"
DB_PATH = DATA / "pipeline.db"
LOG_PATH = BASE / "logs" / "pipeline.log"
REPORTS = BASE / "reports"

LOG_PATH.parent.mkdir(exist_ok=True)

logging.basicConfig(
    filename = LOG_PATH,
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(message)s"
)