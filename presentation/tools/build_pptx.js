// Builds presentation/slides.pptx (editable PowerPoint version of the deck)
// from the SAME exported experiment data the HTML deck uses.
//
//   cd presentation/tools && npm install && node build_pptx.js [demo|real]
//
// Charts are native PowerPoint charts (editable); audio clips are embedded.
// The HTML deck (presentation/index.html) is the main format: it has the
// step animation on slide 2 and the live-demo link. PowerPoint has no
// animation here - the four method steps appear side by side.
"use strict";
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const Story = require("../../showcase/story.js");

const ROOT = path.resolve(__dirname, "..", "..");
const TAG = process.argv[2] || fs.readFileSync(path.join(ROOT, "showcase/data/current.js"), "utf8").match(/"(.*)"/)[1];
const DATA_DIR = path.join(ROOT, "showcase/data", TAG);
const D = JSON.parse(fs.readFileSync(path.join(DATA_DIR, "data.json"), "utf8"));
const S = Story.build(D);
const OUT = path.join(ROOT, "presentation/slides.pptx");
const ASSETS = path.join(ROOT, "presentation/assets");

// speaker notes: single source = the <aside class="notes"> blocks of index.html
const html = fs.readFileSync(path.join(ROOT, "presentation/index.html"), "utf8");
const NOTES = [...html.matchAll(/<aside class="notes">([\s\S]*?)<\/aside>/g)]
  .map((m) => m[1].trim().split("\n").map((l) => l.trim()).join("\n"));

// Colours are written as hex so the file looks the same on every computer.
const THEME = {
  name: "Project13",
  headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "1D1D1F", lt1: "FFFFFF", dk2: "3A3A3C", lt2: "F4F6F8",
            accent1: "257DE0", accent2: "F47230", accent3: "5C5C5C", accent4: "A8430F",
            accent5: "0F4C92", accent6: "D6D6D6", hlink: "257DE0", folHlink: "6A4CE2" }
};
const HEX = { orig: "257DE0", recon: "F47230", reconInk: "A8430F", ink: "1D1D1F", muted: "5C5C5C",
              grid: "E4E4E4", soft: "F4F6F8", faint: "A9CBF2" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.author = "EEE309 Group 13";
pres.title = "Compressing Sound by Throwing Away Fourier Coefficients";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };

pres.defineSlideMaster({
  title: "TITLE_ONLY",
  background: { color: "FFFFFF" },
  margin: [0.5, 0.6, 0.4, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9,
        fontSize: 36, bold: true, color: HEX.ink, valign: "middle", align: "left", margin: 0 }, text: "Title" } },
    { text: { text: "EEE309/EEE311 · Group 13 · Project 13",
        options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 11, color: HEX.muted, margin: 0 } } }
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 11, color: "5C5C5C" }
});

const sourceBadge = (slide) => slide.addText(S.sourceLabel, {
  x: 8.6, y: 6.55, w: 4.1, h: 0.38, fontSize: 12, bold: true, color: HEX.ink, align: "center",
  shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.06,
  line: { color: HEX.ink, width: 1.5, dashType: D.synthetic ? "dash" : "solid" }, fill: { color: "FFFFFF" },
  isTextBox: true, objectName: "Data source badge" });

const audio = (slide, rel, x, y, size, cover, name) => slide.addMedia({
  type: "audio", path: path.join(DATA_DIR, rel), x, y, w: size, h: size,
  cover: "image/png;base64," + fs.readFileSync(path.join(ASSETS, cover)).toString("base64"),
  objectName: name });

const axisText = { catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisTitleFontFace: "+mn-lt",
  valAxisTitleFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  catAxisTitleColor: HEX.ink, valAxisTitleColor: HEX.ink,
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" } };

const pct = (p) => Story.pct(p);
const every = (arr, n) => arr.filter((_, i) => i % n === 0);

// ---------------------------------------------------------------- slide 1 hook
{
  pres.addSection({ title: "Hook" });
  const s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Hook" });
  s.addText("Which one kept only 10% of the coefficients?", { placeholder: "title" });
  ["A", "B"].forEach((L, i) => {
    const x = 1.6 + i * 5.4;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 4.7, h: 3.9, rectRadius: 0.15,
      fill: { color: HEX.soft }, line: { color: HEX.soft }, objectName: `Card ${L}` });
    s.addText(L, { x, y: 1.75, w: 4.7, h: 1.7, fontSize: 110, bold: true, align: "center",
      color: HEX.ink, isTextBox: true, objectName: `Letter ${L}` });
    audio(s, D.hook[L], x + 1.75, 3.55, 1.2, "audio_neutral.png", `Sound ${L}`);
    s.addText(`Sound ${L}`, { x, y: 4.85, w: 4.7, h: 0.45, fontSize: 20, bold: true, align: "center",
      color: HEX.ink, isTextBox: true });
  });
  s.addText("Click a play icon to listen. The answer is in the speaker notes.", {
    x: 1.6, y: 5.75, w: 10, h: 0.4, fontSize: 16, color: HEX.muted, isTextBox: true, margin: 0 });
  sourceBadge(s);
  s.addNotes("ANSWER: " + S.hookAnswer + "\n\n" + NOTES[0].split("\n")
    .map((l) => (l.startsWith("Press →") ? "PowerPoint version: there is no reveal step - say the answer from the first line of these notes." : l))
    .join("\n"));
}

