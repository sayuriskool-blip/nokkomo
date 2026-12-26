// THE MINT WORKS: every sound sits on the time its picture uses. node make-audio.mjs -> mix.wav + a level check.
// Times marked (pipe) are read from scene.pipe or are the same keys as there; 120 bpm, one beat = 0.5 s = 12 frames.
import { readFileSync } from "node:fs";
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
const D = "C:/Users/PC/Nokkomo-3D/2-the-mint-works/", src = readFileSync(D + "scene.pipe", "utf8");
const num = (n) => Number(src.match(new RegExp(`^${n} = ([-\\d.]+)`, "m"))[1]);
const RT0 = num("RT0"), RT1 = num("RT1"), HJ = num("HJ");             // (pipe) on the rail, off the rail, the hero's press hit
export const E = { flip: 0.5, stop: 0.70, mouth: 1.34, reveal: 1.5, press: HJ, eject: 4.5, rail: RT0, off: RT1, splash: 6.5, load: 7.38, launch: 7.5, muzzle: 7.78, pop: 8.36, apex: 8.88, back: 9.3, snap: 9.5 };
const tr = A.track(10), bed = A.track(10), { SR, rr } = A;
A.seedRand(29);
const put = (c, t, v, p = 0) => A.mix(tr, c, t, v, p);
const lp = (x, f) => A.norm(A.biquad(x, "lp", f)), hp = (x, f) => A.norm(A.biquad(x, "hp", f));
const sum = (len, ...parts) => { const o = new Float32Array(Math.round(len * SR)); for (const [c, t, v] of parts) { const k = Math.round(t * SR); for (let i = 0; i < c.length && k + i < o.length; i++) o[k + i] += c[i] * v; } return A.norm(o); };
const inside = (t) => Math.max(0, Math.min(1, (t - 1.1) / 0.4)) * Math.max(0, Math.min(1, (8.45 - t) / 0.2));   // how much we are in the works
const wet = (t) => (t > E.splash && t < 7.55 ? 1 : 0);                                                         // under the fizz everything is duller

