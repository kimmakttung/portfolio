// Where the camera stands. Edit a stop, reload, and the walk follows.
//   angle   degrees around the round table (0 = exhibition screen side,
//           90 = windows, 180 = bookshelf side, -90 = entrance)
//   radius, height   metres from the table's centre and from the floor
//   look    [x, y, z] in three.js axes (y is up, +z is the entrance side)
//   fov     vertical angle on a wide screen
//   phone   what changes on a tall, narrow screen
export const STOPS = [
  { angle: -90, radius: 5.65, height: 2.25, look: [0, 2.05, 0], fov: 62 },        // first view
  { angle: -114, radius: 5.3, height: 2.0, look: [-3.0, 1.9, -.3], fov: 60,
    phone: { angle: -118, radius: 5.0, look: [-5.6, 2.0, .5] } },   // bookshelf
  { angle: -222, radius: 4.7, height: 2.15, look: [2.2, 2.1, -.55], fov: 60,
    phone: { look: [2.2, 2.1, .1] } },   // globe, screen beyond
  { angle: -296, radius: 3.9, height: 2.0, look: [5.6, 2.1, -1.15], fov: 52,
    phone: { look: [5.6, 2.1, -.45], fov: 60 } },      // exhibition screen
  { angle: -405, radius: 3.9, height: 2.0, look: [5.6, 2.1, .9], fov: 58,
    phone: { look: [5.6, 2.1, .55], fov: 60 } },      // exhibition screen, other side
  { angle: -450, radius: 5.5, height: 3.1, look: [0, 1.7, 0], fov: 60 },          // back where we began, higher
];
// Half-way between two stops the camera lifts and leans in over the table.
export const LIFT = { height: 1.15, radius: -.35, fov: -9, look: [0, 1.35, 0], pull: .7 };

const mix = (a, b, t) => a + (b - a) * t;

/** Flat key poses: stop 0, lift, stop 1, lift, ... */
export function poses(phone) {
  const stops = STOPS.map((stop) => (phone ? { ...stop, ...stop.phone } : stop));
  const flat = (s) => ({ angle: s.angle, radius: s.radius, height: s.height, x: s.look[0], y: s.look[1], z: s.look[2], fov: s.fov });
  const out = [];
  stops.forEach((stop, i) => {
    out.push({ ...flat(stop), turn: Math.max(i - 1, 0) });
    const next = stops[i + 1];
    if (!next) return;
    const a = flat(stop), b = flat(next), mid = {};
    for (const key of Object.keys(a)) mid[key] = mix(a[key], b[key], .5);
    mid.height += LIFT.height;
    mid.radius = Math.max(mid.radius + LIFT.radius, 3.9);
    mid.fov += LIFT.fov;
    ['x', 'y', 'z'].forEach((key, n) => { mid[key] = mix(mid[key], LIFT.look[n], LIFT.pull); });
    out.push({ ...mid, turn: mix(Math.max(i - 1, 0), i, .5) });
  });
  return out;
}
