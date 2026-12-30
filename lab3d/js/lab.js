// The 3D lab: loads the model, follows the scroll, answers the pointer.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { applyRoomLight, captureReflections, glowOnly, spill } from './room-light.js';
import { createHoloScreens } from './holo.js';
import { PICTURES, poses } from './path.js';
import { FACE as face, lang } from './language.js';

const { gsap, ScrollTrigger } = window;
const { damp, degToRad } = THREE.MathUtils;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 820px)');
const light = small.matches || matchMedia('(pointer: coarse)').matches;   // phones: lighter effects

async function texture(source) {
  const image = new Image();
  image.src = typeof source === 'string' ? source : URL.createObjectURL(source);
  await image.decode();
  const map = new THREE.Texture(image);
  map.needsUpdate = true;
  return map;
}

/** What an empty slot shows until its picture arrives: the title on dark glass. */
async function titleCard({ title, kind, accent = '#c9a27a' }, big) {
  const canvas = document.createElement('canvas');
  canvas.width = big ? 960 : 640;
  canvas.height = canvas.width * 9 / 16;
  const pen = canvas.getContext('2d');
  pen.scale(canvas.width / 960, canvas.width / 960);
  await Promise.race([
    Promise.all([document.fonts.load(`700 60px ${face}`, title), document.fonts.load(`500 30px ${face}`, kind)]),
    new Promise((done) => setTimeout(done, 2500)),
  ]).catch(() => {});
  const fill = pen.createLinearGradient(0, 0, 960, 540);
  fill.addColorStop(0, '#2b2420');
  fill.addColorStop(1, '#120f0e');
  pen.fillStyle = fill;
  pen.fillRect(0, 0, 960, 540);
  pen.fillStyle = accent;
  pen.font = `500 34px ${face}`;
  pen.fillText(kind, 70, 104);
  pen.fillStyle = '#f4efe9';
  pen.font = `700 84px ${face}`;
  // Japanese and Chinese have no spaces to break at, so they break between words the browser finds.
  const words = /^(ja|zh)/.test(lang) && window.Intl?.Segmenter
    ? [...new Intl.Segmenter(lang, { granularity: 'word' }).segment(title)].map(({ segment }) => segment)
      .reduce((all, word) => (all.length && /^[・、。）」”，！？：]/.test(word) ? all[all.length - 1] += word : all.push(word), all), [])
    : title.split(/(?<= )/);
  const widest = Math.max(...words.map((word) => pen.measureText(word.trim()).width));
  if (widest > 820) pen.font = `700 ${84 * 820 / widest}px ${face}`;
  const lines = [''];
  for (const word of words) {
    const longer = lines.at(-1) + word;
    if (lines.at(-1) && pen.measureText(longer.trim()).width > 820) lines.push(word); else lines[lines.length - 1] = longer;
  }
  lines.forEach((line, i) => pen.fillText(line, 70, 468 - (lines.length - 1 - i) * 100));
  return new THREE.CanvasTexture(canvas);
}

