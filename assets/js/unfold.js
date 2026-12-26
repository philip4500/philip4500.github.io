// The demo bracket, folded or flat. Bend allowance = angle * (R + K*t), the same rule the drawing tool uses.
const root = document.querySelector('[data-unfold]');
if (root) {
  const c = root.querySelector('canvas'), x = c.getContext('2d'), s = root.querySelector('input'), out = root.querySelector('output');
  const t = 2, R = 3, K = .3183, A = 70, FL = 45, BA = 70 * Math.PI / 180 * (R + K * t), LEN = A + BA + FL, WID = 60;
  const arc = (cx, cy, r, a, b, n = 10) => Array.from({ length: n + 1 }, (_, i) => { const q = (a + (b - a) * i / n) * Math.PI / 180; return [cx + r * Math.cos(q), cy + r * Math.sin(q)]; });
  const line = (x0, x1, y, n) => Array.from({ length: n + 1 }, (_, i) => [x0 + (x1 - x0) * i / n, y]);
  const outline = [...arc(8, 8, 8, 180, 270), ...line(8, A, 0, 2), ...line(A, A + BA, 0, 14), ...arc(LEN - 8, 8, 8, 270, 360), ...arc(LEN - 8, WID - 8, 8, 0, 90), ...line(A + BA, A, WID, 14), ...arc(8, WID - 8, 8, 90, 180)];
  const holes = [[15, 15, 2.65], [15, 45, 2.65], [45, 30, 8], [LEN - 17, 15, 2.15], [LEN - 17, 45, 2.15]].map(h => arc(h[0], h[1], h[2], 0, 360, 32));
  let W, H, D, raf;
  const css = n => getComputedStyle(root).getPropertyValue(n);
  function draw() {
    raf = 0; const ang = +s.value * Math.PI / 180, r = ang > 1e-4 ? BA / ang - K * t : 1e6;
    out.textContent = `${Math.round(+s.value)}°`;
    // u along the strip, v across, h = height above the face on the inside of the bend.
    const map = (u, v, h) => {
      if (u <= A) return [u, v, h];
      const q = Math.min(1, (u - A) / BA) * ang, ex = Math.max(0, u - A - BA);
      const rr = r - h; let X = A, Z = h;
      if (ang > 1e-4) { X += rr * Math.sin(q); Z = r - rr * Math.cos(q); } else X += Math.min(u - A, BA);
      return [X + ex * Math.cos(ang), v, Z + ex * Math.sin(ang)];
    };
    const k = Math.min(W / 142, H / 118), px = W * .52, py = H * .66;
    const pr = p => { const X = 56 - p[0], Y = p[1] - 30, Z = p[2]; return [px + k * (X * .88 - Y * .5), py + k * (X * .26 + Y * .42 - Z * .86)]; };
    const path = (pts, h) => pts.forEach((p, i) => { const q = pr(map(p[0], p[1], h)); x[i ? 'lineTo' : 'moveTo'](q[0], q[1]); });
    x.clearRect(0, 0, W, H); x.lineJoin = 'round'; x.lineWidth = 1.6;
    const edge = css('--ink'), face = css('--face'), sideC = css('--side');
    const face2 = h => { x.beginPath(); path(outline, h); x.closePath(); for (const o of holes) { path(o, h); x.closePath(); } };
    x.strokeStyle = edge; x.fillStyle = sideC; face2(-t); x.fill('evenodd'); x.stroke();
    const n = outline.length;
    for (let i = 0; i < n; i++) { const a = outline[i], b = outline[(i + 1) % n], q = [[a, 0], [b, 0], [b, -t], [a, -t]].map(([p, h]) => pr(map(p[0], p[1], h))); x.beginPath(); q.forEach((p, j) => x[j ? 'lineTo' : 'moveTo'](p[0], p[1])); x.fill(); }
    x.fillStyle = face; face2(0); x.fill('evenodd'); x.stroke();
    x.setLineDash([5, 4]); x.lineWidth = 1; for (const u of [A, A + BA]) { x.beginPath(); path([[u, 0], [u, WID]], 0); x.stroke(); } x.setLineDash([]);
  }
  const go = () => { raf ||= requestAnimationFrame(draw); };
  s.addEventListener('input', go); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', go);
  new ResizeObserver(() => { const r = c.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); W = r.width; H = r.height; c.width = W * d; c.height = H * d; x.setTransform(d, 0, 0, d, 0, 0); go(); }).observe(c);
}
