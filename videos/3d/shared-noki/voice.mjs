// Noki's voice, synthesised (no recordings, no words anyone could mishear as real speech): a small, bright cartoon penguin.
//   import { say, WAIT, chatter, dry, laugh, gasp } from "file:///C:/Users/PC/Nokkomo-3D/shared-noki/voice.mjs";
// All return a mono clip, peak 1, for A.mix(tr, clip, t, vol, pan). say(...).marks = start of each syllable in seconds: open the beak there.
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";
const { SR, biquad, rnd, rr, norm } = A, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const V = { a: [900, 1500, 3000], e: [600, 2250, 3200], i: [360, 2800, 3600], o: [560, 980, 2900], u: [380, 900, 2800], r: [480, 1350, 1900], m: [260, 1100, 2400] };
// syllables: [consonant, "vowels it glides through", seconds, pitch at start, pitch at end]. consonants: "" w b d p t k n s h y
export function say(syl, { f0 = 430, breath = .05, rough = 0, vib = .012, gap = .02 } = {}) {
  const len = syl.reduce((s, x) => s + x[2] + gap, .12), n = Math.round(len * SR), o = new Float32Array(n), nz = new Float32Array(n); let at = 0, ph = 0; const marks = [];
  for (const [c, v, d, p0 = 1, p1 = p0] of syl) {
    marks.push(at); const s0 = Math.round(at * SR), m = Math.round(d * SR), path = [...(c === "w" ? "u" : c === "y" ? "i" : c === "n" ? "m" : "") + v].map((k) => V[k]);
    const plos = "bdptk".includes(c) && c ? .018 : 0, burst = { t: 4200, d: 3300, k: 2200, p: 900, b: 700 }[c]; let amp = [], f = [0, 0, 0], drop = 1;
    for (let i = 0; i < m && s0 + i < n; i++) {
      const q = i / m, t = i / SR;
      if (i % 48 === 0) {
        const k = clamp((c === "w" || c === "y" || c === "n" ? q * 1.6 : q) * (path.length - 1), 0, Math.max(0, path.length - 1.0001)), j = Math.floor(k), w = k - j, a = path[j], b = path[Math.min(j + 1, path.length - 1)];
        f = a.map((x, z) => x * (1 - w) + b[z] * w); if (rough && rnd() < rough * .03) drop = rnd() < .5 ? .1 : 1; }
      const pitch = f0 * (p0 + (p1 - p0) * q) * (1 + vib * Math.sin(2 * Math.PI * 6.2 * t) + rough * .05 * (rnd() - .5)); ph += pitch / SR;
      if (i % 48 === 0) { amp = []; for (let h = 1; h * pitch < 7500 && h < 22; h++) { const x = h * pitch; let g = 0; f.forEach((F, z) => { const bw = [110, 150, 260][z]; g += [1, .62, .34][z] / Math.sqrt(1 + ((x - F) / bw) ** 2); }); amp.push(g / Math.pow(h, .35)); } }
      let y = 0; for (let h = 0; h < amp.length; h++) y += amp[h] * Math.sin(2 * Math.PI * (h + 1) * ph + h * h * .7);
      const e = clamp((t - plos) / .016, 0, 1) * clamp((d - t) / Math.min(.05, d * .35), 0, 1);
      o[s0 + i] += y * e * drop * (1 - rough * .75); nz[s0 + i] += (rnd() * 2 - 1) * e * (breath + rough * .9);
      if (burst && t < .022) o[s0 + i] += Math.sin(2 * Math.PI * burst * t * (1 + rnd() * .5)) * (rnd() * 2 - 1) * 1.6 * (1 - t / .022);
      if ((c === "s" || c === "h") && t < .07) nz[s0 + i] += (rnd() * 2 - 1) * (c === "s" ? 1.4 : .6) * (1 - t / .07); }
    at += d + gap; }
  const b1 = biquad(nz, "bp", 1500, .7), b2 = biquad(nz, "bp", 3600, .8); for (let i = 0; i < n; i++) o[i] += b1[i] * 1.6 + b2[i] * 1.2;
  const r = norm(o); r.marks = marks; return r; }
const tail = (x, t, f = 4300) => { const n = Math.round(.05 * SR), b = biquad(Float32Array.from({ length: n }, () => rnd() * 2 - 1), "bp", f, 1); const s = Math.round(t * SR), o = new Float32Array(Math.max(x.length, s + n)); o.set(x); for (let i = 0; i < n; i++) o[s + i] += b[i] * 1.6 * Math.exp(-i / n * 5); return norm(o); };
// the big shout: "WAAAIT!"  len = how long it holds
export const WAIT = ({ len = .95, f0 = 470 } = {}) => tail(say([["w", "aaei", len, .82, 1.12]], { f0, breath: .09, vib: .022 }), len + .035);
// happy nonsense talk, for narrating: n syllables, rate = syllables a second, up = excitement (pitch climbs)
export const chatter = (n = 8, { rate = 7, f0 = 420, up = 0, seed = 1 } = {}) => { let z = seed * 9301; const r = () => (z = (z * 16807 + 11) % 2147483647) / 2147483647, C = ["b", "d", "w", "n", "y", "p", "d", ""], W = ["a", "o", "ai", "e", "u", "ei", "ou", "i"]; return say(Array.from({ length: n }, (_, i) => { const p = .88 + r() * .3 + up * i / n * .5, last = i === n - 1; return [C[Math.floor(r() * 8)], W[Math.floor(r() * 8)], (1 / rate - .02) * (last ? 1.7 : .8 + r() * .4), p, p * (last ? 1.14 : .94)]; }), { f0 }); };
// no spit left: a croaking wheeze that dies away
export const dry = ({ len = .7, f0 = 300 } = {}) => say([["h", "ea", len * .55, 1, .85], ["", "a", len * .45, .8, .5]], { f0, rough: .85, breath: .5 });
export const laugh = (n = 6, { f0 = 500 } = {}) => say(Array.from({ length: n }, (_, i) => ["h", i % 2 ? "e" : "a", .085, 1.12 - i * .035, .95 - i * .03]), { f0, gap: .045, breath: .12 });
export const gasp = ({ len = .45 } = {}) => { const n = Math.round(len * SR), x = biquad(Float32Array.from({ length: n }, () => rnd() * 2 - 1), "bp", (i) => 700 + 1500 * (i / n), 1.2); for (let i = 0; i < n; i++) { const p = i / n; x[i] *= Math.sin(Math.PI * Math.min(1, p * 1.05)) ** .7 * (.4 + .6 * p); } return norm(x); };
