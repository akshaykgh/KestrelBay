import csv
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "data" / "vendors.csv"

with path.open(newline="") as f:
    rows = list(csv.DictReader(f))

print("vendor_code | vendor_name | country | lead_time_days")
for row in rows:
    print(
        row["vendor_code"],
        row["vendor_name"],
        row["country"],
        row["lead_time_days"],
        sep=" | ",
    )
