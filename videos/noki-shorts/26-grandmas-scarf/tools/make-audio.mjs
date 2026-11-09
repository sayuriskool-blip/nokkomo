// "Grandma's scarf" ASMR mix + shared timing. Run from the project folder:  node tools/make-audio.mjs
// Writes assets/audio/asmr.wav (9.0 s, stereo) and assets/timing.js (window.T). index.html animates every visible
// hit (needle click pair + new row, Noki's hop-in, desert puff/sprout/bounce, bottle, mint, bubble pop, cast-off,
// snip, wrap, loop-back rows) at exactly these times, so picture and sound come from one list.
import * as A from "../../_shared/tools/asmr.mjs";

A.seedRand(2611);
const DUR = 9.0;
const tr = A.track(DUR);

// ---- geometry shared with index.html (stage px)
const GX = 440, GF = 1307, GS = 0.6;      // Grandma (sits on the armchair cushion: her feet hide behind its front)
const NX = 885, NF = 1460, NS = 0.5;      // Noki, standing on the rug
const FLOOR = 1460, FIREX = 120;
const KN = { y: 1190, w: 130, rh: 11, rows: 24, n0: 10 };   // needle line, scarf width, row height, rows, rows done at frame 0
const STRIPES = ["#ff6fa5", "#ffd23f", "#5cc864", "#a77bdc"]; // pink, yellow, green, purple: 6 rows each
const TIPS = { L: 478, R: 402 };          // x of the two needle tips (left-hand needle's tip sits right of centre)

// ---- camera keyframes (index.html builds the #stage tweens from this same list)
const cam0 = { cx: 440, cy: 1190, z: 1.6, sy: 1064 };
const WIDE = { cx: 540, cy: 1190, z: 1.0, sy: 1190 };
const CAM = [
  { t: 0, d: 1.0, ...{ cx: 440, cy: 1190, z: 1.66, sy: 1081 }, ease: "sine.inOut" },  // close on the needles
  { t: 1.0, d: 0.6, ...WIDE, ease: "power2.inOut" },                                   // pull back: the living room
  { t: 2.3, d: 0.25, cx: 455, cy: 1093, z: 1.85, sy: 990, ease: "power3.out" },         // push in on the dry mouth
  { t: 2.55, d: 1.8, cx: 455, cy: 1093, z: 1.95, sy: 1000, ease: "none" },
  { t: 4.4, d: 0.22, cx: 610, cy: 1150, z: 1.3, sy: 1100, ease: "power3.inOut" },      // bottle + mint
  { t: 5.1, d: 0.6, ...WIDE, ease: "power2.out" },                                      // wow, wide
  { t: 6.9, d: 1.2, cx: 600, cy: 1200, z: 1.08, sy: 1220, ease: "sine.inOut" },         // payoff
  { t: 8.5, d: 0.42, ...cam0, ease: "power3.inOut" },                                   // loop back (NK.loopBack does this one)
];
function camAt(t) {
  let c = { ...cam0 };
  for (const k of CAM) {
    if (t <= k.t) break;
    const p = Math.min(1, (t - k.t) / k.d), q = p * p * (3 - 2 * p);
    c = { cx: c.cx + (k.cx - c.cx) * q, cy: c.cy + (k.cy - c.cy) * q, z: c.z + (k.z - c.z) * q, sy: c.sy + (k.sy - c.sy) * q };
    if (p < 1) break;
  }
  return c;
}
const clamp = (v, a = -0.85, b = 0.85) => Math.max(a, Math.min(b, v));
const panX = (x, t) => { const c = camAt(t); return clamp(((540 + c.z * (x - c.cx)) - 540) / 540); };

