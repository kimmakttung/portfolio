// node lab3d/check-words.mjs : lists Korean texts without a translation, and unused rows.
import { korean, used } from './used-texts.mjs';
import { LANGUAGES, WORDS } from './js/words.js';

const rows = new Map(WORDS.map((row) => [row[0], row]));
const missing = [...used].filter((text) => !rows.has(text));
const unused = [...rows.keys()].filter((text) => !used.has(text));
const broken = WORDS.filter((row) => row.length !== LANGUAGES.length || row.some((word) => !word || word !== word.trim() && row[0] !== '명') || row.slice(1).some((word) => korean.test(word)));
const twice = WORDS.map((row) => row[0]).filter((text, i, all) => all.indexOf(text) !== i);
for (const [label, list] of Object.entries({ missing, unused, broken: broken.map((row) => row[0]), twice })) console.log(`${label}: ${list.length}`, list.map((text) => `\n  ${text}`).join(''));
process.exitCode = missing.length || broken.length || twice.length ? 1 : 0;
