# DESIGN — 공개판정 길잡이

## 색 (color / palette)

- 종이: `--paper #f6f7f4`, `--paper-2 #e9ede6`, 카드 `--card #fdfefb` — 기록관 서류 같은 차분한 회녹색 종이.
- 먹: `--ink #1c2622`, 보조 `--ink-soft #44514b`.
- 남청(주): `--pine #1e3446`, `--pine-2 #2c4f68` — 제목·단추·표 머리.
- 황동(강조): `--persimmon #9a5b1e`, `--persimmon-ink #7a4712` — 사람 이야기·부분공개 배너·링크.
- 상태: 공개·통과 `--good #1c6a43` / `--good-bg #e7f2ea`, 가림·비공개 `--bad #a3271b` / `--bad-bg #fbeae7`, 부분공개 배너 `#fbf1e3`.
- 대비: 본문·보조글·표·배지 모두 WCAG AA 4.5:1 이상(실측 최저 7.02:1).

## 글꼴 (typography)

- 제목: `--serif` (Noto Serif KR · Noto Serif CJK KR · Nanum Myeongjo · Batang) — 공문·기록지의 활자 느낌.
- 본문·입력·단추: `--sans` (Apple SD Gothic Neo · Malgun Gothic · Noto Sans KR) — 시스템 글꼴만, 외부 글꼴 호출 0.
- 크기: 본문 18px, 문항 제목 1.34rem(21.44px), 선택칸 1.28rem(20.48px), 안내 0.92rem, h1 clamp(1.75rem, 4.6vw, 3rem).
- 숫자: 표는 `font-variant-numeric: tabular-nums`.

## 간격 (spacing / layout)

- 본문 최대 폭 1120px, 쪽 여백 20px. 섹션 위 여백 44px.
- 문항 카드 그리드: 1열(모바일) → 2열(860px 이상), 1번(문서 유형)은 가로 전체.
- 결과 영역: 1열 → 960px 이상에서 판정 기록지 1.45fr + 근거·가림 구간 1fr.
- 반지름 12~16px, 카드 테두리 1px `--line`, 초점 테두리 3px `--focus`.

## 컴포넌트 (components)

- `.btn`(최소 높이 48px) · `.btn-big`(60px, 1.25rem) · `.btn-primary/secondary/ghost`.
- `.q` 문항 카드: 번호 원(`.q-num`), 문항(`.q-text`), 답 스위치(`.ans`, role=switch, 예=빨강/아니요=기본).
- `.case-card` — 문서 요약(제목·유형·요약·구간 칩 `.sec-chips`).
- `.banner` — 공개(초록)·부분공개(황동)·비공개(빨강).
- `.basis-item` — 근거 조문 카드(조문 번호·요지), `.basis-xref` — 개인정보보호법 교차 표시.
- `.redact-items` — 구간별 처리(`.redacted` 빨강 / `.open` 초록).
- `.sheet` — A4 판정 기록지 초안, `.sheet-fields` 2열 목록.
- 표(`table`) — 실측표, 좁은 화면에서는 `.table-wrap` 안에서 가로 스크롤.

## 접근성 (accessibility)

- `lang="ko"`, 단일 h1, 건너뛰기 링크(`.skip-link`), `:focus-visible` 3px 외곽선.
- 44px 이상 터치 대상, `touch-action: manipulation`, `prefers-reduced-motion`에서 움직임 끔.
- 대비 4.5:1 이상(최저 7.02:1), 색만으로 뜻을 전하지 않음(스위치 글자 "예/아니요", 구간 태그 글자).
- 390px·375px·320px 가로 넘침 0.
- `@media print` — A4 한 장에 판정 기록지만 인쇄(`@page { size: A4; margin: 14mm }`).
