// Clips play only while visible, never when reduced motion is on. The button always wins.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('.clip').forEach(box => {
  const v = box.querySelector('video'), b = box.querySelector('button'); let hold = calm;
  const sync = () => { b.setAttribute('aria-label', v.paused ? b.dataset.play : b.dataset.pause); box.classList.toggle('paused', v.paused); };
  b.hidden = false; b.addEventListener('click', () => { hold = !v.paused; v.paused ? v.play() : v.pause(); });
  v.addEventListener('play', sync); v.addEventListener('pause', sync); sync();
  new IntersectionObserver(e => { e[0].isIntersecting ? hold || v.play().catch(() => {}) : v.pause(); }, { threshold: .4 }).observe(v);
});
