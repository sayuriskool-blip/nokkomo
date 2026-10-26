import fs from "node:fs";
const [, , htmlPath, svgPath, posePath] = process.argv;
let html = fs.readFileSync(htmlPath, "utf8");
let svg = fs.readFileSync(svgPath, "utf8");
// "Zz" in navy with a white edge so it stays readable on light backgrounds
svg = svg.replace('fill="#ffffff" stroke="#1d4f70" stroke-width="6" paint-order="stroke"', 'fill="#1d4f70" stroke="#ffffff" stroke-width="6" paint-order="stroke"');
const s0 = html.indexOf('<svg id="pSvg"');
const s1 = html.indexOf("</svg>", s0) + "</svg>".length;
if (s0 < 0) throw new Error("pSvg not found");
html = html.slice(0, s0) + svg + html.slice(s1);
const p0 = html.indexOf("      // ---------- penguin expression + outfit switching ----------");
const p1 = html.indexOf("      // ===== hook text + desert (behind the penguin) =====");
if (p0 < 0 || p1 < 0) throw new Error("pose markers not found");
html = html.slice(0, p0) + fs.readFileSync(posePath, "utf8") + html.slice(p1);
fs.writeFileSync(htmlPath, html);
console.log("spliced", html.length);
