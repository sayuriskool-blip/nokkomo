// Bubble wrap: the sheet's bubble grid, the snake path, every pop time, the camera and the ASMR soundtrack in one place,
// so each pop in assets/audio/asmr.wav lands on the exact frame its bubble bursts on screen.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9, SR = A.SR;

// ------------------------------------------------------------------ geometry (stage px, 1080x1920)
// 8 rows of bubbles on the floor (row 0 = far edge, by the characters' feet). Even rows 14, odd rows 13 (hex offset).
const ROWS = 8, X0 = 175, PX = 58, Y0 = 1160, PY = 38, RX = 24, RY = 18;
const bubbles = [];
for (let r = 0; r < ROWS; r++) {
  const n = r % 2 ? 13 : 14;
  for (let c = 0; c < n; c++) bubbles.push({ x: X0 + c * PX + (r % 2) * (PX / 2), y: Y0 + r * PY, r, c });
}
const at = (r, c) => bubbles.findIndex((b) => b.r === r && b.c === c);
const rowLen = (r) => (r % 2 ? 13 : 14);
// the snake: row 7 left->right, row 6 right->left, row 5 left->right, row 4 right->left (boustrophedon, bottom up)
const snake = [];
for (let r = 7, dir = 1; r >= 4; r--, dir = -dir) {
  const n = rowLen(r);
  for (let k = 0; k < n; k++) snake.push(at(r, dir > 0 ? k : n - 1 - k));
}
const PRE = 13 + 14 + 5;            // popped at frame 0: rows 7 and 6 and the first five of row 5
const HEAD = snake[PRE];             // the bubble being pressed at frame 0 (pops at T0)
const FINAL = at(0, 13);             // the last (bigger) bubble: far right of row 0, in front of Noki

// ------------------------------------------------------------------ cast
const GPA = { x: 335, foot: 1100, scale: 0.6 };
const NOKI = { x: 810, foot: 1108, scale: 0.52 };
const NH = (731 - 20) * NOKI.scale, NTOP = NOKI.foot - NH;            // Noki painted height / top
const BEAK = [NOKI.x, Math.round(NTOP + 0.49 * NH)];
const GH = (756 - 9) * GPA.scale, GTOP = GPA.foot - GH;               // grandpa-front

// ------------------------------------------------------------------ camera (same function runs in index.html)
// shot = [scale, focusX, focusY, screenX, screenY]: stage point (focus) lands on screen point
const CAM = {
  keys: [
    [0.0, [2.0, 560, 1290, 540, 1176]],     // HOOK: close on the snake's head
    [0.85, [2.04, 640, 1290, 540, 1176]],   // creeping after the head
    [1.6, [1.06, 540, 1062, 540, 1080]],    // WIDE: Grandpa, the box, Noki, the whole sheet
    [2.35, [1.06, 540, 1062, 540, 1080]],
    [2.75, [1.9, 810, 900, 540, 960]],      // FACE: push in on Noki drying out
    [3.55, [1.9, 810, 900, 540, 960]],
    [3.75, [2.0, 810, 905, 540, 975]],      // closer on parched
    [4.3, [2.0, 810, 905, 540, 975]],
    [4.55, [1.12, 530, 1040, 540, 1060]],   // MED: Grandpa slides the bottle over
    [5.75, [1.12, 530, 1040, 540, 1060]],
    [6.1, [1.06, 540, 1062, 540, 1080]],    // WIDE again for the final wave + payoff
    [7.05, [1.06, 540, 1062, 540, 1080]],
    [8.5, [1.09, 552, 1060, 540, 1080]],    // slow creep on the payoff (ends at 8.5; loop-back takes over)
  ],
};
const lerp = (a, b, u) => a + (b - a) * u;
const sm = (a, b, v) => { const u = Math.min(1, Math.max(0, (v - a) / (b - a))); return u * u * (3 - 2 * u); };
function shot([s, fx, fy, ax, ay]) {
  let x = ax - s * fx, y = ay - s * fy;
  x = Math.min(0, Math.max(1080 - 1080 * s, x)); y = Math.min(0, Math.max(1920 - 1920 * s, y));
  return [s, x, y];
}
function camAt(t) {
  const K = CAM.keys;
  if (t <= K[0][0]) return shot(K[0][1]);
  for (let i = 0; i < K.length - 1; i++) {
    const [t0, a] = K[i], [t1, b] = K[i + 1];
    if (t <= t1) { const u = sm(t0, t1, t), A0 = shot(a), B0 = shot(b); return [lerp(A0[0], B0[0], u), lerp(A0[1], B0[1], u), lerp(A0[2], B0[2], u)]; }
  }
  return shot(K[K.length - 1][1]);
}
const scr = (x, y, t) => { const c = camAt(t); return [c[1] + c[0] * x, c[2] + c[0] * y]; };
const pan = (x, t) => Math.max(-0.85, Math.min(0.85, ((scr(x, 0, t)[0] - 540) / 540) * 0.85));

