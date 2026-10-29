// Cauldron soup: ASMR soundtrack + shared timing.
// Every sound is placed here; the same times (and the bubble positions) go to assets/timing.js (window.T), so
// index.html animates each hit on exactly the frame it is heard.   Run from the project folder:  node tools/make-audio.mjs
import * as A from "../../_shared/tools/asmr.mjs";

const DUR = 9.0, SR = A.SR;
A.seedRand(1429);
const tr = A.track(DUR);
const T = {};

// ---------------------------------------------------------------- custom thick-soup sounds (built from the kit primitives)
const noise = (n) => Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// deep wet "blop" of a thick-soup bubble: a low rising plip + a soft low-passed body thump, all softened
function blop({ freq = 300, len = 0.11, body = 0.6 } = {}) {
  const n = Math.round((len + 0.05) * SR), out = new Float32Array(n);
  const p = A.plip({ freq, len });
  for (let i = 0; i < p.length; i++) out[i] += p[i];
  const lw = A.biquad(noise(n), "lp", 420, 0.9);
  for (let i = 0; i < n; i++) {
    const s = i / SR;
    out[i] += (Math.sin(2 * Math.PI * freq * 0.55 * s) * 0.7 + lw[i] * 2.2) * body * Math.exp(-s / (len * 0.28)) * Math.min(1, s * 900);
  }
  return norm(A.biquad(out, "lp", 2400, 0.7));
}
// a pumpkin chunk landing in the soup: heavy low plop + a small wet splash
function plop({ freq = 140 } = {}) {
  const n = Math.round(0.34 * SR), out = new Float32Array(n);
  const b = blop({ freq, len: 0.17, body: 1.1 });
  for (let i = 0; i < b.length; i++) out[i] += b[i];
  const sp = A.biquad(A.biquad(noise(n), "bp", 1500, 0.8), "lp", 4200);
  const d0 = Math.round(0.006 * SR);
  for (let i = 0; i + d0 < n; i++) { const s = i / SR; out[i + d0] += sp[i] * 1.5 * Math.exp(-s / 0.045) * Math.min(1, s * 600); }
  return norm(out);
}
// soft low viscous swish of the wooden spoon going round
const stir = (len) => norm(A.biquad(A.swish({ len, freq: 650 }), "lp", 1300, 0.7));
// a gentle simmer bed: very quiet low-passed noise breathing slowly
function simmer(dur) {
  const n = Math.round(dur * SR), lw = A.biquad(A.biquad(noise(n), "lp", 260, 0.8), "hp", 60);
  for (let i = 0; i < n; i++) { const s = i / SR; lw[i] *= (0.75 + 0.25 * Math.sin(s * 5.1) * Math.sin(s * 1.7 + 1)) * Math.min(1, s / 0.05, (dur - s) / 0.4); }
  return norm(lw);
}
// the sip: a soft rising slurp
const slurp = () => norm(A.biquad(A.biquad(noise(Math.round(0.26 * SR)), "bp", (i) => 700 + i * 0.12, 2.2).map((v, i, a) => v * Math.sin((Math.PI * i) / a.length) ** 2), "lp", 2600));

// ---------------------------------------------------------------- geometry shared with index.html
// soup surface ellipse (stage px): centre (540, 1114), usable bubble zone rx 112, ry 28
const SX = 540, SY = 1114, BRX = 112, BRY = 34;
T.surface = [SX, SY];
const CLOSE_S = 2.8; // camera zoom during the hook
const panClose = (x) => Math.max(-0.85, Math.min(0.85, ((x - SX) * CLOSE_S) / 540 * 0.85));
const panWide = (x) => Math.max(-0.85, Math.min(0.85, (x - SX) / 540 * 0.85));

