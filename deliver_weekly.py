import shutil
from pathlib import Path

BASE = Path(__file__).parent
staged = BASE / "data" / "staged"
incoming = BASE / "data" / "incoming"
processed = BASE / "data" / "processed"
rejected = BASE / "data" / "rejected"
#Deliver the easrliest week that has not been delivered yet
for f in sorted(staged.glob("sales_*.csv")):
    already_delivered =(
        (incoming / f.name).exists() 
        or (processed / f.name).exists()
        or (rejected / f.name).exists()
    )
    if not already_delivered:
        shutil.copy(f, incoming / f.name)
        print(f"Delivered {f.name}")
        break