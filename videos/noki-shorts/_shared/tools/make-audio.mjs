// Synthesizes the music beds and custom sound effects for the Noki shorts.
// Usage: node _shared/tools/make-audio.mjs   (writes into _shared/audio/)
// Every bed follows the shared 9 s beat sheet: problem until 4.6 s, riser to 5.1 s, bright payoff after.
import { writeFileSync, mkdirSync } from "node:fs";

const SR = 44100;
const out = new URL("../audio/", import.meta.url);
mkdirSync(out, { recursive: true });

let seed = 3;
const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const NOTE = (n) => 440 * Math.pow(2, (n - 69) / 12);
const buffer = (s) => new Float32Array(Math.ceil(s * SR));

function tone(buf, t, midi, len, vol, { bright = 0.35, wave = "sine", decay = 5 } = {}) {
  const f = NOTE(midi), s0 = Math.floor(t * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n && s0 + i < buf.length; i++) {
    const s = i / SR, env = Math.exp(-s * (decay / len)) * Math.min(1, s * 400);
    let w;
    if (wave === "square") w = Math.sign(Math.sin(2 * Math.PI * f * s)) * 0.5;
    else w = Math.sin(2 * Math.PI * f * s) + bright * Math.sin(4 * Math.PI * f * s) + bright * 0.4 * Math.sin(6 * Math.PI * f * s);
    buf[s0 + i] += w * env * vol;
  }
}
function kick(buf, t, vol = 0.6) {
  const s0 = Math.floor(t * SR), n = Math.floor(0.25 * SR); let ph = 0;
  for (let i = 0; i < n && s0 + i < buf.length; i++) {
    const s = i / SR, f = 50 + 110 * Math.exp(-s * 30); ph += (2 * Math.PI * f) / SR;
    buf[s0 + i] += Math.sin(ph) * Math.exp(-s * 12) * vol;
  }
}
function noise(buf, t, len, vol, { lp = 0.3, env = (p) => 1 - p } = {}) {
  const s0 = Math.floor(t * SR), n = Math.floor(len * SR); let y = 0;
  for (let i = 0; i < n && s0 + i < buf.length; i++) {
    y += lp * ((rnd() * 2 - 1) - y);
    buf[s0 + i] += y * env(i / n) * vol;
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

// ---------- music beds (9 s) ----------
function bed(name, { beat, riff, bass, kicks = false, problemVol = 0.22, outroRoot = 65 }) {
  const m = buffer(9);
  // 0 – 4.6 problem riff
  for (let t = 0, i = 0; t < 4.6; t += beat / 2, i++) tone(m, t, riff[i % riff.length], beat * 0.9, problemVol, { bright: 0.25 });
  for (let t = 0, i = 0; t < 4.6; t += beat, i++) { tone(m, t, bass[i % bass.length], beat, 0.32, { bright: 0.1 }); if (kicks) kick(m, t, 0.5); }
  // 4.6 – 5.1 riser
  [0, 2, 4, 5, 7, 9, 12].forEach((d, i) => tone(m, 4.6 + i * 0.07, 62 + d, 0.18, 0.2, { bright: 0.5 }));
  // 5.1 – 9 bright major payoff (I – IV – V – I)
  const prog = [[outroRoot - 24, [0, 4, 7, 4]], [outroRoot - 19, [5, 9, 12, 9]], [outroRoot - 17, [7, 11, 14, 11]], [outroRoot - 24, [0, 4, 7, 12]]];
  prog.forEach(([b, notes], bar) => {
    const t0 = 5.1 + bar * 0.8;
    tone(m, t0, b, 0.45, 0.36, { bright: 0.15 }); tone(m, t0 + 0.4, b + 12, 0.35, 0.26, { bright: 0.15 });
    if (kicks) { kick(m, t0, 0.5); kick(m, t0 + 0.4, 0.4); }
    notes.forEach((d, i) => tone(m, t0 + i * 0.2, outroRoot + 7 + d, 0.28, 0.19, { bright: 0.45 }));
  });
  [0, 4, 7, 12].forEach((d) => tone(m, 8.3, outroRoot + d, 0.7, 0.15, { bright: 0.4 }));
  writeWav(`music-${name}.wav`, m);
}
bed("lecture", { beat: 0.75, riff: [57, 60, 64, 60], bass: [45, 40], problemVol: 0.16 });            // slow, sleepy
bed("grandma", { beat: 0.5, riff: [67, 71, 74, 71, 67, 72, 76, 72], bass: [43, 50, 50], outroRoot: 67 }); // waltz-ish
bed("party", { beat: 0.46, riff: [57, 57, 60, 62, 64, 62, 60, 57], bass: [33, 33, 36, 38], kicks: true });
bed("wake", { beat: 0.6, riff: [64, 67, 71, 67], bass: [40, 47], problemVol: 0.15, outroRoot: 64 });
bed("coffee", { beat: 0.3, riff: [62, 63, 62, 65, 62, 63, 62, 67], bass: [38, 38, 41, 43], kicks: true });
bed("present", { beat: 0.7, riff: [57, 56, 57, 58], bass: [33, 32], problemVol: 0.18 });            // tense chromatic
bed("gym", { beat: 0.4, riff: [57, 60, 62, 64, 62, 60], bass: [33, 33, 40, 38], kicks: true });

// ---------- sound effects ----------
// lecture babble: muffled, syllable-shaped "blah blah"
{ const b = buffer(2.2); let ph = 0, lp = 0;
  for (let i = 0; i < b.length; i++) {
    const s = i / SR, syl = Math.max(0, Math.sin(Math.PI * ((s * 5.2) % 1))) ** 0.6;
    const f = 140 + 30 * Math.sin(s * 3.1) + 15 * Math.sin(s * 11); ph += (2 * Math.PI * f) / SR;
    const raw = (Math.sin(ph) + 0.6 * Math.sin(2 * ph) + 0.4 * Math.sin(3 * ph) + 0.25 * Math.sin(5 * ph)) * syl;
    lp += 0.12 * (raw - lp); b[i] = lp * 0.8;
  } writeWav("blah.wav", b); }
// alarm clock beeps
{ const b = buffer(1.4); for (let k = 0; k < 6; k++) tone(b, k * 0.22, 93, 0.12, 0.35, { wave: "square", decay: 0.5 }); writeWav("alarm.wav", b); }
// snore: two breathy snores
{ const b = buffer(2.4); [0, 1.2].forEach((t) => { noise(b, t, 0.7, 0.6, { lp: 0.06, env: (p) => Math.sin(Math.PI * p) }); noise(b, t + 0.75, 0.35, 0.25, { lp: 0.2, env: (p) => Math.sin(Math.PI * p) }); }); writeWav("snore.wav", b); }
// creaky beak: jittery falling saw
{ const b = buffer(0.7); let ph = 0; for (let i = 0; i < b.length; i++) { const p = i / b.length, f = 220 - 90 * p + 25 * (rnd() - 0.5); ph += (2 * Math.PI * f) / SR; b[i] = ((ph / Math.PI) % 2 - 1) * 0.35 * Math.sin(Math.PI * p) * (0.6 + 0.4 * (rnd() > 0.7)); } writeWav("creak.wav", b); }
// applause
{ const b = buffer(1.8); for (let k = 0; k < 90; k++) noise(b, rnd() * 1.6, 0.03, 0.4 * (0.5 + rnd()), { lp: 0.6, env: (p) => Math.exp(-p * 6) }); writeWav("clap.wav", b); }
// cracker crunch
{ const b = buffer(0.5); for (let k = 0; k < 14; k++) noise(b, k * 0.025 + rnd() * 0.01, 0.02, 0.6, { lp: 0.5, env: (p) => Math.exp(-p * 4) }); writeWav("crunch.wav", b); }
// heartbeat thump-thump x2
{ const b = buffer(1.6); [0, 0.22, 0.8, 1.02].forEach((t, i) => kick(b, t, i % 2 ? 0.5 : 0.75)); writeWav("heartbeat.wav", b); }
// coffee jitters: fast rattling clicks
{ const b = buffer(1.2); for (let k = 0; k < 40; k++) noise(b, k * 0.028, 0.012, 0.5, { lp: 0.7, env: (p) => 1 - p }); writeWav("jitter.wav", b); }
// gym huffing: breathy puffs
{ const b = buffer(1.6); [0, 0.4, 0.8, 1.2].forEach((t) => noise(b, t, 0.28, 0.55, { lp: 0.15, env: (p) => Math.sin(Math.PI * p) ** 2 })); writeWav("huff.wav", b); }

console.log("audio written");
