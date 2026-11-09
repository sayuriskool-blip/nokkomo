// "Pie lattice" ASMR mix + shared timing. Run from the project folder:  node tools/make-audio.mjs
// Writes assets/audio/asmr.wav (9.0 s, stereo) and assets/timing.js (window.T). index.html animates every
// visible hit (strip peel-back, strip pat, flop-back slap, crumb, desert puff/rustle, bottle tok, mint, bubble pop,
// crimp notch, glint, reset ripple) at exactly these times, so picture and sound come from one list.
import * as A from "../../_shared/tools/asmr.mjs";

A.seedRand(2311);
const DUR = 9.0;
const tr = A.track(DUR);
const SR = A.SR;

// ---------------------------------------------------------------- geometry shared with index.html (stage px)
const PX = 540, PY = 1325;           // pie centre
const R = 180, RF = 150, RC = 165;   // crust rim outer radius, filling radius, lattice clip radius
const N = 8, P = 38, W = 24;         // 8 x 8 lattice, strip pitch, strip width
const off = (k) => (k - (N - 1) / 2) * P;
const CE = 1150;                     // the counter's back edge: the cast stands behind it
const G = { x: 270, top: 860, scale: 0.64 }, NK_ = { x: 810, top: 856, scale: 0.52 };
const BEAK = [806, 1046];
const BOT = { w: 76, x0: 300, b0: 1300, x1: 765, b1: 1250 }; // bottle centre x / bottom y, before and after the pass

// ---------------------------------------------------------------- camera (same keyframes drive #stage in index.html)
// cam = [cx, cy, s, sy]: stage point (cx,cy) shows at screen (540, sy) at zoom s
const CAM0 = [540, 1325, 2.2, 1060];
const MED = [540, 1150, 1.25, 990];
const cams = [
  [0, 1.95, [540, 1325, 2.32, 1060], "sine.inOut"],   // close on the pie, slow drift in
  [1.95, 0.55, MED, "power2.inOut"],                   // pull back: Grandma's kitchen
  [3.08, 0.3, [810, 1034, 2.2, 1015], "power3.out"],   // push in on Noki's dry mouth
  [3.38, 1.0, [810, 1036, 2.3, 1015], "none"],
  [4.38, 0.24, MED, "power3.inOut"],                   // back out for the bottle pass
  [8.5, 0.42, CAM0, "power3.inOut"],                   // loop back (NK.loopBack in index.html)
];
const EASE = {
  none: (p) => p,
  "sine.inOut": (p) => -(Math.cos(Math.PI * p) - 1) / 2,
  "power2.inOut": (p) => (p < 0.5 ? 2 * p * p : 1 - (-2 * p + 2) ** 2 / 2),
  "power3.inOut": (p) => (p < 0.5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2),
  "power2.out": (p) => 1 - (1 - p) ** 2,
  "power3.out": (p) => 1 - (1 - p) ** 3,
};
const xys = ([cx, cy, s, sy]) => ({ s, x: 540 - s * cx, y: sy - s * cy });
function camAt(t) {
  let cur = xys(CAM0);
  for (const [t0, d, to, e] of cams) {
    if (t < t0) break;
    const g = xys(to), p = Math.min(1, (t - t0) / d), k = EASE[e](p);
    cur = { s: cur.s + (g.s - cur.s) * k, x: cur.x + (g.x - cur.x) * k, y: cur.y + (g.y - cur.y) * k };
  }
  return cur;
}
const clamp = (v, a = -0.85, b = 0.85) => Math.max(a, Math.min(b, v));
const panX = (x, t) => { const c = camAt(t); return clamp(((c.x + c.s * x - 540) / 540) * 0.85); };

