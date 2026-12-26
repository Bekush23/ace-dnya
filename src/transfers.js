/* «Трансферы»: логика без DOM, проверяется тестами. X: data/transfers.json (как собрана, см. data/careers.py).
   Партия: {t: номер загаданного, n: сколько у него команд, s: сколько первых открыто бесплатно, g: [номер названного или 0, если открыл команду кнопкой], w: 1 угадал}.
   Каждый шаг мимо открывает команду, потом страну, потом первую букву ника, после них остаётся последняя попытка. */
if (typeof module !== 'undefined') { Object.assign(globalThis, require('./core.js')); globalThis.Lang = require('./i18n.js'); }
const TOP = 100, LOW = 20;                                 // очки с первой команды и когда открыты все
function transBase(DB, X) {
  const ix = new Map(DB.players.map((p, i) => [p.id, i])), at = new Map(X.order.map((id, k) => [id, k]));
  const year = s => 2000 + +s, span = s => { const [a, b] = s.split('-'); return [year(a), b === undefined ? year(a) : b ? year(b) : 0]; };
  /* карточки: {team: название, st: 0 основа, 1 аренда, 2 замена, 3 проба, 4 только запас, y: [[с, по]]}, по = 0: играет до сих пор */
  const career = t => X.c[at.get(t)].split(';').map(s => { const [a, st, y] = s.split(','); return { team: X.teams[a], st: +st, y: y.split('+').map(span) }; });
  /* сколько первых карточек у игрока такие же, как у загаданного: команды и годы */
  const alike = (t, p) => { const f = X.fit[at.get(t)]; for (let i = 0; i < f.length; i += 2) if (DB.players[f[i]].id === p) return f[i + 1]; return 0; };
  const free = t => X.free?.[at.get(t)] || 0;                // малоизвестные команды в начале карьеры
  return { X, ix, career, alike, free, has: t => at.has(t) && ix.has(t) };
}
const transTarget = (day, X) => X.order[((day - 1) % X.order.length + X.order.length) % X.order.length];
const transMiss = x => x.g.length - (x.w ? 1 : 0);
const transFree = x => x.s || 0;                           // в партиях до 27.12.2026 бесплатных команд не было
const transOpen = x => Math.min(x.n, transFree(x) + 1 + transMiss(x));    // сколько команд открыто
/* k: сколько открыто из m команд, которые идут в счёт */
const transPaid = x => ({ k: transOpen(x) - transFree(x), m: x.n - transFree(x) });
const transHints = x => Math.max(0, Math.min(2, transMiss(x) - x.n + transFree(x) + 1));   // 1 страна, 2 ещё и буква
const transDone = x => !!x.w || x.g.length >= x.n - transFree(x) + 2;
const transPoints = (open, n) => Math.round(TOP - (TOP - LOW) * (open - 1) / (n - 1));
const transScore = x => x.w ? transPoints(transPaid(x).k, transPaid(x).m) : 0;
const transTier = p => p >= 75 ? 3 : p >= 40 ? 2 : 1;      // карточка в коллекции
/* ответ p. win: угадал или карьера полностью такая же; fits: подходит к тому, что открыто, но загадан другой */
function transCheck(B, x, p) {
  if (p === x.t) return 'win';
  const k = B.alike(x.t, p), open = transOpen(x);
  return k >= x.n ? 'win' : k >= open ? 'fits' : 'miss';
}
const moreSteps = (a, b) => !a ? b : !b ? a : transDone(a) !== transDone(b) ? transDone(a) ? a : b : transDone(a) ? transScore(b) > transScore(a) ? b : a : b.g.length > a.g.length ? b : a;
function mergeTrans(a, b) {
  const o = {};
  for (const k of ['days', 'arc']) { o[k] = { ...a?.[k] }; for (const d in b?.[k]) o[k][d] = moreSteps(o[k][d], b[k][d]); }
  return { ...a, ...o };
}
/* партия из чужого кода переноса: лишнего не берём */
function cleanTrans(v) {
  const int = (n, a, b) => Number.isInteger(n) && n >= a && n <= b;
  if (!int(v.t, 1, 1e9) || !int(v.n, 2, 30) || v.s !== undefined && !int(v.s, 1, v.n - 2) || !Array.isArray(v.g) || v.g.length > v.n + 2 || !v.g.every(p => int(p, 0, 1e9)) || v.w && !v.g[v.g.length - 1]) throw 0;
  return { t: v.t, n: v.n, ...(v.s && { s: v.s }), g: [...v.g], ...(v.w && { w: 1 }) };
}
const transYears = y => y.map(([a, b]) => b === 0 ? Lang.t('tf.since', { y: a }) : a === b ? '' + a : a + '–' + b).join(', ');
/* «со 2-й», но «с 1-й» и «с 3-й» */
const transResult = x => { const { k, m } = transPaid(x); return x.w ? Lang.t(k === 2 ? 'tf.from2' : 'tf.from', { k, n: m }) : Lang.t('tf.lost', { n: m }); };
/* клетка на каждую платную команду: номер цвета THEME.answer, -1: открывать не пришлось. Та же строка в итоге дня */
const transCells = x => { const { k, m } = transPaid(x); return Array.from({ length: m }, (_, i) => i >= k ? -1 : x.w && i === k - 1 ? 2 : 0); };
const transText = (day, x, url) => {
  const { signs, blank } = typeof THEME !== 'undefined' ? THEME : require('./theme.js');
  return [Lang.t('tf.share', { day, res: transResult(x) }), transCells(x).map(c => c < 0 ? blank : signs[c]).join(''), ...(url ? [url] : [])].join('\n');
};
if (typeof module !== 'undefined') module.exports = { transBase, transTarget, transOpen, transFree, transPaid, transHints, transDone, transPoints, transScore, transTier, transCheck, mergeTrans, cleanTrans, transYears, transResult, transCells, transText };
