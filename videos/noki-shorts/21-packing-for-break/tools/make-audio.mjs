// Packing for break: the suitcase grid, every drop/lock/zip time, the camera and the ASMR soundtrack in one place,
// so each thud and click in assets/audio/asmr.wav lands on the exact frame its piece locks into its gap.
//   node tools/make-audio.mjs   (from the project folder; re-run after any timing/geometry change)
// Writes assets/audio/asmr.wav (9.0 s stereo) and assets/timing.js (window.T).
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9, SR = A.SR;
A.seedRand(2121);

// ------------------------------------------------------------------ geometry (stage px, 1080x1920)
const CELL = 44, COLS = 10, ROWS = 7, GX = 450, GY = 1072; // the packing grid inside the suitcase (x 450-890, y 1072-1380)
const SPAWN = GY - 12;                                        // pieces appear with their bottom here (just above the well) and fall in
const NOKI = { x: 222, foot: 1482, scale: 0.7 };
const BEAK = [222, 1226];
const BOTTLE = { x: 940, y: 1248, w: 84 };

// pieces: cells are [col, row] with row 0 at the bottom of the case. lock = null: already packed at frame 0
// phase 1 (0.05-2.12) locks get faster and faster; phase 2 (after the fizz) fills the last gaps, the T-shirt last
const L1 = [0.05, 0.47, 0.83, 1.14, 1.41, 1.64, 1.83, 1.99, 2.12];
const L2 = [6.05, 6.27, 6.52];
const P = [
  { id: "sweater1", type: "sweater", color: "#ff8fb1", cells: [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1]] },
  { id: "book1", type: "book", color: "#e8505b", cells: [[3, 0], [4, 0], [3, 1], [4, 1], [3, 2], [4, 2]] },
  { id: "jeans1", type: "jeans", color: "#4f7fd6", cells: [[5, 0], [6, 0], [7, 0], [8, 0]] },
  { id: "towel1", type: "towel", color: "#ffd23f", cells: [[9, 0], [9, 1], [9, 2], [9, 3]] },
  { id: "sweater2", type: "sweater", color: "#6fd38f", cells: [[5, 1], [6, 1], [7, 1], [8, 1], [5, 2], [6, 2], [7, 2], [8, 2]] },
  { id: "pouch", type: "pouch", color: "#b58be8", cells: [[0, 2], [1, 2], [2, 2]] },
  { id: "sock0", type: "sock", color: "#ff9ec4", cells: [[0, 3]] },
  { id: "tee1", type: "tee", color: "#ffa64d", cells: [[5, 3], [6, 3], [5, 4], [6, 4]] },
  // phase 1
  { id: "book2", type: "book", color: "#3fb6a8", cells: [[7, 3], [8, 3], [7, 4], [8, 4]], lock: L1[0] },
  { id: "scarf", type: "scarf", color: "#ff7a5c", cells: [[1, 3], [2, 3], [3, 3], [4, 3]], lock: L1[1] },
  { id: "sock1", type: "sock", color: "#8cc8ff", cells: [[9, 4]], lock: L1[2] },
  { id: "shoeL", type: "shoeL", color: "#f7f7f7", cells: [[0, 4], [1, 4], [0, 5]], lock: L1[3] },
  { id: "tee2", type: "tee", color: "#8ccbff", cells: [[5, 5], [6, 5], [5, 6], [6, 6]], lock: L1[4] },
  { id: "shoeR", type: "shoeR", color: "#f7f7f7", cells: [[2, 4], [3, 4], [3, 5]], lock: L1[5] },
  { id: "sock2", type: "sock", color: "#ffe066", cells: [[7, 5]], lock: L1[6] },
  { id: "socks", type: "socks", color: "#ff9ec4", cells: [[1, 5], [2, 5]], lock: L1[7] },
  { id: "sock3", type: "sock", color: "#7fdc9a", cells: [[9, 5]], lock: L1[8] },
  // phase 2: an I-piece down the 3-deep shaft, jeans across the top, and the T-shirt into the T-shaped hole
  { id: "towel2", type: "towel", color: "#ffb347", cells: [[4, 4], [4, 5], [4, 6]], lock: L2[0] },
  { id: "jeans2", type: "jeans", color: "#86aeea", cells: [[0, 6], [1, 6], [2, 6], [3, 6]], lock: L2[1] },
  { id: "tshirt", type: "tshirt", color: "#9b6bd6", cells: [[7, 6], [8, 6], [9, 6], [8, 5]], lock: L2[2] },
];
// sanity: exact tiling of the 10x7 grid, gravity-valid drop order
{
  const seen = new Set();
  P.forEach((p) => p.cells.forEach(([c, r]) => { const k = c + "," + r; if (seen.has(k)) throw new Error("overlap " + k + " " + p.id); seen.add(k); }));
  if (seen.size !== COLS * ROWS) throw new Error("grid not full: " + seen.size);
  const filled = new Set(P.filter((p) => p.lock == null).flatMap((p) => p.cells.map(([c, r]) => c + "," + r)));
  P.filter((p) => p.lock != null).sort((a, b) => a.lock - b.lock).forEach((p) => {
    p.cells.forEach(([c, r]) => {
      for (let rr = r + 1; rr < ROWS; rr++) if (filled.has(c + "," + rr) && !p.cells.some(([c2, r2]) => c2 === c && r2 === rr)) throw new Error("blocked " + p.id);
    });
    const rests = p.cells.some(([c, r]) => r === 0 || filled.has(c + "," + (r - 1)));
    if (!rests) throw new Error("floats " + p.id);
    p.cells.forEach(([c, r]) => filled.add(c + "," + r));
  });
}
// fall: each piece starts with its bottom at SPAWN and falls (power2.in) to its slot
P.forEach((p) => {
  const rmin = Math.min(...p.cells.map((c) => c[1])), cmin = Math.min(...p.cells.map((c) => c[0])), cmax = Math.max(...p.cells.map((c) => c[0]));
  const rmax = Math.max(...p.cells.map((c) => c[1]));
  p.box = [GX + cmin * CELL, GY + (ROWS - 1 - rmax) * CELL, (cmax - cmin + 1) * CELL, (rmax - rmin + 1) * CELL];
  p.cx = p.box[0] + p.box[2] / 2;
  if (p.lock != null) {
    p.d = p.box[1] + p.box[3] - SPAWN;
    p.fall = Math.round(Math.min(0.34, Math.max(0.16, Math.sqrt(p.d) * 0.022)) * 1000) / 1000;
  }
});
// rows completed by each lock (for the glint)
const rowFull = (set, r) => { for (let c = 0; c < COLS; c++) if (!set.has(c + "," + r)) return false; return true; };
{
  const filled = new Set(P.filter((p) => p.lock == null).flatMap((p) => p.cells.map(([c, r]) => c + "," + r)));
  P.filter((p) => p.lock != null).sort((a, b) => a.lock - b.lock).forEach((p) => {
    const before = [...Array(ROWS).keys()].filter((r) => rowFull(filled, r));
    p.cells.forEach(([c, r]) => filled.add(c + "," + r));
    p.rows = [...Array(ROWS).keys()].filter((r) => rowFull(filled, r) && !before.includes(r));
  });
}

