// All sound of video 5, synthesised. Times: pose / 12 (tl.py), syllables from voices.mjs, tiles and props from events.json (events.py).   node make-audio.mjs
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
import { VO } from "./voices.mjs"; import { readFileSync } from "node:fs";
const E = JSON.parse(readFileSync(new URL("./events.json", import.meta.url))), { SR, biquad, rnd, rr, norm, NOTE } = A, P = (p) => p / 12, TAU = 2 * Math.PI;
const N = (s) => Math.round(s * SR), noise = (n) => Float32Array.from({ length: n }, () => rnd() * 2 - 1), gen = (len, f) => { const o = new Float32Array(N(len)); for (let i = 0; i < o.length; i++) o[i] = f(i / SR, i / o.length, i); return norm(o); };
const tr = A.track(10), put = (c, t, v, p = 0) => A.mix(tr, c, t, v, p);
// ---- clay and kitchen
const thud = (f = 120, d = .07) => { let ph = 0; const nz = biquad(noise(N(.3)), "lp", 700); return gen(.3, (s, q, i) => { ph += f * (1 + 1.2 * Math.exp(-s / .012)) / SR; return Math.sin(TAU * ph) * Math.exp(-s / d) + nz[i] * 1.6 * Math.exp(-s / .012); }); };
const slap = () => { const a = biquad(noise(N(.25)), "bp", 1500, .5), b = biquad(noise(N(.25)), "lp", 420), th = thud(135, .05); return gen(.25, (s, q, i) => a[i] * 2.4 * Math.exp(-s / .016) + b[i] * 3 * Math.exp(-s / .04) + th[i] * .9); };
const stretch = (f0, f1, len = .16) => { let ph = 0, j = 1; const x = gen(len, (s, q, i) => { if (i % 200 === 0) j = 1 + .10 * (rnd() - .5); ph += f0 * Math.pow(f1 / f0, q) * j / SR; return ((ph % 1) * 2 - 1) * Math.sin(Math.PI * Math.min(1, q * 1.02)) ** .7 * (.7 + .3 * Math.sin(TAU * 38 * s)); }); return norm(biquad(biquad(x, "bp", 950, 1.4), "lp", 2600)); };
const gloop = (f = 150, len = .13, up = 2.6) => { let ph = 0; return gen(len, (s, q) => { ph += f * (1 + (up - 1) * q * q) / SR; return Math.sin(TAU * ph) * Math.sin(Math.PI * q) ** .8 * Math.exp(-q * 1.2); }); };
const pop = (f = 420, len = .07) => { let ph = 0; return gen(len, (s, q) => { ph += f * (1 + 1.9 * q) / SR; return Math.sin(TAU * ph) * Math.min(1, s * 900) * Math.exp(-s / .022); }); };
const board = (f = 330) => gen(.12, (s) => (Math.sin(TAU * f * s) + .5 * Math.sin(TAU * f * 2.41 * s)) * Math.exp(-s / .020));
const snap = () => { const n = biquad(noise(N(.12)), "hp", 2600); let g = 1; return gen(.12, (s, q, i) => { if (i % 90 === 0) g = rnd() < .45 ? 1 : .15; return n[i] * g * Math.exp(-s / .028); }); };      // fresh green crunch
const clack = (f = 1500) => gen(.10, (s) => (Math.sin(TAU * f * s) + .6 * Math.sin(TAU * f * 1.63 * s + 1) + .35 * Math.sin(TAU * f * 2.77 * s)) * Math.exp(-s / .011) + (rnd() - .5) * 1.6 * Math.exp(-s / .002));
const puff = (len = .3, f = 900) => { const n = biquad(noise(N(len)), "bp", f, .6); return gen(len, (s, q, i) => n[i] * Math.min(1, s * 120) * (1 - q) ** 2.4); };
const crack = (len = .16) => { const n = biquad(noise(N(len)), "bp", rr(1100, 2600), .8); let g = 0; const L = biquad(noise(N(len)), "lp", 300); return gen(len, (s, q, i) => { if (i % 60 === 0 && rnd() < .16) g = rr(.3, 1); g *= .994; return n[i] * g * (1 - q) + L[i] * 1.6 * Math.exp(-s / .02); }); };
// ---- 1 present: the brick is tossed and lands in the bowl
put(A.swish({ len: .16, freq: 1500 }), P(3.4), .16); put(pop(330), P(4), .16); put(A.rattle({ n: 6, len: .10, freq: 2100 }), P(7), .30); put(clack(900), P(7), .22); put(A.rattle({ n: 3, len: .07, freq: 2400 }), P(8.4), .12);
// ---- 2 noodles: stretch, slap, fold
[11, 14, 17].forEach((p, i) => { put(stretch(150 + 40 * i, 330 + 90 * i, .11), P(p - .15), .16, -.1); put(slap(), P(p + 1), .72 + .06 * i, .05); put(puff(.18, 1800), P(p + 1) + .012, .06); put(A.swish({ len: .12, freq: 1200 }), P(p + 2) - .02, .16, .1); }); put(stretch(260, 720, .16), P(19) - .02, .20);
// ---- 3 four chops: snap of the scallion, then the board
[21, 23, 25, 27].forEach((p, i) => { put(snap(), P(p), .72, .12 - .12 * i); put(board(300 + 18 * i), P(p) + .006, .60, .12 - .12 * i); put(A.tick({ freq: 4200, ring: .02 }), P(p), .20); put(A.rattle({ n: 4, len: .08, freq: 3300 }), P(p) + .05, .06, .25); });
// ---- 4 egg: breath in, the flipper falls, pop
put(A.whoosh({ len: .30, f0: 300, f1: 1100, peak: .8 }), P(30.6), .10); put(A.swish({ len: .10, freq: 1900 }), P(33.2), .26); put(board(210), P(34), .55); put(thud(150, .05), P(34), .42); put(pop(300, .09), P(34) + .035, .55); put(gloop(210, .10, 1.8), P(35), .22); put(thud(170, .03), P(36), .16, -.2); put(thud(190, .03), P(36) + .035, .14, .2);
// ---- 5a the counter dries plate by plate, tiles drop off, window and clock go
put(A.tick({ freq: 1500, ring: .03, body: .8 }), P(43), .22); put(pop(700, .04), P(44), .16); [[45, 900, .24], [47, 760, .22], [48, 1200, .16], [49, 640, .22]].forEach(([p, f, v]) => { put(A.tick({ freq: f * 1.9, ring: .02, body: .8 }), P(p), v); put(pop(f, .035), P(p) + .008, v * .8); });                                                          // dry lips
for (let i = 0; i < 26; i++) { const q = i / 26, t = P(42 + 9 * q ** .8) + rr(-.012, .012); put(crack(rr(.08, .2)), t, rr(.22, .5) * (.6 + .5 * Math.sin(Math.PI * Math.min(1, q + .2))), rr(-.6, .6)); }
put(thud(80, .12), P(46), .55); put(A.rumble(.8, { f: 110 }), P(45), .30);
for (let i = 0; i < 15; i++) put(clack(rr(900, 1900)), P(45 + 5.5 * rnd()), rr(.07, .17), rr(-.7, .7)); put(clack(620), P(49), .20, .4); put(thud(110, .06), P(50), .24, -.4); [44, 45].forEach((p) => put(A.tick({ freq: 2600 }), P(p), .13, .3));
put(pop(240, .09), P(48), .26, -.3); put(pop(300, .08), P(49), .22, .35);
// ---- 5b desert: a small wind, a tumbleweed, a cough of dust
{ const a = biquad(noise(N(2.1)), "bp", (i) => 520 + 180 * Math.sin(TAU * .62 * i / SR + 1), 2.2), b = biquad(noise(N(2.1)), "bp", (i) => 980 + 260 * Math.sin(TAU * .62 * i / SR + .4), 14); put(gen(2.1, (s, q, i) => (a[i] + b[i] * 1.7) * Math.min(1, s / .45) * Math.min(1, (2.1 - s) / .7) * (.7 + .3 * Math.sin(TAU * .62 * s + 1))), P(48.5), .15); }
for (let i = 0; i < 6; i++) put(A.crunch({ len: .06, squeak: 0, low: .1, grains: 60 }), P(54 + 1.6 * i), .06, -.5 + .18 * i);
put(puff(.34, 750), P(59), .42); put(puff(.4, 1500), P(60), .12);
// ---- 6 bottle out of the ground, lid, mint, crunch-free landing
put(thud(100, .09), P(65), .42, .3); put(pop(260, .1), P(65) + .01, .42, .3); put(puff(.3, 1300), P(65) + .02, .20, .3); put(A.tick({ freq: 3000, ring: .02, body: .6 }), P(68), .62, .3); put(A.tick({ freq: 2100, ring: .03, body: .7 }), P(69), .34, .3);
put(pop(560, .06), P(69) + .02, .32, .25); put(A.whoosh({ len: .30, f0: 500, f1: 1700, peak: .5 }), P(69.2), .11, .1); put(A.tink({ freq: 2300, len: .14 }), P(73), .14); put(pop(300, .06), P(73), .34);
put(A.fizz(.34, { density: 260, hiss: .04, env: (p) => p ** 2.4 }), P(73.6), .05);                 // near silence: a few bubbles only
put(gloop(420, .09, 2.2), P(75.2), .12);
// ---- 7 the wave
put(A.fizz(1.9, { density: 1300, hiss: .10, env: (p) => Math.min(1, p * 9) * (1 - p) ** .8 }), P(76), .24); for (let i = 0; i < 18; i++) put(pop(rr(420, 1300), .05), P(76.3 + 7 * (i / 18)) + rr(0, .03), rr(.06, .17), rr(-.5, .5));
put(thud(64, .22), P(78.4), .70, -.2); put(A.boom({ len: 1.2, f0: 85, f1: 38 }), P(79), .42, -.1);
{ const len = 2.25, a = biquad(noise(N(len)), "lp", (i) => 230 + 130 * Math.sin(TAU * 4.6 * i / SR) + 60 * Math.sin(TAU * 7.3 * i / SR), 3.2), b = biquad(noise(N(len)), "bp", (i) => 620 + 300 * Math.sin(TAU * 5.4 * i / SR + 1), 2.6); let ph = 0;
  const env = (q) => Math.min(1, q * 5) * Math.min(1, (1 - q) * 3.2); const w = gen(len, (s, q, i) => { ph += (44 + 16 * Math.sin(Math.PI * q) + 5 * Math.sin(TAU * 4.6 * s)) / SR; return (a[i] * 1.5 + b[i] * .34 * (.5 + .5 * Math.sin(TAU * 5.4 * s)) + .55 * Math.sin(TAU * ph)) * env(q); });
  const at = N(P(76.6)); for (let i = 0; i < w.length; i++) { const f = Math.min(118.9, 76.6 + i / SR * 12), k = Math.floor(f), x = E.front[k] * (1 - f + k) + E.front[k + 1] * (f - k), a = (Math.max(-.7, Math.min(.7, x * .7)) + 1) * Math.PI / 4; tr.L[at + i] += w[i] * .56 * Math.cos(a); tr.R[at + i] += w[i] * .56 * Math.sin(a); } }          // it rolls from left to right with the crest
