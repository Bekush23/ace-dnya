/* Язык. Тексты в src/i18n/*.json: ключ -> строка с {подстановками}; {one, few, many, other} - формы числа по n; список - имена.
   Строка с адресом страницы: русская на главной, английская в /en/. Партию, сохранения и ссылки-вызовы язык не трогает. */
const Lang = (() => {
  const ALL = typeof TEXTS !== 'undefined' ? TEXTS : { ru: require('./i18n/ru.json'), en: require('./i18n/en.json') };
  const KEY = 'ace-day-lang', RU = ['ru', 'uk', 'be', 'kk'], web = typeof document !== 'undefined';
  const rules = {}; for (const l in ALL) rules[l] = new Intl.PluralRules(l);
  let cur = 'ru';
  function t(key, p = {}) {
    let v = ALL[cur][key]; if (v === undefined) throw Error('no text: ' + key);
    if (Array.isArray(v)) return v;
    if (typeof v === 'object') v = v[rules[cur].select(p.n)] ?? v.other;
    return v.replace(/\{(\w+)\}/g, (m, k) => p[k] ?? m);
  }
  /* saved: выбор переключателем; page: язык адреса; link: открыта ссылка-вызов, тогда важен язык друга, а не отправителя */
  function pick({ saved, page, browser, link, bot }) {
    if (bot) return page;                                  // поисковик видит язык адреса
    if (ALL[saved]) return saved;
    if (page === 'en' && !link) return 'en';
    return RU.includes(String(browser).toLowerCase().split('-')[0]) ? 'ru' : 'en';
  }
  /* тексты без подстановок: data-t="ключ", атрибуты: data-l="aria-label:ключ;placeholder:ключ" */
  function apply() {
    document.documentElement.lang = cur; document.title = t('title');
    document.querySelector('meta[name=description]')?.setAttribute('content', t('meta.desc'));
    for (const e of document.querySelectorAll('[data-t]')) e.textContent = t(e.dataset.t);
    for (const e of document.querySelectorAll('[data-l]')) for (const x of e.dataset.l.split(';')) { const [a, k] = x.split(':'); e.setAttribute(a, t(k)); }
    for (const e of document.querySelectorAll('[data-lang]')) e.setAttribute('aria-pressed', e.dataset.lang === cur);
  }
  /* на опубликованном сайте адрес меняется вместе с языком, страница при этом не перезагружается */
  function address() {
    const at = l => document.querySelector(`link[rel=alternate][hreflang=${l}]`)?.href, home = at('ru'), here = location.href.split(/[?#]/)[0].replace(/index\.html$/, '');
    if (home && (here === home || here === at('en')) && here !== at(cur)) try { history.replaceState(history.state, '', at(cur) + location.search + location.hash); } catch {}
  }
  function set(l, keep) { if (!ALL[l]) return; cur = l; if (!web) return; if (keep) try { localStorage.setItem(KEY, l); } catch {} apply(); address(); }
  if (web) {
    let saved = null; try { saved = localStorage.getItem(KEY); } catch {}
    cur = pick({ saved, page: document.documentElement.lang, browser: navigator.language, link: /^#v\d/.test(location.hash), bot: /bot|crawl|spider|slurp/i.test(navigator.userAgent) }); address();
  }
  return { t, pick, set, apply, address, get cur() { return cur; }, all: Object.keys(ALL) };
})();
if (typeof module !== 'undefined') module.exports = Lang;
