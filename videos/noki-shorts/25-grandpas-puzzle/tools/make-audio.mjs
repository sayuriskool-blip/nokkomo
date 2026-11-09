// Grandpa's puzzle: the jigsaw geometry, every piece's lift/click time, the camera and the ASMR soundtrack in one
// place, so each wooden click in assets/audio/asmr.wav lands on the exact frame its piece seats.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9, SR = A.SR;

// ------------------------------------------------------------------ geometry (stage px, 1080x1920)
const COLS = 8, ROWS = 5, S = 72, M = 24;           // piece cell, margin for the tabs
const PX = 252, PY = 1072;                           // puzzle top-left on the card table
const TE = 1056;                                     // back edge of the table top (cast stands behind it)
const seat = (c, r) => [PX + c * S + S / 2, PY + r * S + S / 2];
A.seedRand(2511);
// tab directions: +1 = the knob pushes into +y (horizontal edges) / +x (vertical edges)
const tabsH = Array.from({ length: ROWS + 1 }, () => Array.from({ length: COLS }, () => (A.rnd() < 0.5 ? 1 : -1)));
const tabsV = Array.from({ length: ROWS }, () => Array.from({ length: COLS + 1 }, () => (A.rnd() < 0.5 ? 1 : -1)));

const GPA = { x: 215, foot: 1223, scale: 0.66 };
const NOKI = { x: 860, foot: 1223, scale: 0.555 };
const HIDE = 340;                                    // cast offset while hidden behind the table
const BEAK = [215, 988];                             // Grandpa's (dry-mouth) beak

// ------------------------------------------------------------------ camera (same function runs in index.html)
const CAM = {
  hook: [1.75, 540, 1072, 540, 660], hookCreep: 0.05,
  wide: [1, 540, 960, 540, 960],
  face: [1.8, 215, 988, 540, 1090],
  ant: [1.08, 540, 1150, 540, 1150],
  t: { pull0: 0.9, pull1: 2.2, push0: 2.4, push1: 2.8, out0: 4.22, out1: 4.5, ant0: 6.22, ant1: 6.78, back0: 6.95, back1: 7.45, loop0: 8.5, loop1: 8.92 },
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
  const hook = (tt) => shot([C.hook[0] + C.hookCreep * sm(0, k.pull0, tt), ...C.hook.slice(1)]);
  const WIDE = shot(C.wide), FACE = shot(C.face), ANT = shot(C.ant);
  if (t < k.push0) return mix3(hook(t), WIDE, sm(k.pull0, k.pull1, t));
  if (t < k.ant0) return t < k.out0 ? mix3(WIDE, FACE, sm(k.push0, k.push1, t)) : mix3(FACE, WIDE, sm(k.out0, k.out1, t));
  if (t < k.back0) return mix3(WIDE, ANT, sm(k.ant0, k.ant1, t));
  if (t < k.loop0) return mix3(ANT, WIDE, sm(k.back0, k.back1, t));
  return mix3(WIDE, hook(0), sm(k.loop0, k.loop1, t)); // the loop-back (index.html uses NK.loopBack for it)
}
const screenX = (x, t) => { const c = camAt(t); return c[1] + c[0] * x; };
const screenY = (y, t) => { const c = camAt(t); return c[2] + c[0] * y; };
const onScreen = (x, t) => { const sx = screenX(x, t); return sx > -20 && sx < 1100; };
const pan = (x, t) => Math.max(-0.85, Math.min(0.85, ((screenX(x, t) - 540) / 540) * 0.85));
// the cast stays down behind the table until the pull-back shows the whole head below the caption band (bottom ~625)
function riseAt(l, r, top) {
  for (let tt = 0; tt < 3; tt += 0.005) if (screenX(l, tt) >= 8 && screenX(r, tt) <= 1072 && screenY(top, tt) >= 628) return Math.round(tt * 1000) / 1000;
  return 2.2;
}
const RISE = { gpa: riseAt(55, 375, 730), noki: riseAt(712, 1008, 829) };

