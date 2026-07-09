import csv
from pathlib import Path
from generator.fees import (
    classify_size_tier, FULFILLMENT_FEES,
    STORAGE_RATE_STANDARD, STORAGE_RATE_Q4, write_fee_reference,
)

def test_small_standard_boundaries():
    # light and thin: sticker sheet
    assert classify_size_tier(40, 21.0, 14.0, 0.3) == "small_standard"
    # too thick for small standard even though light: A5 journal
    assert classify_size_tier(280, 21.0, 14.8, 1.5) == "large_standard_1"

def test_weight_tiers():
    assert classify_size_tier(500, 30.0, 21.0, 2.0) == "large_standard_2"
    assert classify_size_tier(1000, 30.0, 21.0, 3.0) == "large_standard_3"
    assert classify_size_tier(1500, 30.0, 21.0, 4.0) == "large_standard_4"

def test_every_tier_has_a_fee():
    assert set(FULFILLMENT_FEES) == {
        "small_standard", "large_standard_1", "large_standard_2",
        "large_standard_3", "large_standard_4",
    }
    assert all(fee > 0 for fee in FULFILLMENT_FEES.values())

def test_q4_storage_costs_more():
    assert STORAGE_RATE_Q4 > STORAGE_RATE_STANDARD

def test_write_fee_reference(tmp_path):
    out = tmp_path / "fees.csv"
    write_fee_reference(out)
    rows = list(csv.DictReader(out.open()))
    assert len(rows) == 5
    assert set(rows[0].keys()) == {"size_tier", "fulfillment_fee",
                                   "storage_rate_standard", "storage_rate_q4"}
