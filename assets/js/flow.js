// Streamlines around a Joukowski airfoil: exact potential flow, no viscosity, no stall.
// Everything is computed in the circle plane (zeta) and mapped with z = zeta + 1/zeta.
const root = document.querySelector('[data-flow]');
if (root) init(root);

function init(root) {
  const canvas = root.querySelector('canvas'), ctx = canvas.getContext('2d');
  const slider = root.querySelector('input[type=range]'), radios = [...root.querySelectorAll('input[type=radio]')];
  const outA = root.querySelector('[data-out=angle]'), outC = root.querySelector('[data-out=cl]'), outF = root.querySelector('[data-out=force]');
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const fmt = new Intl.NumberFormat(document.documentElement.lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const E = 0.09, CAMBER = 0.11, DT = 0.045;
  let side = 1, sideGoal = 1, ang = +slider.value, angGoal = ang, lines = [], foil = [], cl = 0;
  const air = root.querySelector('.air'), pause = root.querySelector('.pause'), live = root.querySelector('[role=status]');
  const ARROW = 0.5;
  let W = 0, H = 0, S = 1, xmin = 0, xmax = 0, wide = true, fade = 0, paused = false, say = 0, ox = 0, oy = 0, clock = 0, last = 0, visible = true, raf = 0, dirty = true;

  function solve() {
    const a = side * ang * Math.PI / 180, k = side * CAMBER, R = Math.hypot(1 + E, k), beta = Math.asin(k / R);
    const G = 4 * Math.PI * R * Math.sin(a + beta), ca = Math.cos(a), sa = Math.sin(a), R2 = R * R, g = G / (2 * Math.PI);
    // Rotate by -a so the free stream is horizontal on screen.
    const toScreen = (x, y) => {
      const d = x * x + y * y, zx = x + x / d, zy = y - y / d;
      return [zx * ca + zy * sa, zy * ca - zx * sa];
    };
    foil = [];
    for (let i = 0; i <= 160; i++) { const t = i / 160 * 2 * Math.PI; foil.push(toScreen(-E + R * Math.cos(t), k + R * Math.sin(t))); }
    xmin = 9; xmax = -9; for (const p of foil) { xmin = Math.min(xmin, p[0]); xmax = Math.max(xmax, p[0]); }
    let c0 = 9, c1 = -9; // chord before rotation
    for (let i = 0; i <= 160; i++) { const t = i / 160 * 2 * Math.PI, x = -E + R * Math.cos(t), y = k + R * Math.sin(t), X = x + x / (x * x + y * y); c0 = Math.min(c0, X); c1 = Math.max(c1, X); }
    cl = 2 * G / (c1 - c0);

    const v = [0, 0, 0];
    const vel = (x, y) => {
      const dx = x + E, dy = y - k, d = dx * dx + dy * dy, ix = dx / d, iy = -dy / d;       // 1/(zeta-c)
      const i2x = ix * ix - iy * iy, i2y = 2 * ix * iy;
      const wx = ca - R2 * (ca * i2x - sa * i2y) - g * iy, wy = -sa - R2 * (ca * i2y + sa * i2x) + g * ix;
      const m = x * x + y * y, m2 = m * m, px = 1 - (x * x - y * y) / m2, py = 2 * x * y / m2; // z' = 1 - 1/zeta^2
      const pp = Math.max(px * px + py * py, 0.004);
      const qx = (wx * px + wy * py) / pp, qy = (wy * px - wx * py) / pp;                    // dW/dz
      v[0] = (qx * px - qy * py) / pp; v[1] = (-qy * px - qx * py) / pp;                     // conj(dW/dz)/z'
      v[2] = Math.hypot(qx, qy);
    };
    const x0 = -(ox / S) - 0.6, x1 = (W - ox) / S + 0.4, top = oy / S + 0.8, bot = (oy - H) / S - 0.8;
    const gap = Math.max(0.21, (top - bot) / 34);
    lines = [];
    for (let ys = bot; ys <= top; ys += gap) {
      const zx = x0 * ca - ys * sa, zy = x0 * sa + ys * ca;                                  // back to body axes
      const rx = zx * zx - zy * zy - 4, ry = 2 * zx * zy, m = Math.hypot(rx, ry);
      let qx = Math.sqrt((m + rx) / 2), qy = Math.sign(ry || 1) * Math.sqrt((m - rx) / 2);
      if (qx * zx + qy * zy < 0) { qx = -qx; qy = -qy; }
      let x = (zx + qx) / 2, y = (zy + qy) / 2;
      const pts = []; let near = 9;
      for (let i = 0; i < 700; i++) {
        vel(x, y); const s = v[2], p = toScreen(x, y);
        pts.push(ox + p[0] * S, oy - p[1] * S, s);
        if (p[0] > x1) break;
        const hx = x + v[0] * DT / 2, hy = y + v[1] * DT / 2; vel(hx, hy);
        x += v[0] * DT; y += v[1] * DT;
        const dx = x + E, dy = y - k, r = Math.hypot(dx, dy); near = Math.min(near, r / R);
        if (r < R * 1.002) { x = -E + dx / r * R * 1.002; y = k + dy / r * R * 1.002; }
      }
      pts.near = near; lines.push(pts);
    }
  }

  function draw() {
    ctx.clearRect(0, 0, W, H); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.strokeStyle = 'rgba(255,255,255,.17)'; ctx.lineWidth = 1; ctx.beginPath();
    for (const p of lines) { ctx.moveTo(p[0], p[1]); for (let i = 3; i < p.length; i += 3) ctx.lineTo(p[i], p[i + 1]); }
    ctx.stroke();
    if (!calm.matches) {
      // Equal time steps between points, so dashes really speed up where the air does.
      const every = 46, len = 13;
      lines.forEach((p, n) => {
        if (p.near < 1.03) return; // hugs the wing: a bright dash there looks like a bump
        const N = p.length / 3, phase = (clock / DT + n * 17.3) % every;
        for (let h = phase; h < N + len; h += every) {
          const a = Math.max(0, Math.floor(h - len)), b = Math.min(N - 1, Math.floor(h)); if (b - a < 1) continue;
          const s = p[b * 3 + 2];
          ctx.strokeStyle = `rgba(255,255,255,${Math.min(1, 0.2 + 0.5 * s * s).toFixed(2)})`; ctx.lineWidth = 1.7;
          ctx.beginPath(); ctx.moveTo(p[a * 3], p[a * 3 + 1]);
          for (let i = a + 1; i <= b; i++) ctx.lineTo(p[i * 3], p[i * 3 + 1]);
          ctx.stroke();
        }
      });
    }
    // Let the lines fade out before they reach the text.
    ctx.globalCompositeOperation = 'destination-out';
    const g = wide ? ctx.createLinearGradient(fade - 60, 0, fade + 130, 0) : ctx.createLinearGradient(0, fade - 24, 0, fade + 36);
    g.addColorStop(0, '#000'); g.addColorStop(1, 'transparent'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#fff'; ctx.beginPath();
    foil.forEach((p, i) => ctx[i ? 'lineTo' : 'moveTo'](ox + p[0] * S, oy - p[1] * S)); ctx.closePath(); ctx.fill();
    // Resulting force at the centre of pressure (fit to the integrated surface pressure).
    const xcp = Math.min(0.5, 0.26 + 0.15 / Math.max(Math.abs(cl), 0.3)), fx = ox + S * (xmin + xcp * (xmax - xmin));
    const L = cl * S * ARROW, up = Math.sign(cl) || 1;
    if (Math.abs(L) > 14) {
      const y0 = oy - up * S * 0.34, y1 = y0 - L;
      ctx.strokeStyle = ctx.fillStyle = '#ffd60a'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(fx, y0); ctx.lineTo(fx, y1 + up * 8); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(fx, y1 - up * 5); ctx.lineTo(fx - 9, y1 + up * 11); ctx.lineTo(fx + 9, y1 + up * 11); ctx.fill();
    }
  }

  function text() {
    outA.textContent = `${Math.round(angGoal)}°`;
    slider.setAttribute('aria-valuetext', `${Math.round(angGoal)}°`);
    outC.textContent = fmt.format(Math.abs(cl)); outF.textContent = outF.dataset[cl >= 0 ? 'up' : 'down'];
  }

  function tick(t) {
    raf = 0; const dt = Math.min(0.05, (t - last) / 1000 || 0); last = t; if (!paused) clock += dt * 1.15;
    const k = calm.matches ? 1 : 1 - Math.exp(-dt * 6);
    if (Math.abs(sideGoal - side) > 1e-3 || Math.abs(angGoal - ang) > 1e-2) { side += (sideGoal - side) * k; ang += (angGoal - ang) * k; dirty = true; }
    if (dirty) { solve(); text(); dirty = false; }
    draw(); const moving = Math.abs(sideGoal - side) > 1e-3 || Math.abs(angGoal - ang) > 1e-2; if (calm.matches ? moving : moving || !paused) go();
  }
  const go = () => { if (!raf && visible && !document.hidden) raf = requestAnimationFrame(tick); };

  function size() {
    const r = canvas.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
    W = r.width; H = r.height; canvas.width = W * d; canvas.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0);
    const a = air.getBoundingClientRect(); wide = innerWidth > 1100;
    // Wing about 4 S wide; the arrow needs 1.45 S plus its head on either side.
    S = Math.min(wide ? (W - (a.left - r.left)) * 0.2 : W * 0.2, (a.height / 2 - 14) / 1.45, 165);
    ox = wide ? a.left - r.left + Math.max(a.width * 0.52, S * 2.15) : W * 0.5; oy = a.top - r.top + a.height / 2;
    fade = wide ? a.left - r.left - 20 : a.top - r.top; dirty = true;
    cancelAnimationFrame(raf); tick(performance.now()); // paint at once, never an empty canvas
  }
  const tell = () => { clearTimeout(say); say = setTimeout(() => { if (visible && !document.hidden && (Math.abs(sideGoal - side) > 1e-3 || Math.abs(angGoal - ang) > 1e-2)) return tell(); live.textContent = `${outF.textContent}, C L ${outC.textContent}`; }, 700); };
  pause.hidden = calm.matches;
  pause.addEventListener('click', () => { paused = !paused; pause.classList.toggle('off', paused); pause.setAttribute('aria-label', paused ? pause.dataset.play : pause.dataset.pause); go(); });
  slider.addEventListener('input', () => { angGoal = +slider.value; text(); tell(); go(); });
  radios.forEach(r => r.addEventListener('change', () => { sideGoal = +radios.find(x => x.checked).value; tell(); go(); }));
  new ResizeObserver(size).observe(canvas);
  new IntersectionObserver(e => { visible = e[0].isIntersecting; last = performance.now(); go(); }).observe(canvas);
  document.addEventListener('visibilitychange', () => { last = performance.now(); go(); });
  calm.addEventListener('change', () => { pause.hidden = calm.matches; dirty = true; go(); });
  sideGoal = +radios.find(x => x.checked).value; side = sideGoal; root.classList.add('ready');
}
