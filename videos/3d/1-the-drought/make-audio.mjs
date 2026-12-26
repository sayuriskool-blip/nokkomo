// THE DROUGHT: sound for the preview. Every time below comes from work/events.json, which geo.py writes together with the picture's data.
// node make-audio.mjs   ->  mix.wav (10 s, loops without a click)
import { readFileSync } from "node:fs";
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
const DIR = "C:/Users/PC/Nokkomo-3D/1-the-drought/";
const E = JSON.parse(readFileSync(DIR + "work/events.json", "utf8")), { TI, TB } = E, { SR, rr, rnd, NOTE, biquad } = A;
const LEN = 10, CUT = 9.5, arr = (r) => TB + (-4 + Math.sqrt(16 + 60 * r)) / 30;      // when the ring reaches distance r
A.seedRand(4711);
const tr = A.track(LEN), put = (c, t, v, p = 0) => A.mix(tr, c, t, v, Math.max(-1, Math.min(1, p)));
const ss = (a, b, x) => { const u = Math.max(0, Math.min(1, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
const noise = (s) => Float32Array.from({ length: Math.round(s * SR) }, () => rnd() * 2 - 1);
const env = (x, f) => { for (let i = 0; i < x.length; i++) x[i] *= f(i / SR); return x; };
const pops = [];                                                                       // for the check at the end

// 1. wind. Built 0.6 s too long and folded over itself, so its end runs straight into its start
const looped = (mk) => { const n = LEN * SR, m = Math.round(0.6 * SR), x = mk(LEN + 0.6), o = x.slice(0, n); for (let i = 0; i < m; i++) { const u = i / m; o[i] = x[i] * Math.sin(u * Math.PI / 2) + x[n + i] * Math.cos(u * Math.PI / 2); } return A.norm(o); };
const windLvl = (t) => t < TI ? 1 : t < 7 ? 1 - 0.78 * ss(TI, TB + 0.6, t) : 0.22 + 0.78 * ss(9.0, 9.6, t);
put(env(looped((s) => biquad(noise(s), "bp", (i) => 330 + 170 * Math.sin(2 * Math.PI * 0.3 * i / SR) + 70 * Math.sin(2 * Math.PI * 0.7 * i / SR + 1), 0.9)), windLvl), 0, 0.20, -0.25);
put(env(looped((s) => biquad(noise(s), "bp", (i) => 720 + 300 * Math.sin(2 * Math.PI * 0.2 * i / SR + 2), 2.2)), windLvl), 0, 0.085, 0.35);

// 2. tumbleweed: a dry rustle on every hop, moving right (hop times solved from its path in body.pipe)
put(env(biquad(noise(1.25), "bp", 3100, 0.8), (t) => 0.35 * ss(0, 0.2, t) * (1 - ss(0.95, 1.25, t)) * (0.6 + 0.4 * Math.sin(t * 38))), 0.05, 0.10, 0.2);
[0.12, 0.58, 0.99].forEach((t, i) => { put(A.crunch({ len: 0.16, squeak: 0.05, low: 0.2, grains: 180 }), t, 0.26 - i * 0.05, -0.15 + i * 0.35); pops.push(["tumbleweed hop", t]); });

// 3. the moon-mint: a glassy hum while it hangs, then the fall
put(A.pad(TI + 0.3, [76, 83, 88], { air: 0.02, attack: 0.9, release: 0.5 }), 0.05, 0.050, 0.2);
put(A.whoosh({ len: 1.25, f0: 2100, f1: 240, peak: 0.93, q: 1.3 }), TI - 1.17, 0.46, 0.1);
put(A.whoosh({ len: 0.62, f0: 160, f1: 620, peak: 0.94, q: 0.9 }), TI - 0.58, 0.42, 0);

// 4. impact, on its frame
put(A.boom({ len: 2.1, f0: 105, f1: 30 }), TI, 0.98); put(A.file("sfx/impact-bass-1.mp3", { len: 2 }), TI, 0.42); put(A.crunch({ len: 0.42, squeak: 0, low: 0.9, grains: 700 }), TI, 0.44);
put(A.rumble(1.9, { f: 110, env: (p) => (1 - p) ** 1.6 }), TI + 0.02, 0.40); pops.push(["IMPACT", TI]);
for (let i = 0; i < 46; i++) { const u = rnd(); put(A.rattle({ n: 3, len: 0.05, freq: rr(1500, 3200) }), TI + 0.12 + 0.75 * u, 0.055 * (1.1 - u), rr(-0.8, 0.8)); }   // chips raining down
// plates cracking as the shock runs out at 14 units a second
for (const [x, y, r] of E.cells) if (r > 2.3 && r < 20 && Math.abs(x) < 7 && rnd() < 0.42) put(A.tick({ freq: rr(900, 2100), ring: 0.012, body: 0.9, bright: 0.3 }), TI + r / 14, 0.17 * Math.exp(-r / 13), x / 7);

// 5. fizz: as loud as there are bubbles alive on screen
const alive = new Float32Array(101); for (const [t] of E.bubbles) for (let k = Math.ceil(t * 10); k <= (t + 0.5) * 10; k++) if (k <= 100) alive[k]++;
const am = Math.max(...alive), F0 = TI + 0.1, FL = 2.7;
put(A.fizz(FL, { density: 900, hiss: 0.16, env: (p) => alive[Math.min(100, Math.round((F0 + p * FL) * 10))] / am }), F0, 0.30, 0); pops.push(["fizz starts", TI + 0.25]);
E.bubbles.filter((_, i) => i % 26 === 0).forEach(([t, x]) => put(A.plip({ freq: rr(1700, 3300), len: 0.02 }), t + rr(0.3, 0.6), 0.075, x / 6));

// 6. water fills plate by plate: one plip a plate, and they rise in pitch
put(A.water(TB - TI + 0.2, { env: (p) => p ** 1.3 * (1 - ss(0.93, 1, p)) }), TI + 0.3, 0.30, 0);
const near = E.cells.filter((c) => c[2] > 2 && c[2] < 13 && Math.abs(c[0]) < 6 && c[1] < 8).sort((a, b) => a[3] - b[3]);
near.forEach((c, i) => { if (i % 4) return; const u = i / near.length; put(A.plip({ freq: 420 * 2 ** (1.7 * u) * rr(0.97, 1.03), len: 0.06 }), c[3], 0.17 + 0.09 * u, c[0] / 6); if (i % 40 === 0) pops.push(["plate fills", c[3]]); });

// 7. the bottle bursts up: suck in, splash, chime
put(A.whoosh({ len: 0.5, f0: 250, f1: 1900, peak: 0.9 }), TB - 0.45, 0.30); put(A.boom({ len: 0.7, f0: 150, f1: 55 }), TB, 0.52); put(A.water(0.9, { env: (p) => Math.min(1, p * 30) * (1 - p) ** 2 }), TB, 0.55); pops.push(["BOTTLE BURSTS UP", TB]);
[[84, 0], [91, 0.05], [96, 0.1]].forEach(([m, d]) => put(A.chime(m, { len: 1.8 }), TB + 0.18 + d, 0.22, 0)); pops.push(["bottle chime", TB + 0.18]);

// 8. the wow: the ring runs to the horizon (r = 131 at 7.5 s), water and air opening up, blossom popping up a pentatonic scale
const TH = arr(131), W = TH - TB + 0.5;
put(A.water(W, { env: (p) => ss(0, 0.12, p) * (1 - ss(0.8, 1, p)) }), TB + 0.12, 0.34, -0.15);
put(A.whoosh({ len: W + 0.1, f0: 260, f1: 3400, peak: 0.72, q: 0.7 }), TB + 0.1, 0.36, 0.1); put(A.rumble(W, { f: 120, env: (p) => ss(0, 0.2, p) * (1 - p) }), TB + 0.1, 0.34);
const PENTA = [0, 2, 4, 7, 9], scale = (k) => 60 + 12 * Math.floor(k / 5) + PENTA[k % 5];
const trees = [...E.trees, ...E.far].map((q) => [Math.hypot(q[0], q[1]), q[0]]).sort((a, b) => a[0] - b[0]);
let last = 0, k = 0; const N = 23, picked = []; for (const [r, x] of trees) { const t = arr(r) + 0.08; if (t - last > (TH - TB) / N - 0.004) { picked.push([t, x / Math.max(12, r * 0.4)]); last = t; } }
for (const [t, p] of picked) { const m = scale(Math.min(k, 22)); put(A.tink({ freq: NOTE(m + 12), len: 0.5 }), t, 0.20, p); put(A.plip({ freq: NOTE(m), len: 0.09 }), t, 0.30, p); if (k % 5 === 0) pops.push(["tree pops " + m, t]); k++; }
for (let i = 0; i < 26; i++) put(A.swish({ len: 0.2, freq: rr(2500, 5200) }), rr(TB + 0.3, TH), 0.035, rr(-0.9, 0.9));

// 9. waterfalls break out of the mesas, then the oasis breathes: falls far off, lapping water, two birds
put(A.water(2.35, { env: (p) => ss(0, 0.16, p) * (1 - 0.55 * ss(0.2, 0.6, p)) * (1 - ss(0.82, 1, p)) }), TB + 2.45, 0.17, 0.2);
const chirp = (f, n) => { const o = new Float32Array(Math.round(0.09 * n * SR)); let ph = 0; for (let i = 0; i < o.length; i++) { const s = i / SR, u = (s % 0.09) / 0.09; ph += 2 * Math.PI * f * (1 + 0.28 * Math.sin(u * Math.PI)) / SR; o[i] = Math.sin(ph) * Math.sin(Math.PI * Math.min(1, u * 1.3)) ** 2; } return A.norm(o); };
put(chirp(3100, 3), 7.72, 0.055, -0.7); put(chirp(3700, 2), 8.42, 0.045, 0.75); put(chirp(3100, 4), 8.72, 0.040, -0.6);
[[72, 0], [79, 0.03], [84, 0.06], [88, 0.09], [96, 0.14]].forEach(([m, d]) => put(A.chime(m, { len: 2.0 }), 8.15 + d, 0.15, 0)); put(A.file("sfx/sparkle.mp3", { len: 1.4 }), 8.15, 0.12, 0.2); pops.push(["hero chord", 8.15]);
for (let i = 0; i < 9; i++) put(A.plip({ freq: rr(380, 800), len: 0.07 }), 7.9 + i * 0.14 + rr(0, 0.05), 0.07, rr(-0.6, 0.6));

// 10. the golden gust carries us across the cut
put(A.whoosh({ len: 1.05, f0: 380, f1: 1500, peak: 0.52, q: 0.7 }), CUT - 0.55, 0.50, 0); pops.push(["gust peak", CUT]);
put(env(biquad(noise(0.95), "hp", 4200), (t) => ss(0, 0.45, t) * (1 - ss(0.5, 0.95, t)) * (0.7 + 0.3 * Math.sin(t * 61))), CUT - 0.48, 0.10, 0.1);

// temp music bed: open fifths in the dry, warm major chords once the water runs (all of it in A minor / C major, like the pops)
const bed = (t, d, n, v, o = {}) => put(A.pad(d, n, { air: 0.05, attack: 0.7, release: 0.9, ...o }), t, v);
bed(0, TI + 0.4, [45, 52, 57], 0.13, { attack: 0.5 }); bed(TI + 0.5, TB - TI + 0.2, [45, 52, 60, 64], 0.10); bed(TB, 1.9, [41, 53, 60, 65, 69], 0.17, { attack: 0.25 }); bed(TB + 1.45, 2.0, [43, 55, 62, 67, 71], 0.16, { attack: 0.4 }); bed(7.75, 1.9, [48, 55, 64, 67, 72], 0.17, { attack: 0.35, release: 0.8 });

// the loop: everything but the wind is silent at both ends
let pk = 0; for (const c of [tr.L, tr.R]) for (const v of c) pk = Math.max(pk, Math.abs(v)); const g = 0.92 / pk; for (const c of [tr.L, tr.R]) for (let i = 0; i < c.length; i++) c[i] *= g;
A.writeWav(DIR + "mix.wav", tr);
const at = (t, w) => A.levelAt(tr, t, w).toFixed(3); console.log("gain", g.toFixed(2), "loop join", Math.abs(tr.L[0] - tr.L[LEN * SR - 1]).toFixed(4), Math.abs(tr.R[0] - tr.R[LEN * SR - 1]).toFixed(4));
console.log("event | time | level 60 ms before | level at the hit"); for (const [n, t] of pops.sort((a, b) => a[1] - b[1])) console.log(n.padEnd(20), t.toFixed(2), at(t - 0.06, 0.05), at(t + 0.03, 0.06));
let q = []; for (let t = 0.125; t < LEN; t += 0.25) q.push(at(t, 0.25)); console.log("level every 0.25 s:", q.join(" "), "\nquietest", Math.min(...q));
