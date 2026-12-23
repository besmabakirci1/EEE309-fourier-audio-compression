/* Sentences for the slides and the demo, built ONLY from measured numbers in
 * the exported experiment data. Works in the browser (window.Story) and in
 * Node (require) so the HTML deck and the PowerPoint file say the same thing.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.Story = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  function pct(p) {
    var v = p * 100;
    return (v >= 10 || v === Math.round(v) ? v.toFixed(0) : v.toFixed(1)) + "%";
  }

  function fmtSnr(stop) {
    if (stop.snr_db === null) return "∞ dB (exact reconstruction)";
    if (stop.requested_fraction === 1) return "≈" + stop.snr_db.toFixed(0) + " dB (lossless)";
    return stop.snr_db.toFixed(1) + " dB";
  }

  function blockingSummary(sig) {
    var m = sig.blocking.metrics, a = m.rect, b = m.sqrthann50;
    var dSnr = b.snr_db - a.snr_db;
    var costX = b.coding_kbit_per_s / a.coding_kbit_per_s;
    var small = Math.abs(dSnr) < 1 && b.edge_jump_ratio > 0.8 * a.edge_jump_ratio;
    return {
      fraction: sig.blocking.fraction,
      snrRect: a.snr_db, snrOverlap: b.snr_db, dSnr: dSnr,
      jumpRect: a.edge_jump_ratio, jumpOverlap: b.edge_jump_ratio,
      kbpsRect: a.coding_kbit_per_s, kbpsOverlap: b.coding_kbit_per_s, costX: costX,
      small: small,
      text:
        "At " + pct(sig.blocking.fraction) + " kept per block: SNR " + a.snr_db.toFixed(1) +
        " → " + b.snr_db.toFixed(1) + " dB (" + (dSnr >= 0 ? "+" : "") + dSnr.toFixed(1) +
        " dB); error jump at block edges " + a.edge_jump_ratio.toFixed(1) + "× → " +
        b.edge_jump_ratio.toFixed(1) + "× the usual sample-to-sample change. Cost: " +
        a.coding_kbit_per_s.toFixed(0) + " → " + b.coding_kbit_per_s.toFixed(0) + " kbit/s (" +
        costX.toFixed(1) + "×, twice as many blocks)." +
        (small ? " The measured improvement is small here." : "")
    };
  }

  function listeningText(L) {
    function frac(a) { return a[0] + " of " + a[1]; }
    return "Listening test (" + L.listeners + " listeners): at least half heard a difference up to " +
      pct(L.speech.threshold_fraction) + " kept for speech but only up to " +
      pct(L.music.threshold_fraction) + " for music, although speech had the higher SNR. " +
      "False alarms on hidden originals: " + frac(L.speech.false_alarms) + " (speech), " +
      frac(L.music.false_alarms) + " (music). Small test, our two recordings only.";
  }

  function build(data) {
    var s = data.signals.speech, m = data.signals.music;
    var key = "0.1", ss = s.stops[key], ms = m.stops[key];
    var synthetic = data.synthetic;
    var source = synthetic ? "synthetic demo signals (not our recordings)" : "our phone recordings";
    var better = ss.snr_db >= ms.snr_db ? "speech" : "music";
    var worse = better === "speech" ? "music" : "speech";
    var bs = blockingSummary(s), bm = blockingSummary(m);
    var hookSig = data.signals[data.hook.signal];
    return {
      sourceLabel: synthetic ? "SYNTHETIC demo signals — not our recordings" : "Our phone recordings",
      hookAnswer: "Sound " + data.hook.answer + " kept only 10% of the coefficients (" +
        data.hook.signal + ", SNR " + fmtSnr(hookSig.stops[key]) + "). The other one is the original.",
      conclusions: [
        "At 10% of coefficients kept, " + better + " reached " +
          (better === "speech" ? ss : ms).snr_db.toFixed(1) + " dB SNR and " + worse + " " +
          (better === "speech" ? ms : ss).snr_db.toFixed(1) + " dB: with the same budget, " +
          better + " lost less of its energy.",
        "50% overlapping windows reduced the error jump at block edges from " +
          bs.jumpRect.toFixed(1) + "× to " + bs.jumpOverlap.toFixed(1) + "× (speech) and " +
          bm.jumpRect.toFixed(1) + "× to " + bm.jumpOverlap.toFixed(1) +
          "× (music), but at the same fraction per block they cost about " +
          bs.costX.toFixed(1) + "× the bits."
      ],
      limitation: "No listening test has been run yet, so these numbers say how much energy " +
        "was lost, not when people start to hear it." +
        (synthetic ? " All numbers come from " + source + "." : ""),
      card3: data.listening ? listeningText(data.listening) :
        "Limitation: No listening test has been run yet, so these numbers say how much energy " +
        "was lost, not when people start to hear it." +
        (synthetic ? " All numbers come from " + source + "." : ""),
      resultsCaption: "SNR of the reconstruction against the fraction of DFT coefficients kept " +
        "(1024-sample blocks, no overlap). Source: " + source + ".",
      blocking: { speech: bs, music: bm },
      pct: pct, fmtSnr: fmtSnr
    };
  }

  return { build: build, pct: pct, fmtSnr: fmtSnr, blockingSummary: blockingSummary };
});
