// Essay at 3am: the keyboard, every key press, the word counter, the camera and the ASMR soundtrack in one place,
// so each clack in assets/audio/asmr.wav lands on the exact frame its key dips and the counter ticks.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9, SR = A.SR;

// ------------------------------------------------------------------ geometry (stage px, 1080x1920)
const NOKI = { x: 865, foot: 1430, scale: 0.72 };
const BEAK = [865, 1169];
const HEAD = { left: 655, right: 995, top: 912 };   // side pose head box (beak tip .. back of head, hair top)
// keyboard: rows of [label, width]; pitch 39, keys 34 wide, 24 tall (cap 20)
const KP = 39, KW = 34, KH = 24;
const ROWS = [
  { y: 1304, keys: "qwertyuiop".split("").map((c) => [c, KW]) },
  { y: 1332, keys: [..."asdfghjkl".split("").map((c) => [c, KW]), ["enter", 58]] },
  { y: 1360, keys: [..."zxcvbnm".split("").map((c) => [c, KW]), [",", KW], [".", KW]] },
  { y: 1388, keys: [["fn", KW], ["ctl", KW], ["alt", KW], ["space", 196], ["alt", KW], ["◂", KW], ["▸", KW]] },
];
const DECK_CX = 425;
const keys = [];
ROWS.forEach((r, ri) => {
  const total = r.keys.reduce((s, [, w]) => s + w + 5, -5);
  let x = DECK_CX - total / 2;
  r.keys.forEach(([label, w]) => { keys.push({ label, x: Math.round(x * 10) / 10, y: r.y, w, h: KH, row: ri }); x += w + 5; });
});
const kIdx = (label) => keys.findIndex((k) => k.label === label);
const SPACE = kIdx("space"), ENTER = kIdx("enter");
const LETTERS = keys.map((k, i) => i).filter((i) => keys[i].row < 3 && i !== ENTER);

// ------------------------------------------------------------------ camera (same function runs in index.html)
const CAM = {
  hook: [2.0, 410, 1210, 540, 1040], hookCreep: 0.06,
  wide: [1.08, 560, 1150, 540, 1160],
  face: [1.9, 865, 1080, 540, 925],
  type: [1.1, 589, 1170, 540, 1110], typeCreep: 0.03,
  t: { pull0: 0.95, pull1: 2.05, push0: 2.35, push1: 2.8, out0: 4.28, out1: 4.55, type0: 5.55, type1: 6.0, loop0: 8.5, loop1: 8.92 },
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
  const WIDE = shot(C.wide), FACE = shot(C.face);
  const TYPE = shot([C.type[0] + C.typeCreep * sm(k.type1, k.loop0, t), ...C.type.slice(1)]);
  if (t < k.push0) return mix3(HOOK, WIDE, sm(k.pull0, k.pull1, t));
  if (t < k.out0) return mix3(WIDE, FACE, sm(k.push0, k.push1, t));
  if (t < k.type0) return mix3(FACE, WIDE, sm(k.out0, k.out1, t));
  if (t < k.loop0) return mix3(WIDE, TYPE, sm(k.type0, k.type1, t));
  return mix3(TYPE, shot(C.hook), sm(k.loop0, k.loop1, t)); // loop back (index.html does this with NK.loopBack)
}
const screenX = (x, t) => { const c = camAt(t); return c[1] + c[0] * x; };
const screenY = (y, t) => { const c = camAt(t); return c[2] + c[0] * y; };
const pan = (x, t) => Math.max(-0.85, Math.min(0.85, ((screenX(x, t) - 540) / 540) * 0.85));
// Noki stays down behind the desk until the pull-back shows his whole head
let RISE = 0;
for (let tt = 0; tt < 3; tt += 0.005) if (screenX(HEAD.right, tt) <= 1056 && screenX(HEAD.left, tt) >= 24 && screenY(HEAD.top, tt) >= 640) { RISE = tt; break; }

