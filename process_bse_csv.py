import csv
from pathlib import Path

source_dir = Path("data/incoming")
output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

files = sorted(source_dir.glob("*.csv"))

if not files:
    raise SystemExit("No BSE CSV uploaded.")

source = files[-1]

with source.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    headers = reader.fieldnames

if not headers or not rows:
    raise SystemExit("CSV is empty or has no header.")

symbol_col = next(
    (h for h in headers if h.strip().lower() == "symbol"),
    None
)

if not symbol_col:
    raise SystemExit(
        f"Symbol column not found. Headers: {headers}"
    )

sensex_rows = [
    row for row in rows
    if "SENSEX" in str(row.get(symbol_col, "")).upper()
]

if not sensex_rows:
    raise SystemExit("No SENSEX records found.")

target = output_dir / "sensex_latest.csv"

with target.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(sensex_rows)

print("Source:", source.name)
print("SENSEX records:", len(sensex_rows))
print("Output:", target)
