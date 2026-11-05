// Finals flashcards: the card stacks, every flip/slap time, the camera and the ASMR soundtrack in one place,
// so each paper flick and slap in assets/audio/asmr.wav lands on the exact frame its card lifts or lands.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9, SR = A.SR;

// ------------------------------------------------------------------ geometry (stage px, 1080x1920)
const N = 40;            // cards drawn in the stacks (each one is ~5 of the 200)
const PRE = 3;           // cards already on the done stack at frame 0 (the flipping is under way)
const W = 160, D = 60;   // card top face (3/4 view from above)
const P = 6;             // card thickness on screen (stack height N*P = 240)
const BY = 1372;         // stack base line on the desk
const TX = 668, DX = 885; // to-do stack centre, done stack centre
const cardTop = (j) => BY - (D + P) - j * P; // element top for stack index j (0 = bottom card)
const NOKI = { x: 340, foot: 1470, scale: 0.8 };
const BEAK = [340, 1161];

// ------------------------------------------------------------------ camera (same function runs in index.html)
const CAM = {
  hook: [2.45, 778, 1188, 540, 960], hookCreep: 0.08,
  wide: [1.04, 540, 1170, 540, 1000],
  face: [1.9, 340, 1150, 540, 1060],
  med: [1.12, 540, 1200, 540, 1010], medCreep: 0.03,
  end: [1, 540, 960, 540, 960],
  t: { pull0: 0.85, pull1: 2.2, push0: 2.95, push1: 3.3, out0: 4.42, out1: 4.66, end0: 6.3, end1: 6.95 },
};
const lerp = (a, b, u) => a + (b - a) * u;
const sm = (a, b, v) => { const u = Math.min(1, Math.max(0, (v - a) / (b - a))); return u * u * (3 - 2 * u); };
function shot([s, fx, fy, ax, ay]) {
  let x = ax - s * fx, y = ay - s * fy;
  x = Math.min(0, Math.max(1080 - 1080 * s, x)); y = Math.min(0, Math.max(1920 - 1920 * s, y));
  return [s, x, y];
}
const mix3 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
function camAt(t) {
  const C = CAM, k = C.t;
  const HOOK = shot([C.hook[0] + C.hookCreep * sm(0, k.pull0, t), ...C.hook.slice(1)]);
  const WIDE = shot(C.wide), FACE = shot(C.face), END = shot(C.end);
  const MED = shot([C.med[0] + C.medCreep * sm(k.out1, k.end0, t), ...C.med.slice(1)]);
  if (t < k.push0) return mix3(HOOK, WIDE, sm(k.pull0, k.pull1, t));
  if (t < k.out0) return mix3(WIDE, FACE, sm(k.push0, k.push1, t));
  if (t < k.end0) return mix3(FACE, MED, sm(k.out0, k.out1, t));
  return mix3(MED, END, sm(k.end0, k.end1, t));
}
const screenX = (x, t) => { const c = camAt(t); return c[1] + c[0] * x; };
// Noki stays down behind the desk until the pull-back shows his whole head (left edge of his head, stage x ~130, on screen)
let RISE = 0;
for (let tt = 0; tt < 3; tt += 0.005) if (screenX(130, tt) >= 24) { RISE = tt; break; }
const pan = (x, t) => Math.max(-0.85, Math.min(0.85, ((screenX(x, t) - 540) / 540) * 0.85));

