// 사용법: node tools/build.mjs
// content/*.mjs 의 글로 홈과 기획 상세 페이지를 만든다. 생성된 HTML은 직접 고치지 않는다.
import { mkdirSync, writeFileSync, readdirSync } from 'node:fs';

const SITE = 'https://kimmakttung.github.io/portfolio/';
const MAIL = 'k89313360@gmail.com';
const root = new URL('../', import.meta.url);
const order = ['ko', 'ja', 'en', 'vi', 'zh-CN', 'ne'];
const langs = (await Promise.all(readdirSync(new URL('content/', root)).filter(f => f.endsWith('.mjs')).map(f => import(new URL('content/' + f, root)))))
  .map(m => m.default).sort((a, b) => order.indexOf(a.code) - order.indexOf(b.code));

const e = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const fonts = {
  ko: 'Noto+Serif+KR:wght@500;600;900&family=IBM+Plex+Sans+KR:wght@400;600', ja: 'Noto+Serif+JP:wght@500;600;900&family=IBM+Plex+Sans+JP:wght@400;600',
  en: 'Noto+Serif:wght@500;600;900&family=IBM+Plex+Sans:wght@400;600', vi: 'Noto+Serif:wght@500;600;900&family=IBM+Plex+Sans:wght@400;600',
  'zh-CN': 'Noto+Serif+SC:wght@500;600;900&family=Noto+Sans+SC:wght@400;600', ne: 'Noto+Serif+Devanagari:wght@500;600;900&family=Noto+Sans+Devanagari:wght@400;600',
};
const latin = 'Playfair+Display:ital,wght@0,800;1,500';
const mark = ([a, b]) => `${e(a)}<em>${e(b)}</em>`;
const label = k => k.short || k.name.join('').replace(/[.,]$/, '');
const cover = (k, r, lazy) => `<img src="${r}images/works/${k.id}-cover.webp" alt="${e(k.cover)}" width="1800" height="856"${lazy ? ' loading="lazy"' : ''}>`;

function page(c, path, { title, desc, body, cls = '' }) {
  const r = '../'.repeat((c.dir + path).split('/').length - 1), home = r + c.dir + 'index.html';
  const url = l => SITE + l.dir + path.replace('index.html', '');
  const switcher = langs.length < 2 ? '' : `<details class="lang"><summary aria-label="${e(c.lang)}">${e(c.label)}</summary><ul>${langs.map(l => `<li><a href="${r + l.dir + path}" lang="${l.code}" hreflang="${l.code}"${l === c ? ' aria-current="true"' : ''}>${e(l.label)}</a></li>`).join('')}</ul></details>`;
  const html = `<!doctype html>
<html lang="${c.code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>${e(title)}</title>
<meta name="description" content="${e(desc)}">
<meta name="theme-color" content="#f4efe3">
<link rel="canonical" href="${url(c)}">
${langs.map(l => `<link rel="alternate" hreflang="${l.code}" href="${url(l)}">`).join('\n')}
<meta property="og:type" content="website">
<meta property="og:title" content="${e(title)}">
<meta property="og:description" content="${e(desc)}">
<meta property="og:url" content="${url(c)}">
<meta property="og:locale" content="${c.locale}">
<meta property="og:image" content="${SITE}images/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="${r}images/brand-favicon-32.png">
<link rel="apple-touch-icon" href="${r}images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=${latin}&family=${fonts[c.code]}&display=swap">
<link rel="stylesheet" href="${r}css/site.css">
<script src="${r}js/site.js" defer></script>
</head>
<body class="${cls}">
<a class="skip" href="#main">${e(c.skip)}</a>
<header class="bar wrap"><a class="logo" href="${home}">${e(c.name)}</a><nav>${Object.entries(c.nav).map(([k, v]) => `<a class="n-${k}" href="${home}#${k}">${e(v)}</a>`).join('')}</nav>${switcher}</header>
<main id="main">
${body({ r, home })}
</main>
<footer class="wrap" id="contact">
<h2>${e(c.contact.h)}</h2>
<p>${e(c.contact.p)}</p>
<p class="mail"><a href="mailto:${MAIL}">${MAIL}</a><button type="button" data-copy="${MAIL}" data-done="${e(c.contact.copied)}" hidden>${e(c.contact.copy)}</button></p>
<p class="end"><span>© ${e(c.name)}</span><a href="${r}login.html">${e(c.admin)}</a><a href="#main">${e(c.top)}</a></p>
</footer>
</body>
</html>
`;
  const out = new URL(c.dir + path, root);
  mkdirSync(new URL('.', out), { recursive: true });
  writeFileSync(out, html);
}

