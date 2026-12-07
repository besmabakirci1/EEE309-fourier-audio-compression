/* Live demo controller. All numbers, spectra and WAV files come from the
 * experiment run exported by `python run.py showcase` (see data/<tag>/). */
(function () {
  "use strict";
  var TAG = (new URLSearchParams(location.search).get("data")) || window.SHOWCASE_TAG || "demo";
  var BASE = "data/" + TAG + "/";
  var D, S, st = { sig: "speech", stop: "0.1", ab: "reconstructed", block: 0, tab: "block",
                   mode3: null, excerpt: 0, b: "rect", zoom: "largest" };
  var $ = function (id) { return document.getElementById(id); };
  var audio = { original: new Audio(), reconstructed: new Audio(), rect: new Audio(), overlap: new Audio() };
  Object.keys(audio).forEach(function (k) { audio[k].preload = "auto"; audio[k].volume = 1.0; });
  window.__demo = { st: st, audio: audio };   // for automated checks

  function load() {
    var s = document.createElement("script");
    s.src = BASE + "data.js";
    s.onload = function () { D = window.SHOWCASE_DATA; S = Story.build(D); init(); };
    s.onerror = function () {
      if (TAG !== "demo") {   // e.g. 'real' data is git-ignored on other computers
        console.info("No data for '" + TAG + "', falling back to the synthetic demo.");
        TAG = "demo"; BASE = "data/demo/"; load(); return;
      }
      $("source-badge").textContent = "No demo data found — run: python run.py showcase";
    };
    document.head.appendChild(s);
  }

  function sig() { return D.signals[st.sig]; }
  function stopObj() { return sig().stops[st.stop]; }
  function playing(a) { return !a.paused && !a.ended; }
  function pauseAll(except) {
    Object.keys(audio).forEach(function (k) { if (audio[k] !== except) audio[k].pause(); });
  }

  function setSrc(a, rel, keepTime, resume) {
    var url = BASE + rel;
    if (a.getAttribute("src") === url) { if (resume) a.play(); return; }
    a.setAttribute("src", url);
    a.load();
    a.addEventListener("loadedmetadata", function once() {
      a.removeEventListener("loadedmetadata", once);
      if (keepTime) a.currentTime = Math.min(keepTime, Math.max(0, a.duration - 0.05));
      if (resume) a.play();
    });
  }

  function mainAudio() { return audio[st.ab]; }

  // keep both players pointing at the current signal/stop, preserving time
  function syncMainSources(resume) {
    var a = mainAudio(), t = a.currentTime || 0;
    setSrc(audio.original, sig().original_audio, t, resume && st.ab === "original");
    setSrc(audio.reconstructed, stopObj().audio, t, resume && st.ab === "reconstructed");
  }

  function pressed(groupId, attr, value) {
    document.querySelectorAll("#" + groupId + " button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute(attr) === value));
    });
  }

  function updateControls() {
    pressed("sig-buttons", "data-sig", st.sig);
    pressed("stop-buttons", "data-stop", st.stop);
    pressed("ab-buttons", "data-ab", st.ab);
    pressed("view3-buttons", "data-ab", st.ab);
    pressed("mode3-buttons", "data-mode", st.mode3);
    pressed("b-ab", "data-b", st.b);
    pressed("b-zoom", "data-z", st.zoom);
    var o = stopObj();
    $("r-kept").textContent = (o.actual_fraction * 100).toFixed(2) + "%";
    $("r-snr").textContent = o.snr_db === null ? "∞ dB" :
      (o.requested_fraction === 1 ? "≈" + o.snr_db.toFixed(0) + " dB" : o.snr_db.toFixed(1) + " dB");
    $("r-snr").title = Story.fmtSnr(o);
    $("r-cost").textContent = o.coding_kbit_per_s.toFixed(0) + " kbit/s";
    $("r-cost").title = "16-bit PCM: " + (sig().fs * 16 / 1000).toFixed(0) + " kbit/s";
    $("play").textContent = playing(mainAudio()) ? "⏸ Pause" : "▶ Play";
    $("b-play").textContent = playing(audio[st.b]) ? "⏸ Pause" : "▶ Play from just before the boundary";
    document.querySelectorAll(".tabs button").forEach(function (b) {
      b.setAttribute("aria-selected", String(b.getAttribute("data-tab") === st.tab));
    });
    ["block", "three", "boundary", "snr"].forEach(function (t) { $("tab-" + t).hidden = t !== st.tab; });
  }

  // ---- drawing -------------------------------------------------------------
  var lastDrawn = -1;
  function drawBlock() {
    var s = sig(), b = st.block, kc = Plots.keptCoefficients(s, st.stop, b);
    var t0 = b * D.block_length / s.fs, t1 = (b + 1) * D.block_length / s.fs;
    $("block-slider").max = s.n_blocks - 1;
    $("block-slider").value = b;
    $("block-title").textContent = "Block " + (b + 1) + " of " + s.n_blocks + "  ·  t = " + t0.toFixed(2) +
      "–" + t1.toFixed(2) + " s  ·  kept " + kc.coefficients + " of " + D.block_length + " coefficients";
    Plots.spectrum("p-spectrum", D, st.sig, st.stop, b, { fontSize: 17 });
    $("block-note").textContent = "One 1024-sample block (" + (1000 * D.block_length / s.fs).toFixed(0) +
      " ms at " + s.fs + " Hz). Only the 513 non-negative frequencies are drawn; each kept point " +
      "between 0 Hz and " + (s.fs / 2) + " Hz also keeps its mirror (conjugate) coefficient. Axes are fixed.";
    lastDrawn = b;
  }

  function draw3() {
    if (st.mode3 === null) st.mode3 = Plots.webglOK() ? "3d" : "2d";
    updateControls();
    Plots.surface("p-three", D, st.sig, st.stop, st.ab, st.excerpt, st.mode3, { fontSize: 15 }).then(function (g) {
      $("three-note").textContent = "Excerpt " + (g.t[0] - 0.5 * D.block_length / sig().fs).toFixed(2) + "–" +
        (g.t[g.t.length - 1] + 0.5 * D.block_length / sig().fs).toFixed(2) + " s" +
        (st.mode3 === "3d" ? " · drag to rotate; the camera stays when you switch view" : "") +
        (Plots.webglOK() ? "" : " · 3D not supported here, showing 2D");
    });
  }

  function drawBoundary() {
    Plots.blocking("p-boundary", D, st.sig, st.zoom, { fontSize: 16 });
    var b = S.blocking[st.sig], z = sig().blocking.zooms[st.zoom];
    $("boundary-note").textContent = "Block boundary at t = " + z.center_s.toFixed(3) + " s (" +
      (st.zoom === "largest" ? "the boundary with the largest error jump in this clip" :
       "a boundary with a typical error jump") + "). Measured on the whole clip — " + b.text;
  }

  function drawSnr() {
    Plots.snr("p-snr", D, st.stop, { fontSize: 18 });
    var s = D.signals.speech.stops[st.stop], m = D.signals.music.stops[st.stop];
    $("snr-note").textContent = "Selected " + Story.pct(s.requested_fraction) + ": speech " +
      Story.fmtSnr(s) + ", music " + Story.fmtSnr(m) + ". " + S.resultsCaption;
  }

  function drawTab() {
    updateControls();
    if (st.tab === "block") drawBlock();
    else if (st.tab === "three") draw3();
    else if (st.tab === "boundary") drawBoundary();
    else drawSnr();
  }

  // ---- actions -------------------------------------------------------------
  function setSig(name) {
    if (name === st.sig) return;
    var resume = playing(mainAudio());
    st.sig = name;
    st.block = Math.min(st.block, sig().n_blocks - 1);
    st.excerpt = Math.max(0, st.block - 5);
    pauseAll();
    syncMainSources(resume);
    loadBoundaryAudio();
    drawTab();
  }

  function setStop(key) {
    var resume = playing(mainAudio()), t = mainAudio().currentTime || 0;
    st.stop = key;
    setSrc(audio.reconstructed, stopObj().audio, t, resume && st.ab === "reconstructed");
    drawTab();
  }

  function setAB(which) {
    if (which === st.ab) return;
    var from = mainAudio(), resume = playing(from), t = from.currentTime || 0;
    from.pause();
    st.ab = which;
    var to = mainAudio();
    try { to.currentTime = t; } catch (e) { /* metadata not loaded yet */ }
    if (resume) to.play();
    if (st.tab === "three") draw3(); else updateControls();
  }

  function togglePlay() {
    var a = mainAudio();
    if (playing(a)) a.pause(); else { pauseAll(a); a.play(); }
  }

  function setBlock(b) {
    st.block = Math.max(0, Math.min(sig().n_blocks - 1, b));
    if (st.tab === "block") drawBlock();
  }

  function loadBoundaryAudio() {
    setSrc(audio.rect, sig().blocking.audio_rect, 0, false);
    setSrc(audio.overlap, sig().blocking.audio_overlap, 0, false);
  }

  function boundaryPlay() {
    var a = audio[st.b];
    if (playing(a)) { a.pause(); return; }
    pauseAll(a);
    a.currentTime = Math.max(0, sig().blocking.zooms[st.zoom].center_s - 1.0);
    a.play();
  }

  function setB(which) {
    if (which === st.b) return;
    var from = audio[st.b], resume = playing(from), t = from.currentTime;
    from.pause();
    st.b = which;
    audio[which].currentTime = t;
    if (resume) audio[which].play();
    updateControls();
  }

  // follow playback: move the block view with the sound
  var lastFollow = 0;
  function tick(now) {
    var a = mainAudio();
    if (D && playing(a) && $("follow").checked && st.tab === "block" && now - lastFollow > 80) {
      var b = Math.floor(a.currentTime * sig().fs / D.block_length);
      if (b !== lastDrawn && b < sig().n_blocks) { st.block = b; drawBlock(); }
      lastFollow = now;
    }
    requestAnimationFrame(tick);
  }

  function init() {
    var badge = $("source-badge");
    badge.textContent = S.sourceLabel;
    badge.classList.toggle("synthetic", D.synthetic);
    $("run-id").textContent = "data: " + TAG + " · run " + D.run_id;
    var stops = $("stop-buttons");
    D.stops.forEach(function (p) {
      var b = document.createElement("button");
      b.textContent = Story.pct(p);
      b.setAttribute("data-stop", String(p));
      b.onclick = function () { setStop(String(p)); };
      stops.appendChild(b);
    });
    document.querySelectorAll("#sig-buttons button").forEach(function (b) {
      b.onclick = function () { setSig(b.getAttribute("data-sig")); };
    });
    document.querySelectorAll("#ab-buttons button, #view3-buttons button").forEach(function (b) {
      b.onclick = function () { setAB(b.getAttribute("data-ab")); };
    });
    document.querySelectorAll("#mode3-buttons button").forEach(function (b) {
      b.onclick = function () { st.mode3 = b.getAttribute("data-mode"); draw3(); };
    });
    document.querySelectorAll(".tabs button").forEach(function (b) {
      b.onclick = function () { st.tab = b.getAttribute("data-tab"); drawTab(); };
    });
    document.querySelectorAll("#b-ab button").forEach(function (b) {
      b.onclick = function () { setB(b.getAttribute("data-b")); };
    });
    document.querySelectorAll("#b-zoom button").forEach(function (b) {
      b.onclick = function () { st.zoom = b.getAttribute("data-z"); drawBoundary(); updateControls(); };
    });
    $("play").onclick = togglePlay;
    $("b-play").onclick = boundaryPlay;
    $("prev-block").onclick = function () { $("follow").checked = false; setBlock(st.block - 1); };
    $("next-block").onclick = function () { $("follow").checked = false; setBlock(st.block + 1); };
    $("block-slider").oninput = function (e) { $("follow").checked = false; setBlock(+e.target.value); };
    Object.keys(audio).forEach(function (k) {
      ["play", "pause", "ended"].forEach(function (ev) { audio[k].addEventListener(ev, updateControls); });
    });
    audio.original.addEventListener("seeked", function () {});
    document.addEventListener("keydown", function (e) {
      if (e.target.tagName === "INPUT" && e.target.type !== "checkbox") return;
      var k = e.key, i = D.stops.map(String).indexOf(st.stop);
      if (k === " ") { e.preventDefault(); if (st.tab === "boundary") boundaryPlay(); else togglePlay(); }
      else if (k === "s" || k === "S") setSig("speech");
      else if (k === "m" || k === "M") setSig("music");
      else if (k === "a" || k === "A") {
        if (st.tab === "boundary") setB(st.b === "rect" ? "overlap" : "rect");
        else setAB(st.ab === "original" ? "reconstructed" : "original");
      }
      else if (k === "ArrowUp") { e.preventDefault(); if (i > 0) setStop(String(D.stops[i - 1])); }
      else if (k === "ArrowDown") { e.preventDefault(); if (i < D.stops.length - 1) setStop(String(D.stops[i + 1])); }
      else if (k === "ArrowRight" || k === "n" || k === "N") { $("follow").checked = false; setBlock(st.block + 1); }
      else if (k === "ArrowLeft") { $("follow").checked = false; setBlock(st.block - 1); }
      else if ("1234".indexOf(k) >= 0) { st.tab = ["block", "three", "boundary", "snr"][+k - 1]; drawTab(); }
    });
    // start on the most energetic block of speech, 10% kept, reconstructed
    st.block = sig().method_block.block;
    st.excerpt = Math.max(0, st.block - 5);
    syncMainSources(false);
    loadBoundaryAudio();
    drawTab();
    requestAnimationFrame(tick);
    window.__demo.ready = true;
  }

  load();
})();
