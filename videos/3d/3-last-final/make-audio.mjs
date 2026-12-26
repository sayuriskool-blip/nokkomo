// Sound for "Last Final". Every event time is read from scene.pipe, so picture and sound cannot drift apart.   node make-audio.mjs -> mix.wav + a hit check
import { readFileSync } from "node:fs";
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
const DIR = "C:/Users/PC/Nokkomo-3D/3-last-final/", src = readFileSync(DIR + "scene.pipe", "utf8");
const T = {}; for (const m of src.matchAll(/^T_(\w+) = (\[[^\]]*\]|[\d.]+)/gm)) T[m[1]] = JSON.parse(m[2]);
const { SR, rr, mix, biquad, norm } = A, LEN = 10;
A.seedRand(20261225);
const noise = (s) => Float32Array.from({ length: Math.round(s * SR) }, () => A.rnd() * 2 - 1);
const env = (x, f) => { for (let i = 0; i < x.length; i++) x[i] *= f(i / SR, i / x.length); return x; };
const add = (...l) => { const n = Math.max(...l.map(([c]) => c.length)), o = new Float32Array(n); for (const [c, v] of l) for (let i = 0; i < c.length; i++) o[i] += c[i] * v; return norm(o); };
// ---- instruments: one per object
const thud = (f, len = .22) => env(new Float32Array(Math.round(len * SR)), () => 1).map((_, i) => { const s = i / SR; return Math.sin(2 * Math.PI * (f * s + f * .018 * (1 - Math.exp(-s / .018)))) * Math.exp(-s / (len * .26)); });
const book = (size) => add([thud(120 - 42 * size, .30), 1], [norm(env(biquad(noise(.12), "lp", 900), (s) => Math.exp(-s / .022))), .7], [norm(env(biquad(noise(.06), "bp", 2600, .8), (s) => Math.exp(-s / .007))), .35]);     // low thud + paper slap
const card = () => add([norm(env(biquad(noise(.05), "bp", rr(2900, 3900), 1.1), (s) => Math.exp(-s / .006))), 1], [A.tick({ freq: rr(2300, 2900), ring: .003, body: .5 }), .5]);                                                          // dry snap
const pat = () => add([norm(env(biquad(noise(.07), "lp", rr(1300, 1900)), (s) => Math.exp(-s / .012))), 1], [norm(env(biquad(noise(.03), "hp", 4500), (s) => Math.exp(-s / .004))), .25]);                                                // sticky note pressed on the wall
const pencil = (k) => add([A.tick({ freq: 2100 + 190 * k, ring: .012, body: .6, bright: .4 }), 1], [A.tink({ freq: 1500 + 130 * k, len: .22 }), .35]);                                                                                    // wood against ceramic
const mug = () => add([A.tink({ freq: 1180, len: .5 }), .55], [thud(170, .16), 1], [A.tick({ freq: 1900, body: .7 }), .5]);
const lampSet = () => add([A.clank({ f: 430, len: .32, bright: .35, thud: .9 }), 1], [thud(120, .2), .7]);
const laptop = () => add([thud(150, .18), 1], [A.tick({ freq: 1500, ring: .006, body: .9, bright: .3 }), .6]);
const snap = (f) => add([A.tick({ freq: f, ring: .005, body: 1, bright: .8 }), 1], [thud(210, .09), .8]);
const swch = (f) => { const o = new Float32Array(Math.round(.09 * SR)), a = A.tick({ freq: f, ring: .004, body: .8, bright: .7 }), b = A.tick({ freq: f * .72, ring: .005, body: 1, bright: .3 }); a.forEach((v, i) => { if (i < o.length) o[i] += v * .6; }); b.forEach((v, i) => { const k = i + Math.round(.014 * SR); if (k < o.length) o[k] += v; }); return norm(o); };
const bottle = () => add([thud(190, .16), 1], [A.tick({ freq: 1250, ring: .008, body: 1, bright: .2 }), .7], [A.rattle({ n: 5, len: .07, freq: 2700 }), .22]);
const pluck = (m, len = .5) => A.chime(m, { len });
const tr = A.track(LEN), hits = [];
const hit = (name, clip, t, v, p = 0) => { mix(tr, clip, t, v, p); hits.push([name, t]); };
// ---- beds
mix(tr, biquad(noise(LEN), "lp", 420), 0, .035);                                                       // the hush of a room at night
const amp = (a, b, fi, fo) => (s) => Math.max(0, Math.min(1, (s - a) / fi, (b - s) / fo));
const bed = (len, notes, v, t, o) => mix(tr, A.pad(len, notes, o), t, v);
bed(1.7, [45, 57, 60, 64], .05, 0, { attack: .4, release: .9, air: .05 });                              // music: small and sleepy
bed(4.6, [41, 53, 57, 64, 67, 72], .12, 1.0, { attack: 1.0, release: 1.1, air: .10 });                  // wide open (F major 9)
bed(3.0, [43, 50, 59, 62, 69], .09, 4.9, { attack: .8, release: .8, air: .05 });                        // on the way home (G)
bed(1.95, [48, 55, 60, 64, 71], .10, 7.75, { attack: .6, release: .75, air: .04 });                     // home (C)
const seq = [[2.0, 77], [2.25, 81], [2.5, 84], [2.75, 88], [3.0, 91], [3.25, 88], [3.5, 84], [3.75, 86], [4.0, 88], [4.25, 91], [4.5, 93], [4.75, 88]];
seq.forEach(([t, m], i) => mix(tr, pluck(m, .9), t, .055, i % 2 ? .4 : -.4));                            // music box
for (let i = 0; i < 16; i++) mix(tr, A.chime([96, 98, 100, 103, 105][i * 7 % 5], { len: rr(.5, 1.1) }), 1.9 + i * .18 + rr(-.05, .05), rr(.012, .03), rr(-.8, .8));   // glassy shimmer
// ---- click, pulse, gravity lets go
hit("submit click", add([A.tick({ freq: 1700, ring: .006, body: 1, bright: .5 }), 1], [thud(165, .10), .8]), T.CLICK, .62, .15);
mix(tr, A.whoosh({ len: .34, f0: 500, f1: 3600, peak: .3 }), T.CLICK + .05, .12);
[72, 79, 84].forEach((m, i) => mix(tr, pluck(m, .7), T.CLICK + .10 + i * .05, .09, (i - 1) * .4));
hit("gravity lets go", A.boom({ len: 1.5, f0: 78, f1: 36 }), T.LIFT, .60);
mix(tr, A.whoosh({ len: 1.1, f0: 160, f1: 1500, peak: .45, q: .8 }), T.LIFT, .14);
for (let i = 0; i < 16; i++) mix(tr, A.swish({ len: rr(.12, .30), freq: rr(1700, 3600) }), T.LIFT + .03 + i * .062 + rr(0, .03), rr(.05, .13), rr(-.8, .8));                // paper leaves the desk
for (let i = 0; i < 4; i++) mix(tr, norm(biquad(A.crunch({ len: rr(.08, .14), squeak: 0, grains: 260 }), "hp", 1400)), T.LIFT + .1 + i * .17, .05, rr(-.7, .7));
mix(tr, A.tink({ freq: 1250, len: .4 }), T.LIFT + .12, .06, .7); mix(tr, pencil(2), T.LIFT + .2, .06, -.3); mix(tr, pencil(4), T.LIFT + .33, .05, .3);
// ---- the ceiling opens, out into space
mix(tr, A.rumble(1.5, { f: 110 }), T.OPEN[0] - .05, .20);
mix(tr, A.whoosh({ len: 1.5, f0: 220, f1: 1700, peak: .62, q: .8 }), 1.45, .16);
[65, 69, 72, 76, 79].forEach((m, i) => mix(tr, pluck(m + 12, 1.2), 1.35 + i * .10, .07, (i - 2) * .3));
for (let i = 0; i < 5; i++) hit("bubble " + (i + 1), A.plip({ freq: 420 * 2 ** ([0, 2, 4, 7, 9][i] / 12), len: .07 }), 1.90 + .12 * i, .30, [.5, .1, -.5, -.3, .4][i]);
for (let i = 0; i < 12; i++) mix(tr, A.swish({ len: rr(.09, .16), freq: rr(1200, 2200) }), 2.5 + i * .19 + rr(-.03, .03), rr(.018, .04), rr(-.6, .6));                     // books flap like slow birds
mix(tr, env(A.fizz(2.4, { density: 160, hiss: .05 }), (s, p) => Math.sin(Math.PI * p)), 2.4, .035);
// ---- the dive
mix(tr, A.whoosh({ len: 1.05, f0: 1900, f1: 240, peak: .55, q: .8 }), T.DOWN + .05, .30);
T.POPS.forEach((t, i) => hit("pop " + (i + 1), A.plip({ freq: 520 * 2 ** ([0, 2, 4, 7, 12][i] / 12), len: .055 }), t, .30, [-.6, .5, -.2, .6, 0][i]));
// ---- home, click by click
const dock = (name, clip, t, v, p, air = .10) => { mix(tr, A.whoosh({ len: .20, f0: 700, f1: 2000, peak: .8 }), t - .20, air * .5, p); hit(name, clip, t, v, p); };
dock("lamp", lampSet(), T.LAMP, .50, -.6);
dock("laptop", laptop(), T.LAPTOP, .55, 0);
dock("laptop shut", snap(1450), T.SHUT, .62, 0);
["calculus", "biology", "history", "physics", "poetry"].forEach((n, i) => dock(n, book(1 - i * .22), T.BOOKS[i], .74 - i * .03, i % 2 ? .12 : -.12));
T.STICKY.forEach((t, i) => hit("note " + (i + 1), pat(), t, .26, .62));
dock("mug", mug(), T.MUG, .52, .55);
T.PENCILS.forEach((t, i) => hit("pencil " + (i + 1), pencil(i), t, .34, .5));
const cdock = (k) => T.CARDS[0] + (T.CARDS[1] - T.CARDS[0]) * Math.sqrt(k / 30);
for (let k = 0; k < 31; k++) { mix(tr, card(), cdock(k), .20 + .008 * k, k % 2 ? .55 : -.55); }
hits.push(["cards start", T.CARDS[0]]);
hit("last card", card(), T.LASTCARD, .55, .55);
dock("bottle", bottle(), T.BOTTLE, .72, 0, .2);
hit("mint drops in", add([A.tick({ freq: 3300, body: .3 }), 1], [A.plip({ freq: 640, len: .06 }), .5]), T.MINT, .42, 0);
mix(tr, A.rattle({ n: 4, len: .09, freq: 3000 }), T.MINT + .07, .20);
hit("lid click", add([snap(1900), 1], [A.tick({ freq: 2900, ring: .01, body: .4 }), .5]), T.LID, .95, 0);                                                                  // the final click
[72, 76, 79, 83].forEach((m, i) => mix(tr, A.chime(m + 12, { len: 1.1 }), T.LID + .015 + i * .035, .085, (i - 1.5) * .35));
// ---- lamp off, lamp on: the hidden cut
hit("lamp off", swch(2100), T.OFF, .50, -.45);
hit("lamp on", swch(2500), T.ON, .50, -.55);
// quiet tail, so the loop has no click
const fo = Math.round(.22 * SR), n = tr.L.length; for (let i = 0; i < fo; i++) { const g = .5 + .5 * Math.cos(Math.PI * i / fo) * 1; tr.L[n - fo + i] *= .15 + .85 * g; tr.R[n - fo + i] *= .15 + .85 * g; }
const fi = Math.round(.12 * SR); for (let i = 0; i < fi; i++) { const g = .15 + .85 * i / fi; tr.L[i] *= g; tr.R[i] *= g; }
A.writeWav(DIR + "mix.wav", tr);
// ---- check: each hit must be louder right after its time than just before it
let bad = 0; for (const [name, t] of hits) { const on = A.levelAt(tr, t + .012, .024), pre = A.levelAt(tr, t - .016, .024), ok = on > pre * 1.25; if (!ok) bad++; console.log(`${t.toFixed(3)}  ${name.padEnd(16)} before ${pre.toFixed(3)}  on ${on.toFixed(3)}  ${ok ? "ok" : "MASKED"}`); }
console.log(`${hits.length} hits checked, ${bad} masked; first sample ${tr.L[0].toFixed(4)}, last ${tr.L[n - 1].toFixed(4)}`);
