import random
import csv
from generator.catalog import build_journals, build_catalog, write_catalog

def test_journal_count_matches_design():
    rows = build_journals(random.Random(42))
    assert 400 <= len(rows) <= 440  # design: ~420 of 480 possible combos

def test_journal_skus_unique_and_snake_case():
    rows = build_journals(random.Random(42))
    skus = [r["sku"] for r in rows]
    assert len(skus) == len(set(skus))
    assert all(s == s.lower() and " " not in s for s in skus)

def test_journal_prices_in_design_range():
    rows = build_journals(random.Random(42))
    assert all(14.0 <= r["price"] <= 22.0 for r in rows)

def test_journal_unit_cost_below_price():
    rows = build_journals(random.Random(42))
    assert all(0 < r["unit_cost"] < r["price"] * 0.5 for r in rows)

def test_deterministic():
    a = build_journals(random.Random(42))
    b = build_journals(random.Random(42))
    assert a == b


def test_total_catalog_size():
    rows = build_catalog(seed=42)
    assert 660 <= len(rows) <= 740  # design: ~700 SKUs

def test_hero_line_share():
    rows = build_catalog(seed=42)
    journals = [r for r in rows if r["category"] == "journals"]
    assert 0.55 <= len(journals) / len(rows) <= 0.65

def test_category_count():
    rows = build_catalog(seed=42)
    cats = {r["category"] for r in rows}
    assert len(cats) >= 14

def test_some_skus_discontinued_with_dates():
    rows = build_catalog(seed=42)
    disc = [r for r in rows if r["lifecycle"] == "discontinued"]
    assert 20 <= len(disc) <= 45
    assert all(r["discontinue_date"].startswith(("2024", "2025")) for r in disc)

def test_no_trademarks():
    rows = build_catalog(seed=42)
    banned = {"minecraft", "fortnite", "pokemon", "zelda", "disney", "marvel"}
    for r in rows:
        assert not any(b in r["product_name"].lower() for b in banned)

def test_write_catalog(tmp_path):
    out = tmp_path / "catalog.csv"
    write_catalog(out, seed=42)
    rows = list(csv.DictReader(out.open()))
    assert len(rows) == len(build_catalog(seed=42))

def test_all_skus_globally_unique():
    rows = build_catalog(seed=42)
    skus = [r["sku"] for r in rows]
    assert len(skus) == len(set(skus))
