import * as A from "../sound.mjs";
const tr = A.track(2); let t = 0;
for (const [k, c] of Object.entries({ boom: A.boom(), rumble: A.rumble(1), whoosh: A.whoosh(), clank: A.clank(), steam: A.steam(), water: A.water(1), file: A.file("sfx/chime.mp3"), tick: A.tick(), bed: A.file("audio/music-lecture.wav", { len: 2 }) })) {
  let s = 0, bad = 0; for (const v of c) { s += v * v; if (!Number.isFinite(v)) bad++; } console.log(k, (c.length / A.SR).toFixed(2) + "s", "rms", Math.sqrt(s / c.length).toFixed(3), "NaN", bad); A.mix(tr, c, t, .5); t += .2; }
A.writeWav("C:/Users/PC/Nokkomo-3D/shared/src/test-mix.wav", tr); console.log("level at 0", A.levelAt(tr, .02).toFixed(2));