// ------------------------------------------------------------------ flip schedule
// card k (k = PRE .. N-1) lifts off the to-do top (paper flick) and slaps onto the done stack.
// Slap intervals shrink from 0.27 s to 0.04 s (the flipping speeds up into a riffle); the last lands at TL.
const T0 = 0.24, TL = 2.88, D0 = 0.27, D1 = 0.04;
const M = N - PRE;
const sumFor = (g) => { let s = 0; for (let i = 0; i < M - 1; i++) s += D1 + (D0 - D1) * Math.pow(1 - i / (M - 2), g); return s; };
let lo = 0.1, hi = 20;
for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (sumFor(mid) > TL - T0) lo = mid; else hi = mid; }
const gamma = (lo + hi) / 2;
A.seedRand(1919);
const slap = new Array(N).fill(null), lift = new Array(N).fill(null), off = new Array(N).fill(0);
let t = T0;
for (let k = PRE; k < N; k++) {
  const i = k - PRE;
  slap[k] = t;
  if (k < N - 1) t += D1 + (D0 - D1) * Math.pow(1 - i / (M - 2), gamma);
}
for (let k = PRE; k < N; k++) {
  const gap = k > PRE ? slap[k] - slap[k - 1] : 0.24;
  const fl = Math.min(0.24, Math.max(0.15, gap * 0.95));
  lift[k] = Math.max(0, slap[k] - fl);
  // the riffle lands a hair off-square (squared up later by the two taps)
  if (gap < 0.075) off[k] = Math.round(A.rr(-4.5, 4.5) * 10) / 10;
}
const cards = Array.from({ length: N }, (_, k) => ({
  todo: [TX - W / 2, cardTop(N - 1 - k)],
  done: [DX - W / 2, cardTop(k)],
}));

// ------------------------------------------------------------------ the dry-mouth beat (desert) + the fix
const TIRED = 2.45, DRY = 3.0, PARCH = 3.8;
const SAND = 3.1;                                // sand rises 3.1 -> 4.45
const PUFFS = [3.28, 3.62, 3.96, 4.3];           // dust puffs from the dry beak (both sides)
const CACTUS = 3.45, CACTUS_X = 150;             // tiny cactus sprouts by the lamp base
const CRACKS = [3.68, 3.8, 3.93];                // three cracks split the desk top
const WEED0 = 3.86, WEED1 = 4.56, WX0 = 680, WX1 = -140; // tumbleweed rolls right -> left across the desk top
// it only bounces (rustles) once it is in the face shot (stage x < 560 is on screen during the push-in)
const weedHits = [520, 370, 220, 70].map((x) => [WEED0 + ((WX0 - x) / (WX0 - WX1)) * (WEED1 - WEED0), x]);
const BOT = 4.6, BLAND = 4.7, MPOP = 4.77, GULP = 5.03, WOW = 5.1, CLEAR = 5.1;
const BW = 110, BH = BW * 1.752;
const bottle = { x: TX - BW / 2, y: BY - BH + 2, w: BW };
// ten fizz bubbles in an arc over Noki's head pop left -> right on a rising pentatonic scale
const SCALE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91];
const pops = [];
let pt = 5.32;
for (let q = 0; q < 10; q++) {
  const a = ((208 + (124 * q) / 9) * Math.PI) / 180;
  pops.push([pt, Math.round(340 + 225 * Math.cos(a)), Math.round(1080 + 245 * Math.sin(a)), 24 + ((q * 7) % 4) * 3]);
  pt += 0.12 - q * 0.0035;
}
// payoff: two taps square the stack, then a glint runs up its edge
const JOG = [6.42, 6.6], GLINT = [6.86, 6.93, 7.0, 7.07, 7.14];

