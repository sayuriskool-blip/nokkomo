// Sound of video 4. Times come from the same functions as the picture (ring, tring, _ph). node make-sound.mjs -> work/mix.wav
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
import * as V from "file:///C:/Users/PC/Nokkomo-3D/shared-noki/voice.mjs";
const { SR, rr, rnd, biquad, norm, NOTE } = A, PI2 = 2 * Math.PI, D = 10;
A.seedRand(4);
const tr = A.track(D + 2.5), put = (c, t, v = 1, p = 0) => A.mix(tr, c, t, v, p);
const clip = (len, f) => { const n = Math.round(len * SR), o = new Float32Array(n); for (let i = 0; i < n; i++) o[i] = f(i / SR, i); return o; };
const nz = (len) => clip(len, () => rnd() * 2 - 1), env = (x, f) => { for (let i = 0; i < x.length; i++) x[i] *= f(i / SR); return x; };
const c01 = (x) => Math.min(1, Math.max(0, x)), ss = (x) => { x = c01(x); return x * x * (3 - 2 * x); };
// ---- the picture's clocks
const t6 = 6.02, ring = (x) => x < t6 ? 0 : 5 * (x - t6) + 2.2 * (x - t6) ** 2, tring = (d) => t6 + (-5 + Math.sqrt(25 + 8.8 * Math.abs(d))) / 4.4;
// film time F <-> story time T, same as the first lines of scene.pipe
const Tof = (F) => F < 6.45 ? F : F < 8.87 ? 6.25 + (F - 6.45833) * 1.0759 : 8.875 + (F - 8.875) * 1.03846;
const Fof = (T) => T < 6.25 ? T : T < 8.86 ? 6.45833 + (T - 6.25) / 1.0759 : 8.875 + (T - 8.875) / 1.03846;
const step = (k) => (k / 2 - 0.15) / 3;                                  // a foot is planted here (same as _steps in the scene)
const HIT = Fof(tring(16.75));                                                // the front reaches the bus

// ---- music: 120 bpm, 5 bars = 10 s, so it loops by itself. Stops dead at the failed shout, comes back with the ring.
const pluck = (m, len = .5, br = .5) => { const f = NOTE(m); return clip(len, (s) => (Math.sin(PI2 * f * s) + br * .5 * Math.sin(PI2 * 2 * f * s) * Math.exp(-s * 9) + br * .25 * Math.sin(PI2 * 4.01 * f * s) * Math.exp(-s * 22)) * Math.exp(-s * 5.5) * Math.min(1, s / .003) * Math.min(1, (len - s) / .03)); };
const bass = (m, len = .22) => { const f = NOTE(m); return clip(len, (s) => (Math.sin(PI2 * f * s) + .35 * Math.sin(PI2 * 2 * f * s)) * Math.min(1, s / .006) * Math.min(1, (len - s) / .06) * Math.exp(-s * 3)); };
const bells = () => norm(env(biquad(nz(.07), "hp", 6500), (s) => Math.exp(-s / .016)));
const bars = [[0, [60, 64, 67, 72], 36], [2, [57, 60, 65, 69], 41], [6, [60, 65, 69, 72], 41], [8, [59, 62, 67, 74], 43]];
const M = .12;
for (const [b, ch, bs] of bars) for (let e = 0; e < 8; e++) {
  const t = b + e * .25; if (t > 2.6 && t < 6.2) continue;
  const up = t > 6 ? 1.15 : 1; put(pluck(ch[[0, 2, 1, 3, 2, 3, 1, 2][e]] + 12, .5), t, M * up * (e % 2 ? .7 : 1), e % 2 ? .35 : -.35);
  if (e % 2 === 0) put(bass(bs + (e % 4 ? 12 : 0)), t, M * 1.25 * up); put(bells(), t + (e % 2 ? .008 : 0), M * (e % 2 ? .22 : .42), .2); }
// the "stop": the last note sags
put(clip(.5, (s) => Math.sin(PI2 * (NOTE(65) * s - 330 * s * s * .55)) * Math.exp(-s * 6) * Math.min(1, s / .004)), 2.62, .10);
// dry-desert twang, two notes (own, plucked string), while the face is on
const twang = (m, len = 1.5) => { const f = NOTE(m), N = Math.round(SR / f), o = new Float32Array(Math.round(len * SR)); for (let i = 0; i < N; i++) o[i] = rnd() * 2 - 1; for (let i = N; i < o.length; i++) o[i] = .4985 * (o[i - N] + o[i - N + 1 > 0 ? i - N + 1 : i - N]); return norm(env(o, (s) => Math.min(1, (len - s) / .2) * (1 + .25 * Math.sin(PI2 * 5 * s)))); };
put(twang(40), 3.42, .17, -.2); put(twang(47), 3.67, .12, .1); put(twang(46), 3.92, .15, .2);

