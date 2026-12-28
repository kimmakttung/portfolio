// Builds the menu, the section panels and the detail sheet from content.js.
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
  }
  if (sheet.links) {
    text.append(make('div', { className: 'links' }, ...sheet.links.map(([label, href]) => outside(label, href))));
  }
  return nodes.length ? [make('div', { className: 'media' }, ...nodes), text] : [text];
}

export function buildPage(sections) {
  const main = document.querySelector('main');
  const menu = document.getElementById('menu');
  const sheet = document.getElementById('sheet');
  const body = document.getElementById('sheet-body');

  // The page has a <base>, so links within it need the page's own address.
  document.querySelector('header .mark').href = `${location.pathname}#top`;

  const openSheet = (index) => {
    const section = sections[index];
    if (!section?.sheet || sheet.open) return;
    body.className = section.sheet.video ? 'film' : section.sheet.images || section.image ? '' : 'list';
    body.replaceChildren(...sheetContent(section));
    sheet.style.setProperty('--accent', section.accent);
    sheet.showModal();
    sheet.scrollTop = 0;
    document.documentElement.style.overflow = 'hidden';
  };
  document.getElementById('sheet-close').addEventListener('click', () => sheet.close());
  sheet.addEventListener('click', (event) => { if (event.target === sheet) sheet.close(); });
  sheet.addEventListener('close', () => {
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
    const link = make('a', { href: `${location.pathname}#${section.id}`, textContent: section.menu });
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
  return { openSheet, setActive, sheet, blocks: [...main.children] };
}
