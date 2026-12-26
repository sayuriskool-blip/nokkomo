// node src/audio.mjs -> work/mix.wav.  All times are the numbers of src/scene.pipe; the flaps land with the panels (layout.json, "land").
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
import * as V from "file:///C:/Users/PC/Nokkomo-3D/shared-noki/voice.mjs";
import { readFileSync } from "node:fs";
const ROOT = "C:/Users/PC/Nokkomo-3D/6-group-chat-lore/", { SR, rr, rnd, biquad, norm } = A, tr = A.track(10);
A.seedRand(4711);
const m = (c, t, v, p = 0) => A.mix(tr, c, Math.max(0, t), v, p), n_ = (len) => Float32Array.from({ length: Math.round(len * SR) }, () => rnd() * 2 - 1);
const land = JSON.parse(readFileSync(ROOT + "layout.json", "utf8")).map((p) => ({ ...p, land: p.land < 6.5 ? p.land : 6.66 + (p.land - 6.66) * .93 }));   // same squeeze as pt_ in scene.pipe
// ---- instruments
const env = (x, f) => { const n = x.length; for (let i = 0; i < n; i++) x[i] *= f(i / n, i / SR); return x; };
const pluck = (midi, len = .5, bright = .5) => { const f = A.NOTE(midi), n = Math.round(len * SR), o = new Float32Array(n); for (let i = 0; i < n; i++) { const t = i / SR; o[i] = (Math.sin(2 * Math.PI * f * t) + bright * .5 * Math.sin(4 * Math.PI * f * t) * Math.exp(-t * 14) + bright * .25 * Math.sin(2 * Math.PI * 3.98 * f * t) * Math.exp(-t * 30)) * Math.exp(-t * 7 / len / 1.4) * Math.min(1, t / .003); } return norm(o); };
const flap = (hi = 1) => { const len = .085, x = biquad(n_(len), "bp", (i) => (2600 - 1500 * i / (len * SR)) * hi, .8); return norm(env(x, (p, t) => (p < .55 ? .35 * Math.sin(Math.PI * p / .55) * (.6 + .4 * Math.sin(t * 2 * Math.PI * 42)) : Math.exp(-(p - .55) * 9)))); };   // the clap is .047 s in
const page = (len = .3) => { const x = biquad(n_(len), "bp", (i) => 700 + 3200 * (i / (len * SR)) ** 1.5, .7); return norm(env(x, (p, t) => (Math.sin(Math.PI * p) ** 1.3) * (.65 + .35 * Math.sin(t * 2 * Math.PI * (24 + 30 * p))) + (p > .86 ? .7 * Math.exp(-(p - .86) * 40) : 0))); };
const crack = (hi = 1) => { const len = .06, x = biquad(n_(len), "hp", 1800 * hi, .7); return norm(env(x, (p) => Math.exp(-p * 12) + .55 * Math.exp(-(((p - .32) / .03) ** 2)) + .35 * Math.exp(-(((p - .55) / .03) ** 2)))); };
const sand = (len, f = 5200, grains = 260) => { const x = biquad(n_(len), "bp", f, .5); const g = new Float32Array(x.length); for (let k = 0; k < len * grains; k++) { const s = Math.floor(rnd() * g.length), a = rr(.3, 1), d = Math.round(rr(.001, .004) * SR); for (let i = 0; i < d && s + i < g.length; i++) g[s + i] += a * (1 - i / d); } for (let i = 0; i < x.length; i++) x[i] *= .22 + g[i]; return norm(env(x, (p) => Math.min(1, p * 9) * (1 - p) ** .8)); };
const wind = (len, f = 420) => { const a = biquad(n_(len), "bp", (i) => f * (1 + .35 * Math.sin(i / SR * 2.1) + .2 * Math.sin(i / SR * 5.3 + 1)), 3.2), b = biquad(n_(len), "bp", (i) => 1.9 * f * (1 + .3 * Math.sin(i / SR * 1.7 + 2)), 7); for (let i = 0; i < a.length; i++) a[i] += b[i] * .8; return norm(env(a, (p) => Math.sin(Math.PI * Math.min(1, Math.max(0, p))) ** .6)); };
const squeak = (f0, f1, len) => { const n = Math.round(len * SR), o = new Float32Array(n); let ph = 0; for (let i = 0; i < n; i++) { const p = i / n; ph += (f0 + (f1 - f0) * p + 60 * Math.sin(p * 40)) / SR; o[i] = (Math.sin(2 * Math.PI * ph) + .4 * Math.sin(4 * Math.PI * ph)) * Math.sin(Math.PI * p) ** .7; } return norm(o); };
const thud = (f = 110, len = .22) => { const n = Math.round(len * SR), o = new Float32Array(n), x = biquad(n_(len), "lp", 700); let ph = 0; for (let i = 0; i < n; i++) { const t = i / SR; ph += (f * (1 + 1.2 * Math.exp(-t * 40))) / SR; o[i] = Math.sin(2 * Math.PI * ph) * Math.exp(-t * 16) + x[i] * Math.exp(-t * 60) * .7; } return norm(o); };
const boing = (f = 260, len = .32) => { const n = Math.round(len * SR), o = new Float32Array(n); let ph = 0; for (let i = 0; i < n; i++) { const t = i / SR, p = i / n; ph += f * (1 + .7 * p + .18 * Math.sin(2 * Math.PI * 17 * t) * (1 - p)) / SR; o[i] = Math.sin(2 * Math.PI * ph) * (1 - p) ** 1.6 * Math.min(1, t / .004); } return norm(o); };
const quack = (f = 520, len = .15) => { const n = Math.round(len * SR), o = new Float32Array(n); let ph = 0; for (let i = 0; i < n; i++) { const p = i / n; ph += f * (1.05 - .3 * p) / SR; let y = 0; for (let h = 1; h < 14; h++) y += Math.sin(2 * Math.PI * h * ph) / h ** .5 * (1 / (1 + ((h * f - 1300) / 420) ** 2) + .5 / (1 + ((h * f - 2500) / 500) ** 2)); o[i] = y * Math.min(1, p * 14) * (1 - p) ** .6; } return norm(o); };
const hush = (len, v = "ei", p0 = 1) => V.say([["s", v, len, p0, p0 * .94]], { f0: 330, breath: 1.4, rough: .55 });
// ---- panel 1: the whisper
[.40, .52, .63, .76, .86, .98].forEach((t, i) => m(hush(.10, ["i", "ei", "a", "i", "u", "ei"][i], [1.1, 1.2, 1, 1.15, 1.25, 1.05][i]), t, .30, -.08));
m(A.swish({ len: .16, freq: 1700 }), .26, .10, -.15); m(A.swish({ len: .16, freq: 1900 }), 9.86, .06, .15); m(A.plip({ freq: 900 }), .45, .22, .15);
// ---- whip, the duck tiptoes off with the cookie, whip, breath in, GASP
const tip = (t, v, p) => { m(A.plip({ freq: 760, len: .04 }), t, v, p); m(pluck(74, .12, .4), t, v * .35, p); };
m(page(.18), 1.05, .46, .1); m(A.whoosh({ len: .2, f0: 500, f1: 2400 }), 1.04, .20, .1); tip(1.16, .30, -.1); tip(1.28, .32, .1); m(page(.18), 1.31, .42, .2); m(A.whoosh({ len: .2, f0: 500, f1: 2400 }), 1.30, .18, .3);
m(V.gasp({ len: .24 }), 1.42, .55, .1); m(V.say([["", "a", .30, 1.25, 1.62]], { f0: 520, breath: .5, vib: .03 }), 1.55, .34, .1); m(boing(330, .30), 1.55, .26, .1); m(A.boom({ len: .5, f0: 130, f1: 60 }), 1.56, .34);
for (let i = 0; i < 6; i++) m(A.tick({ freq: 1500 + 90 * i, body: .2 }), 1.68 + i * .072, .10, i % 2 ? .3 : -.2);
// ---- whip back past the duck, the picture drops, curtain, lamp, squash, leap, SMASH
m(page(.18), 2.11, .46, 0); m(A.whoosh({ len: .2, f0: 400, f1: 2000 }), 2.11, .20, .1); tip(2.23, .30, .2); m(quack(700, .07), 2.27, .12, .25); tip(2.33, .28, .25); m(A.whoosh({ len: .2, f0: 1400, f1: 300 }), 2.36, .22); m(A.swish({ len: .28, freq: 1500 }), 2.40, .28, 0); m(flap(.6), 2.52, .30); m(A.tick({ freq: 1700, body: .8 }), 2.44, .26);
m(squeak(260, 170, .20), 2.46, .10); m(boing(300, .3), 2.70, .22); m(A.whoosh({ len: .35, f0: 300, f1: 2400, peak: .4 }), 2.68, .30);
m(A.boom({ len: .9, f0: 120, f1: 38 }), 2.80, .85); m(A.crunch({ len: .3, squeak: 0, low: .8 }), 2.80, .55); m(crack(.6), 2.80, .6, -.3); m(crack(.8), 2.83, .5, .3);
for (let i = 0; i < 12; i++) m(A.clank({ f: rr(500, 1500), len: .12, bright: .3, thud: .5 }), 2.90 + i * .045 + rr(0, .02), .16 * (1 - i / 16), i % 2 ? .5 : -.5);
[[2.98, -.8], [3.03, .8], [3.08, -.4], [3.12, .6], [3.17, -.7]].forEach(([t, p]) => m(A.whoosh({ len: .16, f0: 500, f1: 1800, peak: .5 }), t - .08, .26, p));      // pieces of frame past the lens
m(thud(105), 3.10, .62); m(A.boom({ len: .4, f0: 100, f1: 50 }), 3.10, .28);
// ---- the big tale, and the voice goes
const loud = V.say([["d", "a", .085, 1.05, 1.2], ["d", "e", .085, 1.2, 1.3], ["d", "ai", .13, 1.35, 1.5]], { f0: 470, breath: .06, vib: .02 }); m(loud, 3.15, .52);
m(A.plip({ freq: 520, len: .09 }), 3.17, .35, .3); m(boing(420, .2), 3.18, .14, .3);
m(V.dry({ len: .52, f0: 330 }), 3.50, .55); m(hush(.22, "a", .7), 3.51, .34); m(V.say([["k", "a", .07, .9, .6], ["h", "a", .1, .7, .5]], { f0: 300, rough: 1, breath: .9 }), 3.96, .20);
[3.56, 3.62, 3.68, 3.73, 3.77].forEach((t, i) => m(crack(.8 + .18 * i), t, .42 + .04 * i, .35)); m(A.crunch({ len: .26, squeak: 0, low: .2 }), 3.80, .45, .35);
m(sand(.75, 4600, 900), 3.82, .34, .3); m(sand(.85, 6200, 300), 4.20, .13, .35);
m(A.whoosh({ len: .24, f0: 260, f1: 700 }), 3.82, .20); m(thud(70, .4), 4.02, .60); m(A.boom({ len: .5, f0: 80, f1: 36 }), 4.02, .30); m(sand(.4, 2600, 1200), 4.03, .16);
m(boing(230, .24), 4.02, .16, .4); m(boing(290, .2), 4.12, .09, -.4); m(A.plip({ freq: 260, len: .08 }), 4.16, .26);
// ---- the desert: wind, a tumbleweed, nothing
m(wind(2.1), 3.88, .20, -.1); m(wind(1.6, 610), 4.3, .06, .3);
[[4.50, .6], [4.72, .15], [4.98, -.4]].forEach(([t, p], i) => { m(squeak(1250 + 130 * i, 1700 + 130 * i, .10), t, .055, p); m(sand(.09, 3200, 700), t, .10, p); });
m(squeak(420, 380, .08), 4.60, .05, .4);
// ---- bottle, mint, gulp, breath
m(A.whoosh({ len: .14, f0: 500, f1: 1500 }), 5.35, .10, -.3); m(thud(170, .14), 5.47, .42, -.3); m(A.lid({ clicks: 1, len: .1 }), 5.60, .5, -.3); m(A.tick({ freq: 2500, ring: .03, body: .7 }), 5.605, .55, -.3);
m(A.rattle({ n: 3, len: .09 }), 5.68, .22, -.3); m(squeak(700, 1300, .22), 5.72, .045, -.1); m(A.tick({ freq: 3100, ring: .03, body: .5 }), 5.99, .42); m(A.plip({ freq: 330, len: .1 }), 6.05, .42); m(A.tink({ freq: 2400, len: .25 }), 6.0, .12);
m(A.fizz(.30, { density: 600, hiss: .05, env: (p) => Math.sin(Math.PI * Math.min(1, p * 1.1)) }), 6.02, .20); m(V.gasp({ len: .20 }), 6.11, .30);
// ---- near silence 6.27 to 6.32, then everything
m(A.boom({ len: 1.5, f0: 120, f1: 32 }), 6.325, .95); m(crack(.5), 6.325, .4); const cry = V.say([["w", "aa", .60, .95, 1.28]], { f0: 500, breath: .08, vib: .03 }); m(cry, 6.31, .60); m(V.say([["w", "aa", .55, 1.2, 1.55]], { f0: 500, breath: .1, vib: .03 }), 6.33, .16);
m(A.fizz(1.5, { density: 900, hiss: .06, env: (p) => (1 - p) ** 1.5 }), 6.36, .24); for (let i = 0; i < 16; i++) m(A.plip({ freq: rr(500, 1700), len: .04 }), 6.42 + i * .055 + rr(0, .03), .10, rr(-.7, .7));
m(A.whoosh({ len: 2.0, f0: 180, f1: 3000, peak: .92, q: .9 }), 6.36, .34); m(A.rumble(1.9, { f: 80 }), 6.36, .22);
// every panel lands with a paper clap and one step up the scale
const scale = [50, 57, 62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86], order = land.filter((p) => p.land > 6.4).sort((a, b) => a.land - b.land);
order.forEach((p, i) => { const q = i / (order.length - 1), big = p.level < 3, pan = Math.max(-.8, Math.min(.8, p.x * 2)); m(flap(big ? .6 : .9 + .5 * q), p.land - .047, big ? .60 : .40 + .1 * (i % 4 === 0), pan); if (big) m(thud(150, .12), p.land, .34, pan);
  m(pluck(scale[Math.round(q * (scale.length - 1))] + (i % 2 ? 0 : 12) * (q < .5 ? 1 : 0), .32, .7), p.land, .085 + .05 * q, pan); });
