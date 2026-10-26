// Builds "<folder> - storyboard and plot.docx" for one run, from its run.json.
// Usage (after `source workflow/scripts/env.sh`):  node workflow/scripts/storyboard_doc.js workflow/runs/<run>
// Needs run.json fields: title, video, delivered.folder_name, idea {caption, beats[], who, flavor},
// doc {plot[], rows[[time, what, onScreenText, sound, frameAtSeconds]], music, sfx, poses}.
// Extracts one frame per row from the video with ffmpeg, writes the .docx into the run folder, prints its path.
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType,
  ImageRun, AlignmentType, LevelFormat, BorderStyle, VerticalAlign,
} = require("docx");

const runDir = path.resolve(process.argv[2] || "");
const run = JSON.parse(fs.readFileSync(path.join(runDir, "run.json"), "utf8"));
const NOKKOMO = path.resolve(__dirname, "..", "..");
const NAVY = "0D2B4F";
const idea = run.idea || {}, d = run.doc || {};
// flavor may be one name, a list, or "all four"
const FLAVOR_NAMES = ["Strawberry", "Lemon", "Watermelon", "Passion Fruit"];
const flavorList = Array.isArray(idea.flavor) ? idea.flavor : /all|four|every/i.test(String(idea.flavor || "")) ? FLAVOR_NAMES : [idea.flavor].filter(Boolean);
const folder = (run.delivered && run.delivered.folder_name) || `${run.title} video`;
const video = path.isAbsolute(run.video) ? run.video : path.join(NOKKOMO, run.video);
if (!fs.existsSync(video)) { console.error("video not found: " + video); process.exit(1); }
if (!Array.isArray(d.rows) || !d.rows.length) { console.error("run.json has no doc.rows"); process.exit(1); }

// frames
const framesDir = path.join(runDir, "frames");
fs.mkdirSync(framesDir, { recursive: true });
const frames = d.rows.map((r, i) => {
  const out = path.join(framesDir, `f${String(i + 1).padStart(2, "0")}.jpg`);
  execFileSync("ffmpeg", ["-v", "error", "-y", "-ss", String(r[4] ?? i * 0.75), "-i", video, "-frames:v", "1", "-vf", "scale=360:-1", "-q:v", "3", out]);
  return out;
});

const W = [500, 1000, 1900, 2760, 1800, 1400];
const border = { style: BorderStyle.SINGLE, size: 4, color: "B8C7D9" };
const borders = { top: border, bottom: border, left: border, right: border };
const cell = (children, w, shade) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
  margins: { top: 80, bottom: 80, left: 100, right: 100 },
  shading: shade ? { type: ShadingType.CLEAR, color: "auto", fill: shade } : undefined, children,
});
const small = (t, bold) => new Paragraph({ children: [new TextRun({ text: String(t ?? ""), size: 18, bold })] });
const p = (t) => new Paragraph({ spacing: { after: 120 }, children: [new TextRun(t)] });
const rich = (runs) => new Paragraph({ spacing: { after: 120 }, children: runs.map((r) => new TextRun(r)) });
const h1 = (t, br) => new Paragraph({ heading: HeadingLevel.HEADING_1, keepNext: true, pageBreakBefore: !!br, spacing: { before: 240, after: 120 }, children: [new TextRun(t)] });
const bullet = (t) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 }, children: [new TextRun(t)] });
const num = (t) => new Paragraph({ numbering: { reference: "beats", level: 0 }, spacing: { after: 60 }, children: [new TextRun(t)] });

const header = new TableRow({ tableHeader: true, children: ["#", "Time", "Frame", "What happens", "On-screen text", "Sound"].map((t, i) =>
  cell([new Paragraph({ children: [new TextRun({ text: t, bold: true, color: "FFFFFF", size: 18 })] })], W[i], NAVY)) });
const body = d.rows.map((r, i) => new TableRow({ cantSplit: true, children: [
  cell([small(i + 1, true)], W[0]), cell([small(r[0])], W[1]),
  cell([new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "jpg", data: fs.readFileSync(frames[i]), transformation: { width: 92, height: 164 } })] })], W[2]),
  cell([small(r[1])], W[3]), cell([small(r[2])], W[4]), cell([small(r[3])], W[5]),
] }));

const created = new Date(run.created || Date.now());
const dateLong = created.toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
const doc = new Document({
  creator: "Sayuri Schey",
  title: `${folder}: storyboard and plot`,
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { size: 44, bold: true, color: NAVY, font: "Arial" }, paragraph: { spacing: { after: 80 } } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 28, bold: true, color: NAVY, font: "Arial" }, paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 0 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    { reference: "beats", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1)", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    children: [
      new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun(folder.replace(/^(\d\d)-(\d\d)/, "$1/$2"))] }),
      new Paragraph({ spacing: { after: 240 }, border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: NAVY, space: 6 } }, children: [new TextRun({ text: "Noki shorts · storyboard and plot", italics: true, color: "4A5A70" })] }),
      rich([{ text: "Made by: ", bold: true }, "Sayuri Schey (Nokkomo University)"]),
      rich([{ text: "Date: ", bold: true }, dateLong]),
      rich([{ text: "Video file: ", bold: true }, `${folder}.mp4 (in this folder)`]),
      rich([{ text: "Format: ", bold: true }, d.format || "vertical 1080×1920 · 60 fps · with music and sound effects"]),
      rich([{ text: "Flavor featured: ", bold: true }, flavorList.join(", ")]),
      h1("The idea (Noki pitch format)"),
      rich([{ text: "Caption: ", bold: true }, `"${idea.caption || ""}"`]),
      rich([{ text: "Beats:", bold: true }]),
      ...(idea.beats || []).map(num),
      rich([{ text: "Who it gets sent to: ", bold: true }, idea.who || ""]),
      h1("Plot"),
      ...(d.plot || []).map(p),
      p("The mint is the fix inside the moment, not an ad."),
      h1("Storyboard", true),
      new Table({ width: { size: 9360, type: WidthType.DXA }, columnWidths: W, rows: [header, ...body] }),
      h1("Sound"),
      bullet(d.music || "A music bed made for this video, timed to the beats."),
      bullet(`Sound effects: ${d.sfx || "see storyboard"}.`),
      h1("What it's made from"),
      bullet(`Characters: the Noki kit's own pose images (transparent cut-outs). ${d.poses || ""}`),
      bullet(`${flavorList.length > 1 ? "Bottles: the kit's " + flavorList.join(", ") + " bottle PNGs" : "Bottle: the kit's " + (flavorList[0] || "") + " bottle PNG"}, pasted in, never redrawn. The mint is a plain white oval.`),
      ...(d.ai_clips ? [bullet(`AI clips: ${d.ai_clips}`)] : []),
      bullet("Logo: the real Nokkomo logo. Scenery, props and captions drawn in code; built in HyperFrames."),
      h1("Brand check"),
      bullet(run.check ? `Automatic brand check: ${run.check.pass ? "passed" : "FAILED"}${(run.check.warnings || []).length ? `, warnings: ${run.check.warnings.map((w) => (typeof w === "string" ? w : w.message || w.code)).join("; ")}` : ""}.` : "Automatic brand check: not run."),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  const out = path.join(runDir, `${folder} - storyboard and plot.docx`);
  fs.writeFileSync(out, buf);
  console.log(out);
});
