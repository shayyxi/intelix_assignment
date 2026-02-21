from __future__ import annotations

from pathlib import Path

import pytest

from src.intelix_assignment import cli


def test_build_parser_requires_args() -> None:
    parser = cli.build_parser()
    # argparse exits (SystemExit) when required args are missing
    with pytest.raises(SystemExit):
        parser.parse_args([])


def test_run_success(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Arrange: create fake input files
    exe = tmp_path / "sample.exe"
    word = tmp_path / "sample.docx"
    pdf = tmp_path / "sample.pdf"
    exe.write_bytes(b"x")
    word.write_bytes(b"x")
    pdf.write_bytes(b"x")

    outdir = tmp_path / "reports"

    # Avoid writing to real stdout formatting noise
    monkeypatch.setattr(cli, "configure_logging", lambda: None)

    # Track calls
    called_submit: list[Path] = []
    called_write: list[Path] = []
    called_ensure: list[tuple[Path, str]] = []

    # We don't raise, files are considered valid in this test.
    def fake_ensure(p: Path, label: str) -> None:
        called_ensure.append((p, label))

    monkeypatch.setattr(cli, "ensure_file_exists", fake_ensure)

    class FakeClient:
        def __init__(self, cfg) -> None:
            self.cfg = cfg

        def submit_static_file(self, file_path: Path):
            called_submit.append(file_path)
            return {"ok": True, "name": file_path.name}

    monkeypatch.setattr(cli, "IntelixClient", FakeClient)

    def fake_write(report, out_path: Path) -> None:
        called_write.append(out_path)

    monkeypatch.setattr(cli, "write_report_txt", fake_write)

    argv = [
        "--region",
        "de",
        "--exe",
        str(exe),
        "--word",
        str(word),
        "--pdf",
        str(pdf),
        "--outdir",
        str(outdir),
    ]

    # Act
    rc = cli.run(argv)

    # Assert
    assert rc == 0

    assert [p.name for p in called_submit] == ["sample.exe", "sample.docx", "sample.pdf"]

    assert [p.name for p in called_write] == [
        "windows_exe_report.txt",
        "word_report.txt",
        "pdf_report.txt",
    ]

    assert [label for _, label in called_ensure] == ["EXE file", "Word file", "PDF file"]


def test_run_failure_returns_1(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Arrange: disable real logging setup
    monkeypatch.setattr(cli, "configure_logging", lambda: None)

    # Force file validation to fail
    def fail(_p: Path, _label: str) -> None:
        raise FileNotFoundError("missing")

    monkeypatch.setattr(cli, "ensure_file_exists", fail)

    # Act
    rc = cli.run(
        [
            "--exe",
            str(tmp_path / "no.exe"),
            "--word",
            str(tmp_path / "no.docx"),
            "--pdf",
            str(tmp_path / "no.pdf"),
        ]
    )

    # Assert
    assert rc == 1


def test_main_exits_with_code(monkeypatch: pytest.MonkeyPatch) -> None:
    # main() calls SystemExit(run(...)), so we patch run to a known code
    monkeypatch.setattr(cli, "run", lambda _argv: 7)

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 7
