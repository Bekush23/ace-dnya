/* Логика «Эйса дня»: без DOM, проверяется тестами. Правила общие для всех языков */
if (typeof module !== 'undefined') globalThis.Lang = require('./i18n.js');
const PER = { t: 2, c: 1, g: 2, n: 1, m: 1 };          // сколько заданий каждого вида в дне
const ORDER = ['t', 'c', 'g', 'n', 't', 'm', 'g'];
const POINTS = [0, 10, 25, 50];
const DAY = 864e5, MSK = 3 * 36e5;
const EPOCH = Date.UTC(2026, 11, 25);                    // день 1: 25.12.2026 по Москве

const LEET = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', $: 's' };
const CYR = { а:'a',б:'b',в:'v',г:'g',д:'d',е:'e',ё:'e',ж:'zh',з:'z',и:'i',й:'i',к:'k',л:'l',м:'m',н:'n',о:'o',п:'p',р:'r',с:'s',т:'t',у:'u',ф:'f',х:'h',ц:'c',ч:'ch',ш:'sh',щ:'sh',ъ:'',ы:'i',ь:'',э:'e',ю:'u',я:'ya' };
const ALIAS = { 'зайву':'zywoo','зиву':'zywoo','зайвоо':'zywoo','девайс':'device','монеси':'m0nesy','манеси':'m0nesy','фаллен':'fallen','фоллен':'fallen','олоф':'olofmeister','олофмайстер':'olofmeister','гетрайт':'get_right','форест':'f0rest','колдзера':'coldzera','колд':'coldzera','зевс':'zeus','гвардиан':'guardian','гардиан':'guardian','шокс':'shox','эйпекс':'apex','апекс':'apex','паша':'pashabiceps','пашабицепс':'pashabiceps','таз':'taz','нео':'neo','снакс':'snax','джейм':'jame','джами':'jame','бумыч':'boombl4','бумблч':'boombl4','бумбл':'boombl4','бит':'b1t','широ':'sh1ro','элайдж':'elige','элиж':'elige','твистз':'twistzz','твистзз':'twistzz','рейн':'rain','брок и':'broky','магиск':'magisk','глейв':'gla1ve','дюпри':'dupreeh','дупри':'dupreeh','ксайп':'xyp9x','хюп':'xyp9x','кенниэс':'kennys','кеннис':'kennys','флаша':'flusha','кримз':'krimz','джейдаблю':'jw','эдвард':'edward','флами':'flamie','экзантарес':'xantares','ксантарес':'xantares','фрозен':'frozen','хантер':'hunter','екиндар':'yekindar','йекиндар':'yekindar','нафани':'nafany','нафаня':'nafany','аксайл':'ax1le','кадиан':'cadian','каскерато':'kscerato','вандерфул':'w0nderful','алексиб':'aleksib','мезии':'mezii','мези':'mezii','флеймз':'flamez','спинкс':'spinx','молодой':'molodoy','кьюсуке':'kyousuke','кёсуке':'kyousuke','тако':'taco','фер':'fer','старикс':'starix','маркелов':'markeloff','маркелофф':'markeloff','дося':'dosia','адрен':'adren','хоббит':'hobbit','стюи':'stewie2k','стьюи':'stewie2k','тарик':'tarik','скадудл':'skadoodle','хеппи':'happy','хэппи':'happy','нбк':'nbk','ксист':'xizt','фриберг':'friberg','фифларен':'fifflaren','зонтикс':'zont1x','чоппер':'chopper','мэджикс':'magixx','маджикс':'magixx' };

const strip = s => s.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{N}$]/gu, '');
const norm = s => strip(s).replace(/[013457$]/g, c => LEET[c]);
const translit = s => s.replace(/[а-яё]/g, c => CYR[c]);
const phon = s => translit(norm(s))
  .replace(/ph/g, 'f').replace(/ck/g, 'k').replace(/c(?=[ei])/g, 's').replace(/c(?!h)/g, 'k')
  .replace(/q/g, 'k').replace(/x/g, 'ks').replace(/w/g, 'v').replace(/oo/g, 'u').replace(/ee/g, 'i')
  .replace(/y/g, 'i').replace(/(.)\1+/g, '$1').replace(/(..)e$/, '$1');

function dist(a, b, max) {                                // Левенштейн с перестановкой соседних букв
  if (Math.abs(a.length - b.length) > max) return 99;
  const d = [Array.from({ length: b.length + 1 }, (_, j) => j)];
  for (let i = 1; i <= a.length; i++) {
    d[i] = [i];
    for (let j = 1; j <= b.length; j++) {
      d[i][j] = Math.min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i-1] === b[j-2] && a[i-2] === b[j-1]) d[i][j] = Math.min(d[i][j], d[i-2][j-2] + 1);
    }
  }
  return d[a.length][b.length];
}

