/* Вызов другу. Всё лежит в самой ссылке, после #: v1.день.35 знаков id заданий.7 цифр раундов.счёт.имя.сумма
   Цифра раунда: редкость 0..3, плюс 4, если раунд удвоен. День 0: тренировка. Ников и ответов в ссылке нет. */
const cleanName = s => [...String(s ?? '').normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}]/gu, ' ').replace(/\s+/g, ' ').trim()].slice(0, 16).join('').trim();
const digest = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(36); };
const to64 = t => { let b = ''; for (const c of new TextEncoder().encode(t)) b += String.fromCharCode(c); return btoa(b).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, ''); };
const from64 = t => new TextDecoder('utf-8', { fatal: true }).decode(Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)));
const total = r => r.reduce((a, x) => a + POINTS_OF[x.tier] * (x.dbl ? 2 : 1), 0), POINTS_OF = [0, 10, 25, 50];

function packDuel({ day, r, name }) {                      // r: [{id, tier, dbl}, ...7]
  const s = ['v1', day, r.map(x => x.id).join(''), r.map(x => x.tier + (x.dbl ? 4 : 0)).join(''), total(r), to64(cleanName(name))].join('.');
  return s + '.' + digest(s);
}
/* -> null, если ссылка повреждена; gone: ссылка цела, но задания из базы уже убрали */
function unpackDuel(hash, prompts) {
  try {
    const s = String(hash).replace(/^#/, ''), m = s.match(/^(v1\.(\d{1,5})\.([0-9a-z]{35})\.([0-7]{7})\.(\d{1,3})\.([\w-]{0,90}))\.([0-9a-z]{1,7})$/);
    if (!m || digest(m[1]) !== m[7]) return null;
    const ids = m[3].match(/.{5}/g), r = [...m[4]].map((c, i) => ({ id: ids[i], tier: c & 3, dbl: c > 3 }));
    if (new Set(ids).size !== 7 || r.filter(x => x.dbl).length > 1 || total(r) !== +m[5]) return null;
    return { day: +m[2], ids, r, score: +m[5], name: cleanName(from64(m[6])), gone: !ids.every(i => prompts.some(p => p.id === i)) };
  } catch { return null; }
}
if (typeof module !== 'undefined') globalThis.Lang = require('./i18n.js');
const duelText = (r, url) => `${Lang.t('vs.text', { n: total(r) })}\n${r.map(x => (typeof THEME !== 'undefined' ? THEME : require('./theme.js')).marks[x.tier]).join('')}\n${url}`;
if (typeof module !== 'undefined') module.exports = { digest, to64, from64, cleanName, packDuel, unpackDuel, duelText };
