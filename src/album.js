/* Коллекция. col: {номер игрока: {b: лучший результат 1..3, n: {устройство: [раз назван, из них эйсов]}}}.
   Счётчик у каждого устройства свой, поэтому один код можно вставить дважды и ничего не удвоится. */
if (typeof module !== 'undefined') Object.assign(globalThis, require('./duel.js'), require('./smoke.js'), require('./transfers.js'));
function collect(col, dev, p, tier) {                      // -> true, если игрок новый
  const isNew = !Object.hasOwn(col, p), x = col[p] ||= { b: tier, n: {} }, n = x.n[dev] ||= [0, 0];
  x.b = Math.max(x.b, tier); n[0]++; if (tier === 3) n[1]++;
  return isNew;
}
const times = (x, k = 0) => Object.values(x.n).reduce((a, v) => a + v[k], 0);
function mergeCol(a, b) {
  const o = {};
  for (const s of [a, b]) for (const p in s) {
    const x = o[p] ||= { b: 0, n: {} }; x.b = Math.max(x.b, s[p].b);
    for (const d in s[p].n) { const v = s[p].n[d], w = x.n[d] || [0, 0]; x.n[d] = [Math.max(v[0], w[0]), Math.max(v[1], w[1])]; }
  }
  return o;
}
const worth = r => r.reduce((a, x) => a + [0, 10, 25, 50][x.tier] * (x.dbl ? 2 : 1), 0);
/* один день сыгран на двух устройствах: остаётся партия с большим счётом */
const better = (a, b) => !a ? b : !b ? a : worth(b) > worth(a) || worth(b) === worth(a) && JSON.stringify(b) > JSON.stringify(a) ? b : a;
function mergeSave(s, t) {
  const days = { ...s.days }, key = r => r.map(x => x.id).join(''), duels = new Map();
  for (const d in t.days) days[d] = better(days[d], t.days[d]);
  for (const r of [...(t.duels || []), ...(s.duels || [])]) duels.set(key(r), better(duels.get(key(r)), r));
  const arc = { ...s.arc }; for (const d in t.arc) arc[d] = better(arc[d], t.arc[d]);
  return { ...s, days, duels: [...duels.values()], col: mergeCol(s.col, t.col), name: s.name || t.name, ...(s.arc || t.arc ? { arc } : {}), ...(s.sm || t.sm ? { sm: mergeSmoke(s.sm, t.sm) } : {}), ...(s.tf || t.tf ? { tf: mergeTrans(s.tf, t.tf) } : {}) };
}
/* код переноса. Чужой код может быть любым, поэтому разбираем его по полям и лишнее не берём */
const packSave = s => { const b = 'ace1.' + to64(JSON.stringify({ days: s.days, duels: s.duels || [], col: s.col, name: s.name, ...(s.arc && { arc: s.arc }), ...(s.sm && { sm: { days: s.sm.days, arc: s.sm.arc } }), ...(s.tf && { tf: { days: s.tf.days, arc: s.tf.arc } }) })); return b + '.' + digest(b); };
function unpackSave(text, today) {
  try {
    const s = String(text).replace(/\s+/g, ''), m = s.match(/^(ace1\.([\w-]+))\.([0-9a-z]+)$/);
    if (!m || digest(m[1]) !== m[3]) return null;
    const x = JSON.parse(from64(m[2])), int = (v, a, b) => Number.isInteger(v) && v >= a && v <= b, days = {}, col = {};
    const round = r => { if (!int(r.tier, 0, 3)) throw 0; const o = { tier: r.tier, dbl: !!r.dbl }; if (r.old || !/^[0-9a-z]{5}$/.test(r.id)) return { ...o, old: true }; return { id: r.id, p: int(r.p, 1, 1e9) ? r.p : null, ...o }; };
    const game = r => { if (!Array.isArray(r) || r.length !== 7) throw 0; return r.map(round); };
    const some = (o, f) => { const r = {}; for (const [d, v] of Object.entries(o || {})) if (int(+d, 1, today)) r[+d] = f(v); return r; };
    const fog = v => { if (!int(v.t, 1, 1e9) || !Array.isArray(v.g) || v.g.length > TRIES || !v.g.every(p => int(p, 1, 1e9))) throw 0; return { t: v.t, g: [...v.g] }; };
    Object.assign(days, some(x.days, game));
    for (const [p, v] of Object.entries(x.col)) {
      if (!int(+p, 1, 1e9) || !int(v.b, 1, 3)) throw 0;
      const n = {}; for (const [d, c] of Object.entries(v.n)) { if (!/^[0-9a-z]{4,8}$/.test(d) || !int(c[0], 1, 1e6) || !int(c[1], 0, c[0])) throw 0; n[d] = [c[0], c[1]]; }
      col[+p] = { b: v.b, n };
    }
    return { days, col, duels: x.duels.map(game).filter(r => r.every(y => y.id)), name: typeof x.name === 'string' ? cleanName(x.name) : undefined, ...(x.arc && { arc: some(x.arc, game) }), ...(x.sm && { sm: { days: some(x.sm.days, fog), arc: some(x.sm.arc, fog) } }), ...(x.tf && { tf: { days: some(x.tf.days, cleanTrans), arc: some(x.tf.arc, cleanTrans) } }) };
  } catch { return null; }
}
/* разделы: сверху те, где осталось меньше всего, собранные в конце. list: места игроков в базе */
function album(DB, col) {
  const make = (names, f) => { const g = names.map((name, k) => ({ name, k, list: [], have: 0 }));
    DB.players.forEach((p, i) => { for (const k of p[f] || []) { g[k].list.push(i); if (Object.hasOwn(col, p.id)) g[k].have++; } });
    return g.filter(x => x.list.length).sort((a, b) => (a.have === a.list.length) - (b.have === b.list.length) || (a.list.length - a.have) - (b.list.length - b.have) || b.have - a.have || a.k - b.k); };
  return { teams: make(DB.teams, 't'), lands: make(DB.lands, 'c'), majors: make(DB.majors, 'W') };
}
/* порядок показа: начатые (больше собрано - выше), полные, потом известные. Остальные пустые отдельно, они свёрнуты.
   Команды в базе идут по известности, страны по числу игроков, мейджоры по дате */
const FIRST = { teams: k => k < 16, lands: k => k < 10, majors: k => k >= 17 };
function albumOrder(all, kind) {
  const open = g => g.have && g.have < g.list.length, byKey = (a, b) => kind === 'majors' ? b.k - a.k : a.k - b.k;
  const top = [...all.filter(open).sort((a, b) => b.have - a.have || a.list.length - b.list.length || byKey(a, b)), ...all.filter(g => g.have && !open(g)), ...all.filter(g => !g.have && FIRST[kind](g.k)).sort(byKey)];
  return { top, empty: all.filter(g => !g.have && !FIRST[kind](g.k)).sort(byKey) };
}
if (typeof module !== 'undefined') module.exports = { albumOrder, collect, times, mergeCol, mergeSave, packSave, unpackSave, album };