// name 과 cover 가 있는 사례는 큰 그림 기사로, 나머지는 목록 한 줄로 보인다.
for (const c of langs) {
  const main = c.cases.filter(k => k.cover), rest = c.cases.filter(k => !k.cover), href = (k, r) => `${r + c.dir}works/${k.id}.html`;
  page(c, 'index.html', { title: c.title, desc: c.desc, cls: 'home', body: ({ r }) => `<div class="wrap">
<div class="mast"><p class="brand">${mark([c.brand[0] + ' ', c.brand[1]])}</p><p>${e(c.tag)}</p></div>
<section class="intro"><div>
<h1>${c.hero.h.map(l => `<span>${e(l)}</span>`).join(' ')}</h1>
<p>${e(c.hero.p)}</p>
<ul>${c.hero.facts.map(f => `<li>${e(f)}</li>`).join('')}</ul>
</div><nav class="toc" aria-label="${e(c.contents)}"><h2>${e(c.contents)}</h2>
${main.map(k => `<a href="#${k.id}"><b>${e(label(k))}</b><i></i><span>${e(k.kind)}</span></a>`).join('\n')}
<a href="#index"><b>${e(c.indexH)}</b><i></i><span>${rest.length}</span></a>
</nav></section>
<div id="work">${main.map((k, i) => `<article class="feature" id="${k.id}">
<h2><a href="${href(k, r)}"><span class="en">${mark(k.name)}</span> <span class="ttl">${e(k.t)}</span></a></h2>
<a class="plate" href="${href(k, r)}" tabindex="-1" aria-hidden="true">${cover(k, r, i)}</a>
<div class="sum"><p>${e(k.s)}</p><div><strong>${e(k.kind)}</strong><a class="read" href="${href(k, r)}" aria-label="${e(label(k) + ' ' + c.read)}">${e(c.read)} →</a></div></div>
</article>`).join('\n')}</div>
<section class="list" id="index"><div><h2>${e(c.indexH)}</h2><p>${e(c.indexP)}</p></div>
<ul>${rest.map(k => `<li><a href="${href(k, r)}"><b>${e(k.t)}</b><i></i><span>${e(k.kind)}</span></a></li>`).join('\n')}</ul></section>
<section class="list more" id="more"><div><h2>${e(c.moreH)}</h2><p>${e(c.moreP)}</p></div>
<ul>${c.more.map(([t, d]) => `<li><h3>${e(t)}</h3><p>${e(d)}</p></li>`).join('')}</ul></section>
<section class="about" id="about"><img src="${r}images/profile-casual.webp" alt="${e(c.about.alt)}" width="900" height="1200" loading="lazy"><div><h2>${e(c.about.h)}</h2>${c.about.p.map(p => `<p>${e(p)}</p>`).join('')}
<dl>${c.about.facts.map(([k, v]) => `<div><dt>${e(k)}</dt><dd>${e(v)}</dd></div>`).join('')}</dl></div></section>
</div>` });

  c.cases.forEach((k, i) => {
    const nx = c.cases[(i + 1) % c.cases.length];
    page(c, `works/${k.id}.html`, { title: `${k.t} | ${c.name}`, desc: k.s, cls: 'case', body: ({ r, home }) => `<article class="wrap">
<header class="top"><a class="back" href="${home}#${k.cover ? k.id : 'index'}">← ${e(c.back)}</a>
<h1>${k.name ? `<span class="en">${mark(k.name)}</span> ` : ''}<span class="ttl">${e(k.t)}</span></h1><p class="event">${e(k.event)}</p></header>
${k.cover ? `<div class="plate">${cover(k, r)}</div>` : ''}
<div class="lead"><p>${e(k.s)}</p>${k.links ? `<p class="go">${k.links.map(([a, u]) => `<a class="read" href="${u}" target="_blank" rel="noopener">${e(a)} ↗</a>`).join('')}</p>` : ''}</div>
<dl class="facts">${k.facts.map(([a, b]) => `<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('')}</dl>
<div class="parts">${k.parts.map(([h, p]) => `<section><h2>${e(h)}</h2><p>${e(p)}</p></section>`).join('')}${k.learn ? `<section class="learn"><h2>${e(c.learnH)}</h2><p>${e(k.learn)}</p></section>` : ''}</div>
${k.shots ? `<ol class="shots">${k.shots.map(([f, t]) => `<li><img src="${r}images/works/${k.id}-${f}.webp" alt="" width="660" height="1310" loading="lazy"><p>${e(t)}</p></li>`).join('')}</ol>` : ''}
<a class="next" href="${nx.id}.html"><span>${e(c.next)}</span><strong>${e(nx.t)}</strong></a>
</article>` });
  });
}
console.log(langs.map(l => l.code).join(', '), '생성 완료');