// characters stay hidden during the close hook; each pops into shot once its whole head is on screen
// and below the caption band (caption 1 ends near screen y 625)
function riseTime(cx, top, h, halfW) {
  for (let t = 0.85; t < 1.7; t += 0.005) {
    const [l, tp] = scr(cx - halfW, top, t), [r, bt] = scr(cx + halfW, top + 0.45 * h, t);
    if (l >= 14 && r <= 1066 && tp >= 628 && bt <= 1900) return t;
  }
  return 1.6;
}
const RISE_G = riseTime(GPA.x, GTOP, GH, 0.3 * 582 * GPA.scale);
const RISE_N = riseTime(NOKI.x, NTOP, NH, 0.3 * 580 * NOKI.scale);

// ------------------------------------------------------------------ pop schedule
const pop = new Array(bubbles.length).fill(null);   // pop time per bubble (null = popped before frame 0)
const press = new Array(bubbles.length).fill(0);    // how long the press (squash) lasts before it bursts
// phase A (0 - 2.3): the snake keeps going, intervals shrink 0.30 -> 0.07 (rising pitch)
const T0 = 0.02, TA = 2.24, D0 = 0.3, D1 = 0.07, MA = 17;
const sumFor = (g) => { let s = 0; for (let i = 0; i < MA - 1; i++) s += D1 + (D0 - D1) * Math.pow(1 - i / (MA - 2), g); return s; };
let lo = 0.1, hi = 20;
for (let it = 0; it < 60; it++) { const mid = (lo + hi) / 2; if (sumFor(mid) > TA - T0) lo = mid; else hi = mid; }
const gamma = (lo + hi) / 2;
const popsA = [];
let t = T0;
for (let i = 0; i < MA; i++) {
  const b = snake[PRE + i];
  pop[b] = t; popsA.push(b);
  const gap = i < MA - 1 ? D1 + (D0 - D1) * Math.pow(1 - i / (MA - 2), gamma) : 0.07;
  press[b] = i === 0 ? 0 : Math.min(0.09, (pop[b] - (popsA.length > 1 ? pop[popsA[popsA.length - 2]] : 0)) * 0.5);
  if (i < MA - 1) t += gap;
}
// phase B (5.9 - 6.85): the rest of row 4, then rows 3..0 burst left -> right in four staggered lanes (a diagonal wave)
const RESUME = 5.9, popsB = [];
const rest4 = snake.slice(PRE + MA);
const gaps4 = [0, 0.075, 0.065, 0.056, 0.05];
t = RESUME;
rest4.forEach((b, i) => { t += gaps4[i] || 0.05; pop[b] = t; press[b] = 0.035; popsB.push(b); });
const LANE0 = 6.2, LANE_DT = 0.045, LANE_OFF = 0.035;
[3, 2, 1, 0].forEach((r, k) => {
  for (let c = 0; c < rowLen(r); c++) {
    const b = at(r, c);
    if (b === FINAL) continue;
    pop[b] = LANE0 + k * LANE_OFF + c * LANE_DT; press[b] = 0.022; popsB.push(b);
  }
});
const LAST_LANE = Math.max(...popsB.map((b) => pop[b]));
const WIND = 6.86, BIG = 7.02;                       // wind-up (flipper raised, the big bubble wobbles), then the big POP
pop[FINAL] = BIG; press[FINAL] = 0.06;