// ---- the bottle: a tiny rattle, the flip-top, the dive
for (const [t, v] of [[0.06, 0.10], [0.15, 0.13], [0.24, 0.13], [0.33, 0.09]]) put(A.rattle({ n: 4, len: 0.06, freq: 2700 }), t, v, rr(-0.25, 0.25));
put(sum(0.3, [A.tick({ freq: 1750, ring: 0.02, body: 0.9, bright: 0.9 }), 0, 1], [A.clank({ f: 900, len: 0.08, bright: 0.2, thud: 0.6 }), 0, 0.35], [A.plip({ freq: 420, len: 0.06 }), 0.004, 0.5]), E.flip, 0.95);
put(A.swish({ len: 0.2, freq: 1500 }), E.flip + 0.01, 0.16);
put(A.tick({ freq: 1150, ring: 0.02, body: 0.9, bright: 0.25 }), E.stop, 0.42);
put(A.whoosh({ len: 0.95, f0: 220, f1: 2400, peak: 0.72, q: 0.8 }), E.mouth - 0.68, 0.62);
// ---- the reveal: a deep breath of the hall
put(A.boom({ len: 1.9, f0: 82, f1: 40 }), E.reveal, 0.42);
put(A.chime(77, { len: 2.2 }), E.reveal, 0.17, -0.3); put(A.chime(81, { len: 2.2 }), E.reveal + 0.02, 0.15, 0.3); put(A.chime(84, { len: 2.4 }), E.reveal + 0.04, 0.14);
put(A.rumble(7.0, { f: 110, env: (p) => Math.min(1, p * 9) * Math.min(1, (1 - p) * 9) }), 1.35, 0.08);
// ---- the clockwork: gears tick on the eighths and ratchet while they turn (M steps from +0.13 to +0.42 s in each beat)
for (let b = 2; b < 17; b++) {
  const t = b * 0.5, g = inside(t) * (wet(t) ? 0.3 : 1) * (t > 2.9 && t < 4.7 ? 0.55 : 1), side = b % 2 ? 0.45 : -0.45;
  if (g < 0.05) continue;
  put(A.clank({ f: b % 2 ? 1180 : 1480, len: 0.09, bright: 0.5, thud: 0.1 }), t, 0.25 * g, side);
  put(A.clank({ f: b % 2 ? 1760 : 1980, len: 0.05, bright: 0.5, thud: 0 }), t + 0.25, 0.16 * g, -side);
  for (let k = 0; k < 5; k++) put(A.tick({ freq: rr(2100, 2500), ring: 0.006, body: 0.2, bright: 0.4 }), t + 0.14 + k * 0.057, 0.08 * g, side * 0.7);
}
// ---- pistons: they kick up on every beat, left and right rows in turn, with a puff of steam
for (let b = 3; b < 17; b++) {
  const t = b * 0.5, g = inside(t) * (wet(t) ? 0.35 : 1) * (t >= 2.9 && t < 4.6 ? 0.4 : 1), p = b % 2 ? 0.55 : -0.55;
  if (g < 0.05) continue;
  put(A.boom({ len: 0.22, f0: 130, f1: 62 }), t, 0.22 * g, p); put(A.steam(0.2), t + 0.05, 0.08 * g, p);
}
// ---- the press: one heavy hit a second. 2.0 far below, 3.0 on the way down, 4.0 is the hero's
const chunk = (() => { const n = Math.round(0.22 * SR), w = Float32Array.from({ length: n }, () => A.rnd() * 2 - 1), a = A.biquad(w, "bp", 900, 0.8), b = A.biquad(w, "bp", 2600, 0.9); for (let i = 0; i < n; i++) { const s = i / SR; a[i] = a[i] * Math.exp(-s / 0.045) + 0.5 * b[i] * Math.exp(-s / 0.018); } return A.norm(a); })();   // the metal-on-metal slam a phone speaker can play
const stamp = (heavy) => sum(1.3, [A.boom({ len: 0.8, f0: 135, f1: 46 }), 0, 0.85], [A.clank({ f: 210, len: 0.55, bright: 0.45, thud: 0.9 }), 0, 0.85], [chunk, 0, 0.9], [A.clank({ f: 430, len: 0.4, bright: 0.7, thud: 0.3 }), 0, 0.5], [A.clank({ f: 640, len: 0.2, bright: 0.6, thud: 0 }), 0, 0.34 * heavy], [A.crunch({ len: 0.09, squeak: 0, low: 0.2 }), 0, 0.35 * heavy]);
put(lp(stamp(0.3), 1800), 2, 0.38); put(stamp(0.7), 3, 0.62); put(stamp(1), E.press, 1.45); put(chunk, 3, 0.35); put(chunk, E.press, 0.95); put(A.clank({ f: 520, len: 0.5, bright: 0.8, thud: 0.2 }), E.press, 0.42);
put(A.steam(0.5), 3.12, 0.10, 0.3); put(A.steam(0.65), E.press + 0.12, 0.20, -0.25);
put(A.tink({ freq: 1900, len: 0.3 }), 3.22, 0.10, 0.25); put(A.tink({ freq: 2500, len: 0.3 }), 3.47, 0.12, 0.5);
for (let k = 0; k < 6; k++) put(A.clank({ f: 900 + 45 * k, len: 0.04, bright: 0.4, thud: 0.1 }), 3.34 + k * 0.045, 0.12 + 0.012 * k, -0.35 + 0.06 * k);   // the table steps round
put(A.clank({ f: 520, len: 0.12, bright: 0.4, thud: 0.8 }), 3.62, 0.34);                                                    // the blank locks into place
put(A.whoosh({ len: 0.16, f0: 900, f1: 260, peak: 0.85 }), E.press - 0.145, 0.22);
put(A.chime(89, { len: 1.1 }), 4.25, 0.17, 0.1); put(A.chime(96, { len: 0.9 }), 4.25, 0.06, -0.1);                          // there it is: the perfect mint
// ---- up it pops, and down the glass rail. Rail position and pan follow the picture
put(sum(0.25, [A.plip({ freq: 520, len: 0.09 }), 0, 1], [A.clank({ f: 700, len: 0.07, bright: 0.3, thud: 0.3 }), 0, 0.45]), E.eject, 0.50);
put(sum(0.6, [A.tink({ freq: 2350, len: 0.5 }), 0, 0.7], [A.tick({ freq: 3300 }), 0, 1]), E.rail, 0.52, 0.1);
const ang = (t) => (72.3 - 232.3 * Math.min(1, ((t - RT0) / (RT1 - RT0)) ** 1.25 * 1.25)) * Math.PI / 180, pan = (t) => 0.75 * Math.cos(ang(t));
{ const len = RT1 - RT0 + 0.03, n = Math.round(len * SR), w = Float32Array.from({ length: n }, () => A.rnd() * 2 - 1);
  const a = A.biquad(w, "bp", (i) => 1500 + 1500 * i / n, 9), b = A.biquad(w, "bp", (i) => 3300 + 2300 * i / n, 14), L = new Float32Array(n), R = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = i / n, t = RT0 + p * len, th = (pan(t) + 1) * Math.PI / 4, wob = 0.75 + 0.25 * Math.sin(2 * Math.PI * (14 + 12 * p) * p * len), v = (a[i] + 0.6 * b[i]) * wob * Math.min(1, p * 14) * Math.min(1, (1 - p) * 20) * (0.55 + 0.45 * p); L[i] = v * Math.cos(th); R[i] = v * Math.sin(th); }
  let pk = 0; for (const v of L) pk = Math.max(pk, Math.abs(v)); for (const v of R) pk = Math.max(pk, Math.abs(v));
  const k0 = Math.round(RT0 * SR); for (let i = 0; i < n; i++) { tr.L[k0 + i] += L[i] / pk * 0.34; tr.R[k0 + i] += R[i] / pk * 0.34; } }
