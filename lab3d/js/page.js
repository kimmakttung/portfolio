// Builds the menu, the section panels and the detail sheet from content.js.
import { t } from './language.js';

const make = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};
const outside = (text, href) => make('a', {
  href, textContent: text, ...(href.startsWith('https:') && { target: '_blank', rel: 'noopener' }),   // mail and phone open in place
});
const pairs = (rows) => make('dl', {}, ...rows.map(([key, value]) =>
  make('div', {}, make('dt', { textContent: key }), make('dd', {}, value))));

function panel(section, open) {
  const box = make('div', { className: 'panel' },
    make('h2', { textContent: section.title }),
    make('p', { className: 'line', textContent: section.line }));
  if (section.points) {
    box.append(make('ul', { className: 'points' }, ...section.points.map((t) => make('li', { textContent: t }))));
  }
  if (section.contacts) {
    const rows = pairs(section.contacts.filter(([, href]) => href)
      .map(([label, href, text]) => [label, outside(text, href)]));
    rows.className = 'contacts';
    box.append(rows);
  }
  if (section.sheet) {
    const button = make('button', { className: 'more', type: 'button', textContent: section.more });
    button.addEventListener('click', open);
    box.append(button);
  }
  return box;
}

// Each bar is `total` cells, one per person, so the length reads as "6 of 9".
const chart = ({ title, total, unit, rows, note }) => make('figure', { className: 'chart' },
  make('figcaption', { textContent: title }),
  make('dl', {}, ...rows.map(([label, count]) => {
    const bar = make('span', { className: 'cells' }, ...Array.from({ length: total }, (_, i) => make('i', { className: i < count ? 'on' : '' })));
    bar.setAttribute('aria-hidden', 'true');
    return make('div', {}, make('dt', { textContent: label }), make('dd', {}, bar, make('b', { textContent: `${count}${unit}` })));
  })),
  make('p', { textContent: note }));

function sheetContent(section) {
  const { title, sheet } = section;
  const nodes = [];
  // Works in the gallery hall share one picture between the wall and the sheet.
  if (section.image && !sheet.images) nodes.push(make('img', { src: section.image, alt: section.title }));
  for (const [src, alt, width, height] of sheet.images || []) {
    nodes.push(make('img', { src, alt, width, height, className: height > width ? 'tall' : '' }));
  }
  if (sheet.video) {
    const [src, poster, label] = sheet.video;
    const video = make('video', { src, poster, controls: true, muted: true, playsInline: true, preload: 'none' });
    video.setAttribute('aria-label', label);
    nodes.push(video);
  }
  const text = make('div', { className: 'text' }, make('h2', { id: 'sheet-title', textContent: title }));
  if (sheet.facts) text.append(pairs(sheet.facts));
  const parts = make('div', { className: 'parts' });
  text.append(parts);
  for (const [heading, body] of sheet.parts) {
    parts.append(make('div', {}, make('h3', { textContent: heading }), make('p', { textContent: body })));
    if (sheet.chart && parts.childElementCount === 1) parts.append(chart(sheet.chart));
  }
  if (sheet.links) {
    text.append(make('div', { className: 'links' }, ...sheet.links.map(([label, href]) => outside(label, href))));
  }
  return nodes.length ? [make('div', { className: 'media' }, ...nodes), text] : [text];
}

