import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "data" / "purchase_orders.csv"
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%d-%b-%Y", "%d-%b-%y")
TODAY = datetime(2026, 11, 16)


def num(value):
    text = value.strip().replace(",", "")
    return float(text) if text else 0.0


def parse_date(value):
    text = value.strip().split()[0].split("T")[0]
    if not text:
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    raise SystemExit(f"bad date: {value!r}")


with path.open(newline="") as f:
    rows = list(csv.DictReader(f))

by_status = defaultdict(list)
for row in rows:
    by_status[row["status"].strip()].append(row)

print("status  rows  qty_ordered  qty_received")
for status in sorted(by_status, key=lambda s: (s.upper() != "OPEN", s.upper())):
    group = by_status[status]
    ordered = sum(num(row["qty_ordered"]) for row in group)
    received = sum(num(row["qty_received"]) for row in group)
    print(f"{status}  {len(group)}  {ordered}  {received}")

open_lines = [row for row in rows if row["status"].strip().upper() == "OPEN"]
late = partial = 0
by_vendor = defaultdict(list)
for row in open_lines:
    expected = parse_date(row["expected_date"])
    ordered = num(row["qty_ordered"])
    received = num(row["qty_received"])
    if expected is not None and expected < TODAY:
        late += 1
    if received > 0 and received < ordered:
        partial += 1
    by_vendor[row["vendor_code"].strip()].append(row)

print("\nOpen")
print("expected_date before 2026-11-16:", late)
print("qty_received above 0 and below qty_ordered:", partial)

print("\nvendor_code  rows  qty_ordered  qty_received")
for vendor in sorted(by_vendor):
    group = by_vendor[vendor]
    ordered = sum(num(row["qty_ordered"]) for row in group)
    received = sum(num(row["qty_received"]) for row in group)
    print(f"{vendor}  {len(group)}  {ordered}  {received}")
