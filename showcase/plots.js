/* Plot helpers shared by the live demo (showcase/index.html) and the slides
 * (presentation/index.html). They only DRAW the exported experiment data;
 * no compression is computed here.
 */
(function () {
  "use strict";

  // Two colours used on every screen: original vs reconstructed.
  var C = {
    orig: "#257de0",      // original
    recon: "#f47230",     // reconstructed / kept
    origFaint: "rgba(37,125,224,0.28)",
    ink: "#1d1d1f", muted: "#5c5c5c", grid: "#e4e4e4",
    speech: "#1d1d1f",    // SNR curves are not orig/recon, so they use ink + dash
    music: "#1d1d1f"
  };
  var DB_MIN = -100, DB_MAX = 0;

  function axis(title, extra) {
    var a = { title: { text: title, standoff: 8 }, gridcolor: C.grid, zeroline: false,
              linecolor: "#9a9a9a", ticks: "outside", tickcolor: "#9a9a9a", automargin: true };
    for (var k in extra || {}) a[k] = extra[k];
    return a;
  }

  function layout(fs, extra) {
    var l = { font: { family: "Helvetica Neue, Arial, sans-serif", size: fs || 16, color: C.ink },
              paper_bgcolor: "#ffffff", plot_bgcolor: "#ffffff",
              margin: { l: 70, r: 24, t: 40, b: 60 }, showlegend: true,
              legend: { orientation: "h", x: 0, y: 1.12, font: { size: (fs || 16) - 1 } },
              hoverlabel: { font: { size: (fs || 16) - 2 } } };
    for (var k in extra || {}) l[k] = extra[k];
    return l;
  }

  var CONFIG = { displaylogo: false, responsive: true,
                 modeBarButtonsToRemove: ["lasso2d", "select2d", "toImage"] };

  function isKept(sig, stopKey, b, k) {
    return sig.rank[b][k] < sig.stops[stopKey].nkeep[b];
  }

  function keptCoefficients(sig, stopKey, b) {
    var n = sig.stops[stopKey].nkeep[b], last = sig.rank[b].length - 1;
    var coeffs = 2 * n;
    if (sig.rank[b][0] < n) coeffs -= 1;      // DC is one real coefficient
    if (sig.rank[b][last] < n) coeffs -= 1;   // Nyquist likewise
    return { positions: n, coefficients: coeffs };
  }

  // ---- single-block spectrum ------------------------------------------------
  function spectrum(div, data, sigName, stopKey, b, opts) {
    opts = opts || {};
    var sig = data.signals[sigName], df = sig.freq_step_hz, row = sig.db10[b];
    var fAll = [], dAll = [], fK = [], dK = [], stK = [], fD = [], dD = [];
    for (var k = 0; k < row.length; k++) {
      var f = k * df, d = Math.max(row[k] / 10, DB_MIN);
      fAll.push(f); dAll.push(d);
      if (isKept(sig, stopKey, b, k)) { fK.push(f); dK.push(d); stK.push(d - DB_MIN); }
      else { fD.push(f); dD.push(d); }
    }
    var traces = [
      { x: fAll, y: dAll, mode: "lines", name: "Original spectrum of this block",
        line: { color: C.origFaint, width: 1.5 }, hoverinfo: "skip" },
      { x: fD, y: dD, mode: "markers", name: "Discarded (set to zero)",
        marker: { color: C.origFaint, size: 5 },
        hovertemplate: "%{x:.0f} Hz<br>%{y:.1f} dB<br>discarded<extra></extra>" },
      { x: fK, y: dK, mode: "markers", name: "Kept → used by the reconstruction",
        marker: { color: C.recon, size: opts.markerSize || 8, line: { color: "#ffffff", width: 1 } },
        error_y: { type: "data", symmetric: false, array: fK.map(function () { return 0; }),
                   arrayminus: stK, color: C.recon, thickness: 1.2, width: 0 },
        hovertemplate: "%{x:.0f} Hz<br>%{y:.1f} dB<br>kept<extra></extra>" }
    ];
    var l = layout(opts.fontSize, {
      xaxis: axis("Frequency (Hz)", { range: [0, sig.fs / 2] }),
      yaxis: axis("Magnitude (dB re full scale)", { range: [DB_MIN, DB_MAX + 3], fixedrange: true }),
      uirevision: "spectrum"
    });
    if (opts.title) l.title = { text: opts.title, x: 0, font: { size: (opts.fontSize || 16) + 1 } };
    return Plotly.react(div, traces, l, CONFIG);
  }

  // ---- 3-D waterfall / 2-D spectrogram of a short excerpt -------------------
  function excerptGrid(data, sigName, stopKey, startBlock, nBlocks, nBands, view) {
    var sig = data.signals[sigName], df = sig.freq_step_hz;
    var nb = sig.n_blocks, b0 = Math.max(0, Math.min(startBlock, nb - nBlocks));
    var b1 = Math.min(nb, b0 + nBlocks), K = sig.db10[0].length;
    var per = Math.ceil(K / nBands), t = [], f = [], z = [];
    for (var j = 0; j < nBands; j++) f.push(Math.min(K - 1, j * per + per / 2) * df);
    for (var i = 0; i < nBands; i++) z.push([]);
    for (var b = b0; b < b1; b++) {
      t.push((b + 0.5) * data.block_length / sig.fs);
      for (var band = 0; band < nBands; band++) {
        var best = DB_MIN;
        for (var k = band * per; k < Math.min(K, (band + 1) * per); k++) {
          var d = sig.db10[b][k] / 10;
          if (view === "reconstructed" && !isKept(sig, stopKey, b, k)) continue;
          if (d > best) best = d;
        }
        z[band].push(Math.max(best, DB_MIN));
      }
    }
    return { t: t, f: f, z: z, b0: b0, b1: b1 };
  }

  function webglOK() {
    try { var c = document.createElement("canvas");
          return !!(window.WebGLRenderingContext && (c.getContext("webgl") || c.getContext("experimental-webgl"))); }
    catch (e) { return false; }
  }

  function surface(div, data, sigName, stopKey, view, startBlock, mode, opts) {
    opts = opts || {};
    var g = excerptGrid(data, sigName, stopKey, startBlock, opts.nBlocks || 40, opts.nBands || 128, view);
    var scale = view === "reconstructed"
      ? [[0, "#fff4ec"], [0.5, "#f9a36f"], [1, "#9c3d0a"]]
      : [[0, "#eef5fd"], [0.5, "#6aa8ec"], [1, "#0f4c92"]];
    var name = view === "reconstructed" ? "Reconstructed (kept coefficients only)" : "Original";
    var fs = opts.fontSize || 15;
    if (mode === "3d") {
      // keep the user's current camera when switching original <-> reconstructed
      var el = typeof div === "string" ? document.getElementById(div) : div;
      var cam = (el && el._fullLayout && el._fullLayout.scene && el._fullLayout.scene.camera)
        ? JSON.parse(JSON.stringify(el._fullLayout.scene.camera))
        : { eye: { x: 1.6, y: -1.5, z: 0.9 } };
      return Plotly.react(div, [{
        type: "surface", x: g.t, y: g.f, z: g.z, colorscale: scale, cmin: DB_MIN, cmax: DB_MAX,
        showscale: true, colorbar: { title: { text: "dB" }, len: 0.6 }, name: name,
        hovertemplate: "t %{x:.2f} s<br>%{y:.0f} Hz<br>%{z:.1f} dB<extra>" + name + "</extra>"
      }], layout(fs, {
        uirevision: "camera-keep", margin: { l: 0, r: 0, t: 30, b: 0 }, showlegend: false,
        title: { text: name, x: 0.02, font: { size: fs + 2, color: view === "reconstructed" ? "#9c3d0a" : "#0f4c92" } },
        scene: { uirevision: "camera-keep",
                 xaxis: { title: { text: "Time (s)" } },
                 yaxis: { title: { text: "Frequency (Hz)" } },
                 zaxis: { title: { text: "Amplitude (dB)" }, range: [DB_MIN, DB_MAX] },
                 camera: cam,
                 aspectratio: { x: 1.4, y: 1.4, z: 0.6 } }
      }), CONFIG).then(function () { return g; });
    }
    return Plotly.react(div, [{
      type: "heatmap", x: g.t, y: g.f, z: g.z, colorscale: scale, zmin: DB_MIN, zmax: DB_MAX,
      colorbar: { title: { text: "dB" } },
      hovertemplate: "t %{x:.2f} s<br>%{y:.0f} Hz<br>%{z:.1f} dB<extra></extra>"
    }], layout(fs, {
      uirevision: "spec2d", showlegend: false,
      title: { text: name + " — 2D spectrogram", x: 0, font: { size: fs + 2 } },
      xaxis: axis("Time (s)"), yaxis: axis("Frequency (Hz)")
    }), CONFIG).then(function () { return g; });
  }

  // ---- SNR vs coefficients kept --------------------------------------------
  function snr(div, data, stopKey, opts) {
    opts = opts || {};
    var fs = opts.fontSize || 16, traces = [], finiteMax = 0, sel = [];
    var styles = { speech: { dash: "solid", symbol: "circle" }, music: { dash: "dash", symbol: "square" } };
    ["speech", "music"].forEach(function (name) {
      data.signals[name].snr_curve.forEach(function (p) {
        if (p.requested_fraction < 1 && p.snr_db !== null) finiteMax = Math.max(finiteMax, p.snr_db);
      });
    });
    var top = Math.ceil((finiteMax + 8) / 10) * 10;
    var notes = [];
    ["speech", "music"].forEach(function (name) {
      var pts = data.signals[name].snr_curve, x = [], y = [], txt = [];
      pts.forEach(function (p) {
        if (p.requested_fraction >= 1) return;
        x.push(p.actual_fraction * 100); y.push(p.snr_db);
        txt.push("requested " + (p.requested_fraction * 100) + "%");
      });
      traces.push({ x: x, y: y, mode: "lines+markers", name: name,
        line: { color: C[name], width: 3, dash: styles[name].dash },
        marker: { color: C[name], size: 9, symbol: styles[name].symbol },
        text: txt, hovertemplate: name + "<br>kept %{x:.2f}% (%{text})<br>SNR %{y:.1f} dB<extra></extra>" });
      var st = data.signals[name].stops[stopKey];
      var lossless = st.requested_fraction >= 1;
      sel.push({ x: st.actual_fraction * 100, y: lossless ? top : st.snr_db, name: name, lossless: lossless, st: st });
      var lastIdx = x.length - 1;
      notes.push({ x: Math.log10(x[lastIdx]), y: y[lastIdx], text: "<b>" + name + "</b>", showarrow: false,
                   xanchor: "left", xshift: 10, font: { size: fs, color: C.ink } });
    });
    var lossless = sel[0].lossless;
    traces.push({ x: sel.map(function (s) { return s.x; }), y: sel.map(function (s) { return s.y; }),
      mode: "markers", name: "selected: " + Story.pct(sel[0].st.requested_fraction) + " kept",
      marker: { size: 24, color: C.recon, symbol: lossless ? "triangle-up-open" : "circle-open",
                line: { color: C.recon, width: 4 } },
      cliponaxis: false,
      text: sel.map(function (s) { return s.name + ": " + Story.fmtSnr(s.st); }),
      hovertemplate: "%{text}<extra></extra>" });
    notes.push({ x: 2, y: top, xref: "x", yref: "y", showarrow: false, xanchor: "right", yanchor: "top",
      text: (function () { var o = data.signals.speech.stops["1"];
        return o.snr_db === null ? "100% kept: SNR = ∞ (error exactly zero), off this scale"
          : "100% kept: SNR ≈ " + o.snr_db.toFixed(0) + " dB — lossless up to rounding, off this scale"; })(),
      font: { size: fs - 2, color: C.muted } });
    return Plotly.react(div, traces, layout(fs, {
      xaxis: axis("Coefficients kept per 1024-sample block (%, log scale)", { type: "log", range: [Math.log10(0.7), 2],
        tickvals: [1, 2, 5, 10, 20, 50, 100], ticktext: ["1%", "2%", "5%", "10%", "20%", "50%", "100%"] }),
      yaxis: axis("SNR (dB)", { range: [0, top] }),
      annotations: notes, uirevision: "snr", margin: { l: 70, r: 90, t: 50, b: 60 }
    }), CONFIG);
  }

  // ---- block boundary zoom ---------------------------------------------------
  function blocking(div, data, sigName, zoomKey, opts) {
    opts = opts || {};
    var fs = opts.fontSize || 15, z = data.signals[sigName].blocking.zooms[zoomKey];
    var lim = 0;
    [z.x, z.y_rect, z.y_ola].forEach(function (a) { a.forEach(function (v) { lim = Math.max(lim, Math.abs(v)); }); });
    lim = lim * 1.1 || 1;
    function pair(y, axisSuffix, show) {
      return [
        { x: z.t_ms, y: z.x, xaxis: "x" + axisSuffix, yaxis: "y" + axisSuffix, mode: "lines", name: "Original",
          line: { color: C.orig, width: 4 }, showlegend: show, legendgroup: "o" },
        { x: z.t_ms, y: y, xaxis: "x" + axisSuffix, yaxis: "y" + axisSuffix, mode: "lines", name: "Reconstructed",
          line: { color: C.recon, width: 2.5 }, showlegend: show, legendgroup: "r" }
      ];
    }
    var traces = pair(z.y_rect, "", true).concat(pair(z.y_ola, "2", false));
    var edge = { type: "line", x0: 0, x1: 0, yref: "paper", y0: 0, y1: 1, line: { color: "#444", width: 2, dash: "dot" } };
    return Plotly.react(div, traces, layout(fs, {
      grid: { rows: 2, columns: 1, pattern: "independent", roworder: "top to bottom" },
      xaxis: axis("", { matches: "x2", showticklabels: false }),
      xaxis2: axis("Time relative to the block boundary (ms)"),
      yaxis: axis("No overlap", { range: [-lim, lim] }),
      yaxis2: axis("50% overlap", { range: [-lim, lim] }),
      shapes: [edge],
      annotations: [{ x: 0, y: 1, xref: "x", yref: "paper", text: "block boundary", showarrow: false,
                      yanchor: "bottom", font: { size: fs - 1, color: "#444" } }],
      margin: { l: 80, r: 20, t: 60, b: 60 }, uirevision: "blk"
    }), CONFIG);
  }

  // ---- one block: waveform (stage 1 and 4) -----------------------------------
  function waveform(div, data, sigName, which, opts) {
    opts = opts || {};
    var mb = data.signals[sigName].method_block, n = mb.x.map(function (_, i) { return i; });
    var tr = [{ x: n, y: mb.x, mode: "lines", name: "Original block", line: { color: C.orig, width: which === "both" ? 3.5 : 2.5 } }];
    if (which === "both") tr.push({ x: n, y: mb.y, mode: "lines", name: "Reconstructed (" + Story.pct(mb.fraction) + " kept)",
                                     line: { color: C.recon, width: 2 } });
    var lim = 0; mb.x.concat(mb.y).forEach(function (v) { lim = Math.max(lim, Math.abs(v)); });
    return Plotly.react(div, tr, layout(opts.fontSize || 14, {
      xaxis: axis("Sample n (0…1023)", { range: [0, 1023] }), yaxis: axis("x[n]", { range: [-lim * 1.1, lim * 1.1] }),
      margin: { l: 60, r: 10, t: 36, b: 50 }, showlegend: which === "both"
    }), { staticPlot: true });
  }

  window.Plots = { C: C, spectrum: spectrum, surface: surface, snr: snr, blocking: blocking,
                   waveform: waveform, webglOK: webglOK, keptCoefficients: keptCoefficients,
                   isKept: isKept, DB_MIN: DB_MIN };
})();
