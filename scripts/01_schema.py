import csv
from pathlib import Path

data = Path(__file__).resolve().parent.parent / "data"

for path in sorted(data.glob("*.csv")):
    with path.open(newline="") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], rows[1:]
    blanks = [0] * len(header)
    for row in body:
        for i in range(len(header)):
            cell = row[i] if i < len(row) else ""
            if cell.strip() == "":
                blanks[i] += 1
    print(path.name)
    print("header:", header)
    print("rows:", len(body))
    for name, n in zip(header, blanks):
        print(f"  {name}: {n} blank")
    print()
