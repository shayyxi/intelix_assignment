"""
Command-line interface for submitting files to SophosLabs Intelix Static Analysis.

This module is responsible for:
- Parsing command-line arguments
- Configuring logging
- Validating input files
- Orchestrating submission of files to the Intelix API
- Writing analysis reports to disk

All activity and error information is written to standard output.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .client import IntelixClient
from .config import IntelixConfig
from .io_utils import ensure_file_exists, write_report_txt


def build_parser() -> argparse.ArgumentParser:
    """
    Build and return the argument parser for the CLI.

    Returns:
        argparse.ArgumentParser: Configured argument parser with all supported options.
    """
    p = argparse.ArgumentParser(
        description="Submit 3 files to SophosLabs Intelix Static Analysis API."
    )
    p.add_argument(
        "--region", default="de", help="Intelix region subdomain (e.g., de, us). Default: de"
    )
    p.add_argument("--exe", required=True, type=Path, help="Path to a Windows executable (.exe)")
    p.add_argument("--word", required=True, type=Path, help="Path to a Word document (.docx/.doc)")
    p.add_argument("--pdf", required=True, type=Path, help="Path to a PDF document (.pdf)")
    p.add_argument(
        "--outdir", default=Path("reports"), type=Path, help="Output directory for .txt reports"
    )
    p.add_argument("--timeout", default=60, type=int, help="HTTP timeout seconds (default 60)")
    p.add_argument(
        "--poll-interval", default=5, type=int, help="Polling interval seconds (default 5)"
    )
    p.add_argument(
        "--max-poll", default=20 * 60, type=int, help="Max polling seconds (default 1200)"
    )
    return p


def configure_logging() -> None:
    """
    Configure logging to standard output.

    Logs include timestamps, log level, and message content.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def run(argv: list[str]) -> int:
    """
    Execute the CLI workflow.

    This function:
    - Parses arguments
    - Enables Logging
    - Validates input files
    - Initializes the Intelix client
    - Submits files for static analysis
    - Writes analysis reports to disk

    Args:
        argv (list[str]): Command-line arguments (excluding program name).

    Returns:
        int: Exit code (0 for success, non-zero for failure).
    """
    args = build_parser().parse_args(argv)
    configure_logging()

    try:
        ensure_file_exists(args.exe, "EXE file")
        ensure_file_exists(args.word, "Word file")
        ensure_file_exists(args.pdf, "PDF file")

        cfg = IntelixConfig(
            region=args.region,
            timeout_seconds=args.timeout,
            poll_interval_seconds=args.poll_interval,
            max_poll_seconds=args.max_poll,
        )
        client = IntelixClient(cfg)

        jobs = [
            ("windows_exe_report.txt", args.exe),
            ("word_report.txt", args.word),
            ("pdf_report.txt", args.pdf),
        ]

        for out_name, path in jobs:
            logging.info("=== Processing: %s ===", path.name)
            report = client.submit_static_file(path)
            out_path = args.outdir / out_name
            write_report_txt(report, out_path)
            logging.info("Saved report: %s", out_path)

        logging.info("All done.")
        return 0

    except Exception as e:
        logging.error("FAILED: %s", e, exc_info=True)
        return 1


def main() -> None:
    """
    Program entry point.

    Exits the process with the return code produced by the CLI runner.
    """
    raise SystemExit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
