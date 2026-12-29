# -*- coding: utf-8 -*-
"""공개판정 길잡이 — 판정 규칙 엔진 (Python).

브라우저의 src/engine.js 와 같은 규칙을 구현한 대조 구현이다.
근거 조문은 「공공기관의 정보공개에 관한 법률」 제9조 제1항 각 호(공개 조문)만 인용한다.
법률 자문이 아니라 공개심의회 검토용 초안을 만드는 보조 규칙이다.
"""
from __future__ import annotations

# 제9조 제1항 각 호 — 요지 (공개 조문 요약)
GROUNDS = {
    "1": {
        "label": "제9조 제1항 제1호",
        "short": "법령상 비밀·비공개",
        "text": "다른 법률 또는 법률이 위임한 명령에 따라 비밀 또는 비공개 사항으로 규정된 정보",
        "scope": "full",
    },
    "2": {
        "label": "제9조 제1항 제2호",
        "short": "국가안전보장·국방·통일·외교",
        "text": "국가안전보장·국방·통일·외교에 관한 정보로서 공개될 경우 국가의 중대한 이익을 현저히 해칠 우려가 있다고 인정되는 정보",
        "scope": "full",
    },
    "3": {
        "label": "제9조 제1항 제3호",
        "short": "국민의 생명·신체·재산 보호",
        "text": "공개될 경우 국민의 생명·신체 및 재산의 보호에 현저한 지장을 초래할 우려가 있다고 인정되는 정보",
        "scope": "full",
    },
    "4": {
        "label": "제9조 제1항 제4호",
        "short": "진행 중인 재판·수사",
        "text": "진행 중인 재판·수사 등에 관한 정보로서 공개될 경우 그 직무수행을 현저히 곤란하게 한다고 인정할 만한 상당한 이유가 있는 정보",
        "scope": "full",
    },
    "5": {
        "label": "제9조 제1항 제5호",
        "short": "내부검토·의사결정 과정",
        "text": "감사·감독·검사·시험·규제·입찰계약·기술개발·인사관리·의사결정 과정 또는 내부검토 과정에 있는 사항 등으로서 공개될 경우 업무의 공정한 수행이나 연구·개발에 현저한 지장을 초래한다고 인정할 만한 상당한 이유가 있는 정보",
        "scope": "full",
    },
    "6": {
        "label": "제9조 제1항 제6호",
        "short": "개인 식별 정보",
        "text": "이름·주민등록번호 등에 의하여 특정 개인을 알아볼 수 있는 정보(다른 정보와 쉽게 결합하여 알아볼 수 있는 것을 포함). 다만 공익 또는 개인의 권리구제를 위하여 필요하다고 인정되는 정보는 제외",
        "scope": "partial",
        "category": "personal",
    },
    "7": {
        "label": "제9조 제1항 제7호",
        "short": "법인·단체의 경영·영업 비밀",
        "text": "법인·단체 또는 개인의 경영·영업상 비밀에 관한 사항으로서 공개될 경우 정당한 이익을 현저히 해할 우려가 있는 정보. 다만 생명·신체·건강 보호 또는 위법·부당한 사업활동으로부터 국민의 재산·생활 보호를 위해 공개할 필요가 있는 정보는 제외",
        "scope": "partial",
        "category": "business",
    },
    "8": {
        "label": "제9조 제1항 제8호",
        "short": "부동산 투기·매점매석",
        "text": "공개될 경우 부동산 투기·매점매석 등으로 특정인에게 이익 또는 불이익을 줄 우려가 있다고 인정되는 정보",
        "scope": "partial",
        "category": "realestate",
    },
}

# 12문항: q1 문서 유형(선택), q2~q12 예/아니오
QUESTIONS = [
    {"key": "q1", "kind": "type", "text": "문서 유형은 무엇인가요?"},
    {"key": "q2", "kind": "bool", "ground": "1", "text": "다른 법률·법률위임명령이 비밀·비공개로 정한 사항이 포함되어 있나요?"},
    {"key": "q3", "kind": "bool", "ground": "2", "text": "국가안전보장·국방·통일·외교에 관한 내용으로, 공개되면 국가의 중대한 이익을 현저히 해칠 우려가 있나요?"},
    {"key": "q4", "kind": "bool", "ground": "3", "text": "공개되면 국민의 생명·신체·재산 보호에 현저한 지장을 초래할 우려가 있나요?"},
    {"key": "q5", "kind": "bool", "ground": "4", "text": "진행 중인 재판·수사 등에 관한 내용으로, 공개되면 직무수행을 현저히 곤란하게 할 상당한 이유가 있나요?"},
    {"key": "q6", "kind": "bool", "ground": "5", "text": "감사·입찰계약·인사관리·의사결정·내부검토 과정에 있는 사항으로, 공개되면 업무의 공정한 수행에 현저한 지장을 줄 상당한 이유가 있나요?"},
    {"key": "q7", "kind": "bool", "ground": "6", "text": "이름·주민등록번호·연락처·주소 등으로 특정 개인을 알아볼 수 있는 부분이 있나요?"},
    {"key": "q8", "kind": "bool", "ground": "6", "text": "그 부분만으로는 알 수 없더라도, 다른 정보와 쉽게 결합하면 특정 개인을 알아볼 수 있나요?"},
    {"key": "q9", "kind": "bool", "proviso": "6", "text": "그 개인정보를 공개하는 것이 공익 또는 개인의 권리구제를 위하여 필요하다고 인정되나요? (제6호 단서)"},
    {"key": "q10", "kind": "bool", "ground": "7", "text": "법인·단체 또는 개인의 경영·영업상 비밀에 관한 사항으로, 공개되면 정당한 이익을 현저히 해할 우려가 있나요?"},
    {"key": "q11", "kind": "bool", "proviso": "7", "text": "생명·신체·건강 보호 또는 위법·부당한 사업활동으로부터 국민의 재산·생활 보호를 위해 공개할 필요가 있나요? (제7호 단서)"},
    {"key": "q12", "kind": "bool", "ground": "8", "text": "공개되면 부동산 투기·매점매석 등으로 특정인에게 이익 또는 불이익을 줄 우려가 있나요?"},
]

