// The words on the round table's five screens. The model carries Korean ones;
// for another language this redraws the words and keeps the picture on the right.
// Layout and colours follow 3d/blender/panels.py.
import * as THREE from 'three';
import { FACE, t } from './language.js';

const NAV = ['이야기', 'CLARIO', 'YORIMICHI', '제주신화', '연결'];
const PAGES = [
  ['기획자 이야기', '사람, 문화, 브랜드를 연결하는 김도현', ['부산외국어대학교', '한일문화콘텐츠전공', 'JLPT N1'], '#d6303a'],
  ['CLARIO', '여러 언어로 보는 대학 생활 안내 사이트', ['청해진 연수 결과물', '2026.12.18 발표 완료'], '#5caae8'],
  ['YORIMICHI', '남는 시간과 기분에 맞춘 여행지 추천', ['해커톤 최우수상', '팀 작품'], '#f0a254'],
  ['제주신화 IP 기획', '심방이 주인공인 2.5D 픽셀 액션 게임', ['제주 신화', '게임 기획'], '#62be96'],
  ['새로운 연결', '함께할 다음 이야기를 기다립니다', ['GitHub', '연락하기'], '#bea0e2'],
];
const INK = '#eef4fa', SOFT = '#9eb0c2', WIDE = 1024, TALL = 340, ROOM = 606;

export async function rewordTable(get, renderer) {
  await Promise.race([
    Promise.all([700, 600, 500].map((weight) => document.fonts.load(`${weight} 40px ${FACE}`, PAGES.map(([title, line]) => t(title) + t(line)).join('')))),
    new Promise((done) => setTimeout(done, 2500)),
  ]).catch(() => {});
  PAGES.forEach(([title, line, chips, accent], page) => get(`table_panel_0${page + 1}`).traverse((mesh) => {
    if (!mesh.isMesh) return;
    const old = mesh.material.emissiveMap;
    const canvas = Object.assign(document.createElement('canvas'), { width: WIDE, height: TALL });
    const pen = canvas.getContext('2d');
    pen.drawImage(old.image, 0, 0, WIDE, TALL);
    pen.fillStyle = '#0b1017';
    pen.fillRect(0, 0, WIDE, 70);
    pen.fillRect(0, 0, 660, TALL);
    // Longer words get a smaller size instead of running into the picture.
    const text = (x, y, words, weight, size, color, room = ROOM) => {
      pen.font = `${weight} ${size}px ${FACE}`;
      const wide = pen.measureText(words).width;
      if (wide > room) pen.font = `${weight} ${size * room / wide}px ${FACE}`;
      pen.fillStyle = color;
      pen.fillText(words, x, y);
      return Math.min(wide, room);
    };
    text(40, 44, 'conect labo', 600, 21, INK);
    let x = 984;
    for (let k = 4; k >= 0; k--) {
      pen.font = `500 18px ${FACE}`;
      const wide = pen.measureText(t(NAV[k])).width;
      text(x - wide, 44, t(NAV[k]), 500, 18, k === page ? INK : SOFT);
      if (k === page) { pen.fillStyle = accent; pen.fillRect(x - wide, 53, wide, 3); }
      x -= wide + 26;
    }
    text(40, 158, t(title), 700, 70, INK);
    text(42, 208, t(line), 500, 29, SOFT);
    pen.font = `600 22px ${FACE}`;
    const names = chips.map((chip) => t(chip));
    const total = names.reduce((sum, name) => sum + pen.measureText(name).width + 46, -12);
    const fit = Math.min(1, ROOM / total);
    x = 40;
    names.forEach((name, k) => {
      pen.font = `600 ${22 * fit}px ${FACE}`;
      const wide = pen.measureText(name).width + 34 * fit;
      pen.fillStyle = k ? '#1e2834' : accent;
      pen.beginPath();
      pen.roundRect(x, 246, wide, 44, 22);
      pen.fill();
      pen.fillStyle = k === 0 && page ? '#0c1016' : INK;
      pen.fillText(name, x + 17 * fit, 268 + 7.5 * fit);
      x += wide + 12 * fit;
    });
    const map = new THREE.CanvasTexture(canvas);
    map.flipY = false;
    map.colorSpace = THREE.SRGBColorSpace;
    map.wrapS = old.wrapS;
    map.wrapT = old.wrapT;
    map.channel = old.channel;
    map.offset.copy(old.offset);
    map.repeat.copy(old.repeat);
    map.anisotropy = 8;
    renderer.initTexture(map);
    mesh.material.emissiveMap = map;
    old.dispose();
  }));
}