// ------------------------------------------------------------------ camera (same function runs in index.html)
const CAM = {
  hook: [2.05, 670, 1226, 540, 1060], hookCreep: 0.04,
  wide: [1.03, 527, 1200, 540, 1100],
  face: [1.72, 222, 1150, 382, 972],
  peak: [1.86, 222, 1150, 413, 960],
  t: { pull0: 0.75, pull1: 1.45, push0: 2.38, push1: 2.72, peak0: 3.5, peak1: 3.72, out0: 4.22, out1: 4.48, back0: 8.5, back1: 8.92 },
};
const lerp = (a, b, u) => a + (b - a) * u;
const sm = (a, b, v) => { const u = Math.min(1, Math.max(0, (v - a) / (b - a))); return u * u * (3 - 2 * u); };
const p3 = (a, b, v) => { const p = Math.min(1, Math.max(0, (v - a) / (b - a))); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
function shot([s, fx, fy, ax, ay]) {
  let x = ax - s * fx, y = ay - s * fy;
  x = Math.min(0, Math.max(1080 - 1080 * s, x)); y = Math.min(0, Math.max(1920 - 1920 * s, y));
  return [s, x, y];
}
const mix3 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
function camAt(t) {
  const C = CAM, k = C.t;
  const H0 = shot(C.hook), HOOK = shot([C.hook[0] + C.hookCreep * sm(0, k.pull0, t), ...C.hook.slice(1)]);
  const WIDE = shot(C.wide), FACE = shot(C.face), PEAK = shot(C.peak);
  if (t < k.push0) return mix3(HOOK, WIDE, sm(k.pull0, k.pull1, t));
  if (t < k.peak0) return mix3(WIDE, FACE, sm(k.push0, k.push1, t));
  if (t < k.out0) return mix3(FACE, PEAK, sm(k.peak0, k.peak1, t));
  if (t < k.back0) return mix3(PEAK, WIDE, sm(k.out0, k.out1, t));
  return mix3(WIDE, H0, p3(k.back0, k.back1, t));
}
const screenX = (x, t) => { const c = camAt(t); return c[1] + c[0] * x; };
const pan = (x, t) => Math.max(-0.85, Math.min(0.85, ((screenX(x, t) - 540) / 540) * 0.85));

// ------------------------------------------------------------------ the rest of the story
const WALK = { t0: 1.16, hops: [1.34, 1.52, 1.7], from: -420 };   // Noki waddles in from the left (side pose), 3 hops
const FRONT = 1.72, TIRED = 2.2, DRY = 2.38, PARCH = 3.5;
const HEAT = [0.9, 2.2];                                          // the wall heater glows up while the camera pulls back
const SAND = 2.45, SEPIA = 2.4;
const FLOW = [2.7, 4.4], FLOW_X = 516;                            // sand trickles out of the pink sweater's hem
const PUFFS = [2.62, 3.0, 3.38, 3.78, 4.12];
const CACTUS = 2.88, CACTUS_X = 505;
const WEED0 = 3.1, WEED1 = 4.05, WX0 = 640, WX1 = -140;          // tumbleweed bounces right -> left across the case, then rolls on behind Noki
const weedHits = [590, 515, 445].map((x) => [WEED0 + ((WX0 - x) / (WX0 - WX1)) * (WEED1 - WEED0), x]);
const BOT = 4.45, MPOP = 4.62, GULP = 5.03, WOW = 5.1;
const SCALE = [69, 72, 74, 76, 79, 81, 84];
const pops = [];
{ let pt = 5.3; for (let q = 0; q < 7; q++) { const u = q / 6; pops.push([Math.round(pt * 1000) / 1000, Math.round(480 + 380 * u), Math.round(960 - 70 * Math.sin(Math.PI * u)), 22 + ((q * 5) % 3) * 4]); pt += 0.09 - q * 0.004; } }
const LIDFOLD = 6.64, THUMP = 6.86;
const ZIP = [6.96, 7.5], ZCLICK = 7.52, WAVE = 7.56, GLINT = 7.62;
const SHELL = { x: 428, y: 1050, w: 484, h: 352 };
const ZPATH = [[14, 12], [14, 338], [470, 338], [470, 12]];       // zipper track in shell coords: down the left, along the front, up the right
const zipLen = ZPATH.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - ZPATH[i][0], p[1] - ZPATH[i][1]), 0);
const zipU = (p) => p - Math.sin(2 * Math.PI * p) / (2 * Math.PI);   // smooth start, fast middle, gentle stop
function zipPoint(u) {
  let d = u * zipLen;
  for (let i = 1; i < ZPATH.length; i++) {
    const a = ZPATH[i - 1], b = ZPATH[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (d <= L || i === ZPATH.length - 1) { const f = Math.min(1, d / L); return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
    d -= L;
  }
}

// ------------------------------------------------------------------ custom sounds (built from the kit's primitives)
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p > 0) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// soft fabric thud: low-passed cloth "pmf" + a little low body
function thud({ cut = 420, f = 120, len = 0.09, body = 0.6, firm = 0 } = {}) {
  const n = Math.round(len * SR), lw = A.biquad(noise(n), "lp", cut, 0.9), bp = A.biquad(noise(n), "bp", 900, 0.8), out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const s = i / SR, a = Math.min(1, s * 900);
    out[i] = a * (lw[i] * 3 * Math.exp(-s / (len * 0.28)) + bp[i] * (0.35 + firm) * Math.exp(-s / (len * 0.12)) + Math.sin(2 * Math.PI * f * s) * body * Math.exp(-s / (len * 0.3)));
  }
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
// air of a piece falling: a short soft "fff" that rises as it speeds up
function fall(len) {
  const n = Math.round(len * SR), b = A.biquad(noise(n), "bp", (i) => 900 + 1800 * (i / n), 1.0), out = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n; out[i] = b[i] * p * p * Math.min(1, (1 - p) * 30); }
  return norm(out);
}
// zipper: a fast run of tiny teeth ticks over a band-passed noise sweep that follows the pull's speed
function zipper(dur, { teeth = 140, f0 = 1400, f1 = 4200, rev = false } = {}) {
  const n = Math.round((dur + 0.05) * SR), out = new Float32Array(n), nz = A.biquad(noise(n), "bp", (i) => { const p = Math.min(1, i / (dur * SR)); return rev ? f1 - (f1 - f0) * p : f0 + (f1 - f0) * p; }, 2.2);
  const speed = (p) => 1 - Math.cos(2 * Math.PI * p); // d(zipU)/dp
  for (let i = 0; i < n; i++) { const p = Math.min(1, i / (dur * SR)); out[i] = nz[i] * 0.5 * (rev ? 1 : speed(p) / 2) * (i < dur * SR ? 1 : Math.max(0, 1 - (i - dur * SR) / 400)); }
  for (let k = 0; k < teeth; k++) {
    // teeth evenly spaced along the track: tooth k passes at the time zipU reaches k/teeth
    const target = (k + 0.5) / teeth; let lo = 0, hi = 1;
    for (let it = 0; it < 30; it++) { const m = (lo + hi) / 2; if ((rev ? m : zipU(m)) < target) lo = m; else hi = m; }
    const p = (lo + hi) / 2, tk = A.tick({ freq: (rev ? f1 * 0.9 - 1500 * p : 2300 + 2400 * p) * A.rr(0.94, 1.06), ring: 0.003, body: 0.04, bright: 0.8 });
    const s0 = Math.round(p * dur * SR);
    for (let i = 0; i < tk.length && s0 + i < n; i++) out[s0 + i] += tk[i] * A.rr(0.25, 0.45);
  }
  return norm(out);
}