// ------------------------------------------------------------------ the dry-mouth beat (desert) + the fix
const TIRED = 2.3, DRY = 2.85, PARCH = 3.55;
const SAND = 2.9;                                    // dunes rise behind the cast, sand creeps over the sheet
const PUFFS = [3.05, 3.4, 3.75, 4.08];               // dust from the dry beak (both sides)
const CACTUS = 3.2, CACTUS_XY = [640, 1182];         // a tiny cactus sprouts between the bubbles of row 0/1
const CRACKS = [3.42, 3.53, 3.64], CRACK_X = [600, 760, 960];
const WEED0 = 3.72, WEED1 = 4.4, WX0 = 1130, WX1 = 470; // tumbleweed rolls right -> left along the floor at Noki's feet
const weedHits = [1010, 880, 750, 620, 500].map((x) => [WEED0 + ((WX0 - x) / (WX0 - WX1)) * (WEED1 - WEED0), x]);
// the fix: the lemon bottle hops out of grandpa's care-package box, he slides it over, a mint flips into the beak
const BW = 92, BH = BW * 1.752;
const BOX = { x: 20, y: 950, w: 180, h: 150 };
const BOT_UP = 4.46, BOT_LAND = 4.62, SLIDE0 = 4.64, SLIDE1 = 4.84, MPOP = 4.87, GULP = 5.04, WOW = 5.1, CLEAR = 5.1;
const BOT_FROM = [110, 1112], BOT_LAND_X = 250, BOT_X = 596;   // bottle bottom-centre: out of the box -> floor -> beside Noki
const BOT_FOOT = 1112;
// fizz: nine bubbles float up around Noki's head and pop left -> right on a rising pentatonic scale
const SCALE = [69, 72, 74, 76, 79, 81, 84, 86, 88];
const plips = [];
let pt = 5.24;
for (let q = 0; q < 9; q++) {
  const a = ((210 + (120 * q) / 8) * Math.PI) / 180;
  plips.push([pt, Math.round(790 + 165 * Math.cos(a)), Math.round(860 + 165 * Math.sin(a)), 22 + ((q * 5) % 3) * 4]);
  pt += 0.078 - q * 0.002;
}
// payoff: a glint sweeps the flattened sheet; loop: bubbles re-inflate in a quick wave (reverse path order) 8.5 -> 8.86
const GLINT = [7.42, 7.5, 7.58, 7.66, 7.74];
const RESET0 = 8.5, RESET1 = 8.86;
const order = [...popsA, ...popsB, FINAL];                    // everything popped during the video, in pop order
const reinflate = {};
order.slice().reverse().forEach((b, i, arr) => { reinflate[b] = RESET0 + (i / (arr.length - 1)) * (RESET1 - RESET0); });

// ------------------------------------------------------------------ custom sounds (built from the kit's primitives)
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p > 0) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// one bubble-wrap pop: a sharp plastic crack (band + very high snap), a tiny low "thup" body and a breath of air
function bpop({ crack = 2600, body = 300, air = 0.35, len = 0.07, snap = 0.9, bodyDecay = 0.006 } = {}) {
  const n = Math.round(len * SR), w = noise(n), out = new Float32Array(n);
  const c = A.biquad(w, "bp", crack, 1.3), h = A.biquad(noise(n), "hp", 5200), a = A.biquad(noise(n), "bp", 1300, 0.6);
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const s = i / SR, att = Math.min(1, s * 6000);
    ph += (2 * Math.PI * body * (1 - 0.35 * Math.min(1, s / 0.02))) / SR;
    out[i] = att * (c[i] * 1.5 * Math.exp(-s / 0.0028) + h[i] * snap * Math.exp(-s / 0.0011)
      + Math.sin(ph) * 0.55 * Math.exp(-s / bodyDecay) + a[i] * air * Math.exp(-s / 0.02));
  }
  return norm(out);
}
// plastic crinkle as a bubble is pressed (very quiet, only on the slow early presses)
const crinkle = (len = 0.05) => norm(A.biquad(A.crunch({ len, squeak: 0, low: 0.02, grains: 900 }), "hp", 3000));
// soft dusty puff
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
// cardboard: box flap thump / scrape
function cardboard({ len = 0.09, freq = 700 } = {}) {
  const n = Math.round((len + 0.04) * SR), out = new Float32Array(n);
  const b = A.biquad(noise(n), "bp", freq, 0.9), l = A.biquad(noise(n), "lp", 260);
  for (let i = 0; i < n; i++) { const s = i / SR; out[i] = Math.min(1, s * 3000) * (b[i] * 1.3 * Math.exp(-s / (len * 0.3)) + l[i] * 3 * Math.exp(-s / 0.02)); }
  return norm(out);
}
// the bottle sliding across the floor: low friction swish that fades as it slows
function slide(len) {
  const n = Math.round(len * SR), b = A.biquad(noise(n), "bp", (i) => 900 - 300 * (i / n), 1.6), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n; out[i] = b[i] * Math.min(1, p * 30) * Math.pow(1 - p, 1.3); }
  return norm(out);
}
// re-inflation: air rushing back into the bubbles (a rising airy sweep)
function inflate(len) {
  const n = Math.round(len * SR), b = A.biquad(noise(n), "bp", (i) => 900 * Math.pow(3.2, i / n), 2.2), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n; out[i] = b[i] * Math.min(1, p * 6) * Math.pow(1 - p, 0.8); }
  return norm(out);
}

