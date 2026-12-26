/* Итог дня и статистика: логика без DOM, проверяется тестами.
   Каждый режим даёт до 100 очков: «7 раундов» - четверть своего счёта, «Кто в дыму?» - по числу попыток, «Трансферы» - свои очки. */
if (typeof module !== 'undefined') Object.assign(globalThis, require('./core.js'), require('./smoke.js'), require('./transfers.js'), { Lang: require('./i18n.js') });
const aceSum = r => r.reduce((a, x) => a + score(x.tier, x.dbl), 0);
const smokePoints = x => smokeWon(x) ? Math.round(100 * (TRIES + 1 - x.g.length) / TRIES) : 0;
/* сколько клеток закрашено в строке режима: номера цветов (THEME.result в «7 раундах», THEME.answer в остальных), -1: клетка не понадобилась */
const aceCells = r => r.map(x => x.tier);
const smokeCells = x => Array.from({ length: TRIES }, (_, i) => i >= x.g.length ? -1 : smokeWon(x) && i === x.g.length - 1 ? 2 : 0);
const transCells = x => { const { k, m } = transPaid(x); return Array.from({ length: m }, (_, i) => i >= k ? -1 : x.w && i === k - 1 ? 2 : 0); };
/* итог дня: три законченные партии -> {total, rows: [{id, name, res, pts, cells}]} */
function dayTotal(r, s, t) {
  const p = transPaid(t);
  const rows = [
    { id: 'ace', name: Lang.t('ace.name'), res: Lang.t('of', { a: aceSum(r), b: 400 }), pts: Math.round(aceSum(r) / 4), cells: aceCells(r) },
    { id: 'smoke', name: Lang.t('sm.name'), res: Lang.t('of', { a: smokeWon(s) ? s.g.length : 'X', b: TRIES }), pts: smokePoints(s), cells: smokeCells(s) },
    { id: 'trans', name: Lang.t('tf.name'), res: Lang.t('of', { a: t.w ? p.k : 'X', b: p.m }), pts: transScore(t), cells: transCells(t) }];
  return { rows, total: rows.reduce((a, x) => a + x.pts, 0) };
}
/* текст для друзей: ни ников, ни заданий */
function dayText(day, d, url) {
  const { marks, signs, blank } = typeof THEME !== 'undefined' ? THEME : require('./theme.js');
  return [Lang.t('de.share', { day, n: d.total }), ...d.rows.map(x => x.cells.map(c => c < 0 ? blank : (x.id === 'ace' ? marks : signs)[c]).join('') + ' ' + x.name), ...(url ? [url] : [])].join('\n');
}
function longest(days) {                                   // самая длинная серия
  let best = 0, n = 0, was = NaN;
  for (const d of days.map(Number).sort((a, b) => a - b)) { n = d === was + 1 ? n + 1 : 1; was = d; best = Math.max(best, n); }
  return best;
}
/* list: [[день, очки, столбец графика или 0, если не угадал]]; low: лучший результат - меньшее число столбца, проигрыши в него не входят */
function modeStats(list, today, low) {
  const days = list.map(x => x[0]), v = low ? list.filter(x => x[2]).map(x => x[2]) : list.map(x => x[1]), bars = {};
  for (const x of list) bars[x[2]] = (bars[x[2]] || 0) + 1;
  return { n: list.length, won: list.filter(x => x[2]).length, best: v.length ? (low ? Math.min : Math.max)(...v) : null, avg: v.length ? v.reduce((a, b) => a + b, 0) / v.length : null, now: streak(days, today), max: longest(days), bars };
}
/* s: сохранение. Считаются только партии дня: тренировка и архив в статистику не идут */
function allStats(s, today) {
  const E = (o, done) => Object.entries(o || {}).filter(([, x]) => done(x)).map(([d, x]) => [+d, x]);
  return {
    ace: modeStats(E(s.days, () => true).map(([d, r]) => [d, aceSum(r), 1]), today),
    smoke: modeStats(E(s.sm?.days, smokeDone).map(([d, x]) => [d, smokePoints(x), smokeWon(x) ? x.g.length : 0]), today, true),
    trans: modeStats(E(s.tf?.days, transDone).map(([d, x]) => [d, transScore(x), x.w ? transPaid(x).k : 0]), today)
  };
}
if (typeof module !== 'undefined') module.exports = { aceSum, smokePoints, dayTotal, dayText, longest, modeStats, allStats };