// ------------------------------------------------------------------ the pieces still missing at frame 0 (10 holes + 1 sliding in)
// kind: hook (clicks in the opening run), post (after the fizz), last (Grandpa's final piece)
const P = [
  { c: 5, r: 2, loose: null, rot: 0, kind: "hook" },               // already sliding in at frame 0
  { c: 2, r: 3, loose: [370, 1480], rot: -28, kind: "hook" },
  { c: 6, r: 1, loose: [955, 1125], rot: 22, kind: "hook" },        // slides in from the right side of the table
  { c: 3, r: 1, loose: [610, 1486], rot: 35, kind: "hook" },
  { c: 7, r: 3, loose: [760, 1478], rot: -15, kind: "hook" },
  { c: 0, r: 4, loose: [118, 1330], rot: -40, kind: "hook" },       // from the left side
  { c: 4, r: 3, loose: [490, 1500], rot: 50, kind: "hook" },
  { c: 6, r: 4, loose: [905, 1300], rot: -32, kind: "post" },
  { c: 2, r: 2, loose: [255, 1494], rot: 16, kind: "post" },
  { c: 4, r: 0, loose: [1000, 1215], rot: 62, kind: "post" },
  { c: 1, r: 0, loose: [150, 1200], rot: -24, kind: "last" },
];
// hook clicks speed up: 0.06, then intervals shrink 0.38 -> 0.2
const HOOK_CLICKS = [0.06];
[0.38, 0.33, 0.29, 0.26, 0.23, 0.21].forEach((d) => HOOK_CLICKS.push(HOOK_CLICKS[HOOK_CLICKS.length - 1] + d));
const POST_CLICKS = [5.62, 5.825, 6.015];
const LAST = { lift: 6.25, hover: 6.52, press: 6.85, settle: 6.98 };
let hi = 0, pi = 0;
P.forEach((p, i) => {
  p.i = i;
  p.seat = seat(p.c, p.r);
  if (p.kind === "hook") p.click = HOOK_CLICKS[hi++];
  else if (p.kind === "post") p.click = POST_CLICKS[pi++];
  else p.click = LAST.press;
  const prev = i > 0 && P[i - 1].kind === p.kind ? P[i - 1].click : p.click - 0.45;
  p.travel = p.kind === "last" ? LAST.press - LAST.lift : Math.min(0.4, Math.max(0.17, (p.click - prev) * 0.95));
  p.lift = Math.max(0, Math.round((p.click - p.travel) * 1000) / 1000);
});
P[0].lift = 0;
// frame 0: piece 0 is in its last few px, pressing down (offset, rotation, scale)
const F0 = { dx: 16, dy: 22, rot: 6, scale: 1.08 };

// ------------------------------------------------------------------ the dry-mouth beat (desert) + the fix
const DRY = 2.42, SEPIA = 2.45, SAND = 2.6;
const CRACKLE = [2.5, 3.22, 3.92];                    // dry tongue crackles
const PUFFS = [2.95, 3.3, 3.65, 4.0];                  // dust puffs from the beak (both sides)
const CACTUS = 3.08, CACTUS_X = 62, CACTUS_BASE = 1132;
const CRACKS = [3.5, 3.56, 3.62], CRACK_X = [60, 150, 230];
const WEED0 = 3.5, WEED1 = 4.25, WX0 = 660, WX1 = -130, WY = 1150;
const weedHits = [520, 380, 240, 100].map((x) => [WEED0 + ((WX0 - x) / (WX0 - WX1)) * (WEED1 - WEED0), x]);
// grains of sand drifting across the table (right -> left)
const GRAINS = Array.from({ length: 16 }, (_, i) => ({ t: 2.7 + i * 0.09, y: 1090 + A.rr(0, 330), x0: A.rr(560, 760), len: A.rr(0.7, 1.1), r: A.rr(4, 8) }));

