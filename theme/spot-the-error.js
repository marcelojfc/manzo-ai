/* MANZO AI · Spot the error in 20 minutes.
   Pre-test (3 cases) → guided practice with immediate correction → post-test (3 new cases).
   Answers stay in sessionStorage of this tab only: nothing is sent, nothing is kept after closing. */
(() => {
  'use strict';
  const dataNode = document.getElementById('spot-data');
  const app = document.querySelector('[data-spot-app]');
  const intro = document.querySelector('[data-spot-intro]');
  if (!dataNode || !app || !intro) return;
  const D = JSON.parse(dataNode.textContent);
  const U = D.ui;
  const KEY = 'manzo-spot-error-v1';
  const LESSON_STEPS = D.lesson.length + 1; // the method first, then one step per kind of error

  const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, k) => String(values[k]));

  let S = read();

  function read() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(KEY));
      if (saved && saved.v === 1 && D.sets[saved.pre] && D.sets[saved.post]) return saved;
    } catch (_) { /* storage blocked: the practice still works, without resume */ }
    return null;
  }
  function save() {
    try { sessionStorage.setItem(KEY, JSON.stringify(S)); } catch (_) { /* ignore */ }
  }
  function fresh() {
    const pre = Math.random() < 0.5 ? 'A' : 'B';
    return { v: 1, pre, post: pre === 'A' ? 'B' : 'A', stage: 'test', phase: 'pre', i: 0, answers: { pre: [], post: [] }, bonus: null };
  }

  function el(tag, attrs, ...kids) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === false || v == null) continue;
      if (k === 'class') node.className = v;
      else if (k === 'text') node.textContent = v;
      else if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat()) if (kid != null && kid !== false) node.append(kid);
    return node;
  }
  const button = (text, onclick, cls = 'button') => el('button', { type: 'button', class: cls, onclick }, text);

  function show(...nodes) {
    intro.hidden = true;
    app.hidden = false;
    app.replaceChildren(...nodes.filter((n) => n != null && n !== false));
    const title = app.querySelector('h2');
    if (title) { title.setAttribute('tabindex', '-1'); title.focus({ preventScroll: true }); }
    app.scrollIntoView({ block: 'start' });
  }

  function sourceBox(label, text, title) {
    return el('div', { class: 'spot-source' }, el('p', { class: 'spot-label', text: label }),
      title ? el('p', { class: 'spot-case', text: title }) : null, el('p', { text }));
  }

  // ---------- tests ----------
  function renderTest() {
    const phase = S.phase;
    const cases = D.sets[S[phase]];
    const c = cases[S.i];
    const chosen = new Set(S.answers[phase][S.i] || []);
    const parts = c.parts.map((p, n) => el('button', {
      type: 'button', class: 'spot-part', 'aria-pressed': String(chosen.has(n)),
      onclick: (ev) => {
        const b = ev.currentTarget;
        const on = b.getAttribute('aria-pressed') !== 'true';
        b.setAttribute('aria-pressed', String(on));
        on ? chosen.add(n) : chosen.delete(n);
        warn.hidden = true;
      }
    }, p.t));
    const warn = el('div', { class: 'spot-warn', hidden: true }, el('p', { text: U.noneSelected }),
      button(U.confirmEmpty, () => commit(), 'button quiet'));
    function commit() {
      S.answers[phase][S.i] = [...chosen].sort((a, b) => a - b);
      if (S.i + 1 < cases.length) S.i += 1;
      else if (phase === 'pre') { S.stage = 'bridge'; S.phase = 'lesson'; S.i = 0; }
      else { S.stage = 'result'; }
      save(); render();
    }
    show(
      el('p', { class: 'spot-progress', text: `${phase === 'pre' ? U.pre : U.post} · ${fill(U.caseOf, { n: S.i + 1, t: cases.length })}` }),
      el('h2', { text: c.title }),
      el('p', { class: 'spot-how', text: U.testHow }),
      el('div', { class: 'spot-pair' }, sourceBox(U.source, c.source),
        el('div', { class: 'spot-answer' }, el('p', { class: 'spot-label', text: U.answer }), el('p', { class: 'spot-parts' }, ...parts))),
      warn,
      el('p', { class: 'actions' }, button(U.confirm, () => (chosen.size ? commit() : (warn.hidden = false, warn.querySelector('button').focus())))));
  }

  // ---------- practice ----------
  function renderBridge(text, label, next) {
    const cut = text.indexOf('. ') + 1;
    show(el('h2', { text: text.slice(0, cut - 1) }), el('p', { class: 'spot-lead', text: text.slice(cut).trim() }),
      el('p', { class: 'actions' }, button(label, next)));
  }

  function renderLesson() {
    const n = S.i;
    const progress = el('p', { class: 'spot-progress', text: `${U.practice} · ${fill(U.stepOf, { n: n + 1, t: LESSON_STEPS })}` });
    const nextStep = () => {
      if (n + 1 < LESSON_STEPS) S.i += 1;
      else { S.stage = 'bridge'; S.phase = 'post'; S.i = 0; }
      save(); render();
    };
    if (n === 0) {
      show(progress, el('h2', { text: U.method }),
        el('ol', { class: 'spot-method' }, U.methodSteps.map((t) => el('li', { text: t }))),
        el('p', { class: 'actions' }, button(U.next, nextStep)));
      return;
    }
    const step = D.lesson[n - 1];
    const ex = step.example;
    const at = ex.answer.indexOf(ex.wrong);
    const feedback = el('div', { class: 'spot-feedback', role: 'status' });
    const next = el('p', { class: 'actions', hidden: true }, button(U.next, nextStep));
    const parts = step.practice.parts.map((p) => el('button', {
      type: 'button', class: 'spot-part',
      onclick: (ev) => {
        const b = ev.currentTarget;
        if (p.type) {
          b.classList.add('is-error');
          parts.forEach((x) => { x.disabled = true; });
          feedback.replaceChildren(el('p', {}, el('strong', { text: U.right + ' ' }), p.why));
          next.hidden = false;
          next.querySelector('button').focus();
        } else {
          b.classList.add('is-ok');
          feedback.replaceChildren(el('p', {}, el('strong', { text: U.wrong + ' ' }), p.why + ' ' + U.again));
        }
      }
    }, p.t));
    show(progress, el('h2', { text: U.types[step.type] }),
      el('div', { class: 'spot-rule' }, el('h3', { text: U.rule }), el('p', { text: step.rule })),
      el('div', { class: 'spot-example' }, el('h3', { text: U.example }),
        el('div', { class: 'spot-pair' }, sourceBox(U.source, ex.source),
          el('div', { class: 'spot-answer' }, el('p', { class: 'spot-label', text: U.answer }),
            el('p', {}, ex.answer.slice(0, at), el('mark', { text: ex.wrong }), ex.answer.slice(at + ex.wrong.length)))),
        el('p', { class: 'spot-why', text: ex.why })),
      el('div', { class: 'spot-try' }, el('h3', { text: U.yourTurn }),
        el('div', { class: 'spot-pair' }, sourceBox(U.source, step.practice.source),
          el('div', { class: 'spot-answer' }, el('p', { class: 'spot-label', text: U.answer }), el('p', { class: 'spot-parts' }, ...parts)))),
      feedback, next);
  }

  // ---------- score ----------
  function score(cases, answers) {
    let found = 0, total = 0, alarms = 0;
    const missed = [];
    cases.forEach((c, ci) => {
      const marked = new Set(answers[ci] || []);
      c.parts.forEach((p, pi) => {
        if (p.type) { total += 1; if (marked.has(pi)) found += 1; else missed.push({ c, p }); }
        else if (marked.has(pi)) alarms += 1;
      });
    });
    return { found, total, alarms, missed };
  }

  function bar(label, value, total) {
    return el('div', { class: 'spot-bar' }, el('span', { class: 'spot-bar-label', text: label }),
      el('span', { class: 'spot-bar-track', 'aria-hidden': 'true' }, el('span', { class: 'spot-bar-fill', style: `width:${total ? (100 * value) / total : 0}%` })),
      el('span', { class: 'spot-bar-value', text: `${value} ${U.of} ${total}` }));
  }

  function review(title, cases, answers) {
    return el('div', { class: 'spot-review-set' }, el('h4', { text: title }), cases.map((c, ci) => {
      const marked = new Set(answers[ci] || []);
      return el('div', { class: 'spot-review-case' }, el('p', { class: 'spot-case', text: c.title }),
        el('ul', {}, c.parts.map((p, pi) => el('li', { class: p.type ? 'is-error' : 'is-ok' },
          el('strong', { text: `${p.type ? U.errorLabel + ' · ' + U.types[p.type] : U.okLabel} · ${marked.has(pi) ? U.yourMark : U.notMarked}` }),
          el('span', { class: 'spot-quote', text: `${U.quote[0]}${p.t}${U.quote[1]}` }), el('span', { text: p.why })))));
    }));
  }

  function renderResult() {
    const pre = score(D.sets[S.pre], S.answers.pre);
    const post = score(D.sets[S.post], S.answers.post);
    const diff = post.found > pre.found ? U.diffUp : post.found < pre.found ? U.diffDown : U.diffSame;
    const bonusPart = S.bonus
      ? el('p', { class: 'spot-bonus-result', text: fill(U.bonusResult, S.bonus) })
      : el('div', { class: 'spot-bonus' }, el('h3', { text: U.bonusTitle }), el('p', { text: U.bonusLead }),
        el('p', { class: 'actions' }, button(U.bonusStart, () => { S.stage = 'bonus'; save(); render(); }, 'button quiet')));
    show(
      el('h2', { text: U.resultTitle }),
      el('div', { class: 'spot-score' },
        el('div', {}, el('h3', { text: U.found }), bar(U.before, pre.found, pre.total), bar(U.after, post.found, post.total)),
        el('div', {}, el('h3', { text: U.falseAlarms }),
          el('p', { class: 'spot-alarms' }, `${U.before}: ${pre.alarms} · ${U.after}: ${post.alarms}`))),
      el('p', { class: 'spot-lead', text: fill(diff, { a: pre.found, b: post.found, t: post.total }) }),
      post.alarms > pre.alarms ? el('p', { class: 'spot-note', text: U.faUp }) : null,
      el('h3', { text: U.missedTitle }),
      post.missed.length
        ? el('ul', { class: 'spot-missed' }, post.missed.map(({ c, p }) => el('li', {}, el('strong', { text: U.types[p.type] }),
          el('span', { class: 'spot-quote', text: `${U.quote[0]}${p.t}${U.quote[1]}` }), el('span', { text: p.why }))))
        : el('p', { text: U.missedNone }),
      el('details', { class: 'spot-review' }, el('summary', { text: U.review }),
        review(U.pre, D.sets[S.pre], S.answers.pre), review(U.post, D.sets[S.post], S.answers.post)),
      el('p', { class: 'spot-note', text: U.limits }),
      bonusPart,
      el('p', { class: 'actions' }, el('a', { class: 'button quiet', href: D.lessonHref, text: U.lessonLink }),
        button(U.restart, restart, 'button quiet')));
  }

  // ---------- extra test: the answer is not split ----------
  function renderBonus() {
    const B = D.bonus;
    const words = [];
    const text = el('p', { class: 'spot-words', role: 'group', 'aria-label': U.answer });
    B.parts.forEach((p, pi) => {
      p.t.split(' ').forEach((w) => {
        const b = el('button', { type: 'button', class: 'spot-word', 'aria-pressed': 'false', tabindex: words.length ? '-1' : '0',
          onclick: () => b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')) }, w);
        b.dataset.part = String(pi);
        words.push(b);
        text.append(b, ' ');
      });
    });
    text.addEventListener('keydown', (ev) => {
      const at = words.indexOf(document.activeElement);
      if (at < 0) return;
      const to = { ArrowRight: at + 1, ArrowDown: at + 1, ArrowLeft: at - 1, ArrowUp: at - 1, Home: 0, End: words.length - 1 }[ev.key];
      if (to == null) return;
      ev.preventDefault();
      const target = words[Math.max(0, Math.min(words.length - 1, to))];
      words.forEach((w) => w.setAttribute('tabindex', '-1'));
      target.setAttribute('tabindex', '0');
      target.focus();
    });
    const done = () => {
      const touched = new Set(words.filter((w) => w.getAttribute('aria-pressed') === 'true').map((w) => Number(w.dataset.part)));
      const errs = B.parts.map((p, i) => (p.type ? i : -1)).filter((i) => i >= 0);
      S.bonus = { f: errs.filter((i) => touched.has(i)).length, t: errs.length, a: [...touched].filter((i) => !B.parts[i].type).length };
      save();
      words.forEach((w) => { w.disabled = true; if (B.parts[Number(w.dataset.part)].type) w.classList.add('is-error'); });
      const list = el('ul', { class: 'spot-missed' }, errs.map((i) => el('li', {}, el('strong', { text: U.types[B.parts[i].type] }),
        el('span', { class: 'spot-quote', text: `${U.quote[0]}${B.parts[i].t}${U.quote[1]}` }), el('span', { text: B.parts[i].why }))));
      app.querySelector('[data-bonus-actions]').replaceChildren(
        el('div', { role: 'status' }, el('p', { class: 'spot-lead', text: fill(U.bonusResult, S.bonus) }), list),
        el('p', { class: 'actions' }, button(U.next, () => { S.stage = 'result'; save(); render(); })));
    };
    show(el('h2', { text: U.bonusTitle }), el('p', { class: 'spot-how', text: U.bonusHow }),
      el('div', { class: 'spot-pair' }, sourceBox(U.source, B.source, B.title),
        el('div', { class: 'spot-answer' }, el('p', { class: 'spot-label', text: U.answer }), text)),
      el('div', { 'data-bonus-actions': '' }, el('p', { class: 'actions' }, button(U.confirm, done))));
  }

  // ---------- flow ----------
  function restart() {
    S = fresh(); save(); render();
  }

  function render() {
    if (!S) return;
    if (S.stage === 'test') return renderTest();
    if (S.stage === 'bridge' && S.phase === 'lesson')
      return renderBridge(U.toLesson, U.startLesson, () => { S.stage = 'lesson'; S.i = 0; save(); render(); });
    if (S.stage === 'lesson') return renderLesson();
    if (S.stage === 'bridge' && S.phase === 'post')
      return renderBridge(U.toPost, U.startPost, () => { S.stage = 'test'; S.i = 0; save(); render(); });
    if (S.stage === 'result') return renderResult();
    if (S.stage === 'bonus') return renderBonus();
  }

  const actions = intro.querySelector('[data-spot-actions]');
  if (S) {
    actions.replaceChildren(button(U.resume, render), button(U.restart, restart, 'button quiet'));
  } else {
    actions.querySelector('[data-spot-start]').addEventListener('click', restart);
  }
  actions.hidden = false;
})();
