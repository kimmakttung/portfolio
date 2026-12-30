// Where the camera stands and how it flies between. Edit a stop, reload, and the walk follows.
// In the lab a stop is a point on the orbit around the round table:
//   angle   degrees (0 = exhibition screen side, 90 = windows,
//           180 = bookshelf side, -90 = entrance), radius in metres
// In the gallery hall a stop is a plain place:
//   at      [x, z]; the hall runs from z = 6.25 to 56, x = -12 to 12, 10 m high
// Both share:
//   height, look [x, y, z] in metres (y is up), fov, phone (overrides), and
//   roll    degrees the camera banks, like a plane in a turn
//   turn    which of the table's five screens faces the camera
//   via     poses to fly through on the way here, instead of the usual lift
//   travel  screens of scrolling to get here (1), hold: to stay (1.2)
//   drift   [x, z, height] metres the camera glides while its panel is read

// The big pictures: x, height, z and the way they face. Same numbers as PICTURES
// in 3d/blender/gallery_hall.py; change both together.
export const PICTURES = [
  [-5.5, 3.0, 15.0, [.55, -.83]], [6.2, 4.6, 21.0, [-.60, -.80]], [-5.8, 2.7, 27.5, [.75, -.66]],
  [5.6, 5.4, 33.0, [-.45, -.89]], [-4.2, 3.4, 39.0, [.35, -.94]],
  [7.2, 4.6, 38.5, [-.85, -.53]],                 // 6 and 7 are not in the Blender file:
  [8.8, 4.6, 27.4, [-.98, -.20]],                 // js/lab.js hangs copies of picture 2
];
const RINGS = [{ at: [-1.2, 18.8], height: 4.2 }, { at: [-1.0, 30.0], height: 4.6 }];   // hoops of light to fly through

/** Stand in front of picture n, `swing` degrees off its axis. */
const piece = (n, { swing = 0, height, ...more }) => {
  const [x, y, z, [nx, nz]] = PICTURES[n - 1];
  const place = (far) => {
    const a = Math.atan2(nz, nx) + swing * Math.PI / 180;
    return [x + Math.cos(a) * far, z + Math.sin(a) * far];
  };
  return {
    at: place(7.2), height, look: [x - nz * .7, y, z + nx * .7], fov: 52, hold: 1, travel: 1.5,
    drift: [-nz * .5 - nx * .2, nx * .5 - nz * .2, .05],
    phone: { at: place(8), look: [x, y, z], fov: 66, drift: [-nx * .06, -nz * .06, 0] },
    ...more,
  };
};

export const STOPS = [
  { angle: -90, radius: 5.65, height: 2.25, look: [0, 2.05, 0], fov: 62, turn: 0, hold: .5 },   // first view
  { angle: -114, radius: 5.3, height: 2.0, look: [-3.0, 1.9, -.3], fov: 60, turn: 0,
    phone: { angle: -118, radius: 5.0, look: [-5.6, 2.0, .5] } },                   // bookshelf
  { angle: -222, radius: 4.7, height: 2.15, look: [2.2, 2.1, -.55], fov: 60, turn: 1, travel: 1.2,
    phone: { look: [2.2, 2.1, .1] } },                                              // globe, screen beyond
  { angle: -296, radius: 3.9, height: 2.0, look: [5.6, 2.1, -1.15], fov: 52, turn: 2,
    phone: { look: [5.6, 2.1, -.45], fov: 60 } },                                   // exhibition screen
  { angle: -405, radius: 3.9, height: 2.0, look: [5.6, 2.1, .9], fov: 58, turn: 3, travel: 1.2,
    phone: { look: [5.6, 2.1, .55], fov: 60 } },                                    // from the other side
  piece(1, { swing: 10, height: 2.1, travel: 2.2, via: [                            // out of the door and up
    { at: [.3, 4.9], height: 1.7, look: [0, 2.4, 16], fov: 62 },
    { at: [1.4, 7.4], height: 4.6, look: [0, 3.4, 30], fov: 74, roll: -5 },
    { at: [3.2, 8.4], height: 6.6, look: [-1.5, 2.4, 24], fov: 68, roll: -9 }] }),
  piece(2, { swing: -12, height: 2.4, via: [                                        // skim the floor to the other side
    { at: [-1.2, 11.6], height: .8, look: [2.5, 3.4, 22], fov: 72, roll: 9 }] }),
  piece(7, { swing: -4, height: 2.6, via: [                                          // through the first ring
    { ...RINGS[0], look: [-1.2, 3.4, 30], fov: 76, roll: -10 }] }),
  piece(3, { swing: 14, height: 3.4, via: [                                         // over the hall to the left side
    { at: [1.4, 23.4], height: 5.6, look: [.6, 2.8, 34], fov: 72, roll: -8 }] }),
  piece(4, { swing: -8, height: 3.0, via: [                                         // up under the ceiling
    { at: [-1.6, 23.0], height: 7.9, look: [2.4, 1.6, 36], fov: 70, roll: 9 }] }),
  piece(5, { swing: 12, height: 2.0, via: [                                         // through the second ring
    { ...RINGS[1], look: [-1.4, 3.2, 42], fov: 76, roll: -11 }] }),
  piece(6, { swing: -10, height: 2.6, via: [                                        // low across the hall
    { at: [-.6, 32.6], height: 1.2, look: [3.5, 3.8, 41], fov: 70, roll: 8 }] }),
  { at: [1, 38.2], height: 2.3, look: [2.4, 2.85, 50.5], fov: 61, travel: 1.5, drift: [.5, .2, .05],
    phone: { at: [1, 38.6], look: [1, 2.85, 50.5], fov: 66, drift: [0, .06, 0] }, via: [
      { at: [1.6, 35.6], height: .9, look: [1.5, 4.2, 52], fov: 74, roll: 8 }] },   // the arc before the city
  { at: [0, 10.8], height: 2.1, look: [0, 2.1, 0], fov: 56, turn: 4, hold: .5, travel: 3, via: [  // back over everything
    { at: [2.6, 43.4], height: 5.2, look: [9.5, 4.0, 36], fov: 70, roll: 10 },
    { at: [.8, 39.5], height: 7.9, look: [.5, 2.2, 18], fov: 72, roll: 4 },
    { at: [-.4, 25.0], height: 8.0, look: [0, 1.8, 4], fov: 68, roll: -4 }] },      // the lab through the doorway
];
// Half-way between two orbit stops the camera lifts, banks and leans in over the table.
export const LIFT = { height: 1.5, radius: -.35, fov: -8, look: [0, 1.35, 0], pull: .7, roll: 5 };

