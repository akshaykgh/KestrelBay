import csv
from pathlib import Path

data = Path(__file__).resolve().parent.parent / "data"


def load(name):
    with (data / name).open(newline="") as f:
        return list(csv.DictReader(f))


items = load("items.csv")
on_hand = load("inventory_on_hand.csv")
sell_uom = {row["item_code"].strip(): row["sell_uom"].strip() for row in items}

print("item_code | inventory_uom | sell_uom | location | qty")
for row in on_hand:
    code = row["item_code"].strip()
    inventory_uom = row["uom"].strip()
    item_uom = sell_uom.get(code)
    if item_uom is not None and inventory_uom != item_uom:
        print(code, inventory_uom, item_uom, row["location"], row["qty"], sep=" | ")

print("\nitem_code | pack_size")
for row in items:
    if row["item_code"].strip().upper().startswith("ZZ"):
        continue
    print(row["item_code"], row["pack_size"], sep=" | ")
