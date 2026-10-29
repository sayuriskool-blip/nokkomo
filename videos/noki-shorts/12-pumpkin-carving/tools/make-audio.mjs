// Pumpkin carving: builds the carved-face geometry, the pop/land schedule and the ASMR soundtrack in one place,
// so every pop in assets/audio/asmr.wav lands on the exact frame its piece pushes out of the pumpkin.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9, SR = A.SR;

// ------------------------------------------------------------------ the pumpkin face (stage px)
const PK = { cx: 590, cy: 1192, rx: 172, ry: 122 };
const tri = (a, b, c) => [a, b, c];
const pieces = [];
// friendly triangle eyes + a little nose
pieces.push(tri([510, 1170], [574, 1170], [547, 1116]));
pieces.push(tri([606, 1170], [670, 1170], [633, 1116]));
pieces.push(tri([575, 1206], [605, 1206], [590, 1182]));
// the grin: a smile band cut into segments, the thin uncarved bars between them are the teeth
const GX0 = 470, GX1 = 710, GN = 11, GAP = 5;
const gTop = (x) => { const u = (x - 590) / 120; return 1210 + 26 * (1 - u * u); };
const gBot = (x) => { const u = (x - 590) / 120; return 1220 + 72 * (1 - u * u); };
const gw = (GX1 - GX0) / GN;
for (let k = 0; k < GN; k++) {
  const xa = GX0 + k * gw + (k ? GAP / 2 : 0), xb = GX0 + (k + 1) * gw - (k < GN - 1 ? GAP / 2 : 0);
  const pts = [];
  for (let i = 0; i <= 4; i++) { const x = xa + ((xb - xa) * i) / 4; pts.push([x, gTop(x)]); }
  for (let i = 4; i >= 0; i--) { const x = xa + ((xb - xa) * i) / 4; pts.push([x, gBot(x)]); }
  pieces.push(pts);
}
const P = pieces.length;
const cen = pieces.map((pts) => [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length]);

// ------------------------------------------------------------------ pop schedule (accelerating 0.34 s -> 0.12 s)
const T0 = 0.03, TL = 3.3, D0 = 0.34, D1 = 0.12;
const sumFor = (g) => { let s = 0; for (let i = 0; i < P - 1; i++) s += D1 + (D0 - D1) * Math.pow(1 - i / (P - 2), g); return s; };
let lo = 0.05, hi = 8;
for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (sumFor(mid) > TL - T0) lo = mid; else hi = mid; }
const gamma = (lo + hi) / 2;
const pop = [];
let t = T0;
for (let i = 0; i < P; i++) { pop.push(t); if (i < P - 2 + 1) t += D1 + (D0 - D1) * Math.pow(1 - i / (P - 2), gamma); }

// the bowl (right of the pumpkin): each piece flies in and lands; two seeds tumble off it a moment later
const BOWL = { cx: 845, rim: 1262, rx: 82 };
A.seedRand(1029);
const land = [], to = [], seeds = [];
for (let i = 0; i < P; i++) {
  const fly = 0.38 + A.rr(-0.03, 0.03);
  land.push(pop[i] + 0.06 + fly);
  const lx = BOWL.cx + ((i * 37) % 9 - 4) * 10 + A.rr(-5, 5), ly = BOWL.rim + 4 - Math.min(14, i * 1.0);
  to.push([lx, ly, Math.round(A.rr(160, 420)) * (i % 2 ? -1 : 1)]);
  const s = [];
  for (let k = 0; k < 2; k++) s.push([land[i] + 0.035 + k * A.rr(0.03, 0.05), lx + A.rr(-34, 34), ly + A.rr(-2, 4)]);
  seeds.push(s);
}

// ------------------------------------------------------------------ the mint and the wow
const LIFT = 4.45, POP = 4.66, GULP = 5.04, WOW = 5.1, DRY = 3.75, PARCH = 4.15;
const BOTTLE = { x: 625, y: 880, w: 116 };
// nine orange/purple fizz bubbles around Noki pop one by one, rising pentatonic
const SCALE = [67, 69, 72, 74, 76, 79, 81, 84, 86];
const SPOTS = [[138, 1125], [455, 1000], [128, 1010], [505, 912], [140, 895], [428, 858], [190, 790], [548, 808], [330, 762]];
const pops = [];
let pt = 5.36;
SPOTS.forEach(([x, y], k) => { pops.push([pt, x, y, 24 + ((k * 7) % 4) * 3.5]); pt += 0.125 - k * 0.004; });
// the finished pumpkins in the row light up left to right, then the hold
const ROW = [[110, 6.62], [270, 6.82], [990, 7.02]];

// ------------------------------------------------------------------ sound
const tr = A.track(DUR);
const pan = (x) => Math.max(-0.85, Math.min(0.85, ((x - 560) / 520) * 0.85));
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };

