// Which language the page speaks, and the words for it. index.html picks the
// language first (address ?lang=, the visitor's last choice, then the browser).
export const lang = document.documentElement.lang;
const NAMES = { ko: '한국어', ja: '日本語', en: 'English', ne: 'नेपाली', 'zh-Hans': '简体中文', 'zh-Hant': '繁體中文', vi: 'Tiếng Việt' };
const SHORT = { ko: '한', ja: '日', en: 'EN', ne: 'ने', 'zh-Hans': '简', 'zh-Hant': '繁', vi: 'VI' };
export const FACE = {
  ja: '"Pretendard JP Variable", "Hiragino Sans", "Noto Sans JP", sans-serif',
  ne: '"Pretendard Variable", "Noto Sans Devanagari Variable", "Kohinoor Devanagari", sans-serif',
  'zh-Hans': '"Noto Sans SC Variable", "PingFang SC", "Microsoft YaHei", sans-serif',
  'zh-Hant': '"Noto Sans TC Variable", "PingFang TC", "Microsoft JhengHei", sans-serif',
  vi: '"Inter Variable", "Helvetica Neue", Arial, sans-serif',
}[lang] || '"Pretendard Variable", Pretendard, sans-serif';

const words = new Map();
if (lang !== 'ko') {
  try {
    const { LANGUAGES, WORDS } = await import('./words.js');
    const column = LANGUAGES.indexOf(lang);
    for (const row of WORDS) words.set(row[0], row[column]);
  } catch (error) { console.error(error); }        // the page still opens, in Korean
}

/** The text in the page's language; `{name}` places are filled from `values`. */
export const t = (text, values = {}) => (words.get(text) ?? text).replace(/\{(\w+)\}/g, (_, key) => values[key]);

/** A copy of anything in content.js with every text translated. */
export const translate = (thing) => {
  if (typeof thing === 'string') return t(thing);
  if (Array.isArray(thing)) return thing.map(translate);
  if (thing && typeof thing === 'object') return Object.fromEntries(Object.entries(thing).map(([key, value]) => [key, translate(value)]));
  return thing;
};

/** Translate what index.html already shows and set up the language switch. */
export function dressPage() {
  if (words.size) {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode, text = node.data.trim();
      if (words.has(text)) node.data = node.data.replace(text, () => words.get(text));
    }
    for (const node of document.querySelectorAll('[aria-label]')) node.setAttribute('aria-label', t(node.getAttribute('aria-label')));
    document.title = t(document.title);
    for (const meta of document.querySelectorAll('meta[name="description"], meta[property^="og:"]')) meta.content = t(meta.content);
  }
  const select = document.getElementById('language');
  select.previousElementSibling.textContent = SHORT[lang];
  select.replaceChildren(...Object.entries(NAMES).map(([code, name]) => {
    const option = new Option(name, code, false, code === lang);
    option.lang = code;
    return option;
  }));
  select.addEventListener('change', () => {
    try {
      localStorage.setItem('lang', select.value);
      sessionStorage.setItem('place', scrollY);      // main.js returns to the same spot
    } catch { /* private window: the address still carries the choice */ }
    const next = new URL(location.href);
    next.searchParams.set('lang', select.value);
    location.assign(next.href);
  });
  document.documentElement.classList.remove('wait');
}
