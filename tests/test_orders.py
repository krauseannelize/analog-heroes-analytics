import datetime as dt
from collections import Counter
from generator.orders import generate_orders, RAW_COLUMNS

def _lines(year=2024, n=6000):
    return generate_orders(seed=42, year=year, n_lines=n)

def test_line_count_and_columns():
    lines = _lines()
    assert len(lines) == 6000
    assert set(lines[0].keys()) == set(RAW_COLUMNS)

def test_dates_within_year():
    lines = _lines()
    dates = [dt.datetime.strptime(l["purchase-date"], "%Y-%m-%dT%H:%M:%S")
             for l in lines]
    assert min(dates).year == 2024 and max(dates).year == 2024

def test_q4_spike():
    months = Counter(dt.datetime.strptime(l["purchase-date"],
                     "%Y-%m-%dT%H:%M:%S").month for l in _lines())
    feb, nov, dec = months[2], months[11], months[12]
    assert nov > feb * 1.5
    assert dec > feb * 2.2

def test_quantities_mostly_one():
    qty = Counter(int(l["quantity-shipped"]) for l in _lines())
    assert qty[1] / sum(qty.values()) > 0.8
    assert max(qty) <= 3

def test_channel_is_mfn_only():
    assert {l["fulfillment-channel"] for l in _lines()} == {"MFN"}

def test_pii_is_fake():
    lines = _lines(n=500)
    assert all(l["buyer-email"].endswith("@example.com") for l in lines)
    assert all(l["buyer-name"].startswith("Buyer ") for l in lines)

def test_no_sales_after_discontinuation():
    from generator.catalog import build_catalog
    disc = {r["sku"]: r["discontinue_date"]
            for r in build_catalog(seed=42) if r["lifecycle"] == "discontinued"}
    for l in generate_orders(seed=42, year=2025, n_lines=6000):
        if l["sku"] in disc:
            assert l["purchase-date"][:10] <= disc[l["sku"]]

def test_deterministic():
    assert _lines(n=1000) == _lines(n=1000)