// ---------------------------------------------------------------- sound helpers built from the kit's primitives
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
function norm(x) { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p > 0) for (let i = 0; i < x.length; i++) x[i] /= p; return x; }
function add(out, src, t, v = 1) { const s0 = Math.round(t * SR); for (let i = 0; i < src.length && s0 + i < out.length; i++) out[s0 + i] += src[i] * v; }
const hp = (x, f) => A.biquad(x, "hp", f);
const lp = (x, f) => A.biquad(x, "lp", f);
function pitch(x, f) {
  const n = Math.floor(x.length / f), y = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i * f, i0 = Math.floor(p), fr = p - i0; y[i] = x[i0] * (1 - fr) + (x[i0 + 1] || 0) * fr; }
  return y;
}
// soft dough pat: low-passed noise thump + a sagging low sine + a tiny sticky tick + a breath of flour
function pat({ len = 0.14, f = 112, cut = 430, sticky = 0.14 } = {}) {
  const n = Math.round(len * SR), body = lp(noise(n), cut), air = hp(noise(n), 3200), out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const s = i / SR, a = Math.min(1, s / 0.003);
    out[i] = body[i] * 3.2 * a * Math.exp(-s / 0.026) + Math.sin(2 * Math.PI * f * s * (1 - 0.25 * s / len)) * a * Math.exp(-s / 0.03) * 0.75
      + air[i] * 0.07 * a * Math.exp(-s / 0.045);
  }
  add(out, A.tick({ freq: A.rr(2300, 2900), ring: 0.003, body: 0.04, bright: 0.25 }), 0.005, sticky);
  return norm(out);
}
// sticky peel as a strip lifts off the filling: an upward-sweeping band-passed burst + a few tacky crackles
function peel({ len = 0.075, f0 = 650, f1 = 2600 } = {}) {
  const n = Math.round((len + 0.02) * SR), nl = Math.round(len * SR);
  const sw = A.biquad(noise(n), "bp", (i) => f0 * Math.pow(f1 / f0, Math.min(1, i / nl)), 1.4), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / nl; out[i] = sw[i] * Math.min(1, p * 6) * Math.max(0, 1 - p) ** 1.5; }
  add(out, hp(A.crunch({ len: 0.04, squeak: 0, low: 0, grains: 900 }), 2400), 0.01, 0.25);
  return norm(out);
}
// soft dough slap as a folded strip flops back flat: band-passed noise decay + low thump + a tiny click
function slap({ f = 1500 } = {}) {
  const n = Math.round(0.09 * SR), b = A.biquad(noise(n), "bp", f, 1.1), l = lp(noise(n), 260), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const s = i / SR, a = Math.min(1, s / 0.0015); out[i] = b[i] * 1.6 * a * Math.exp(-s / 0.012) + l[i] * 2.6 * a * Math.exp(-s / 0.02); }
  add(out, A.tick({ freq: A.rr(3000, 3600), ring: 0.002, body: 0, bright: 0.5 }), 0, 0.12);
  return norm(out);
}
// crimp: a crisp click-pinch (fork tines pressing the crust) with a little squish
function crimp(freq) {
  const out = new Float32Array(Math.round(0.08 * SR));
  add(out, A.tick({ freq, ring: 0.005, body: 0.32, bright: 0.45 }), 0, 1);
  const sq = lp(noise(Math.round(0.03 * SR)), 700);
  for (let i = 0; i < sq.length; i++) sq[i] *= Math.exp(-i / SR / 0.008);
  add(out, sq, 0.002, 0.9);
  return norm(out);
}
// dry crumbly crust bits
const crumb = (len = 0.08, grains = 1300) => hp(A.crunch({ len, squeak: 0, low: 0.12, grains }), 1400);
// soft dusty "pff"
function puff(len = 0.28) {
  const y = lp(hp(noise(Math.round(len * SR)), 180), 900);
  for (let i = 0; i < y.length; i++) { const s = i / SR; y[i] *= Math.min(1, s / 0.015) * Math.exp(-s / (len * 0.35)); }
  return norm(y);
}
const rustle = ({ len = 0.09, grains = 1000 } = {}) => hp(A.crunch({ len, squeak: 0, low: 0.05, grains }), 1400);
function thunk(f = 140, len = 0.12) {
  const n = Math.round(len * SR), l = lp(noise(n), 420), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const s = i / SR; out[i] = (Math.sin(2 * Math.PI * f * s) * 0.8 + l[i] * 2.2) * Math.exp(-s / 0.03) * Math.min(1, s / 0.002); }
  return norm(out);
}