DOC_TYPES = {
    "general": {"label": "일반 행정문서(공문)", "hint": "보통 공개입니다. 제6호(개인정보)와 제5호(내부검토)만 확인하세요."},
    "hr": {"label": "인사·징계 기록", "hint": "제6호(개인정보) 부분공개가 잦습니다. 제4호·제5호도 함께 봅니다."},
    "contract": {"label": "계약·입찰 기록", "hint": "제7호(경영·영업 비밀)와 제5호(입찰계약 과정)를 확인하세요."},
    "internal": {"label": "내부 검토·회의록", "hint": "제5호(내부검토·의사결정 과정)에 해당하는지 먼저 봅니다."},
    "audit": {"label": "조사·감사 기록", "hint": "제4호(재판·수사)·제5호(감사)와 개인정보를 확인하세요."},
    "civil": {"label": "민원·질의 회신", "hint": "제6호(개인정보) 부분공개가 잦습니다. 공익·권리구제 단서도 봅니다."},
}

FULL_KEYS = [("1", "q2"), ("2", "q3"), ("3", "q4"), ("4", "q5"), ("5", "q6")]


def _truthy(v):
    return v is True or v == "true" or v == 1


def judge(answers, sections):
    """12문항 답 → 판정·근거 호·가림 구간.

    answers: {"q1": 유형키, "q2".."q12": bool}
    sections: [{"key","label","category"}] — category ∈ public/personal/business/realestate
    """
    a = {k: _truthy(v) for k, v in answers.items() if k != "q1"}
    full_grounds = [code for code, key in FULL_KEYS if a.get(key)]
    personal = bool(a.get("q7") or a.get("q8"))
    personal_public = bool(a.get("q9"))
    business = bool(a.get("q10"))
    business_public = bool(a.get("q11"))
    realestate = bool(a.get("q12"))

    applied = list(full_grounds)  # 문자열 "1".."5"
    notes = []
    if personal and personal_public:
        notes.append("제9조 제1항 제6호 단서(공익 또는 개인의 권리구제) 적용 — 개인정보 부분도 공개")
    if business and business_public:
        notes.append("제9조 제1항 제7호 단서(생명·신체·건강 보호 또는 위법·부당한 사업활동으로부터 보호) 적용 — 경영·영업 정보 공개")

    is_full = len(full_grounds) > 0

    # 부분 비공개로 성립하는 호
    partial_codes = []
    if personal and not personal_public:
        partial_codes.append("6")
    if business and not business_public:
        partial_codes.append("7")
    if realestate:
        partial_codes.append("8")

    redacted = []
    if is_full:
        verdict = "비공개"
        applied = sorted(set(applied) | set(partial_codes), key=int)
        redacted = [s["key"] for s in sections]
    else:
        applied = sorted(set(partial_codes), key=int)
        cats = set()
        if "6" in partial_codes:
            cats.add("personal")
        if "7" in partial_codes:
            cats.add("business")
        if "8" in partial_codes:
            cats.add("realestate")
        redacted = [s["key"] for s in sections if s.get("category") in cats]
        verdict = "부분공개" if redacted else "공개"

    by_section = {}
    for s in sections:
        code = None
        cat = s.get("category")
        if is_full:
            code = "full"
        elif cat == "personal" and "6" in partial_codes:
            code = "6"
        elif cat == "business" and "7" in partial_codes:
            code = "7"
        elif cat == "realestate" and "8" in partial_codes:
            code = "8"
        by_section[s["key"]] = code

    return {
        "verdict": verdict,
        "grounds": applied,
        "redacted": redacted,
        "by_section": by_section,
        "notes": notes,
        "answers": {"q1": answers.get("q1", "")},
    }


def naive_baseline(answers, sections):
    """Before — '비공개 사유가 하나라도 보이면 문서 전체를 비공개'라는 단순 규칙."""
    a = {k: _truthy(v) for k, v in answers.items() if k != "q1"}
    any_ground = any(a.get(k) for _, k in FULL_KEYS) or bool(a.get("q7") or a.get("q8") or a.get("q10") or a.get("q12"))
    if any_ground:
        return {"verdict": "비공개", "grounds": [], "redacted": [s["key"] for s in sections], "by_section": {s["key"]: "full" for s in sections}}
    return {"verdict": "공개", "grounds": [], "redacted": [], "by_section": {s["key"]: None for s in sections}}


def section_f1(pred_sets, truth_sets):
    """문서별 가림 구간 집합의 micro precision/recall/F1."""
    tp = fp = fn = 0
    for pred, truth in zip(pred_sets, truth_sets):
        p, t = set(pred), set(truth)
        tp += len(p & t)
        fp += len(p - t)
        fn += len(t - p)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(prec, 3), "recall": round(rec, 3), "f1": round(f1, 3)}
