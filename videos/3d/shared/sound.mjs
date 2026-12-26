// Sound kit for the 3D previews: everything in the Nokkomo ASMR kit (tick, tink, crunch, fizz, plip, rattle, pour, lid, swish, pad, chime, track, mix, writeWav)
// plus cinematic extras below. All generators return a mono Float32Array peak-normalised to 1; loudness and pan are set in mix(tr, clip, t, vol, pan).
import { execFileSync } from "node:child_process";
export * from "file:///C:/Users/PC/OneDrive/Nokkomo/videos/noki-shorts/_shared/tools/asmr.mjs";
import * as A from "file:///C:/Users/PC/OneDrive/Nokkomo/videos/noki-shorts/_shared/tools/asmr.mjs";
const { SR, biquad, rnd, rr } = A, S = "C:/Users/PC/OneDrive/Nokkomo/videos/noki-shorts/_shared/";
const buf = (s) => new Float32Array(Math.round(s * SR)), noise = (n) => Float32Array.from({ length: n }, () => rnd() * 2 - 1);
export const norm = (x) => { let p = 0; for (const v of x) p = Math.max(p, Math.abs(v)); if (p) for (let i = 0; i < x.length; i++) x[i] /= p; return x; };
// a repo sound as a clip: file("sfx/chime.mp3"), file("audio/music-lecture.wav"); from/len in seconds
export const file = (name, { from = 0, len = 0 } = {}) => { const b = execFileSync("ffmpeg", ["-v", "error", "-ss", String(from), ...(len ? ["-t", String(len)] : []), "-i", S + name, "-f", "f32le", "-ac", "1", "-ar", String(SR), "-"], { maxBuffer: 1 << 28 }); return norm(new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length))); };
// deep impact: pitch-dropping sine + dust thump
export const boom = ({ len = 1.6, f0 = 90, f1 = 32 } = {}) => { const o = buf(len), nz = biquad(noise(o.length), "lp", 260); let ph = 0; for (let i = 0; i < o.length; i++) { const s = i / SR; ph += 2 * Math.PI * (f1 + (f0 - f1) * Math.exp(-s / 0.09)) / SR; o[i] = Math.sin(ph) * Math.exp(-s / (len * .28)) + nz[i] * 2.2 * Math.exp(-s / .12); } return norm(o); };
// low continuous rumble that swells (env p 0..1)
export const rumble = (len, { f = 90, env = (p) => Math.sin(Math.PI * p) } = {}) => { const o = biquad(biquad(noise(Math.round(len * SR)), "lp", f), "lp", f * 1.5); for (let i = 0; i < o.length; i++) o[i] *= env(i / o.length); return norm(o); };
// filtered-noise sweep: f0 -> f1; peak = where it is loudest (0..1). Fly-bys, risers, camera dives
export const whoosh = ({ len = .8, f0 = 300, f1 = 2600, peak = .6, q = 1.1 } = {}) => { const n = Math.round(len * SR), o = biquad(noise(n), "bp", (i) => f0 * Math.pow(f1 / f0, i / n), q); for (let i = 0; i < n; i++) { const p = i / n; o[i] *= p < peak ? (p / peak) ** 2 : ((1 - p) / (1 - peak)) ** 1.6; } return norm(o); };
// metal clank / gear tooth / press: inharmonic partials. small f + long len = heavy
export const clank = ({ f = 620, len = .35, bright = .6, thud = .4 } = {}) => { const o = buf(len), R = [1, 1.52, 2.31, 3.17, 4.6, 6.3]; const nz = biquad(noise(o.length), "hp", 3000); for (let i = 0; i < o.length; i++) { const s = i / SR; let v = 0; R.forEach((r, k) => { v += Math.sin(2 * Math.PI * f * r * s + k) * Math.exp(-s * (k + 1.4) / (len * .55)) * (k ? bright / k : 1); }); o[i] = v * .5 + nz[i] * .5 * Math.exp(-s / .004) + Math.sin(2 * Math.PI * 85 * s) * thud * Math.exp(-s / .05); } return norm(o); };
export const steam = (len = .5) => { const o = biquad(noise(Math.round(len * SR)), "hp", 2600); for (let i = 0; i < o.length; i++) { const p = i / o.length; o[i] *= Math.min(1, p * 25) * (1 - p) ** 2; } return norm(o); };
// rushing water with bubbles; env(p)
export const water = (len, { env = (p) => Math.sin(Math.PI * p) } = {}) => { const n = Math.round(len * SR), a = biquad(noise(n), "bp", 700, .5), b = biquad(noise(n), "bp", 2600, .6), o = new Float32Array(n); for (let i = 0; i < n; i++) o[i] = a[i] * (1 + .5 * Math.sin(i / SR * 23)) + b[i] * .45; for (let k = 0; k < len * 45; k++) { const p = A.plip({ freq: rr(350, 1300), len: rr(.03, .09) }), t = Math.floor(rnd() * n), g = rr(.1, .45); for (let i = 0; i < p.length && t + i < n; i++) o[t + i] += p[i] * g; } for (let i = 0; i < n; i++) o[i] *= env(i / n); return norm(o); };
// peak of |L|,|R| around t: use it to check that a hit really sits where the picture has it
export const levelAt = (tr, t, w = .03) => { let p = 0; for (let i = Math.max(0, Math.round((t - w / 2) * SR)); i < Math.min(tr.L.length, (t + w / 2) * SR); i++) p = Math.max(p, Math.abs(tr.L[i]), Math.abs(tr.R[i])); return p; };