// ================================================================= 1. HOOK: weaving the lattice (frame 0 = row 3 landing)
// Rows 0-2 are already woven at frame 0. For each row r: the vertical strips that go OVER it (i + r even) peel back
// in a ripple, the new horizontal strip is lowered on with a soft pat at L, then the folded strips flop back with slaps.
// The cycle tightens (k) so the weave speeds up; row 7 (the last strip) waits until after the mint.
const ROWS = [
  { r: 3, L: 0.0, k: 1.0 },
  { r: 4, L: 0.62, k: 0.95 },
  { r: 5, L: 1.13, k: 0.82 },
  { r: 6, L: 1.55, k: 0.7 },
  { r: 7, L: 6.02, k: 0.65 },
];
const overCols = (r) => [...Array(N).keys()].filter((i) => (i + r) % 2 === 0);
ROWS.forEach((row) => {
  const cs = overCols(row.r), order = row.r % 2 === 0 ? cs : [...cs].reverse(); // the ripple alternates direction
  row.desc = 0.14 * row.k;
  row.lift = order.map((i, j) => ({ i, t: row.L - 0.3 * row.k + j * 0.04 * row.k, d: 0.11 * row.k }));
  row.drop = order.map((i, j) => ({ i, t: row.L + 0.07 * row.k + j * 0.04 * row.k, d: 0.1 * row.k }));
  const pf = 1 + 0.035 * (row.r - 3) + A.rr(-0.01, 0.01);                 // each row a touch higher
  row.lift.forEach(({ i, t }) => { if (t >= 0) A.mix(tr, pitch(peel({ len: A.rr(0.065, 0.085) }), pf * A.rr(0.96, 1.04)), t, A.rr(0.26, 0.32), panX(PX + off(i), t)); });
  A.mix(tr, pitch(pat({ len: A.rr(0.13, 0.16), f: A.rr(104, 120), cut: A.rr(380, 470) }), pf), row.L, A.rr(0.86, 0.94), 0);
  row.drop.forEach(({ i, t, d }) => A.mix(tr, pitch(slap({ f: A.rr(1300, 1750) }), pf * A.rr(0.96, 1.04)), t + d, A.rr(0.44, 0.52), panX(PX + off(i), t + d)));
});

// ================================================================= 2. pull back; the cast pops up once their whole heads fit
let tRise = 2.5;
for (let t = 1.95; t <= 2.5; t += 1 / 120) {
  const c = camAt(t), X = (x) => c.x + c.s * x, Y = (y) => c.y + c.s * y;
  if (X(G.x - 155) >= 4 && X(NK_.x + 132) <= 1076 && Y(Math.min(G.top, NK_.top)) >= 590) { tRise = t; break; }
}

// ================================================================= 3. Noki sneaks a dry crust scrap, his mouth dries out (desert)
const SCRAP = [868, 1190];
const lean = 2.7, scrapGo = 2.74, scrapIn = 2.88, chews = [3.0, 3.11];
A.mix(tr, crumb(0.05, 900), scrapGo, 0.25, panX(SCRAP[0], scrapGo));                       // plucked off the counter
A.mix(tr, crumb(0.09, 1400), scrapIn, 0.6, panX(BEAK[0], scrapIn));                         // the crunch
A.mix(tr, puff(0.2), scrapIn + 0.01, 0.35, panX(BEAK[0], scrapIn));                         // a puff of flour
chews.forEach((t, i) => A.mix(tr, crumb(0.06, 1100 - i * 200), t, 0.38 - i * 0.08, panX(BEAK[0], t)));
const tired = 3.2, dry = 3.42, parched = 3.78;
A.mix(tr, hp(A.crunch({ len: 0.09, squeak: 0, low: 0, grains: 900 }), 2200), dry, 0.34, 0);     // dry tongue crackle
A.mix(tr, hp(A.crunch({ len: 0.1, squeak: 0, low: 0, grains: 800 }), 1900), parched, 0.34, 0);
const sand0 = 3.3;                                                                            // sand rises behind him
A.mix(tr, A.swish({ len: 1.25, freq: 1300 }), sand0, 0.18, 0);
A.mix(tr, hp(A.crunch({ len: 1.1, squeak: 0, low: 0, grains: 60 }), 2500), sand0 + 0.1, 0.11, -0.2);
const puffs = [3.55, 3.9, 4.2];                                                               // flour-dust puffs from the beak
puffs.forEach((t) => { A.mix(tr, puff(A.rr(0.26, 0.32)), t, 0.7, -0.35); A.mix(tr, puff(A.rr(0.26, 0.32)), t + 0.05, 0.7, 0.35); });
const cactus = 3.64, CACT = [990, 1235];                                                    // a tiny cactus pops up by the rolling pin
A.mix(tr, A.plip({ freq: 360, len: 0.09 }), cactus, 0.4, panX(CACT[0], cactus));
A.mix(tr, A.tick({ freq: 1500, ring: 0.004, body: 0.4, bright: 0.2 }), cactus, 0.18, panX(CACT[0], cactus));
const weed = { t0: 3.68, x0: 1180, t1: 4.36, x1: 600, y: 1205, bounces: [3.84, 4.0, 4.16, 4.31] }; // tumbleweed across the counter
const weedX = (t) => weed.x0 + ((weed.x1 - weed.x0) * (t - weed.t0)) / (weed.t1 - weed.t0);
weed.bounces.forEach((t, i) => A.mix(tr, rustle({ len: A.rr(0.07, 0.1), grains: A.rr(900, 1200) }), t, 0.6 - i * 0.04, panX(weedX(t), t)));

