#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_og.py — 공유 카드(OG 이미지 1200×630)를 Chromium 으로 그려 docs/screenshots/og-cover.png 로 저장한다."""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots" / "og-cover.png"

HTML = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1200px; height: 630px; background: #f6f7f4; color: #1c2622;
  font-family: "Noto Sans CJK KR", "Noto Sans KR", sans-serif; padding: 52px 64px 44px;
  display: flex; flex-direction: column; justify-content: space-between; border-left: 22px solid #9a5b1e; }
.eyebrow { display: inline-block; background: #1e3446; color: #f6f7f4; font-weight: 800; font-size: 24px;
  padding: 8px 18px; border-radius: 999px; letter-spacing: .02em; width: fit-content; }
h1 { font-family: "Noto Serif CJK KR", "Noto Serif KR", serif; font-size: 56px; line-height: 1.24; letter-spacing: -.02em; margin-top: 26px; }
h1 em { font-style: normal; color: #9a5b1e; }
.sub { font-size: 29px; font-weight: 700; color: #2c4f68; margin-top: 18px; }
.nums { display: flex; gap: 16px; margin-top: 22px; }
.num { background: #fdfefb; border: 2px solid #c9d1c6; border-radius: 16px; padding: 12px 20px; }
.num b { display: block; font-family: "Noto Serif CJK KR", serif; font-size: 38px; color: #1e3446; }
.num span { font-size: 21px; color: #44514b; font-weight: 700; }
.foot { display: flex; justify-content: space-between; font-size: 22px; color: #44514b; font-weight: 700; }
</style></head><body>
<div>
  <div class="eyebrow">AI 불씨 타산지석 2호 · 공개심의 도우미</div>
  <h1>기록연구사가 4시간 씨름하던 공개 판정,<br><em>3분에</em> — 공개판정 길잡이</h1>
  <p class="sub">정은숙 기록연구사(14년차)가 12문항에 답하면 판정·근거 조문·가림 구간·기록지가 나옵니다.</p>
  <div class="nums">
    <div class="num"><b>240분 → 3분</b><span>판정 소요</span></div>
    <div class="num"><b>40.6% → 100.0%</b><span>판정 정확도 (32건)</span></div>
    <div class="num"><b>F1 0.742 → 1.0</b><span>가림 구간</span></div>
  </div>
</div>
<div class="foot"><span>changgi.github.io/gonggae-panjeong</span><span>가상 문서 내부 실측 · 실사용자 수 아님 · 법률 자문 아님</span></div>
</body></html>"""


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        pg.set_content(HTML, wait_until="load")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        b.close()
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
