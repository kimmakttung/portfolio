// Hologram screens: each section's panel floats in the lab at a fixed spot.
// The words stay real HTML (sharp, selectable, clickable) and are projected with
// the camera's own matrix; a glowing glass sheet is drawn behind them in WebGL.
import * as THREE from 'three';

const { degToRad } = THREE.MathUtils;
const DISTANCE = 2.4;                          // metres in front of the stop's camera

const glass = (accent) => new THREE.ShaderMaterial({
  transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
  uniforms: {
    uSize: { value: new THREE.Vector2(1, 1) }, uAccent: { value: new THREE.Color(accent) },
    uOpen: { value: 0 }, uTime: { value: 0 }, uPixel: { value: .001 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }`,
  fragmentShader: `
    uniform vec2 uSize; uniform vec3 uAccent; uniform float uOpen, uTime, uPixel;
    varying vec2 vUv;
    void main() {
      vec2 p = vUv * uSize, q = min( p, uSize - p );
      float edge = max( min( q.x, q.y ), 0.0 );
      float line = 1.0 - smoothstep( uPixel, uPixel * 2.4, edge );
      float corner = line * step( max( q.x, q.y ), 0.12 );
      float halo = exp( - edge * 16.0 );
      float scan = 0.5 + 0.5 * sin( p.y * 420.0 - uTime * 2.0 );
      float sweep = smoothstep( 0.10, 0.0, abs( fract( uTime * 0.07 ) * 1.4 - 0.2 - ( 1.0 - vUv.y ) ) );
      vec3 cool = vec3( 0.42, 0.68, 0.92 );
      vec3 color = vec3( 0.003, 0.006, 0.010 ) + cool * ( 0.006 + 0.006 * scan + 0.014 * sweep )
        + mix( cool, uAccent, 0.35 ) * halo * 0.12 + cool * line * 0.7 + uAccent * corner * 2.2;
      float alpha = 0.87 + 0.1 * halo + line * 0.2;
      gl_FragColor = vec4( color, alpha * uOpen );
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});

export function createHoloScreens(scene, blocks, sections) {
  document.body.classList.add('holo');
  const screens = blocks.map((block, i) => {
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), glass(sections[i - 1]?.accent || '#ff5a5f'));
    mesh.renderOrder = 20;
    mesh.frustumCulled = false;
    mesh.visible = false;
    scene.add(mesh);
    return { box: block.querySelector('.panel'), mesh, enter: i ? 0 : 1, leave: 0, anchor: new THREE.Matrix4(), w: 1, h: 1, unit: 1 };
  });
  const eye = new THREE.PerspectiveCamera();
  const toPixels = new THREE.Matrix4(), matrix = new THREE.Matrix4(), local = new THREE.Matrix4();

  /** Hang every screen where it fills its place in the frame once the camera has arrived. */
  function layout(view, aim) {
    const narrow = view.w <= 820;
    screens.forEach((screen, i) => {
      aim(eye, i * 2);
      eye.updateMatrixWorld();
      const w = screen.w = screen.box.offsetWidth, h = screen.h = screen.box.offsetHeight;
      const low = !narrow && view.safe < 480;                      // a phone on its side
      const top = low ? 60 : narrow ? 64 : 74, bottom = low ? 34 : narrow ? 50 : 16;   // clear of menu and edge
      // Short windows get a smaller panel; upright phones leave room for the scene above it.
      const room = narrow ? Math.max(view.safe * .54, h * .84) : Infinity;
      const fit = Math.min(1, (view.safe - top - bottom) / h, room / h);
      const pixel = 2 * DISTANCE * Math.tan(degToRad(eye.fov) / 2) / view.safe;
      const unit = screen.unit = pixel * fit;
      const wide = w * fit, tall = h * fit;
      const left = narrow ? (view.w - wide) / 2 : Math.max(view.w * .066, low ? 60 : 28);
      const from = narrow ? view.safe - tall - bottom : Math.max((view.safe - tall) / 2 + (low ? 0 : 14), top);
      // Undo the sideways shift of the lens, then turn the screen a little to the room.
      const x = (left + wide / 2 - view.w * (.5 + view.right)) * pixel;
      const y = -(from + tall / 2 - view.safe * (.5 - view.up)) * pixel;
      local.makeRotationY(degToRad(narrow ? 3 : 13)).setPosition(x, y, -DISTANCE);
      screen.anchor.multiplyMatrices(eye.matrixWorld, local);
      screen.mesh.matrixAutoUpdate = false;
      screen.mesh.material.uniforms.uSize.value.set(w * unit, h * unit);
      screen.mesh.material.uniforms.uPixel.value = unit;
    });
  }

  function draw(camera, view, time, still, covered) {
    toPixels.set(view.w / 2, 0, 0, view.w / 2, 0, -view.h / 2, 0, view.h / 2, 0, 0, 1, 0, 0, 0, 0, 1);
    for (const { box, mesh, enter, leave, anchor, w, h, unit } of screens) {
      const open = enter * (1 - leave);
      const shown = open > .01 && !covered;
      mesh.visible = shown;
      box.style.visibility = shown ? 'visible' : 'hidden';
      if (!shown) continue;
      // Opens from a line of light, like a projector warming up.
      const tall = still ? 1 : THREE.MathUtils.smoothstep(open, 0, .7);
      const float = still ? 0 : Math.sin(time * .8) * .008;
      matrix.copy(anchor).multiply(local.makeTranslation(0, float, 0)).multiply(local.makeScale(1, Math.max(tall, .012), 1));
      mesh.matrix.copy(matrix).multiply(local.makeScale(w * unit, h * unit, 1));
      mesh.material.uniforms.uOpen.value = Math.min(open * 2, 1);
      mesh.material.uniforms.uTime.value = still ? 0 : time;
      // Local pixels -> metres -> camera -> page pixels.
      matrix.multiply(local.set(unit, 0, 0, -w / 2 * unit, 0, -unit, 0, h / 2 * unit, 0, 0, unit, 0, 0, 0, 0, 1));
      matrix.premultiply(camera.matrixWorldInverse).premultiply(camera.projectionMatrix).premultiply(toPixels);
      const e = matrix.elements;
      e[2] = e[6] = e[14] = 0;                 // flat on the page: depth is already in the perspective
      e[8] = e[9] = e[11] = 0; e[10] = 1;
      if (e[15] <= .05) { box.style.visibility = 'hidden'; mesh.visible = false; continue; }
      const k = 1 / e[15];
      box.style.transform = `matrix3d(${e.map((v) => (v * k).toFixed(8)).join(',')})`;
      box.style.opacity = THREE.MathUtils.smoothstep(open, .45, 1);
    }
  }
  return { screens, layout, draw };
}
