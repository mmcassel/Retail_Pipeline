import pandas as pd
from pathlib import Path
#load both sheets of raw data
BASE = Path(__file__).parent
sheets = pd.read_excel(BASE / "data" / "raw" / "online_retail_II.xlsx", sheet_name=["Year 2009-2010", "Year 2010-2011"])
df = pd.concat(sheets.values(), ignore_index=True)
df = df.rename(columns={"Customer ID": "Customer_ID"})
# Assign each row to its week labeled by Monday
df["Week"] = df["InvoiceDate"].dt.to_period("W-SUN").dt.start_time.dt.date
# Write one csv file for each week 
out_dir = BASE / "data" / "staged"
out_dir.mkdir(exist_ok=True)
for week, week_df in df.groupby("Week"):
    file_path = out_dir / f"sales_{week}.csv"
    week_df.drop(columns=["Week"]).to_csv(file_path, index=False)
print(f"Created {df['Week'].nunique()} weekly files in {out_dir}")