// ---------------------------------------------------------------- slide 2 method
{
  pres.addSection({ title: "Method" });
  const s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Method" });
  s.addText("One 1024-sample block, four steps", { placeholder: "title" });
  const sig = D.signals.speech, mb = sig.method_block, b = mb.block, key = "0.1";
  const nIdx = mb.x.map((_, i) => String(i));
  const K = sig.db10[b].length, df = sig.freq_step_hz, kmax = Math.min(K, Math.round(4000 / df) + 1);
  const freqs = [...Array(kmax).keys()].map((k) => String(Math.round(k * df)));
  const db = sig.db10[b].slice(0, kmax).map((v) => Math.max(v / 10, -100));
  const kept = db.map((v, k) => (sig.rank[b][k] < sig.stops[key].nkeep[b] ? v : null));
  const steps = [["1  Cut a block", "1024 samples"], ["2  DFT", "1024 coefficients"],
                 ["3  Keep the largest 10%", "conjugate pairs together"], ["4  Inverse DFT", "rebuild the block"]];
  const W = 2.95, G = 0.1, X0 = 0.6, Y = 1.35;
  steps.forEach(([t, sub], i) => {
    s.addText([{ text: t, options: { bold: true, fontSize: 16, color: "FFFFFF", breakLine: true } },
               { text: sub, options: { fontSize: 12, color: "FFFFFF" } }],
      { x: X0 + i * (W + G), y: Y, w: W, h: 0.75, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08,
        fill: { color: HEX.ink }, margin: 8, valign: "middle", isTextBox: true, objectName: `Step ${i + 1}` });
  });
  const base = Object.assign({ x: 0, y: 2.25, w: W, h: 3.6, lineSize: 1.5, lineDataSymbol: "none",
    showLegend: false, valAxisMinVal: undefined, catAxisLabelFrequency: 256, valAxisLabelFontSize: 10,
    catAxisLabelFontSize: 10, showValAxisTitle: true, showCatAxisTitle: true, valAxisTitleFontSize: 11,
    catAxisTitleFontSize: 11 }, axisText);
  const lim = Math.ceil(Math.max(...mb.x.map(Math.abs), ...mb.y.map(Math.abs)) * 10) / 10;
  s.addChart(pres.charts.LINE, [{ name: "Original block", labels: nIdx, values: mb.x }],
    Object.assign({}, base, { x: X0, chartColors: [HEX.orig], valAxisMinVal: -lim, valAxisMaxVal: lim,
      catAxisTitle: "Sample n", valAxisTitle: "x[n]" }));
  s.addChart(pres.charts.LINE, [{ name: "Spectrum (dB)", labels: freqs, values: db }],
    Object.assign({}, base, { x: X0 + (W + G), chartColors: [HEX.orig], valAxisMinVal: -100, valAxisMaxVal: 0,
      catAxisLabelFrequency: 64, catAxisTitle: "Frequency (Hz)", valAxisTitle: "dB" }));
  s.addChart(pres.charts.LINE, [
      { name: "Discarded (set to zero)", labels: freqs, values: db },
      { name: "Kept", labels: freqs, values: kept }],
    Object.assign({}, base, { x: X0 + 2 * (W + G), chartColors: [HEX.faint, HEX.recon],
      lineDataSymbol: "circle", lineDataSymbolSize: 4, valAxisMinVal: -100, valAxisMaxVal: 0,
      catAxisLabelFrequency: 64, catAxisTitle: "Frequency (Hz)", valAxisTitle: "dB",
      showLegend: true, legendPos: "b", legendFontSize: 10, displayBlanksAs: "gap" }));
  s.addChart(pres.charts.LINE, [
      { name: "Original", labels: nIdx, values: mb.x },
      { name: "Reconstructed (10% kept)", labels: nIdx, values: mb.y }],
    Object.assign({}, base, { x: X0 + 3 * (W + G), chartColors: [HEX.orig, HEX.recon], valAxisMinVal: -lim,
      valAxisMaxVal: lim, catAxisTitle: "Sample n", valAxisTitle: "x[n]", showLegend: true, legendPos: "b",
      legendFontSize: 10 }));
  s.addText([{ text: "Kept", options: { bold: true, color: HEX.reconInk } },
             { text: " = largest 10% of the coefficients; the rest are set to zero. " },
             { text: "Original", options: { bold: true, color: HEX.orig } }, { text: " vs " },
             { text: "reconstructed", options: { bold: true, color: HEX.reconInk } },
             { text: " block after the inverse DFT." }],
    { x: X0, y: 6.0, w: 12.1, h: 0.45, fontSize: 16, color: HEX.ink, isTextBox: true, margin: 0 });
  s.addNotes("PowerPoint version: the four steps are shown side by side (the step-by-step animation is in presentation/index.html).\n\n" + NOTES[1]);
}