// ------------------------------------------------------------------ mix
A.seedRand(2222);
const tr = A.track(DUR);
// phase A: each pop rises in pitch as the snake speeds up; a quiet crinkle on the slow presses
popsA.forEach((b, i) => {
  const p = i / (MA - 1), B = bubbles[b], tp = pop[b];
  if (press[b] > 0.06) A.mix(tr, crinkle(A.rr(0.04, 0.06)), tp - press[b] * 0.8, 0.09, pan(B.x, tp));
  A.mix(tr, bpop({ crack: (2100 + 1500 * p) * A.rr(0.94, 1.06), body: (240 + 180 * p) * A.rr(0.92, 1.08), air: A.rr(0.25, 0.45), snap: A.rr(0.7, 1.0) }),
    tp, (0.8 + 0.1 * p) * A.rr(0.9, 1.05), pan(B.x, tp));
});
// phase B: resume, then the four-lane wave (a dense crackle sweeping left -> right)
popsB.forEach((b, i) => {
  const B = bubbles[b], tp = pop[b], lane = B.r <= 3;
  A.mix(tr, bpop({ crack: (lane ? 3000 + 300 * (3 - B.r) + 50 * B.c : 3400) * A.rr(0.92, 1.08), body: A.rr(330, 470), air: A.rr(0.2, 0.4), snap: A.rr(0.6, 1.0), len: 0.05 }),
    tp, (lane ? 0.46 : 0.78) * A.rr(0.85, 1.1), pan(B.x, tp));
});
// the big one: wobble creaks, then a deep crack + boomy thup + a long breath of air
A.mix(tr, crinkle(0.08), WIND + 0.02, 0.12, pan(bubbles[FINAL].x, WIND));
A.mix(tr, crinkle(0.06), BIG - 0.06, 0.16, pan(bubbles[FINAL].x, BIG));
A.mix(tr, bpop({ crack: 1700, body: 120, air: 0.9, len: 0.32, snap: 1.0, bodyDecay: 0.045 }), BIG, 1.25, pan(bubbles[FINAL].x, BIG));
A.mix(tr, bpop({ crack: 3200, body: 200, air: 0.5, len: 0.12, snap: 1.0 }), BIG + 0.003, 0.55, pan(bubbles[FINAL].x, BIG) * 0.6);
A.mix(tr, A.tink({ freq: 3136, len: 0.7 }), BIG + 0.05, 0.08, pan(bubbles[FINAL].x, BIG));

// the dry-mouth desert: dry tongue crackle, sand hiss, dust puffs, cactus sprout, cracks, tumbleweed
A.mix(tr, rustle(0.16), DRY, 0.3, pan(BEAK[0], DRY));
A.mix(tr, rustle(0.2), PARCH, 0.34, pan(BEAK[0], PARCH));
A.mix(tr, A.swish({ len: 1.5, freq: 1150 }), SAND, 0.15, -0.45);
A.mix(tr, A.swish({ len: 1.5, freq: 1500 }), SAND + 0.012, 0.15, 0.45);
PUFFS.forEach((tp) => {
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp, 0.55 * A.rr(0.9, 1.1), pan(BEAK[0] - 150, tp));
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp + 0.05, 0.55 * A.rr(0.9, 1.1), pan(BEAK[0] + 150, tp));
});
A.mix(tr, A.biquad(A.crunch({ len: 0.16, squeak: 0, low: 0.15, grains: 380 }), "hp", 900), CACTUS, 0.32, pan(CACTUS_XY[0], CACTUS));
A.mix(tr, A.plip({ freq: 520, len: 0.06 }), CACTUS + 0.2, 0.22, pan(CACTUS_XY[0], CACTUS));
CRACKS.forEach((tc, i) => A.mix(tr, crack(), tc, 0.6, pan(CRACK_X[i], tc)));
weedHits.forEach(([th, x]) => A.mix(tr, rustle(A.rr(0.1, 0.15)), th, 0.55 * A.rr(0.9, 1.1), pan(x, th)));