// ================================================================= 4. Grandma passes the Strawberry bottle; a mint flips into his beak
const gLean = 4.42, bottleGo = 4.48, bottleLand = 4.74, mintGo = 4.8, mintLand = 5.04;
A.mix(tr, A.swish({ len: 0.24, freq: 1800 }), bottleGo, 0.12, panX(480, bottleGo + 0.12));
A.mix(tr, thunk(150, 0.12), bottleLand, 0.45, panX(BOT.x1, bottleLand));
A.mix(tr, A.tick({ freq: 850, ring: 0.012, body: 0.9, bright: 0.1 }), bottleLand, 0.3, panX(BOT.x1, bottleLand));
A.mix(tr, A.tick({ freq: 4200, ring: 0.008, body: 0.1 }), mintGo, 0.32, panX(BOT.x1, mintGo));
A.mix(tr, A.tick({ freq: 2700, ring: 0.02, body: 0.55 }), mintLand, 0.7, panX(BEAK[0], mintLand));

// ================================================================= 5. WOW 5.1: fizz; 12 bubbles leave his beak and pop up a pentatonic scale
const wow = 5.1, FZ = DUR - (wow - 0.02);
A.mix(tr, A.fizz(FZ, { density: 620, hiss: 0.12, env: (p) => {
  const s = p * FZ, a = Math.min(1, s / 0.12);
  return a * (s < 0.5 ? 1 : s < 2.0 ? 1 - 0.6 * ((s - 0.5) / 1.5) : 0.4 - 0.3 * ((s - 2.0) / (FZ - 2.0)));
} }), wow - 0.02, 0.48, 0.25);
A.mix(tr, A.fizz(0.7, { density: 2200, hiss: 0.2, env: (p) => Math.min(1, p * 20) * (1 - p) ** 1.5 }), wow - 0.02, 0.5, 0.3);
const PENTA = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26];
const pops = PENTA.map((st, i) => {
  const u = i / (PENTA.length - 1);
  const x = 670 - 220 * u, y = 990 - 140 * Math.sin(Math.PI * u) + (i % 2 ? 10 : -6); // between the two heads, below the caption band
  const pop = 5.32 + i * 0.046;
  A.mix(tr, A.plip({ freq: 600 * Math.pow(2, st / 12), len: 0.05 }), pop, 0.4 + i * 0.006, panX(x, pop));
  return { x, y, pop };
});

// ================================================================= 6. the last strip, then Grandma crimps the whole edge
// 24 notches clockwise from the top, the clicks speeding up and rising in pitch; the last one closes the circle.
const NOTCH = 24, crimp0 = 6.27;
const crimps = [];
let tc = crimp0;
for (let k = 0; k < NOTCH; k++) {
  const a = -90 + (k * 360) / NOTCH;
  crimps.push({ t: tc, a });
  const x = PX + 166 * Math.cos((a * Math.PI) / 180);
  const last = k === NOTCH - 1;
  A.mix(tr, crimp((1900 + 1000 * (k / (NOTCH - 1))) * A.rr(0.97, 1.03)), tc, last ? 0.85 : A.rr(0.5, 0.58), panX(x, tc));
  if (last) {
    A.mix(tr, A.tick({ freq: 3000, ring: 0.014, body: 0.7, bright: 0.5 }), tc + 0.004, 0.55, 0);
    A.mix(tr, pat({ len: 0.12, f: 130 }), tc, 0.55, 0);
  }
  tc += 0.042 - 0.016 * (k / (NOTCH - 2));
}
const crimpDone = crimps[NOTCH - 1].t;
const gLaugh = crimpDone;
// a sugar sparkle sweeps across the finished pie: a soft chime and quiet ticks on each glint
const sweep = crimpDone + 0.06, sweepDur = 0.34;
A.mix(tr, A.chime(91, { len: 1.0 }), sweep, 0.1, 0);
const stars = [[-110, -60], [-60, 40], [-10, -100], [40, 70], [90, -20], [120, 60]].map(([dx, dy], i) => {
  const t = sweep + 0.05 + i * 0.05;
  A.mix(tr, A.tick({ freq: 5200 + i * 260, ring: 0.012, body: 0.02, bright: 0.9 }), t, 0.13, panX(PX + dx, t));
  return { x: PX + dx, y: PY + dy, t };
});