// ---- the stamp, the duck, everybody gasps, the giggle
m(A.boom({ len: 1.1, f0: 105, f1: 34 }), 8.24, .85); m(thud(90, .3), 8.24, .75); m(flap(.5), 8.20, .7); for (const [k, v] of [[50, .16], [62, .13], [66, .10], [69, .10], [74, .09], [78, .07]]) m(pluck(k, 1.5, .8), 8.24, v, (k % 5 - 2) / 5);
const T3 = [7.14, 7.30, 7.44, 7.60, 7.72, 7.86, 8.02, 8.14]; T3.forEach((t, i) => m(V.say([["bdwnypd"[i % 7], ["a", "o", "ai", "e", "a", "ei", "o", "a"][i], .09, .95 + .05 * i, 1 + .055 * i]], { f0: 430, breath: .06 }), t - .02, .24));
m(V.say([["t", "a", .1, 1.1, 1.2], ["d", "aa", .20, 1.35, 1.2]], { f0: 470, breath: .07 }), 8.40, .34); m(A.plip({ freq: 430, len: .1 }), 8.46, .3, .3); m(A.whoosh({ len: .34, f0: 300, f1: 1300, peak: .7 }), 8.44, .14); m(quack(540, .13), 8.60, .46, .35);
[[1, -.6], [1.18, .6], [.9, -.3], [1.32, .3], [1.05, .8]].forEach(([p, pan], i) => { m(V.gasp({ len: .22 + .02 * i }), 8.66 + .012 * i, .20, pan); m(V.say([["", "a", .20, p * 1.2, p * 1.55]], { f0: 520, breath: .4, vib: .03 }), 8.74 + .010 * i, .10, pan); }); m(boing(420, .22), 8.74, .16, -.3);
m(quack(600, .10), 9.03, .22, .35); m(V.laugh(4, { f0: 520 }), 9.0, .26); m(A.whoosh({ len: .66, f0: 260, f1: 1700, peak: .62 }), 9.32, .24, -.3); m(page(.22), 9.72, .16, -.2);
// ---- soft temp music: tiptoe, a build, nothing in the desert, a bright run at the end
[[0, 50], [.30, 57], [.60, 53], [.90, 57], [1.20, 50], [1.80, 49], [2.10, 56], [2.42, 50], [2.54, 53], [2.66, 57]].forEach(([t, k]) => { m(pluck(k, .26, .4), t, .15, -.1); m(pluck(k + 12, .2, .3), t, .055, .15); });
m(A.pad(.9, [50, 57, 62, 65], { attack: .15, release: .3 }), 2.80, .10);
m(A.pad(2.3, [50, 57, 62, 66, 69], { attack: .4, release: .7 }), 6.4, .13); for (let i = 0; i < 12; i++) m(pluck([38, 45, 43, 45][Math.floor(i / 3) % 4] + (i % 3 === 2 ? 12 : 0), .3, .5), 6.42 + i * .16, .16);
m(A.pad(1.6, [50, 57, 62, 66], { attack: .05, release: 1.2 }), 8.26, .09); [[9.40, 53], [9.70, 57]].forEach(([t, k]) => { m(pluck(k, .26, .4), t, .10, -.1); });
// ---- breathing: duck everything just before the shout, soft limit, clean ends
const N = tr.L.length; for (const ch of [tr.L, tr.R]) for (let i = 0; i < N; i++) { const t = i / SR; let g = 1; if (t > 6.265 && t < 6.31) g = .12; else if (t > 6.24 && t <= 6.265) g = 1 - .88 * (t - 6.24) / .025; g *= Math.min(1, t / .006, (10 - t) / .03); ch[i] = Math.tanh(ch[i] * g * 1.05) * .86; }
A.writeWav(ROOT + "work/mix.wav", tr);
const lv = (a, b) => { let s = 0, k = 0; for (let i = Math.round(a * SR); i < b * SR && i < N; i++) { s += tr.L[i] ** 2 + tr.R[i] ** 2; k += 2; } return (10 * Math.log10(s / k + 1e-12)).toFixed(0); };
console.log("level dB per half second:", Array.from({ length: 20 }, (_, i) => lv(i / 2, i / 2 + .5)).join(" "), "| 6.27-6.31:", lv(6.27, 6.31), "| 6.33-6.45:", lv(6.33, 6.45));
