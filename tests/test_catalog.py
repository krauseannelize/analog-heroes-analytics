import random
from generator.catalog import build_journals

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
