// Content and privacy checks for "Spot the error in 20 minutes".
// Run: node --test theme/tests/test_spot_the_error.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const here = new URL('../../', import.meta.url);
const load = (loc) => JSON.parse(readFileSync(new URL(`editorial/learning/spot-the-error/${loc}.json`, here), 'utf8'));
const data = { it: load('it'), es: load('es'), en: load('en') };
const TYPES = ['added', 'number', 'general', 'cause', 'who'];
const errs = (c) => c.parts.filter((p) => p.type);

test('the two sets have the same size and the same kinds of error', () => {
  for (const [loc, d] of Object.entries(data)) {
    const kinds = (s) => d.sets[s].flatMap(errs).map((p) => p.type).sort();
    assert.deepEqual(kinds('A'), kinds('B'), loc);
    assert.deepEqual([...kinds('A')].sort(), [...TYPES].sort(), loc);
    for (const s of ['A', 'B']) {
      assert.equal(d.sets[s].length, 3, loc);
      assert.deepEqual(d.sets[s].map((c) => c.parts.length), [5, 5, 5], loc);
      // Each test case mixes errors and correct parts, so marking everything costs points.
      for (const c of d.sets[s]) assert.ok(errs(c).length >= 1 && errs(c).length < c.parts.length, `${loc} ${c.title}`);
    }
  }
});

test('the three languages have the same structure', () => {
  const shape = (d) => JSON.stringify({
    ui: Object.keys(d.ui).sort(),
    sets: ['A', 'B'].map((s) => d.sets[s].map((c) => c.parts.map((p) => p.type || ''))),
    lesson: d.lesson.map((l) => [l.type, l.practice.parts.map((p) => p.type || '')]),
    bonus: d.bonus.parts.map((p) => p.type || ''),
  });
  assert.equal(shape(data.es), shape(data.it));
  assert.equal(shape(data.en), shape(data.it));
});

test('every part explains why, and every example shows its error', () => {
  for (const [loc, d] of Object.entries(data)) {
    const all = [...d.sets.A, ...d.sets.B, ...d.lesson.map((l) => l.practice), d.bonus].flatMap((c) => c.parts);
    for (const p of all) assert.ok(p.t && p.why, `${loc}: ${p.t}`);
    for (const l of d.lesson) {
      assert.ok(l.example.answer.includes(l.example.wrong), `${loc}: ${l.type}`);
      assert.equal(errs(l.practice).length, 1, `${loc}: ${l.type}`);
    }
    assert.deepEqual(d.lesson.map((l) => l.type), TYPES, loc);
    assert.ok(d.ui.honest && d.ui.privacy && d.ui.limits, loc);
  }
});

test('the practice sends nothing and keeps nothing after the tab closes', () => {
  const js = readFileSync(new URL('theme/spot-the-error.js', here), 'utf8');
  for (const banned of ['fetch(', 'XMLHttpRequest', 'sendBeacon', 'localStorage', 'document.cookie', 'indexedDB', 'WebSocket']) {
    assert.ok(!js.includes(banned), banned);
  }
  assert.ok(js.includes('sessionStorage'));
});
