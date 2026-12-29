#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""benchmark.py — 가상 문서 32케이스로 before(단순 규칙) vs after(앱 로직)를 실측한다.

    python3 scripts/benchmark.py              # 7회 반복 → reports/benchmark.json
    python3 scripts/benchmark.py --gate --no-write

숫자는 이 스크립트의 출력에서만 나온다. 내부 시나리오 실측이며 실사용자 수가 아니다.
소요 시간은 TIME_MODEL(가정)로 계산한 모델값이다.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import engine_py as eng  # noqa: E402

TIME_MODEL = {
    "before": [
        {"label": "법령·유사 사례 확인", "minutes": 60},
        {"label": "문서 전체 검토·판정 초안 작성", "minutes": 150},
        {"label": "결재·판정 기록지 정리", "minutes": 30},
    ],
    "after": [
        {"label": "12문항 체크", "minutes": 2},
        {"label": "판정 확인·기록지 출력", "minutes": 1},
    ],
    "note": "문항별 분은 가정한 모델값이다(실제 기록연구사 업무를 초시계로 잰 값 아님).",
}
REPEAT = 7


def load_cases():
    return json.loads((ROOT / "data" / "cases.json").read_text(encoding="utf-8"))


def evaluate_case(case, which):
    answers, sections = case["answers"], case["sections"]
    pred = eng.judge(answers, sections) if which == "after" else eng.naive_baseline(answers, sections)
    expert = case["expert"]
    return {
        "id": case["id"], "doc_type": case["doc_type"],
        "expert_verdict": expert["verdict"], "pred_verdict": pred["verdict"],
        "verdict_ok": pred["verdict"] == expert["verdict"],
        "grounds_ok": sorted(pred["grounds"], key=int) == sorted(expert["grounds"], key=int),
        "pred_redacted": sorted(pred["redacted"]), "expert_redacted": sorted(expert["redacted"]),
    }


def run_once(data):
    cases = data["cases"]
    out = {}
    for which in ("before", "after"):
        rows = [evaluate_case(c, which) for c in cases]
        n = len(rows)
        verdict_ok = sum(r["verdict_ok"] for r in rows)
        grounds_ok = sum(r["grounds_ok"] for r in rows)
        by_verdict = {}
        for v in ("공개", "부분공개", "비공개"):
            sub = [r for r in rows if r["expert_verdict"] == v]
            by_verdict[v] = {"total": len(sub), "ok": sum(r["verdict_ok"] for r in sub)}
        f1 = eng.section_f1([r["pred_redacted"] for r in rows], [r["expert_redacted"] for r in rows])
        out[which] = {
            "verdict_ok": verdict_ok, "verdict_accuracy_pct": round(100.0 * verdict_ok / n, 1),
            "grounds_ok": grounds_ok, "grounds_accuracy_pct": round(100.0 * grounds_ok / n, 1),
            "section_redaction": f1, "by_verdict": by_verdict, "rows": rows,
        }
    return out


def minutes(key):
    return round(sum(x["minutes"] for x in TIME_MODEL[key]), 1)


