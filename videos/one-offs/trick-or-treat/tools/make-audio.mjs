// Synthesizes the music bed and a few custom sound effects as WAV files.
// Usage: node tools/make-audio.mjs   (writes into assets/audio/)
import { writeFileSync, mkdirSync } from "node:fs";

const SR = 44100;
const out = new URL("../assets/audio/", import.meta.url);
mkdirSync(out, { recursive: true });

const NOTE = (n) => 440 * Math.pow(2, (n - 69) / 12);
const M = { A2: 45, C3: 48, D3: 50, E2: 40, E3: 52, F2: 41, F3: 53, G2: 43, G3: 55, B3: 59, C4: 60, D4: 62, E4: 64, F4: 65, G4: 67, A4: 69, B4: 71, C5: 72, D5: 74, E5: 76, G5: 79, A5: 81, C6: 84 };

function buffer(seconds) { return new Float32Array(Math.ceil(seconds * SR)); }

// plucked tone: a few harmonics with an exponential decay
function pluck(buf, t, midi, len, vol, bright = 0.35) {
  const f = NOTE(midi), start = Math.floor(t * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n && start + i < buf.length; i++) {
    const s = i / SR, env = Math.exp(-s * (5 / len)) * Math.min(1, s * 400);
    const w = Math.sin(2 * Math.PI * f * s) + bright * Math.sin(4 * Math.PI * f * s) + bright * 0.4 * Math.sin(6 * Math.PI * f * s);
    buf[start + i] += w * env * vol;
  }
}

function glide(buf, t, f0, f1, len, vol) {
  const start = Math.floor(t * SR), n = Math.floor(len * SR);
  let ph = 0;
  for (let i = 0; i < n && start + i < buf.length; i++) {
    const p = i / n, f = f0 * Math.pow(f1 / f0, p);
    ph += (2 * Math.PI * f) / SR;
    const env = Math.min(1, i / (SR * 0.02)) * (1 - p) ** 0.6;
    const vib = 1 + 0.02 * Math.sin(2 * Math.PI * 6 * (i / SR));
    buf[start + i] += (Math.sin(ph * vib) + 0.3 * Math.sin(2 * ph)) * env * vol;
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

// ---------- music bed, 12 s at 120 bpm (beat = 0.5 s) ----------
const mus = buffer(12);
// 0 – 4.0  spooky-cute A minor pizzicato
const arp = [M.A4, M.C5, M.E5, M.C5];
for (let i = 0; i < 16; i++) pluck(mus, i * 0.25, arp[i % 4] + (i >= 8 ? 0 : 0), 0.35, 0.22);
for (let b = 0; b < 8; b++) pluck(mus, b * 0.5, b % 2 ? M.E2 : M.A2, 0.5, 0.35, 0.15);
// 4.0 – 5.6  sad: slow falling notes
[[4.0, M.E4], [4.4, M.D4], [4.8, M.C4], [5.2, M.B3]].forEach(([t, n]) => pluck(mus, t, n, 0.5, 0.24, 0.2));
[[4.0, M.A2], [4.8, M.F2]].forEach(([t, n]) => pluck(mus, t, n, 0.8, 0.3, 0.1));
// 5.7 – 8.0  the idea: rising run
[M.A4, M.B4, M.C5, M.D5, M.E5, M.G5, M.A5].forEach((n, i) => pluck(mus, 5.75 + i * 0.3, n, 0.3, 0.2));
for (let b = 0; b < 4; b++) pluck(mus, 6.0 + b * 0.5, M.A2 + (b % 2 ? 7 : 0), 0.45, 0.3, 0.15);
// 8.0 – 12  bright C major bounce
const prog = [[M.C3, [M.C5, M.E5, M.G5, M.E5]], [M.F2, [M.C5, M.F4 + 12, M.A5, M.F4 + 12]], [M.G2, [M.B4, M.D5, M.G5, M.D5]], [M.C3, [M.C5, M.E5, M.G5, M.C6]]];
for (let bar = 0; bar < 4; bar++) {
  const [bass, notes] = prog[bar], t0 = 8.0 + bar * 1.0;
  pluck(mus, t0, bass, 0.5, 0.36, 0.15); pluck(mus, t0 + 0.5, bass + 12, 0.4, 0.26, 0.15);
  notes.forEach((n, i) => pluck(mus, t0 + i * 0.25, n, 0.3, 0.2, 0.45));
}
pluck(mus, 11.5, M.C6, 0.5, 0.18, 0.5);
writeWav("music.wav", mus);

// ---------- doorbell: ding-dong ----------
const ding = buffer(1.2);
pluck(ding, 0, M.E5, 0.9, 0.5, 0.25); pluck(ding, 0.32, M.C5, 0.9, 0.5, 0.25);
writeWav("dingdong.wav", ding);

// ---------- sad "wah-wah" slide ----------
const wah = buffer(1.2);
glide(wah, 0.0, NOTE(M.E4), NOTE(M.D4), 0.35, 0.4);
glide(wah, 0.38, NOTE(M.D4), NOTE(M.A2 + 12), 0.8, 0.4);
writeWav("wahwah.wav", wah);

console.log("wrote music.wav, dingdong.wav, wahwah.wav");
