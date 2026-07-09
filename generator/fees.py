"""Simplified FBA fee model: standard size tiers only.

Deliberate simplifications (documented in README): no long-term storage
penalties, no returns processing, no oversize tiers, no dimensional weight.
Rates are fictional but plausible for the 2024-2025 period.
"""
import csv
from pathlib import Path

# max weight (g) per large-standard tier, checked in order
_LARGE_TIERS = [
    (450, "large_standard_1"),
    (900, "large_standard_2"),
    (1350, "large_standard_3"),
]

FULFILLMENT_FEES = {
    "small_standard": 3.50,
    "large_standard_1": 4.20,
    "large_standard_2": 5.40,
    "large_standard_3": 6.10,
    "large_standard_4": 7.20,
}

STORAGE_RATE_STANDARD = 0.85  # USD per cubic foot per month, Jan-Sep
STORAGE_RATE_Q4 = 2.40        # USD per cubic foot per month, Oct-Dec


def classify_size_tier(weight_g, l_cm, w_cm, h_cm):
    if weight_g <= 450 and l_cm <= 38 and w_cm <= 30 and h_cm < 1.5:
        return "small_standard"
    for max_g, tier in _LARGE_TIERS:
        if weight_g <= max_g:
            return tier
    return "large_standard_4"


def write_fee_reference(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["size_tier", "fulfillment_fee",
                    "storage_rate_standard", "storage_rate_q4"])
        for tier, fee in FULFILLMENT_FEES.items():
            w.writerow([tier, fee, STORAGE_RATE_STANDARD, STORAGE_RATE_Q4])