def build_report():
    data = load_cases()
    runs = [run_once(data) for _ in range(REPEAT)]
    first = runs[0]
    identical = all(r == first for r in runs)
    b, a = first["before"], first["after"]
    bmin, amin = minutes("before"), minutes("after")
    n = data["meta"]["count"]
    report = {
        "schema": "benchmark-report.v1",
        "project": "gonggae-panjeong",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "meta": {
            "cases": n, "sections": sum(len(c["sections"]) for c in data["cases"]),
            "repeat_runs": REPEAT, "identical_across_runs": identical,
            "note": "가상 문서 32건 내부 실측 — 실사용자 수 아님. 소요 시간은 TIME_MODEL 가정에 따른 모델값. 법률 자문 아님.",
        },
        "systems": {
            "before": {
                "label": "단순 규칙 — 비공개 사유가 하나라도 보이면 문서 전체 비공개",
                "verdict_ok": b["verdict_ok"], "verdict_accuracy_pct": b["verdict_accuracy_pct"],
                "grounds_ok": b["grounds_ok"], "grounds_accuracy_pct": b["grounds_accuracy_pct"],
                "section_redaction": b["section_redaction"], "by_verdict": b["by_verdict"],
                "time_min": bmin,
            },
            "after": {
                "label": "공개판정 길잡이 — 12문항 → 판정·근거 호·가림 구간·기록지",
                "verdict_ok": a["verdict_ok"], "verdict_accuracy_pct": a["verdict_accuracy_pct"],
                "grounds_ok": a["grounds_ok"], "grounds_accuracy_pct": a["grounds_accuracy_pct"],
                "section_redaction": a["section_redaction"], "by_verdict": a["by_verdict"],
                "time_min": amin,
            },
        },
        "deltas": {
            "verdict_accuracy_gain_pct": round(a["verdict_accuracy_pct"] - b["verdict_accuracy_pct"], 1),
            "time_saved_min": round(bmin - amin, 1),
            "time_reduction_pct": round(100.0 * (bmin - amin) / bmin, 1),
            "time_ratio": round(bmin / amin, 1) if amin else None,
        },
        "time_model": TIME_MODEL,
        "grounds_table": {k: {"label": v["label"], "short": v["short"], "text": v["text"], "scope": v["scope"]} for k, v in eng.GROUNDS.items()},
        "rows": {"before": b["rows"], "after": a["rows"]},
    }
    return report


def gate_checks(report):
    b, a = report["systems"]["before"], report["systems"]["after"]
    d = report["deltas"]
    checks = [
        ("케이스 32건", report["meta"]["cases"] == 32, f"{report['meta']['cases']}건"),
        ("after 판정 32/32", a["verdict_ok"] == 32, f"{a['verdict_ok']}/32"),
        ("after 근거 32/32", a["grounds_ok"] == 32, f"{a['grounds_ok']}/32"),
        ("after 가림 F1 1.0", a["section_redaction"]["f1"] == 1.0, str(a["section_redaction"]["f1"])),
        ("before 정확도 < after", b["verdict_accuracy_pct"] < a["verdict_accuracy_pct"], f"{b['verdict_accuracy_pct']}% < {a['verdict_accuracy_pct']}%"),
        ("7회 반복 동일 · 시간 240.0 → 3.0분", report["meta"]["identical_across_runs"] and b["time_min"] == 240.0 and a["time_min"] == 3.0, f"{b['time_min']} → {a['time_min']}분"),
    ]
    ok = all(c[1] for c in checks)
    for name, passed, ev in checks:
        print(("PASS  " if passed else "FAIL  ") + name + (f" — {ev}" if ev else ""))
    print(f"게이트 {sum(1 for c in checks if c[1])}/{len(checks)} · " + ("PASS" if ok else "FAIL"))
    return ok


def print_table(report):
    b, a = report["systems"]["before"], report["systems"]["after"]
    print(f"\n가상 문서 {report['meta']['cases']}건 · 구간 {report['meta']['sections']}개 · {report['meta']['repeat_runs']}회 반복 · 동일 {report['meta']['identical_across_runs']}")
    print(f"{'시스템':<52}{'판정 정확도':>10}{'근거 일치':>9}{'가림 F1':>8}{'소요':>8}")
    for s in (b, a):
        print(f"{s['label']:<52}{s['verdict_accuracy_pct']:>8}%{s['grounds_accuracy_pct']:>8}%{s['section_redaction']['f1']:>8}{s['time_min']:>7}분")
    print("\n판정별 (정답 수, before → after)")
    for v in ("공개", "부분공개", "비공개"):
        print(f"  {v:<6} {b['by_verdict'][v]['ok']}/{b['by_verdict'][v]['total']} → {a['by_verdict'][v]['ok']}/{a['by_verdict'][v]['total']}")
    d = report["deltas"]
    print(f"\n판정 정확도 {d['verdict_accuracy_gain_pct']}%p 향상 · 시간 {d['time_saved_min']}분 절약({d['time_reduction_pct']}% 단축, {d['time_ratio']}배)")
    print("※ 가상 문서 내부 실측, 실사용자 수 아님. 시간은 TIME_MODEL 가정 모델값. 법률 자문 아님.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()
    report = build_report()
    if not args.no_write:
        out = ROOT / "reports" / "benchmark.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {out}")
    print_table(report)
    if args.gate:
        return 0 if gate_checks(report) else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
