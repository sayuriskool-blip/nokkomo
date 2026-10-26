// Mint dominoes: builds the domino chain geometry, the tick schedule and the ASMR soundtrack in one place,
// so every tick in assets/audio/asmr.wav lands on the exact frame its mint hits the next one.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9;
const K = 0.62;          // desk foreshortening: screen y = desk Y * K (the desk is seen from a high 3/4 angle)
const SP = 54;           // distance between mint bases along the chain (desk units = screen px horizontally)
const ML = 62, MW = 44;  // standing mint size at the wide shot (px)
const PRE = 6;           // mints already lying flat at frame 0 (the chain is already toppling; the wave starts on a sideways run)
const deg = Math.PI / 180;

// ------------------------------------------------------------------ chain path
// Built backwards with a turtle in desk space (circles stay circles), starting at the last mint beside the bottle.
// Forward it reads: a spiral unwinding outward (hook) -> front lane -> up around the right textbook ->
// lane A in front of Noki -> hairpin -> lane B -> the lemon bottle.
const END = [590, 950]; // screen position of the last mint's base
let X = END[0], Y = END[1] / K, H = 180; // backward heading (deg), 0 = right, 90 = toward the camera
const path = [[X, Y, H]];
const STEP = 0.5;
function fwd(L) {
  const n = Math.ceil(L / STEP);
  for (let i = 0; i < n; i++) { X += Math.cos(H * deg) * (L / n); Y += Math.sin(H * deg) * (L / n); path.push([X, Y, H]); }
}
function arc(R0, R1, turn) { // turn by `turn` degrees while the radius goes R0 -> R1
  const len = Math.abs(turn * deg) * (R0 + R1) / 2, n = Math.ceil(len / STEP);
  for (let i = 0; i < n; i++) {
    const R = R0 + (R1 - R0) * ((i + 0.5) / n), dH = turn / n, ds = Math.abs(dH * deg) * R;
    H += dH / 2; X += Math.cos(H * deg) * ds; Y += Math.sin(H * deg) * ds; H += dH / 2;
    path.push([X, Y, H]);
  }
}
fwd(190);              // lane B (backwards: heading left)
arc(92.5, 92.5, -180); // hairpin
fwd(380);              // lane A, in front of Noki
arc(110, 110, 90);     // corner down the right side
fwd(385);              // up the right side, around the right textbook
arc(110, 110, 90);     // corner into the front lane
fwd(400);              // front lane
arc(185, 80, 395);     // the spiral, winding in to where the chain starts (ring gap ~ one standing mint)

// sample a mint every SP along the path, starting exactly at the last mint
const samples = [];
let acc = 0;
samples.push(path[0]);
for (let i = 1; i < path.length; i++) {
  acc += Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]);
  if (acc >= SP) { samples.push(path[i]); acc -= SP; }
}
samples.reverse(); // forward order: m0 = innermost spiral mint ... m[N-1] = beside the bottle
const N = samples.length;

// each mint: base point (screen) and the transform it ends in when lying flat along the chain (falling toward the next mint)
const mints = samples.map(([x, y, hb]) => {
  const a = (hb + 180) * deg;                               // forward desk heading
  const q = Math.hypot(Math.cos(a), K * Math.sin(a));       // projected length factor of a lying mint
  const phi = Math.atan2(K * Math.sin(a), Math.cos(a)) / deg; // screen direction the top falls toward
  let r = phi + 90;
  r = ((r + 180) % 360 + 360) % 360 - 180;
  let sy = q;
  const sx = K / q;
  if (Math.abs(r) > 135) { r -= 180 * Math.sign(r); sy = -sy; } // falling toward the camera: tip over forward instead of swinging round
  return [x, y * K, r, sx, sy];
});

// ------------------------------------------------------------------ tick schedule
// hit[j] = mint j strikes mint j+1 (a "tk"); the next mint starts falling at that instant.
// Intervals shrink from ~0.16 s to 0.05 s (accelerating chain); the last mint reaches the bottle at TOCK.
const T0 = 0.03, TL = 4.48, TOCK = 4.6, D0 = 0.16, D1 = 0.05;
const M = N - 1 - PRE; // contacts mint->mint, j = PRE .. N-2
const sumFor = (g) => { let s = 0; for (let i = 0; i < M - 1; i++) s += D1 + (D0 - D1) * Math.pow(1 - i / (M - 2), g); return s; };
let lo = 0.1, hi = 8;
for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (sumFor(mid) > TL - T0) lo = mid; else hi = mid; }
const gamma = (lo + hi) / 2;
const hit = new Array(N).fill(null);
let t = T0;
for (let j = PRE; j <= N - 2; j++) {
  hit[j] = t;
  const i = j - PRE;
  if (j < N - 2) t += D1 + (D0 - D1) * Math.pow(1 - i / (M - 2), gamma);
}
hit[N - 1] = TOCK;
// land[j] = mint j finishes lying flat (a soft settle click)
const land = new Array(N).fill(null);
for (let j = PRE; j <= N - 2; j++) {
  const prev = j > PRE ? hit[j] - hit[j - 1] : D0;
  land[j] = hit[j] + Math.min(0.2, Math.max(0.07, 1.5 * prev));
}
land[N - 1] = TOCK;

