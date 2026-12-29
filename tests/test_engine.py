# -*- coding: utf-8 -*-
"""tests/test_engine.py — 공개판정 규칙 엔진 단위 시험 (python3 -m unittest)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import engine_py as eng  # noqa: E402

DATA = json.loads((ROOT / "data" / "cases.json").read_text(encoding="utf-8"))
SECS = [
    {"key": "s1", "label": "개인 연락처", "category": "personal"},
    {"key": "s2", "label": "업체 단가", "category": "business"},
    {"key": "s3", "label": "토지 지번", "category": "realestate"},
    {"key": "s4", "label": "사업 개요", "category": "public"},
]


def ans(**kw):
    out = {"q1": "general"}
    for k in ["q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10", "q11", "q12"]:
        out[k] = False
    out.update(kw)
    return out


class TestJudge(unittest.TestCase):
    def test_all_public(self):
        r = eng.judge(ans(), SECS)
        self.assertEqual(r["verdict"], "공개")
        self.assertEqual(r["grounds"], [])
        self.assertEqual(r["redacted"], [])

    def test_personal_only(self):
        r = eng.judge(ans(q7=True), SECS)
        self.assertEqual(r["verdict"], "부분공개")
        self.assertEqual(r["grounds"], ["6"])
        self.assertEqual(r["redacted"], ["s1"])
        self.assertEqual(r["by_section"]["s1"], "6")
        self.assertIsNone(r["by_section"]["s4"])

    def test_personal_proviso_public(self):
        r = eng.judge(ans(q7=True, q9=True), SECS)
        self.assertEqual(r["verdict"], "공개")
        self.assertEqual(r["grounds"], [])
        self.assertEqual(r["redacted"], [])
        self.assertTrue(any("제6호 단서" in n for n in r["notes"]))

    def test_business_proviso_public(self):
        r = eng.judge(ans(q10=True, q11=True), SECS)
        self.assertEqual(r["verdict"], "공개")
        self.assertEqual(r["grounds"], [])
        self.assertTrue(any("제7호 단서" in n for n in r["notes"]))

    def test_business_only(self):
        r = eng.judge(ans(q10=True), SECS)
        self.assertEqual(r["verdict"], "부분공개")
        self.assertEqual(r["grounds"], ["7"])
        self.assertEqual(r["redacted"], ["s2"])

    def test_realestate_only(self):
        r = eng.judge(ans(q12=True), SECS)
        self.assertEqual(r["verdict"], "부분공개")
        self.assertEqual(r["grounds"], ["8"])
        self.assertEqual(r["redacted"], ["s3"])

    def test_personal_business(self):
        r = eng.judge(ans(q7=True, q10=True), SECS)
        self.assertEqual(r["verdict"], "부분공개")
        self.assertEqual(r["grounds"], ["6", "7"])
        self.assertEqual(sorted(r["redacted"]), ["s1", "s2"])

    def test_full_grounds(self):
        for key, code in [("q2", "1"), ("q3", "2"), ("q4", "3"), ("q5", "4"), ("q6", "5")]:
            r = eng.judge(ans(**{key: True}), SECS)
            self.assertEqual(r["verdict"], "비공개", key)
            self.assertEqual(r["grounds"], [code], key)
            self.assertEqual(r["redacted"], ["s1", "s2", "s3", "s4"], key)

    def test_full_with_partial_grounds(self):
        r = eng.judge(ans(q3=True, q7=True), SECS)
        self.assertEqual(r["verdict"], "비공개")
        self.assertEqual(r["grounds"], ["2", "6"])
        self.assertEqual(len(r["redacted"]), 4)

    def test_combination_collapse(self):
        # q7 없이 q8만으로도 제6호 성립
        r = eng.judge(ans(q8=True), SECS)
        self.assertEqual(r["verdict"], "부분공개")
        self.assertEqual(r["grounds"], ["6"])

    def test_naive_baseline(self):
        r = eng.naive_baseline(ans(q7=True), SECS)
        self.assertEqual(r["verdict"], "비공개")
        r2 = eng.naive_baseline(ans(), SECS)
        self.assertEqual(r2["verdict"], "공개")

    def test_questions_12(self):
        self.assertEqual(len(eng.QUESTIONS), 12)
        self.assertEqual(sum(1 for q in eng.QUESTIONS if q["kind"] == "bool"), 11)
        self.assertEqual(len(eng.GROUNDS), 8)


class TestCases(unittest.TestCase):
    def test_32_cases(self):
        self.assertEqual(DATA["meta"]["count"], 32)
        self.assertEqual(len(DATA["cases"]), 32)
        dist = {}
        for c in DATA["cases"]:
            dist[c["expert"]["verdict"]] = dist.get(c["expert"]["verdict"], 0) + 1
        self.assertEqual(dist, {"공개": 10, "부분공개": 15, "비공개": 7})

    def test_engine_matches_expert(self):
        for c in DATA["cases"]:
            got = eng.judge(c["answers"], c["sections"])
            self.assertEqual(got["verdict"], c["expert"]["verdict"], c["id"])
            self.assertEqual(got["grounds"], sorted(c["expert"]["grounds"], key=int), c["id"])
            self.assertEqual(sorted(got["redacted"]), sorted(c["expert"]["redacted"]), c["id"])

    def test_sections_have_labels(self):
        for c in DATA["cases"]:
            self.assertGreaterEqual(len(c["sections"]), 1, c["id"])
            for s in c["sections"]:
                self.assertIn(s["category"], ("public", "personal", "business", "realestate"))

    def test_expert_grounds_are_valid_articles(self):
        for c in DATA["cases"]:
            for g in c["expert"]["grounds"]:
                self.assertIn(g, eng.GROUNDS)
                self.assertIn("제9조 제1항", eng.GROUNDS[g]["label"])


if __name__ == "__main__":
    unittest.main()
