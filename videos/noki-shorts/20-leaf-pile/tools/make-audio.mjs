// "Leaf pile" ASMR mix + shared timing. Run from the project folder:  node tools/make-audio.mjs
// Writes assets/audio/asmr.wav (9.0 s, stereo) and assets/timing.js (window.T). index.html animates every
// visible hit (rake stroke, clump landing on the pile, hop, desert puff/crack/bounce, mint, bubble pop,
// leaf landing, cannonball) at exactly these times, so picture and sound come from one list.
import * as A from "../../_shared/tools/asmr.mjs";

A.seedRand(1105);
const DUR = 9.0;
const tr = A.track(DUR);

// ---- geometry shared with index.html (stage px)
const FOOT = 1410, GX = 205, NX = 860, PX = 540, PB = 1440; // feet line, Grandma, Noki, pile centre + base
const PILE = { rx: 150, ry: 200 };                          // full-size dome half-width / height
const surf = (x, s) => PB - s * PILE.ry * Math.sqrt(Math.max(0, 1 - ((x - PX) / (PILE.rx * s)) ** 2));

// pitch-shift by resampling (f > 1 = higher and shorter)
function pitch(x, f) {
  const n = Math.floor(x.length / f), y = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i * f, i0 = Math.floor(p), fr = p - i0; y[i] = x[i0] * (1 - fr) + (x[i0 + 1] || 0) * fr; }
  return y;
}
const hp = (x, f) => A.biquad(x, "hp", f);
const lp = (x, f) => A.biquad(x, "lp", f);
const clamp = (v, a = -0.85, b = 0.85) => Math.max(a, Math.min(b, v));
// dry autumn leaves: the snow crunch with no squeak, less thump and more brittle grains
const leaf = ({ len = 0.18, grains = 650, low = 0.12 } = {}) => hp(A.crunch({ len, squeak: 0, low, grains }), 700);
// soft dusty "pff": low-passed breath of noise
function puff(len = 0.28) {
  const n = Math.round(len * A.SR), x = new Float32Array(n);
  for (let i = 0; i < n; i++) x[i] = A.rnd() * 2 - 1;
  const y = lp(hp(x, 180), 900);
  for (let i = 0; i < n; i++) { const s = i / A.SR; y[i] *= Math.min(1, s / 0.015) * Math.exp(-s / (len * 0.35)); }
  return y;
}

// ================= 1. raking: Grandma's strokes accelerate (0.48 s -> 0.30 s); Noki hops in and rakes on the off-beats,
//    then both finish together. Each stroke: the rake scrapes the clump forward (crunch over D), flicks it, and it lands
//    on the pile FLY s later (soft rustle) and the pile grows one step.
const D = 0.15, FLY = 0.13;
const G = [0.04];
[0.48, 0.46, 0.42, 0.36, 0.34, 0.32, 0.3].forEach((g) => G.push(G[G.length - 1] + g));
const nHop = 1.28;                                  // Noki lands next to the pile (he hops in from the right)
const N = [3, 4, 5, 6].map((i) => (G[i] + G[i + 1]) / 2);
N.push(G[G.length - 1]);                            // the last stroke in unison
const strokes = [...G.map((t) => ({ who: "g", t })), ...N.map((t) => ({ who: "n", t }))].sort((a, b) => a.t - b.t || (a.who < b.who ? -1 : 1));
const NS = strokes.length;
strokes.forEach((s, k) => {
  s.k = k;
  s.land = s.t + D + FLY;
  s.scale = Math.sqrt(0.16 + 0.84 * (k + 1) / NS);  // pile area grows linearly: 0.4 -> 1.0 of the final dome
  const side = s.who === "g" ? -1 : 1;
  s.lx = PX + side * A.rr(0.05, 0.5) * PILE.rx * s.scale;
  s.ly = surf(s.lx, s.scale) + 8;
  const pan = s.who === "g" ? A.rr(-0.5, -0.38) : A.rr(0.38, 0.5);
  const c = leaf({ len: D + A.rr(0.02, 0.05), grains: A.rr(560, 760), low: A.rr(0.1, 0.2) });
  A.mix(tr, pitch(c, 1 + 0.02 * k + A.rr(-0.015, 0.015)), s.t, A.rr(0.82, 0.92) + 0.01 * k, pan);
  A.mix(tr, A.swish({ len: D, freq: A.rr(3600, 4400) }), s.t, 0.1, pan);              // tines over the grass
  A.mix(tr, leaf({ len: 0.09, grains: A.rr(700, 900), low: 0.25 }), s.land, A.rr(0.3, 0.38), pan * 0.3); // clump lands
});
A.mix(tr, leaf({ len: 0.16, grains: 600, low: 0.35 }), nHop, 0.6, 0.5);
const pileDone = strokes[NS - 1].land;
// the finished dome: two soft glints run over it, each with a tiny bright tick
const glints = [pileDone + 0.04, pileDone + 0.12];
glints.forEach((t, i) => A.mix(tr, A.tick({ freq: 5200 + i * 400, ring: 0.012, body: 0.02, bright: 0.9 }), t, 0.14, i ? 0.12 : -0.12));

