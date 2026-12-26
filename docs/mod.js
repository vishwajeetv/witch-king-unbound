// The page's controls. Numbers and row templates come from data.js.
{
const $ = s => document.querySelector(s), html = (s, h) => { $(s).innerHTML = h };
const miles = [[5, 'Spiteful Conjuration, his passive, gains +200% intensity'], [15, 'Immune to psychology'], [40, 'Unbreakable'],
  [50, '+50% fire resistance'], [70, 'Another +25% spell intensity']];
const pick = { form: 'On Seraphon', hero: 'Sorceress', unit: 3, rank: 5 };
const slider = $('#lvl'), curve = $('#curve');

const tabs = (id, names, key) => {
  html(id, names.map(n => `<button type="button" aria-pressed="${n === pick[key]}">${n}</button>`).join(''));
  $(id).addEventListener('click', e => { if (e.target.tagName !== 'BUTTON') return;
    pick[key] = e.target.textContent;
    for (const b of $(id).children) b.setAttribute('aria-pressed', b === e.target);
    live() });
};

const draw = () => {
  const L = +slider.value, W = curve.clientWidth, H = 330, l = 46, b = 34, t = 26, w = W - l - 14, h = H - t - b, s = WKU.share(L);
  if (!W) return;
  const x = v => l + (v - 1) / 74 * w, y = v => t + h - v * h;
  const pts = Array.from({ length: 75 }, (_, i) => `${x(i + 1).toFixed(1)},${y(WKU.share(i + 1)).toFixed(1)}`);
  curve.setAttribute('viewBox', `0 0 ${W} ${H}`);
  curve.innerHTML = [0, .5, 1].map(v => `<line x1="${l}" x2="${W - 14}" y1="${y(v)}" y2="${y(v)}" stroke="var(--edge)"/><text x="${l - 8}" y="${y(v) + 5}" text-anchor="end">${v * 100}%</text>`).join('')
    + [1, 25, 50, 75].map(v => `<text x="${x(v)}" y="${H - 8}" text-anchor="middle">${v}</text>`).join('')
    + `<polygon points="${x(1)},${y(0)} ${pts.slice(0, L).join(' ')} ${x(L)},${y(0)}" fill="var(--royal)"/>`
    + `<polyline points="${pts.join(' ')}" fill="none" stroke="var(--fire)" stroke-width="3"/>`
    + `<line x1="${l}" x2="${W - 14}" y1="${y(0)}" y2="${y(0)}" stroke="var(--steel)" stroke-width="4"/><text x="${W - 14}" y="${y(0) - 10}" text-anchor="end">SFO: no growth from levels</text>`
    + `<circle cx="${x(L)}" cy="${y(s)}" r="7" fill="var(--moon)" stroke="var(--night)" stroke-width="2"/>`
    + `<text class="now" x="${x(L) + (L > 38 ? -14 : 0)}" y="${y(s) - 14}" text-anchor="${L > 38 ? 'end' : 'start'}">${WKU.r(s * 100)}% at level ${L}</text>`;
};
const live = () => {
  const L = +slider.value;
  $('#out').textContent = L; slider.style.setProperty('--p', (L - 1) / 74 * 100 + '%');
  for (const e of document.querySelectorAll('.L')) e.textContent = L;
  $('#power').textContent = `+${WKU.growth(L)}%`;
  html('#king', WKU.king(pick.form, [L]));
  html('#miles', miles.map(([n, t]) => `<li class="${L >= n ? 'on' : ''}">Level ${n}: ${t}</li>`).join(''));
  html('#spells', WKU.spells.map(s => WKU.spell(s, L, 'docs/')).join(''));
  html('#ror', WKU.regiment(pick.unit, [[L, pick.rank]]));
  html('#ranks', Array.from({ length: 10 }, (_, n) => { const v = WKU.chevron(n); return `<button type="button" data-n="${n}" aria-pressed="${n === pick.rank}" aria-label="Unit rank ${n}: plus ${v}"><b>+${v}</b><i style="height:${v / 30 * 72 + .6}%"></i>${n}</button>` }).join(''));
  $('#unbreak').innerHTML = L >= 50 ? '<b>Unbreakable</b>, because Malekith is level 50 or higher.' : 'They become unbreakable when Malekith reaches level 50.';
  html('#court', WKU.court(pick.hero, [L]));
  html('#tech', WKU.tech([L]));
  draw();
};
html('#fresh', WKU.fresh.map(([n, v]) => `<li><span>${n}</span><b>${v}</b></li>`).join(''));
html('#body', WKU.skills()); html('#troops', WKU.troops()); html('#tithe', WKU.tithe());
html('#gems', '<i></i>'.repeat(69) + '<i class="t"></i>'.repeat(50));
html('#unit', WKU.regiments.map(([n, k], i) => `<option value="${i}"${i === pick.unit ? ' selected' : ''}>${n} (${k})</option>`).join(''));
tabs('#form', Object.keys(WKU.forms), 'form'); tabs('#hero', Object.keys(WKU.heroes), 'hero');
$('#unit').addEventListener('change', e => { pick.unit = +e.target.value; live() });
$('#ranks').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; pick.rank = +b.dataset.n; live(); $(`#ranks [data-n="${pick.rank}"]`).focus() });
slider.addEventListener('input', live);
curve.addEventListener('click', e => { const q = curve.getBoundingClientRect(); slider.value = Math.round(1 + (e.clientX - q.left - 46) / (q.width - 60) * 74); live() });
live();
const watch = new ResizeObserver(draw); watch.observe(curve);
}
