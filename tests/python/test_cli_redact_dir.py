"""CLI coverage for redact-dir options that do not require a vault."""

from __future__ import annotations

import pytest

typer_testing = pytest.importorskip("typer.testing")

from apii.cli import app  # noqa: E402

runner = typer_testing.CliRunner()


def test_redact_dir_honors_redact_kinds(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "case.txt").write_text("phone 0501234567 email a@b.ae")
    out_dir = tmp_path / "out"

    result = runner.invoke(
        app,
        [
            "redact-dir",
            str(src),
            "--out-dir",
            str(out_dir),
            "--ext",
            "txt",
            "--secret",
            "k",
            "--no-ner",
            "--redact-kinds",
            "PHONE",
        ],
    )

    assert result.exit_code == 0, result.output
    redacted = next(out_dir.glob("*.txt")).read_text()
    assert "0501234567" not in redacted
    assert "PHONE_" in redacted
    assert "a@b.ae" in redacted
    assert "EMAIL_" not in redacted