// ================= 2. Noki runs dry: turns to camera, drops the rake, push-in, desert
const nTurn = 3.1, nRakeLand = 3.3, nDry = 3.55, nParched = 3.95;
A.mix(tr, leaf({ len: 0.1, grains: 700, low: 0.3 }), nTurn, 0.4, 0.45);                 // shuffle on the leaves
A.mix(tr, leaf({ len: 0.14, grains: 600, low: 0.4 }), nRakeLand, 0.5, 0.1);             // rake lands in the leaves
A.mix(tr, A.tick({ freq: 900, ring: 0.01, body: 0.8, bright: 0.15 }), nRakeLand, 0.22, 0.1); // wooden handle tok
A.mix(tr, hp(A.crunch({ len: 0.09, squeak: 0, low: 0, grains: 900 }), 2200), nDry, 0.34, 0);     // dry tongue crackle
A.mix(tr, hp(A.crunch({ len: 0.1, squeak: 0, low: 0, grains: 800 }), 1900), nParched, 0.34, 0);
// sand rising: long low hiss with sparse grains
const sand0 = 3.42;
A.mix(tr, A.swish({ len: 1.5, freq: 1300 }), sand0, 0.32, 0);
A.mix(tr, hp(A.crunch({ len: 1.3, squeak: 0, low: 0, grains: 70 }), 2500), sand0 + 0.1, 0.16, -0.2);
// dust puffs from the beak (each a pair, left + right)
const puffs = [3.68, 4.0, 4.3];
puffs.forEach((t) => { A.mix(tr, puff(A.rr(0.26, 0.32)), t, 0.45, -0.35); A.mix(tr, puff(A.rr(0.26, 0.32)), t + 0.05, 0.45, 0.35); });
// the ground cracks open around his feet
const crack = 3.82;
A.mix(tr, A.tick({ freq: 1300, ring: 0.004, body: 0.7, bright: 0.25 }), crack, 0.35, 0.05);
A.mix(tr, hp(A.crunch({ len: 0.07, squeak: 0, low: 0, grains: 1500 }), 1800), crack + 0.008, 0.3, 0.05);
// tumbleweed rolls in from the right, past his feet and the pile; a dry rustle on every bounce in shot
const weed = { t0: 3.7, x0: 1260, t1: 4.55, x1: 450, bounces: [3.86, 4.03, 4.2, 4.37] };
const camPushX = 860, camPushZ = 2.15;
const weedX = (t) => weed.x0 + ((weed.x1 - weed.x0) * (t - weed.t0)) / (weed.t1 - weed.t0);
weed.bounces.forEach((t, i) => {
  const x = weedX(t);
  A.mix(tr, leaf({ len: A.rr(0.07, 0.1), grains: A.rr(900, 1200), low: 0.05 }), t, 0.36 - i * 0.03, clamp(((x - camPushX) * camPushZ) / 540));
});

// ================= 3. the bottle pops up out of the leaves; one white mint flips from the cap into his beak
const bottleUp = 4.5, mintGo = 4.64, mintDur = 0.3, mintLand = mintGo + mintDur;
A.mix(tr, leaf({ len: 0.16, grains: 700, low: 0.3 }), bottleUp, 0.5, -0.2);
A.mix(tr, A.tick({ freq: 4000, ring: 0.008, body: 0.1 }), mintGo, 0.32, -0.3);
A.mix(tr, A.tick({ freq: 2700, ring: 0.02, body: 0.55 }), mintLand, 0.7, 0.15);

// ================= 4. WOW 5.1: fizz; 12 bubbles arch over the pile and pop left -> right on a rising pentatonic scale.
//    Each pop turns into a leaf that flutters down and lands on top of the pile with a tiny crisp tap.
const wow = 5.1;
const FZ = DUR - (wow - 0.02);
A.mix(tr, A.fizz(FZ, { density: 620, hiss: 0.12, env: (p) => {
  const s = p * FZ, a = Math.min(1, s / 0.12);
  return a * (s < 0.5 ? 1 : s < 2.0 ? 1 - 0.6 * ((s - 0.5) / 1.5) : 0.4 - 0.25 * ((s - 2.0) / (FZ - 2.0)));
} }), wow - 0.02, 0.58, 0);
A.mix(tr, A.fizz(0.7, { density: 2200, hiss: 0.2, env: (p) => Math.min(1, p * 20) * (1 - p) ** 1.5 }), wow - 0.02, 0.5, 0.2);
const PENTA = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26];
const pops = PENTA.map((st, i) => {
  const u = i / (PENTA.length - 1);
  const x = PX - 128 + u * 268, y = 1160 - 150 * Math.sin(Math.PI * u) + (i % 2 ? 10 : -6);
  const pop = 5.42 + i * 0.05;
  const lx = x + (i % 2 ? 12 : -12) * 0.6;
  const lxc = PX + (lx - PX) * 0.85;               // land on the dome
  const ly = surf(lxc, 1) + 6;
  const land = pop + 0.1 + (ly - y) / 520;
  const pan = clamp(((x - 540) / 540) * 0.9 * 1.6);
  A.mix(tr, A.plip({ freq: 600 * Math.pow(2, st / 12), len: 0.05 }), pop, 0.3 + i * 0.005, pan);
  A.mix(tr, hp(A.crunch({ len: 0.05, squeak: 0, low: 0, grains: 1300 }), 2500), land, A.rr(0.16, 0.2), pan);
  return { x, y, pop, lx: lxc, ly, land };
});

