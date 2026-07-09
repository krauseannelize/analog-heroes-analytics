import csv
import subprocess
from pathlib import Path

def test_generate_data_writes_all_outputs(tmp_path):
    result = subprocess.run(
        ["uv", "run", "python", "generate_data.py", "--out", str(tmp_path),
         "--lines", "1000"],
        capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    y24 = list(csv.DictReader((tmp_path / "orders_2024.csv").open()))
    y25 = list(csv.DictReader((tmp_path / "orders_2025.csv").open()))
    sample = list(csv.DictReader((tmp_path / "sample_orders.csv").open()))
    assert len(y24) == 1000
    assert len(y25) == 1120  # 12% growth
    assert len(sample) == 200