// ------------------------------------------------------------------ mix
const tr = A.track(DUR);
const locked = P.filter((p) => p.lock != null).sort((a, b) => a.lock - b.lock);
locked.forEach((p, i) => {
  const fill = i / (locked.length - 1), last = i === locked.length - 1, t = p.lock, x = p.cx, pn = pan(x, t);
  const big = p.cells.length;
  // air as it falls (quiet), thud as it lands, click as it locks into its gap (pitch rises as the case fills)
  if (t - p.fall >= 0) A.mix(tr, fall(p.fall * 0.9), t - p.fall * 0.9, 0.05 + 0.01 * big, pn);
  const soft = p.type === "sock" || p.type === "socks";
  A.mix(tr, thud({ cut: soft ? 360 : A.rr(420, 560), f: A.rr(105, 140) - (big - 2) * 6, len: soft ? 0.07 : A.rr(0.08, 0.11), body: 0.4 + 0.08 * big, firm: p.type === "book" ? 0.6 : p.type.startsWith("shoe") ? 0.3 : 0 }),
    t, (soft ? 0.45 : 0.62) * A.rr(0.92, 1.06) + (last ? 0.15 : 0), pn);
  if (p.type === "book") A.mix(tr, A.tick({ freq: A.rr(1000, 1250), ring: 0.012, body: 0.8, bright: 0.25 }), t + 0.002, 0.3, pn);
  A.mix(tr, A.tick({ freq: (2500 + 1700 * fill) * A.rr(0.96, 1.04), ring: 0.009 + (last ? 0.01 : 0), body: 0.1, bright: 0.7 }), t + 0.016, (0.4 + 0.12 * fill) * A.rr(0.92, 1.05) + (last ? 0.2 : 0), pn);
  // a completed row: a glint sweeps across it with a light ascending tink
  p.rows.forEach((r, j) => A.mix(tr, A.tink({ freq: 2900 + 260 * r + 120 * j, len: 0.45 }), t + 0.05 + 0.06 * j, 0.11 + (last ? 0.04 : 0), pan(GX + 330, t)));
  if (last) {
    // the very last gap: deep wooden "tok" under the click, then a perfect-fit chime
    A.mix(tr, A.tick({ freq: 900, ring: 0.02, body: 1.0, bright: 0.2 }), t, 0.42, pn);
    A.mix(tr, A.chime(91, { len: 1.1 }), t + 0.03, 0.2, pn);
    A.mix(tr, A.chime(96, { len: 0.7 }), t + 0.1, 0.08, pn * 0.5);
  }
});
// lead-in for the loop: the frame-0 piece is already falling when the video starts; its air starts at the end of the file
const p0 = locked[0];
A.mix(tr, fall(0.05), 0, 0.05, pan(p0.cx, 0));
A.mix(tr, fall(0.1), DUR - 0.1, 0.05, pan(p0.cx, DUR));