// the fix: bottle hops out of the cardboard box, lands, slides, stops beside Noki; mint out of the cap, into the beak
A.mix(tr, cardboard({ len: 0.1, freq: 650 }), BOT_UP, 0.4, pan(BOT_FROM[0], BOT_UP));
A.mix(tr, A.rattle({ n: 5, len: 0.12, freq: 3200 }), BOT_UP + 0.02, 0.2, pan(BOT_FROM[0], BOT_UP));
A.mix(tr, A.tick({ freq: 1400, ring: 0.03, body: 0.9, bright: 0.3 }), BOT_LAND, 0.55, pan(BOT_LAND_X, BOT_LAND));
A.mix(tr, slide(SLIDE1 - SLIDE0 + 0.04), SLIDE0, 0.3, pan((BOT_LAND_X + BOT_X) / 2, SLIDE0 + 0.1));
A.mix(tr, A.rattle({ n: 4, len: 0.1, freq: 3400 }), SLIDE1 - 0.01, 0.16, pan(BOT_X, SLIDE1));
A.mix(tr, A.tick({ freq: 1700, ring: 0.02, body: 0.6, bright: 0.3 }), SLIDE1, 0.32, pan(BOT_X, SLIDE1));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), MPOP, 0.38, pan(BOT_X, MPOP));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.42, pan(BEAK[0], GULP));
// WOW: fizz crackle swell (two decorrelated layers) + plips rising left -> right as each fizz bubble pops
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.2, { density: 950, hiss: 0.12, env: swell }), WOW, 0.38, -0.45);
A.mix(tr, A.fizz(2.2, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.38, 0.45);
plips.forEach(([tp, x], q) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[q]) * 0.72, len: 0.055 }), tp, 0.5 + 0.015 * q, pan(x, tp)));
// payoff: glint ticks over the flattened sheet, a quiet fizz tail
GLINT.forEach((tg, i) => A.mix(tr, A.tick({ freq: 4400 + i * 260, ring: 0.02, body: 0.05, bright: 0.5 }), tg, 0.11 + 0.02 * i, pan(250 + i * 160, tg)));
A.mix(tr, A.tink({ freq: 3520, len: 0.6 }), GLINT[4] + 0.02, 0.09, pan(900, GLINT[4]));
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(1.5, { density: 240, hiss: 0.07, env: tail }), 7.0, 0.2, -0.3);
A.mix(tr, A.fizz(1.5, { density: 240, hiss: 0.07, env: tail }), 7.0, 0.2, 0.3);
// loop: air rushes back into every bubble (rising sweep + soft little plastic ticks), done before the hook's first pop
A.mix(tr, inflate(RESET1 - RESET0 + 0.02), RESET0, 0.22, 0.2);
A.mix(tr, inflate(RESET1 - RESET0 + 0.02), RESET0 + 0.006, 0.22, -0.2);
for (let k = 0; k < 12; k++) {
  const tk = RESET0 + 0.03 + k * 0.027;
  A.mix(tr, A.tick({ freq: A.rr(3000, 4200) * (1 + k * 0.03), ring: 0.006, body: 0.05, bright: 0.6 }), tk, 0.05 + 0.004 * k, A.rr(-0.5, 0.5));
}
// a very soft bed (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR, [60, 67, 72, 76], { air: 0.05, attack: 1.2, release: 0.4 }), 0, 0.04, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  rx: RX, ry: RY, bubbles: bubbles.map((b) => [b.x, b.y, b.r, b.c]), snake, pre: PRE, head: HEAD, final: FINAL,
  pop, press, popsA, popsB, lastLane: LAST_LANE, wind: WIND, big: BIG, resume: RESUME,
  gpa: GPA, noki: NOKI, beak: BEAK, riseG: RISE_G, riseN: RISE_N, cam: CAM,
  tired: TIRED, dry: DRY, parch: PARCH, sand: SAND, puffs: PUFFS, cactus: CACTUS, cactusXY: CACTUS_XY,
  cracks: CRACKS, crackX: CRACK_X, weed: [WEED0, WEED1, WX0, WX1], weedHits,
  box: BOX, bw: BW, botUp: BOT_UP, botLand: BOT_LAND, slide0: SLIDE0, slide1: SLIDE1, mpop: MPOP, gulp: GULP, wow: WOW, clear: CLEAR,
  botFrom: BOT_FROM, botLandX: BOT_LAND_X, botX: BOT_X, botFoot: BOT_FOOT, plips, glint: GLINT, reinflate,
});
console.log(`bubbles ${bubbles.length}, pre ${PRE}, phase A ${MA} (gamma ${gamma.toFixed(2)}), phase B ${popsB.length}, last lane ${LAST_LANE.toFixed(3)}, big ${BIG}`);
console.log("A", popsA.map((b) => pop[b].toFixed(2)).join(" "));
console.log("rise G", RISE_G.toFixed(3), "N", RISE_N.toFixed(3), "beak", BEAK, "head", HEAD, bubbles[HEAD]);
