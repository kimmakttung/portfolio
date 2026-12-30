// node lab3d/check-words.mjs : lists Korean texts without a translation, and unused rows.
import fs from 'node:fs';
import { SECTIONS, SUMMARY } from './js/content.js';
import { LANGUAGES, WORDS } from './js/words.js';

const used = new Set(), korean = /[가-힣]/;
const walk = (thing) => {
  if (typeof thing === 'string') { if (korean.test(thing)) used.add(thing); }
  else if (thing && typeof thing === 'object') Object.values(thing).forEach(walk);
};
walk([SECTIONS, SUMMARY]);
const read = (name) => fs.readFileSync(new URL(name, import.meta.url), 'utf8').replace(/<!--[\s\S]*?-->|<noscript>[\s\S]*?<\/noscript>|^\s*\/\/.*$|\s\/\/ .*$|\/\*[\s\S]*?\*\//gm, '');
for (const [, text] of read('../index.html').matchAll(/(?:>|content="|aria-label=")\s*([^<>"]*[가-힣][^<>"]*?)\s*(?=[<"])/g)) used.add(text);
for (const name of ['page', 'panels', 'main']) for (const [, text] of read(`js/${name}.js`).matchAll(/'([^'\n]*[가-힣][^'\n]*)'/g)) used.add(text);

const rows = new Map(WORDS.map((row) => [row[0], row]));
const missing = [...used].filter((text) => !rows.has(text));
const unused = [...rows.keys()].filter((text) => !used.has(text));
const broken = WORDS.filter((row) => row.length !== LANGUAGES.length || row.some((word) => !word || word !== word.trim() && row[0] !== '명') || row.slice(1).some((word) => korean.test(word)));
const twice = WORDS.map((row) => row[0]).filter((text, i, all) => all.indexOf(text) !== i);
for (const [label, list] of Object.entries({ missing, unused, broken: broken.map((row) => row[0]), twice })) console.log(`${label}: ${list.length}`, list.map((text) => `\n  ${text}`).join(''));
process.exitCode = missing.length || broken.length || twice.length ? 1 : 0;
