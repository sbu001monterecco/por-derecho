
/* PD-SP-WORKFORCE-BAND2-20261222-001 · keep the requested heading in view
   when earlier sections finish loading. Never follow the reader's scrolling. */
(() => {
  'use strict';
  const hash = location.hash;
  if (!/^#(?:band2-work-20261222|b2w-(?:jobs|dates|actors|office|stages|finance|future|review|recruit))$/.test(hash)) return;
  const panel = document.getElementById('band2-work-20261222');
  const target = document.getElementById(hash.slice(1));
  if (!panel || !target || !panel.contains(target)) return;
  if (performance.getEntriesByType('navigation')[0]?.type === 'back_forward') return;
  const stop = new AbortController();
  const {signal} = stop;
  let observer, timer, frame;
  const finish = () => {
    stop.abort();
    observer?.disconnect();
    clearTimeout(timer);
    cancelAnimationFrame(frame);
  };
  const align = () => {
    if (signal.aborted || location.hash !== hash || !target.isConnected) return;
    const heading = target.querySelector('h2,h3') || target;
    const rect = heading.getBoundingClientRect();
    if (rect.height && (rect.top < Math.min(96, innerHeight / 4) || rect.bottom > innerHeight)) {
      target.scrollIntoView({behavior:'instant',block:'start'});
    }
  };
  const schedule = () => {
    if (signal.aborted) return;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(align);
  };
  for (const event of ['wheel','touchstart','pointerdown','keydown','hashchange','pagehide']) {
    window.addEventListener(event, finish, {capture:true, passive:true, once:true, signal});
  }
  timer = setTimeout(finish, 45000);
  if (typeof ResizeObserver === 'function') {
    observer = new ResizeObserver(schedule);
    observer.observe(document.body);
  }
  const loaded = () => {
    clearTimeout(timer);
    timer = setTimeout(finish, 4500);
    document.fonts?.ready.then(schedule);
    schedule();
  };
  if (document.readyState === 'complete') loaded();
  else window.addEventListener('load',loaded,{once:true,signal});
  schedule();
})();
