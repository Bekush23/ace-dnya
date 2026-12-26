/* «Кто в дыму?»: логика без DOM, проверяется тестами. DB: общая база, X: data/smoke.json (как собрана, см. data/smoke.py).
   Партия: {t: номер загаданного игрока, g: [номера названных]}. Номера постоянные, поэтому пересборка базы партию не ломает. */
if (typeof module !== 'undefined') { Object.assign(globalThis, require('./core.js')); globalThis.Lang = require('./i18n.js'); }
const TRIES = 8;
const COLS = ['land', 'team', 'mate', 'year', 'majors', 'wins', 'best', 'age'];
/* «близко» по стране: тот же регион */
const REGIONS = [
  ['Denmark', 'Sweden', 'Norway', 'Finland', 'Iceland', 'Faroe Islands'],
  ['France', 'Germany', 'United Kingdom', 'Ireland', 'Netherlands', 'Belgium', 'Luxembourg', 'Switzerland', 'Austria', 'Spain', 'Portugal', 'Italy', 'Malta'],
  ['Poland', 'Czechia', 'Slovakia', 'Hungary', 'Romania', 'Bulgaria', 'Serbia', 'Bosnia and Herzegovina', 'Croatia', 'Slovenia', 'Montenegro', 'North Macedonia', 'Kosovo', 'Albania', 'Greece', 'Estonia', 'Latvia', 'Lithuania'],
  ['Russia', 'Ukraine', 'Belarus', 'Kazakhstan', 'Uzbekistan', 'Kyrgyzstan', 'Tajikistan', 'Turkmenistan', 'Armenia', 'Azerbaijan', 'Georgia'],
  ['United States', 'Canada'],
  ['Brazil', 'Argentina', 'Chile', 'Uruguay', 'Peru', 'Colombia', 'Venezuela', 'Ecuador', 'Mexico', 'Guatemala', 'El Salvador'],
  ['China', 'Mongolia', 'Hong Kong', 'Taiwan', 'Japan', 'South Korea', 'India', 'Pakistan', 'Thailand', 'Vietnam', 'Malaysia', 'Indonesia', 'Philippines', 'Singapore', 'Cambodia'],
  ['Australia', 'New Zealand'],
  ['Turkey', 'Israel', 'Palestine', 'Jordan', 'Lebanon', 'Syria', 'Iraq', 'Iran', 'Saudi Arabia', 'United Arab Emirates', 'Kuwait', 'Afghanistan'],
  ['South Africa', 'Algeria', 'Morocco', 'Tunisia', 'Sudan', 'Somalia']
];
const region = en => REGIONS.findIndex(r => r.includes(en));

function smokeBase(DB, X) {
  const lands = [...DB.lands, ...X.lands], ix = new Map(DB.players.map((p, i) => [p.id, i])), at = new Map(X.order.map((id, k) => [id, k]));
  const cut = (s, i, w) => { const v = s.slice(i * w, i * w + w); return !v || /^z+$/.test(v) && w > 1 ? null : parseInt(v, 36); };
  /* поля игрока. null: данных нет; best: 5 победа, 4 финал, 3 полуфинал, 2 четвертьфинал, 1 ниже, 0 на мейджорах не играл */
  const facts = i => ({ land: cut(X.c, i, 2), team: cut(X.t, i, 3), year: DB.players[i].m ? 2013 + cut(X.y, i, 1) : null, majors: DB.players[i].m || 0, wins: DB.players[i].w || 0, best: cut(X.p, i, 1) ?? 0, born: cut(X.b, i, 3) });
  const mates = k => { let n = 0; return X.mates[k].map(d => n += d); };
  return { DB, X, lands, teams: X.teams, ix, facts, has: t => at.has(t) && ix.has(t), was: t => X.was[at.get(t)], mates: t => mates(at.get(t)) };
}
/* сколько лет было в день игры */
function ageOn(born, day) {
  if (born == null) return null;
  const b = new Date(born * DAY), d = new Date(EPOCH + (day - 1) * DAY), m = d.getUTCMonth() - b.getUTCMonth();
  return d.getUTCFullYear() - b.getUTCFullYear() - (m < 0 || m === 0 && d.getUTCDate() < b.getUTCDate() ? 1 : 0);
}
/* подсказки к попытке: g и t - места игроков в базе. s: 2 совпало, 1 близко, 0 мимо; d: 1 у загаданного больше, -1 меньше */
function hints(B, g, t, day) {
  const a = B.facts(g), b = B.facts(t), id = B.DB.players[t].id, en = k => B.lands[k].en, R = {};
  const num = (x, y, near) => x == null || y == null ? { s: 0, d: 0, v: x } : { s: x === y ? 2 : Math.abs(x - y) <= near ? 1 : 0, d: Math.sign(y - x), v: x };
  R.land = { v: a.land, d: 0, s: a.land == null ? 0 : a.land === b.land ? 2 : region(en(a.land)) === region(en(b.land)) ? 1 : 0 };
  R.team = { v: a.team, d: 0, s: a.team == null ? 0 : a.team === b.team ? 2 : B.was(id).includes(a.team) ? 1 : 0 };
  R.mate = { v: g === t || B.mates(id).includes(g), d: 0 }; R.mate.s = R.mate.v ? 2 : 0;
  R.year = num(a.year, b.year, 2);
  R.majors = num(a.majors, b.majors, 2);
  R.wins = num(a.wins, b.wins, 1);
  R.best = num(a.best, b.best, 1); if (!a.best && R.best.s === 1) R.best.s = 0;      // не играл на мейджорах: это не ступень
  R.age = num(ageOn(a.born, day), ageOn(b.born, day), 2);
  return COLS.map(k => ({ k, ...R[k] }));
}
const smokeTarget = (day, X) => X.order[((day - 1) % X.order.length + X.order.length) % X.order.length];
const smokeWon = x => x.g[x.g.length - 1] === x.t;
const smokeDone = x => smokeWon(x) || x.g.length >= TRIES;
const smokeTier = n => n <= 3 ? 3 : n <= 6 ? 2 : 1;        // карточка в коллекции: чем меньше попыток, тем реже