// Noki waddles in: soft carpet pats, only once he's on screen
WALK.hops.forEach((th, i) => A.mix(tr, thud({ cut: 260, f: 95, len: 0.07, body: 0.5 }), th, 0.2 + 0.03 * i, pan(NOKI.x + WALK.from * (1 - (i + 1) / 3), th)));

// the dry-mouth desert: tongue crackle, sand hiss rising, sand trickling from the sweater, puffs, cactus, tumbleweed
A.mix(tr, rustle(0.16), DRY, 0.3, pan(BEAK[0], DRY));
A.mix(tr, rustle(0.2), PARCH, 0.36, pan(BEAK[0], PARCH));
A.mix(tr, A.swish({ len: 1.45, freq: 1150 }), SAND, 0.14, -0.45);
A.mix(tr, A.swish({ len: 1.45, freq: 1500 }), SAND + 0.012, 0.14, 0.45);
{
  const [f0, f1] = FLOW, n = Math.round((f1 - f0) * SR), hs = A.biquad(noise(n), "bp", 3200, 1.1);
  for (let i = 0; i < n; i++) { const p = i / n; hs[i] *= Math.min(1, p * 6) * Math.min(1, (1 - p) * 8); }
  A.mix(tr, norm(hs), f0, 0.07, pan(FLOW_X, 3.2));
  for (let t = f0 + 0.02; t < f1 - 0.05; t += A.rr(0.012, 0.035)) A.mix(tr, A.tick({ freq: A.rr(1800, 4200), ring: 0.002, body: 0.02, bright: 0.9 }), t, A.rr(0.03, 0.08), pan(FLOW_X, t));
}
PUFFS.forEach((tp) => {
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp, 0.36 * A.rr(0.9, 1.1), pan(BEAK[0] - 150, tp));
  A.mix(tr, puff({ len: A.rr(0.2, 0.28) }), tp + 0.05, 0.36 * A.rr(0.9, 1.1), pan(BEAK[0] + 150, tp));
});
A.mix(tr, A.biquad(A.crunch({ len: 0.16, squeak: 0, low: 0.15, grains: 380 }), "hp", 900), CACTUS, 0.45, pan(CACTUS_X, CACTUS)); // pushes up out of the gap
A.mix(tr, A.plip({ freq: 520, len: 0.06 }), CACTUS + 0.2, 0.22, pan(CACTUS_X, CACTUS));                                         // flower pops open
weedHits.forEach(([th, x]) => A.mix(tr, rustle(A.rr(0.1, 0.15)), th, 0.85 * A.rr(0.9, 1.1), pan(x, th)));

