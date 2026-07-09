"""Build the DuckDB database from raw CSVs and export marts.

Usage: uv run python run_pipeline.py
"""
from pathlib import Path

import duckdb

DB = "analog_heroes.duckdb"
EXPORT_PREFIXES = ("dim_", "fact_", "mart_")


def main():
    Path(DB).unlink(missing_ok=True)
    Path(f"{DB}.wal").unlink(missing_ok=True)
    con = duckdb.connect(DB)

    # staging must run before marts (marts read the staging views)
    for phase in ["staging", "marts"]:
        for sql_file in sorted(Path("sql", phase).glob("*.sql")):
            print(f"executing {sql_file}")
            con.execute(sql_file.read_text())

    out = Path("data/marts")
    out.mkdir(parents=True, exist_ok=True)
    tables = [r[0] for r in con.execute(
        "select table_name from information_schema.tables "
        "where table_type = 'BASE TABLE'").fetchall()]
    for t in tables:
        if t.startswith(EXPORT_PREFIXES):
            # order by first column so exports are byte-stable across runs
            con.execute(f"copy (select * from {t} order by 1) to 'data/marts/{t}.csv' (header, delimiter ',')")
            n = con.execute(f"select count(*) from {t}").fetchone()[0]
            print(f"exported {t}: {n} rows")
    con.close()


if __name__ == "__main__":
    main()
