# 주간 유지보수 — 공개판정 길잡이 (gonggae-panjeong)

매주 월요일 10분. 체크박스를 하나씩 확인하고, 바꾼 것은 커밋 메시지에 적는다.

## 죽은 코드 (dead code)

- [ ] `src/engine.js`의 함수·상수가 화면에서 안 쓰이는 것이 있는지 확인한다(GROUNDS·QUESTIONS·DOC_TYPES·judge).
- [ ] `scripts/engine_py.py`와 `src/engine.js`의 조문 요지·문항 문구가 같은지 눈으로 대조한다.
- [ ] `docs/screenshots/`의 옛 사진이 남아 있지 않은지 확인한다.

## 불안정 테스트 (flaky)

- [ ] `python3 -m unittest discover -s tests -p "test_*.py"`를 세 번 연속 돌려 결과가 같은지 본다.
- [ ] `python3 scripts/benchmark.py --gate --no-write`가 7회 반복 동일(`identical_across_runs: true`)인지 확인한다.
- [ ] Chromium 이 있는 환경에서 `tests/e2e_ui.py`를 돌려 23/23인지 확인한다(없으면 화면 시험은 건너뛴 것이지 통과가 아니다).

## CI (파이프라인)

- [ ] `.github/workflows/ci.yml`이 초록인지 확인한다(gitleaks·단위 시험·게이트·문서 대조·화면 200).
- [ ] CI 실행 시간이 10분 안인지 본다(`timeout-minutes: 10`).
- [ ] `scripts/verify_doc_sync.py --gate`가 "어긋남 0"인지 확인한다.

## 번들·용량 (bundle)

- [ ] `index.html`·`src/*` 합이 100KB 안인지 확인한다.
- [ ] `data/cases.json`이 150KB 안인지 확인한다.
- [ ] 외부 글꼴·스크립트·라이브러리 요청이 0건인지 브라우저 네트워크 탭에서 본다.

## 문서 (doc)

- [ ] README·BENCHMARK_REPORT·EVIDENCE의 숫자가 `reports/benchmark.json`과 같은지 확인한다(`verify_doc_sync.py`).
- [ ] 조문 요지(`GROUNDS`)를 고쳤다면 원문(국가법령정보센터)과 맞는지 확인하고 `DESIGN.md`·화면·문서를 함께 고친다.
- [ ] "가상 문서 내부 실측, 실사용자 수 아님, 법률 자문 아님, 공개심의회 검토용 초안" 문구가 README·화면·BENCHMARK_REPORT에 남아 있는지 확인한다.

## 의존성·보안 (dependency / secret)

- [ ] 런타임 의존성이 0인지 확인한다(`package.json` 없음, Python 표준 라이브러리만).
- [ ] gitleaks가 초록인지 확인하고, 실제 기관 문서·실제 개인정보가 케이스에 섞이지 않았는지 확인한다.
- [ ] `docs/SECURITY.md`의 위협 목록이 화면 변경(새 입력 칸 등)과 맞는지 확인한다.
