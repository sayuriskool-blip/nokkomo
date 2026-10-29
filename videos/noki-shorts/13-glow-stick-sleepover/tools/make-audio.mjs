// Glow stick sleepover: builds the glow-stick ring geometry, every crack / shake / glow / link time and the ASMR
// soundtrack in one place, so each snap in assets/audio/asmr.wav lands on the frame its stick cracks.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9;
const deg = Math.PI / 180;

// ------------------------------------------------------------------ ring geometry (on the rug, seen in perspective)
// 12 vertices on an ellipse; vertex 0 = front centre, vertex 6 = back centre. Chord j joins vertex j and j+1.
// Chords 0-5 run up the LEFT side (front -> back), chords 6-11 come down the RIGHT side (back -> front).
const C = [540, 1335], RX = 445, RY = 158;
const V = Array.from({ length: 12 }, (_, i) => { const p = (90 + 30 * i) * deg; return [C[0] + RX * Math.cos(p), C[1] + RY * Math.sin(p)]; });
const chords = Array.from({ length: 12 }, (_, j) => {
  const a = V[j], b = V[(j + 1) % 12];
  return { x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, len: Math.hypot(b[0] - a[0], b[1] - a[1]), ang: Math.atan2(b[1] - a[1], b[0] - a[0]) / deg };
});
// crack order: front pair first (right, then left), then alternating right/left round to the back; chord 5 closes the ring
const ORDER = [11, 0, 10, 1, 9, 2, 8, 3, 7, 4, 6, 5];
const COLS = ["purple", "orange", "green"];

// ------------------------------------------------------------------ schedule
// crack k at c[k]; intervals tighten from 0.40 s to 0.19 s; each stick drops into its slot (land) 0.3 s after its crack
const T0 = 0.03, TL = 3.08, D0 = 0.40, D1 = 0.19, NS = ORDER.length;
const sumFor = (g) => { let s = 0; for (let i = 0; i < NS - 1; i++) s += D1 + (D0 - D1) * Math.pow(1 - i / (NS - 2), g); return s; };
let lo = 0.1, hi = 8;
for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (sumFor(mid) > TL - T0) lo = mid; else hi = mid; }
const gamma = (lo + hi) / 2;
const crack = [];
let t = T0;
for (let i = 0; i < NS; i++) { crack.push(t); if (i < NS - 1) t += D1 + (D0 - D1) * Math.pow(1 - i / (NS - 2), gamma); }
const LAND = 0.3;
const land = crack.map((c) => c + LAND);
// shake hits (the stick jiggles to mix the glow): 3 hits while the tempo is slow, 2 once it is fast
const shakes = crack.map((c, k) => (k === 0 || crack[k] - crack[k - 1] > 0.27 ? [c + 0.07, c + 0.115, c + 0.16] : [c + 0.07, c + 0.125]));
// vertex v links when both chords that meet there have landed
const landOf = {};
ORDER.forEach((j, k) => { landOf[j] = land[k]; });
const link = V.map((_, v) => { const a = landOf[(v + 11) % 12], b = landOf[v]; return Math.max(a, b); });
const CLOSE = land[NS - 1]; // the 12th stick clicks in at both ends: ring complete

// ------------------------------------------------------------------ the dry-mouth beat, bottle, mints, wow
const NDRY = 3.62, GDRY = 4.1;
const BIN = 4.56, SHAKE = [4.62, 4.68], MGO = [4.7, 4.82], MDUR = [0.22, 0.2];
const MLAND = MGO.map((g, i) => g + MDUR[i]);
const WOW = 5.1;
// ten glowing bubbles: float up from both beaks and pop one by one on a rising pentatonic run (alternating sides)
const SCALE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91];
const BUB = ["purple", "orange", "green"];
const pops = [];
let pt = 5.34;
for (let k = 0; k < 10; k++) {
  // they rise up the gap between Grandpa (left) and Noki (right), zigzagging left/right as they climb
  const side = k % 2 ? 1 : -1;
  const x = side < 0 ? 488 - ((k * 5) % 3) * 6 : 594 + ((k * 7) % 3) * 6;
  const y = 1262 - k * 50;
  const r = 24 + ((k * 7) % 4) * 4;
  pops.push([pt, x, y, r, BUB[k % 3]]);
  pt += 0.125 - k * 0.004;
}
// payoff: a white glint runs once around the finished ring (vertex by vertex), each with a faint tick
const GLINT0 = 7.45, GLSTEP = 0.09;
const glint = V.map((_, i) => GLINT0 + i * GLSTEP);

// ------------------------------------------------------------------ sound
A.seedRand(1313);
const tr = A.track(DUR);
const pan = (x) => Math.max(-0.85, Math.min(0.85, ((x - 540) / 540) * 0.9));
const hp = (x, f) => A.biquad(x, "hp", f, 0.7);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// soft liquid swish of the glow fluid sloshing (band-passed noise with a little wobble)
const slosh = (len, f) => {
  const n = Math.round(len * A.SR), w = Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
  const b = A.biquad(w, "bp", (i) => f * (1 + 0.35 * Math.sin((i / n) * Math.PI * 3)), 3);
  for (let i = 0; i < n; i++) b[i] *= Math.sin((Math.PI * i) / n) ** 2;
  return norm(b);
};
// rising airy shimmer as the colour floods the stick
const shimmer = (len, f0, f1) => {
  const n = Math.round(len * A.SR), w = Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
  const b = A.biquad(w, "bp", (i) => f0 * Math.pow(f1 / f0, i / n), 9);
  for (let i = 0; i < n; i++) { const p = i / n; b[i] *= Math.min(1, p * 6) * Math.pow(1 - p, 1.5); }
  return norm(b);
};
const GLOWNOTE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]; // A minor pentatonic, one step up per stick

