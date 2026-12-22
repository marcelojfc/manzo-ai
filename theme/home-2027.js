/* MANZO AI Home 2027: find the invented part, and close the phone menu. No storage, no network. */
(() => {
  'use strict';
  const trial = document.querySelector('.trial');
  if (trial) {
    const result = trial.querySelector('.trial-result');
    const solution = trial.querySelector('[data-solution]');
    solution.hidden = true;
    trial.classList.add('is-live');
    trial.addEventListener('click', event => {
      const part = event.target.closest('[data-part]');
      if (!part || trial.classList.contains('is-solved')) return;
      if (!part.hasAttribute('data-invented')) {
        part.classList.add('is-true');
        result.textContent = result.dataset.again;
        return;
      }
      trial.classList.add('is-solved');
      part.classList.add('is-invented');
      trial.querySelectorAll('[data-part]').forEach(b => b.setAttribute('aria-pressed', String(b === part)));
      result.textContent = '';
      solution.hidden = false;
      result.append(solution);
    });
  }
  const menu = document.querySelector('.bar-menu');
  if (menu) {
    document.addEventListener('click', event => { if (!menu.contains(event.target)) menu.open = false; });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.open) { menu.open = false; menu.firstElementChild.focus(); }
    });
  }
})();
/* MANZO AI entrance: the bull assembles like a machine, the three language doors unfold.
   Links work from the first frame; nothing waits for the animation. Off with reduced motion. */
