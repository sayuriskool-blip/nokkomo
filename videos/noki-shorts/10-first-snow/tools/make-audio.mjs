// "First snow" ASMR mix + shared timing. Run from the project folder:  node tools/make-audio.mjs
// Writes assets/audio/asmr.wav (9.0 s, stereo) and assets/timing.js (window.T). index.html animates every
// visible hit (footprint, spray, puff, mint, bubble pop, snowflake landing) at exactly these times.
import * as A from "../../_shared/tools/asmr.mjs";

A.seedRand(1026);
const DUR = 9.0;
const tr = A.track(DUR);

// ---- geometry shared with index.html (stage px): feet line, first new print, stride
const FOOT = 1450, P0 = 300, S = 115, BEHIND = 3; // Grandpa walks 3 prints behind Noki
const P = (k) => P0 + k * S;
const side = (k) => ((((k % 2) + 2) % 2) === 0 ? -1 : 1); // even print = left foot (far row), odd = right foot (near row)

// pitch-shift by resampling (f > 1 = higher and shorter): the crunches climb slightly as the walk speeds up
function pitch(x, f) {
  const n = Math.floor(x.length / f), y = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i * f, i0 = Math.floor(p), fr = p - i0; y[i] = x[i0] * (1 - fr) + (x[i0 + 1] || 0) * fr; }
  return y;
}
const hp = (x, f) => A.biquad(x, "hp", f);

// ================= 1. the walk: Noki's 8 steps into fresh snow, accelerating (0.42 s → 0.36 s)
const noki = [0.04];
[0.42, 0.41, 0.4, 0.39, 0.38, 0.37, 0.36].forEach((g) => noki.push(noki[noki.length - 1] + g));
noki.forEach((t, k) => {
  const c = A.crunch({ len: A.rr(0.16, 0.2), squeak: A.rr(0.28, 0.45), low: A.rr(0.32, 0.45), grains: A.rr(400, 500) });
  A.mix(tr, pitch(c, 1 + 0.018 * k + A.rr(-0.01, 0.01)), t, A.rr(0.86, 0.94) + 0.012 * k, side(k) * A.rr(0.45, 0.58));
});

// ================= 2. Grandpa steps exactly into Noki's prints (print k-3), a beat (0.14 s) after Noki's step k
//    -> crunch–crunch pairs. He is off-screen during the close-up, so his crunches are heard once the camera reveals him.
const LAG = 0.14;
const gpa = noki.map((t) => t + LAG); // index i -> print i - 3  (prints -3 … 4)
const GPA_AUDIBLE = 3; // first audible step (print 0, 1.41 s)
gpa.forEach((t, i) => {
  if (i < GPA_AUDIBLE) return;
  const j = i - BEHIND;
  const c = A.crunch({ len: A.rr(0.22, 0.27), squeak: A.rr(0.14, 0.26), low: A.rr(0.55, 0.7), grains: A.rr(330, 420) });
  A.mix(tr, pitch(c, 0.9 + 0.016 * i + A.rr(-0.01, 0.01)), t, A.rr(0.78, 0.86), side(j) * A.rr(0.4, 0.52) - 0.12);
});

// cold breath puffs (soft exhale) on every other step
const puffN = [1, 3, 5, 7].map((k) => noki[k] + 0.06);
const puffG = [3, 5].map((i) => gpa[i] + 0.06);
puffN.forEach((t, i) => A.mix(tr, A.swish({ len: 0.34, freq: A.rr(1200, 1450) }), t, 0.13, 0.35 + 0.05 * i));
puffG.forEach((t) => A.mix(tr, A.swish({ len: 0.38, freq: A.rr(850, 1000) }), t, 0.13, -0.35));

// ================= 3. they stop and turn to camera (a small shuffle crunch each); the cold air dries their mouths
const nTurn = 2.98, gTurn = 3.1, nDry = 3.42, gDry = 4.1;
A.mix(tr, A.crunch({ len: 0.12, squeak: 0.12, low: 0.3, grains: 560 }), nTurn, 0.42, 0.3);
A.mix(tr, A.crunch({ len: 0.13, squeak: 0.08, low: 0.45, grains: 480 }), gTurn, 0.42, -0.3);
// dry crackle as each cracked dry tongue appears
A.mix(tr, hp(A.crunch({ len: 0.09, squeak: 0, low: 0, grains: 900 }), 2200), nDry, 0.34, 0.1);
A.mix(tr, hp(A.crunch({ len: 0.1, squeak: 0, low: 0, grains: 800 }), 1900), gDry, 0.34, -0.1);

// ================= 4. the bottle: pops into Noki's flipper (mints shift), one shake, then a mint flips into each beak
const bottleIn = 4.44, shakes = [4.46, 4.54];
A.mix(tr, A.rattle({ n: 6, len: 0.1, freq: 3100 }), shakes[0], 0.42, 0.15);
A.mix(tr, A.rattle({ n: 9, len: 0.16, freq: 3300 }), shakes[1], 0.55, 0.15);
const mintGo = [4.62, 4.7], mintDur = [0.3, 0.34];
const mintLand = mintGo.map((t, i) => t + mintDur[i]);
A.mix(tr, A.tick({ freq: 3900, ring: 0.008, body: 0.1 }), mintGo[0], 0.32, 0.15);
A.mix(tr, A.tick({ freq: 4100, ring: 0.008, body: 0.1 }), mintGo[1], 0.32, 0.1);
A.mix(tr, A.tick({ freq: 2700, ring: 0.02, body: 0.55 }), mintLand[0], 0.75, 0.4);   // into Noki's beak (right)
A.mix(tr, A.tick({ freq: 2500, ring: 0.022, body: 0.6 }), mintLand[1], 0.75, -0.4);  // into Grandpa's beak (left)

