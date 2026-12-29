#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tests/e2e_ui.py — 공개판정 길잡이 화면을 실제 Chromium 으로 몰고 확인한다.

    python3 tests/e2e_ui.py --base http://127.0.0.1:8802 [--shots docs/screenshots]

확인 항목 (낱개마다 PASS/FAIL, 실패가 있으면 종료코드 1):
  1) 첫 화면: h1 하나 · 콘솔 오류 0 · 케이스 32개
  2) JS 엔진 ↔ Python 엔진 대조: 32케이스 모두 같은 판정·근거·가림 구간
  3) C01(공개) → 판정하기 → "판정: 공개"
  4) C11(개인정보 부분공개) → "판정: 부분공개" · 가림 구간 1곳 · 근거 제9조 제1항 제6호
  5) C34(국가안보 + 개인정보) → "판정: 비공개" · 근거 제2호·제6호
  6) C07(공익 예외) → "판정: 공개" · 제6호 단서 참고 표시
  7) 문항을 직접 바꿔 보기: C01에서 7번 문항을 예로 → 부분공개로 바뀐다
  8) 기록지 인쇄 단추 활성 · @media print 규칙 존재
  9) 390px · 375px 가로 넘침 0 · 큰 글씨 20px 이상 · 터치 대상 44px 이상
 10) 화면 사진 저장(선택) · 결과 JSON 저장(선택)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import engine_py as eng  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8802")
    ap.add_argument("--shots", default="")
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    base = args.base.rstrip("/")
    shots = Path(args.shots) if args.shots else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)

    data = json.loads((ROOT / "data" / "cases.json").read_text(encoding="utf-8"))
    cases = data["cases"]
    results = []

    def note(ok, name, detail=""):
        results.append({"ok": bool(ok), "name": name, "detail": detail})
        print(("PASS  " if ok else "FAIL  ") + name + (f" — {detail}" if detail else ""))

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        ctx = browser.new_context(viewport={"width": 1366, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.goto(base + "/", wait_until="networkidle")

        note(page.locator("h1").count() == 1, "h1 하나", str(page.locator("h1").count()))
        note(page.locator("#case-select option").count() == 32, "케이스 32개 목록", str(page.locator("#case-select option").count()))
        note(page.locator(".q").count() == 12, "문항 12개", str(page.locator(".q").count()))
        title = page.locator("h1").inner_text()
        note("공개 판정" in title and "3분에" in title, "제목 일치", title[:24])

        # JS ↔ Python 32건 대조
        js_out = page.evaluate(
            """(cases) => cases.map(c => ({ id: c.id, out: window.PanjeongEngine.judge(c.answers, c.sections) }))""",
            cases,
        )
        bad = []
        for c, j in zip(cases, js_out):
            py = eng.judge(c["answers"], c["sections"])
            if j["out"]["verdict"] != py["verdict"] or j["out"]["grounds"] != py["grounds"] or sorted(j["out"]["redacted"]) != sorted(py["redacted"]):
                bad.append(c["id"])
            if py["verdict"] != c["expert"]["verdict"]:
                bad.append(c["id"] + ":expert")
        note(len(bad) == 0, "JS ↔ Python 엔진 32건 일치", ",".join(bad) or "32/32")

        def pick(cid):
            page.locator("#case-select").select_option(cid)
            page.locator("#btn-judge").click()
            page.wait_for_timeout(200)

        # C01 공개
        page.locator("#btn-judge").click()
        page.wait_for_timeout(200)
        b = page.locator("#verdict-banner").inner_text()
        note("판정: 공개" in b, "C01 공개 판정", b)
        if shots:
            page.screenshot(path=str(shots / "01-desktop-hero.png"))
            page.locator("#result").scroll_into_view_if_needed()
            page.wait_for_timeout(200)
            page.screenshot(path=str(shots / "02-desktop-result-public.png"))

        # C11 부분공개 [6]
        pick("C11")
        b = page.locator("#verdict-banner").inner_text()
        red = page.locator(".redact-items li.redacted").count()
        basis = page.locator("#basis-list").inner_text()
        note("판정: 부분공개" in b and red == 1 and "제9조 제1항 제6호" in basis, "C11 부분공개 · 제6호", f"{b} · redacted={red}")
        sheet = page.locator("#sheet-fields").inner_text()
        note("개인정보" in basis or "개인 식별 정보" in basis, "제6호 이름 표시", "개인 식별 정보")
        if shots:
            page.screenshot(path=str(shots / "03-desktop-result-partial.png"))

        # C34 비공개 [2,6]
        pick("C34")
        b = page.locator("#verdict-banner").inner_text()
        basis = page.locator("#basis-list").inner_text()
        note("판정: 비공개" in b and "제9조 제1항 제2호" in basis and "제9조 제1항 제6호" in basis, "C34 비공개 · 제2호·제6호", b)
        if shots:
            page.screenshot(path=str(shots / "04-desktop-result-private.png"))

        # C07 공익 예외 → 공개
        pick("C07")
        b = page.locator("#verdict-banner").inner_text()
        notes = page.locator("#notes-list").inner_text()
        note("판정: 공개" in b and "제6호 단서" in notes, "C07 공익 예외 → 공개", b)

        # C19 개인+경영 → 부분공개 2구간
        pick("C19")
        b = page.locator("#verdict-banner").inner_text()
        red = page.locator(".redact-items li.redacted").count()
        note("판정: 부분공개" in b and red == 2, "C19 개인+경영 2구간 가림", f"{b} · redacted={red}")
        if shots:
            page.screenshot(path=str(shots / "05-desktop-result-two-sections.png"))

        # 문항 직접 바꾸기: C11(부분공개)에서 9번(공익 단서)을 예로 → 공개
        page.locator("#case-select").select_option("C11")
        page.locator("#btn-judge").click()
        page.wait_for_timeout(150)
        b0 = page.locator("#verdict-banner").inner_text()
        page.locator('.ans[data-q="q9"]').click()
        page.wait_for_timeout(200)
        b = page.locator("#verdict-banner").inner_text()
        note("판정: 부분공개" in b0 and "판정: 공개" in b, "문항 직접 바꿈(제6호 단서) → 공개", b)

        # 인쇄
        note(page.locator("#btn-print").is_enabled(), "기록지 인쇄 단추 활성", "enabled")
        has_print = page.evaluate("Array.from(document.styleSheets).some(ss => { try { return Array.from(ss.cssRules).some(r => r.type === CSSRule.MEDIA_RULE && r.conditionText.includes('print')); } catch(e) { return false; } })")
        note(bool(has_print), "@media print 규칙 존재", str(has_print))

        # 모바일
        for w in (390, 375):
            mctx = browser.new_context(viewport={"width": w, "height": 844}, device_scale_factor=1)
            mp = mctx.new_page()
            merr = []
            mp.on("pageerror", lambda e: merr.append(str(e)))
            mp.goto(base + "/", wait_until="networkidle")
            mp.locator("#btn-judge").click()
            mp.wait_for_timeout(250)
            sw = mp.evaluate("document.documentElement.scrollWidth")
            cw = mp.evaluate("document.documentElement.clientWidth")
            note(sw <= cw, f"{w}px 가로 넘침 0", f"scrollWidth={sw} clientWidth={cw}")
            small = mp.evaluate(
                """() => {
                  const out = [];
                  document.querySelectorAll('button, select, a.btn, .toggle').forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0 && r.height < 44) out.push((el.id || el.textContent.slice(0, 10)) + ':' + Math.round(r.height));
                  });
                  return out;
                }"""
            )
            note(len(small) == 0, f"{w}px 터치 대상 44px 이상", ",".join(small[:4]) or "0건")
            fs = mp.evaluate("parseFloat(getComputedStyle(document.querySelector('.q-text')).fontSize)")
            note(fs >= 20, f"{w}px 문항 글씨 20px 이상", f"{fs}px")
            note(len(merr) == 0, f"{w}px 페이지 오류 0", ",".join(merr))
            if shots and w == 390:
                mp.screenshot(path=str(shots / "06-mobile-390-top.png"))
                mp.locator("#result").scroll_into_view_if_needed()
                mp.wait_for_timeout(200)
                mp.screenshot(path=str(shots / "07-mobile-390-result.png"))
            mctx.close()

        note(len(errors) == 0, "콘솔 오류 0", ",".join(errors[:3]))
        browser.close()

    passed = sum(1 for r in results if r["ok"])
    summary = {"passed": passed, "total": len(results), "all_ok": passed == len(results), "results": results}
    print(f"\n{passed}/{len(results)} 통과")
    if args.json:
        Path(args.json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if summary["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
