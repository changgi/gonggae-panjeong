/* 공개판정 길잡이 — 판정 규칙 엔진 (브라우저용, 외부 호출 없음).
 * scripts/engine_py.py 와 같은 규칙이다. 두 구현의 출력이 32케이스에서 모두 같은지는
 * tests/e2e_ui.py 가 브라우저 안에서 직접 대조한다.
 * 근거 조문은 「공공기관의 정보공개에 관한 법률」 제9조 제1항 각 호(공개 조문)만 인용한다.
 */
(function (global) {
  "use strict";

  const GROUNDS = {
    "1": { label: "제9조 제1항 제1호", short: "법령상 비밀·비공개", text: "다른 법률 또는 법률이 위임한 명령에 따라 비밀 또는 비공개 사항으로 규정된 정보", scope: "full" },
    "2": { label: "제9조 제1항 제2호", short: "국가안전보장·국방·통일·외교", text: "국가안전보장·국방·통일·외교에 관한 정보로서 공개될 경우 국가의 중대한 이익을 현저히 해칠 우려가 있다고 인정되는 정보", scope: "full" },
    "3": { label: "제9조 제1항 제3호", short: "국민의 생명·신체·재산 보호", text: "공개될 경우 국민의 생명·신체 및 재산의 보호에 현저한 지장을 초래할 우려가 있다고 인정되는 정보", scope: "full" },
    "4": { label: "제9조 제1항 제4호", short: "진행 중인 재판·수사", text: "진행 중인 재판·수사 등에 관한 정보로서 공개될 경우 그 직무수행을 현저히 곤란하게 한다고 인정할 만한 상당한 이유가 있는 정보", scope: "full" },
    "5": { label: "제9조 제1항 제5호", short: "내부검토·의사결정 과정", text: "감사·감독·검사·시험·규제·입찰계약·기술개발·인사관리·의사결정 과정 또는 내부검토 과정에 있는 사항 등으로서 공개될 경우 업무의 공정한 수행이나 연구·개발에 현저한 지장을 초래한다고 인정할 만한 상당한 이유가 있는 정보", scope: "full" },
    "6": { label: "제9조 제1항 제6호", short: "개인 식별 정보", text: "이름·주민등록번호 등에 의하여 특정 개인을 알아볼 수 있는 정보(다른 정보와 쉽게 결합하여 알아볼 수 있는 것을 포함). 다만 공익 또는 개인의 권리구제를 위하여 필요하다고 인정되는 정보는 제외", scope: "partial", category: "personal" },
    "7": { label: "제9조 제1항 제7호", short: "법인·단체의 경영·영업 비밀", text: "법인·단체 또는 개인의 경영·영업상 비밀에 관한 사항으로서 공개될 경우 정당한 이익을 현저히 해할 우려가 있는 정보. 다만 생명·신체·건강 보호 또는 위법·부당한 사업활동으로부터 국민의 재산·생활 보호를 위해 공개할 필요가 있는 정보는 제외", scope: "partial", category: "business" },
    "8": { label: "제9조 제1항 제8호", short: "부동산 투기·매점매석", text: "공개될 경우 부동산 투기·매점매석 등으로 특정인에게 이익 또는 불이익을 줄 우려가 있다고 인정되는 정보", scope: "partial", category: "realestate" },
  };

  const QUESTIONS = [
    { key: "q1", kind: "type", text: "문서 유형은 무엇인가요?" },
    { key: "q2", kind: "bool", ground: "1", text: "다른 법률·법률위임명령이 비밀·비공개로 정한 사항이 포함되어 있나요?" },
    { key: "q3", kind: "bool", ground: "2", text: "국가안전보장·국방·통일·외교에 관한 내용으로, 공개되면 국가의 중대한 이익을 현저히 해칠 우려가 있나요?" },
    { key: "q4", kind: "bool", ground: "3", text: "공개되면 국민의 생명·신체·재산 보호에 현저한 지장을 초래할 우려가 있나요?" },
    { key: "q5", kind: "bool", ground: "4", text: "진행 중인 재판·수사 등에 관한 내용으로, 공개되면 직무수행을 현저히 곤란하게 할 상당한 이유가 있나요?" },
    { key: "q6", kind: "bool", ground: "5", text: "감사·입찰계약·인사관리·의사결정·내부검토 과정에 있는 사항으로, 공개되면 업무의 공정한 수행에 현저한 지장을 줄 상당한 이유가 있나요?" },
    { key: "q7", kind: "bool", ground: "6", text: "이름·주민등록번호·연락처·주소 등으로 특정 개인을 알아볼 수 있는 부분이 있나요?" },
    { key: "q8", kind: "bool", ground: "6", text: "그 부분만으로는 알 수 없더라도, 다른 정보와 쉽게 결합하면 특정 개인을 알아볼 수 있나요?" },
    { key: "q9", kind: "bool", proviso: "6", text: "그 개인정보를 공개하는 것이 공익 또는 개인의 권리구제를 위하여 필요하다고 인정되나요? (제6호 단서)" },
    { key: "q10", kind: "bool", ground: "7", text: "법인·단체 또는 개인의 경영·영업상 비밀에 관한 사항으로, 공개되면 정당한 이익을 현저히 해할 우려가 있나요?" },
    { key: "q11", kind: "bool", proviso: "7", text: "생명·신체·건강 보호 또는 위법·부당한 사업활동으로부터 국민의 재산·생활 보호를 위해 공개할 필요가 있나요? (제7호 단서)" },
    { key: "q12", kind: "bool", ground: "8", text: "공개되면 부동산 투기·매점매석 등으로 특정인에게 이익 또는 불이익을 줄 우려가 있나요?" },
  ];

  const DOC_TYPES = {
    general: { label: "일반 행정문서(공문)", hint: "보통 공개입니다. 제6호(개인정보)와 제5호(내부검토)만 확인하세요." },
    hr: { label: "인사·징계 기록", hint: "제6호(개인정보) 부분공개가 잦습니다. 제4호·제5호도 함께 봅니다." },
    contract: { label: "계약·입찰 기록", hint: "제7호(경영·영업 비밀)와 제5호(입찰계약 과정)를 확인하세요." },
    internal: { label: "내부 검토·회의록", hint: "제5호(내부검토·의사결정 과정)에 해당하는지 먼저 봅니다." },
    audit: { label: "조사·감사 기록", hint: "제4호(재판·수사)·제5호(감사)와 개인정보를 확인하세요." },
    civil: { label: "민원·질의 회신", hint: "제6호(개인정보) 부분공개가 잦습니다. 공익·권리구제 단서도 봅니다." },
  };

  const FULL_KEYS = [["1", "q2"], ["2", "q3"], ["3", "q4"], ["4", "q5"], ["5", "q6"]];

  function truthy(v) { return v === true || v === "true" || v === 1; }

  function judge(answers, sections) {
    const a = {};
    for (const k of Object.keys(answers)) if (k !== "q1") a[k] = truthy(answers[k]);
    const fullGrounds = FULL_KEYS.filter(([, key]) => a[key]).map(([code]) => code);
    const personal = !!(a.q7 || a.q8);
    const personalPublic = !!a.q9;
    const business = !!a.q10;
    const businessPublic = !!a.q11;
    const realestate = !!a.q12;

    const notes = [];
    if (personal && personalPublic) notes.push("제9조 제1항 제6호 단서(공익 또는 개인의 권리구제) 적용 — 개인정보 부분도 공개");
    if (business && businessPublic) notes.push("제9조 제1항 제7호 단서(생명·신체·건강 보호 또는 위법·부당한 사업활동으로부터 보호) 적용 — 경영·영업 정보 공개");

    const isFull = fullGrounds.length > 0;
    let applied = fullGrounds.slice();
    const partialCodes = [];
    if (personal && !personalPublic) partialCodes.push("6");
    if (business && !businessPublic) partialCodes.push("7");
    if (realestate) partialCodes.push("8");

    let verdict, redacted;
    if (isFull) {
      verdict = "비공개";
      applied = Array.from(new Set(applied.concat(partialCodes))).sort((x, y) => x - y);
      redacted = sections.map((s) => s.key);
    } else {
      applied = Array.from(new Set(partialCodes)).sort((x, y) => x - y);
      const cats = new Set();
      if (partialCodes.includes("6")) cats.add("personal");
      if (partialCodes.includes("7")) cats.add("business");
      if (partialCodes.includes("8")) cats.add("realestate");
      redacted = sections.filter((s) => cats.has(s.category)).map((s) => s.key);
      verdict = redacted.length ? "부분공개" : "공개";
    }

    const bySection = {};
    for (const s of sections) {
      let code = null;
      if (isFull) code = "full";
      else if (s.category === "personal" && partialCodes.includes("6")) code = "6";
      else if (s.category === "business" && partialCodes.includes("7")) code = "7";
      else if (s.category === "realestate" && partialCodes.includes("8")) code = "8";
      bySection[s.key] = code;
    }
    return { verdict, grounds: applied, redacted, by_section: bySection, notes };
  }

  global.PanjeongEngine = { GROUNDS, QUESTIONS, DOC_TYPES, judge };
})(window);