ORDER.forEach((j, k) => {
  const ch = chords[j], p = pan(ch.x), c = crack[k], prog = k / (NS - 1);
  // CRACK: a crisp plastic snap = a tight cluster of bright ticks + a very short high-grain crunch, then the inner glass vial "tink"
  for (let h = 0; h < 4; h++) {
    A.mix(tr, A.tick({ freq: A.rr(3200, 5600), ring: A.rr(0.004, 0.007), body: A.rr(0.05, 0.15), bright: A.rr(0.8, 1) }), c + h * A.rr(0.0018, 0.0035), (h ? 0.45 : 0.75) * A.rr(0.9, 1.05), p);
  }
  A.mix(tr, hp(A.crunch({ len: A.rr(0.028, 0.04), squeak: 0, low: 0.04, grains: 1500 }), 2600), c + 0.002, 0.5 * A.rr(0.9, 1.1), p);
  A.mix(tr, A.tink({ freq: A.rr(4300, 5300), len: 0.13 }), c + A.rr(0.008, 0.014), 0.13 * A.rr(0.85, 1.1), p);
  // SHAKE: soft plastic rattle hits with a faint liquid swish
  shakes[k].forEach((s, i) => {
    A.mix(tr, A.rattle({ n: 3, len: 0.022, freq: A.rr(2100, 2700) }), s, 0.17 * A.rr(0.85, 1.1), p + (i % 2 ? 0.08 : -0.08));
    A.mix(tr, slosh(0.07, A.rr(900, 1300)), s - 0.01, 0.11 * A.rr(0.85, 1.1), p);
  });
  // GLOW: a soft rising shimmer + a tiny bell, one pentatonic step higher every stick
  A.mix(tr, shimmer(0.26, 2200, 7000), c + 0.04, 0.07, p);
  A.mix(tr, A.chime(GLOWNOTE[k], { len: 0.45 }), c + 0.05, (0.06 + 0.03 * prog) * A.rr(0.9, 1.1), p);
  // LAND: it drops into its slot with a light plastic "tk"
  A.mix(tr, A.tick({ freq: A.rr(1800, 2300), ring: 0.007, body: 0.45, bright: 0.3 }), land[k], 0.26 * A.rr(0.9, 1.1), p);
});
// LINK: each joint clicks shut when its second stick lands (connector click)
V.forEach(([x], v) => A.mix(tr, A.tick({ freq: A.rr(2900, 3300), ring: 0.005, body: 0.2, bright: 0.7 }), link[v] + 0.012, 0.22, pan(x)));
// ring complete: a second click and a soft bell
A.mix(tr, A.chime(88, { len: 1.2 }), CLOSE + 0.02, 0.16, 0);
A.mix(tr, A.chime(93, { len: 0.9 }), CLOSE + 0.1, 0.08, 0);

// dry crackle as each cracked dry tongue appears
A.mix(tr, hp(A.crunch({ len: 0.09, squeak: 0, low: 0, grains: 900 }), 2200), NDRY, 0.34, pan(780) * 0.3);
A.mix(tr, hp(A.crunch({ len: 0.1, squeak: 0, low: 0, grains: 800 }), 1900), GDRY, 0.34, pan(300) * 0.3);
// the bottle pops up into Noki's flipper and gives two shakes (mints rattle inside)
const BX = 640;
A.mix(tr, A.tick({ freq: 1500, ring: 0.02, body: 0.8, bright: 0.25 }), BIN, 0.3, pan(BX));
SHAKE.forEach((s) => A.mix(tr, A.rattle({ n: 6, len: 0.07, freq: 3100 }), s, 0.42, pan(BX)));
MGO.forEach((g) => A.mix(tr, A.tick({ freq: 4200, ring: 0.01, body: 0.12, bright: 0.8 }), g, 0.32, pan(BX)));   // mint pops out of the cap
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), MLAND[0], 0.4, pan(300));                  // into Grandpa's beak
A.mix(tr, A.tick({ freq: 2500, ring: 0.012, body: 0.6, bright: 0.4 }), MLAND[1], 0.4, pan(780));                  // into Noki's beak
// WOW: soda fizz crackle swell (two decorrelated layers for width) + glowing bubbles popping in a rising scale
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW, 0.4, -0.45);
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.4, 0.45);
pops.forEach(([tp, x], k) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[k]) * 0.72, len: 0.055 }), tp, 0.46 + 0.015 * k, pan(x)));
// quiet fizz tail + the glint ticking round the finished ring
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(2.1, { density: 280, hiss: 0.07, env: tail }), 6.9, 0.24, -0.3);
A.mix(tr, A.fizz(2.1, { density: 280, hiss: 0.07, env: tail }), 6.9, 0.24, 0.3);
glint.forEach((g, i) => A.mix(tr, A.tick({ freq: 4400 + i * 60, ring: 0.012, body: 0.05, bright: 0.9 }), g, 0.09, pan(V[i][0])));
// very soft minor-key night bed (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR, [57, 60, 64, 69], { air: 0.06, attack: 1.4, release: 1.6 }), 0, 0.05, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  c: C, rx: RX, ry: RY, v: V, chords, order: ORDER, cols: COLS,
  crack, land, shakes, link, close: CLOSE,
  nDry: NDRY, gDry: GDRY, bin: BIN, shake: SHAKE, mGo: MGO, mDur: MDUR, mLand: MLAND, wow: WOW,
  pops, glint,
});
console.log(`gamma ${gamma.toFixed(2)}; cracks ${crack.map((v) => v.toFixed(2)).join(" ")}; close ${CLOSE.toFixed(3)}`);
console.log("intervals", crack.slice(1).map((v, i) => (v - crack[i]).toFixed(3)).join(" "));