// ================= 5. payoff: Noki cannonballs into the perfect pile; leaves burst up and settle back down
const crouch = 6.16, leap = 6.3, splash = 6.62;
A.mix(tr, leaf({ len: 0.1, grains: 700, low: 0.3 }), leap, 0.4, 0.5);                 // push-off from the leaves
// the giant crunch: three layered leaf crunches + a soft low "fwump" of the pile
A.mix(tr, leaf({ len: 0.42, grains: 620, low: 0.3 }), splash, 0.75, -0.25);
A.mix(tr, leaf({ len: 0.5, grains: 520, low: 0.3 }), splash + 0.012, 0.75, 0.25);
A.mix(tr, pitch(leaf({ len: 0.36, grains: 800, low: 0.2 }), 0.85), splash + 0.025, 0.55, 0);
A.mix(tr, lp(puff(0.35), 400), splash, 0.6, 0);
// 18 burst leaves (two fans, either side of his face) flutter down and land with tiny taps
const burst = [];
for (let i = 0; i < 18; i++) {
  const side = i % 2 ? 1 : -1, j = Math.floor(i / 2);
  const x0 = PX + side * A.rr(50, 110), y0 = 1330;
  const x1 = PX + side * A.rr(115, 165), y1 = A.rr(960, 1100);
  const lx = PX + side * A.rr(110, 200), ly = lx < PX - 155 || lx > PX + 155 ? A.rr(1462, 1500) : surf(lx, 1) + A.rr(4, 14);
  const land = splash + 0.42 + j * 0.07 + A.rr(0, 0.05) + (side > 0 ? 0.03 : 0);
  burst.push({ x0, y0, x1, y1, lx, ly, land });
  A.mix(tr, hp(A.crunch({ len: 0.045, squeak: 0, low: 0, grains: 1300 }), 2400), land, A.rr(0.1, 0.15), clamp(((lx - 540) / 540) * 1.4));
}
// Grandma turns to camera laughing (shuffle) and lets her rake drop into the leaves
const gTurn = 6.8, gRakeLand = 6.98;
A.mix(tr, leaf({ len: 0.1, grains: 700, low: 0.3 }), gTurn, 0.35, -0.5);
A.mix(tr, leaf({ len: 0.13, grains: 600, low: 0.35 }), gRakeLand, 0.36, -0.35);
A.mix(tr, A.tick({ freq: 950, ring: 0.01, body: 0.8, bright: 0.15 }), gRakeLand, 0.16, -0.35);

// ================= 6. hold: little fizz bubbles rise from Noki in the pile and pop (very quiet plips), quiet pad
const tail = [7.05, 7.4, 7.72, 8.02, 8.3, 8.58].map((t, i) => ({ t, x: PX + [-140, 142, -146, 150, -138, 146][i] }));
tail.forEach((b, i) => A.mix(tr, A.plip({ freq: 1300 + i * 90, len: 0.04 }), b.t, 0.1, clamp((b.x - 540) / 300)));
A.mix(tr, A.pad(DUR, [60, 64, 67, 71], { air: 0.08, attack: 2.0, release: 1.6 }), 0, 0.06, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  geo: { FOOT, GX, NX, PX, PB, PILE },
  D, FLY, strokes, nHop, pileDone, glints, nTurn, nRakeLand, nDry, nParched, sand0, puffs, crack, weed,
  bottleUp, mintGo, mintDur, mintLand, wow, pops, crouch, leap, splash, burst, gTurn, gRakeLand, tail,
});
console.log("strokes", strokes.map((s) => `${s.who}${s.t.toFixed(2)}`).join(" "));
console.log("pileDone", pileDone.toFixed(2), "pops", pops.map((p) => p.pop.toFixed(2)).join(" "));
console.log("pop lands", pops.map((p) => p.land.toFixed(2)).join(" "));
console.log("burst lands", burst.map((b) => b.land.toFixed(2)).join(" "));