for (let k = 1; k < 12; k++) { const t = RT0 + 0.125 * k, on = k % 4 === 3 || k % 4 === 1 ? 1 : 0.7; put(sum(0.4, [A.tick({ freq: 2700 + 95 * k, ring: 0.02 }), 0, 1], [A.tink({ freq: A.NOTE([89, 91, 93, 96, 98, 101][k % 6]), len: 0.35 }), 0, 0.5]), t, 0.42 * on, pan(t)); }
// ---- into the fizz
put(A.whoosh({ len: 0.26, f0: 1300, f1: 420, peak: 0.8 }), RT1, 0.15);
put(sum(0.8, [A.plip({ freq: 210, len: 0.17 }), 0, 1], [A.boom({ len: 0.4, f0: 120, f1: 48 }), 0, 0.7], [A.water(0.6, { env: (p) => (1 - p) ** 2 }), 0.01, 0.55]), E.splash, 0.70);
put(A.fizz(1.15, { density: 900, hiss: 0.16, env: (p) => Math.min(1, p * 30) * (p < 0.75 ? 0.7 + 0.3 * p : Math.max(0, (1 - p) / 0.25)) }), E.splash, 0.50);
put(lp(A.water(1.1, { env: (p) => Math.min(1, p * 8) * Math.min(1, (1 - p) * 6) }), 900), E.splash + 0.03, 0.22);
for (let k = 0; k < 17; k++) { const t = 6.625 + (k * 0.0625) * 0.85; if (t < 7.42) put(A.plip({ freq: rr(480, 1050) * (1 + k * 0.03), len: rr(0.035, 0.07) }), t, rr(0.14, 0.3), rr(-0.8, 0.8)); }
put(chunk, E.launch, 0.45);
// ---- loaded, launched, up the barrel and the whole shaft
put(A.whoosh({ len: 0.46, f0: 160, f1: 1300, peak: 0.96, q: 1.6 }), E.launch - 0.45, 0.20);
put(A.clank({ f: 430, len: 0.12, bright: 0.3, thud: 0.9 }), E.load, 0.48);
put(sum(1.2, [A.boom({ len: 1.0, f0: 160, f1: 48 }), 0, 0.8], [A.plip({ freq: 260, len: 0.12 }), 0, 0.6], [A.steam(0.5), 0.0, 0.3]), E.launch, 0.95);
put(A.whoosh({ len: 0.98, f0: 420, f1: 4200, peak: 0.55, q: 0.8 }), E.launch, 0.62);
for (let k = 0; k < 7; k++) put(A.tick({ freq: 1500 + 190 * k, ring: 0.01, body: 0.2, bright: 0.5 }), 7.585 + 0.032 * k, 0.15, k % 2 ? 0.4 : -0.4);  // the ring lights flick past
put(A.whoosh({ len: 0.22, f0: 500, f1: 1500, peak: 0.4 }), 7.92, 0.18, 0.7); put(A.whoosh({ len: 0.2, f0: 700, f1: 1900, peak: 0.4 }), 8.08, 0.18, -0.7);   // floors go by
put(sum(0.3, [A.plip({ freq: 520, len: 0.08 }), 0, 1], [A.tick({ freq: 1500, ring: 0.012, body: 0.9 }), 0, 0.5]), E.pop, 0.62);                              // out of the mouth like a cork
// ---- hang time, back home, snap
put(A.chime(93, { len: 1.0 }), E.apex, 0.11); put(A.chime(89, { len: 1.0 }), E.apex + 0.01, 0.05);
put(A.whoosh({ len: 0.4, f0: 1700, f1: 480, peak: 0.8 }), E.back - 0.38, 0.09);
put(sum(0.3, [A.tick({ freq: 2900, ring: 0.02 }), 0, 1], [A.rattle({ n: 5, len: 0.09, freq: 2600 }), 0.02, 0.7]), E.back, 0.46);
put(A.swish({ len: 0.2, freq: 1300 }), E.snap - 0.2, 0.12);
put(sum(0.35, [A.tick({ freq: 1500, ring: 0.02, body: 1, bright: 0.9 }), 0, 1], [A.clank({ f: 700, len: 0.09, bright: 0.2, thud: 1 }), 0, 0.5], [A.boom({ len: 0.2, f0: 170, f1: 80 }), 0, 0.6]), E.snap, 1.0); put(A.tick({ freq: 1900, ring: 0.018, body: 0.7, bright: 1 }), E.snap, 0.6);

