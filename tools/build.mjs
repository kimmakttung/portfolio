// 사용법: node tools/build.mjs
// content/*.mjs 의 글로 홈과 기획 상세 페이지를 만든다. 생성된 HTML은 직접 고치지 않는다.
import { mkdirSync, writeFileSync, readdirSync } from 'node:fs';
import { draw } from './art.mjs';

const SITE = 'https://kimmakttung.github.io/portfolio/';
const MAIL = 'k89313360@gmail.com';
const root = new URL('../', import.meta.url);
const order = ['ko', 'ja', 'en', 'vi', 'zh-CN'];
const langs = (await Promise.all(readdirSync(new URL('content/', root)).filter(f => f.endsWith('.mjs')).map(f => import(new URL('content/' + f, root)))))
  .map(m => m.default).sort((a, b) => order.indexOf(a.code) - order.indexOf(b.code));

const e = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const icon = (k, box = '-110 -150 220 220', cls = '') => `<svg class="${cls}" viewBox="${box}" aria-hidden="true">${draw(k)}</svg>`;
const boxes = { gonggi: '-105 -72 210 145', ddakji: '-98 -98 196 196', yut: '-100 -105 200 210', yoyo: '-90 -152 180 220', hat: '-112 -82 224 150', lantern: '-118 -116 236 230', passport: '-104 -116 216 226' };
const fonts = {
  ko: 'Do+Hyeon&family=IBM+Plex+Sans+KR:wght@400;600', ja: 'Dela+Gothic+One&family=IBM+Plex+Sans+JP:wght@400;600',
  en: 'Do+Hyeon&family=IBM+Plex+Sans:wght@400;600', vi: 'Saira+Semi+Condensed:wght@700&family=IBM+Plex+Sans:wght@400;600', 'zh-CN': 'ZCOOL+QingKe+HuangYou&family=Noto+Sans+SC:wght@400;600',
};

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
<meta name="theme-color" content="#6b1b3c">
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=${fonts[c.code]}&display=swap">
<link rel="stylesheet" href="${r}css/site.css">
<script src="${r}js/site.js" defer></script>
</head>
<body class="${cls}">
<a class="skip" href="#main">${e(c.skip)}</a>
<header class="bar"><a class="logo" href="${home}">${e(c.name)}</a><nav>${Object.entries(c.nav).map(([k, v]) => `<a class="n-${k}" href="${home}#${k}">${e(v)}</a>`).join('')}</nav>${switcher}</header>
<main id="main">
${body({ r, home })}
</main>
<section class="contact band" id="contact">
<h2>${e(c.contact.h)}</h2>
<p>${e(c.contact.p)}</p>
<p class="mail"><a href="mailto:${MAIL}">${MAIL}</a><button type="button" data-copy="${MAIL}" data-done="${e(c.contact.copied)}" hidden>${e(c.contact.copy)}</button></p>
<footer><span>© ${e(c.name)}</span><a href="${r}login.html">${e(c.admin)}</a><a href="#main">${e(c.top)}</a></footer>
</section>
</body>
</html>
`;
  const out = new URL(c.dir + path, root);
  mkdirSync(new URL('.', out), { recursive: true });
  writeFileSync(out, html);
}

// 첫 화면 그림: 상모 띠가 사진 뒤와 앞을 지나며 몸을 감는다.
const spots = { hat: [548, 92, .95, 0, 82], yut: [96, 205, .8, -8, 102], gonggi: [112, 520, 1, 0, 84], ddakji: [612, 640, .82, 0, 106], yoyo: [664, 372, .82, 0, 82] };
const ribbon = (d, w = 25) => `<path d="${d}" fill="none" stroke="#3d0a20" stroke-opacity=".3" stroke-width="${w}" transform="translate(5 9)" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#d9c9cf" stroke-width="${w}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#fff" stroke-width="${w - 7}" transform="translate(0 -3)" stroke-linecap="round"/>`;
const stage = (c, r) => `<svg class="stage" viewBox="0 0 720 780" role="group" aria-label="${e(c.hero.alt)}">
<circle cx="365" cy="430" r="300" fill="#84284f"/>
${ribbon('M548 34C420-30 190 10 170 150C152 290 400 330 560 250C640 212 650 300 606 420')}
<image href="${r}images/profile-transparent.webp" x="112" y="106" width="504" height="674"/>
${ribbon('M606 420C560 556 420 606 280 612C150 614 60 640 40 770', 27)}
${c.cases.filter(k => !k.web).map(k => { const [x, y, s, rot, ly] = spots[k.art]; return `<a href="${r + c.dir}works/${k.id}.html" class="spot"><title>${e(k.t)}</title><rect x="${x - 90}" y="${y - 90}" width="180" height="${ly + 105}" fill="transparent"/><g transform="translate(${x} ${y}) scale(${s}) rotate(${rot})"><g class="hop">${draw(k.art)}</g></g><text x="${x}" y="${y + ly}" text-anchor="middle">${e(k.thing)}</text></a>`; }).join('\n')}
</svg>`;