// ---------------------------------------------------------------- slide 3 live
{
  pres.addSection({ title: "Live experiment" });
  const s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Live experiment" });
  s.addText("Live experiment: same budget, speech vs. music", { placeholder: "title" });
  s.addImage({ path: path.join(ASSETS, "demo_screenshot.png"), x: 0.6, y: 1.4, w: 7.4, h: 4.625,
    altText: "Screenshot of the live demo: block spectrum with kept coefficients in orange", objectName: "Demo screenshot" });
  s.addText("Open the live demo: showcase/index.html", { x: 8.4, y: 1.4, w: 4.3, h: 0.95, fontSize: 20, bold: true,
    color: "FFFFFF", align: "center", valign: "middle", shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1,
    fill: { color: HEX.ink }, isTextBox: true, objectName: "Demo link",
    hyperlink: { url: "../showcase/index.html", tooltip: "Opens the offline demo in the browser" } });
  s.addText([
    { text: "1.  Speech, 10% kept: play, switch " },
    { text: "Original", options: { bold: true, color: HEX.orig } }, { text: " ↔ " },
    { text: "Reconstructed", options: { bold: true, color: HEX.reconInk, breakLine: true } },
    { text: "2.  Same 10% for music", options: { breakLine: true } },
    { text: "3.  Down to 1% and listen again" }],
    { x: 8.4, y: 2.6, w: 4.3, h: 2.4, fontSize: 18, color: HEX.ink, paraSpaceAfter: 10, valign: "top", isTextBox: true });
  s.addText("If the link does not open from PowerPoint: double-click showcase/index.html in Finder, or run  python run.py showcase",
    { x: 8.4, y: 5.1, w: 4.3, h: 0.9, fontSize: 13, color: HEX.muted, isTextBox: true, margin: 0 });
  s.addNotes(NOTES[2]);
}

// ---------------------------------------------------------------- slide 4 results
{
  pres.addSection({ title: "Results" });
  const s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Results" });
  s.addText("Results: SNR vs. coefficients kept", { placeholder: "title" });
  const curve = (n) => D.signals[n].snr_curve.filter((p) => p.requested_fraction < 1);
  const labels = curve("speech").map((p) => pct(p.requested_fraction));
  s.addChart(pres.charts.LINE, [
      { name: "Speech", labels, values: curve("speech").map((p) => p.snr_db) },
      { name: "Music", labels, values: curve("music").map((p) => p.snr_db) }],
    Object.assign({ x: 0.6, y: 1.35, w: 7.9, h: 4.6, chartColors: [HEX.ink, "6A4CE2"], lineSize: 2.5,
      lineDataSymbol: "circle", lineDataSymbolSize: 7, showLegend: true, legendPos: "t", legendFontSize: 14,
      catAxisTitle: "Coefficients kept per 1024-sample block (requested)", valAxisTitle: "SNR (dB)",
      showCatAxisTitle: true, showValAxisTitle: true, catAxisLabelFontSize: 13, valAxisLabelFontSize: 13,
      catAxisTitleFontSize: 14, valAxisTitleFontSize: 14, valAxisMinVal: 0,
      showValue: false }, axisText));
  s.addText("Categories are the requested fractions (not to scale). 100% kept is lossless and not drawn.",
    { x: 0.6, y: 6.0, w: 7.9, h: 0.4, fontSize: 13, color: HEX.muted, isTextBox: true, margin: 0 });
  ["speech", "music"].forEach((n, i) => {
    const y = 1.35 + i * 2.45, o = D.signals[n].stops["0.1"];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.9, y, w: 3.8, h: 2.2, rectRadius: 0.12,
      fill: { color: HEX.soft }, line: { color: HEX.soft }, objectName: `${n} sample card` });
    s.addText(`${n[0].toUpperCase() + n.slice(1)} · 10% kept`, { x: 9.1, y: y + 0.1, w: 3.4, h: 0.45,
      fontSize: 18, bold: true, color: HEX.ink, isTextBox: true, margin: 0 });
    audio(s, D.signals[n].original_audio, 9.15, y + 0.65, 0.8, "audio_original.png", `${n} original`);
    s.addText("Original", { x: 9.0, y: y + 1.45, w: 1.1, h: 0.3, fontSize: 12, align: "center", color: HEX.orig, bold: true, isTextBox: true, margin: 0 });
    audio(s, o.audio, 10.45, y + 0.65, 0.8, "audio_reconstructed.png", `${n} 10% kept`);
    s.addText("10% kept", { x: 10.3, y: y + 1.45, w: 1.1, h: 0.3, fontSize: 12, align: "center", color: HEX.reconInk, bold: true, isTextBox: true, margin: 0 });
    s.addText(`SNR ${Story.fmtSnr(o)}`, { x: 9.1, y: y + 1.75, w: 3.4, h: 0.35, fontSize: 15, color: HEX.ink, isTextBox: true, margin: 0 });
  });
  sourceBadge(s);
  s.addNotes(NOTES[3]);
}