export async function createLab(sections, page, download, onProgress) {
  const canvas = document.getElementById('lab');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: light, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.AgXToneMapping;
  renderer.toneMappingExposure = 1.9;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#050506');
  const camera = new THREE.PerspectiveCamera(60, 1, .08, 400);

  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  // Decode textures through <img>: strict hosts refuse fetch() on blob addresses.
  loader.register((parser) => {
    parser.textureLoader = new THREE.TextureLoader(parser.options.manager);
    return { name: 'image_textures' };
  });
  const files = await download;
  const [gltf, roomMap, hallMap, tableMap, books] = await Promise.all([
    files.model.arrayBuffer().then((data) => loader.parseAsync(data, '')),
    texture(files.room), texture(files.hall), texture(files.table), files.books.text().then(JSON.parse),
  ]);
  const root = gltf.scene;
  scene.add(root);
  root.updateMatrixWorld(true);
  const get = (name) => root.getObjectByName(name);
  const hall = get('gallery_hall'), table = get('round_table'), globe = get('globe_spin'), photos = get('hologram_photos');
  root.traverse((o) => { if (o.isLight) o.visible = false; });    // their light is in the bake

  glowOnly(root);
  // The hall's many lines of light would drown it in bloom at full strength.
  const calm = new Map();
  hall.traverse((mesh) => {
    if (!mesh.isMesh || !/^(cove|ring)_light_glow/.test(mesh.material.name)) return;
    if (!calm.has(mesh.material)) {
      const material = mesh.material.clone();
      material.color.multiplyScalar(.3);
      calm.set(mesh.material, material);
    }
    mesh.material = calm.get(mesh.material);
  });
  applyRoomLight(root, { roomMap, hallMap, tableMap, books });
  captureReflections(renderer, scene, root, [table, get('hologram_globe'), photos]);
  scene.environmentIntensity = 1;

  /* Holograms: light added on top of the room, never blocking it */
  const holograms = [];
  // Without the bloom pass (phones) the globe looks thin and the photos too bright.
  const boost = (group) => (!light ? 1 : group.parent === photos ? .6 : 2);
  for (const group of [get('hologram_globe'), ...photos.children]) {
    const own = new Map();                     // each photo fades on its own
    group.traverse((mesh) => {
      if (!mesh.material?.transparent) return;
      if (!own.has(mesh.material)) {
        const material = mesh.material.clone();
        material.depthWrite = false;
        material.blending = THREE.AdditiveBlending;
        own.set(mesh.material, material);
        holograms.push({ material, opacity: material.opacity * boost(group), photo: group.parent === photos ? group : null });
      }
      mesh.material = own.get(mesh.material);
    });
  }

  /* Exhibition screen */
  let screen;
  get('screen_surface').traverse((mesh) => { if (mesh.isMesh) screen = mesh.material; });
  const idle = screen.emissiveMap;
  const glow = screen.emissiveIntensity * .8;
  const pictures = new Map();
  const loadPicture = (index) => {
    const url = sections[index]?.screen;
    if (!url) return Promise.resolve(idle);
    if (!pictures.has(url)) {
      pictures.set(url, texture(url).then((map) => {
        map.flipY = false;
        map.colorSpace = THREE.SRGBColorSpace;
        map.anisotropy = 8;
        renderer.initTexture(map);
        return map;
      }).catch(() => idle));
    }
    return pictures.get(url);
  };
  const spillColor = new THREE.Color();
  const show = async (index) => {
    const map = await loadPicture(index);
    if (index !== active) return;
    const section = sections[index];
    spillColor.set(section?.screen ? section.light : '#30343c').multiplyScalar(section?.screen ? 5 : 1.5);
    const swap = () => { screen.emissiveMap = map; };
    if (still) { swap(); screen.emissiveIntensity = glow; spill.value.copy(spillColor); draw(); return; }
    gsap.timeline({ overwrite: true, onUpdate: wake })
      .to(screen, { emissiveIntensity: 0, duration: .28, ease: 'power2.in', overwrite: true })
      .add(swap)
      .to(screen, { emissiveIntensity: glow, duration: .7, ease: 'power2.out' })
      .to(spill.value, { r: spillColor.r, g: spillColor.g, b: spillColor.b, duration: .7, overwrite: true }, '<');
  };

  /* Table menu: panel n sits at -90 + 72n degrees; n = 0 is 기획자 이야기 */
  const panels = [];
  if (lang !== 'ko') await (await import('./panels.js')).rewordTable(get, renderer);
  sections.forEach((section, index) => {
    if (!section.table) return;
    get(`table_panel_0${section.table}`).traverse((mesh) => {
      if (!mesh.isMesh) return;
      mesh.material.emissiveMap.anisotropy = 8;
      panels.push({ mesh, index, base: mesh.material.emissiveIntensity, level: 1 });
    });
  });

  /* Gallery hall: each picture is a slot, filled from content.js or left as a title card */
  const hang = (name, index, work) => get(name).traverse((mesh) => {
    if (!mesh.isMesh) return;
    const material = mesh.material;
    panels.push({ mesh, index, base: material.color.r, level: 1, hall: true });
    const set = (map) => {
      map.flipY = false;
      map.colorSpace = THREE.SRGBColorSpace;
      map.anisotropy = 8;
      renderer.initTexture(map);
      material.map?.dispose();
      material.map = map;
      if (still) draw();
    };
    titleCard(work, !light && work.slot).then(set);
    if (work.image) texture(work.image).then(set).catch(() => {});
  });
  // Pictures 6 and 7 came after the model was baked: copies of picture 2, moved and turned.
  for (const n of [6, 7]) {
    const source = get('gallery_02'), copy = source.clone();
    const [x, y, z, face] = PICTURES[1], [tx, ty, tz, turned] = PICTURES[n - 1];
    copy.traverse((part) => {
      part.name = part.name.replace('gallery_02', `gallery_0${n}`);
      if (part.isMesh) part.material = part.material.clone();
    });
    copy.rotation.y = Math.atan2(face[1], face[0]) - Math.atan2(turned[1], turned[0]);
    copy.position.set(tx, ty, tz).sub(new THREE.Vector3(x, y, z).applyEuler(copy.rotation));
    source.parent.add(copy);
  }
  sections.forEach((section, index) => {
    if (section.slot) hang(`gallery_0${section.slot}_surface`, index, { ...section, title: section.name });
    section.slots?.forEach((work, k) => hang(`activity_0${k + 1}_surface`, index, work));
  });

  const holo = createHoloScreens(scene, page.blocks, sections);

  /* Sizes and effects */
  const view = { w: 1, h: 1, safe: 1, ratio: 0, right: 0, up: 0 };
  let composer = null, bloom = null, ratio = Math.min(devicePixelRatio, 1.5);
  if (!light) {
    composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
    bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .16, .5, .95);
    // The glow is soft anyway: blur it at page size, not at the screen's full sharpness.
    const setSize = bloom.setSize.bind(bloom);
    bloom.setSize = () => setSize(view.w, view.h);
    composer.addPass(new RenderPass(scene, camera));
    composer.addPass(bloom);
    composer.addPass(new OutputPass());
  }
  // The canvas fills the tallest the page can get. `safe` is the part that stays
  // visible while a phone browser shows its bars; the shot and the panels fit in it.
  // It only shrinks, so nothing jumps when the bars slide away on scrolling.
  const ruler = document.body.appendChild(Object.assign(document.createElement('i'), { className: 'ruler' }));
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const seen = Math.min(innerHeight, ruler.offsetHeight || Infinity, h);
    const safe = w === view.w && light ? Math.min(view.safe, seen) : seen;
    if (w === view.w && h === view.h && safe === view.safe && ratio === view.ratio) return;
    Object.assign(view, { w, h, safe, ratio });
    document.documentElement.style.setProperty('--safe', `${safe}px`);
    const narrow = view.w <= 820;
    view.right = narrow ? 0 : .16;             // leave the panel's side of the frame calm
    view.up = narrow ? .2 : 0;
    renderer.setPixelRatio(ratio);
    renderer.setSize(view.w, view.h, false);
    if (composer) { composer.setPixelRatio(ratio); composer.setSize(view.w, view.h); }
    holo.layout(view, aim);
    if (still) draw();
  }

  /* Scroll */
  const { steps, timing, track } = poses(small.matches, innerHeight < 480);
  small.addEventListener('change', () => location.reload());
  const pose = { ...steps[0] };
  const pointer = { x: 0, y: 0, px: 0, py: 0 };
  let active = -1, hover = -1, last = 0, time = 0;

  // Point a camera from a pose; `sway` adds the pointer's parallax.
  function aim(eye, step, sway = 0) {
    const at = typeof step === 'number' ? steps[step] : step;
    const angle = degToRad(at.angle);
    const aspect = view.w / view.safe;
    // Narrow screens see less to the sides, so widen the lens and step back a little.
    const tall = THREE.MathUtils.clamp((1.5 - aspect) / 1.05, 0, 1);
    const radius = at.radius ? Math.min(at.radius + tall * .5 * Math.min(at.radius / 3, 1), 5.75) : 0;
    const a = angle + pointer.px * .035 * sway;
    eye.position.set(at.cx + Math.cos(a) * radius, at.height - pointer.py * .12 * sway, at.cz - Math.sin(a) * radius);
    if (at.radius < 1) {                       // in the hall the pointer leans the camera sideways
      const lean = pointer.px * .14 * sway * (1 - at.radius), dx = at.x - at.cx, dz = at.z - at.cz, far = Math.hypot(dx, dz);
      eye.position.x -= dz / far * lean;
      eye.position.z += dx / far * lean;
    }
    eye.lookAt(at.x, at.y, at.z);
    eye.rotateZ(degToRad(at.roll));
    eye.fov = Math.min(at.fov + tall * 20, 86);
    eye.aspect = aspect;
    eye.setViewOffset(view.w, view.safe, -view.right * view.w, view.up * view.safe, view.w, view.h);
  }
  function place() {
    aim(camera, pose, still ? 0 : 1);
    camera.updateMatrixWorld();
    table.rotation.y = degToRad(pose.spin);
  }

  const spotAt = new THREE.Vector3();
  let photoLevel = 1;
  function paint(delta) {
    const breathe = still ? 1 : 1 + Math.sin(time * 1.7) * .035 + (Math.sin(time * 23) * Math.sin(time * 5.3) > .93 ? -.16 : 0);
    // While a case is on the exhibition screen, the floating photos step back.
    const dim = sections[active]?.screen ? .22 : 1;
    photoLevel = still ? dim : damp(photoLevel, dim, 3, delta);
    for (const h of holograms) {
      // A photo that drifts right in front of the camera thins out.
      const near = h.photo ? THREE.MathUtils.smoothstep(h.photo.getWorldPosition(spotAt).distanceTo(camera.position), 1.4, 3.2) : 1;
      h.material.opacity = h.opacity * breathe * near * (h.photo ? photoLevel : 1);
    }
    for (const p of panels) {
      const goal = p.index === hover ? 1.7 : p.index === active ? 1.1 : .75;
      p.level = still ? goal : damp(p.level, goal, 6, delta);
      if (p.hall) p.mesh.material.color.setScalar(p.base * p.level);
      else p.mesh.material.emissiveIntensity = p.base * p.level;
    }
    if (!still) {
      globe.rotation.y += delta * .09;
      photos.children.forEach((photo, i) => { photo.position.y = photo.userData.y + Math.sin(time * .5 + i * 1.7) * .025; });
    }
  }
  // The floating photos carry real screens and covers from the projects.
  photos.children.forEach((photo, i) => {
    let face;
    photo.traverse((mesh) => { if (/^photo_\d+$/.test(mesh.name) && mesh.isMesh) face = mesh.material; });
    if (!face) return;
    texture(`assets/photo-${i + 1}.webp`).then((map) => {
      map.flipY = false;
      map.colorSpace = THREE.SRGBColorSpace;
      map.anisotropy = 4;
      renderer.initTexture(map);
      face.map = map;
      if (still) draw();
    }).catch(() => {});
  });
  photos.children.forEach((photo) => { photo.userData.y = photo.position.y; });

  function draw(delta = 0) {
    place();
    paint(delta);
    holo.draw(camera, view, time, still, page.sheet.open);
    if (composer) composer.render(delta); else renderer.render(scene, camera);
  }

  const setActive = (index) => {
    if (index === active) return;
    active = index;
    page.setActive(index);
    show(index);
    loadPicture(index + 1);
  };

  let timeline = null;
  if (still) {
    // Reduced motion: one fixed view per section, cross-faded.
    page.blocks.forEach((block, i) => ScrollTrigger.create({
      trigger: block, start: 'top 50%', end: 'bottom 50%',
      onToggle: ({ isActive }) => {
        if (!isActive) return;
        canvas.classList.add('swap');
        setTimeout(() => { Object.assign(pose, steps[i * 2]); holo.screens.forEach((screen, k) => { screen.enter = k === i ? 1 : 0; }); setActive(i - 1); draw(); canvas.classList.remove('swap'); }, 350);
      },
    }));
  } else {
    // Section heights and the camera's timeline share one timing (path.js), in screens.
    page.blocks.forEach((block, i) => { block.style.height = `${(timing[i].hold + (timing[i + 1]?.travel ?? 1)) * 100}vh`; });
    timeline = gsap.timeline({ paused: true, defaults: { ease: 'none' } });
    track.forEach(({ pose: to, duration }) => timeline.to(pose, { ...to, duration }));
    ScrollTrigger.create({
      animation: timeline, trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: light ? 1.1 : .9,
    });
    // Scroll position `later` screens after the camera sets off from stop i.
    const gone = (i, later) => {
      const block = page.blocks[i], { hold } = timing[i];
      return block.offsetTop + block.offsetHeight * (hold + later) / (hold + timing[i + 1].travel);
    };
    page.blocks.forEach((block, i) => {
      const screen = holo.screens[i];
      if (i > 0) gsap.fromTo(screen, { enter: 0 }, { enter: 1, ease: 'none', scrollTrigger: { trigger: block, start: 'top 38%', end: 'top 2%', scrub: .4 } });
      if (i < page.blocks.length - 1) gsap.fromTo(screen, { leave: 0 }, { leave: 1, ease: 'none', scrollTrigger: { start: () => gone(i, .02), end: () => gone(i, .28), scrub: .4 } });
    });
    page.blocks.forEach((block, i) => ScrollTrigger.create({
      trigger: block, start: 'top 50%', end: 'bottom 50%', onToggle: ({ isActive }) => { if (isActive) setActive(i - 1); },
    }));
  }

  /* Pointer: small parallax, and the table's screens are buttons */
  const ray = new THREE.Raycaster(), spot = new THREE.Vector2(), facing = new THREE.Vector3();
  const panelAt = (event) => {
    if (page.sheet.open || event.target.closest('a, button, dialog')) return -1;
    spot.set(event.clientX / view.w * 2 - 1, 1 - event.clientY / view.h * 2);
    ray.setFromCamera(spot, camera);
    // From inside the lab the hall's pictures are behind a wall. Backs don't count.
    const inHall = camera.position.z > 6;
    const near = panels.filter((p) => inHall || !p.hall);
    const hit = ray.intersectObjects(near.map((p) => p.mesh), false)
      .find(({ face, object }) => facing.copy(face.normal).transformDirection(object.matrixWorld).dot(ray.ray.direction) < 0);
    return hit ? near.find((p) => p.mesh === hit.object).index : -1;
  };
  let moved = null;                            // looked up once per drawn frame, however fast the mouse
  const point = () => {
    if (!moved) return;
    hover = panelAt(moved);
    moved = null;
    document.body.style.cursor = hover >= 0 ? 'pointer' : '';
  };
  addEventListener('pointermove', (event) => {
    if (event.pointerType !== 'mouse') return;
    pointer.x = event.clientX / view.w * 2 - 1;
    pointer.y = event.clientY / view.h * 2 - 1;
    moved = event;
    if (still) { point(); draw(); }
  });
  const goTo = (index) => {
    const block = page.blocks[index + 1];
    const top = block ? block.offsetTop + 2 : 0;
    scrollTo({ top, behavior: still ? 'auto' : 'smooth' });
  };
  addEventListener('click', (event) => {
    const index = panelAt(event);
    if (index < 0) return;
    if (index === active && sections[index].sheet) page.openSheet(index); else goTo(index);
  });
  document.querySelectorAll('header a').forEach((link) => link.addEventListener('click', (event) => {
    event.preventDefault();
    goTo(sections.findIndex((section) => link.hash === `#${section.id}`));
  }));

  /* Loop: full speed while something moves, 30 frames a second at rest, none when hidden */
  let busy = 0, before = -1;
  function wake() { if (still) draw(); else busy = performance.now() + 500; }
  function frame(now) {
    if (document.hidden || (page.sheet.open && light) || lab.paused) { last = 0; return; }
    const gap = last ? (now - last) / 1000 : 0;
    const scroll = timeline.time();
    if (scroll !== before || Math.hypot(pointer.x - pointer.px, pointer.y - pointer.py) > .01) busy = now + 500;
    before = scroll;
    if (last && now > busy && gap < .03) return;
    const delta = Math.min(gap, .05);
    last = now;
    time += delta;
    pointer.px = damp(pointer.px, pointer.x, 3, delta);
    pointer.py = damp(pointer.py, pointer.y, 3, delta);
    point();
    if (now < busy) keepSmooth(gap);
    draw(delta);
  }

  // Softens the picture on slow machines. If that brings no speed (a browser that
  // is held at 30 frames to save power, say), it goes back to sharp and stays.
  const gaps = [];
  let settled = false, sharp = 0, was = 0;
  function keepSmooth(gap) {
    if (settled || gap <= 0 || gap > 1) return;
    gaps.push(gap);
    if (gaps.length < 24) return;
    const typical = gaps.sort((a, b) => a - b)[12];
    gaps.length = 0;
    if (sharp && typical > was * .93) { ratio = sharp; settled = true; resize(); return; }
    sharp = 0;
    if (typical < .021 || ratio <= .75) return;
    was = typical;
    sharp = ratio;
    ratio = Math.max(ratio * Math.max(Math.sqrt(.0167 / typical), .7), .75);
    resize();
  }
  const lab = { renderer, scene, camera, pose, steps, draw, timeline, paused: false, setActive, resize, step: (t) => { time += t; } };

  addEventListener('resize', resize);
  visualViewport?.addEventListener('resize', () => { if (visualViewport.scale === 1) resize(); });
  document.fonts?.addEventListener?.('loadingdone', () => { holo.layout(view, aim); if (still) draw(); });
  page.sheet.addEventListener('close', () => { if (still || light) draw(); });
  resize();
  setActive(-1);
  onProgress(.97);
  // Build every shader and send every mesh and picture to the graphics card now,
  // behind the loading screen, so nothing stutters when it first comes into view.
  renderer.setRenderTarget(composer?.readBuffer ?? null);    // shaders depend on where they draw
  await renderer.compileAsync(scene, camera);
  renderer.setRenderTarget(null);
  const culled = [];
  scene.traverse((o) => { if (o.frustumCulled) { o.frustumCulled = false; culled.push(o); } });
  draw();
  culled.forEach((o) => { o.frustumCulled = true; });
  draw();
  onProgress(1);
  if (!still) renderer.setAnimationLoop(frame);
  return lab;
}