// ------------------------------------------------------------------ bottle + payoff events
const BW = 90, BH = BW * 1.752;
const last = mints[N - 1];
const bottle = { x: last[0] + 59 - 0.14 * BW, y: last[1] + 12 - 0.99 * BH, w: BW };
const POP = 4.66, BACK = 4.86, GULP = 5.04, WOW = 5.1;
// ten fizz bubbles around Noki's head pop one by one, low to high, alternating sides (a rising pentatonic run)
const SCALE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91];
const pops = [];
let pt = 5.34;
for (let k = 0; k < 10; k++) {
  const side = k % 2 ? 1 : -1;
  const x = 540 + side * (232 + 22 * ((k * 5) % 3)), y = 948 - k * 46, rad = 24 + ((k * 7) % 4) * 4;
  pops.push([pt, x, y, rad]);
  pt += 0.12 - k * 0.0035;
}

// ------------------------------------------------------------------ sound
A.seedRand(919);
const tr = A.track(DUR);
const pan = (x) => Math.max(-0.85, Math.min(0.85, ((x - 540) / 540) * 0.85));
for (let j = PRE; j <= N - 2; j++) {
  const p = (j - PRE) / (M - 1);
  const f = (2800 + 1400 * p) * A.rr(0.96, 1.04);
  const x = (mints[j][0] + mints[j + 1][0]) / 2;
  A.mix(tr, A.tick({ freq: f, ring: A.rr(0.013, 0.018), body: A.rr(0.28, 0.4), bright: A.rr(0.5, 0.7) }), hit[j], (0.52 + 0.26 * p) * A.rr(0.9, 1.05), pan(x));
  // the soft settle as it lies down flat (quiet second layer)
  A.mix(tr, A.tick({ freq: f * A.rr(0.58, 0.66), ring: 0.007, body: 0.55, bright: 0.25 }), land[j], 0.13 * A.rr(0.85, 1.1), pan(mints[j][0]));
}
// the last mint taps the bottle: lower "tock", mints rattle inside as it rocks, then it settles back
const bx = bottle.x + BW / 2;
A.mix(tr, A.tick({ freq: 1650, ring: 0.03, body: 0.9, bright: 0.35 }), TOCK, 0.9, pan(bx - 30));
A.mix(tr, A.rattle({ n: 6, len: 0.16, freq: 3300 }), TOCK + 0.025, 0.28, pan(bx));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), POP, 0.32, pan(bx));               // one mint pops out of the cap
A.mix(tr, A.swish({ len: 0.34, freq: 4200 }), POP + 0.02, 0.07, pan(620));                                // it spins through the air
A.mix(tr, A.tick({ freq: 1350, ring: 0.02, body: 1.0, bright: 0.2 }), BACK, 0.45, pan(bx));                // bottle rocks back down
A.mix(tr, A.rattle({ n: 3, len: 0.07, freq: 3000 }), BACK + 0.01, 0.16, pan(bx));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.42, 0);                      // into the beak
// WOW: soda fizz crackle swell (two decorrelated layers for width) + bubbles popping in a rising scale
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW, 0.4, -0.45);
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.4, 0.45);
pops.forEach(([tp, x], k) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[k]) * 0.72, len: 0.055 }), tp, 0.5 + 0.015 * k, pan(x)));
// quiet fizz tail under the finished pattern
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(2.1, { density: 280, hiss: 0.07, env: tail }), 6.9, 0.26, -0.3);
A.mix(tr, A.fizz(2.1, { density: 280, hiss: 0.07, env: tail }), 6.9, 0.26, 0.3);
// very soft night-time bed (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR, [57, 64, 69, 72], { air: 0.06, attack: 1.4, release: 1.6 }), 0, 0.05, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  k: K, ml: ML, mw: MW, pre: PRE, n: N,
  mints, hit, land,
  tock: TOCK, pop: POP, back: BACK, gulp: GULP, wow: WOW,
  bottle, pops,
});
console.log(`mints ${N}, ticks ${M} (+ tock), gamma ${gamma.toFixed(2)}, first ${hit[PRE]}, last tick ${hit[N - 2].toFixed(3)}`);
const at = (tt) => { let j = PRE; while (j < N - 2 && hit[j] < tt) j++; return `${tt}s -> mint ${j} at (${mints[j][0].toFixed(0)}, ${mints[j][1].toFixed(0)})`; };
[0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 3.6, 4.0, 4.4].forEach((tt) => console.log(at(tt)));
console.log("spiral start", mints[0].slice(0, 2).map((v) => v.toFixed(0)).join(","), "bottle", JSON.stringify(bottle));
