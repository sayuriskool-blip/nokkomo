// Noki's lines. The start of every syllable goes to marks.json, so that anim.py opens the beak exactly there.
import { say, chatter, dry, laugh, gasp } from "file:///C:/Users/PC/Nokkomo-3D/shared-noki/voice.mjs";
import { writeFileSync } from "node:fs"; import { fileURLToPath } from "node:url";
const syl = (list, o) => say(list, o);
const first = (c, k, s) => { const n = Math.round((s + .1) * 48000), o = c.slice(0, n), e = Math.round(s * 48000); for (let i = 0; i < n; i++) o[i] *= i < e - 700 ? 1 : i < e ? (e - i) / 700 : 0; o.marks = c.marks.slice(0, k); return o; };       // only the first k syllables
export const VO = [   // [time, clip, volume, pan, name]
  [0.02, syl([["", "au", .16, 1.02, 1.12], ["d", "a", .12, .95, .95], ["b", "e", .11, 1, 1], ["n", "ou", .30, 1.16, 1.42]], { f0: 430 }), .50, 0, "welcome"],
  [0.94, chatter(4, { rate: 6, up: .5, seed: 3 }), .40, .1, "noodles"],
  [1.70, chatter(4, { rate: 6, up: .3, seed: 7 }), .38, -.1, "chop"],
  [2.44, syl([["y", "u", .10, .72, .74], ["n", "o", .16, .74, .80]], { f0: 400, breath: .16 }), .28, 0, "hush"],
  [2.81, syl([["h", "a", .13, 1.35, 1.2]], { f0: 470 }), .48, 0, "HA"],
  [2.98, syl([["", "ou", .24, 1.1, 1.5]], { f0: 430 }), .34, 0, "ooh"],
  [3.28, first(chatter(3, { rate: 6, up: -.3, seed: 5 }), 2, .302), .40, 0, "still talking"],
  [3.583, syl([["b", "a", .10, .88, .78], ["", "e", .10, .70, .52]], { f0: 390, rough: .45, breath: .30 }), .32, 0, "falters"],
  [4.05, dry({ len: .30, f0: 310 }), .32, 0, "voice gives out"],
  [4.44, dry({ len: .60, f0: 270 }), .40, 0, "croak"],
  [6.68, syl([["w", "aai", .30, .9, 1.35]], { f0: 450, vib: .02 }), .40, -.1, "woah"],
  [7.12, syl([["w", "ii", .62, 1.1, 1.62]], { f0: 450, vib: .03 }), .46, .1, "wheee"],
  [8.44, syl([["t", "a", .10, 1.05, 1.05], ["d", "aa", .30, 1.32, 1.4]], { f0: 440 }), .50, 0, "ta-daa"],
  [9.00, syl([["w", "a", .22, 1.35, 1.1]], { f0: 440 }), .42, -.1, "mwah"],
  [9.66, syl([["", "a", .24, 1.05, 1.3]], { f0: 430, breath: .2 }), .38, 0, "aah"],
];
if (process.argv[1] && fileURLToPath(import.meta.url).toLowerCase() === process.argv[1].replace(/\//g, "\\").toLowerCase()) {
  writeFileSync(new URL("./marks.json", import.meta.url), JSON.stringify(VO.flatMap(([t, c, , , n]) => (c.marks || [0]).map((m, i, a) => [+(t + m).toFixed(3), +(((a[i + 1] ?? (c.length / 48000 - .1)) - m)).toFixed(3), n])))); console.log("marks ok"); }