// ---- bus engine. shot 1 inside (low, close), shot 2 outside pulling away, then gone
const engine = (len, f, g) => { let ph = 0, lp = 0; return norm(clip(len, (s) => { ph += f(s) / SR; const saw = 2 * (ph % 1) - 1, p2 = 2 * ((ph * .5) % 1) - 1; lp += (saw * .6 + p2 * .7 + (rnd() * 2 - 1) * .35 - lp) * .035; return lp * 1.6 * g(s) * (1 + .18 * Math.sin(PI2 * ph * .25)); })); };
put(engine(1.12, (s) => 62 + 16 * s, (s) => Math.min(1, (1.12 - s) / .03)), 0, .22);
put(engine(1.9, (s) => 80 + 34 * s - 10 * s * s, (s) => Math.min(1, s / .03) * Math.exp(-s * 1.7) * Math.min(1, (1.9 - s) / .4)), 1.10, .34, .15);
put(env(biquad(nz(1.1), "lp", 420), (s) => Math.min(1, s / .02) * Math.min(1, (1.1 - s) / .03)), 0, .10);   // cabin air
// ---- feet in the snow: one crunch for every planted foot of the run
for (let k = 0; k < 14; k++) { const t = step(k); if (t < 0 || t > 1.72) continue; const out = t > 1.1; put(A.crunch({ len: .15, squeak: .3, low: .6, grains: 260 }), t - .012, (out ? .42 : .26) * rr(.85, 1.1), k % 2 ? .22 : -.22); }
for (const t of [9.617, 9.783, 9.95]) put(A.crunch({ len: .15, squeak: .3, low: .6, grains: 260 }), Fof(t) - .012, .26 * rr(.85, 1.1), .1);
// ---- skid: snow scraped for half a second, spray falling
put(norm(env(biquad(nz(.56), "bp", (i) => 1900 - 1300 * i / (.56 * SR), .8), (s) => Math.min(1, s / .02) * (1 - s / .56) ** 1.3 * (.75 + .25 * Math.sin(PI2 * 31 * s)))), 1.72, .62);
put(A.crunch({ len: .34, squeak: .15, low: .8, grains: 700 }), 1.95, .30);
// ---- breath in, the shout that is only dust
put(V.gasp({ len: .30 }), 2.28, .30);
put(V.dry({ len: .52, f0: 330 }), 2.645, .62);
put(norm(env(biquad(nz(.55), "bp", (i) => 900 - 600 * i / (.55 * SR), .6), (s) => Math.min(1, s / .012) * Math.exp(-s * 8))), 2.65, .55, .1);
for (let i = 0; i < 22; i++) put(A.tick({ freq: rr(2600, 5200), ring: .004, body: .1, bright: .5 }), 2.86 + .5 * rnd() ** 1.4, rr(.02, .07), rr(-.2, .6));   // grains landing
// ---- the street dries: sizzle, earth cracking outwards
put(norm(env(biquad(nz(.9), "hp", 3800), (s) => ss(s / .1) * (1 - ss((s - .25) / .6)) * (.7 + .3 * rnd()))), 2.80, .10);
for (let i = 0; i < 26; i++) { const q = i / 26; put(A.tick({ freq: rr(700, 1900), ring: .006, body: .8, bright: .7 }), 2.82 + .75 * q ** .8 + rr(0, .02), rr(.10, .26) * (1 - .4 * q), rr(-.7, .7)); }
put(A.rumble(1.2, { f: 80 }), 2.8, .20);
// ---- desert wind until the big silence
put(norm(env(biquad(nz(3.15), "bp", (i) => 430 + 170 * Math.sin(PI2 * i / SR * .55) + 60 * Math.sin(PI2 * i / SR * 1.7), 3.2), (s) => ss(s / .7) * (1 - ss((s - 2.62) / .36)) * (.75 + .25 * Math.sin(PI2 * .8 * s)))), 2.87, .30, -.15);
put(norm(env(biquad(nz(3.1), "hp", 5200), (s) => ss(s / .8) * (1 - ss((s - 2.55) / .4)))), 2.9, .035, .2);
// lamps die with small clicks, dry cough, tongue, cactus, tumbleweed
for (const [t, p] of [[3.12, .5], [3.25, -.4], [3.38, .6], [3.52, -.6], [3.7, .3]]) put(A.tick({ freq: 1500, ring: .01, body: .5 }), t, .10, p);
put(V.dry({ len: .22, f0: 380 }), 3.345, .40); put(A.plip({ freq: 420, len: .07 }), 3.45, .22);
put(clip(.28, (s) => Math.sin(PI2 * (190 * s + 260 * s * s) + 2.2 * Math.sin(PI2 * 17 * s)) * Math.exp(-s * 13) * Math.min(1, s / .004)), 3.64, .26, -.45);
for (const q of [.283, .617, .95]) put(A.swish({ len: .16, freq: 3200 }), 3.5 + 1.15 * q - .06, .15, .6 - 1.2 * q);
// ---- idea, bottle, pop, mint
put(A.plip({ freq: 1250, len: .06 }), 4.24, .16); put(A.plip({ freq: 1700, len: .07 }), 4.32, .16);
put(A.whoosh({ len: .26, f0: 500, f1: 2600, peak: .7 }), 4.42, .30, .3); put(A.rattle({ n: 9, len: .20, freq: 2600 }), 4.60, .42, .35);
put(A.tick({ freq: 1700, ring: .012, body: 1, bright: .9 }), 4.80, .80, .35); put(A.plip({ freq: 620, len: .06 }), 4.815, .50, .35); put(A.tick({ freq: 2300, ring: .01, body: .5 }), 4.88, .30, .35);
put(clip(.24, (s) => Math.sin(PI2 * (700 * s + 1500 * s * s)) * Math.sin(Math.PI * s / .24) ** 1.2), 4.865, .13, .2);
put(A.tink({ freq: 2900, len: .35 }), 5.105, .42); put(A.tick({ freq: 900, ring: .012, body: 1, bright: .4 }), 5.13, .65);      // mint in, beak shut
put(A.fizz(.75, { density: 900, hiss: .16, env: (p) => Math.sin(Math.PI * Math.min(1, p * 1.05)) ** .6 }), 5.15, .42);
for (let i = 0; i < 16; i++) put(A.plip({ freq: rr(900, 2300), len: .035 }), 5.18 + .5 * (i / 16) + rr(0, .02), rr(.07, .18), rr(-.7, .7));
// ---- the huge breath: everything is sucked in, then nothing at all
put(norm(env(biquad(nz(.42), "bp", (i) => 380 * Math.pow(7, i / (.42 * SR)), 1.1), (s) => (s / .42) ** 1.5 * (s > .40 ? (.42 - s) / .02 : 1))), 5.45, .55);
put(V.gasp({ len: .42 }), 5.44, .42); put(clip(.40, (s) => Math.sin(PI2 * (120 * s + 330 * s * s)) * (s / .4) ** 2 * Math.min(1, (.4 - s) / .02)), 5.46, .14);
put(clip(.13, (s) => Math.sin(PI2 * 1150 * s + 3 * Math.sin(PI2 * 23 * s)) * Math.sin(Math.PI * s / .13)), 5.885, .035);           // cheeks straining: a tiny squeak in the silence
// ---- WAIT + the ring
const W = V.WAIT({ len: 1.05, f0: 430 }); put(W, 6.025, .62);
const W2 = V.WAIT({ len: 1.05, f0: 432 }); put(W2, 6.040, .20, -.6); put(W2, 6.052, .20, .6);
const far = biquad(W, "lp", 1300); [[.40, .20, -.5], [.80, .12, .5], [1.2, .06, -.3]].forEach(([d, v, p]) => put(far, 6.025 + d, v, p));         // street echo
put(A.boom({ len: 2.4, f0: 105, f1: 29 }), 6.02, .95); put(A.crunch({ len: .30, squeak: 0, low: 1, grains: 900 }), 6.03, .40);
put(norm(env(biquad(nz(.5), 'bp', (i) => 2600 - 1700 * i / (.5 * SR), .7), (s) => Math.min(1, s / .02) * Math.exp(-s * 7))), 6.05, .34);
const L = 2.35;                                                             // the front rolls away: rumble and spray get lower, duller, quieter with the distance
put(norm(env(biquad(nz(L), "lp", (i) => 1700 / (1 + ring(Tof(t6 + i / SR)) * .30) + 90), (s) => Math.min(1, s / .03) / (1 + ring(Tof(t6 + s)) * .13) * (1 - ss((s - 1.75) / .55)))), 6.03, .62);
put(norm(env(clip(L, (s) => { const d = ring(Tof(t6 + s)), f = 392 * (1 - .22 * c01(d / 17)); return [1, 1.5, 2, 3].reduce((a, h, k) => a + Math.sin(PI2 * f * h * s + k) / (1 + k), 0) * (1 + .3 * Math.sin(PI2 * 7 * s)); }), (s) => Math.min(1, s / .05) * Math.exp(-s * 1.15) * (1 - ss((s - 1.8) / .5)))), 6.04, .13);
// ---- windows: each house rings one note as the front passes, up a pentatonic ladder
const P = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98, 100]; let w = 0;
for (let i = 0; i > -17; i--) for (const q of [-1, 1]) { const y = .9 + 1.62 * i + .3 * q; if (y > -.3 || y < -17.4) continue; const t = Fof(tring(y)), g = 1 / (1 + Math.abs(y) * .05);
  put(A.tick({ freq: 2100 + 60 * w, ring: .008, body: .6, bright: .8 }), t, .34 * g, q * .7); if (q > 0) put(A.chime(P[Math.min(17, w++)] + 12, { len: .8 }), t, .15 * g, q * .45); }
