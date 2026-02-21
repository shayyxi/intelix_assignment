"""
Input/output utility functions for the Intelix Static Analysis client.

This module contains small, focused helper functions responsible for:
- Validating input file paths
- Writing analysis reports to disk in the required format

These utilities are intentionally kept separate from networking and CLI logic
to maintain clear separation of concerns.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any


def ensure_file_exists(p: Path, label: str) -> None:
    """
    Validate that a given path exists and refers to a regular file.

    This function is used to validate user-supplied file paths before attempting
    submission to the Intelix API.

    Args:
        p (Path): Path to validate.
        label (str): Human-readable label used in error messages
            (e.g: "EXE file", "PDF file").

    Raises:
        FileNotFoundError: If the path does not exist or is not a file.
    """
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"{label} does not exist or is not a file: {p}")


def write_report_txt(report: Mapping[str, Any], out_path: Path) -> None:
    """
    Write an Intelix analysis report to a `.txt` file.

    The report content is JSON, but the file is saved with a `.txt` extension
    to comply with the assignment requirements.

    The output directory is created automatically if it does not exist.

    Args:
        report (Mapping[str, Any]): Analysis report returned by the Intelix API.
        out_path (Path): Destination file path for the report.

    Raises:
        OSError: If the file cannot be written to disk.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