// ------------------------------------------------------------------ the typing schedule
A.seedRand(2424);
const presses = []; // { t, k }
function typeRun(t0, t1, i0, i1, wordMin, wordMax) {
  let t = t0, n = 0, word = Math.round(A.rr(wordMin, wordMax)), prev = -1;
  const est = [];
  // first pass: count how many keys fit so the rate ramps over the whole run
  let tt = t0, c = 0;
  while (tt <= t1) { c++; tt += lerp(i0, i1, Math.pow(Math.min(1, (tt - t0) / (t1 - t0)), 0.8)); }
  while (t <= t1 + 1e-9) {
    let k;
    if (n === word) { k = SPACE; n = 0; word = Math.round(A.rr(wordMin, wordMax)); }
    else { do { k = LETTERS[Math.floor(A.rnd() * LETTERS.length)]; } while (k === prev); n++; }
    presses.push({ t: Math.round(t * 1000) / 1000, k });
    prev = k;
    t += lerp(i0, i1, Math.pow(Math.min(1, (t - t0) / (t1 - t0)), 0.8)) * A.rr(0.9, 1.1);
  }
  return c;
}
typeRun(0, 2.08, 0.145, 0.062, 3, 5);       // ~7 -> 16 keys/s
const NA = presses.length;
typeRun(5.86, 6.8, 0.075, 0.045, 3, 5);    // the final burst, ~13 -> 22 keys/s
// the essay ends on a full stop
presses[presses.length - 1].k = kIdx(".");
const NK_ = presses.length;
const ENTER_T = 7.0, TOAST = 7.08, LAUGH = 7.08;

// word counter + document lines after each press (press 0 = the frame-0 state: 1500)
const W0 = 1500, W1 = 2000, L0 = 3.35, L1 = 7.55;
const wts = presses.map((p, i) => (i === 0 ? 0 : (p.k === SPACE ? 1.7 : A.rr(0.6, 1.4))));
const sumW = wts.reduce((a, b) => a + b, 0);
let cum = 0;
presses.forEach((p, i) => {
  cum += wts[i];
  p.v = W0 + Math.round(((W1 - W0) * cum) / sumW);
  p.L = Math.round((L0 + ((L1 - L0) * cum) / sumW) * 1000) / 1000;
  const gap = i < NK_ - 1 ? presses[i + 1].t - p.t : 0.12;
  p.up = Math.round((p.t + Math.min(0.07, gap * 0.6)) * 1000) / 1000; // key comes back up
});
// line max widths (fraction of 330 px); the last paragraph line is short
const LINES = [0.97, 0.92, 1.0, 0.95, 0.9, 0.98, 0.94, 0.6];

// ------------------------------------------------------------------ the dry-mouth beat (desert) + the fix
const TIRED = 2.32, DRY = 2.95, PARCH = 3.62;
const SAND = 3.0;
const PUFFS = [3.15, 3.5, 3.86, 4.16];
const CACTUS = 3.3, CACTUS_X = 1015;
const CRACKS = [3.55, 3.68, 3.81], CRACK_X = [705, 830, 965];
const WEED0 = 3.7, WEED1 = 4.42, WX0 = 1140, WX1 = 470;
const weedHits = [1010, 880, 750, 620].map((x) => [WEED0 + ((WX0 - x) / (WX0 - WX1)) * (WEED1 - WEED0), x]);
const BOT = 4.46, BLAND = 4.56, MPOP = 4.64, GULP = 5.03, WOW = 5.1, CLEAR = 5.1, BACK = 5.78;
const BW = 112, BH = BW * 1.752;
const bottle = { x: 110, y: Math.round(1302 - BH), w: BW };
// eight fizz bubbles in an arc over Noki's head pop left -> right on a rising pentatonic scale
const SCALE = [69, 72, 74, 76, 79, 81, 84, 86];
const pops = [];
let pt = 5.26;
for (let q = 0; q < 8; q++) {
  const a = ((205 + (128 * q) / 7) * Math.PI) / 180;
  pops.push([Math.round(pt * 1000) / 1000, Math.round(865 + 225 * Math.cos(a)), Math.round(1085 + 240 * Math.sin(a)), 22 + ((q * 7) % 4) * 3]);
  pt += 0.072 - q * 0.002;
}
// payoff: shine runs across the full bar, ENTER, "submitted" toast + chime
const SHINE = presses[NK_ - 1].t + 0.04;
// loop back: the counter rewinds 2000 -> 1500 in quick steps (a soft tick each), the camera swings back
const RW0 = 8.5, RW1 = 8.9, RSTEPS = 18;
const ease = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2); // power3.inOut, like NK.loopBack
const rewind = [];
for (let j = 1; j <= RSTEPS; j++) {
  const u = j / RSTEPS, tt = RW0 + (RW1 - RW0) * u;
  rewind.push([Math.round(tt * 1000) / 1000, Math.round(W1 - (W1 - W0) * ease(Math.min(1, (j - 0.5) / (RSTEPS - 0.5))))]);
}
rewind[RSTEPS - 1][1] = W0;
const KEY0_DOWN = 8.95; // the first key goes down again for the loop's first clack