const hp = (x, f) => A.biquad(x, "hp", f);
const lp = (x, f) => A.biquad(x, "lp", f);
function addInto(out, src, at, vol = 1) { const s0 = Math.round(at * A.SR); for (let i = 0; i < src.length && s0 + i < out.length; i++) out[s0 + i] += src[i] * vol; }
function norm(x) { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p) for (let i = 0; i < x.length; i++) x[i] /= p; return x; }
function noise(len) { const n = Math.round(len * A.SR), x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = A.rnd() * 2 - 1; return x; }
// light wooden needle tick: a short woody resonance + a dry body knock
function wood(f = 2200, body = 0.5) {
  const a = A.tick({ freq: f, ring: 0.005, body, bright: 0.22 });
  const b = A.tick({ freq: f * A.rr(0.42, 0.5), ring: 0.004, body: 0.3, bright: 0.05 });
  const out = new Float32Array(a.length);
  for (let i = 0; i < a.length; i++) out[i] = a[i] * 0.8 + b[i] * 0.45;
  return norm(out);
}
// soft dusty "pff"
function puff(len = 0.28) {
  const y = lp(hp(noise(len), 180), 900);
  for (let i = 0; i < y.length; i++) { const s = i / A.SR; y[i] *= Math.min(1, s / 0.015) * Math.exp(-s / (len * 0.35)); }
  return y;
}
const rustle = ({ len = 0.09, grains = 1000 } = {}) => hp(A.crunch({ len, squeak: 0, low: 0.05, grains }), 1400);
const crackle = (len = 0.03) => hp(A.crunch({ len, squeak: 0, low: 0, grains: 1600 }), 2000);

// ================= 1. knitting: each row = a click pair (right tip taps, left tip answers) and the row drops in on the first click
const gaps1 = [0.4, 0.36, 0.32, 0.28, 0.25, 0.22, 0.2];
const rowT = [0.02];
gaps1.forEach((g) => rowT.push(rowT[rowT.length - 1] + g));         // rows k = 10..17 (yellow 10-11, green 12-17)
const gaps2 = [0.16, 0.14, 0.13, 0.12, 0.11];
const row2 = [5.85];
gaps2.forEach((g) => row2.push(row2[row2.length - 1] + g));         // rows k = 18..23 (purple)
const rows = [...rowT, ...row2].map((t, i) => {
  const k = KN.n0 + i, gap = (i < rowT.length ? [...gaps1, 0.28][i] : [...gaps2, 0.2][i - rowT.length]);
  const t2 = t + Math.min(0.11, gap * 0.45);
  const prog = i / 13;
  // the clicks rise a little in pitch as she speeds up
  A.mix(tr, wood(A.rr(1750, 1950) * (1 + 0.35 * prog)), t, A.rr(0.78, 0.9), panX(TIPS.R, t));
  A.mix(tr, wood(A.rr(2300, 2550) * (1 + 0.3 * prog), 0.35), t2, A.rr(0.42, 0.52), panX(TIPS.L, t2));
  // yarn tug as the new row settles
  A.mix(tr, A.swish({ len: 0.09, freq: A.rr(5200, 6400) }), t + 0.01, 0.07, panX(GX + 60, t));
  return { k, t, t2, c: Math.floor(k / 6) };
});
// soft yarn whisper under both knitting runs
function whisper(t0, t1, list) {
  const n = Math.round((t1 - t0) * A.SR), x = lp(hp(noise(t1 - t0), 3200), 9000);
  for (let i = 0; i < n; i++) {
    const s = t0 + i / A.SR;
    let e = 0.25;
    for (const r of list) if (s >= r.t && s < r.t + 0.15) e = Math.max(e, 1 - (s - r.t) / 0.15);
    x[i] *= e * Math.min(1, (i / A.SR) / 0.05, (n - i) / A.SR / 0.15);
  }
  return x;
}
A.mix(tr, whisper(0, 2.3, rows.slice(0, 8)), 0, 0.05, -0.05);
A.mix(tr, whisper(5.78, 6.62, rows.slice(8)), 5.78, 0.06, 0.05);

// ================= 2. Noki hops in from the right and lands on the rug
const nIn = 1.2, nLand = 1.5;
A.mix(tr, A.tick({ freq: 700, ring: 0.008, body: 0.9, bright: 0.05 }), nLand, 0.45, panX(NX, nLand));
A.mix(tr, rustle({ len: 0.06, grains: 700 }), nLand + 0.005, 0.18, panX(NX, nLand));