// ------------------------------------------------------------------ custom paper / sand sounds (built from the kit's primitives)
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p > 0) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// card landing flat on a stack: crisp transient + papery band of noise + a small cushioned thump
function cardSlap({ freq = 2000, len = 0.05, body = 0.5 } = {}) {
  const n = Math.round((len + 0.05) * SR), out = new Float32Array(n);
  const bp = A.biquad(noise(n), "bp", freq, 0.8), hp = A.biquad(noise(n), "hp", 5500), lw = A.biquad(noise(n), "lp", 240);
  for (let i = 0; i < n; i++) {
    const s = i / SR, a = Math.min(1, s * 5000);
    out[i] = a * (bp[i] * 1.6 * Math.exp(-s / (len * 0.33)) + hp[i] * 0.8 * Math.exp(-s / 0.0035) + lw[i] * body * 5 * Math.exp(-s / 0.014));
  }
  return norm(out);
}
// card snapping off the stack and turning over: a short airy "fft" that sweeps up
function cardFlick({ freq = 4800, len = 0.07 } = {}) {
  const n = Math.round(len * SR), b = A.biquad(noise(n), "bp", (i) => freq * (0.75 + 0.5 * (i / n)), 1.4), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n; out[i] = b[i] * Math.min(1, p * 14) * Math.pow(1 - p, 1.6); }
  const c = A.biquad(noise(96), "hp", 4000);
  for (let i = 0; i < 96; i++) out[i] += c[i] * 0.6 * (1 - i / 96);
  return norm(out);
}
// soft dusty puff
function puff({ len = 0.24 } = {}) {
  const n = Math.round(len * SR), lw = A.biquad(noise(n), "lp", 900), bp = A.biquad(noise(n), "bp", 1700, 0.9), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n; out[i] = (lw[i] * 1.4 + bp[i] * 0.5) * Math.min(1, p * 9) * Math.pow(1 - p, 2.2); }
  return norm(out);
}
// dry tumbleweed / dry tongue rustle: the snow crunch without squeak, high-passed so it's twiggy, not wet
const rustle = (len = 0.13) => norm(A.biquad(A.crunch({ len, squeak: 0, low: 0.05, grains: A.rr(520, 700) }), "hp", 1400));
// a tiny dry crack
function crack() {
  const n = Math.round(0.12 * SR), out = new Float32Array(n);
  const tk = A.tick({ freq: A.rr(1700, 2100), ring: 0.004, body: 0.25, bright: 0.9 });
  for (let i = 0; i < tk.length && i < n; i++) out[i] += tk[i];
  const cr = A.biquad(A.crunch({ len: 0.07, squeak: 0, low: 0.1, grains: 1200 }), "hp", 2200);
  for (let i = 0; i < cr.length && i + 480 < n; i++) out[i + 480] += cr[i] * 0.55;
  return norm(out);
}

// ------------------------------------------------------------------ mix
const tr = A.track(DUR);
for (let k = PRE; k < N; k++) {
  const p = (k - PRE) / (M - 1);
  // flick as it leaves the to-do stack (quiet), slap as it lands (the lead sound), both rising in pitch through the run
  A.mix(tr, cardFlick({ freq: (4200 + 2400 * p) * A.rr(0.93, 1.07), len: A.rr(0.05, 0.08) }), lift[k] + 0.005, (0.2 + 0.08 * p) * A.rr(0.85, 1.1), pan(TX, lift[k]));
  A.mix(tr, cardSlap({ freq: (1500 + 1700 * p) * A.rr(0.94, 1.06), len: A.rr(0.04, 0.06), body: A.rr(0.35, 0.55) }), slap[k], (0.62 + 0.18 * p) * A.rr(0.9, 1.05), pan(DX + off[k], slap[k]));
}
// the last card lands a touch heavier
A.mix(tr, A.tick({ freq: 1200, ring: 0.012, body: 0.9, bright: 0.2 }), slap[N - 1], 0.25, pan(DX, slap[N - 1]));

// the dry-mouth desert: dry tongue crackle, sand hiss rising, dust puffs, cactus sprout, cracks, tumbleweed
A.mix(tr, rustle(0.16), DRY, 0.3, pan(BEAK[0], DRY));
A.mix(tr, rustle(0.2), PARCH, 0.34, pan(BEAK[0], PARCH));
A.mix(tr, A.swish({ len: 1.45, freq: 1150 }), SAND, 0.13, -0.45);
A.mix(tr, A.swish({ len: 1.45, freq: 1500 }), SAND + 0.012, 0.13, 0.45);
PUFFS.forEach((tp, i) => {
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp, 0.34 * A.rr(0.9, 1.1), pan(BEAK[0] - 150, tp));
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp + 0.05, 0.34 * A.rr(0.9, 1.1), pan(BEAK[0] + 150, tp));
});
A.mix(tr, A.biquad(A.crunch({ len: 0.16, squeak: 0, low: 0.15, grains: 380 }), "hp", 900), CACTUS, 0.28, pan(CACTUS_X, CACTUS)); // pushes up through the sand
A.mix(tr, A.plip({ freq: 520, len: 0.06 }), CACTUS + 0.2, 0.2, pan(CACTUS_X, CACTUS));                                         // the little flower pops open
const CRACK_X = [190, 330, 480];
CRACKS.forEach((tc, i) => A.mix(tr, crack(), tc, 0.62, pan(CRACK_X[i], tc)));
weedHits.forEach(([th, x]) => A.mix(tr, rustle(A.rr(0.1, 0.15)), th, 0.58 * A.rr(0.9, 1.1), pan(x, th)));