// ---------------------------------------------------------------- 0 – 2.42  the hook: stirring + bubbles + chunks (close-up)
T.chunks = [0.74, 1.33, 1.87];
T.chunkX = [[468, 1112], [606, 1120], [520, 1106]];
// 4 stirring circles, one soft swish each (the swish swells through the circle)
T.stir = [0.3, 0.82, 1.34, 1.86, 2.38];
for (let k = 0; k < 4; k++) A.mix(tr, stir(T.stir[k + 1] - T.stir[k]), T.stir[k], 0.17 + k * 0.01, -0.2 + 0.1 * k);
T.tap = 2.43; // the spoon taps the iron rim and rests: a woody tock
A.mix(tr, A.tick({ freq: 1250, ring: 0.008, body: 0.75, bright: 0.18 }), T.tap, 0.62, -0.45);

// 20 bubbles accelerating (gaps ~0.2 s → ~0.07 s), rising in pitch, sweeping left↔right across the surface
const NA = 20;
T.bub = []; // [t, x, y, r, swell, wide(0/1)]
for (let i = 0; i < NA; i++) {
  const k = i / (NA - 1);
  let t = 0.05 + 2.3 * Math.pow(k, 0.72);
  for (const c of T.chunks) if (Math.abs(t - c) < 0.045) t = c + 0.05; // keep a clear gap around each plop
  const x = SX + BRX * 0.92 * Math.sin(i * 0.95 + 0.4) + A.rr(-12, 12);
  const yr = Math.sqrt(Math.max(0, 1 - ((x - SX) / BRX) ** 2));
  const y = SY + A.rr(-0.85, 0.75) * BRY * yr;
  const r = i === 0 ? 36 : 30 - 14 * k + A.rr(-3, 3);
  const swell = i === 0 ? 0.5 : 0.34 - 0.17 * k + A.rr(-0.03, 0.03);
  T.bub.push([t, x, y, r, swell, 0]);
  const freq = (190 + 270 * k) * A.rr(0.92, 1.08), len = 0.15 - 0.06 * k + A.rr(-0.01, 0.01);
  A.mix(tr, blop({ freq: i === 0 ? 175 : freq, len: i === 0 ? 0.16 : len, body: 0.75 - 0.3 * k }), t, (i === 0 ? 0.8 : 0.6 + 0.12 * k) * A.rr(0.9, 1.05), panClose(x));
}
// pumpkin chunks: heavy plops, each with a splash ring
T.chunks.forEach((t, j) => A.mix(tr, plop({ freq: 128 + j * 14 }), t, 0.85, panClose(T.chunkX[j][0])));

// ---------------------------------------------------------------- 2.45 – 3.45  pull back to the kitchen; Grandpa tastes
T.pull = [2.45, 2.85];
// smaller (we see the whole pot now), quieter bubbles
const WIDE_B = [2.66, 2.8, 2.93, 3.14, 3.24];
WIDE_B.forEach((t, j) => {
  const x = SX + A.rr(-95, 95), yr = Math.sqrt(Math.max(0, 1 - ((x - SX) / BRX) ** 2)), y = SY + A.rr(-0.8, 0.7) * BRY * yr;
  T.bub.push([t, x, y, A.rr(19, 24), 0.22, 1]);
  A.mix(tr, blop({ freq: A.rr(380, 470), len: 0.08, body: 0.4 }), t, A.rr(0.32, 0.4), panWide(x));
});
T.spoonIn = 2.86;
T.dip = 3.02; // Grandpa's tasting spoon dips into the soup by the right rim
T.dipXY = [668, 1110];
A.mix(tr, blop({ freq: 520, len: 0.06, body: 0.3 }), T.dip, 0.3, panWide(T.dipXY[0]));
T.sip = 3.3; // spoon at his beak: a soft slurp
A.mix(tr, slurp(), T.sip - 0.04, 0.3, 0.62);
T.dry = 3.45; // way too salty: dry mouth
T.push = [3.5, 3.82];
T.puffs = [3.92, 4.12];
T.puffs.forEach((t, k) => A.mix(tr, A.crunch({ len: 0.11, squeak: 0, low: 0.08, grains: 260 }), t, 0.24 - k * 0.03, k ? 0.25 : -0.25));
T.pullOut = [4.3, 4.52];