// ================= 3. the fire's dry heat: Grandma's mouth dries out; push-in, desert
const gDry = 2.45, sand0 = 2.55;
A.mix(tr, crackle(0.09), gDry, 0.32, 0);                               // dry tongue crackle
A.mix(tr, crackle(0.1), 3.95, 0.3, 0);
A.mix(tr, A.swish({ len: 1.5, freq: 1300 }), sand0, 0.17, 0);          // sand rising
A.mix(tr, hp(A.crunch({ len: 1.3, squeak: 0, low: 0, grains: 70 }), 2500), sand0 + 0.1, 0.1, 0.2);
const puffs = [2.95, 3.3, 3.65];
puffs.forEach((t) => { A.mix(tr, puff(A.rr(0.26, 0.32)), t, 0.7, -0.35); A.mix(tr, puff(A.rr(0.26, 0.32)), t + 0.05, 0.7, 0.35); });
const cactus = 3.15;                                                    // a tiny cactus pops up in the yarn basket
const cactusX = 680;
A.mix(tr, A.plip({ freq: 420, len: 0.1 }), cactus, 0.45, panX(cactusX, cactus));
A.mix(tr, rustle({ len: 0.05, grains: 900 }), cactus, 0.2, panX(cactusX, cactus));
// tumbleweed rolls across the sand in front of her chair; a dry rustle on every bounce
const weed = { t0: 3.4, x0: 120, t1: 4.3, x1: 800, bounces: [3.55, 3.73, 3.91, 4.09] };
const weedX = (t) => weed.x0 + ((weed.x1 - weed.x0) * (t - weed.t0)) / (weed.t1 - weed.t0);
weed.bounces.forEach((t, i) => A.mix(tr, rustle({ len: A.rr(0.07, 0.1), grains: A.rr(900, 1200) }), t, 0.6 - i * 0.03, panX(weedX(t), t)));

// ================= 4. Noki holds up the Strawberry bottle; a white mint flips from the cap onto her dry tongue
const bottleUp = 4.45, mintGo = 4.62, mintDur = 0.3, mintLand = mintGo + mintDur;
A.mix(tr, A.swish({ len: 0.16, freq: 2600 }), bottleUp, 0.25, panX(760, bottleUp));
A.mix(tr, A.tick({ freq: 1100, ring: 0.01, body: 0.6, bright: 0.2 }), bottleUp + 0.12, 0.3, panX(760, bottleUp));
A.mix(tr, A.tick({ freq: 4000, ring: 0.008, body: 0.1 }), mintGo, 0.34, panX(745, mintGo));
A.mix(tr, A.tick({ freq: 2700, ring: 0.02, body: 0.55 }), mintLand, 0.7, panX(GX, mintLand));
A.mix(tr, A.swish({ len: 0.3, freq: 900 }), mintLand + 0.02, 0.12, 0);   // the desert slides away

// ================= 5. WOW 5.1: fizz; 10 bubbles arch from her beak toward Noki and pop on a rising pentatonic scale
const wow = 5.1;
const FZ = DUR - (wow - 0.02) - 0.45;
A.mix(tr, A.fizz(FZ, { density: 560, hiss: 0.1, env: (p) => {
  const s = p * FZ, a = Math.min(1, s / 0.12);
  return a * (s < 0.5 ? 1 : s < 2.0 ? 1 - 0.65 * ((s - 0.5) / 1.5) : 0.35 - 0.3 * ((s - 2.0) / (FZ - 2.0)));
} }), wow - 0.02, 0.48, 0);
A.mix(tr, A.fizz(0.7, { density: 2200, hiss: 0.2, env: (p) => Math.min(1, p * 20) * (1 - p) ** 1.5 }), wow - 0.02, 0.5, -0.2);
const PENTA = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21];
const pops = PENTA.map((st, i) => {
  const u = i / (PENTA.length - 1);
  const x = 600 + u * 400, y = 1010 - 90 * Math.sin(Math.PI * u) + (i % 2 ? 12 : -8);
  const pop = 5.36 + i * 0.045;
  A.mix(tr, A.plip({ freq: 620 * Math.pow(2, st / 12), len: 0.05 }), pop, 0.4 + i * 0.006, panX(x, pop));
  return { x, y, pop };
});

