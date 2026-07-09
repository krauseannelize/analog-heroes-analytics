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

def test_dim_date_covers_period():
    con = _run_pipeline()
    lo, hi, n = con.execute(
        "select min(date_key), max(date_key), count(*) from dim_date").fetchone()
    assert str(lo) == "2024-01-01" and str(hi) == "2025-12-31"
    assert n == 731  # 2024 is a leap year

def test_dim_product_matches_catalog():
    con = _run_pipeline()
    n = con.execute("select count(*) from dim_product").fetchone()[0]
    import csv
    with open("data/catalog.csv") as f:
        assert n == len(list(csv.DictReader(f)))

def test_dim_geo_has_51_rows():
    con = _run_pipeline()
    assert con.execute("select count(*) from dim_geo").fetchone()[0] == 51

def test_fact_orders_reconciles_with_staging():
    con = _run_pipeline()
    stg_n, stg_rev = con.execute(
        "select count(*), round(sum(item_price - item_promo_discount), 2) "
        "from stg_orders").fetchone()
    fact_n, fact_rev = con.execute(
        "select count(*), round(sum(revenue), 2) from fact_orders").fetchone()
    assert fact_n == stg_n
    assert fact_rev == stg_rev

def test_fact_orders_keys_resolve():
    con = _run_pipeline()
    orphans = con.execute("""
        select count(*) from fact_orders f
        left join dim_product p using (sku)
        left join dim_date d on f.date_key = d.date_key
        left join dim_geo g on f.state_code = g.state_code
        where p.sku is null or d.date_key is null or g.state_code is null
    """).fetchone()[0]
    assert orphans == 0

def test_fba_mart_only_active_skus():
    con = _run_pipeline()
    n = con.execute("select count(*) from mart_fba_economics m "
                    "join dim_product p using (sku) "
                    "where p.lifecycle != 'active'").fetchone()[0]
    assert n == 0

def test_fba_mart_savings_math():
    con = _run_pipeline()
    row = con.execute("""
        select ship_cost_total, fba_total_cost, est_annual_savings
        from mart_fba_economics order by units_total desc limit 1
    """).fetchone()
    ship, fba, savings = row
    assert abs(savings - (ship - fba) / 2) < 0.01  # savings is annualized over 2y

def test_fba_candidates_exist_but_are_minority():
    con = _run_pipeline()
    total, candidates = con.execute(
        "select count(*), sum(case when is_fba_candidate then 1 else 0 end) "
        "from mart_fba_economics").fetchone()
    assert 0 < candidates < total * 0.5

def test_marts_exported():
    _run_pipeline()
    from pathlib import Path
    for name in ["dim_date", "dim_product", "dim_geo", "fact_orders",
                 "mart_fba_economics"]:
        assert Path(f"data/marts/{name}.csv").exists()