// ---- temp music bed: a small music box over soft low plucks, F major, 120 bpm, five bars that lead back to the first
const pluck = (m, len = 0.42) => { const n = Math.round(len * SR), o = new Float32Array(n), f = A.NOTE(m); for (let i = 0; i < n; i++) { const s = i / SR; o[i] = Math.min(1, s * 700) * (Math.sin(2 * Math.PI * f * s) + 0.35 * Math.sin(4 * Math.PI * f * s) * Math.exp(-s / 0.05)) * Math.exp(-s / (len * 0.3)); } return A.norm(o); };
const bars = [[41, [77, 81, 84, 81]], [38, [74, 77, 81, 77]], [46, [77, 82, 86, 82]], [36, [76, 79, 84, 88]], [41, [81, 84, 89, 84]]];
bars.forEach(([root, arp], bar) => { for (let e = 0; e < 8; e++) { const t = bar * 2 + e * 0.25; if (t > 9.55) continue;
  const v = (t < 1.4 ? 0.6 : 1) * (t > 8.4 ? 0.75 : 1) * (wet(t) ? 0.7 : 1);
  A.mix(bed, A.tink({ freq: A.NOTE(arp[e % 4] + (e === 5 ? 12 : 0)), len: 0.42 }), t, 0.42 * v * (e % 2 ? 0.7 : 1), e % 2 ? 0.25 : -0.25);
  if (e % 2 === 0 && t >= 1.4 && t < 8.4) A.mix(bed, pluck(root + (e % 4 === 2 ? 12 : 0)), t, 0.75 * v); } });
A.mix(bed, A.pad(8.2, [53, 60, 65, 69], { air: 0.04, attack: 1.6, release: 1.2 }), 1.3, 0.35);
for (let i = 0; i < tr.L.length; i++) { const t = i / SR, g = 0.30 * Math.min(1, (10 - t) / 0.35, t / 0.01); tr.L[i] += bed.L[i] * g; tr.R[i] += bed.R[i] * g; }
let p0 = 0; for (const c of ["L", "R"]) for (const v of tr[c]) p0 = Math.max(p0, Math.abs(v));
for (const c of ["L", "R"]) { const x = A.biquad(tr[c], "hp", 48), k = 3.6 / p0; for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * k); tr[c] = x; }   // soft limiting: small sounds stay audible on a phone
A.writeWav(D + "mix.wav", tr);

// ---- check: is each hit louder at its time than just before it?
let pk = 0; for (let i = 0; i < tr.L.length; i++) pk = Math.max(pk, Math.abs(tr.L[i]), Math.abs(tr.R[i]));
for (const [n, t] of [...Object.entries(E), ...[3, 5, 7, 9].map((k) => ["joint" + k, RT0 + 0.125 * k])]) { const at = A.levelAt(tr, t + 0.02, 0.04) / pk, bef = A.levelAt(tr, t - 0.03, 0.04) / pk; console.log(n.padEnd(8), t.toFixed(3), "level", at.toFixed(3), "before", bef.toFixed(3), at > bef * 1.25 ? "ok" : "  (soft)"); }
console.log("first and last 5 ms", A.levelAt(tr, 0.003, 0.005).toFixed(4), A.levelAt(tr, 9.997, 0.005).toFixed(4));
