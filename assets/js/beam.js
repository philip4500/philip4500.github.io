// Simply supported plate strip, 200 N spread over the middle 150 mm (150 x 150 mm = 225 cm2).
const root = document.querySelector('[data-beam]');
if (root) {
  const MAT = { al: { E: 70e3, rho: 2.7e-6 }, st: { E: 210e3, rho: 7.85e-6 }, cf: { E: 50e3, rho: 1.55e-6 } }; // MPa, kg/mm3
  const B = 150, F = 200, LIM = 10;
  const f = (v, d = 1) => new Intl.NumberFormat(document.documentElement.lang, { minimumFractionDigits: d, maximumFractionDigits: d }).format(v);
  const $ = s => root.querySelector(s), L = $('[name=span]'), T = $('[name=t]');
  const defl = (E, l, t) => F / (384 * E * (B * t ** 3 / 12)) * (8 * l ** 3 - 4 * l * B ** 2 + B ** 3);
  let say = 0;
  const run = () => {
    const m = MAT[$('[name=mat]:checked').value], l = +L.value, t = +T.value, d = defl(m.E, l, t), kg = m.rho * l * B * t, ok = d <= LIM;
    $('[data-out=span]').textContent = `${l} mm`; $('[data-out=t]').textContent = `${f(t)} mm`;
    $('[data-out=d]').textContent = d > l / 10 ? `> ${f(l / 10, 0)} mm` : `${f(d)} mm`; // linear theory ends about here
    $('[data-out=m]').textContent = `${f(kg * 1000, 0)} g`;
    const v = $('[data-out=verdict]'); v.textContent = ok ? v.dataset.ok : v.dataset.fail; root.dataset.state = ok ? 'ok' : 'fail';
    // Same scale for span, thickness and deflection.
    const x0 = 340 - l / 2, x1 = 340 + l / 2, n = 40, up = [], dn = [], w = Math.min(d, 62), y0 = 92;
    for (let i = 0; i <= n; i++) { const u = i / n, y = y0 + w * Math.sin(Math.PI * u), x = x0 + l * u; up.push(`${x.toFixed(1)},${(y - t / 2).toFixed(1)}`); dn.unshift(`${x.toFixed(1)},${(y + t / 2).toFixed(1)}`); }
    $('[data-svg=beam]').setAttribute('points', up.concat(dn).join(' '));
    $('[data-svg=a]').setAttribute('transform', `translate(${x0} ${y0 + t / 2})`); $('[data-svg=b]').setAttribute('transform', `translate(${x1} ${y0 + t / 2})`);
    const xs = [265, 315, 365, 415], ys = xs.map(x => w * Math.sin(Math.PI * (x - x0) / l) - t / 2), top = Math.min(...ys);
    $('[data-svg=stem]').setAttribute('d', `M265 ${44 + top}H415` + xs.map((x, i) => `M${x} ${44 + top}V${84 + ys[i]}`).join(''));
    $('[data-svg=head]').setAttribute('d', xs.map((x, i) => `M${x} ${91 + ys[i]}l-5-10h10z`).join(''));
    $('[data-svg=load] text').setAttribute('y', 34 + top);
    $('[data-svg=limit]').setAttribute('d', `M${x0 + 14} ${y0 + LIM + t / 2}H${x1 - 14}`);
    $('[data-svg=lab]').setAttribute('x', x1 + 16); $('[data-svg=lab]').setAttribute('y', y0 + LIM + t / 2 + 6);
    clearTimeout(say); say = setTimeout(() => { $('[role=status]').textContent = `${$('[data-out=d]').textContent}, ${v.textContent}`; }, 700);
  };
  root.addEventListener('input', run); run();
}
