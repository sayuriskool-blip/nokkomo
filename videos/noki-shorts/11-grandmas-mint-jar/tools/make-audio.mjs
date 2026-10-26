// Grandma's mint jar: ASMR soundtrack + shared timing.
// Every sound is placed here; the same times go to assets/timing.js (window.T) so index.html animates each hit
// on exactly the frame it is heard.   Run from the project folder:  node tools/make-audio.mjs
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9.0;
A.seedRand(1107);
const tr = A.track(DUR);
const T = {};

// ---------------------------------------------------------------- the pour (0 – 2.6 s)
// 15 rows of mints, hex packed: even rows 5 mints, odd rows 6 (the top row, r 14, has 5 so it has a centre "keystone").
// Rows 0–13 fill boustrophedon (left→right, then right→left) so the landing point sweeps across the jar and the
// stereo image sweeps with it. The top row fills outside-in so the very last mint lands dead centre, level with the brim.
const ROWS = 15, PX = 31;
const order = [];
for (let r = 0; r < ROWS; r++) {
  const n = r % 2 === 0 ? 5 : 6;
  let cols = [...Array(n).keys()];
  if (r === ROWS - 1) cols = [0, 4, 1, 3, 2];
  else if (r % 2 === 1) cols.reverse();
  cols.forEach((c) => order.push([r, c, n]));
}
const N = order.length; // 82
T.keystone = 2.6;
T.scoopTap = 2.4; // the scoop gives one little tap and the last mint drops alone
// the stream accelerates: gaps shrink from ~56 ms to ~25 ms
T.land = order.map(([r, c], i) => {
  const t = i === N - 1 ? T.keystone : 0.05 + 2.33 * Math.pow(i / (N - 2), 0.85);
  return [t, r, c];
});

// the "filling up" resonance: pitch rises as the jar fills (rate 0 = only the resonant swish; every tick below is a visible landing)
T.pour = [0, 2.42];
A.mix(tr, A.pour(2.42, { rate: 0, f0: 520, f1: 2350 }), 0, 0.26, -0.05);

T.land.forEach(([t, r, c], i) => {
  const n = r % 2 === 0 ? 5 : 6, x = (c - (n - 1) / 2) * PX, pan = (x / 80) * 0.65;
  if (i === N - 1) return; // keystone handled below
  const k = r / (ROWS - 1);
  if (r === 0) {
    // first row lands on the glass floor: glassy tink + tick
    A.mix(tr, A.tink({ freq: A.rr(2500, 3300), len: 0.4 }), t, A.rr(0.22, 0.3), pan);
    A.mix(tr, A.tick({ freq: A.rr(2900, 3400), ring: 0.014, body: 0.45 }), t, A.rr(0.42, 0.5), pan);
  } else {
    A.mix(tr, A.tick({ freq: (2500 + 1700 * k) * A.rr(0.94, 1.06), ring: A.rr(0.011, 0.018), body: 0.32 * (1 - k) + 0.08, bright: A.rr(0.5, 0.75) }),
      t, A.rr(0.34, 0.5), pan);
    if (r <= 2 && A.rnd() < 0.45) A.mix(tr, A.tink({ freq: A.rr(2300, 3100), len: 0.25 }), t, A.rr(0.06, 0.12), pan);
  }
});

// mints sliding out of the ceramic scoop: the heap in the scoop shrinks one mint at a time
T.heap = Array.from({ length: 10 }, (_, k) => 0.12 + k * 0.22);
T.heap.forEach((t) => A.mix(tr, A.rattle({ n: 4, len: 0.12, freq: 2200 }), t, A.rr(0.1, 0.14), -0.55));

// tap of the scoop, then the keystone mint: crisp tick + a tiny chime
A.mix(tr, A.tick({ freq: 1500, ring: 0.01, body: 0.6, bright: 0.25 }), T.scoopTap, 0.32, -0.4);
A.mix(tr, A.tick({ freq: 4300, ring: 0.022, body: 0.2, bright: 0.7 }), T.keystone, 0.66, 0);
T.chime = T.keystone + 0.01;
A.mix(tr, A.chime(91, { len: 1.1 }), T.chime, 0.26, 0);
A.mix(tr, A.chime(96, { len: 0.7 }), T.chime + 0.07, 0.1, 0.15);

