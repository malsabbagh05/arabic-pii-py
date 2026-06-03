"""Evaluation corpus portability regressions."""

from __future__ import annotations

import json

from apii import default_pipeline
from apii.evaluate import evaluate


def test_evaluate_reads_utf8_gold_and_normalizes_crlf_offsets(tmp_path):
    root = tmp_path
    (root / "corpus").mkdir()
    (root / "gold").mkdir()

    lf_text = ("x\n" * 10) + "email a@b.ae\n"
    crlf_text = lf_text.replace("\n", "\r\n")
    (root / "corpus" / "case.txt").write_bytes(crlf_text.encode("utf-8"))

    email = "a@b.ae"
    start = lf_text.encode("utf-8").index(email.encode("utf-8"))
    row = {
        "file": "case.txt",
        "start": start,
        "end": start + len(email.encode("utf-8")),
        "kind": "EMAIL",
        "text": email + " \u0641",
    }
    (root / "gold" / "case.jsonl").write_text(
        json.dumps(row, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    res = evaluate(default_pipeline(enable_ner=False), root=root)

    assert res.by_kind["EMAIL"].tp == 1
    assert res.by_kind["EMAIL"].fn == 0
