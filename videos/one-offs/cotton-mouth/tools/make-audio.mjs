// Synthesizes the music bed and the muffled "mmf mmf" for the cotton-mouth video.
// Usage: node tools/make-audio.mjs   (writes into assets/audio/)
import { writeFileSync, mkdirSync } from "node:fs";

const SR = 44100;
const out = new URL("../assets/audio/", import.meta.url);
mkdirSync(out, { recursive: true });

const NOTE = (n) => 440 * Math.pow(2, (n - 69) / 12);
const buffer = (s) => new Float32Array(Math.ceil(s * SR));

function pluck(buf, t, midi, len, vol, bright = 0.35) {
  const f = NOTE(midi), start = Math.floor(t * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n && start + i < buf.length; i++) {
    const s = i / SR, env = Math.exp(-s * (5 / len)) * Math.min(1, s * 400);
    const w = Math.sin(2 * Math.PI * f * s) + bright * Math.sin(4 * Math.PI * f * s) + bright * 0.4 * Math.sin(6 * Math.PI * f * s);
    buf[start + i] += w * env * vol;
  }
}

function writeWav(name, buf) {
  let peak = 0;
  for (const v of buf) peak = Math.max(peak, Math.abs(v));
  const g = peak > 0.95 ? 0.95 / peak : 1;
  const data = Buffer.alloc(buf.length * 2);
  buf.forEach((v, i) => data.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v * g)) * 32767), i * 2));
  const h = Buffer.alloc(44);
  h.write("RIFF", 0); h.writeUInt32LE(36 + data.length, 4); h.write("WAVE", 8); h.write("fmt ", 12);
  h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(SR, 24);
  h.writeUInt32LE(SR * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write("data", 36); h.writeUInt32LE(data.length, 40);
  writeFileSync(new URL(name, out), Buffer.concat([h, data]));
}

// ---------- music bed, 9 s ----------
const mus = buffer(9);
// 0 – 1.2  hook: a punchy minor stab
[50, 53, 57, 62].forEach((n) => pluck(mus, 0.0, n, 1.0, 0.22, 0.6));
pluck(mus, 0.0, 38, 1.2, 0.4, 0.2);
// 1.2 – 4.4  stuffy, bouncy D minor (muted, low)
const riff = [62, 65, 69, 65, 62, 64, 65, 64];
for (let i = 0; i < 13; i++) pluck(mus, 1.2 + i * 0.25, riff[i % 8] - 12, 0.22, 0.24, 0.1);
for (let b = 0; b < 7; b++) pluck(mus, 1.2 + b * 0.5, b % 2 ? 45 : 38, 0.45, 0.34, 0.1);
// 4.4 – 5.0  riser into the fizz
[62, 64, 65, 67, 69, 72].forEach((n, i) => pluck(mus, 4.4 + i * 0.1, n, 0.2, 0.2, 0.5));
// 5.0 – 9  bright F major bounce
const prog = [[41, [72, 77, 81, 77]], [46, [74, 77, 82, 77]], [48, [72, 76, 79, 76]], [41, [72, 77, 81, 84]]];
for (let bar = 0; bar < 4; bar++) {
  const [bass, notes] = prog[bar], t0 = 5.0 + bar * 0.8;
  pluck(mus, t0, bass, 0.45, 0.36, 0.15); pluck(mus, t0 + 0.4, bass + 12, 0.35, 0.26, 0.15);
  notes.forEach((n, i) => pluck(mus, t0 + i * 0.2, n, 0.28, 0.19, 0.45));
}
[65, 69, 72, 77].forEach((n) => pluck(mus, 8.2, n, 0.8, 0.16, 0.4));
writeWav("music.wav", mus);

// ---------- muffled "mmf mmmf!" through a mouthful of cotton ----------
const mmf = buffer(1.3);
let lp = 0, ph = 0;
[[0.0, 0.35, 190, 230], [0.48, 0.6, 210, 170]].forEach(([t0, len, f0, f1]) => {
  const s0 = Math.floor(t0 * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n; i++) {
    const p = i / n, f = f0 + (f1 - f0) * p;
    ph += (2 * Math.PI * f) / SR;
    const env = Math.sin(Math.PI * Math.min(1, p * 1.15)) ** 0.7;
    const raw = (Math.sin(ph) + 0.5 * Math.sin(2 * ph) + 0.3 * Math.sin(3 * ph)) * env * (0.85 + 0.15 * Math.sin(2 * Math.PI * 9 * i / SR));
    lp += 0.08 * (raw - lp); // heavy low-pass = muffled
    mmf[s0 + i] += lp * 0.9;
  }
});
writeWav("mmf.wav", mmf);

console.log("wrote music.wav, mmf.wav");