const mix = (a, b, t) => a + (b - a) * t;
const FRAMES = 24;                              // straight pieces that make one flight

/** A smooth curve through `knots`, slow at both ends, cut into FRAMES poses. */
function flight(knots) {
  const reach = (p) => {                        // where the camera really is
    const a = p.angle * Math.PI / 180;
    return [p.cx + Math.cos(a) * p.radius, p.height, p.cz - Math.sin(a) * p.radius];
  };
  const at = [0];
  for (let i = 1; i < knots.length; i++) {
    const a = reach(knots[i - 1]), b = reach(knots[i]);
    at.push(at[i - 1] + Math.max(Math.sqrt(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])), .5));
  }
  const slope = (key, i) => {
    const lo = Math.max(i - 1, 0), hi = Math.min(i + 1, knots.length - 1);
    return (knots[hi][key] - knots[lo][key]) / (at[hi] - at[lo]);
  };
  const poses = [];
  for (let f = 1; f <= FRAMES; f++) {
    const s = (1 - Math.cos(Math.PI * f / FRAMES)) / 2 * at.at(-1);
    let i = 0;
    while (i < knots.length - 2 && s > at[i + 1]) i++;
    const span = at[i + 1] - at[i], t = (s - at[i]) / span, t2 = t * t, t3 = t2 * t, pose = {};
    for (const key of Object.keys(knots[0])) {
      pose[key] = (2 * t3 - 3 * t2 + 1) * knots[i][key] + (t3 - 2 * t2 + t) * span * slope(key, i)
        + (3 * t2 - 2 * t3) * knots[i + 1][key] + (t3 - t2) * span * slope(key, i + 1);
    }
    pose.radius = Math.max(pose.radius, 0);
    poses.push(pose);
  }
  return poses;
}

/**
 * steps   stop 0, half-way, stop 1, half-way, ... (for still views and panel places)
 * timing  hold and travel of each stop, in screens of scrolling
 * track   the whole walk as straight pieces: { pose, duration }
 * `low` is for windows under 480 px high.
 */
export function poses(phone, low) {
  const stops = STOPS.map((stop) => (phone ? { ...stop, ...stop.phone } : stop));
  const timing = stops.map((stop, i) => ({ hold: stop.hold ?? 1.2, travel: i ? stop.travel ?? 1 : 0 }));
  let angle = 0, spin = 0;
  const flat = (s) => {
    if (!s.at) angle = s.angle;
    // The table turns so that screen `turn` faces the camera's side.
    if (s.turn !== undefined) spin = (s.at ? -450 : s.angle) + 90 - 72 * s.turn;
    const [cx, cz] = s.at || [0, 0], [x, y, z] = s.look;
    return { cx, cz, angle, radius: s.at ? 0 : s.radius, height: s.height, x, y, z, fov: s.fov,
      roll: (s.roll || 0) * (phone ? .6 : 1), spin };
  };
  const steps = [], track = [];
  let from = null;
  stops.forEach((stop, i) => {
    const to = flat(stop), { hold, travel } = timing[i];
    if (from) {
      let through;
      if (stop.via) {
        through = stop.via.map((via, n) => ({ ...flat(via), spin: mix(from.spin, to.spin, (n + 1) / (stop.via.length + 1)) }));
      } else {
        const mid = {};
        for (const key of Object.keys(to)) mid[key] = mix(from[key], to[key], .5);
        mid.height += LIFT.height;
        mid.radius = Math.max(mid.radius + LIFT.radius, 3.9);
        mid.fov += LIFT.fov;
        mid.roll = LIFT.roll * (i % 2 ? 1 : -1) * (phone ? .6 : 1);
        ['x', 'y', 'z'].forEach((key, n) => { mid[key] = mix(mid[key], LIFT.look[n], LIFT.pull); });
        through = [mid];
      }
      const path = flight([from, ...through, to]);
      steps.push(path[FRAMES / 2 - 1]);
      path.forEach((pose) => track.push({ pose, duration: travel / FRAMES }));
    }
    steps.push(to);
    // While a panel is being read the camera keeps drifting a little.
    from = { ...to };
    const much = low ? .1 : 1;                  // on a phone held sideways the panel has no room to slide
    if (stop.drift) { from.cx += stop.drift[0] * much; from.cz += stop.drift[1] * much; from.height += stop.drift[2] * much; }
    else if (i > 0 && !stop.at) { from.angle -= 1.5 * much; from.spin -= 1.5 * much; }
    track.push({ pose: from, duration: hold });
  });
  return { steps, timing, track };
}
