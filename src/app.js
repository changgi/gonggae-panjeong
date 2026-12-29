/* 공개판정 길잡이 — 화면 애플리케이션. 외부 호출 없음: data/cases.json 만 읽는다. */
(function () {
  "use strict";
  const E = window.PanjeongEngine;
  const $ = (id) => document.getElementById(id);

  const state = { data: null, current: null, shown: false, answers: {} };

  function answersFromDom() {
    const out = { q1: $("q1-type").value };
    for (const q of E.QUESTIONS) {
      if (q.kind !== "bool") continue;
      const btn = document.querySelector('.ans[data-q="' + q.key + '"]');
      out[q.key] = btn ? btn.getAttribute("aria-checked") === "true" : false;
    }
    return out;
  }

  function setAnswer(key, val) {
    state.answers[key] = !!val;
    const btn = document.querySelector('.ans[data-q="' + key + '"]');
    if (!btn) return;
    btn.setAttribute("aria-checked", String(val));
    btn.querySelector(".ans-label").textContent = val ? "예" : "아니요";
  }

  function renderQuestions(c) {
    const box = $("questions");
    box.textContent = "";
    const legend = document.createElement("legend");
    legend.textContent = "12문항 — 문서에 들어 있는 것만 예로 눌러 주세요";
    box.appendChild(legend);
    for (let i = 0; i < E.QUESTIONS.length; i++) {
      const q = E.QUESTIONS[i];
      const card = document.createElement("div");
      card.className = "q" + (q.kind === "bool" ? " q-answer" : " q-wide");
      card.dataset.q = q.key;
      const num = document.createElement("span");
      num.className = "q-num";
      num.setAttribute("aria-hidden", "true");
      num.textContent = String(i + 1);
      card.appendChild(num);
      if (q.kind === "type") {
        const lab = document.createElement("label");
        lab.setAttribute("for", "q1-type");
        lab.textContent = q.text;
        card.appendChild(lab);
        const sel = document.createElement("select");
        sel.id = "q1-type";
        for (const key of Object.keys(E.DOC_TYPES)) {
          const opt = document.createElement("option");
          opt.value = key;
          opt.textContent = E.DOC_TYPES[key].label;
          sel.appendChild(opt);
        }
        sel.value = c.answers.q1;
        sel.addEventListener("change", () => {
          state.answers.q1 = sel.value;
          const hint = $("type-hint");
          if (hint) hint.textContent = E.DOC_TYPES[sel.value].hint;
          if (state.shown) renderResult();
        });
        card.appendChild(sel);
        const hint = document.createElement("p");
        hint.className = "q-help";
        hint.id = "type-hint";
        hint.textContent = E.DOC_TYPES[c.answers.q1].hint;
        card.appendChild(hint);
      } else {
        const p = document.createElement("p");
        p.className = "q-text";
        p.id = "qt-" + q.key;
        p.textContent = q.text;
        card.appendChild(p);
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "toggle ans";
        btn.dataset.q = q.key;
        btn.setAttribute("role", "switch");
        btn.setAttribute("aria-checked", "false");
        btn.setAttribute("aria-labelledby", "qt-" + q.key);
        const on = !!c.answers[q.key];
        btn.setAttribute("aria-checked", String(on));
        const box2 = document.createElement("span");
        box2.className = "toggle-box";
        box2.setAttribute("aria-hidden", "true");
        const lab2 = document.createElement("span");
        lab2.className = "ans-label";
        lab2.textContent = on ? "예" : "아니요";
        btn.appendChild(box2);
        btn.appendChild(lab2);
        btn.addEventListener("click", () => {
          const now = btn.getAttribute("aria-checked") === "true";
          setAnswer(q.key, !now);
          if (state.shown) renderResult();
        });
        card.appendChild(btn);
      }
      box.appendChild(card);
    }
  }

  function loadCase(c) {
    state.current = c;
    state.shown = false;
    $("result").hidden = true;
    $("btn-print").disabled = true;
    $("case-title").textContent = c.title;
    $("case-meta").textContent = c.id + " · " + c.doc_type_label + " · 가상 문서";
    $("case-summary").textContent = c.summary;
    const ul = $("case-sections");
    ul.textContent = "";
    for (const s of c.sections) {
      const li = document.createElement("li");
      li.textContent = s.label;
      ul.appendChild(li);
    }
    state.answers = Object.assign({}, c.answers);
    renderQuestions(c);
    $("demo-status").textContent = c.id + " · " + c.doc_type_label + " — 12문항을 불러왔습니다.";
  }

  function sheetRow(dl, label, value, cls) {
    const row = document.createElement("div");
    if (cls) row.className = cls;
    const dt = document.createElement("dt");
    dt.textContent = label;
    const dd = document.createElement("dd");
    dd.textContent = value;
    row.appendChild(dt);
    row.appendChild(dd);
    dl.appendChild(row);
  }

  function renderResult() {
    const c = state.current;
    if (!c) return;
    const ans = answersFromDom();
    state.answers = ans;
    const out = E.judge(ans, c.sections);
    const secByKey = {};
    for (const s of c.sections) secByKey[s.key] = s;

    // 배너
    const banner = $("verdict-banner");
    banner.className = "banner" + (out.verdict === "비공개" ? " warn" : (out.verdict === "부분공개" ? " mid" : ""));
    const nRed = out.redacted.length;
    banner.textContent = "판정: " + out.verdict + (out.verdict === "부분공개"
      ? " — 구간 " + nRed + "곳을 가리고 나머지를 공개합니다."
      : (out.verdict === "비공개" ? " — 문서 전체를 비공개합니다." : " — 문서 전체를 공개합니다."));

    // 근거 조문
    const bl = $("basis-list");
    bl.textContent = "";
    if (out.grounds.length === 0) {
      const p = document.createElement("p");
      p.className = "basis-empty";
      p.textContent = "제9조 제1항 비공개 사유 없음 — 공개 대상입니다. (단서가 적용된 경우 아래 참고를 보세요.)";
      bl.appendChild(p);
    } else {
      for (const code of out.grounds) {
        const g = E.GROUNDS[code];
        const art = document.createElement("article");
        art.className = "basis-item";
        const h = document.createElement("h4");
        h.textContent = g.label + " · " + g.short;
        art.appendChild(h);
        const p = document.createElement("p");
        p.textContent = g.text;
        art.appendChild(p);
        if (code === "6") {
          const n = document.createElement("p");
          n.className = "basis-xref";
          n.textContent = "함께 검토: 개인정보보호법 제3조(개인정보 보호 원칙)·제35조(개인정보의 열람)";
          art.appendChild(n);
        }
        bl.appendChild(art);
      }
    }

    // 가림 구간
    const rl = $("redact-list");
    rl.textContent = "";
    const h = document.createElement("h4");
    h.textContent = "문서 구간별 처리";
    rl.appendChild(h);
    const ul = document.createElement("ul");
    ul.className = "redact-items";
    for (const s of c.sections) {
      const li = document.createElement("li");
      const code = out.by_section[s.key];
      const red = out.redacted.includes(s.key);
      li.className = red ? "redacted" : "open";
      const name = document.createElement("span");
      name.className = "sec-name";
      name.textContent = s.label;
      li.appendChild(name);
      const tag = document.createElement("span");
      tag.className = "sec-tag";
      if (red) {
        tag.textContent = code === "full" ? "비공개 (문서 전체)" : "가림 — " + E.GROUNDS[code].label + "(" + E.GROUNDS[code].short + ")";
      } else {
        tag.textContent = "공개";
      }
      li.appendChild(tag);
      ul.appendChild(li);
    }
    rl.appendChild(ul);

    // 참고 (단서)
    const nl = $("notes-list");
    nl.textContent = "";
    if (out.notes.length) {
      const h2 = document.createElement("h4");
      h2.textContent = "참고 — 공개로 돌린 단서";
      nl.appendChild(h2);
      for (const n of out.notes) {
        const p = document.createElement("p");
        p.className = "note";
        p.textContent = n;
        nl.appendChild(p);
      }
    }

    // 판정 기록지
    const dl = $("sheet-fields");
    dl.textContent = "";
    sheetRow(dl, "문서명", c.title);
    sheetRow(dl, "문서 유형", c.doc_type_label);
    sheetRow(dl, "판정", out.verdict);
    sheetRow(dl, "근거 조문", out.grounds.length ? out.grounds.map((code) => E.GROUNDS[code].label + "(" + E.GROUNDS[code].short + ")").join(", ") : "해당 없음 (제9조 제1항 비공개 사유 없음)");
    const redLabels = out.verdict === "비공개" ? "문서 전체" : (nRed ? out.redacted.map((k) => secByKey[k].label).join(", ") : "없음");
    sheetRow(dl, "부분공개·가림 구간", redLabels, "wide");
    sheetRow(dl, "검토일", state.data.meta.today);
    sheetRow(dl, "검토자", "정은숙 기록연구사(가상)", "wide");

    $("result").hidden = false;
    $("btn-print").disabled = false;
    state.shown = true;
  }

  function showResult() {
    renderResult();
    const el = $("result");
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (el.scrollIntoView) el.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
  }

  function bind() {
    $("case-select").addEventListener("change", (ev) => {
      const c = state.data.cases.find((x) => x.id === ev.target.value);
      if (c) loadCase(c);
    });
    $("btn-load").addEventListener("click", () => {
      const c = state.data.cases.find((x) => x.id === $("case-select").value);
      if (c) loadCase(c);
      $("form").scrollIntoView({ block: "start" });
    });
    $("btn-example").addEventListener("click", () => {
      if (state.current) loadCase(state.current);
    });
    $("btn-judge").addEventListener("click", showResult);
    $("btn-print").addEventListener("click", () => window.print());
    $("form").addEventListener("submit", (ev) => ev.preventDefault());
  }

  async function init() {
    bind();
    try {
      const res = await fetch("data/cases.json");
      state.data = await res.json();
    } catch (err) {
      $("demo-status").textContent = "케이스를 불러오지 못했습니다: " + err;
      return;
    }
    const sel = $("case-select");
    sel.textContent = "";
    for (const c of state.data.cases) {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = c.id + " · " + c.doc_type_label + " · " + c.title;
      sel.appendChild(opt);
    }
    loadCase(state.data.cases[0]);
    window.__panjeong = { state, loadCase, renderResult };
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
