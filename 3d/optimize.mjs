// Packs the baked model for the web: node optimize.mjs OUT/lab.baked.glb ../lab3d/assets/lab.glb
// Needs @gltf-transform/core, /extensions, /functions, meshoptimizer and sharp.
// Leaves out what the site never uses: stand-in pictures it replaces, texture
// coordinates without a texture, and normals on things that only glow.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, simplifyPrimitive, textureCompress, weldPrimitive } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const [source, target] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const model = await io.read(source);
const root = model.getRoot();

// The site hangs its own images here (lab.js); one dark pixel keeps the slot.
const pixel = await sharp({ create: { width: 1, height: 1, channels: 3, background: '#000' } }).png().toBuffer();
for (const image of root.listTextures()) {
  if (/^(photo_\d+|gallery_empty)/.test(image.getName())) image.setImage(pixel).setMimeType('image/png');
}

const glows = (material) => Math.max(...material.getEmissiveFactor()) > 0 && !/^(panel_image|screen_image)/.test(material.getName());
const textured = (material) => material.getBaseColorTexture() || material.getEmissiveTexture();
for (const mesh of root.listMeshes()) {
  for (const part of mesh.listPrimitives()) {
    const material = part.getMaterial();
    if (!textured(material)) part.setAttribute('TEXCOORD_0', null);
    if (glows(material)) for (const name of ['NORMAL', 'TEXCOORD_1', 'COLOR_0']) part.setAttribute(name, null);
    if (/^(shelf_objects|console_vase)/.test(mesh.getName())) {   // small things across the room
      weldPrimitive(part);
      simplifyPrimitive(part, { simplifier: MeshoptSimplifier, ratio: .4, error: .0006 });
    }
  }
}

await model.transform(
  dedup({ propertyTypes: ['Accessor', 'Mesh', 'Texture'] }), prune({ keepAttributes: true, keepLeaves: true, keepSolidTextures: true }),
  textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 86 }),
  meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 12, quantizeColor: 14, quantizeTexcoord: 14 }),
);
await io.write(target, model);
