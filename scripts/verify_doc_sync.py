#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_doc_sync.py — reports/benchmark.json 의 숫자와 문서(README·BENCHMARK_REPORT·EVIDENCE·index.html)를 대조한다.

    python3 scripts/verify_doc_sync.py --gate     # 어긋나면 종료코드 1, 맞으면 "어긋남 0"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args()

    r = json.loads((ROOT / "reports" / "benchmark.json").read_text(encoding="utf-8"))
    b, a, d = r["systems"]["before"], r["systems"]["after"], r["deltas"]
    tokens = [
        f"{r['meta']['cases']}건", f"{b['verdict_accuracy_pct']}%", f"{a['verdict_accuracy_pct']}%",
        f"{b['grounds_accuracy_pct']}%", f"{a['grounds_accuracy_pct']}%",
        f"{b['section_redaction']['f1']}", f"{a['section_redaction']['f1']}",
        f"{b['time_min']}분", f"{a['time_min']}분", f"{d['time_saved_min']}분",
        f"{d['time_reduction_pct']}%", f"{d['time_ratio']}배", f"{d['verdict_accuracy_gain_pct']}%p",
    ]
    verdict_tokens = []
    for v in ("공개", "부분공개", "비공개"):
        verdict_tokens.append(f"{b['by_verdict'][v]['ok']}/{b['by_verdict'][v]['total']}")
        verdict_tokens.append(f"{a['by_verdict'][v]['ok']}/{a['by_verdict'][v]['total']}")

    problems = []
    for name in ("README.md", "BENCHMARK_REPORT.md", "EVIDENCE.md", "index.html"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for tok in tokens:
            if tok not in text:
                problems.append(f"{name}: '{tok}' 없음")
        for tok in verdict_tokens:
            if tok not in text:
                problems.append(f"{name}: '{tok}' 없음")
        for v in ("공개", "부분공개", "비공개"):
            if v not in text:
                problems.append(f"{name}: 판정 이름 '{v}' 없음")

    for p in problems:
        print("FAIL " + p)
    print(f"어긋남 {len(problems)}")
    if args.gate:
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
