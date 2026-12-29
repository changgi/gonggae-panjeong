#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_cases.py — 가상 문서 32케이스(전문가 룰 정답 포함)를 만들고 엔진 왕복으로 확인한 뒤 data/cases.json 으로 쓴다.

    python3 scripts/build_cases.py

모든 문서 제목·요약·구간은 가상 샘플이다(실제 기관 문서 아님).
정답(expert)은 "전문가 룰 기준"으로 케이스마다 손으로 적은 값이다 — 엔진 출력이 아니다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import engine_py as eng  # noqa: E402

PUB = ("사업 개요·추진 일정", "public")
PUB2 = ("예산 총액·집행 현황", "public")

CASES = [
    # ------------------------------------------------------------ 공개 (10)
    dict(id="C01", dtype="general", title="2026년 상반기 도서관 문화강좌 운영 결과 보고",
         summary="강좌 12개·수강생 240명 운영 실적과 만족도 조사 결과를 정리한 공문.",
         q=[], secs=[PUB, PUB2], expert=("공개", [], [])),
    dict(id="C02", dtype="general", title="2026년 청사 냉난방기 교체 공사 추진 계획",
         summary="교체 대상 3개 동, 공사 기간, 예산 범위를 담은 추진 계획.",
         q=[], secs=[PUB, PUB2], expert=("공개", [], [])),
    dict(id="C03", dtype="general", title="지역 기록관 건립 사업 예산 편성 내역(안)",
         summary="건립 사업의 연도별 예산 배분 내역.",
         q=[], secs=[PUB, PUB2], expert=("공개", [], [])),
    dict(id="C04", dtype="civil", title="2026년 하반기 민원 처리 통계",
         summary="민원 유형별 접수·처리 건수 통계(개인 식별 정보 없음).",
         q=[], secs=[PUB, PUB2], expert=("공개", [], [])),
    dict(id="C05", dtype="general", title="기록물 보존서고 환경 점검 결과 안내",
         summary="온도·습도·방충 점검 결과 안내문.",
         q=[], secs=[PUB], expert=("공개", [], [])),
    dict(id="C06", dtype="general", title="2026년 기록관리 교육 일정 안내",
         summary="교육 과정·일시·대상 안내 공문.",
         q=[], secs=[PUB], expert=("공개", [], [])),
    dict(id="C07", dtype="civil", title="장학금 수혜자 공익 공개 명단",
         summary="공익 목적으로 수혜자 성명을 공개하기로 한 장학금 수혜 명단.",
         q=["q7", "q9"], secs=[("수혜자 성명·학교", "personal"), PUB],
         expert=("공개", [], [])),
    dict(id="C08", dtype="civil", title="재난 지원금 부정수급 의심자 공개 명부",
         summary="권리구제와 공익을 위해 성명·주소를 공개하기로 한 명부.",
         q=["q7", "q8", "q9"], secs=[("의심자 성명·주소", "personal"), PUB],
         expert=("공개", [], [])),
    dict(id="C09", dtype="contract", title="학교 급식 위해 업체 계약 내역",
         summary="식중독 발생 업체의 단가·계약 내역 — 생명·건강 보호를 위해 공개.",
         q=["q10", "q11"], secs=[("업체 단가·물량", "business"), PUB],
         expert=("공개", [], [])),
    dict(id="C10", dtype="contract", title="위법 사업활동 업체 거래 내역",
         summary="과징금 처분을 받은 업체와의 거래 단가 — 국민 생활 보호를 위해 공개.",
         q=["q10", "q11"], secs=[("거래 단가·정산 내역", "business"), PUB],
         expert=("공개", [], [])),
    # ------------------------------------------------------------ 부분공개 · 개인정보 [6] (7)
    dict(id="C11", dtype="hr", title="인사 발령 내역(2026년 3분기)",
         summary="승진·전보 대상 직원 14명의 발령 내역.",
         q=["q7"], secs=[("직원 성명·생년월일", "personal"), ("발령 직위·부서", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    dict(id="C12", dtype="hr", title="채용 면접 평가표",
         summary="지원자 8명의 면접 점수와 종합 의견.",
         q=["q7", "q8"], secs=[("지원자 성명·연락처", "personal"), ("평가 항목·배점표", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    dict(id="C13", dtype="hr", title="징계 의결서",
         summary="직원 1명에 대한 징계 종류와 사유.",
         q=["q7", "q8"], secs=[("대상자 성명·직급", "personal"), ("징계 종류·사유", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    dict(id="C14", dtype="civil", title="장학금 지원 대상자 선정 결과",
         summary="선정자 20명의 명단과 선정 기준.",
         q=["q7"], secs=[("선정자 성명·학교", "personal"), ("선정 기준·인원", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    dict(id="C15", dtype="civil", title="민원인 상담 기록부",
         summary="민원 상담 6건의 상담 내용과 민원인 인적사항.",
         q=["q7"], secs=[("민원인 성명·연락처", "personal"), ("상담 일시·요지", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    dict(id="C16", dtype="civil", title="복지 대상자 지원 현황 명부",
         summary="지원 대상 32명의 성명·주소와 지원 금액.",
         q=["q7", "q8"], secs=[("수급자 성명·주소", "personal"), ("지원 금액·항목", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    dict(id="C17", dtype="civil", title="장애인 편의시설 신청 현황",
         summary="편의시설 설치 신청 9건의 신청인 정보와 신청 내역.",
         q=["q7"], secs=[("신청인 성명·전화", "personal"), ("신청 시설·일정", "public")],
         expert=("부분공개", ["6"], ["personal"])),
    # ------------------------------------------------------------ 부분공개 · 개인+경영 [6,7] (4)
    dict(id="C19", dtype="contract", title="공사 입찰 참가 업체 심사 결과",
         summary="입찰 4개 업체의 심사 점수와 견적 단가.",
         q=["q7", "q10"], secs=[("업체 담당자 연락처", "personal"), ("업체별 견적·단가", "business"), ("심사 기준·점수", "public")],
         expert=("부분공개", ["6", "7"], ["personal", "business"])),
    dict(id="C20", dtype="contract", title="용역 계약 체결 내역",
         summary="청소 용역 계약의 담당자 정보와 단가 산출 내역.",
         q=["q7", "q10"], secs=[("계약 담당자 연락처", "personal"), ("단가·원가 산출표", "business"), ("계약 기간·금액", "public")],
         expert=("부분공개", ["6", "7"], ["personal", "business"])),
    dict(id="C21", dtype="contract", title="물품 납품 업체 평가 결과",
         summary="납품 업체 3곳의 평가 결과와 업체별 단가표.",
         q=["q7", "q8", "q10"], secs=[("업체 대표 연락처", "personal"), ("업체별 단가·할인율", "business"), ("평가 항목", "public")],
         expert=("부분공개", ["6", "7"], ["personal", "business"])),
    dict(id="C22", dtype="contract", title="임대료 감면 심의 결과",
         summary="임차인 5명의 감면 신청 정보와 업체 원가 자료.",
         q=["q7", "q10"], secs=[("임차인 성명·연락처", "personal"), ("업체 원가·수지표", "business"), ("감면 기준·결과", "public")],
         expert=("부분공개", ["6", "7"], ["personal", "business"])),
    # ------------------------------------------------------------ 부분공개 · 경영만 [7] (2)
    dict(id="C23", dtype="contract", title="물품 구매 견적 비교표",
         summary="3개 업체의 견적 단가와 할인율 비교표(담당자 개인정보 없음).",
         q=["q10"], secs=[("업체별 단가·할인율", "business"), ("품목·수량", "public")],
         expert=("부분공개", ["7"], ["business"])),
    dict(id="C24", dtype="contract", title="민간 위탁 사업 원가 산정 내역",
         summary="위탁 업체의 원가 산정 내역(개인정보 없음).",
         q=["q10"], secs=[("업체 원가 산정표", "business"), ("사업 개요·기간", "public")],
         expert=("부분공개", ["7"], ["business"])),
    # ------------------------------------------------------------ 부분공개 · 부동산 [8] (2)
    dict(id="C25", dtype="internal", title="부동산 매입 관련 검토 보고",
         summary="매입 후보 토지 2필지에 대한 검토 보고.",
         q=["q12"], secs=[("대상 토지 지번·면적", "realestate"), ("검토 일정·절차", "public")],
         expert=("부분공개", ["8"], ["realestate"])),
    dict(id="C26", dtype="general", title="공유재산 매각 예정 목록",
         summary="매각 예정 공유재산 4필지의 지번·면적·예정가격.",
         q=["q12"], secs=[("토지 지번·예정가격", "realestate"), ("매각 절차·일정", "public")],
         expert=("부분공개", ["8"], ["realestate"])),
    # ------------------------------------------------------------ 비공개 (7)
    dict(id="C28", dtype="general", title="법령상 비밀로 정한 심사 자료 송부 문서",
         summary="개별 법령이 비밀로 규정한 심사 자료를 송부하는 공문.",
         q=["q2"], secs=[("심사 자료 원문", "public"), PUB], expert=("비공개", ["1"], ["*"])),
    dict(id="C29", dtype="hr", title="법령상 비공개 인사 기록 이관 문서",
         summary="법령이 비공개로 정한 인사 기록의 이관 내역.",
         q=["q2"], secs=[("인사 기록 원문", "public"), ("이관 목록", "public")], expert=("비공개", ["1"], ["*"])),
    dict(id="C30", dtype="general", title="국방 시설 관련 협의 문서",
         summary="국방 시설 인접 부지 활용에 관한 협의 문서.",
         q=["q3"], secs=[("시설 배치·좌표", "public"), PUB], expert=("비공개", ["2"], ["*"])),
    dict(id="C31", dtype="audit", title="진행 중인 재판 관련 조사 기록",
         summary="재판 계류 중인 사안의 조사 경위와 의견.",
         q=["q5"], secs=[("조사 경위·의견", "public"), PUB], expert=("비공개", ["4"], ["*"])),
    dict(id="C32", dtype="internal", title="감사 대비 내부 검토 회의록",
         summary="감사 직전 내부 점검 회의의 발언·대안 검토 내용.",
         q=["q6"], secs=[("회의 발언·대안", "public"), ("참석 부서", "public")], expert=("비공개", ["5"], ["*"])),
    dict(id="C33", dtype="internal", title="인사 의사결정 내부 검토 자료",
         summary="인사 결정 전 내부 검토 과정에서 작성한 비교 검토 자료.",
         q=["q6"], secs=[("부서별 의견·대안", "public"), ("검토 일정", "public")], expert=("비공개", ["5"], ["*"])),
    dict(id="C34", dtype="general", title="국가안보 협의 문서(개인정보 포함)",
         summary="국가안보 사안 협의 문서로, 담당자 연락처가 함께 들어 있음.",
         q=["q3", "q7"], secs=[("협의 배경·내용", "public"), ("담당자 연락처", "personal")],
         expert=("비공개", ["2", "6"], ["*"])),
]


def build():
    cases = []
    for c in CASES:
        sections = []
        for i, (label, cat) in enumerate(c["secs"], 1):
            sections.append({"key": f"s{i}", "label": label, "category": cat})
        answers = {"q1": c["dtype"]}
        for qk in ["q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10", "q11", "q12"]:
            answers[qk] = qk in c["q"]
        verdict, grounds, cats = c["expert"]
        if cats == ["*"]:
            for s in sections:
                s["expert_redact"] = True
        else:
            for s in sections:
                s["expert_redact"] = s["category"] in cats
        expert = {"verdict": verdict, "grounds": grounds, "redacted": [s["key"] for s in sections if s["expert_redact"]]}
        got = eng.judge(answers, sections)
        if got["verdict"] != verdict:
            raise AssertionError((c["id"], got["verdict"], verdict))
        if got["grounds"] != sorted(grounds, key=int):
            raise AssertionError((c["id"], got["grounds"], grounds))
        if sorted(got["redacted"]) != sorted(expert["redacted"]):
            raise AssertionError((c["id"], got["redacted"], expert["redacted"]))
        cases.append({
            "id": c["id"], "doc_type": c["dtype"], "doc_type_label": eng.DOC_TYPES[c["dtype"]]["label"],
            "title": c["title"], "summary": c["summary"], "answers": answers, "sections": sections,
            "expert": expert,
        })
    return cases


def main() -> int:
    cases = build()
    out = {
        "meta": {
            "title": "공개판정 길잡이 — 가상 문서 32케이스",
            "note": "문서 제목·요약·구간은 모두 가상 샘플이다. 실제 기관 문서·실제 개인정보 아님. 근거 조문은 공개 조문 요약이며 최신 조문으로 확인이 필요하다.",
            "count": len(cases),
            "today": "2026-12-29",
            "types": {k: v["label"] for k, v in eng.DOC_TYPES.items()},
        },
        "cases": cases,
    }
    p = ROOT / "data" / "cases.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {p} — {len(cases)} cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
