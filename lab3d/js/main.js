// conect labo: a scroll-driven walk around the round table.
import { SECTIONS as KOREAN, SUMMARY } from './content.js';
import { dressPage, t, translate } from './language.js';
import { buildPage } from './page.js';
import { download } from './load.js';

const { gsap, ScrollTrigger } = window;
gsap.registerPlugin(ScrollTrigger);
dressPage();
const SECTIONS = translate(KOREAN);
const page = buildPage(SECTIONS, translate(SUMMARY));

const loadText = document.getElementById('load-text');
const loadNumber = document.getElementById('load-number');
const loadBar = document.getElementById('load-bar');

try {
  const report = (part) => {
    loadNumber.textContent = `${Math.round(part * 100)}%`;
    loadBar.style.transform = `scaleX(${part})`;
  };
  const files = download((part) => report(part * .94));
  files.catch(() => {});                             // createLab reports it
  const { createLab } = await import('./lab.js');
  const lab = await createLab(SECTIONS, page, files, report);
  window.conectLab = lab;                            // for checking a view from the console
} catch (error) {
  console.error(error);
  loadText.textContent = t('3D 연구실을 열지 못해 글로만 보여 드립니다.');
  document.body.classList.add('flat');
  await new Promise((done) => setTimeout(done, 1200));
}
document.body.classList.remove('loading');
ScrollTrigger.refresh();
try {                                                // back to where the language was changed
  const place = sessionStorage.getItem('place');
  sessionStorage.removeItem('place');
  if (place) scrollTo(0, +place);
} catch { /* storage is off */ }
