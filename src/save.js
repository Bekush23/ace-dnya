/* Сохранение, формат 2: раунд {id: постоянный id задания, p: номер страницы игрока на Liquipedia или null, tier, dbl}.
   В формате 1 были порядковые номера той сборки базы, в которой играли; OLD хранит её порядок. */
function upgrade(x, DB, OLD) {
  if (!x || typeof x !== 'object' || !x.days || typeof x.days !== 'object') return null;
  let s = x;
  if (x.f !== 2) {
    let n = 0; const known = x.v === OLD.v, page = OLD.p.map(d => n += d), days = {};
    const one = r => known && !r.old && OLD.q[r.id] ? { id: OLD.q[r.id], tier: r.tier, p: r.i == null ? null : page[r.i], dbl: !!r.dbl }
      : { tier: r.tier, dbl: !!r.dbl, old: true };       // база ещё старше: остаются очки и результат раунда
    for (const d in x.days) days[d] = x.days[d].map(one);
    const c = known && x.cur;
    s = { f: 2, days, cur: c ? { ...c, ids: c.ids.map(i => OLD.q[i]), r: c.r.map(one) } : null };
  }
  /* задание могли убрать из базы: партию можно продолжить, если оставшиеся задания на месте */
  if (s.cur && !(Array.isArray(s.cur.ids) && s.cur.ids.slice(s.cur.r.length).every(i => DB.prompts.some(p => p.id === i)))) s.cur = null;
  return s;
}
if (typeof module !== 'undefined') module.exports = { upgrade };
