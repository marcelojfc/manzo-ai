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