// a carved piece pushing out: hollow pumpkin "thok" (300-600 Hz, quick pitch drop) + fleshy snap + bright click
function carvePop({ hollow = 420, click = 2600, snap = 0.5, len = 0.11 } = {}) {
  const n = Math.round(len * SR), out = new Float32Array(n);
  const fl = A.biquad(noise(n), "bp", hollow * 2.1, 2.5);
  const ck = A.tick({ freq: click, ring: 0.004, body: 0.15, bright: 0.9 });
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const s = i / SR;
    ph += (2 * Math.PI * hollow * (1 + 0.35 * Math.exp(-s / 0.008))) / SR;
    out[i] = Math.sin(ph) * Math.exp(-s / 0.024) * Math.min(1, s * 4000) * 1.0
      + Math.sin(ph * 2.03) * Math.exp(-s / 0.01) * 0.25
      + fl[i] * Math.exp(-s / 0.009) * snap * 2.2
      + (i < ck.length ? ck[i] * 0.55 : 0);
  }
  return norm(out);
}
// a soft piece landing on the others in a ceramic bowl
function plop({ freq = 2600 } = {}) {
  const n = Math.round(0.07 * SR), out = new Float32Array(n), tk = A.tick({ freq, ring: 0.009, body: 0.5, bright: 0.25 });
  for (let i = 0; i < n; i++) { const s = i / SR; out[i] = tk[i] * 0.7 + Math.sin(2 * Math.PI * 190 * s) * Math.exp(-s / 0.014) * Math.min(1, s * 3000); }
  return norm(out);
}

for (let i = 0; i < P; i++) {
  const p = i / (P - 1);
  const hollow = (330 + 230 * p) * A.rr(0.94, 1.06);
  A.mix(tr, carvePop({ hollow, click: A.rr(2300, 3300), snap: A.rr(0.35, 0.65) }), pop[i], (0.62 + 0.25 * p) * A.rr(0.92, 1.05), pan(cen[i][0]) * 1.6);
  A.mix(tr, plop({ freq: A.rr(2300, 3100) }), land[i], 0.26 * A.rr(0.85, 1.1), pan(to[i][0]));
  seeds[i].forEach(([ts, sx]) => A.mix(tr, A.tick({ freq: A.rr(3900, 5200), ring: 0.005, body: 0.05, bright: 0.65 }), ts, 0.11 * A.rr(0.7, 1.15), pan(sx)));
}
// the dry tongue: a tiny dry crackle as it comes out
A.mix(tr, A.crunch({ len: 0.14, squeak: 0, low: 0.1, grains: 260 }), DRY + 0.02, 0.12, pan(250));
// Grandma lifts the lemon bottle: mints rattle inside; one pops from the cap, spins over, lands in the beak
A.mix(tr, A.rattle({ n: 6, len: 0.16, freq: 3200 }), LIFT + 0.05, 0.26, pan(680));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), POP, 0.34, pan(680));
A.mix(tr, A.swish({ len: 0.34, freq: 4200 }), POP + 0.02, 0.07, pan(450));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.42, pan(250));
// WOW: the candle lights with a soft glass tink + warm low bloom; fizz crackle swell; bubbles pop up the scale
A.mix(tr, A.tink({ freq: 2350, len: 0.9 }), WOW, 0.34, pan(590));
A.mix(tr, A.pad(0.9, [55, 62], { air: 0.2, attack: 0.05, release: 0.8 }), WOW, 0.08, pan(590));
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW, 0.38, -0.5);
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.32, 0.25);
pops.forEach(([tp, x], k) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[k]) * 0.72, len: 0.055 }), tp, 0.46 + 0.015 * k, pan(x)));
// the row lights up, one tink each, rising
ROW.forEach(([x, tt], k) => A.mix(tr, A.tink({ freq: [2640, 2960, 3520][k], len: 0.7 }), tt, 0.26, pan(x) * 1.15));
// quiet fizz tail + candle crackle under the finished row
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(2.1, { density: 260, hiss: 0.06, env: tail }), 6.9, 0.22, -0.35);
A.mix(tr, A.fizz(2.1, { density: 260, hiss: 0.06, env: tail }), 6.9, 0.22, 0.35);
// very soft spooky-cozy bed (minor), about a tenth of the ASMR level
A.mix(tr, A.pad(DUR, [57, 60, 64, 69], { air: 0.05, attack: 1.4, release: 1.6 }), 0, 0.045, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  pk: PK, pieces, cen, pop, land, to, seeds, bowl: BOWL,
  lift: LIFT, mpop: POP, gulp: GULP, wow: WOW, dry: DRY, parch: PARCH,
  bottle: BOTTLE, pops, row: ROW,
});
console.log(`pieces ${P}, gamma ${gamma.toFixed(2)}, pops ${pop.map((v) => v.toFixed(2)).join(" ")}`);
console.log(`last land ${land[P - 1].toFixed(3)}, bubble pops ${pops.map((p) => p[0].toFixed(2)).join(" ")}`);