/* ключи всех ников считаем один раз на базу: main - основной ник, alt - другие ники игрока */
const INDEX = new WeakMap();
function index(players, key) {
  if (!INDEX.has(players)) INDEX.set(players, new Map());
  const byKey = INDEX.get(players);
  if (!byKey.has(key)) {
    const main = new Map(), alt = new Map(), put = (m, k, i) => k && (m.has(k) ? m.get(k).push(i) : m.set(k, [i]));
    players.forEach((p, i) => { put(main, key(p.n), i); (p.a || []).forEach(x => put(alt, key(x), i)); });
    byKey.set(key, { main, alt });
  }
  return byKey.get(key);
}

/* на кого похож ник с опечаткой: номера игроков с наименьшим числом ошибок */
function nearest(k, main, alt) {
  let best = k.length >= 8 ? 2 : k.length >= 4 ? 1 : 0, near = [];
  if (best) for (const m of [main, alt]) for (const [q, list] of m) {
    const d = dist(k, q, best);
    if (d < best) { best = d; near = []; }
    if (d <= best) near.push(list);
  }
  return [...new Set(near.flat())];
}

/* тёзки: первым самый известный */
const fameOf = (players, i) => players[i].f ?? 0;
const byFame = (players, list) => [...new Set(list)].sort((a, b) => fameOf(players, b) - fameOf(players, a) || a - b);
/* answers: [[индекс игрока, редкость 1..3], ...]; used: индексы, уже названные сегодня.
   unsure: опечатка одинаково похожа на разные ники, list - на кого именно */
function match(input, players, answers, used = []) {
  let s = strip(input);
  if (!s) return { status: 'empty' };
  if (ALIAS[s]) s = strip(ALIAS[s]);
  const tier = new Map(answers), key = /[а-яё]/.test(s) ? phon : norm, k = key(s), { main, alt } = index(players, key);
  const pick = (all, fuzzy) => {
    const list = byFame(players, all), free = list.find(i => tier.has(i) && !used.includes(i));
    if (free !== undefined) return { status: 'ok', i: free, tier: tier.get(free), fuzzy };
    const was = list.find(i => tier.has(i));
    if (was !== undefined) return { status: 'used', i: was };
    return fuzzy ? { status: 'unknown' } : { status: 'wrong', i: list[0] };
  };
  const exact = [...(main.get(k) || []), ...(alt.get(k) || [])];
  if (exact.length) return pick(exact, false);
  const who = nearest(k, main, alt);
  if (!who.length) return { status: 'unknown' };
  const names = new Set(who.map(i => key(players[i].n)));
  return names.size > 1 ? { status: 'unsure', list: who } : pick(who, true);
}

const dayIndex = ms => Math.floor((ms + MSK - EPOCH) / DAY) + 1;
const nextDayAt = ms => EPOCH + dayIndex(ms) * DAY - MSK;

function rng(seed) {                                      // mulberry32: одинаков у всех
  return () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
function shuffle(a, seed) {
  a = a.slice(); const r = rng(seed);
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
/* past: задания первых дней, сыгранных со старой базой, они не меняются. Снятые задания (z) остаются только ради них и старых партий */
function dailySet(day, prompts, past = []) {
  if (day >= 1 && day <= past.length) return past[day - 1];
  const got = {}, was = new Set(past.flat()), n = day - 1 - past.length;
  for (const c in PER) {
    const all = shuffle(prompts.filter(p => p.c === c && !p.z).map(p => p.id), 7919 + c.charCodeAt(0)), pool = [...all.filter(i => !was.has(i)), ...all.filter(i => was.has(i))];
    got[c] = Array.from({ length: PER[c] }, (_, k) => pool[((n * PER[c] + k) % pool.length + pool.length) % pool.length]);
  }
  return ORDER.map(c => got[c].shift());
}
const score = (tier, doubled) => POINTS[tier] * (doubled ? 2 : 1);

function streak(done, today) {                            // done: номера сыгранных дней
  const s = new Set(done); let d = s.has(today) ? today : today - 1, n = 0;
  while (s.has(d)) { n++; d--; }
  return n;
}
const MARK = (typeof THEME !== 'undefined' ? THEME : require('./theme.js')).marks;
function shareText(day, rounds, url) {
  const sum = rounds.reduce((a, r) => a + score(r.tier, r.dbl), 0);
  return `${Lang.t('share.text', { day, n: sum })}\n${rounds.map(r => MARK[r.tier]).join('')}` + (url ? `\n${url}` : '');
}
/* ответы заданий в собранной странице: три группы по редкости через пробел, по два знака на место игрока; упаковывает build.py */
const PACK = Array.from({ length: 87 }, (_, i) => String.fromCharCode(40 + i)).filter(c => c !== '<' && c !== '\\').join('');
const unpackAnswers = s => typeof s === 'string' ? s.split(' ').flatMap((g, t) => (g.match(/../g) || []).map(x => [PACK.indexOf(x[0]) * 85 + PACK.indexOf(x[1]), t + 1])) : s;
const unpackPlayer = p => Array.isArray(p) ? { id: p[0], n: p[1], ...p[2] } : p;
if (typeof module !== 'undefined') module.exports = { unpackPlayer, unpackAnswers, PACK, byFame, fameOf, strip, dist, index, nearest, ALIAS, EPOCH, DAY, norm, phon, match, dayIndex, nextDayAt, dailySet, score, streak, shareText, shuffle };
