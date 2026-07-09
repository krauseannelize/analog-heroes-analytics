import csv
from pathlib import Path

STATES = Path("data/reference/us_states.csv")

def load_states():
    with STATES.open() as f:
        return list(csv.DictReader(f))

def test_states_file_shape():
    rows = load_states()
    assert len(rows) == 51  # 50 states + DC
    assert set(rows[0].keys()) == {"state_code", "state_name", "region", "pop_weight"}

def test_pop_weights_sum_to_one():
    rows = load_states()
    total = sum(float(r["pop_weight"]) for r in rows)
    assert abs(total - 1.0) < 0.001

def test_regions_are_census_regions():
    rows = load_states()
    assert {r["region"] for r in rows} == {"northeast", "midwest", "south", "west"}
