# 증빙 — 공개판정 길잡이 (gonggae-panjeong)

2026-12-29 · 저장소 `changgi/gonggae-panjeong` · 라이브 https://changgi.github.io/gonggae-panjeong/

## 1. 무엇을 확인했나 (요약)

| 항목 | 명령 | 결과 |
| --- | --- | --- |
| 가상 문서 32건 생성·정답 확인 | `python3 scripts/build_cases.py` | 32건 · 엔진=전문가 정답 |
| 단위 시험 | `python3 -m unittest discover -s tests -p "test_*.py"` | 16개 통과 |
| 실측 게이트 | `python3 scripts/benchmark.py --gate --no-write` | 게이트 6/6 PASS · 판정 40.6% → 100.0% · 240분 → 3분 |
| 문서 숫자 대조 | `python3 scripts/verify_doc_sync.py --gate` | 어긋남 0 |
| 화면 E2E (Chromium) | `python3 tests/e2e_ui.py --base http://127.0.0.1:8802 --shots docs/screenshots` | 23/23 통과 (JS↔Python 32건 일치 포함) |
| 화면 품질 점검 | `python3 tests/ui_audit.py --base http://127.0.0.1:8802 --out docs/ui-craft-local.json` | 27/27 · 100.0점 A+ |
| 저장소 표준 lint | `repo_standard.py lint --project . --json .verify/lint.json --md .verify/lint.md` | RS-1~RS-10 100.0 |
| verify 레시피 실행 | `repo_standard.py run --project . --out .verify` | PASS |
| 라이브 | `curl -s -o /dev/null -w "%{http_code}" https://changgi.github.io/gonggae-panjeong/` | 200 |
| GitHub Actions CI | `.github/workflows/ci.yml` (push main) | **success** (run 52474539854) |

## 2. 실측 숫자 (reports/benchmark.json)

- 가상 문서 32건 · 구간 66개 · 7회 반복 모두 동일.
- 정답 분포: 공개 10 · 부분공개 15 · 비공개 7.
- Before(단순 규칙): 판정 정확도 40.6% · 근거 일치 31.2% · 가림 F1 0.742 · 240분.
- After(공개판정 길잡이): 판정 정확도 100.0% · 근거 일치 100.0% · 가림 F1 1.0 · 3분.
- 판정별 before → after: 공개 6/10 → 10/10 · 부분공개 0/15 → 15/15 · 비공개 7/7 → 7/7.
- 판정 정확도 59.4%p 향상 · 시간 237분 절약(98.8% 단축, 80.0배).
- 소요 시간은 `TIME_MODEL` 가정에 따른 모델값(실측 타이머 아님), 수치는 내부 시나리오 실측(실사용자 수 아님), 법률 자문 아님.

## 3. 화면 시험 (tests/e2e_ui.py · 23/23)

- h1 하나 · 케이스 32개 목록 · 문항 12개 · 제목 일치.
- JS 엔진(`src/engine.js`)과 Python 엔진(`scripts/engine_py.py`)이 32건 모두 같은 판정·근거·가림 구간.
- C01 공개 · C11 부분공개(제6호, 1구간 가림) · C34 비공개(제2호·제6호) · C07 공익 예외 → 공개(제6호 단서) · C19 개인+경영 2구간 가림.
- C11에서 9번 문항(공익 단서)을 예로 바꾸면 공개로 바뀐다.
- 기록지 인쇄 단추 활성 · `@media print` 규칙 존재.
- 390px · 375px 가로 넘침 0 · 터치 대상 44px 이상 0건 위반 · 문항 글씨 21.44px · 페이지 오류 0 · 콘솔 오류 0.
- 결과: `docs/screenshots/e2e-results.json`, 사진 7장(`docs/screenshots/01~07-*.png`).

## 4. 화면 품질 (tests/ui_audit.py · 27/27 · 100.0 A+)

- 단일 h1 · footer · lang=ko · viewport · theme-color · OG 이미지 · twitter:card · favicon · skip link · img alt 0건.
- prefers-reduced-motion · :focus-visible · transition:all 없음 · touch-action: manipulation · @media print.
- 대비 최저 7.02:1 (AA 4.5:1 이상, 4.5:1 미만 0개).
- 본문 18px · 문항 글씨 21.44px · 선택칸 20.48px · 단추 20px.
- 390px · 375px · 320px 가로 넘침 0.
- 결과: `docs/ui-craft-local.json`.

## 5. 산출물

- `reports/benchmark.json` — 실측 원본
- `docs/screenshots/og-cover.png` — 공유 카드 1200×630
- `docs/screenshots/01-desktop-hero.png` · `02-desktop-result-public.png` · `03-desktop-result-partial.png` · `04-desktop-result-private.png` · `05-desktop-result-two-sections.png` · `06-mobile-390-top.png` · `07-mobile-390-result.png`
- `docs/ui-craft-local.json` · `docs/screenshots/e2e-results.json`
- `.verify/lint.json` · `.verify/lint.md` · `.verify/verify-report.json` · `.verify/verify-report.md`
- 로컬 배포 zip: `deliverables/ai-bulssi-taesanji-20261229/gonggae-panjeong_20261229.zip`