// ================================================================= 7. hold: a few fizz bubbles rise off Noki; glints run over the lattice
const tail = [7.62, 7.98, 8.3].map((t, i) => ({ t, x: PX + [-50, 40, -10][i] })); // rising off the finished pie
tail.forEach((b, i) => A.mix(tr, A.plip({ freq: 1300 + i * 110, len: 0.04 }), b.t, 0.1, panX(b.x, b.t)));
const glints = [{ t: 7.82, x: PX - 60, y: PY - 50 }, { t: 8.16, x: PX + 70, y: PY + 40 }];
glints.forEach((g, i) => A.mix(tr, A.tick({ freq: 5600 + i * 400, ring: 0.012, body: 0.02, bright: 0.9 }), g.t, 0.12, panX(g.x, g.t)));

// ================================================================= 8. LOOP BACK 8.5-9.0: the second half peels back off in a ripple
// rows 7..4 lift off, the crimps unzip, row 3 lifts, the odd strips fold back, and row 3 is lowered again so it lands
// on frame 0 (its pat is the hook's first hit).
const off0 = 8.5;
const rowOff = [7, 6, 5, 4].map((r, j) => ({ r, t: off0 + 0.02 + j * 0.05 }));
rowOff.forEach(({ t }, j) => A.mix(tr, pitch(peel({ len: 0.07 }), 1.12 - j * 0.03), t, 0.26, panX(PX, t)));
const unzip = crimps.map((c, k) => ({ k, t: off0 + ((NOTCH - 1 - k) / (NOTCH - 1)) * 0.18 }));
unzip.forEach(({ k, t }) => { if (k % 3 === 0) A.mix(tr, A.tick({ freq: 2600 + k * 20, ring: 0.003, body: 0.05, bright: 0.4 }), t, 0.07, panX(PX + 166 * Math.cos((crimps[k].a * Math.PI) / 180), t)); });
A.mix(tr, A.swish({ len: 0.22, freq: 3800 }), off0, 0.12, 0);
const row3Lift = 8.72;
A.mix(tr, peel({ len: 0.08 }), row3Lift, 0.24, 0);
const folds = [...overCols(3)].map((i, j) => ({ i, t: 8.76 + j * 0.035, d: 0.09 }));
folds.forEach(({ i, t }) => A.mix(tr, pitch(peel({ len: 0.07 }), A.rr(0.98, 1.06)), t, 0.28, panX(PX + off(i), t)));
const relay = 8.82;                                       // row 3 lowered again, touching down at 9.0 = frame 0
A.mix(tr, A.swish({ len: 0.18, freq: 900 }), relay, 0.07, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  geo: { PX, PY, R, RF, RC, N, P, W, CE, G, NK: NK_, BEAK, BOT, SCRAP, CACT },
  cam0: CAM0, cams: cams.filter((c) => c[0] < 8.5),
  rows: ROWS, tRise, lean, scrapGo, scrapIn, chews, tired, dry, parched, sand0, puffs, cactus, weed,
  gLean, bottleGo, bottleLand, mintGo, mintLand, wow, pops, crimps, crimpDone, gLaugh, sweep, sweepDur, stars, tail, glints,
  off0, rowOff, unzip, row3Lift, folds, relay,
});
console.log("tRise", tRise.toFixed(3), "crimpDone", crimpDone.toFixed(3));
console.log("rows", ROWS.map((r) => `${r.r}@${r.L} lift ${r.lift[0].t.toFixed(2)} drops end ${(r.drop.at(-1).t + r.drop.at(-1).d).toFixed(2)}`).join(" | "));