for (const c of langs) {
  page(c, 'index.html', { title: c.title, desc: c.desc, cls: 'home', body: ({ r }) => `<section class="hero"><div class="say">
<h1>${c.hero.h.map(l => `<span>${e(l)}</span>`).join(' ')}</h1>
<p>${e(c.hero.p)}</p>
<ul>${c.hero.facts.map(f => `<li>${e(f)}</li>`).join('')}</ul>
<p class="go"><a class="btn" href="#work">${e(c.hero.cta)}</a><a class="btn line" href="#contact">${e(c.hero.mail)}</a></p>
<p class="note">${e(c.hero.note)}</p>
</div>${stage(c, r)}</section>
${[['webH', 'webP', k => k.web, 'id="work"'], ['workH', 'workP', k => !k.web, '']].map(([h, p, f, id]) => `<section class="work" ${id}><div class="band head"><h2>${e(c[h])}</h2><p>${e(c[p])}</p></div>
<div class="tiles">${c.cases.filter(f).map(k => `<a class="tile ${k.id}" href="${r + c.dir}works/${k.id}.html">${icon(k.art, boxes[k.art])}<div><p>${e(k.kind)}</p><h3>${e(k.t)}</h3><p>${e(k.s)}</p><span>${e(c.read)}</span></div></a>`).join('\n')}</div></section>`).join('\n')}
<section class="more band" id="more"><div class="head"><h2>${e(c.moreH)}</h2><p>${e(c.moreP)}</p></div>
<ul>${c.more.map(([t, d, w]) => `<li><h3>${e(t)}</h3><p>${e(d)}</p><small>${e(w)}</small></li>`).join('')}</ul></section>
<section class="about" id="about"><img src="${r}images/profile-casual.webp" alt="${e(c.about.alt)}" width="900" height="1200" loading="lazy"><div class="band"><h2>${e(c.about.h)}</h2>${c.about.p.map(p => `<p>${e(p)}</p>`).join('')}
<dl>${c.about.facts.map(([k, v]) => `<div><dt>${e(k)}</dt><dd>${e(v)}</dd></div>`).join('')}</dl></div></section>` });

  c.cases.forEach((k, i) => {
    const nx = c.cases[(i + 1) % c.cases.length];
    page(c, `works/${k.id}.html`, { title: `${k.t} | ${c.name}`, desc: k.s, cls: 'case', body: ({ r, home }) => `<article>
<header class="top ${k.id}"><div><a class="back" href="${home}#work">${e(c.back)}</a><p>${e(k.event)}</p><h1>${e(k.t)}</h1><p class="lead">${e(k.s)}</p>${k.links ? `<p class="go">${k.links.map(([a, u], i) => `<a class="btn${i ? ' line' : ''}" href="${u}" target="_blank" rel="noopener">${e(a)}</a>`).join('')}</p>` : ''}</div>${icon(k.art, boxes[k.art])}</header>
<dl class="band facts">${k.facts.map(([a, b]) => `<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('')}</dl>
<div class="band parts">${k.parts.map(([h, p]) => `<section><h2>${e(h)}</h2><p>${e(p)}</p></section>`).join('')}</div>
${k.shots ? `<ol class="shots">${k.shots.map(([f, t]) => `<li><img src="${r}images/works/${k.id}-${f}.webp" alt="" width="660" height="1310" loading="lazy"><p>${e(t)}</p></li>`).join('')}</ol>` : ''}
${k.learn ? `<section class="learn ${k.id}"><h2>${e(c.learnH)}</h2><p>${e(k.learn)}</p></section>` : ''}
</article>
<a class="next ${nx.id}" href="${nx.id}.html"><span>${e(c.next)}</span><strong>${e(nx.t)}</strong>${icon(nx.art, boxes[nx.art])}</a>` });
  });
}
console.log(langs.map(l => l.code).join(', '), '생성 완료');