function summaryContent(summary, sections, open) {
  const find = (id) => sections.findIndex((section) => section.id === id);
  const story = (id, text, className) => {
    const button = make('button', { type: 'button', className, textContent: text });
    button.addEventListener('click', () => open(find(id)));
    return button;
  };
  const [src, alt] = summary.photo;
  const contacts = sections.find((section) => section.contacts).contacts.filter(([, href]) => href);
  return [
    make('div', { className: 'who' },
      make('img', { src, alt, width: 240, height: 240 }),
      make('div', {},
        make('h2', { id: 'sheet-title', textContent: summary.name }),
        make('p', { textContent: summary.line }),
        make('ul', { className: 'points' }, ...summary.facts.map((fact) => make('li', { textContent: fact }))))),
    make('h3', { textContent: t('대표작') }),
    make('div', { className: 'works' }, ...summary.works.map(({ id, image, text, facts }) => {
      const { name, accent } = sections[find(id)];
      const card = make('article', {},
        make('img', { src: image, alt: t('{name} 화면', { name }), width: 1440, height: 810 }),
        make('h4', { textContent: name }), make('p', { textContent: text }), pairs(facts),
        story(id, t('{name} 이야기 보기', { name }), 'link'));
      card.style.setProperty('--accent', accent);
      return card;
    })),
    make('div', { className: 'rest' },
      make('div', {}, make('h3', { textContent: t('그 밖의 기획') }),
        make('ul', {}, ...summary.others.map(([id, text]) => make('li', {}, story(id, sections[find(id)].name, 'link'), make('span', { textContent: text }))))),
      make('div', {}, make('h3', { textContent: t('수상') }),
        make('p', { textContent: summary.award[0] }), make('p', { className: 'small', textContent: summary.award[1] }),
        make('h3', { textContent: t('연락처') }),
        pairs(contacts.map(([label, href, text]) => [label, outside(text, href)])))),
  ];
}

export function buildPage(sections, summary) {
  const main = document.querySelector('main');
  const menu = document.getElementById('menu');
  const sheet = document.getElementById('sheet');
  const body = document.getElementById('sheet-body');

  // The page has a <base>, so links within it need the page's own address.
  document.querySelector('header .mark').href = `${location.pathname}${location.search}#top`;

  const close = document.getElementById('sheet-close');
  const address = (hash) => history.replaceState(null, '', location.pathname + location.search + hash);
  let inside = '';                              // 'summary', or 'story' when opened from the summary
  const show = () => {
    if (!sheet.open) sheet.showModal();
    sheet.scrollTop = 0;
    document.documentElement.style.overflow = 'hidden';
    close.textContent = t(inside === 'story' ? '요약으로' : '닫기');
    close.setAttribute('aria-label', t(inside === 'story' ? '요약으로 돌아가기' : '상세 닫기'));
  };
  const openSummary = () => {
    if (sheet.open && inside !== 'story') return;
    inside = 'summary';
    body.className = 'summary';
    body.replaceChildren(...summaryContent(summary, sections, openSheet));
    sheet.style.setProperty('--accent', sections[0].accent);
    address('#summary');
    show();
  };
  const openSheet = (index) => {
    const section = sections[index];
    if (!section?.sheet || (sheet.open && inside !== 'summary')) return;
    inside = inside === 'summary' ? 'story' : '';
    body.className = section.sheet.video ? 'film' : section.sheet.images || section.image ? '' : 'list';
    body.replaceChildren(...sheetContent(section));
    sheet.style.setProperty('--accent', section.accent);
    show();
  };
  const leave = () => { if (inside === 'story') openSummary(); else sheet.close(); };
  close.addEventListener('click', leave);
  sheet.addEventListener('click', (event) => { if (event.target === sheet) leave(); });
  sheet.addEventListener('cancel', (event) => { if (inside === 'story') { event.preventDefault(); leave(); } });
  document.querySelectorAll('[data-summary]').forEach((button) => button.addEventListener('click', openSummary));
  const fromAddress = () => { if (location.hash === '#summary') openSummary(); };
  addEventListener('hashchange', fromAddress);
  sheet.addEventListener('close', () => {
    if (inside) address('');
    inside = '';
    body.replaceChildren();                    // also stops the video
    document.documentElement.style.overflow = '';
  });

  sections.forEach((section, index) => {
    const block = make('section', { id: section.id },
      make('div', { className: 'pin' }, panel(section, () => openSheet(index))));
    block.setAttribute('aria-label', section.name);
    block.style.setProperty('--accent', section.accent);
    main.append(block);
    if (!section.menu) return;
    const link = make('a', { href: `${location.pathname}${location.search}#${section.id}`, textContent: section.menu });
    link.setAttribute('aria-label', section.menuName || section.name);
    menu.append(link);
  });

  const links = [...menu.children];
  const setActive = (index) => {
    const group = sections[index]?.group || sections[index]?.id;
    links.forEach((link) => {
      if (link.hash === `#${group}`) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });
    document.documentElement.style.setProperty('--accent', sections[Math.max(index, 0)].accent);
  };
  fromAddress();
  return { openSheet, setActive, sheet, blocks: [...main.children] };
}