// ---------------------------------------------------------------- slide 5 boundaries
{
  pres.addSection({ title: "Block boundaries" });
  const s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Block boundaries" });
  s.addText("Block boundaries: no overlap vs. 50% overlap", { placeholder: "title" });
  const sigName = "speech", z = D.signals[sigName].blocking.zooms.largest, bsum = S.blocking[sigName];
  const step = Math.max(1, Math.floor(z.t_ms.length / 240));
  const lab = every(z.t_ms, step).map((t) => t.toFixed(1));
  const lim = Math.ceil(Math.max(...z.x.map(Math.abs), ...z.y_rect.map(Math.abs), ...z.y_ola.map(Math.abs)) * 10) / 10;
  [["No overlap", z.y_rect, 1.35], ["50% overlap", z.y_ola, 3.75]].forEach(([title, y, top]) => {
    s.addChart(pres.charts.LINE, [
        { name: "Original", labels: lab, values: every(z.x, step) },
        { name: "Reconstructed", labels: lab, values: every(y, step) }],
      Object.assign({ x: 0.6, y: top, w: 7.9, h: 2.3, chartColors: [HEX.orig, HEX.recon], lineSize: 2,
        lineDataSymbol: "none", showLegend: title === "No overlap", legendPos: "t", legendFontSize: 12,
        showTitle: true, title: title, titleFontSize: 14, titleColor: HEX.ink,
        valAxisMinVal: -lim, valAxisMaxVal: lim, catAxisLabelFrequency: Math.round(lab.length / 8),
        catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
        showCatAxisTitle: title !== "No overlap", catAxisTitle: "Time relative to the block boundary (ms) — boundary at 0.0",
        catAxisTitleFontSize: 12 }, axisText));
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.9, y: 1.35, w: 3.8, h: 1.9, rectRadius: 0.12,
    fill: { color: HEX.soft }, line: { color: HEX.soft }, objectName: "Audio card" });
  s.addText(`Same moment, ${pct(bsum.fraction)} kept`, { x: 9.1, y: 1.45, w: 3.4, h: 0.4, fontSize: 16, bold: true, color: HEX.ink, isTextBox: true, margin: 0 });
  audio(s, D.signals[sigName].blocking.audio_rect, 9.25, 1.95, 0.8, "audio_reconstructed.png", "No overlap clip");
  s.addText("No overlap", { x: 9.0, y: 2.8, w: 1.3, h: 0.3, fontSize: 12, align: "center", bold: true, color: HEX.reconInk, isTextBox: true, margin: 0 });
  audio(s, D.signals[sigName].blocking.audio_overlap, 10.75, 1.95, 0.8, "audio_reconstructed.png", "50% overlap clip");
  s.addText("50% overlap", { x: 10.5, y: 2.8, w: 1.3, h: 0.3, fontSize: 12, align: "center", bold: true, color: HEX.reconInk, isTextBox: true, margin: 0 });
  s.addTable([
    [{ text: `${sigName}, ${pct(bsum.fraction)} kept`, options: { bold: true, color: HEX.muted } },
     { text: "No overlap", options: { bold: true, color: HEX.muted, align: "right" } },
     { text: "50% overlap", options: { bold: true, color: HEX.muted, align: "right" } }],
    ["SNR", { text: bsum.snrRect.toFixed(1) + " dB", options: { align: "right" } }, { text: bsum.snrOverlap.toFixed(1) + " dB", options: { align: "right" } }],
    ["Edge jump", { text: bsum.jumpRect.toFixed(1) + "×", options: { align: "right" } }, { text: bsum.jumpOverlap.toFixed(1) + "×", options: { align: "right" } }],
    ["Cost", { text: bsum.kbpsRect.toFixed(0) + " kbit/s", options: { align: "right" } }, { text: bsum.kbpsOverlap.toFixed(0) + " kbit/s", options: { align: "right" } }]],
    { x: 8.9, y: 3.45, w: 3.8, colW: [1.4, 1.2, 1.2], fontSize: 13, color: HEX.ink, fill: { color: HEX.soft },
      border: { type: "none" }, margin: 0.06, objectName: "Measured numbers" });
  s.addText(`Zoom: the ${sigName} boundary with the largest error jump (t = ${z.center_s.toFixed(2)} s). ` +
    "Edge jump = error step at block edges ÷ usual sample-to-sample error change (≈1: no step). Clips start 1 s before it." +
    (bsum.small ? " The measured improvement is small." : ""),
    { x: 0.6, y: 6.1, w: 7.9, h: 0.65, fontSize: 12, color: HEX.muted, isTextBox: true, margin: 0, valign: "top" });
  sourceBadge(s);
  s.addNotes(NOTES[4]);
}