/* варианты под полем ввода: начало ника, потом середина, потом опечатки; при равенстве выше известные */
function suggest(text, DB, used = [], max = 6) {
  const s = strip(text); if (!s) return [];
  const P = DB.players, cyr = /[а-яё]/.test(s), key = cyr ? phon : norm, k = key(s), { main, alt } = index(P, key), best = new Map();
  const put = (list, v) => { for (const i of list) if (!used.includes(i) && !(best.get(i) <= v)) best.set(i, v); };
  for (const a in ALIAS) if (a === s || s.length > 1 && a.startsWith(s)) put(index(P, norm).main.get(norm(ALIAS[a])) || [], a === s ? 0 : 1);
  if (k) for (const [m, plus] of [[main, 0], [alt, .5]]) for (const [q, list] of m)
    if (q === k) put(list, 0 + plus); else if (q.startsWith(k)) put(list, 1 + plus); else if (k.length > 2 && q.includes(k)) put(list, 2 + plus);
    else if (k.length > 3 && dist(k, q.slice(0, k.length), 1) <= 1) put(list, 3 + plus);
  if (k.length > 3 && best.size < max) put(nearest(k, main, alt), 3);
  return [...best].sort((a, b) => a[1] - b[1] || (P[b[0]].f ?? -1) - (P[a[0]].f ?? -1) || a[0] - b[0]).slice(0, max).map(x => x[0]);
}
/* ник набран целиком и нажат ввод. Тёзка, который намного известнее остальных, берётся сразу; many: известны примерно одинаково, пусть выберет */
function findPlayer(text, DB, used = []) {
  let s = strip(text); if (!s) return { status: 'empty' };
  if (ALIAS[s]) s = strip(ALIAS[s]);
  const key = /[а-яё]/.test(s) ? phon : norm, k = key(s), { main, alt } = index(DB.players, key);
  const all = byFame(DB.players, main.get(k) || alt.get(k) || nearest(k, main, alt)), free = all.filter(i => !used.includes(i)), list = free.length ? free : all.slice(0, 1), f = i => fameOf(DB.players, i);
  if (list.length > 1 && f(list[0]) >= 10 && f(list[0]) >= 2 * f(list[1]) + 5) return { status: 'ok', i: list[0] };
  return !list.length ? { status: 'unknown' } : list.length > 1 ? { status: 'many', list } : { status: 'ok', i: list[0] };
}
/* две записи одной партии (вкладки, устройства): остаётся та, где названо больше */
const moreGuesses = (a, b) => !a ? b : !b ? a : smokeDone(a) && !smokeDone(b) ? a : smokeDone(b) && !smokeDone(a) ? b : b.g.length > a.g.length ? b : a;
function mergeSmoke(a, b) {
  const o = {};
  for (const k of ['days', 'arc']) { o[k] = { ...a?.[k] }; for (const d in b?.[k]) o[k][d] = moreGuesses(o[k][d], b[k][d]); }
  return { ...a, ...o };
}
function smokeText(day, B, x, url) {
  const M = (typeof THEME !== 'undefined' ? THEME : require('./theme.js')).marks, sign = [M[0], M[2], M[3]], t = B.ix.get(x.t);
  const rows = x.g.map(p => B.ix.has(p) ? hints(B, B.ix.get(p), t, day).map(h => sign[h.s]).join('') : sign[0].repeat(COLS.length));
  return [Lang.t('sm.share', { day, n: smokeWon(x) ? x.g.length : 'X', of: TRIES }), ...rows, ...(url ? [url] : [])].join('\n');
}
if (typeof module !== 'undefined') module.exports = { TRIES, COLS, REGIONS, region, smokeBase, ageOn, hints, smokeTarget, smokeWon, smokeDone, smokeTier, suggest, findPlayer, mergeSmoke, smokeText };
