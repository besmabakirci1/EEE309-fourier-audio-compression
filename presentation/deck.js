/* Slide controller. Keys: → / Space / PageDown next, ← / PageUp back,
 * N notes, F full screen, Home/End. Open with ?print for the PDF layout. */
(function () {
  "use strict";
  var TAG = (new URLSearchParams(location.search).get("data")) || window.SHOWCASE_TAG || "demo";
  var BASE = "../showcase/data/" + TAG + "/";
  var PRINT = new URLSearchParams(location.search).has("print");
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  var D, S, cur = 0, step = 0, drawn = {};
  var player = new Audio(), playingBtn = null;
  var $ = function (id) { return document.getElementById(id); };
  var BLOCK_SIG = "speech";
  window.__deck = { player: player };

  function fit() {
    if (PRINT) return;
    var s = Math.min(window.innerWidth / 1600, window.innerHeight / 900);
    var st = $("stage");
    st.style.transform = "translate(-50%, -50%) scale(" + s + ")";
    st.style.transformOrigin = "center center";
  }

  function resolve(key) {
    var p = key.split("."), sig;
    if (p[0] === "hook") return { src: D.hook[p[1]], start: 0 };
    if (p[0] === "blocking") {
      sig = D.signals[BLOCK_SIG];
      return { src: p[1] === "rect" ? sig.blocking.audio_rect : sig.blocking.audio_overlap,
               start: Math.max(0, sig.blocking.zooms.largest.center_s - 1.0) };
    }
    sig = D.signals[p[0]];
    if (p[1] === "original") return { src: sig.original_audio, start: 0 };
    return { src: sig.stops[p.slice(1).join(".")].audio, start: 0 };
  }

  function stopAudio() {
    player.pause();
    if (playingBtn) playingBtn.classList.remove("playing");
    playingBtn = null;
  }

  function bindAudio() {
    document.querySelectorAll(".audio-btn").forEach(function (btn) {
      var r = resolve(btn.getAttribute("data-src"));
      btn.title = r.src;
      btn.onclick = function () {
        if (playingBtn === btn) { stopAudio(); return; }
        stopAudio();
        player.src = BASE + r.src;
        player.addEventListener("loadedmetadata", function once() {
          player.removeEventListener("loadedmetadata", once);
          player.currentTime = r.start;
          player.play();
        });
        player.load();
        playingBtn = btn; btn.classList.add("playing");
      };
    });
    player.addEventListener("ended", stopAudio);
  }

  // ---- slide-specific drawing -------------------------------------------------
  function drawMethod() {
    var sig = D.signals.speech, b = sig.method_block.block, key = "0.1";
    Plots.waveform("m1", D, "speech", "orig", { fontSize: 22 });
    // stage 2: spectrum with every coefficient drawn as "kept" (nothing removed yet)
    var all = "1";
    Plots.spectrum("m2", D, "speech", all, b, { fontSize: 22, markerSize: 7 }).then(function () {
      Plotly.restyle("m2", { name: "All coefficients (513 of 1024 drawn; the rest are mirror images)",
        "marker.color": Plots.C.orig, "error_y.color": Plots.C.orig }, [2]);
      Plotly.restyle("m2", { showlegend: false }, [0, 1]);
    });
    Plots.spectrum("m3", D, "speech", key, b, { fontSize: 22, markerSize: 9 });
    Plots.waveform("m4", D, "speech", "both", { fontSize: 22 });
    ["m1", "m2", "m3", "m4"].forEach(function (id) {
      Plotly.relayout(id, { "xaxis.range": id === "m2" || id === "m3" ? [0, 4000] : [0, 1023] });
    });
  }

  function drawResults() {
    Plots.snr("r-snr", D, "0.1", { fontSize: 22 });
    ["speech", "music"].forEach(function (n) {
      var o = D.signals[n].stops["0.1"];
      $("r-" + n + "-snr").textContent = "SNR " + Story.fmtSnr(o) + " · kept " +
        (o.actual_fraction * 100).toFixed(1) + "%";
    });
    $("r-caption").textContent = "1024-sample blocks, no overlap. Circles: the 10% examples on the right. " +
      "100% kept is lossless and not drawn.";
  }

  function drawBlocking() {
    Plots.blocking("b-plot", D, BLOCK_SIG, "largest", { fontSize: 22 });
    var b = S.blocking[BLOCK_SIG];
    $("b-measure").innerHTML =
      "<table><tr><th>" + BLOCK_SIG + ", " + Story.pct(b.fraction) + " kept</th><th>No overlap</th><th>50% overlap</th></tr>" +
      "<tr><td>SNR</td><td>" + b.snrRect.toFixed(1) + " dB</td><td>" + b.snrOverlap.toFixed(1) + " dB</td></tr>" +
      "<tr><td>Edge jump</td><td>" + b.jumpRect.toFixed(1) + "×</td><td>" + b.jumpOverlap.toFixed(1) + "×</td></tr>" +
      "<tr><td>Cost</td><td>" + b.kbpsRect.toFixed(0) + " kbit/s</td><td>" + b.kbpsOverlap.toFixed(0) + " kbit/s</td></tr></table>" +
      (b.small ? "<p><b>The measured improvement is small.</b></p>" : "");
    $("b-caption").textContent = "Zoom: the " + BLOCK_SIG + " boundary with the largest error jump (t = " +
      D.signals[BLOCK_SIG].blocking.zooms.largest.center_s.toFixed(2) + " s). Edge jump = error step at block edges ÷ " +
      "usual sample-to-sample error change (≈1: no step).";
  }

  var drawers = { s2: drawMethod, s4: drawResults, s5: drawBlocking };
  function ensureDrawn(slide) {
    if (drawers[slide.id] && !drawn[slide.id]) { drawn[slide.id] = true; drawers[slide.id](); }
  }

  // ---- steps -------------------------------------------------------------------
  function applyStep() {
    var sl = slides[cur];
    if (sl.id === "s1") {
      var show = step >= 1, ans = D.hook.answer, other = ans === "A" ? "B" : "A";
      $("hook-" + ans).classList.toggle("is-recon", show);
      $("hook-" + other).classList.toggle("is-orig", show);
      $("hook-" + ans).querySelector(".reveal-label").textContent = show ? "10% of the coefficients" : "";
      $("hook-" + other).querySelector(".reveal-label").textContent = show ? "Original" : "";
      $("hook-answer").classList.toggle("show", show);
    }
    if (sl.id === "s2") {
      sl.querySelectorAll(".mpanel").forEach(function (p) {
        p.classList.toggle("on", +p.getAttribute("data-stage") === step + 1);
      });
      sl.querySelectorAll(".steps li").forEach(function (li) {
        li.classList.toggle("on", +li.getAttribute("data-step") <= step + 1);
      });
      setTimeout(function () { ["m1", "m2", "m3", "m4"].forEach(function (id) { Plotly.Plots.resize(id); }); }, 50);
    }
  }

  function show(i, s) {
    stopAudio();
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach(function (sl, k) { sl.classList.toggle("active", k === cur); });
    var max = +slides[cur].getAttribute("data-steps");
    step = s === "last" ? max : 0;
    ensureDrawn(slides[cur]);
    applyStep();
    history.replaceState(null, "", "#" + (cur + 1));
    $("progress").style.width = ((cur + 1) / slides.length * 100) + "%";
    $("notes-panel").textContent = "Slide " + (cur + 1) + " notes:\n" +
      slides[cur].querySelector(".notes").textContent.trim().replace(/\n\s+/g, "\n");
  }

  function next() {
    var max = +slides[cur].getAttribute("data-steps");
    if (step < max) { step++; applyStep(); } else if (cur < slides.length - 1) show(cur + 1);
  }
  function prev() {
    if (step > 0) { step--; applyStep(); } else if (cur > 0) show(cur - 1, "last");
  }

  function init() {
    D = window.SHOWCASE_DATA; S = Story.build(D);
    document.querySelectorAll(".source-badge").forEach(function (b) {
      b.textContent = S.sourceLabel; b.classList.toggle("synthetic", D.synthetic);
    });
    $("hook-answer").textContent = "Answer: " + S.hookAnswer;
    $("c1").textContent = S.conclusions[0];
    $("c2").textContent = S.conclusions[1];
    $("c3").textContent = "Limitation: " + S.limitation;
    bindAudio();
    if (PRINT) {
      document.body.classList.add("print");
      slides.forEach(function (sl) { sl.classList.add("active"); ensureDrawn(sl); });
      // print shows every method stage at once
      document.querySelectorAll(".mpanel").forEach(function (p) { p.classList.add("on"); });
      // PDF cannot play sound: print the WAV file under each button instead
      document.querySelectorAll(".audio-btn").forEach(function (btn) {
        var f = document.createElement("div");
        f.className = "file-name";
        f.textContent = "showcase/data/" + TAG + "/" + resolve(btn.getAttribute("data-src")).src;
        btn.insertAdjacentElement("afterend", f);
      });
      setTimeout(function () {
        ["m1", "m2", "m3", "m4"].forEach(function (id) {
          Plotly.relayout(id, { showlegend: false, "yaxis.title.text": id === "m2" || id === "m3" ? "dB" : "x[n]",
                                "font.size": 18 });
        });
        ["m1", "m2", "m3", "m4", "r-snr", "b-plot"].forEach(function (id) { Plotly.Plots.resize(id); });
        window.__deckReady = true;
      }, 800);
      return;
    }
    fit();
    window.addEventListener("resize", fit);
    document.addEventListener("keydown", function (e) {
      var k = e.key;
      if (k === "ArrowRight" || k === " " || k === "PageDown" || k === "Enter") { e.preventDefault(); next(); }
      else if (k === "ArrowLeft" || k === "PageUp" || k === "Backspace") { e.preventDefault(); prev(); }
      else if (k === "Home") show(0);
      else if (k === "End") show(slides.length - 1);
      else if (k === "n" || k === "N") $("notes-panel").hidden = !$("notes-panel").hidden;
      else if (k === "f" || k === "F") {
        if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen();
      }
    });
    var start = parseInt((location.hash || "#1").slice(1), 10) - 1;
    show(isNaN(start) ? 0 : start);
    window.__deck.ready = true;
    window.__deck.next = next; window.__deck.prev = prev;
    window.__deck.state = function () { return { slide: cur + 1, step: step }; };
  }

  function loadData() {
    var s = document.createElement("script");
    s.src = BASE + "data.js";
    s.onload = init;
    s.onerror = function () {
      if (TAG !== "demo") {   // 'real' data is git-ignored on other computers
        TAG = "demo"; BASE = "../showcase/data/demo/"; loadData(); return;
      }
      document.body.innerHTML = "<p style='font:24px sans-serif;padding:40px'>No demo data found. Run: python run.py showcase</p>";
    };
    document.head.appendChild(s);
  }
  loadData();
})();
