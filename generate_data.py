"""Generate all raw data for the Analog Heroes pipeline.

Usage: uv run python generate_data.py [--out data/raw] [--lines 25000]
"""
import argparse
import csv
from pathlib import Path

from generator.catalog import write_catalog
from generator.fees import write_fee_reference
from generator.orders import generate_orders, RAW_COLUMNS

GROWTH = 1.12  # YoY, per design


def _write(path, lines):
    with Path(path).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RAW_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--lines", type=int, default=25000,
                    help="order lines for 2024; 2025 gets 12%% more")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    write_catalog("data/catalog.csv")
    write_fee_reference("data/reference/fba_fee_reference.csv")

    y24 = generate_orders(seed=42, year=2024, n_lines=args.lines)
    y25 = generate_orders(seed=42, year=2025,
                          n_lines=int(args.lines * GROWTH))
    _write(out / "orders_2024.csv", y24)
    _write(out / "orders_2025.csv", y25)
    _write(out / "sample_orders.csv", y24[:200])
    print(f"wrote {len(y24)} + {len(y25)} order lines to {out}/")


if __name__ == "__main__":
    main()