// the fix: bottle pops up on the quilt, mint pops from the cap, into the beak
const bx = BOTTLE.x + BOTTLE.w / 2;
A.mix(tr, thud({ cut: 380, f: 150, len: 0.08, body: 0.5 }), BOT + 0.1, 0.42, pan(bx, BOT));
A.mix(tr, A.plip({ freq: 420, len: 0.07 }), BOT + 0.02, 0.2, pan(bx, BOT));
A.mix(tr, A.tick({ freq: 4300, ring: 0.01, body: 0.15, bright: 0.8 }), MPOP, 0.5, pan(bx, MPOP));
A.mix(tr, A.swish({ len: 0.3, freq: 4200 }), MPOP + 0.03, 0.06, pan(600, MPOP + 0.15));
A.mix(tr, A.tick({ freq: 2300, ring: 0.012, body: 0.6, bright: 0.4 }), GULP, 0.45, pan(BEAK[0], GULP));
// WOW: fizz crackle swell (two decorrelated layers) + bubble plips rising left -> right over the case
const swell = (p) => Math.min(1, p / 0.015) * (0.32 + 0.68 * Math.exp(-p * 2.2));
A.mix(tr, A.fizz(2.2, { density: 950, hiss: 0.12, env: swell }), WOW, 0.42, -0.45);
A.mix(tr, A.fizz(2.2, { density: 950, hiss: 0.12, env: swell }), WOW + 0.004, 0.42, 0.45);
pops.forEach(([tp, x], q) => A.mix(tr, A.plip({ freq: A.NOTE(SCALE[q]) * 0.72, len: 0.055 }), tp, 0.46 + 0.015 * q, pan(x, tp)));