// ================= 5. WOW 5.1: fizz bursts out of both beaks; the bubbles pop one by one and freeze into snowflakes
const wow = 5.1, plant = 5.32;
const FZ = DUR - (wow - 0.02);
A.mix(tr, A.fizz(FZ, { density: 650, hiss: 0.12, env: (p) => {
  const s = p * FZ;
  const a = Math.min(1, s / 0.12);
  return a * (s < 0.5 ? 1 : s < 2.1 ? 1 - 0.6 * ((s - 0.5) / 1.6) : 0.4 - 0.25 * ((s - 2.1) / (FZ - 2.1)));
} }), wow - 0.02, 0.6, 0);
A.mix(tr, A.fizz(0.7, { density: 2200, hiss: 0.2, env: (p) => Math.min(1, p * 20) * (1 - p) ** 1.5 }), wow - 0.02, 0.5, 0);
// the tossed bottle plants itself upright in the snow
A.mix(tr, A.crunch({ len: 0.14, squeak: 0, low: 0.9, grains: 300 }), plant, 0.45, 0.05);

// 16 bubbles in two mirror-image clusters (left from Grandpa's beak, right from Noki's), popping bottom row → top row,
// ping-ponging left/right with rising pitch; each pop freezes into a snowflake that drifts down and lands with a tick.
const C = (P(4) + P(7)) / 2; // symmetry line between the two of them (Grandpa ends on print 4, Noki on print 7)
const flakes = [];
const ROWS = [0, 1, 2, 3];
ROWS.forEach((r) => {
  const y = FOOT - 360 - r * 105;
  const sh = r % 2 ? 8 : -6;
  const pair = [[548 + sh, "outer"], [612 - sh, "inner"]];
  const order = [[pair[0], -1], [pair[0], 1], [pair[1], -1], [pair[1], 1]];
  order.forEach(([[xl, kind], sgn]) => {
    const x = sgn < 0 ? xl : 2 * C - xl;
    const drift = (kind === "outer" ? -14 : 8) * (sgn < 0 ? 1 : -1);
    flakes.push({ x, y, lx: x + drift, ly: FOOT + 22 + r * 9 + A.rr(0, 6), src: sgn < 0 ? "g" : "n", row: r });
  });
});
flakes.forEach((f, i) => {
  f.pop = 5.4 + i * 0.046;
  f.land = f.pop + 0.12 + (f.ly - f.y) / 640;
  const pan = Math.max(-0.85, Math.min(0.85, ((f.x - C) / 420) * 0.85));
  A.mix(tr, A.plip({ freq: 680 + i * 62, len: 0.05 }), f.pop, 0.34 + i * 0.006, pan);
  A.mix(tr, A.tink({ freq: 3900 + i * 85, len: 0.3 }), f.pop + 0.025, 0.12, pan); // the freeze shimmer
  A.mix(tr, A.tick({ freq: 4300 + f.row * 300 + A.rr(-150, 150), ring: 0.009, body: 0.04, bright: 0.85 }), f.land, A.rr(0.3, 0.38), pan);
});

// ================= 6. hold: quiet fizz tail (above), a soft breeze, a very quiet pad under everything,
//    and one last soft glint run along the matched trail (prints -1 … 4, left -> right) once the camera settles
A.mix(tr, A.swish({ len: 1.7, freq: 700 }), 7.25, 0.09, -0.2);
const HOLD = { s: 0.95, cx: 736 }; // final wide framing (index.html uses the same numbers)
const trail = [-1, 0, 1, 2, 3, 4].map((j, i) => {
  const t = 8.0 + i * 0.075, sx = 540 + HOLD.s * (P(j) - HOLD.cx);
  A.mix(tr, A.tick({ freq: 5000 + i * 160, ring: 0.012, body: 0.02, bright: 0.9 }), t, 0.16, Math.max(-0.8, Math.min(0.8, (sx - 540) / 540)));
  return { j, t };
});
A.mix(tr, A.pad(DUR, [62, 66, 69, 76], { air: 0.08, attack: 2.0, release: 1.6 }), 0, 0.07, 0);

A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), {
  geo: { FOOT, P0, S, BEHIND },
  noki, gpa, puffN, puffG, nTurn, gTurn, nDry, gDry,
  bottleIn, shakes, mintGo, mintDur, mintLand, wow, plant, C, flakes, HOLD, trail,
});
console.log("noki", noki.map((t) => t.toFixed(2)).join(" "));
console.log("gpa ", gpa.map((t) => t.toFixed(2)).join(" "));
console.log("pops", flakes.map((f) => f.pop.toFixed(2)).join(" "));
console.log("land", flakes.map((f) => f.land.toFixed(2)).join(" "));