// ---------------------------------------------------------------- the lid (2.64 – 3.37)
T.scoopOut = 2.64;
A.mix(tr, A.swish({ len: 0.28, freq: 1900 }), T.scoopOut, 0.1, -0.6);
T.lidIn = 2.72;
T.lidTouch = 2.88; // lid meets the glass rim
A.mix(tr, A.tink({ freq: 1750, len: 0.3 }), T.lidTouch, 0.2, 0);
A.mix(tr, A.tick({ freq: 2100, ring: 0.008, body: 0.5, bright: 0.3 }), T.lidTouch, 0.3, 0);
// twist: 6 ratchet clicks over 0.42 s, then the seat-down thunk (asmr.lid's own spacing)
T.lidStart = 2.95;
T.clicks = Array.from({ length: 6 }, (_, k) => T.lidStart + (k / 6) * 0.42);
T.thunk = T.lidStart + 0.42;
A.mix(tr, A.lid({ clicks: 6, len: 0.42 }), T.lidStart, 0.95, 0);

// ---------------------------------------------------------------- Grandpa wakes (3.39 – 4.58)
T.pull = [3.39, 3.63]; // camera pulls back to the room
T.wake = 3.8;
A.mix(tr, A.swish({ len: 0.26, freq: 1500 }), T.wake, 0.2, 0.6); // armchair cushion rustle as he jolts awake
T.push = [3.88, 4.16]; // push in on his dry-mouth face
T.puffs = [4.1, 4.27]; // dry little dust puffs from his beak
T.puffs.forEach((t, k) => A.mix(tr, A.crunch({ len: 0.11, squeak: 0, low: 0.08, grains: 260 }), t, 0.2 - k * 0.03, 0.35));
T.pullOut = [4.38, 4.58];

// ---------------------------------------------------------------- the flick (4.44 – 5.03)
T.lean = 4.44;
A.mix(tr, A.tick({ freq: 3700, ring: 0.008, body: 0.15, bright: 0.5 }), T.lean + 0.04, 0.2, -0.55); // mint set on the doily
T.flick = 4.6;
A.mix(tr, A.tick({ freq: 3100, ring: 0.01, body: 0.25, bright: 0.95 }), T.flick, 0.5, -0.55);
A.mix(tr, A.swish({ len: 0.36, freq: 3200 }), T.flick + 0.03, 0.07, 0);
T.catch = 5.03;
A.mix(tr, A.tick({ freq: 2500, ring: 0.02, body: 0.6, bright: 0.6 }), T.catch, 0.8, 0.6);

// ---------------------------------------------------------------- the wow (5.1): fizz + bubbles popping up a pentatonic scale
T.wow = 5.1;
A.mix(tr, A.fizz(2.5, { density: 700, hiss: 0.12, env: (p) => Math.min(1, p * 12) * (1 - 0.72 * p) }), T.wow, 0.62, 0.45);
const notes = [72, 74, 76, 79, 81, 84, 86, 88, 91];
T.plips = [5.28, 5.44, 5.59, 5.73, 5.86, 5.98, 6.09, 6.19, 6.32];
T.plips.forEach((t, i) => A.mix(tr, A.plip({ freq: A.NOTE(notes[i]) * A.rr(0.79, 0.81), len: 0.05 + i * 0.002 }), t, 0.5 + i * 0.03, 0.35 + (i % 2 ? 0.12 : -0.12)));
// quiet fizz tail under the payoff
T.tail = 5.6;
A.mix(tr, A.fizz(3.4, { density: 190, hiss: 0.06, env: (p) => Math.min(1, p * 5) * Math.pow(1 - p, 1.4) }), T.tail, 0.2, 0.25);

// ---------------------------------------------------------------- payoff hold (7.3 – 9)
T.camFinal = [6.9, 7.35];
T.glint = 7.5;
A.mix(tr, A.tink({ freq: 3300, len: 0.7 }), T.glint, 0.12, -0.1);
A.mix(tr, A.chime(84, { len: 1.3 }), T.glint, 0.07, -0.1);

// very quiet room bed once we see the living room (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR - 3.3, [48, 55, 64, 67], { air: 0.08, attack: 1.0, release: 1.1 }), 3.3, 0.05, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), T);
console.log(`asmr.wav ${DUR}s stereo; ${N} mint landings ${T.land[0][0]}–${T.land[N - 2][0].toFixed(3)} s, keystone ${T.keystone}, thunk ${T.thunk.toFixed(2)}, plips ${T.plips.length}`);