// the lid swings shut (air, then a soft heavy thump), the zipper runs all the way round, the pull clicks home
A.mix(tr, A.swish({ len: 0.24, freq: 900 }), LIDFOLD, 0.18, pan(670, LIDFOLD));
A.mix(tr, thud({ cut: 300, f: 85, len: 0.16, body: 0.9, firm: 0.2 }), THUMP, 0.75, pan(670, THUMP));
A.mix(tr, A.tick({ freq: 1400, ring: 0.01, body: 0.6, bright: 0.3 }), THUMP + 0.004, 0.18, pan(670, THUMP));
{
  // pan the zip with the pull as it travels round the case
  const [z0, z1] = ZIP, dur = z1 - z0, zs = zipper(dur, { teeth: 140 }), seg = Math.round(0.02 * SR);
  for (let s0 = 0; s0 < zs.length; s0 += seg) {
    const tt = z0 + s0 / SR, p = Math.min(1, (tt - z0) / dur), x = SHELL.x + zipPoint(zipU(p))[0];
    A.mix(tr, zs.subarray(s0, Math.min(zs.length, s0 + seg)), tt, 0.62, pan(x, tt));
  }
}
A.mix(tr, A.tick({ freq: 3000, ring: 0.012, body: 0.35, bright: 0.6 }), ZCLICK, 0.5, pan(SHELL.x + 470, ZCLICK));
A.mix(tr, A.tink({ freq: 3520, len: 0.6 }), GLINT + 0.02, 0.12, pan(670, GLINT));
[0, 0.07, 0.14].forEach((d, i) => A.mix(tr, A.tick({ freq: 4400 + i * 300, ring: 0.02, body: 0.05, bright: 0.5 }), GLINT + d, 0.13 + 0.03 * i, pan(560 + i * 120, GLINT)));
// quiet fizz tail under the payoff
const tail = (p) => Math.min(1, p / 0.2) * Math.pow(1 - p, 1.4);
A.mix(tr, A.fizz(2.4, { density: 240, hiss: 0.06, env: tail }), 5.9, 0.2, -0.3);
A.mix(tr, A.fizz(2.4, { density: 240, hiss: 0.06, env: tail }), 5.9, 0.2, 0.3);

// 8.5 LOOP BACK: quick unzip, the lid pops open, the last pieces lift back out, then the hook's piece starts falling again
A.mix(tr, zipper(0.22, { teeth: 40, f0: 1500, f1: 3600, rev: true }), 8.5, 0.32, 0);
A.mix(tr, A.swish({ len: 0.3, freq: 1100 }), 8.58, 0.16, 0.1);
A.mix(tr, thud({ cut: 500, f: 160, len: 0.06, body: 0.3 }), 8.6, 0.22, 0.1);
A.mix(tr, A.swish({ len: 0.28, freq: 2600 }), 8.62, 0.1, 0.35);

// a very soft bed (about a tenth of the ASMR level)
A.mix(tr, A.pad(DUR, [55, 62, 67, 71], { air: 0.05, attack: 0.05, release: 0.05 }), 0, 0.035, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  cell: CELL, cols: COLS, rows: ROWS, gx: GX, gy: GY, spawn: SPAWN, noki: NOKI, beak: BEAK, bottle: BOTTLE, cam: CAM,
  pieces: P.map(({ id, type, color, cells, lock, fall, d, box, rows }) => ({ id, type, color, cells, lock: lock ?? null, fall: fall ?? null, d: d ?? null, box, rows: rows ?? [] })),
  walk: WALK, front: FRONT, tired: TIRED, dry: DRY, parch: PARCH, heat: HEAT, sand: SAND, sepia: SEPIA, flow: FLOW, flowX: FLOW_X,
  puffs: PUFFS, cactus: CACTUS, cactusX: CACTUS_X, weed: [WEED0, WEED1, WX0, WX1], weedHits,
  bot: BOT, mpop: MPOP, gulp: GULP, wow: WOW, pops, lidfold: LIDFOLD, thump: THUMP, zip: ZIP, zclick: ZCLICK, wave: WAVE, glint: GLINT,
  shell: SHELL, zpath: ZPATH, zipLen,
});
console.log("locks", locked.map((p) => `${p.id}@${p.lock}(${p.fall})`).join(" "));
console.log("rows", locked.map((p) => `${p.id}:${p.rows}`).join(" "));
console.log("pops", JSON.stringify(pops)); console.log("weed", JSON.stringify(weedHits.map(([a, b]) => [a.toFixed(2), b])));