for (let i = 0; i < 30; i++) { const p = 77.5 + 21 * (i / 30) + rr(0, .5), pan = Math.max(-.8, Math.min(.8, E.front[Math.min(119, Math.round(p))] * .8)); put(gloop(rr(85, 230), rr(.09, .2), rr(1.6, 3)), P(p), rr(.14, .34), pan); }
const by = {}; for (const [p, x] of E.tiles_in) (by[p] ||= []).push(x); for (const [p, xs] of Object.entries(by)) { const m = Math.min(5, Math.ceil(xs.length / 2.2)); for (let i = 0; i < m; i++) put(clack(rr(1150, 2300)), P(+p) + i * .083 / m, rr(.24, .42) * (i ? .8 : 1), Math.max(-.8, Math.min(.8, xs[i % xs.length] * 1.8))); }
for (const [n, p] of Object.entries(E.appear)) if (p) put(n === "bowl" ? thud(140, .07) : pop({ pot: 260, cup: 420, btl: 340, clk: 520, win: 300 }[n], .08), P(p), n === "bowl" ? .4 : .24, { pot: -.5, cup: .6, btl: .4, clk: .5, win: -.4, bowl: 0 }[n]);
[[79, 520, .12], [85, 420, .14]].forEach(([p, f, v]) => put(A.swish({ len: .2, freq: 1400 }), P(p), v)); put(thud(120, .05), P(92), .30);
// dressing the bowl: a rising scale, one note per ingredient, then the ting
[[92, 60], [93, 64], [94, 67], [95, 71], [96, 72], [97, 76]].forEach(([p, m], i) => { put(gloop(NOTE(m) * .5, .10, 1.7), P(p), .24, i % 2 ? .2 : -.2); put(A.chime(m + 12, { len: .35 }), P(p), .10); });
put(A.tick({ freq: 2300, ring: .02 }), P(98), .20, .2); put(A.chime(96, { len: 1.9 }), P(98), .36); put(A.chime(103, { len: 1.4 }), P(98) + .004, .16); put(A.tink({ freq: 3136, len: .9 }), P(98), .16);
// ---- 8 kiss, slurp, and the next brick falls into the bowl
[91, 95, 98, 103].forEach((m, i) => put(A.chime(m, { len: .7 }), P(108) + i * .035, .10, -.3 + .2 * i));
{ const len = .34, n = biquad(noise(N(len)), "bp", (i) => 700 + 2300 * (i / N(len)) ** 1.5, 3); let ph = 0; put(gen(len, (s, q, i) => { ph += (260 + 620 * q * q) / SR; return (n[i] * 2.2 + .25 * Math.sin(TAU * ph)) * (.45 + .55 * Math.abs(Math.sin(TAU * 13 * s))) * Math.min(1, s * 40) * Math.min(1, (len - s) / .03); }), P(111.8), .46); put(pop(480, .05), P(115), .30); }
put(A.whoosh({ len: .24, f0: 1500, f1: 500, peak: .8 }), P(115), .10); put(A.rattle({ n: 6, len: .10, freq: 2100 }), P(117), .30); put(clack(900), P(117), .20); put(thud(150, .04), P(117), .22);
// ---- Noki
const duck = []; for (const [t, c, v, pan] of VO) { put(c, t, v * .62, pan); duck.push([t, t + c.length / SR]); }
// ---- music: a small cooking-show band (nylon guitar, upright bass, brushes, vibes) at 120, 5 bars of 4; runs down when the counter dries, comes back with the bowl
{ const M = new Float32Array(N(10.6)), add = (c, t, v) => { const s = N(t); for (let i = 0; i < c.length && s + i < M.length; i++) if (s + i >= 0) M[s + i] += c[i] * v; };
  const gtr = (m, len = .5) => { const f = NOTE(m); return gen(len, (s) => { let y = 0; for (let h = 1; h < 8; h++) y += Math.sin(TAU * f * h * s) / h ** 1.35 * Math.exp(-s * (4.5 + 2.6 * h)); return y * Math.min(1, s * 700); }); };
  const bass = (m, len = .42) => { const f = NOTE(m); return gen(len, (s) => (Math.sin(TAU * f * s) + .45 * Math.sin(TAU * 2 * f * s) * Math.exp(-s * 9) + .2 * Math.sin(TAU * 3 * f * s) * Math.exp(-s * 14)) * Math.min(1, s * 300) * Math.exp(-s * 5)); };
  const vib = (m, len = .9) => { const f = NOTE(m); return gen(len, (s) => (Math.sin(TAU * f * s) * Math.exp(-s * 3.6) + .25 * Math.sin(TAU * 4 * f * s) * Math.exp(-s * 14)) * (1 + .22 * Math.sin(TAU * 5.6 * s)) * Math.min(1, s * 900)); };
  const brush = (len) => { const n = biquad(noise(N(len)), "hp", 5200); return gen(len, (s, q, i) => n[i] * (1 - q) ** 2 * Math.min(1, s * 200)); };
  const CH = { C: [36, [60, 64, 67, 71]], A: [33, [61, 64, 67, 70]], D: [38, [60, 62, 65, 69]], G: [31, [59, 62, 65, 69]] };
  const bar = (t0, c, on = 1) => { const [b, ch] = CH[c]; add(bass(b), t0, .85); add(bass(b + 7), t0 + .5, .6); if (on > 1) add(bass(b + 12), t0 + .75, .4); [.25, .625, .875].forEach((o, k) => ch.forEach((m, i) => add(gtr(m), t0 + o + i * .007, k === 1 ? .20 : .27))); for (let i = 0; i < 4; i++) { add(brush(i % 2 ? .13 : .06), t0 + i * .25, i % 2 ? .20 : .10); add(brush(.04), t0 + i * .25 + .165, .06); } };
  ["C", "A", "D", "G", "C"].forEach((c, i) => bar(i, c)); [[0, 79], [.25, 76], [.5, 72], [.75, 76], [1.0, 81], [1.5, 79], [1.75, 76], [2.0, 77], [2.375, 74], [2.75, 77], [3.0, 83], [3.25, 81], [3.5, 79]].forEach(([t, m]) => add(vib(m), t, .30));
  // tape runs down between 3.45 and 4.35 s
  const a = N(3.45), b = N(4.35), src = M.slice(); let pos = a; for (let i = a; i < b; i++) { const q = (i - a) / (b - a), k = Math.floor(pos); M[i] = (src[k] * (1 - pos + k) + src[k + 1] * (pos - k)) * (1 - q) ** .7; pos += (1 - q) ** 1.1; } M.fill(0, b);
  // under the wave a harp-like run upwards; then the band again from the ta-daa
  const run = [48, 52, 55, 59, 60, 64, 67, 71, 72, 76, 79, 83, 84]; run.forEach((m, i) => add(vib(m, .7), P(80 + i * 1.5), .16 + .014 * i));
  bar(8.0, "C", 1); [60, 64, 67, 71, 74].forEach((m, i) => add(gtr(m, 1), P(101) + i * .012, .34)); [[8.42, 84], [8.75, 79], [9.0, 81], [9.25, 77], [9.5, 79], [9.75, 74]].forEach(([t, m]) => add(vib(m), t, .32)); { const [b1, d] = CH.D, [b2, g] = CH.G; add(bass(b1), 9, .85); add(bass(b2), 9.5, .85); [9.25, 9.375].forEach((t) => d.forEach((m, i) => add(gtr(m), t + i * .007, .24))); [9.625, 9.875].forEach((t) => g.forEach((m, i) => add(gtr(m), t + i * .007, .25))); for (let i = 0; i < 4; i++) add(brush(i % 2 ? .13 : .06), 9 + i * .25, i % 2 ? .20 : .10); }
  let g = 1; for (let i = 0; i < M.length; i++) { const t = i / SR, w = duck.some(([x, y]) => t > x - .03 && t < y) ? .62 : 1; g += (w - g) * .0006; M[i] *= g; if (i >= N(9.995)) M[i] = 0; }
  let pk = 0; for (const v of M) pk = Math.max(pk, Math.abs(v)); put(M.slice(0, N(10)).map((v) => v / pk), 0, +(process.env.MUSIC || .34)); }
// one lonely note in the desert
put(gen(1.2, (s) => Math.sin(TAU * NOTE(76) * (1 - .012 * s) * s + .5 * Math.sin(TAU * 5 * s)) * Math.min(1, s * 12) * Math.exp(-s * 2.6)), P(54), .05, .2);
for (const c of [tr.L, tr.R]) for (let i = 0; i < c.length; i++) { const t = i / SR, f = Math.min(1, t / .003, Math.max(0, 10 - t) / .012); c[i] = Math.tanh(c[i] * 1.5) * .74 * f; }
A.writeWav("C:/Users/PC/Nokkomo-3D/5-ramen-show/mix.wav", tr);
const L = (t) => A.levelAt(tr, t, .05).toFixed(2); console.log("slaps", [12, 15, 18].map((p) => L(P(p) + .02)).join(" "), "chops", [21, 23, 25, 27].map((p) => L(P(p) + .02)).join(" "), "egg", L(P(34) + .02), "desert", L(P(56)), "click", L(P(68) + .01), "hush", L(P(74.6)), "wave", L(P(80)), L(P(88)), "ting", L(P(98) + .02), "slurp", L(P(113)));
