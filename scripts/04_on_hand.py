import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "data" / "inventory_on_hand.csv"
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%d-%b-%Y", "%d-%b-%y")
CUTOFF = datetime(2027, 5, 16)
UNSELLABLE = {"QA-HOLD", "DAMAGED"}


def num(value):
    text = value.strip().replace(",", "")
    return float(text) if text else 0.0


def parse_date(value):
    text = value.strip()
    if not text:
        return None
    text = text.split()[0].split("T")[0]
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    raise SystemExit(f"bad date: {value!r}")


def dead(row):
    return row["item_code"].strip().upper().startswith("ZZ")


def dump(title, matches, fields):
    print(f"\n{title}")
    print(*fields, sep=" | ")
    for row in matches:
        print(*(row[name] for name in fields), sep=" | ")


with path.open(newline="") as f:
    rows = list(csv.DictReader(f))

by_date = defaultdict(list)
for row in rows:
    by_date[row["snapshot_date"].strip()].append(row)

for date in sorted(by_date, key=parse_date):
    group = by_date[date]
    qty_by_location = defaultdict(float)
    uoms = set()
    for row in group:
        qty_by_location[row["location"].strip()] += num(row["qty"])
        uoms.add(row["uom"].strip())
    print(f"{date}  rows={len(group)}")
    for location, qty in sorted(qty_by_location.items()):
        print(f"  {location}  {qty}")
    print("  uom:", ", ".join(sorted(uoms)))

hold_fields = ("snapshot_date", "item_code", "location", "lot_no", "qty", "uom", "expiry_date")
dump(
    "QA-HOLD or DAMAGED",
    [row for row in rows if row["location"].strip().upper() in UNSELLABLE],
    hold_fields,
)
dump("item_code starts with ZZ", [row for row in rows if dead(row)], hold_fields)
dump(
    "qty is 0 or negative",
    [row for row in rows if row["qty"].strip() and num(row["qty"]) <= 0],
    ("snapshot_date", "item_code", "location", "lot_no", "qty"),
)


def expiring(row):
    expiry = parse_date(row["expiry_date"])
    return (
        expiry is not None
        and expiry <= CUTOFF
        and row["location"].strip().upper() not in UNSELLABLE
        and not dead(row)
    )


dump(
    "expiry on or before 2027-05-16, excluding QA-HOLD, DAMAGED, and ZZ",
    [row for row in rows if expiring(row)],
    ("snapshot_date", "item_code", "location", "lot_no", "qty", "expiry_date"),
)