// ------------------------------------------------------------------ sounds built from the kit's primitives
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p > 0) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// laptop key: bright plastic tick + low thock of the key bottoming out
function clack({ freq = 3200, low = 210, thock = 1, len = 0.06 } = {}) {
  const n = Math.round((len + 0.03) * SR), out = new Float32Array(n);
  const tk = A.tick({ freq, ring: 0.005, body: 0.15, bright: 0.75 });
  const lw = A.biquad(noise(n), "lp", low * 1.6, 0.9);
  for (let i = 0; i < n; i++) {
    const s = i / SR, a = Math.min(1, s * 4000);
    out[i] = (i < tk.length ? tk[i] * 0.55 : 0)
      + a * thock * (lw[i] * 2.2 * Math.exp(-s / (len * 0.22)) + Math.sin(2 * Math.PI * low * s) * 0.7 * Math.exp(-s / (len * 0.2)));
  }
  return norm(out);
}
// spacebar: deeper thunk + the little stabilizer rattle
function spacebar() {
  const out = clack({ freq: A.rr(1700, 2000), low: A.rr(120, 140), thock: 1.4, len: 0.09 });
  const r = A.tick({ freq: A.rr(2300, 2600), ring: 0.004, body: 0.05, bright: 0.4 }), d = Math.round(0.011 * SR);
  for (let i = 0; i < r.length && i + d < out.length; i++) out[i + d] += r[i] * 0.25;
  return norm(out);
}
// the big ENTER: heavy thock, rattle, a soft low boom
function enterKey() {
  const n = Math.round(0.32 * SR), out = new Float32Array(n);
  const c = clack({ freq: 2100, low: 105, thock: 1.6, len: 0.14 });
  for (let i = 0; i < c.length; i++) out[i] += c[i];
  const r = A.rattle({ n: 3, len: 0.03, freq: 2400 });
  for (let i = 0; i < r.length && i + 300 < n; i++) out[i + 300] += r[i] * 0.22;
  for (let i = 0; i < n; i++) { const s = i / SR; out[i] += Math.sin(2 * Math.PI * 70 * s) * 0.55 * Math.min(1, s * 300) * Math.exp(-s / 0.08); }
  return norm(out);
}
function puff({ len = 0.24 } = {}) {
  const n = Math.round(len * SR), lw = A.biquad(noise(n), "lp", 900), bp = A.biquad(noise(n), "bp", 1700, 0.9), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n; out[i] = (lw[i] * 1.4 + bp[i] * 0.5) * Math.min(1, p * 9) * Math.pow(1 - p, 2.2); }
  return norm(out);
}
const rustle = (len = 0.13) => norm(A.biquad(A.crunch({ len, squeak: 0, low: 0.05, grains: A.rr(520, 700) }), "hp", 1400));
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
presses.forEach((p, i) => {
  const key = keys[p.k], x = key.x + key.w / 2;
  const speed = i < NA ? i / NA : (i - NA) / (NK_ - NA); // rises through each run
  if (p.k === SPACE) A.mix(tr, spacebar(), p.t, 0.78 * A.rr(0.92, 1.05), pan(x, p.t));
  else A.mix(tr, clack({ freq: (2900 + 900 * speed) * A.rr(0.94, 1.06), low: A.rr(190, 240), len: A.rr(0.05, 0.07) }), p.t, (0.6 + 0.08 * speed) * A.rr(0.88, 1.06), pan(x, p.t));
  // upstroke: the cap snapping back
  A.mix(tr, A.tick({ freq: A.rr(3800, 4600), ring: 0.003, body: 0.05, bright: 0.5 }), p.up, 0.09 * A.rr(0.8, 1.1), pan(x, p.up));
});
// ENTER + the "submitted" chime
const ex = keys[ENTER].x + keys[ENTER].w / 2;
A.mix(tr, enterKey(), ENTER_T, 0.95, pan(ex, ENTER_T));
A.mix(tr, A.tick({ freq: 4200, ring: 0.003, body: 0.05, bright: 0.5 }), ENTER_T + 0.12, 0.1, pan(ex, ENTER_T));
A.mix(tr, A.chime(84, { len: 1.3 }), TOAST, 0.26, pan(425, TOAST));
A.mix(tr, A.chime(91, { len: 1.5 }), TOAST + 0.12, 0.22, pan(425, TOAST));
// the bar fills: a glint runs across it
[0, 0.05, 0.1].forEach((d, i) => A.mix(tr, A.tick({ freq: 4600 + i * 300, ring: 0.02, body: 0.03, bright: 0.4 }), SHINE + d, 0.1, pan(330 + i * 110, SHINE)));

