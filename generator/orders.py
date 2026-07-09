"""Order-line generator producing Amazon-report-style rows (MFN only)."""
import csv
import datetime as dt
import random
from pathlib import Path

from generator.catalog import build_catalog, DATED_CATEGORIES

RAW_COLUMNS = [
    "amazon-order-id", "merchant-order-id", "purchase-date", "payments-date",
    "shipment-date", "buyer-email", "buyer-name", "sku", "product-name",
    "quantity-shipped", "currency", "item-price", "item-tax",
    "shipping-price", "item-promotion-discount", "ship-promotion-discount",
    "ship-address-1", "ship-city", "ship-state", "ship-postal-code",
    "ship-country", "carrier", "tracking-number", "ship-service-level",
    "fulfillment-channel", "sales-channel",
]

# gifting seasonality: baseline ~1.0, Nov ~2x, Dec ~3x, Feb low
MONTH_WEIGHTS = {1: 1.15, 2: 0.85, 3: 0.90, 4: 1.00, 5: 1.05, 6: 0.95,
                 7: 1.10, 8: 1.10, 9: 0.95, 10: 1.05, 11: 2.00, 12: 3.00}

# resolution seasonality: journals + dated inserts get a new-year boost
RESOLUTION_BOOST = {1: 2.2, 2: 1.2, 12: 1.4}

_CARRIERS = ["USPS", "UPS", "FedEx"]


def _load_state_weights():
    with Path("data/reference/us_states.csv").open() as f:
        rows = list(csv.DictReader(f))
    return [r["state_code"] for r in rows], [float(r["pop_weight"]) for r in rows]


def _sku_month_weight(row, month):
    w = MONTH_WEIGHTS[month]
    if row["category"] in DATED_CATEGORIES or row["category"] == "journals":
        w *= RESOLUTION_BOOST.get(month, 1.0)
    return w


def _sample_datetime(rng, year, month):
    # day-of-month uniform; mild weekend lift via rejection resampling
    while True:
        day = rng.randint(1, [31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30,
                               31, 31, 30, 31, 30, 31][month - 1])
        d = dt.date(year, month, day)
        if d.weekday() >= 5 or rng.random() < 0.82:
            break
    t = dt.time(rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59))
    return dt.datetime.combine(d, t)


def generate_orders(seed=42, year=2024, n_lines=25000):
    rng = random.Random(f"{seed}-{year}")
    catalog = build_catalog(seed=seed)
    states, state_weights = _load_state_weights()

    # heavy-tailed SKU popularity so a minority of SKUs dominates volume
    popularity = {r["sku"]: rng.paretovariate(1.16) for r in catalog}
    by_sku = {r["sku"]: r for r in catalog}
    # SKUs discontinued before this year never enter the pool
    skus = [s for s in popularity
            if not by_sku[s]["discontinue_date"]
            or int(by_sku[s]["discontinue_date"][:4]) >= year]

    lines = []
    buyer_n = (year - 2024) * 10**6  # distinct buyer ids across years
    for i in range(n_lines):
        # sku first, then a month consistent with that sku's seasonality
        sku = rng.choices(skus, weights=[popularity[s] for s in skus], k=1)[0]
        row = by_sku[sku]
        months = list(range(1, 13))
        month = rng.choices(
            months, weights=[_sku_month_weight(row, m) for m in months], k=1)[0]
        purchase = _sample_datetime(rng, year, month)

        # respect a same-year discontinuation date (later years are already
        # excluded from the pool above)
        if row["discontinue_date"]:
            cutoff = dt.datetime.strptime(row["discontinue_date"], "%Y-%m-%d")
            if cutoff.year == year and purchase > cutoff:
                month = rng.randint(1, cutoff.month - 1) \
                    if cutoff.month > 1 else 1
                purchase = _sample_datetime(rng, year, month)
                if purchase > cutoff:
                    purchase = cutoff - dt.timedelta(days=1)

        qty = rng.choices([1, 2, 3], weights=[88, 9, 3], k=1)[0]
        price = round(row["price"] * qty, 2)
        promo = round(rng.choice([0, 0, 0, 0, 0, 0, 0, 0, 0, price * 0.10]), 2)
        buyer_n += 1
        state = rng.choices(states, weights=state_weights, k=1)[0]
        shipment = purchase + dt.timedelta(days=rng.randint(1, 3))

        lines.append({
            "amazon-order-id": f"{rng.randint(100, 116)}-{rng.randint(10**6, 10**7 - 1)}-{rng.randint(10**6, 10**7 - 1)}",
            "merchant-order-id": f"AH-{year}-{i + 1:06d}",
            "purchase-date": purchase.strftime("%Y-%m-%dT%H:%M:%S"),
            "payments-date": purchase.strftime("%Y-%m-%dT%H:%M:%S"),
            "shipment-date": shipment.strftime("%Y-%m-%dT%H:%M:%S"),
            "buyer-email": f"buyer{buyer_n:07d}@example.com",
            "buyer-name": f"Buyer {buyer_n:07d}",
            "sku": sku,
            "product-name": row["product_name"],
            "quantity-shipped": qty,
            "currency": "USD",
            "item-price": price,
            "item-tax": round(price * 0.07, 2),
            "shipping-price": rng.choice([0.0] * 7 + [4.99] * 3),
            "item-promotion-discount": promo,
            "ship-promotion-discount": 0.0,
            "ship-address-1": f"{buyer_n % 999 + 1} Example Street",
            "ship-city": "Sampleville",
            "ship-state": state,
            "ship-postal-code": f"{rng.randint(10000, 99999)}",
            "ship-country": "US",
            "carrier": rng.choice(_CARRIERS),
            "tracking-number": f"FAKE{rng.randint(10**9, 10**10 - 1)}",
            "ship-service-level": "Standard",
            "fulfillment-channel": "MFN",
            "sales-channel": "Amazon.com",
        })
    lines.sort(key=lambda l: l["purchase-date"])
    return lines