// the fix: bottle lands beside the stack, mint pops from the cap, into the beak
const bx = TX;
A.mix(tr, A.tick({ freq: 1500, ring: 0.03, body: 0.9, bright: 0.35 }), BLAND, 0.6, pan(bx, BLAND));
A.mix(tr, A.rattle({ n: 5, len: 0.14, freq: 3300 }), BLAND + 0.02, 0.22, pan(bx, BLAND));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), MPOP, 0.36, pan(bx, MPOP));
A.mix(tr, A.swish({ len: 0.26, freq: 4200 }), MPOP + 0.02, 0.06, pan(480, MPOP + 0.1));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.42, pan(BEAK[0], GULP));
// WOW: fizz crackle swell (two decorrelated layers) + bubble plips rising left -> right
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW, 0.4, -0.45);
A.mix(tr, A.fizz(2.3, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.4, 0.45);
pops.forEach(([tp, x], q) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[q]) * 0.72, len: 0.055 }), tp, 0.46 + 0.012 * q, pan(x, tp)));
// payoff: two taps square the stack on the desk (wooden tok + paper), a glint runs up the edge
JOG.forEach((tj, i) => {
  A.mix(tr, A.tick({ freq: 950 + i * 60, ring: 0.02, body: 1.0, bright: 0.25 }), tj, 0.5, pan(DX, tj));
  A.mix(tr, cardSlap({ freq: 1300, len: 0.06, body: 0.8 }), tj + 0.002, 0.42, pan(DX, tj));
});
GLINT.forEach((tg, i) => A.mix(tr, A.tick({ freq: 4400 + i * 260, ring: 0.02, body: 0.05, bright: 0.5 }), tg, 0.12 + 0.02 * i, pan(DX, tg)));
A.mix(tr, A.tink({ freq: 3520, len: 0.6 }), GLINT[4] + 0.02, 0.1, pan(DX, GLINT[4]));
// quiet fizz tail under the finished stack
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(2.1, { density: 260, hiss: 0.07, env: tail }), 6.9, 0.22, -0.3);
A.mix(tr, A.fizz(2.1, { density: 260, hiss: 0.07, env: tail }), 6.9, 0.22, 0.3);
// a very soft late-night bed (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR, [57, 64, 69, 72], { air: 0.06, attack: 1.4, release: 1.6 }), 0, 0.05, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  n: N, pre: PRE, rise: RISE, w: W, d: D, p: P, by: BY, tx: TX, dx: DX, noki: NOKI, beak: BEAK, cam: CAM,
  cards, lift, slap, off,
  tired: TIRED, dry: DRY, parch: PARCH, sand: SAND, puffs: PUFFS, cactus: CACTUS, cactusX: CACTUS_X,
  cracks: CRACKS, crackX: CRACK_X, weed: [WEED0, WEED1, WX0, WX1], weedHits,
  bot: BOT, bland: BLAND, mpop: MPOP, gulp: GULP, wow: WOW, clear: CLEAR, bottle, pops,
  jog: JOG, glint: GLINT,
});
console.log(`cards ${N} (${M} flips), gamma ${gamma.toFixed(2)}, slaps ${slap[PRE].toFixed(3)} .. ${slap[N - 1].toFixed(3)}`);
console.log("slaps", slap.slice(PRE).map((v) => v.toFixed(2)).join(" "));
console.log("rise", RISE.toFixed(3)); console.log("weed", JSON.stringify(weedHits.map(([a, b]) => [a.toFixed(2), b.toFixed(0)])));
