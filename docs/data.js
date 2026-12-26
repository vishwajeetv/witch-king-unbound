// Shared by the page (mod.js) and the Steam cards (steam-cards.html).
// Bonuses mirror script/campaign/mod/witch_king_unbound.lua. "base" values are SFO's own, read from its tables.
const WKU = (() => {
const mult = L => 2 ** ((L - 1) / 24);
const share = L => .5 * (L - 1) / 74 + .5 * (mult(L) - 1) / (mult(75) - 1);   // his accelerating curve, 0 to 1
const line = L => (L - 1) / 74;                                               // straight line, 0 to 1
const r = v => Math.floor(v + .5);
const chevron = n => n ? r(2 * n + 12 * (2 ** (n / 3) - 1) / 7) : 0;
const num = v => r(v).toLocaleString('en-US');

// one row: name, values [before, after] or [before, middle, after], scale maximum, unit, sign
const ba = (name, vals, max, u = '', sign = '') => `<div class="ba"><span>${name}</span><span class="v"><s>${sign}${num(vals[0])}${u}</s> → <b>${sign}${num(vals.at(-1))}${u}</b></span><div>${vals.map((v, i) => `<i class="${i ? i === vals.length - 1 ? 'after' : 'mid' : 'before'}" style="width:${Math.max(v / max * 100, .4)}%"></i>`).join('')}</div></div>`;

const forms = {
  'On Seraphon': { hp: 11500, ar: 90, ld: 85, wd: 600, ma: 65, mag: 20, phy: 20 },
  'On a Cold One': { hp: 6250, ar: 115, ld: 85, wd: 425, ma: 70, mag: 0, phy: 15 },
  'On foot': { hp: 5500, ar: 100, ld: 85, wd: 425, ma: 75, mag: 0, phy: 15 } };
const king = (form, levels) => { const b = forms[form], at = f => [f(0), ...levels.map(L => f(share(L)))];
  return ba('Hit points', at(s => b.hp * (1 + r(250 * s) / 100)), 40250) + ba('Armour', at(s => b.ar + r(200 * s)), 315)
    + ba('Weapon damage', at(s => b.wd * (1 + r(50 * s) / 100)), 900) + ba('Melee attack', at(s => b.ma + r(40 * s)), 115)
    + ba('Leadership', at(s => b.ld + r(60 * s)), 145) + ba('Ward save', at(s => r(50 * s)), 90, '%')
    + ba('Magic resistance', at(s => b.mag + r(40 * s)), 90, '%') + ba('Physical resistance', at(s => b.phy + r(30 * s)), 90, '%') };

const heroes = {
  Sorceress: { hp: 4500, ar: 10, ma: 50, md: 25, wd: 350, mag: 10, phy: 0, mis: 15 },
  Assassin: { hp: 4750, ar: 30, ma: 80, md: 35, wd: 400, mag: 0, phy: 0, mis: 15 },
  'Death Hag': { hp: 4500, ar: 10, ma: 70, md: 35, wd: 400, mag: 0, phy: 25, mis: 15 },
  Master: { hp: 5000, ar: 100, ma: 40, md: 60, wd: 375, mag: 0, phy: 0, mis: 15 } };
const court = (who, levels) => { const b = heroes[who], a = f => [f(0, 0), ...levels.map(L => f(line(L), share(L)))];
  return ba('Hit points', a(l => b.hp * (1 + r(200 * l) / 100)), 15000) + ba('Armour', a(l => b.ar + r(200 * l)), 300)
    + ba('Weapon damage', a((l, s) => b.wd * (1 + r(100 * s) / 100)), 800) + ba('Melee attack', a((l, s) => b.ma + r(60 * s)), 140)
    + ba('Melee defence', a((l, s) => b.md + r(60 * s)), 140) + ba('Ward save', a(l => r(50 * l)), 90, '%')
    + ba('Missile resistance', a(l => b.mis + r(50 * l)), 90, '%') + ba('Magic resistance', a(l => b.mag + r(40 * l)), 90, '%')
    + ba('Physical resistance', a(l => b.phy + r(40 * l)), 90, '%') };

// name, what it is, melee attack, melee defence, leadership, weapon damage, ward save, upkeep
const regiments = [['Knights of the Ebon Claw', 'Dread Knights', 45, 40, 85, 140, 0, 600], ['Raven Heralds', 'Dark Riders', 35, 25, 65, 35, 0, 250],
  ["Slaanesh's Harvesters", 'Doomfire Warlocks', 45, 30, 75, 45, 0, 325], ['Blades of the Blood Queen', 'Har Ganeth Executioners', 50, 35, 95, 75, 0, 537],
  ['Sisters of the Singing Doom', 'Witch Elves', 70, 35, 85, 55, 0, 325], ['The Bolt-fiends', 'Darkshards', 20, 30, 65, 35, 0, 250],
  ['Iceblades', 'Bleakswords', 40, 55, 80, 40, 0, 250], ['Chill of Sontar', 'War Hydra', 55, 35, 75, 650, 0, 575],
  ['Ravagers of Rakarth', 'Scourgerunner Chariots', 35, 30, 75, 40, 0, 325], ['The Crows of Khaine', 'Harpies', 40, 35, 60, 45, 20, 212],
  ['The Siren of Red Ruin', 'Bloodwrack Medusa', 60, 30, 75, 400, 0, 450]];
const regiment = (i, points) => { const [, , ma, md, ld, wd, wa, up] = regiments[i];   // points: [[Malekith level, unit rank], ...]
  const a = (b, f) => [b, ...points.map(([L, n]) => f(share(L), 2 * n + 12 * (2 ** (n / 3) - 1) / 7, n))];
  return ba('Melee attack', a(ma, (s, c, n) => ma + r(10 + 20 * s) + chevron(n)), 130) + ba('Melee defence', a(md, (s, c, n) => md + r(10 + 20 * s) + chevron(n)), 130)
    + ba('Leadership', a(ld, (s, c) => ld + r(10 + 20 * s) + r(20 * c / 30)), 145)
    + ba('Weapon damage', a(wd, (s, c) => wd * (1 + (r(20 * s) + r(20 * c / 30)) / 100)), wd * 1.4)
    + ba('Ward save', a(wa, (s, c) => wa + r(10 + 15 * s) + r(15 * c / 30)), 90, '%') + ba('Upkeep in gold', a(up, () => up / 2), 600) };

// slot, job, three forms: [level, name, picture, own intensity %, base damage, what the number is, blast radius in m or 0]
const spells = [
  ['Kills crowds', [1, 'Doombolt', 'doombolt', 0, 2250, 'damage on a direct hit', 10], [10, 'Doombolt', 'doombolt', 100, 2250, 'damage on a direct hit', 10], [50, 'Comet of Casandora', 'comet', 47, 1700, 'damage on a direct hit', 30]],
  ['Kills crowds', [1, 'Bladewind', 'bladewind', 0, 40, 'damage per hit, for 14 s', 15], [30, 'Purple Sun of Xereus', 'purple-sun', 50, 20, 'damage per hit, for 24 s', 15], [55, 'Purple Sun of Xereus', 'purple-sun', 100, 20, 'damage per hit, for 24 s', 15]],
  ['Kills crowds', [1, 'Power of Darkness', 'power-of-darkness', 0, 0, 'damage to enemies', 0], [12, 'Piercing Bolts of Burning', 'piercing-bolts', 0, 200, 'damage per bolt, 60 bolts', 16], [35, 'Burning Wrath', 'burning-wrath', 25, 800, 'damage per fireball, 12 fireballs', 6]],
  ['Kills monsters', [1, 'Chillwind', 'chillwind', 0, 45, 'damage per hit', 6], [15, 'Chillwind', 'chillwind', 100, 45, 'damage per hit', 6], [40, 'Soul Quench', 'soul-quench', 90, 1900, 'damage on a direct hit', 8]],
  ['Kills lords', [1, 'Word of Pain', 'word-of-pain', 0, 0, 'damage, it only weakens', 0], [20, 'Curse of Hashut', 'curse-of-hashut', 0, 2000, 'damage over 20 s', 0], [45, 'Final Transmutation', 'final-transmutation', 20, 2990, 'damage over 60 s', 0]],
  ['Kills lords', [1, 'Soul Stealer', 'soul-stealer', 0, 1500, 'damage over 25 s, heals him', 0], [25, 'Soul Stealer', 'soul-stealer', 50, 1500, 'damage over 25 s, heals him', 0], [60, 'Soul Stealer', 'soul-stealer', 133, 1500, 'damage over 25 s, heals him', 0]]];
const growth = L => r((mult(L) - 1) * 100) + (L >= 70 ? 25 : 0);
const cast = (forms, L) => { const at = forms.filter(f => L >= f[0]).length - 1, f = forms[at]; return { at, f, dmg: f[4] * (1 + (growth(L) + f[3]) / 100) } };
const blast = (a, b) => `<svg viewBox="0 0 80 80" role="img" aria-label="Blast radius ${a} metres before, ${b} metres after"><circle cx="40" cy="40" r="${b * 1.25}" fill="var(--fire)" fill-opacity=".28" stroke="var(--fire)" stroke-width="2"/>${a ? `<circle cx="40" cy="40" r="${a * 1.25}" fill="var(--steel)" fill-opacity=".55" stroke="var(--steel)" stroke-width="2"/>` : ''}</svg>`;
const spell = ([job, ...forms], L, dir) => { const a = forms[0], { at, f, dmg } = cast(forms, L);
  return `<article class="spell"><div class="pic"><img src="${dir}art/spells/${f[2]}.jpg" alt=""><h3>${f[1]}</h3><small>${job}</small></div>
    <div class="duel"><div><small>SFO: ${a[1]}</small><s>${num(a[4])}</s>${a[5]}</div><div><small>Level ${L}: ${f[1]}</small><b>${num(dmg)}</b>${f[5]}</div>${a[6] || f[6] ? `<figure>${blast(a[6], f[6])}<figcaption>${a[6] || 'None'} → ${f[6]} m</figcaption></figure>` : ''}</div>
    <ol>${forms.map((x, i) => `<li class="${i === at ? 'on' : ''}"${i === at ? ' aria-current="true"' : ''}><img src="${dir}art/spells/${x[2]}.jpg" alt=""><span>Level ${x[0]}<b>${x[1]}</b>${x[3] ? `+${x[3]}% intensity` : i ? 'New spell' : 'As in SFO'}</span></li>`).join('')}</ol></article>` };

// fully ranked personal skills: SFO total, extra from the mod
const body = [['Weapon strength when attacking', 41, 94, '%'], ['Charge bonus', 35, 120], ['Melee defence', 24, 48], ['Armour', 20, 55],
  ['Missile resistance', 15, 50, '%'], ['Melee attack', 15, 36], ['Spell resistance', 20, 30, '%'], ['Leadership', 12, 24]];
const skills = () => body.map(([n, a, b, u]) => ba(n, [a, a + b], 155, u, '+')).join('');
const fresh = [['Font of Darkness', '+30% spell intensity'], ['Wings of Night', '+25% speed, also in flight'], ['Slayer of Kings', '+25 bonus vs large, from level 45'],
  ['Blessing of Khaine', '+15% ward save'], ["Night's Embrace", '+10% ward save'], ['Armour of Midnight', '+15% physical resistance'],
  ["Hekarti's Bane", '+15% spell resistance'], ['Cloak of Shadows', '+20% missile resistance'], ['Undying Tyrant', '+15% hit points'],
  ['Terror Incarnate', 'Malekith causes terror'], ["Witch King's Host", '+15% weapon strength for his army']];
const troops = () => ba('Elite infantry: melee attack and defence', [6, 12], 40, '', '+') + ba('Cold Ones: melee attack and defence', [6, 12], 40, '', '+')
  + ba('Crossbows and corsairs: ammunition', [20, 40], 40, '%', '+') + ba('Monsters: weapon strength', [12, 24], 40, '%', '+') + ba('Raiders: charge bonus', [12, 24], 40, '', '+');

// one technology each: name, SFO value, kind, unit, scale
const examples = [['Monsters: weapon strength', 25, 'u', '%', 75], ['Executioners: weapon strength', 10, 'u', '%', 75], ['Spears, swords and crossbows: melee attack', 4, 'u', '', 50],
  ['Lords and heroes: melee attack', 4, 'l', '', 50], ['Lords and heroes: leadership', 10, 'l', '', 50], ['Black Guard: recruit rank', 2, 'k', '', 9]];
const tech = levels => examples.map(([n, v, k, u, m]) => ba(n, [v, ...levels.map(L => v + r(v * (k === 'u' ? 1 + share(L) : k === 'l' ? 4 : 2)))], m, u, '+')).join('');
const tithe = () => [['Weapon strength', 30, '%'], ['Missile damage', 15, '%'], ['Armour', 15], ['Melee attack', 8], ['Melee defence', 8], ['Leadership', 8]].map(([n, v, u]) => ba(n, [0, v], 30, u, '+')).join('');

return { r, num, share, chevron, growth, ba, forms, king, heroes, court, regiments, regiment, spells, spell, skills, fresh, troops, tech, tithe };
})();
