import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "data" / "sales_lines.csv"
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%d-%b-%Y", "%d-%b-%y")


def num(value):
    text = value.strip().replace(",", "")
    return float(text) if text else 0.0


def month(value):
    text = value.strip().split()[0].split("T")[0]
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m")
        except ValueError:
            continue
    raise SystemExit(f"bad ship_date: {value!r}")


with path.open(newline="") as f:
    rows = list(csv.DictReader(f))

status_rows = Counter()
status_qty = defaultdict(float)
left_out = neg_rows = zero_price = transfer_rows = 0
neg_qty = transfer_qty = 0.0

for row in rows:
    status = row["status"].strip().upper()
    qty = num(row["qty"])
    price = num(row["unit_price"])
    status_rows[status] += 1
    if qty > 0 and price > 0:
        status_qty[status] += qty
    else:
        left_out += 1
    if qty < 0:
        neg_rows += 1
        neg_qty += qty
    if price == 0:
        zero_price += 1
    if "TRANSFER" in row["customer_name"]:
        transfer_rows += 1
        transfer_qty += qty

print("status  rows  purchase_qty")
first = ["INVOICED", "OPEN", "CANCELLED"]
order = [s for s in first if s in status_rows]
order += sorted(s for s in status_rows if s not in first)
for status in order:
    print(f"{status}  {status_rows[status]}  {status_qty[status]}")

print("\nleft out of purchase qty")
print("fail qty > 0 and unit_price > 0:", left_out)
print("negative qty rows:", neg_rows, "qty sum:", neg_qty)
print("unit_price = 0 rows:", zero_price)
print('customer_name contains "TRANSFER":', transfer_rows, "qty sum:", transfer_qty)

print("\n15 biggest ext_price")
biggest = sorted(rows, key=lambda r: num(r["ext_price"]), reverse=True)[:15]
for row in biggest:
    print(
        row["ship_date"],
        row["customer_name"],
        row["item_code"],
        row["qty"],
        row["unit_price"],
        row["ext_price"],
        row["status"],
        sep=" | ",
    )

monthly = defaultdict(lambda: defaultdict(float))
for row in rows:
    if row["status"].strip().upper() != "INVOICED":
        continue
    if num(row["qty"]) <= 0 or num(row["unit_price"]) <= 0:
        continue
    if "TRANSFER" in row["customer_name"]:
        continue
    monthly[row["item_code"].strip()][month(row["ship_date"])] += num(row["qty"])

months = sorted({m for by_month in monthly.values() for m in by_month})
print("\nmonthly invoiced purchase qty")
print("item_code", *months, sep="\t")
for item in sorted(monthly):
    print(item, *[monthly[item].get(m, 0) for m in months], sep="\t")
