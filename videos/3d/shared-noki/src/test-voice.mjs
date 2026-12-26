import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs"; import * as N from "file:///C:/Users/PC/Nokkomo-3D/shared-noki/voice.mjs";
const tr = A.track(8); let t = .1; for (const [n, c] of [["chatter", N.chatter(10, { up: .4 })], ["dry", N.dry()], ["gasp", N.gasp()], ["WAIT", N.WAIT()], ["laugh", N.laugh()], ["chatter2", N.chatter(9, { seed: 4 })]]) { A.mix(tr, c, t, .7, 0); console.log(n, t.toFixed(2), (c.length / A.SR).toFixed(2)); t += c.length / A.SR + .25; }
A.writeWav("C:/Users/PC/Nokkomo-3D/shared-noki/build/voice.wav", tr);