// ---------------------------------------------------------------- slide 6 conclusion
{
  pres.addSection({ title: "Conclusion" });
  const s = pres.addSlide({ masterName: "TITLE_ONLY", sectionTitle: "Conclusion" });
  s.addText("What the measurements support", { placeholder: "title" });
  const items = [["1", S.conclusions[0], false], ["2", S.conclusions[1], false], ["!", S.card3, true]];
  items.forEach(([n, txt, lim], i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.4, w: 3.85, h: 4.3, rectRadius: 0.12,
      fill: { color: lim ? "FFFFFF" : HEX.soft }, line: lim ? { color: HEX.ink, width: 2, dashType: "dash" } : { color: HEX.soft },
      objectName: `Card ${n}` });
    s.addText(n, { x: x + 0.3, y: 1.55, w: 1, h: 0.9, fontSize: 48, bold: true, color: HEX.ink, isTextBox: true, margin: 0 });
    s.addText(txt, { x: x + 0.3, y: 2.5, w: 3.3, h: 3.05, fontSize: txt.length > 220 ? 14 : 17, color: HEX.ink, valign: "top", isTextBox: true, margin: 0 });
  });
  s.addText("Thank you — questions?", { x: 0.6, y: 6.0, w: 7, h: 0.6, fontSize: 28, bold: true, color: HEX.ink, isTextBox: true, margin: 0 });
  sourceBadge(s);
  s.addNotes(NOTES[5]);
}

// ---------------------------------------------------------------- speaker notes file
{
  const titles = ["Hook", "Method", "Live experiment", "Results", "Block boundaries", "Conclusion"];
  const time = ["0:40", "0:50", "1:40", "0:40", "0:45", "0:25"];
  let md = "# Speaker notes — Project 13 (about 5 minutes)\n\n" +
    "Generated by `presentation/tools/build_pptx.js` from the notes in `presentation/index.html` " +
    `and the data of run \`${D.run_id}\` (${S.sourceLabel}).\n\n` +
    "Main format: open `presentation/index.html` in Chrome/Safari → press F for full screen, N for these notes, " +
    "→ / Space / clicker for the next step. Backup: `slides.pptx` (editable, audio embedded, no animation) " +
    "and `slides_backup.pdf` (static, no audio).\n\n";
  md += `**Hook answer (do not show before voting):** ${S.hookAnswer}\n\n`;
  NOTES.forEach((n, i) => {
    md += `## ${i + 1}. ${titles[i]} — ${time[i]}\n\n` + n.split("\n").map((l) => "- " + l).join("\n") + "\n\n";
  });
  fs.writeFileSync(path.join(ROOT, "presentation/speaker_notes.md"), md);
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  // drop folder entries from the ZIP (some cloud services fail to open them)
  try { require("child_process").execFileSync("zip", ["-dq", OUT, "*/"]); } catch (e) { /* none present */ }
  console.log("wrote", path.relative(ROOT, OUT), "from", path.relative(ROOT, DATA_DIR), "run", D.run_id);
})();