// ---- the bus is hit, brakes, rocks, hisses, doors
const near = (s) => ss((s - 7.35) / .6);
put(engine(1.45, (s) => 58 + (s > .5 ? -22 * ss((s - .5) / .3) : 0), (s) => near(7.35 + s) * Math.min(1, (1.45 - s) / .05)), Fof(7.35), .20);
put(A.boom({ len: .5, f0: 120, f1: 55 }), HIT, .36); put(A.clank({ f: 420, len: .22, bright: .3, thud: .7 }), HIT + .01, .16);
put(norm(env(clip(.32, (s) => { const f = 2350 - 900 * s; return Math.sin(PI2 * f * s) + .6 * Math.sin(PI2 * f * 1.51 * s) + .5 * (rnd() * 2 - 1); }), (s) => Math.min(1, s / .02) * (1 - s / .32) ** .8)), HIT + .015, .17);
put(A.clank({ f: 180, len: .2, bright: .2, thud: .6 }), Fof(8.16), .16);
put(A.steam(.55), Fof(8.365), .55, -.25); put(A.steam(.3), Fof(8.20), .22, .1);
put(A.whoosh({ len: .22, f0: 260, f1: 700, peak: .7 }), Fof(8.36), .25, -.2); put(A.clank({ f: 330, len: .16, bright: .25, thud: 1 }), Fof(8.575), .32, -.25);
put(A.chime(88, { len: .7 }), Fof(8.60), .20, -.2); put(A.chime(84, { len: .9 }), Fof(8.74), .20, -.2);
// ---- joy: hop, land, hop, land
put(V.say([["w", "ua", .13, .95, 1.35], ["h", "uu", .30, 1.45, 1.2]], { f0: 470, vib: .02 }), Fof(8.95), .40);
put(clip(.2, (s) => Math.sin(PI2 * (300 * s + 1100 * s * s)) * Math.sin(Math.PI * s / .2)), Fof(8.93), .14); put(A.plip({ freq: 260, len: .09 }), Fof(9.235), .42);
put(V.laugh(3, { f0: 520 }), Fof(9.30), .28); put(clip(.14, (s) => Math.sin(PI2 * (380 * s + 1300 * s * s)) * Math.sin(Math.PI * s / .14)), Fof(9.33), .10); put(A.plip({ freq: 290, len: .08 }), Fof(9.535), .34);
// ---- snow gust; the bus pulls away again and hands over to frame 0
put(A.whoosh({ len: .62, f0: 420, f1: 1900, peak: .5, q: .8 }), Fof(9.44), .42);
put(engine(.44, (s) => 48 + 14 * ss(s / .42), (s) => ss(s / .25)), Fof(9.58), .22); put(env(biquad(nz(1.15), "lp", 420), (s) => ss(s / .1)), Fof(8.85), .10);
// one near silence, one loop
const n10 = D * SR; for (const c of [tr.L, tr.R]) { for (let i = n10; i < c.length; i++) c[i - n10] += c[i] * Math.exp(-(i - n10) / SR * 2);
  for (let i = Math.round(5.80 * SR); i < Math.round(6.02 * SR); i++) { const t = i / SR; c[i] *= t < 5.87 ? 1 - .94 * ss((t - 5.80) / .07) : .06 + (t > 5.88 ? .5 * ss((t - 5.88) / .01) * 0.6 : 0); } }
const out = { L: tr.L.slice(0, n10), R: tr.R.slice(0, n10), sec: D };
for (const c of [out.L, out.R]) for (let i = 0; i < c.length; i++) c[i] = Math.tanh(c[i] * 1.15);
A.writeWav("C:/Users/PC/Nokkomo-3D/4-last-bus/work/mix.wav", out);
const rms = (t, w) => { let s = 0, n = 0; for (let i = Math.round(t * SR); i < (t + w) * SR && i < n10; i++, n++) s += out.L[i] ** 2 + out.R[i] ** 2; return 10 * Math.log10(s / n / 2 + 1e-9); };
let line = ""; for (let t = 0; t < 10; t += .25) line += t.toFixed(2) + ":" + rms(t, .25).toFixed(0) + " "; console.log(line); console.log("silence 5.88-6.01:", rms(5.88, .12).toFixed(1), " hit:", HIT.toFixed(3), " first/last ms:", out.L[0].toFixed(3), out.L[n10 - 1].toFixed(3));