const BW = 92, BH = BW * 1.752;
const BOT = { x0: 935, x1: 130, base: 1527, t0: 4.45, t1: 4.78 };
const MPOP = 4.84, GULP = 5.04, WOW = 5.1;
// fizz bubbles leave the beak and pop along an arc between the two heads, on a rising pentatonic scale
const SCALE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91];
const pops = [];
let pt = 5.34;
for (let q = 0; q < 10; q++) {
  const a = ((192 + (156 * q) / 9) * Math.PI) / 180;
  pops.push([Math.round(pt * 1000) / 1000, Math.round(550 + 118 * Math.cos(a)), Math.round(850 + 160 * Math.sin(a)), 30 + ((q * 7) % 4) * 4]);
  pt += 0.115 - q * 0.004;
}
// glint across the finished picture
const GLINT = [6.99, 7.06, 7.13, 7.2, 7.27];
// loop: the 11 pieces pop back out of the puzzle and hop to their frame-0 spots
const LOOP = P.map((p, i) => ({ pop: 8.5 + i * 0.011, land: 8.64 + i * 0.026 }));

// ------------------------------------------------------------------ custom sounds (from the kit's primitives)
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p > 0) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// a jigsaw piece seating: a dry wooden "tk" (1.2-2 kHz), a small knock underneath and a cardboard snap
function click({ freq = 1500, knock = 0.5, snap = 0.3, kf = 210 } = {}) {
  const n = Math.round(0.09 * SR), out = new Float32Array(n);
  const tk = A.tick({ freq, ring: 0.0065, body: 0.5, bright: 0.3 });
  for (let i = 0; i < tk.length && i < n; i++) out[i] += tk[i];
  const lw = A.biquad(noise(n), "lp", 420), hp = A.biquad(noise(n), "hp", 3200), d = Math.round(0.0008 * SR);
  for (let i = 0; i + d < n; i++) {
    const s = i / SR;
    out[i + d] += knock * (Math.sin(2 * Math.PI * kf * s) * 1.2 + lw[i] * 3) * Math.exp(-s / 0.011);
    out[i] += snap * hp[i] * 1.5 * Math.exp(-s / 0.0028);
  }
  return norm(out);
}
// a piece sliding over the felt / table: soft low papery swish
const slide = (len, freq = 1300) => { const s = A.swish({ len, freq }); return norm(A.biquad(s, "lp", 3000)); };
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
A.seedRand(77);
const tr = A.track(DUR);
P.forEach((p, i) => {
  const prog = i / (P.length - 1);
  const isLast = p.kind === "last";
  const f = (1250 + 650 * prog) * A.rr(0.96, 1.04);
  // pick-up + slide (only when the piece is on screen)
  if (i > 0 && !isLast) {
    if (onScreen(p.loose[0], p.lift)) A.mix(tr, A.tick({ freq: A.rr(2300, 2900), ring: 0.004, body: 0.1, bright: 0.4 }), p.lift, 0.12, pan(p.loose[0], p.lift));
    const mid = (p.loose[0] + p.seat[0]) / 2;
    A.mix(tr, slide(Math.max(0.12, p.travel - 0.06), A.rr(1100, 1600)), p.lift + 0.02, 0.07, pan(mid, p.lift + p.travel / 2));
  }
  if (!isLast) A.mix(tr, click({ freq: f, knock: A.rr(0.4, 0.6), snap: A.rr(0.22, 0.36), kf: A.rr(190, 240) }), p.click, (0.68 + 0.1 * prog) * (p.kind === "post" ? 1.35 : 1) * A.rr(0.92, 1.05), pan(p.seat[0], p.click));
});
// the last piece: lifted from the table, hovers, then the biggest, most perfect click + a tiny settle + a soft bell
const LP = P[P.length - 1];
A.mix(tr, A.tick({ freq: 2500, ring: 0.004, body: 0.15, bright: 0.4 }), LAST.lift, 0.16, pan(LP.loose[0], LAST.lift));
A.mix(tr, slide(0.26, 1200), LAST.lift + 0.02, 0.08, pan(250, LAST.lift + 0.12));
A.mix(tr, click({ freq: 1450, knock: 0.85, snap: 0.4, kf: 170 }), LAST.press, 1.0, pan(LP.seat[0], LAST.press));
A.mix(tr, click({ freq: 1500, knock: 0.85, snap: 0.2, kf: 230 }), LAST.press + 0.004, 0.45, pan(LP.seat[0] + 30, LAST.press));
A.mix(tr, A.tick({ freq: 1900, ring: 0.005, body: 0.3, bright: 0.2 }), LAST.settle, 0.26, pan(LP.seat[0], LAST.settle));
A.mix(tr, A.chime(91, { len: 1.1 }), LAST.press + 0.02, 0.1, pan(LP.seat[0], LAST.press));
// the cast pops up from behind the table (soft cloth swish)
A.mix(tr, A.swish({ len: 0.22, freq: 1800 }), RISE.gpa, 0.06, pan(GPA.x, RISE.gpa));
A.mix(tr, A.swish({ len: 0.22, freq: 2100 }), RISE.noki, 0.06, pan(NOKI.x, RISE.noki));