(() => {
  'use strict';
  const gate = document.querySelector('body.gate');
  const h1 = gate && gate.querySelector('.gate-top h1');
  const img = h1 && h1.querySelector('img');
  if (!img || typeof h1.animate !== 'function') return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const NS = 'http://www.w3.org/2000/svg';
  // The five plates of the emblem. The face is a hole in the head; the core fills it with light.
  const PLATES = [
    ['crest', 'M854,187 L847,178 L515,15 L177,178 L171,186 L171,195 L181,205 L257,230 L512,105 L770,231 L848,203 L853,197Z', 'nonzero'],
    ['head', 'M883,77 L903,124 L911,156 L911,180 L906,199 L899,212 L885,227 L847,245 L714,275 L686,285 L509,421 L331,282 L161,240 L138,226 L125,212 L117,197 L113,163 L123,121 L143,77 L112,95 L70,129 L42,160 L22,195 L15,225 L16,252 L24,278 L38,300 L73,329 L183,383 L210,400 L221,412 L229,435 L232,537 L236,564 L331,636 L348,653 L364,681 L368,694 L397,858 L511,953 L581,897 L622,859 L654,690 L674,652 L692,634 L786,566 L790,557 L795,429 L804,409 L828,390 L956,325 L986,298 L1000,275 L1007,251 L1008,224 L1000,191 L991,174 L970,145 L938,114Z M685,447 L687,473 L684,513 L609,571 L578,764 L509,825 L443,763 L413,573 L339,515 L337,449 L499,571 L511,577Z', 'evenodd'],
    ['cheek-l', 'M110,381 L120,573 L126,613 L132,631 L148,655 L180,686 L357,837 L343,756 L329,700 L234,620 L214,600 L204,583 L198,555 L190,440 L186,430 L169,416Z', 'nonzero'],
    ['cheek-r', 'M913,380 L843,423 L837,430 L833,442 L825,558 L820,579 L807,601 L789,619 L694,699 L682,741 L663,835 L721,790 L826,701 L873,657 L887,638 L896,617 L903,576Z', 'nonzero'],
    ['core', 'M685,447 L687,473 L684,513 L609,571 L578,764 L509,825 L443,763 L413,573 L339,515 L337,449 L499,571 L511,577Z', 'nonzero']
  ];
  // Where each plate starts, in emblem widths: x, y, z, rotateX, rotateY, rotateZ.
  const FROM = {
    crest: [0, -2.6, 2, -150, 0, 0], head: [0, 2.4, -3, 110, 180, 0],
    'cheek-l': [-3.4, .4, 1, 0, -120, -40], 'cheek-r': [3.4, .4, 1, 0, 120, 40], core: [0, 0, 3, 0, 0, 180]
  };
  const ORDER = { head: 0, 'cheek-l': 1, 'cheek-r': 1, crest: 2, core: 3 };
  const mech = document.createElement('span');
  mech.className = 'mech';
  mech.setAttribute('aria-hidden', 'true');
  for (const [name, d, rule] of PLATES) {
    const plate = document.createElement('span');
    plate.className = 'mech-plate mech-' + name;
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 1024 969');
    const path = document.createElementNS(NS, 'path');
    path.setAttribute('d', d);
    path.setAttribute('fill-rule', rule);
    svg.append(path);
    plate.append(svg);
    mech.append(plate);
  }
  const blueprint = document.createElement('span');
  blueprint.className = 'mech-blueprint';
  blueprint.innerHTML = '<svg viewBox="-60 -60 1144 1089"><circle cx="512" cy="484" r="520"/><circle cx="512" cy="484" r="380"/><path d="M-40 484H1064M512 -40V1008M150 120L874 848M874 120L150 848"/></svg>';
  mech.prepend(blueprint);
  const word = h1.querySelector('span');
  const letters = document.createElement('span');
  letters.className = 'mech-word';
  letters.setAttribute('aria-hidden', 'true');
  for (const ch of word.textContent) {
    const l = document.createElement('span');
    l.className = 'mech-letter';
    l.textContent = ch === ' ' ? '\u00a0' : ch;
    letters.append(l);
  }
  const replay = document.createElement('button');
  replay.type = 'button';
  replay.className = 'mech-replay';
  replay.textContent = '\u21bb';
  replay.setAttribute('aria-label', 'Ripeti l\u2019assemblaggio \u00b7 Repetir el montaje \u00b7 Replay the assembly');
  replay.title = 'Replay';
  img.after(mech);
  word.after(letters);
  word.classList.add('mech-sr');
  gate.querySelector('.gate-top').append(replay);
  gate.classList.add('is-mech');

  const running = [];
    const play = (el, frames, options) => {
    try { const a = el.animate(frames, { fill: 'backwards', ...options }); running.push(a); return a; }
    catch { return { finished: Promise.resolve(), cancel() {} }; }
  };
  function sparks(at, size, delay, colors) {
    for (let i = 0; i < 28; i++) {
      const s = document.createElement('i');
      s.className = 'mech-spark';
      s.style.left = at.x + 'px';
      s.style.top = at.y + 'px';
      s.style.background = colors[i % colors.length];
      gate.append(s);
      const a = i / 28 * Math.PI * 2 + Math.random() * .25, r = size * (.55 + Math.random() * .7);
      play(s, [
        { transform: 'translate(-50%,-50%) scale(1.4)', opacity: 1 },
        { transform: `translate(calc(-50% + ${Math.cos(a) * r}px),calc(-50% + ${Math.sin(a) * r}px)) scale(.15) rotate(${i * 40}deg)`, opacity: 0 }
      ], { duration: 650 + Math.random() * 350, delay, easing: 'cubic-bezier(.1,.8,.3,1)', fill: 'both' }).finished.then(() => s.remove(), () => s.remove());
    }
  }
  function stop() {
    running.splice(0).forEach(a => a.cancel());
    gate.querySelectorAll('.mech-spark').forEach(s => s.remove());
    gate.classList.remove('is-assembling');
  }
  function run() {
    stop();
    if (reduce.matches) return;
    gate.classList.add('is-assembling');
    const ease = 'cubic-bezier(.16,1,.3,1)';
    // The emblem is built big in the middle of the screen, then flies to its place.
    const r = mech.getBoundingClientRect(), host = gate.getBoundingClientRect();
    const big = Math.min(innerWidth * .46, innerHeight * .42, 420) / (r.width || 60);
    const dx = innerWidth / 2 - (r.left + r.width / 2), dy = innerHeight * .46 - (r.top + r.height / 2);
    const w = (r.width || 60) * big, LAND = 1250;
    const centre = { x: innerWidth / 2 - host.left, y: innerHeight * .46 - host.top };
    play(mech, [{ transform: `translate(${dx}px,${dy}px) scale(${big})` }, { transform: `translate(${dx}px,${dy}px) scale(${big})`, offset: .6 }, { transform: 'none' }], { duration: LAND / .6, easing: 'cubic-bezier(.7,0,.2,1)' });
    play(blueprint, [{ opacity: 0, transform: 'scale(.5) rotate(-40deg)' }, { opacity: .9, offset: .3 }, { opacity: 0, transform: 'scale(1.2) rotate(25deg)' }], { duration: 1300, easing: 'ease-out' });
    mech.querySelectorAll('.mech-plate').forEach(plate => {
      const name = plate.className.split('mech-').pop();
      const [x, y, z, rx, ry, rz] = FROM[name], delay = 60 + ORDER[name] * 190;
      const from = `translate3d(${x * w / big}px,${y * w / big}px,${z * w / big}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)`;
      if (name === 'core') {
        play(plate, [{ opacity: 0, transform: from + ' scale(1.6)' }, { opacity: 1, transform: 'scale(1.2)', offset: .5 }, { opacity: 1, transform: 'none', offset: .66 }, { opacity: 0, transform: 'none' }], { duration: 1500, delay });
        return;
      }
      play(plate, [{ opacity: 0, transform: from }, { opacity: 1, offset: .2 }, { opacity: 1, transform: 'translate3d(0,0,0) scale(1.07)', offset: .8 }, { opacity: 1, transform: 'none' }], { duration: 860, delay, easing: ease });
      play(plate, [{ filter: 'brightness(1)' }, { filter: 'brightness(3) drop-shadow(0 0 12px #8fd3ff)' }, { filter: 'brightness(1)' }], { duration: 360, delay: delay + 690, easing: 'ease-out', fill: 'none' });
    });
    sparks(centre, w, 900, ['var(--blue)', 'var(--teal)', 'var(--coral)', 'var(--invented)']);
    letters.querySelectorAll('.mech-letter').forEach((l, i) => {
      play(l, [{ opacity: 0, transform: 'translateY(.35em) rotateX(-100deg)', filter: 'blur(4px)' }, { opacity: 1, transform: 'translateY(-.04em) rotateX(12deg)', filter: 'blur(0)', offset: .7 }, { opacity: 1, transform: 'none' }], { duration: 560, delay: LAND + 380 + i * 55, easing: ease });
    });
    play(letters, [{ backgroundPosition: '-160% 0' }, { backgroundPosition: '260% 0' }], { duration: 900, delay: LAND + 900, easing: 'ease-in-out', fill: 'none', pseudoElement: '::after' });
    const stacked = matchMedia('(max-width: 760px)').matches;
    gate.querySelectorAll('.door').forEach((door, i) => {
      const fold = stacked ? 'rotateX(-82deg)' : 'rotateY(-86deg)', at = LAND + 150 + i * 150;
      play(door, [{ opacity: 0, transform: `perspective(1400px) ${fold}` }, { opacity: 1, transform: `perspective(1400px) ${stacked ? 'rotateX(5deg)' : 'rotateY(5deg)'}`, offset: .72 }, { opacity: 1, transform: 'perspective(1400px)' }], { duration: 900, delay: at, easing: ease });
      [...door.children].forEach((child, j) => play(child, [{ opacity: 0, transform: 'translateY(26px)' }, { opacity: 1, transform: 'none' }], { duration: 600, delay: at + 380 + j * 70, easing: ease }));
      play(door, [{ backgroundPosition: '-130% 0' }, { backgroundPosition: '230% 0' }], { duration: 1100, delay: at + 640, easing: 'ease-in-out', fill: 'none', pseudoElement: '::after' });
    });
    Promise.allSettled(running.map(a => a.finished)).then(() => gate.classList.remove('is-assembling'));
  }
  // Light the core in the colour of the language under the pointer or the keyboard focus.
  const light = loc => { gate.dataset.lit = loc || ''; };
  gate.querySelectorAll('.door').forEach(door => {
    const loc = door.getAttribute('lang');
    door.addEventListener('pointerenter', () => light(loc));
    door.addEventListener('pointerleave', () => light(''));
    door.addEventListener('focus', () => light(loc));
    door.addEventListener('blur', () => light(''));
  });
  // On a mouse, the emblem follows the pointer a little.
  if (matchMedia('(pointer: fine)').matches) {
    let frame = 0;
    gate.addEventListener('pointermove', e => {
      if (reduce.matches || frame) return;
      frame = requestAnimationFrame(() => {
        frame = 0;
        const r = mech.getBoundingClientRect();
        const dx = (e.clientX - r.left - r.width / 2) / innerWidth, dy = (e.clientY - r.top - r.height / 2) / innerHeight;
        mech.style.setProperty('--tilt-x', (-dy * 28).toFixed(2) + 'deg');
        mech.style.setProperty('--tilt-y', (dx * 34).toFixed(2) + 'deg');
      });
    });
  }
  replay.addEventListener('click', run);
  const sync = () => { replay.hidden = reduce.matches; if (reduce.matches) stop(); };
  reduce.addEventListener('change', sync);
  sync();
  run();
})();
