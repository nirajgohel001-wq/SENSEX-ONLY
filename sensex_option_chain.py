
import csv
import json
import requests
from pathlib import Path
from datetime import datetime, timezone

URL = "https://api.bseindia.com/BseIndiaAPI/api/DerivOptionChain/w"

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://www.bseindia.com/"
}

params = {"scrip_cd": "999920"}

response = requests.get(
    URL, params=params, headers=headers, timeout=30
)
response.raise_for_status()
data = response.json()

Path("data").mkdir(exist_ok=True)

with open("data/sensex_raw.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

def find_rows(obj):
    if isinstance(obj, list):
        if obj and all(isinstance(x, dict) for x in obj):
            return obj
        for x in obj:
            result = find_rows(x)
            if result:
                return result
    elif isinstance(obj, dict):
        for x in obj.values():
            result = find_rows(x)
            if result:
                return result
    return []

rows = find_rows(data)

if not rows:
    raise ValueError("No option-chain rows found. Check raw JSON.")

columns = list(dict.fromkeys(
    key for row in rows for key in row
))
columns.append("fetched_at")

with open(
    "data/sensex_option_chain.csv",
    "w", newline="", encoding="utf-8-sig"
) as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    for row in rows:
        writer.writerow({
            **row,
            "fetched_at": datetime.now(timezone.utc).isoformat()
        })

print("SENSEX CSV created successfully:", len(rows), "rows")