// the dry-mouth desert: dry tongue crackle, sand hiss rising, dust puffs, cactus sprout, cracks, tumbleweed
A.mix(tr, rustle(0.16), DRY, 0.3, pan(BEAK[0], DRY));
A.mix(tr, rustle(0.2), PARCH, 0.34, pan(BEAK[0], PARCH));
A.mix(tr, A.swish({ len: 1.4, freq: 1150 }), SAND, 0.15, -0.45);
A.mix(tr, A.swish({ len: 1.4, freq: 1500 }), SAND + 0.012, 0.15, 0.45);
PUFFS.forEach((tp) => {
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp, 0.36 * A.rr(0.9, 1.1), pan(BEAK[0] - 160, tp));
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp + 0.05, 0.36 * A.rr(0.9, 1.1), pan(BEAK[0] + 160, tp));
});
A.mix(tr, A.biquad(A.crunch({ len: 0.16, squeak: 0, low: 0.15, grains: 380 }), "hp", 900), CACTUS, 0.28, pan(CACTUS_X, CACTUS));
A.mix(tr, A.plip({ freq: 520, len: 0.06 }), CACTUS + 0.2, 0.2, pan(CACTUS_X, CACTUS));
CRACKS.forEach((tc, i) => A.mix(tr, crack(), tc, 0.6, pan(CRACK_X[i], tc)));
weedHits.forEach(([th, x]) => A.mix(tr, rustle(A.rr(0.1, 0.15)), th, 0.58 * A.rr(0.9, 1.1), pan(x, th)));

// the fix: bottle lands by the lamp, mint pops from the cap, into the beak
const bx = bottle.x + BW / 2;
A.mix(tr, A.tick({ freq: 1500, ring: 0.03, body: 0.9, bright: 0.35 }), BLAND, 0.6, pan(bx, BLAND));
A.mix(tr, A.rattle({ n: 5, len: 0.14, freq: 3300 }), BLAND + 0.02, 0.22, pan(bx, BLAND));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), MPOP, 0.36, pan(bx, MPOP));
A.mix(tr, A.swish({ len: 0.34, freq: 4200 }), MPOP + 0.02, 0.06, pan(500, MPOP + 0.15));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.42, pan(BEAK[0], GULP));
// WOW: fizz crackle swell (two decorrelated layers) + bubble plips rising left -> right
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.0, { density: 950, hiss: 0.12, env: swell }), WOW, 0.4, -0.45);
A.mix(tr, A.fizz(2.0, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.4, 0.45);
pops.forEach(([tp, x], q) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[q]) * 0.72, len: 0.055 }), tp, 0.44 + 0.012 * q, pan(x, tp)));
// quiet fizz tail under the payoff
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(1.4, { density: 240, hiss: 0.06, env: tail }), 7.1, 0.18, -0.3);
A.mix(tr, A.fizz(1.4, { density: 240, hiss: 0.06, env: tail }), 7.1, 0.18, 0.3);
// loop back: soft rewind ticks, one per counter step, falling in pitch; a breath of air as the camera swings back
rewind.forEach(([tt], j) => A.mix(tr, A.tick({ freq: 4200 - j * 90, ring: 0.004, body: 0.08, bright: 0.45 }), tt - 0.012, 0.16 + 0.004 * j, pan(300, tt)));
A.mix(tr, A.swish({ len: 0.4, freq: 2200 }), RW0, 0.07, 0);
// a very soft late-night bed (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR, [57, 64, 69, 72], { air: 0.06, attack: 1.2, release: 1.4 }), 0, 0.05, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  noki: NOKI, beak: BEAK, cam: CAM, rise: RISE, keys, space: SPACE, enter: ENTER,
  presses, na: NA, lines: LINES, w0: W0, w1: W1, l0: L0,
  tired: TIRED, dry: DRY, parch: PARCH, sand: SAND, puffs: PUFFS, cactus: CACTUS, cactusX: CACTUS_X,
  cracks: CRACKS, crackX: CRACK_X, weed: [WEED0, WEED1, WX0, WX1], weedHits,
  bot: BOT, bland: BLAND, mpop: MPOP, gulp: GULP, wow: WOW, clear: CLEAR, back: BACK, bottle, pops,
  shine: SHINE, enterT: ENTER_T, toast: TOAST, laugh: LAUGH, rewind, key0Down: KEY0_DOWN,
});
console.log(`keys ${NK_} (run A ${NA}, run B ${NK_ - NA}); A ends ${presses[NA - 1].t} at ${presses[NA - 1].v}; B ${presses[NA].t}..${presses[NK_ - 1].t} -> ${presses[NK_ - 1].v}`);
console.log("rise", RISE.toFixed(3), "weed", JSON.stringify(weedHits.map(([a, b]) => [a.toFixed(2), b])));
console.log("rewind", JSON.stringify(rewind));