// ---------------------------------------------------------------- 4.42 – 5.03  the mint
T.pop = 4.4; // a mint pops up out of the bottle cap next to Grandma
A.mix(tr, A.tick({ freq: 3300, ring: 0.012, body: 0.3, bright: 0.6 }), T.pop, 0.4, -0.6);
// two quiet bubbles while the camera settles (the pot is in shot)
[[4.55, 1], [4.82, 1]].forEach(([t]) => {
  const x = SX + A.rr(-90, 90), y = SY + A.rr(-14, 12);
  T.bub.push([t, x, y, A.rr(19, 23), 0.22, 1]);
  A.mix(tr, blop({ freq: A.rr(420, 500), len: 0.08, body: 0.35 }), t, 0.28, panWide(x));
});
T.flick = 4.62;
A.mix(tr, A.tick({ freq: 3100, ring: 0.01, body: 0.25, bright: 0.95 }), T.flick, 0.5, -0.6);
A.mix(tr, A.swish({ len: 0.34, freq: 3200 }), T.flick + 0.03, 0.07, 0);
T.catch = 5.03;
A.mix(tr, A.tick({ freq: 2500, ring: 0.02, body: 0.6, bright: 0.6 }), T.catch, 0.8, 0.62);

// ---------------------------------------------------------------- 5.1 WOW: the soup turns fizzy; bubbles rise and pop up a pentatonic scale
T.wow = 5.1;
A.mix(tr, A.fizz(2.5, { density: 700, hiss: 0.12, env: (p) => Math.min(1, p * 12) * (1 - 0.72 * p) }), T.wow, 0.6, 0);
const notes = [72, 74, 76, 79, 81, 84, 86, 88, 91];
T.plips = [5.3, 5.46, 5.61, 5.75, 5.88, 6.0, 6.11, 6.21, 6.33];
T.plips.forEach((t, i) => A.mix(tr, A.plip({ freq: A.NOTE(notes[i]) * A.rr(0.79, 0.81), len: 0.05 + i * 0.002 }), t, 0.5 + i * 0.03, i % 2 ? 0.14 : -0.14));
T.gmaLaugh = 5.24;
T.tail = 5.6;
A.mix(tr, A.fizz(3.4, { density: 190, hiss: 0.06, env: (p) => Math.min(1, p * 5) * Math.pow(1 - p, 1.4) }), T.tail, 0.18, 0);

// ---------------------------------------------------------------- 7.3 – 9  payoff hold: the cauldron bubbles softly again
T.camFinal = [6.95, 7.3];
T.endTag = 7.35;
A.mix(tr, A.chime(84, { len: 1.2 }), T.endTag + 0.05, 0.07, 0);
T.hold = [];
[7.5, 7.92, 8.3, 8.68].forEach((t, j) => {
  const x = SX + [-70, 55, -20, 80][j] + A.rr(-8, 8), y = SY + A.rr(-12, 10);
  T.hold.push([t, x, y, A.rr(22, 27), 0.28]);
  A.mix(tr, blop({ freq: A.rr(240, 330), len: 0.12, body: 0.6 }), t, 0.36 - j * 0.03, panWide(x));
});

// ---------------------------------------------------------------- beds
A.mix(tr, simmer(DUR), 0, 0.05, 0);
A.mix(tr, A.pad(DUR - 2.6, [50, 57, 62, 65], { air: 0.08, attack: 1.0, release: 1.1 }), 2.6, 0.035, 0);

T.bub.sort((a, b) => a[0] - b[0]);
A.writeWav(new URL("../assets/audio/asmr.wav", import.meta.url), tr);
A.writeTiming(new URL("../assets/timing.js", import.meta.url), T);
console.log(`asmr.wav ${DUR}s stereo; ${T.bub.length} bubbles ${T.bub[0][0]}–${T.bub[T.bub.length - 1][0].toFixed(2)} s, ${T.chunks.length} chunks, ${T.plips.length} plips`);
console.log(T.bub.map((b) => b[0].toFixed(3)).join(" "));
