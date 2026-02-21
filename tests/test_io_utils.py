import json
from pathlib import Path

import pytest

from src.intelix_assignment.io_utils import ensure_file_exists, write_report_txt


def test_ensure_file_exists_raises(tmp_path: Path):
    missing = tmp_path / "nope.bin"
    with pytest.raises(FileNotFoundError):
        ensure_file_exists(missing, "missing")


def test_write_report_txt(tmp_path: Path):
    report = {"hello": "world", "n": 1}
    out = tmp_path / "reports" / "r.txt"
    write_report_txt(report, out)

    assert out.exists()
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded == report