// ================= 6. cast-off, snip, the scarf wraps around Noki's neck
const castOff = 6.68, snip = 6.86, lift = 6.98, wrapEnd = 7.3;
A.mix(tr, wood(1500, 0.8), castOff, 1.0, panX(TIPS.R, castOff));
A.mix(tr, wood(2100, 0.6), castOff + 0.012, 0.7, panX(TIPS.L, castOff));
A.mix(tr, A.tick({ freq: 650, ring: 0.012, body: 1, bright: 0.05 }), castOff, 0.5, 0);
// scissor snip: two bright blade ticks and a tiny fibre crunch
const snipX = 590;
A.mix(tr, A.tick({ freq: 5600, ring: 0.004, body: 0.02, bright: 0.9 }), snip, 0.45, panX(snipX, snip));
A.mix(tr, A.tick({ freq: 6400, ring: 0.003, body: 0.02, bright: 0.9 }), snip + 0.022, 0.4, panX(snipX, snip));
A.mix(tr, crackle(0.025), snip + 0.01, 0.25, panX(snipX, snip));
A.mix(tr, A.swish({ len: 0.38, freq: 1700 }), lift, 0.32, panX(700, lift));    // the soft scarf flies over and wraps
A.mix(tr, lp(puff(0.18), 700), wrapEnd - 0.02, 0.35, panX(NX, wrapEnd));          // settles on his shoulders
A.mix(tr, A.chime(84, { len: 1.2 }), wrapEnd, 0.14, panX(NX, wrapEnd));
A.mix(tr, A.chime(91, { len: 0.9 }), wrapEnd + 0.06, 0.07, panX(NX, wrapEnd));

// ================= 7. hold: tiny fizz plips; then the loop: the scarf unwraps and zips back up onto the needles
const tail = [7.45, 7.8, 8.12].map((t, i) => ({ t, x: [600, 1010, 265][i] }));
tail.forEach((b, i) => A.mix(tr, A.plip({ freq: 1300 + i * 110, len: 0.04 }), b.t, 0.09, panX(b.x, b.t)));
const loop0 = 8.5, loopDur = 0.42;
A.mix(tr, A.swish({ len: 0.42, freq: 2200 }), loop0, 0.3, 0.25);
const zip = Array.from({ length: 12 }, (_, i) => loop0 + 0.06 + i * 0.026);
zip.forEach((t, i) => A.mix(tr, wood(2600 + i * 70, 0.15), t, 0.12 + i * 0.006, 0.15 - i * 0.02));

// ================= fire crackles, only while the fire is on screen
const fireOn = [[0, 2.3], [5.15, 8.5], [8.72, 8.95]];
for (const [a, b] of fireOn) {
  let t = a + A.rr(0.05, 0.2);
  while (t < b) {
    A.mix(tr, crackle(A.rr(0.015, 0.04)), t, A.rr(0.06, 0.15), panX(FIREX, t));
    if (A.rnd() < 0.18) A.mix(tr, A.tick({ freq: A.rr(900, 1400), ring: 0.004, body: 0.4, bright: 0.1 }), t + 0.02, 0.08, panX(FIREX, t));
    t += A.rr(0.12, 0.32);
  }
}
A.mix(tr, A.pad(DUR, [57, 64, 69, 72], { air: 0.08, attack: 1.0, release: 0.6 }), 0, 0.045, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  geo: { GX, GF, GS, NX, NF, NS, FLOOR, FIREX, TIPS, cactusX, snipX }, KN, STRIPES, cam0, CAM,
  rows, nIn, nLand, gDry, sand0, puffs, cactus, weed, bottleUp, mintGo, mintDur, mintLand, wow, pops,
  castOff, snip, lift, wrapEnd, tail, loop0, loopDur, zip,
});
console.log("rows", rows.map((r) => `${r.k}@${r.t.toFixed(2)}`).join(" "));
console.log("pops", pops.map((p) => p.pop.toFixed(2)).join(" "));
