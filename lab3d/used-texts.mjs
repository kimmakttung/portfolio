// Every Korean text the page shows: content.js, index.html and the fixed labels in the scripts.
import fs from 'node:fs';
import { SECTIONS, SUMMARY } from './js/content.js';

export const korean = /[가-힣]/;
export const used = new Set();
const walk = (thing) => {
  if (typeof thing === 'string') { if (korean.test(thing)) used.add(thing); }
  else if (thing && typeof thing === 'object') Object.values(thing).forEach(walk);
};
walk([SECTIONS, SUMMARY]);
const read = (name) => fs.readFileSync(new URL(name, import.meta.url), 'utf8').replace(/<!--[\s\S]*?-->|<noscript>[\s\S]*?<\/noscript>|^\s*\/\/.*$|\s\/\/ .*$|\/\*[\s\S]*?\*\//gm, '');
for (const [, text] of read('../index.html').matchAll(/(?:>|content="|aria-label=")\s*([^<>"]*[가-힣][^<>"]*?)\s*(?=[<"])/g)) used.add(text);
for (const name of ['page', 'panels', 'main']) for (const [, text] of read(`js/${name}.js`).matchAll(/'([^'\n]*[가-힣][^'\n]*)'/g)) used.add(text);
