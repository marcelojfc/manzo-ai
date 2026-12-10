"use strict";
/* Cognitive Flow: progressive enhancement. Static if JavaScript is unavailable. */
(() => {
  const root=document.querySelector('[data-ma-v2-section="hero"] .ma-v2-magic');
  if(!root)return;
  const pause=root.querySelector('[data-ma-v2-motion-control]');
  if(!pause)return;
  const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)');
  function update(paused){
    root.classList.toggle('ma-v2-motion-paused',paused);
    pause.setAttribute('aria-pressed',String(paused));
    pause.textContent=paused?pause.dataset.playShort:pause.dataset.pauseShort;
    pause.setAttribute('aria-label',paused?pause.dataset.play:pause.dataset.pause);
  }
  function preference(){
    if(reduced?.matches){
      delete root.dataset.maCfMotionReady;
      pause.hidden=true;
    }else{
      pause.hidden=false;
      root.dataset.maCfMotionReady="1";
    }
  }
  pause.addEventListener('click',()=>update(!root.classList.contains('ma-v2-motion-paused')));
  if('IntersectionObserver' in window){
    const observer=new IntersectionObserver(entries=>{
      if(!entries[0]?.isIntersecting)root.dataset.offscreen="1";
      else delete root.dataset.offscreen;
    },{threshold:0.05});
    observer.observe(root);
  }
  if(reduced?.addEventListener)reduced.addEventListener('change',preference);
  preference();
})();
