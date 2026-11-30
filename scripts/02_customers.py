import csv
from collections import Counter, defaultdict
from pathlib import Path

data = Path(__file__).resolve().parent.parent / "data"


def num(value):
    text = value.strip().replace(",", "")
    return float(text) if text else 0.0


with (data / "customers.csv").open(newline="") as f:
    customers = list(csv.DictReader(f))

print("customer_type")
types = Counter(row["customer_type"] for row in customers)
for name, count in types.most_common():
    print(f"  {name}: {count}")

print("\nTRANSFER")
for row in customers:
    if "TRANSFER" in row["customer_name"]:
        print(row)

by_code = {row["customer_code"].strip(): row for row in customers}
sales_rows = Counter()
purchase_qty = defaultdict(float)

with (data / "sales_lines.csv").open(newline="") as f:
    for row in csv.DictReader(f):
        code = row["customer_code"].strip()
        sales_rows[code] += 1
        qty = num(row["qty"])
        if qty > 0 and num(row["unit_price"]) > 0:
            purchase_qty[code] += qty

print("\ncustomer_code  customer_name  customer_type  sales_rows  purchase_qty")
for code in sorted(sales_rows, key=lambda c: purchase_qty[c], reverse=True):
    cust = by_code.get(code, {})
    print(
        code,
        cust.get("customer_name", ""),
        cust.get("customer_type", ""),
        sales_rows[code],
        purchase_qty[code],
    )