// the dry-mouth desert: dry tongue crackles, sand hiss, dust puffs, cactus, cracks, tumbleweed
CRACKLE.forEach((tc, i) => A.mix(tr, rustle(0.16 + i * 0.03), tc, 0.3 + i * 0.03, pan(BEAK[0], tc)));
A.mix(tr, A.swish({ len: 1.5, freq: 1150 }), SAND, 0.15, -0.45);
A.mix(tr, A.swish({ len: 1.5, freq: 1500 }), SAND + 0.012, 0.15, 0.45);
GRAINS.forEach((g, i) => { if (i % 3 === 0) A.mix(tr, rustle(0.06), g.t + 0.3, 0.07, pan(g.x0 - 250, g.t + 0.3)); });
PUFFS.forEach((tp) => {
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp, 0.36 * A.rr(0.9, 1.1), pan(BEAK[0] - 150, tp));
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp + 0.05, 0.36 * A.rr(0.9, 1.1), pan(BEAK[0] + 150, tp));
});
A.mix(tr, A.biquad(A.crunch({ len: 0.16, squeak: 0, low: 0.15, grains: 380 }), "hp", 900), CACTUS, 0.3, pan(CACTUS_X, CACTUS));
A.mix(tr, A.plip({ freq: 520, len: 0.06 }), CACTUS + 0.2, 0.2, pan(CACTUS_X, CACTUS + 0.2));
CRACKS.forEach((tc, i) => A.mix(tr, crack(), tc, 0.8, pan(CRACK_X[i], tc)));
weedHits.forEach(([th, x]) => A.mix(tr, rustle(A.rr(0.1, 0.15)), th, 0.58 * A.rr(0.9, 1.1), pan(x, th)));

