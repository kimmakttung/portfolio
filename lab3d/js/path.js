// Where the camera stands. Edit a stop, reload, and the walk follows.
// In the lab a stop is a point on the orbit around the round table:
//   angle   degrees (0 = exhibition screen side, 90 = windows,
//           180 = bookshelf side, -90 = entrance), radius in metres
// In the gallery hall a stop is a plain place on the floor:
//   at      [x, z]; the hall runs from z = 6.25 to 29.6, x = -3.6 to 3.6
// Both share:
//   height, look [x, y, z] in metres (y is up), fov, phone (overrides), and
//   turn    which of the table's five screens faces the camera
//   via     a pose to pass on the way here, instead of the usual lift
//   travel  screens of scrolling to get here (1), hold: to stay (1.2)
const piece = (side, z, more) => ({             // stand across from a hall picture
  at: [-side * 1.75, z - 1.15], height: 1.8, look: [side * 3.5, 1.95, z], fov: 52, hold: .9,
  phone: { at: [-side * 2.5, z - .9], look: [side * 3.5, 1.95, z], fov: 58 },
  ...more,
});

export const STOPS = [
  { angle: -90, radius: 5.65, height: 2.25, look: [0, 2.05, 0], fov: 62, turn: 0, hold: .5 },   // first view
  { angle: -114, radius: 5.3, height: 2.0, look: [-3.0, 1.9, -.3], fov: 60, turn: 0,
    phone: { angle: -118, radius: 5.0, look: [-5.6, 2.0, .5] } },                   // bookshelf
  { angle: -222, radius: 4.7, height: 2.15, look: [2.2, 2.1, -.55], fov: 60, turn: 1,
    phone: { look: [2.2, 2.1, .1] } },                                              // globe, screen beyond
  { angle: -296, radius: 3.9, height: 2.0, look: [5.6, 2.1, -1.15], fov: 52, turn: 2,
    phone: { look: [5.6, 2.1, -.45], fov: 60 } },                                   // exhibition screen
  { angle: -405, radius: 3.9, height: 2.0, look: [5.6, 2.1, .9], fov: 58, turn: 3,
    phone: { look: [5.6, 2.1, .55], fov: 60 } },                                    // from the other side
  piece(-1, 9.4, { travel: 1.5, via: { at: [.2, 4.9], height: 2.0, look: [0, 1.8, 16], fov: 58 } }),
  piece(1, 13.3), piece(-1, 17.2), piece(1, 21.1), piece(-1, 25.0),
  { at: [0, 22.9], height: 1.85, look: [.55, 2.0, 29.6], fov: 59, phone: { at: [0, 20.6], look: [0, 2.0, 29.6], fov: 60 } },   // end wall
  { at: [0, 9.6], height: 1.9, look: [0, 2.1, 0], fov: 58, turn: 4, hold: .5, travel: 1.6,
    via: { at: [.6, 17.5], height: 2.1, look: [-3.5, 1.9, 15], fov: 60 } },         // the lab through the doorway
];
// Half-way between two orbit stops the camera lifts and leans in over the table.
export const LIFT = { height: 1.15, radius: -.35, fov: -9, look: [0, 1.35, 0], pull: .7 };

const mix = (a, b, t) => a + (b - a) * t;

/** Flat key poses: stop 0, half-way, stop 1, half-way, ... and the scroll timing. */
export function poses(phone) {
  const stops = STOPS.map((stop) => (phone ? { ...stop, ...stop.phone } : stop));
  let angle = 0, spin = 0;
  const flat = (s) => {
    if (!s.at) angle = s.angle;
    // The table turns so that screen `turn` faces the camera's side.
    if (s.turn !== undefined) spin = (s.at ? -450 : s.angle) + 90 - 72 * s.turn;
    const [cx, cz] = s.at || [0, 0], [x, y, z] = s.look;
    return { cx, cz, angle, radius: s.at ? 0 : s.radius, height: s.height, x, y, z, fov: s.fov, spin };
  };
  const steps = [];
  stops.forEach((stop, i) => {
    const b = flat(stop);
    if (i > 0) {
      const a = steps[steps.length - 1], mid = {};
      for (const key of Object.keys(a)) mid[key] = mix(a[key], b[key], .5);
      if (stop.via) Object.assign(mid, { ...flat({ ...stop.via, turn: undefined }), spin: mid.spin });
      else if (stop.at) {                       // walking the hall: glance ahead, then turn
        mid.height += .12;
        Object.assign(mid, { x: 0, z: mid.cz + 5, fov: mid.fov + 5 });
      } else {
        mid.height += LIFT.height;
        mid.radius = Math.max(mid.radius + LIFT.radius, 3.9);
        mid.fov += LIFT.fov;
        ['x', 'y', 'z'].forEach((key, n) => { mid[key] = mix(mid[key], LIFT.look[n], LIFT.pull); });
      }
      steps.push(mid);
    }
    steps.push(b);
  });
  const timing = stops.map((stop, i) => ({ hold: stop.hold ?? 1.2, travel: i ? stop.travel ?? 1 : 0 }));
  return { steps, timing };
}
