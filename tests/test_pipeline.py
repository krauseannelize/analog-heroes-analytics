import subprocess
import duckdb
from pathlib import Path

PII_FORBIDDEN = {"buyer_email", "buyer_name", "ship_address_1",
                 "tracking_number", "buyer-email", "buyer-name"}

def _run_pipeline():
    r = subprocess.run(["uv", "run", "python", "run_pipeline.py"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return duckdb.connect("analog_heroes.duckdb", read_only=True)

def test_stg_orders_exists_and_is_clean():
    con = _run_pipeline()
    cols = {r[0] for r in con.execute(
        "select column_name from information_schema.columns "
        "where table_name = 'stg_orders'").fetchall()}
    assert cols.isdisjoint(PII_FORBIDDEN)
    assert {"order_line_id", "purchase_ts", "sku", "quantity",
            "item_price", "ship_state"} <= cols
    n = con.execute("select count(*) from stg_orders").fetchone()[0]
    assert n > 40000  # both years present
