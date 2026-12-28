// Uses the light baked in Blender (3d/blender/bake.py) instead of live lamps.
// Every patched material: takes diffuse light only from the bake, reflects the
// room with a box-shaped correction, and catches a little glow from the screen.
import * as THREE from 'three';

const RANGE = 4 * Math.PI;                     // LIGHT_RANGE in bake.py, as irradiance
export const spill = { value: new THREE.Color(0, 0, 0) };   // colour the screen casts
const vec = (x, y, z) => ({ value: new THREE.Vector3(x, y, z) });
const ZONES = {                                // inner sizes in metres, and where reflections are taken
  room: { uRoomMin: vec(-7, 0, -6), uRoomMax: vec(7, 5, 6), uProbe: vec(0, 2.1, 0), uSpill: spill },
  hall: { uRoomMin: vec(-12, 0, 6.25), uRoomMax: vec(12, 10, 56), uProbe: vec(0, 3.2, 25), uSpill: { value: new THREE.Color(0, 0, 0) } },
};
const hallMaterials = new Set();

const boxReflection = `
  reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
  vec3 roomPoint = ( ( vec4( - vViewPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
  vec3 toWall = max( ( uRoomMax - roomPoint ) / reflectVec, ( uRoomMin - roomPoint ) / reflectVec );
  reflectVec = normalize( roomPoint + reflectVec * max( min( min( toWall.x, toWall.y ), toWall.z ), 0.0 ) - uProbe );`;

function patch(material, source, zone) {
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, ZONES[zone]);
    const pars = THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
      'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );', boxReflection);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform vec3 uRoomMin, uRoomMax, uProbe, uSpill;`)
      .replace('#include <envmap_physical_pars_fragment>', pars)
      .replace('#include <color_fragment>', '')
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
        reflectedLight.directDiffuse = vec3( 0.0 );
        irradiance = ${source};
        vec3 litPoint = ( ( vec4( - vViewPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
        vec3 toScreen = vec3( 6.8, 2.55, 0.0 ) - litPoint;
        float far2 = dot( toScreen, toScreen ) + 2.0;
        vec3 facing = transformNormalByInverseViewMatrix( geometryNormal, viewMatrix );
        irradiance += uSpill * max( dot( facing, normalize( toScreen ) ), 0.0 ) / far2;`);
  };
  material.customProgramCacheKey = () => source;
  return material;
}

/**
 * Lines of light, holograms, pictures and the night outside only glow, so they
 * skip the lighting maths: one flat colour or image. The table's screens and the
 * exhibition screen keep theirs for the reflections.
 */
export function glowOnly(root) {
  const flat = new Map();
  root.traverse((mesh) => {
    const from = mesh.material;
    if (!mesh.isMesh || !from.emissive?.getHex() || /^(panel_image|screen_image)/.test(from.name)) return;
    const id = from.name;                       // the loader copies materials per mesh kind
    if (!flat.has(id)) {
      const material = new THREE.MeshBasicMaterial({
        name: from.name, map: from.emissiveMap, transparent: from.transparent, opacity: from.opacity, side: from.side,
      });
      material.color.copy(from.emissive).multiplyScalar(from.emissiveIntensity);
      flat.set(id, material);
    }
    mesh.material = flat.get(id);
  });
}

/** Give every baked mesh its light. `books` is books.json: [x, y, z, r, g, b]. */
export function applyRoomLight(root, { roomMap, hallMap, tableMap, books }) {
  for (const map of [roomMap, hallMap, tableMap]) {
    map.flipY = false;
    map.channel = 1;
    map.colorSpace = THREE.SRGBColorSpace;
    map.anisotropy = 4;
  }
  const cache = new Map();
  const lit = (material, key, source, map) => {
    const id = material.uuid + key;
    if (!cache.has(id)) {
      const copy = material.clone();
      copy.name = material.name;
      if (map) { copy.lightMap = map; copy.lightMapIntensity = RANGE; }
      const zone = key === 'hall' ? 'hall' : 'room';
      if (zone === 'hall') hallMaterials.add(copy);
      cache.set(id, patch(copy, source, zone));
    }
    return cache.get(id);
  };
  const cells = new Map();
  for (const book of books) {
    const key = Math.round(book[1] * 2);
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push(book);
  }
  const matrix = new THREE.Matrix4(), at = new THREE.Vector3(), color = new THREE.Color();
  root.traverse((mesh) => {
    if (!mesh.isMesh || !mesh.material.emissive || mesh.material.emissive.getHex()) return;
    if (mesh.isInstancedMesh) {
      for (let i = 0; i < mesh.count; i++) {
        mesh.getMatrixAt(i, matrix);
        at.setFromMatrixPosition(matrix).applyMatrix4(mesh.matrixWorld);
        let best = null, near = Infinity;
        for (let row = -1; row <= 1; row++) {
          for (const book of cells.get(Math.round(at.y * 2) + row) || []) {
            const d = (book[0] - at.x) ** 2 + (book[1] - at.y) ** 2 + (book[2] - at.z) ** 2;
            if (d < near) { near = d; best = book; }
          }
        }
        mesh.setColorAt(i, color.setRGB(best[3], best[4], best[5]));
      }
      mesh.material = lit(mesh.material, 'book', `vec3( vColor ) * ${Math.PI.toFixed(5)}`);
    } else if (mesh.geometry.attributes.color) {
      mesh.material = lit(mesh.material, 'vertex', `vec3( vColor ) * ${RANGE.toFixed(5)}`);
    } else if (mesh.geometry.attributes.uv1) {
      let part = 'room';
      mesh.traverseAncestors((p) => {
        if (p.name === 'round_table') part = 'table';
        if (p.name === 'gallery_hall') part = 'hall';
      });
      mesh.material = lit(mesh.material, part, 'lightMapIrradiance', { table: tableMap, hall: hallMap, room: roomMap }[part]);
    }
  });
}

/** Photograph the empty lab and the hall once and use them for every reflection. */
export function captureReflections(renderer, scene, root, hidden) {
  const maker = new THREE.PMREMGenerator(renderer);
  const shoot = (zone) => maker.fromScene(scene, 0, .1, 300, { size: 256, position: ZONES[zone].uProbe.value }).texture;
  hidden.forEach((o) => { o.visible = false; });
  const room = shoot('room'), hall = shoot('hall');
  hidden.forEach((o) => { o.visible = true; });
  scene.environment = room;
  hallMaterials.forEach((material) => { material.envMap = hall; material.needsUpdate = true; });
  maker.dispose();
}
