import csv
from collections import Counter
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "data" / "items.csv"

with path.open(newline="") as f:
    rows = list(csv.DictReader(f))

for field in ("status", "storage", "sell_uom"):
    print(field)
    for value, count in Counter(row[field].strip() for row in rows).most_common():
        print(f"  {value}: {count}")
    print()

print("item_code | description | status | storage | sell_uom | pack_size")
for row in rows:
    mark = "ZZ" if row["item_code"].strip().upper().startswith("ZZ") else ""
    print(
        row["item_code"],
        row["description"],
        row["status"],
        row["storage"],
        row["sell_uom"],
        row["pack_size"],
        mark,
        sep=" | ",
    )
