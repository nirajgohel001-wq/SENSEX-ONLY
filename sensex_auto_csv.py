
import asyncio
import csv
from datetime import datetime, timezone
from pathlib import Path

from indiaopt import BSEClient

PUBLIC = Path("data/public")
HISTORY = Path("data/history")
PUBLIC.mkdir(parents=True, exist_ok=True)
HISTORY.mkdir(parents=True, exist_ok=True)

SPOT = PUBLIC / "sensex_spot_latest.csv"
CHAIN = PUBLIC / "sensex_option_chain_latest.csv"
HISTORY_FILE = HISTORY / "sensex_spot_history.csv"

FIELDS = [
    "timestamp_utc", "symbol", "spot_price",
    "ema9", "source"
]

def old_prices():
    values = []
    if HISTORY_FILE.exists():
        with HISTORY_FILE.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    values.append(float(row["spot_price"]))
                except (ValueError, KeyError):
                    pass
    return values[-500:]

def ema9(values, current):
    alpha = 2 / 10
    if not values:
        return current
    ema = values[0]
    for value in values[1:]:
        ema = value * alpha + ema * (1 - alpha)
    return current * alpha + ema * (1 - alpha)

async def main():
    async with BSEClient() as client:
        result = await client.fetch_option_chain(
            "999920", is_index=True
        )

    if result.spot_price is None or not result.data:
        raise RuntimeError("BSE data unavailable")

    now = datetime.now(timezone.utc).isoformat()
    price = float(result.spot_price)
    average = ema9(old_prices(), price)

    spot_row = {
        "timestamp_utc": now,
        "symbol": "SENSEX",
        "spot_price": price,
        "ema9": round(average, 2),
        "source": "BSE via indiaopt"
    }

    with SPOT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(spot_row)

    exists = HISTORY_FILE.exists()
    with HISTORY_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow(spot_row)

    chain_fields = [
        "timestamp_utc", "expiry", "spot_price",
        "strike", "call_oi", "call_coi", "call_ltp",
        "call_iv", "call_vol", "put_oi", "put_coi",
        "put_ltp", "put_iv", "put_vol"
    ]

    with CHAIN.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=chain_fields, extrasaction="ignore"
        )
        writer.writeheader()
        for item in result.data:
            row = item.to_dict()
            row.update({
                "timestamp_utc": now,
                "expiry": str(result.expiry),
                "spot_price": price
            })
            writer.writerow(row)

    print("SENSEX:", price)
    print("EMA9:", average)
    print("Option rows:", len(result.data))

if __name__ == "__main__":
    asyncio.run(main())
          