// the fix: Noki slides the bottle across the felt, it stops with a tock and a rattle; a mint pops out into the beak
A.mix(tr, slide(BOT.t1 - BOT.t0 + 0.05, 900), BOT.t0, 0.3, pan((BOT.x0 + BOT.x1) / 2, (BOT.t0 + BOT.t1) / 2));
A.mix(tr, A.tick({ freq: 1150, ring: 0.025, body: 0.9, bright: 0.3 }), BOT.t1, 0.55, pan(BOT.x1, BOT.t1));
A.mix(tr, A.rattle({ n: 5, len: 0.13, freq: 3300 }), BOT.t1 + 0.015, 0.22, pan(BOT.x1, BOT.t1));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), MPOP, 0.36, pan(BOT.x1, MPOP));
A.mix(tr, A.swish({ len: 0.2, freq: 4200 }), MPOP + 0.01, 0.05, pan(170, MPOP + 0.1));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.42, pan(BEAK[0], GULP));
// WOW: fizz crackle swell (two decorrelated layers) + bubble plips rising along the arc
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.2, { density: 950, hiss: 0.12, env: swell }), WOW, 0.4, -0.4);
A.mix(tr, A.fizz(2.2, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.4, 0.4);
pops.forEach(([tp, x], q) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[q]) * 0.72, len: 0.055 }), tp, 0.42 + 0.012 * q, pan(x, tp)));
// glint: quiet bright ticks as it crosses the picture + a small glass tink at the end
GLINT.forEach((tg, i) => A.mix(tr, A.tick({ freq: 4400 + i * 260, ring: 0.02, body: 0.05, bright: 0.5 }), tg, 0.11 + 0.02 * i, pan(PX + (i + 0.5) * (COLS * S) / GLINT.length, tg)));
A.mix(tr, A.tink({ freq: 3520, len: 0.6 }), GLINT[4] + 0.03, 0.1, pan(PX + COLS * S, GLINT[4]));
// quiet fizz tail under the finished puzzle
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(1.4, { density: 240, hiss: 0.06, env: tail }), 7.1, 0.2, -0.3);
A.mix(tr, A.fizz(1.4, { density: 240, hiss: 0.06, env: tail }), 7.1, 0.2, 0.3);

// LOOP: pieces pop out (a quick riffle of light ticks) and hop back onto the felt (soft taps), the bottle slides home
A.mix(tr, slide(0.38, 1000), 8.5, 0.12, 0.5);
const F0X = (p) => (p.loose ? p.loose[0] : p.seat[0] + F0.dx);
LOOP.forEach((L, i) => {
  const p = P[i];
  A.mix(tr, A.tick({ freq: A.rr(2600, 3400), ring: 0.004, body: 0.08, bright: 0.5 }), L.pop, 0.1, pan(p.seat[0], L.pop));
  if (p.loose && onScreen(F0X(p), L.land)) A.mix(tr, click({ freq: A.rr(1000, 1300), knock: 0.35, snap: 0.15, kf: A.rr(180, 220) }), L.land, 0.3 * A.rr(0.9, 1.1), pan(F0X(p), L.land));
});
// a very soft bed (about a tenth of the ASMR level), faded out before the loop so the hook's first click is clean
A.mix(tr, A.pad(8.6, [57, 64, 69, 72], { air: 0.05, attack: 1.2, release: 1.0 }), 0, 0.045, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  cols: COLS, rows: ROWS, s: S, m: M, px: PX, py: PY, te: TE, tabsH, tabsV,
  gpa: GPA, noki: NOKI, hide: HIDE, beak: BEAK, cam: CAM, rise: RISE,
  pieces: P.map((p) => ({ c: p.c, r: p.r, seat: p.seat, loose: p.loose, rot: p.rot, kind: p.kind, lift: p.lift, click: p.click, travel: p.travel })),
  f0: F0, last: LAST,
  dry: DRY, sepia: SEPIA, sand: SAND, crackle: CRACKLE, puffs: PUFFS, cactus: CACTUS, cactusX: CACTUS_X, cactusBase: CACTUS_BASE,
  cracks: CRACKS, crackX: CRACK_X, weed: [WEED0, WEED1, WX0, WX1, WY], weedHits, grains: GRAINS,
  bottle: { ...BOT, w: BW, h: BH }, mpop: MPOP, gulp: GULP, wow: WOW, pops, glint: GLINT, loop: LOOP,
});
console.log("hook clicks", HOOK_CLICKS.map((v) => v.toFixed(2)).join(" "), "| rise", JSON.stringify(RISE));
console.log("pieces", P.map((p) => `${p.c},${p.r}@${p.lift.toFixed(2)}-${p.click.toFixed(2)}`).join(" "));
console.log("weed", JSON.stringify(weedHits.map(([a, b]) => [a.toFixed(2), b])));
