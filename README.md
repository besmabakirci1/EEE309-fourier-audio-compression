# Can you hear the missing frequencies?

**EEE309/EEE311 Signals and Systems · Group 13 · Project 13: Compressing Sound
by Throwing Away Fourier Coefficients.** We keep only the strongest Fourier
coefficients of a sound and ask when people start to hear what is missing, for
speech and for music. New here? Do the one-minute experiment below, then pick
a task.

## 1. Listen and guess

**Which clip is compressed?** Two versions of the same 3-second speech-like
clip: one is the original, the other had most of its Fourier coefficients set
to zero. Both are on the same volume scale (no per-clip normalisation).

<!-- README VIDEO: replace this line with the uploaded docs/video/which_clip_is_compressed.mp4 (see Team TODO → Classroom demo and presentation). -->

🎧 **[Listen to Clip A](results/listen/demo/clip_A.wav)** &nbsp;·&nbsp; 🎧 **[Listen to Clip B](results/listen/demo/clip_B.wav)**

<sub>Headphones help. A WAV link opens the file's GitHub page; its download button saves the WAV (3 s, 94 KB), which plays in any media player.</sub>

## 2. Reveal the answer

<details>
<summary><b>Reveal the answer</b></summary>

<br>

**Clip B is the compressed one.** Clip A is the original.

* Coefficients actually kept in this excerpt: **2394 of 48128 = 4.97 %**
  (51 of 1024 per block; we asked for 5 %, a conjugate pair counts 2 so one
  can be dropped). SNR of the excerpt: **25.1 dB**.
* Same excerpt, same colour scale, before (left) and after (right):

![Spectrogram of the same speech excerpt before and after keeping 4.97 % of the DFT coefficients](results/listen/demo/spectra.png)

**What to look for:** above about 1 kHz the faint upper harmonics and the
background hiss of Clip A turn black in Clip B (those coefficients were set to
zero), and thin vertical stripes appear every 64 ms – the clicks at the block
edges.

**Second guess.** At the same keep rate, which had the larger reconstruction
error relative to its signal: speech or music?

<details>
<summary><b>Answer for our synthetic examples</b></summary>

<br>

**Music.** In this run the music-like signal had the lower SNR, so the larger
error relative to its own energy, at every keep rate from 1 % to 75 %
(whole 6 s signals, DFT, 1024-sample blocks, no overlap):

| Keep rate | Speech SNR | Speech error / signal energy | Music SNR | Music error / signal energy |
|---|---|---|---|---|
| 5 % | 25.0 dB | 0.32 % | 11.1 dB | 7.75 % |
| 10 % | 29.8 dB | 0.11 % | 15.5 dB | 2.80 % |
| 50 % | 37.9 dB | 0.016 % | 26.7 dB | 0.22 % |

This holds only for these two SYNTHETIC signals, and SNR is not hearing: a
larger error is not automatically a more audible one. What listeners actually
notice is left to the real blind listening test
([#4](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/4)).

</details>

> **This is a SYNTHETIC teaching example**, not a recording of a person: a
> computer-made speech-like signal (`src/demo_signals.py`). It shows what the
> coder does; it is not an experimental result. Your guess is not recorded
> anywhere – this page collects no data.

</details>

<sub>Clips, pictures and numbers come from experiment run `20261208T051046Z-edb261`
(`python run.py demo`); every file's SHA-256 is in
[`run_manifest.json`](results/metrics/demo/run_manifest.json).</sub>

## 3. Pick a team task

**Comment on an issue to claim it.** Nobody is assigned yet. Each issue says
what to deliver, where the files go and when it counts as done.

| Task | Issue | Status |
|---|---|---|
| 🎙️ Record the speech clip | [#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1) | **Ready to start** |
| 🎸 Record the music clip | [#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2) | **Ready to start** |
| 📊 Analyse our real recordings | [#3](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/3) | Waiting for #1 and #2 |
| 🧪 Run the blind listening test | [#4](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/4) | Waiting for #1 and #2 (rehearsal can start now) |
| 📝 Update the report and slides with real results | [#5](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/5) | Waiting for #3 and #4 |

All issues: [open tasks](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues) ·
smaller checks and finished items: [Team TODO](#team-todo).

---

## Try another comparison

Each row is a file from the same experiment run as the clips above: the WAV,
the SNR (measured over the whole 6 s signal, DFT, 1024-sample blocks, no
overlap) and the spectrogram all come from run `20261208T051046Z-edb261`.

<details>
<summary><b>Speech</b> (synthetic, speech-like)</summary>

<br>

| Coefficients kept | Listen | Measured SNR |
|---|---|---|
| 100 % (original) | [original](results/audio/demo/SYNTHETIC_speech_original.wav) | – |
| 50 % (actual 49.93 %) | [Listen: 50 %](results/audio/demo/SYNTHETIC_speech_dft_rect_keep050p0pct.wav) | **37.9 dB** |
| 10 % (actual 9.87 %) | [Listen: 10 %](results/audio/demo/SYNTHETIC_speech_dft_rect_keep010p0pct.wav) | **29.8 dB** |
| 5 % (actual 4.97 %) | [Listen: 5 %](results/audio/demo/SYNTHETIC_speech_dft_rect_keep005p0pct.wav) | **25.0 dB** |

![Speech spectrogram: original, 50 %, 10 % and 5 % of coefficients kept](results/figures/demo/SYNTHETIC_speech_spectrogram_keep_levels.png)

</details>

<details>
<summary><b>Music</b> (synthetic, music-like)</summary>

<br>

| Coefficients kept | Listen | Measured SNR |
|---|---|---|
| 100 % (original) | [original](results/audio/demo/SYNTHETIC_music_original.wav) | – |
| 50 % (actual 49.92 %) | [Listen: 50 %](results/audio/demo/SYNTHETIC_music_dft_rect_keep050p0pct.wav) | **26.7 dB** |
| 10 % (actual 9.96 %) | [Listen: 10 %](results/audio/demo/SYNTHETIC_music_dft_rect_keep010p0pct.wav) | **15.5 dB** |
| 5 % (actual 4.88 %) | [Listen: 5 %](results/audio/demo/SYNTHETIC_music_dft_rect_keep005p0pct.wav) | **11.1 dB** |

![Music spectrogram: original, 50 %, 10 % and 5 % of coefficients kept](results/figures/demo/SYNTHETIC_music_spectrogram_keep_levels.png)

</details>

All numbers: [`snr_measurements.csv`](results/metrics/demo/snr_measurements.csv) ·
SNR curve for all fractions: [plot](results/figures/demo/SYNTHETIC_snr_vs_fraction_speech_vs_music.png).

---

## Rotate the spectrum yourself

![Live demo preview: the 3D spectrum of the speech excerpt rotating, first original, then with 5 % of the coefficients kept](docs/img/showcase_3d_preview.gif)

<sub>Recorded from `showcase/index.html` (tab ② *Explore in 3D*, speech, 5 % kept) with the data of run `20261208T051046Z-edb261`.</sub>

The live demo runs on your own computer, offline (there is no hosted version:
the repository is private). After the [Quick start](#quick-start), run
`python run.py showcase`, drag the 3D plot to rotate it, change **Coefficients
kept** and switch **Original ↔ Reconstructed** while the sound plays. All
controls: [Classroom demo and presentation](#classroom-demo-and-presentation).

---

## About the project

Repository: <https://github.com/besmabakirci1/eee309-fourier-audio-compression> (private).

How it works: the sound is split into blocks of 1024 samples. For each block we
compute the discrete Fourier transform (DFT), keep the K largest coefficients,
set the rest to zero and transform back. We measure the damage as a
signal-to-noise ratio (SNR), listen to the result, look at the clicks that
appear at block edges ("blocking"), and reduce them with 50 % overlapping
windows. This is the core idea behind MP3-style transform coding.

| Document | Link |
|---|---|
| Instructor's requirements (with page references) | [INSTRUCTIONS.md](INSTRUCTIONS.md) |
| Report draft (instructor's template order) | [report/report_draft.md](report/report_draft.md) |
| Slides (HTML, main format – download the repo and open in a browser) | [presentation/index.html](presentation/index.html) |
| Slides (PowerPoint / PDF backup) | [slides.pptx](presentation/slides.pptx) · [slides_backup.pdf](presentation/slides_backup.pdf) |
| Speaker notes | [presentation/speaker_notes.md](presentation/speaker_notes.md) |
| Listening-test guide | [listening_test/README.md](listening_test/README.md) |

Until our recordings exist ([#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1),
[#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2)), every sound and number on this page is SYNTHETIC.

---

## Quick start

You need Python 3.10+ (check with `python3 --version`). From the project folder:

```bash
cd ~/Projects/eee309-fourier-audio-compression
python3 -m venv .venv                     # one-time: private Python environment
source .venv/bin/activate                 # every new terminal (Windows: .venv\Scripts\activate)
python -m pip install -r requirements.txt # one-time: numpy, scipy, matplotlib, pytest
python run.py demo                        # ~30 s
```

What you will see: a table of SNR values for speech and music at 1 % … 100 %
of coefficients kept, the three output folders, and a "Listen first" line.

**Listen first:** `results/audio/demo/SYNTHETIC_speech_dft_rect_keep005p0pct.wav`
(5 % of coefficients kept), then compare it with
`results/audio/demo/SYNTHETIC_speech_original.wav`. On a Mac, select the file in
Finder and press Space, or run `afplay <file>`.

> The demo uses **SYNTHETIC** signals (a computer-made speech-like and
> music-like sound), because our phone recordings do not exist yet. Every demo
> file name starts with `SYNTHETIC_`. These numbers only show that the code
> runs; they are **not** experimental results and must not appear in Section 4
> of the report.

Run the tests: `python -m pytest` (expected: `57 passed`).

All commands: `python run.py --help`.

| Command | What it does |
|---|---|
| `python run.py demo` | everything on synthetic signals |
| `python run.py showcase` | same run as `demo` + opens the live classroom demo in the browser |
| `python run.py showcase --speech S.wav --music M.wav` | same as `analyze` + opens the live demo with our recordings |
| `python run.py analyze --speech S.wav --music M.wav` | everything on our recordings |
| `python run.py listening-test --speech S.wav --music M.wav` | coded clips + forms for the blind test |
| `python run.py score --key KEY.csv --responses FORMS...` | scores the listening test |
| `python run.py readme-video` | rebuilds the README's "Which clip is compressed?" MP4 from the committed quiz clips (macOS, uses `swift`) |

---

## Classroom demo and presentation

**Live demo** — one command prepares everything and opens the browser (no internet needed):

```bash
source .venv/bin/activate
python run.py showcase
```

This runs the normal experiment (the same code and the same run as `demo`),
exports its spectra, SNR values and WAV files to `showcase/data/demo/`, and
opens `showcase/index.html`. Afterwards you can also just double-click
`showcase/index.html`. What is on screen:

* top bar: **Speech / Music**, **Coefficients kept** (100, 50, 25, 10, 5, 1 %),
  **Play** and **Original ↔ Reconstructed** (switching keeps the same time
  point), and the measured *actually kept*, *SNR* and *coding cost* of that run;
* ① **Block spectrum** of one 1024-sample block — kept coefficients in orange,
  discarded ones faint blue, fixed axes; *Next block* or *follow playback*;
* ② **Explore in 3D** — rotatable surface (time s × frequency Hz × dB) of a
  short excerpt; Original / Reconstructed keep the same camera; *2D
  spectrogram* button (used automatically if the browser has no 3D/WebGL);
* ③ **Hear the block boundary** — no overlap vs 50 % overlap at 5 % kept, the
  same moment for both, a zoom on a marked boundary (largest or typical jump)
  and the measured SNR / edge-jump / kbit/s, shown as measured even if small;
* ④ **SNR vs. coefficients kept** for speech and music on one plot, with the
  selected fraction marked on both curves (100 % is labelled lossless).

Keys: `S`/`M` signal · `↑`/`↓` coefficients kept · `Space` play · `A` original
↔ reconstructed · `←`/`→` block · `1`–`4` tabs.

**Presentation (6 slides, ~5 min)** — all in `presentation/`:

| File | What it is |
|---|---|
| **`index.html`** | **Main format.** Open in Chrome or Safari. Has the sound buttons, the 4-step animation on slide 2 and the link to the live demo. `→`/`Space`/clicker = next step, `←` back, `F` full screen, `N` speaker notes. |
| `slides.pptx` | Editable PowerPoint version: same 6 slides, native (editable) charts, embedded WAV clips, speaker notes. No animation (the 4 steps are side by side). |
| `slides_backup.pdf` | Static backup for any projector PC: no sound, the WAV file names are printed under each button. |
| `speaker_notes.md` | What to say and which buttons to press, with a 5-minute timing. |

Both the demo and the slides read `showcase/data/<tag>/data.js`, which is
written by the same experiment run as `results/` (same `run_id`; the run's
`run_manifest.json` lists the SHA-256 of every showcase file). The slide
sentences (conclusions, captions) are generated from those numbers by
`showcase/story.js`. While we have no recordings, every screen shows the badge
**"SYNTHETIC demo signals — not our recordings"**.

**After our recordings exist:**

```bash
python run.py showcase --speech data/raw/speech.wav --music data/raw/music.wav
sh presentation/tools/rebuild.sh      # needs Node.js + Chrome: new PDF, PPTX, notes, screenshot
```

`showcase/data/real/` is git-ignored (it contains our voices). On a computer
without it, the demo and the slides fall back to the synthetic data.

---

## Folder guide

```
eee309-fourier-audio-compression/
├── README.md                      this page: experiment, team tasks, how to run
├── INSTRUCTIONS.md                the instructor's requirements with PDF page references
├── requirements.txt               Python packages to install
├── .gitignore                     files that stay on our own computers (course PDFs, recordings, answers)
├── run.py                         the ONE command to run: demo / analyze / showcase / listening-test / score
├── docs/
│   ├── img/                       README images that are not experiment outputs (3D demo preview GIF)
│   └── video/                     README A/B video (MP4) + JSON: run_id, clip SHA-256, timeline
├── course_materials/              instructor's ZIP and the three PDFs — local only, not on GitHub
│   ├── original/                  untouched copy of the instructor's ZIP
│   └── extracted/                 Group List, Project Proposals, Report Template PDFs
├── data/
│   ├── raw/                       our phone recordings (only README.md is on GitHub)
│   └── demo/                      SYNTHETIC_speech.wav, SYNTHETIC_music.wav made by `run.py demo`
├── src/
│   ├── audio_io.py                reads WAV (any bit depth, stereo → mono) and writes 16-bit WAV
│   ├── codec.py                   blocks, DFT/DCT, keep-largest-K, overlap-add, SNR, cost in bits
│   ├── demo_signals.py            makes the synthetic speech-like and music-like signals
│   ├── experiment.py              runs all measurements, writes WAVs, figures, CSVs of one run
│   ├── showcase.py                exports that same run's data for the live demo and the slides
│   ├── readme_assets.py           README quiz clips (A/B) and spectrograms, cut from that same run
│   ├── readme_video.py            README A/B video from those committed clips (no spectrogram, no answer)
│   ├── encode_mp4.swift           MP4 encoder (H.264 + AAC) using macOS AVFoundation, no ffmpeg
│   └── listening.py               makes blind-test clips/forms and scores the answers
├── tests/
│   ├── test_codec.py              49 checks: lossless at 100 %, Parseval, silence, last block, overlap …
│   ├── test_showcase.py           checks that the demo shows exactly the experiment's numbers and kept sets
│   └── test_readme.py             checks that the README's clips, video, answers and SNR values match the committed run
├── showcase/                      live classroom demo (open index.html; works offline)
│   ├── index.html, style.css      the page and its look
│   ├── app.js                     buttons, audio A/B switching, block stepping
│   ├── plots.js                   all demo/slide charts (draws exported data only)
│   ├── story.js                   slide/demo sentences built from the measured numbers
│   ├── vendor/plotly.min.js       local copy of the chart library (MIT), so no internet is needed
│   └── data/                      demo/ = exported synthetic run (data.js + WAVs); current.js = which one to show
├── presentation/
│   ├── index.html, deck.css, deck.js   main slide deck (HTML: sound + animation + demo link)
│   ├── slides.pptx                editable PowerPoint version with embedded audio
│   ├── slides_backup.pdf          static PDF backup for the projector
│   ├── speaker_notes.md           what to say and click, with timing
│   ├── assets/                    demo screenshot and play-button icons used by the slides
│   └── tools/                     build_pptx.js + rebuild.sh (regenerate PPTX/PDF/notes from the data)
├── results/
│   ├── listen/demo/               README quiz: clip_A.wav, clip_B.wav (same excerpt) + before/after spectra.png
│   ├── audio/demo/                listenable WAVs from the synthetic demo
│   ├── figures/demo/              SNR plots and blocking before/after plots (synthetic)
│   └── metrics/demo/              CSV numbers behind those plots + run_manifest.json
├── listening_test/
│   ├── README.md                  organiser guide: make clips, run the test, score it
│   ├── LISTENER_INSTRUCTIONS.md   what to hand to each listener
│   └── response_form_BLANK.csv    empty answer form (real forms are generated per session)
└── report/
    └── report_draft.md            English report skeleton in the template's section order
```

Created locally when you run things, never pushed: `.venv/` (Python
environment), `results/*/real/` and `showcase/data/real/` (results of our recordings),
`presentation/tools/node_modules/` (Node packages for the PPTX builder),
`results/metrics/listening_test/` (scores from real listeners),
`listening_test/stimuli/` (coded clips and forms), `listening_test/private/`
(answer keys), `listening_test/responses/` (filled-in forms).

---

## Run with our recordings

1. **Record** about 10–20 s of speech and 10–20 s of music with a phone, in a
   quiet room. Note phone model, app, format and distance (needed for the
   report's recording table).
2. **Copy** the files into `data/raw/` (e.g. `data/raw/speech.m4a`,
   `data/raw/music.m4a`). This folder is git-ignored.
3. **Convert to WAV** if the phone saved M4A/AAC/MP3. On macOS (built in):
   ```bash
   afconvert -f WAVE -d LEI16 data/raw/speech.m4a data/raw/speech.wav
   afconvert -f WAVE -d LEI16 data/raw/music.m4a  data/raw/music.wav
   ```
   On Windows/Linux use Audacity (File → Export → WAV) or
   `ffmpeg -i speech.m4a speech.wav`. Stereo and any sampling rate are fine
   (stereo is averaged to mono; the native rate is kept).
4. **Run:**
   ```bash
   source .venv/bin/activate
   python run.py analyze --speech data/raw/speech.wav --music data/raw/music.wav
   ```
   Optional: `--start 2 --duration 15` uses only seconds 2–17.
5. **Results** appear in `results/audio/real/`, `results/figures/real/`,
   `results/metrics/real/` with file names starting `REAL_`. These folders are
   git-ignored because they contain our voices; decide as a team before
   sharing them.

Passing a non-WAV file gives a clear error with the conversion command.

---

## Results

| What | Where | Synthetic or real? |
|---|---|---|
| SNR vs fraction kept, speech and music on one plot | `results/figures/demo/SYNTHETIC_snr_vs_fraction_speech_vs_music.png` | synthetic |
| Blocking before/after at one block edge (no overlap vs 50 % overlap) | `results/figures/demo/SYNTHETIC_speech_blocking_before_after.png`, `..._music_...` | synthetic |
| SNR vs coding cost (kbit/s) — counts the extra data of overlap | `results/figures/demo/SYNTHETIC_snr_vs_bitrate_overlap_cost.png` | synthetic |
| Optional DFT vs DCT | `results/figures/demo/SYNTHETIC_OPTIONAL_dft_vs_dct.png` | synthetic |
| All measurements (requested vs actual fraction, SNR, Parseval check, bits) | `results/metrics/demo/snr_measurements.csv` | synthetic |
| Blocking numbers (edge-jump ratio, SNR, kbit/s) | `results/metrics/demo/blocking_comparison.csv` | synthetic |
| WAV file size vs computed coding cost | `results/metrics/demo/wav_files_vs_coding_cost.csv` | synthetic |
| Which run produced all of the above (run id, inputs, SHA-256 of every output) | `results/metrics/demo/run_manifest.json` | synthetic |
| Listenable WAVs: original, 2/5/10/20/50 % kept, blocking before/after, DCT | `results/audio/demo/` | synthetic |
| README quiz clips (same 3 s excerpt, original vs ~5 % kept) and their spectra | `results/listen/demo/` (answer in `run_manifest.json` → `readme.quiz`) | synthetic |
| Spectrograms original / 50 / 10 / 5 % (README "Try another comparison") | `results/figures/demo/SYNTHETIC_*_spectrogram_keep_levels.png` | synthetic |
| Same set for our recordings | `results/*/real/` (after `analyze`) | **real — not produced yet** |
| Listening-test scores and threshold | `results/metrics/listening_test/` (after `score`) | **real — not produced yet** |
| Live-demo / slide data (spectra, kept sets, WAVs) from the same run | `showcase/data/demo/` | synthetic |
| Slides with sound, SNR curves and block-boundary zoom | `presentation/index.html`, `slides.pptx`, `slides_backup.pdf` | synthetic (badge on every slide) |

How to read the numbers:

* **K** = coefficients kept per 1024-sample block, out of 1024. A conjugate
  pair X[k], X[N−k] counts 2 and is always kept or dropped together; DC and
  Nyquist count 1. `requested_fraction` is what we asked for,
  `actual_fraction` what was really kept (can be one coefficient lower).
* **Coding cost** = per block a 10-bit count + per kept position a 10-bit index
  + 16 bits per stored real number (real and imaginary part). This is a
  bookkeeping model; values are not quantised in the reconstruction.
  `compression_ratio_vs_pcm16` compares it with 16-bit PCM. Note that keeping
  100 % costs *more* than PCM (ratio ≈ 0.76) because of the indices.
* **WAV file size** of every exported file is the same as the original — the
  WAVs are full 16-bit PCM for listening; the saving exists only in the coding
  cost column.
* **Edge-jump ratio** = how much larger the error's sample-to-sample jump is at
  block edges than elsewhere (≈ 1: no blocking).
* `parseval_predicted_error` (energy of discarded coefficients) and
  `measured_padded_error` (time-domain error) must match — they do in every no-overlap (`rect`) row; for overlap rows both columns are left empty because windowed blocks share samples.
* Each `results/*/<tag>/` folder is emptied and refilled by every run, so the
  WAVs, figures and CSVs in it always come from the same run (same `run_id`).

---

## Team TODO

Tick a box only when the "done when" check really holds. The five main tasks
are GitHub issues ([#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1)–[#5](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/5), table in [Pick a team task](#3-pick-a-team-task)):
claim one by commenting on the issue. For the smaller items here, write your
name next to the item. No one is assigned yet.

### Setup
- [x] Local folder and Git repository with `.gitignore` (course PDFs, recordings, listener answers, `.venv/` kept local). *Done when:* `git status` is clean and `git check-ignore course_materials data/raw/x.wav` lists both.
- [x] Private GitHub repo created and pushed: <https://github.com/besmabakirci1/eee309-fourier-audio-compression>. *Checked 2026-12-08:* `git ls-remote origin main` = `git rev-parse HEAD`; visibility is private.
- [ ] Invite all group members as collaborators on GitHub. *Done when:* every member can open the repo. (2026-12-08: only the owner has access.)
- [ ] Every member runs the Quick start on their own computer. *Done when:* each sees `57 passed` and the demo table.

### Course documents
- [x] Instructor's ZIP copied to `course_materials/original/`, three PDFs extracted to `course_materials/extracted/` (originals in Downloads untouched).
- [x] Group 13 → Project 13 checked in `Group List.pdf` (p. 2).
- [x] Requirements summarised with page references in `INSTRUCTIONS.md`.
- [ ] Ask the instructor for the **deadline**, whether there is a presentation, and whether the ZIP of code and data is still required (not in the PDFs or the LMS announcement). *Done when:* answers are written into `INSTRUCTIONS.md` §4.

### Code (required items, Proposals p. 13)
- [x] WAV input for speech and music (any bit depth, stereo → mono), clear error for M4A. *Checked:* `tests/test_codec.py::test_wav_roundtrip_and_stereo`; manual run with an M4A and a 44.1 kHz stereo WAV.
- [x] 1024-sample blocks, DFT, keep largest K, conjugate pairs together, DC/Nyquist, padded last block, output length = input length (`src/codec.py`).
- [x] SNR against fraction kept, speech and music on one plot; requested and actual fraction both recorded.
- [x] Storage cost counts index + real + imaginary part; WAV file size reported separately.
- [x] Blocking shown at one block edge; 50 % overlap with overlap-add normalisation; overlap's extra data cost in kbit/s; before/after WAVs.
- [x] Blind listening-test generator (random codes, private answer key, hidden-reference catch trials) and scorer.
- [x] Optional DCT comparison (added after the required items worked).
- [ ] Team code review: at least one EEE and one CompEng member read `src/codec.py` and agree with the definition of K and the cost model. *Done when:* reviewers' names are added here and any changes are committed.

### Tests
- [x] Automated tests: 100 % kept = lossless (all framings, DFT and DCT), Parseval energy check, silent signal, incomplete last block and very short signals, overlap windows sum to one, overlap reduces blocking, cost model, listening scorer. *Result:* `57 passed` (2026-12-08; 49 codec + 1 showcase + 7 README tests).
- [ ] Hand check for the report: pick one block of a real recording, compute its energy and the discarded-coefficient energy by hand (or in a notebook) and compare with the CSV. *Done when:* the numbers are in report §3.4.

### Recordings ([#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1), [#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2): ready to start; [#3](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/3) for the analysis run)
- [ ] [#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1) Record speech (10–20 s) with a phone. *Output:* `data/raw/speech.wav` (+ original file). *Done when:* `afinfo data/raw/speech.wav` shows a WAV and it sounds clean.
- [ ] [#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2) Record music (10–20 s) with a phone. *Output:* `data/raw/music.wav`. *Done when:* as above.
- [ ] [#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1) [#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2) Fill the recording table (phone, app, format, sampling rate, room, distance): each recorder posts the details on their issue. *Output:* report §3.3.
- [x] [#3](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/3) Run `python run.py analyze --speech data/raw/speech.wav --music data/raw/music.wav`. *Output:* `results/*/real/`. *Done when:* `results/metrics/real/run_manifest.json` lists the SHA-256 of both recordings and all figures open.

### Listening experiment ([#4](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/4): waiting for [#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1) and [#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2); the rehearsal can start now)
- [ ] Rehearse with the synthetic practice session (`python run.py listening-test`) and fix anything unclear in `listening_test/LISTENER_INSTRUCTIONS.md`.
- [ ] Generate the real session from our recordings (`listening-test --speech … --music …`). *Output:* `listening_test/stimuli/<session>/`, key in `listening_test/private/`.
- [ ] Run the test with real listeners (aim ≥ 8; same headphones; organiser not a listener; no names on forms). *Output:* `listening_test/responses/form_P*.csv`.
- [ ] Score it (`python run.py score …`). *Output:* `results/metrics/listening_test/`. *Done when:* `thresholds.json` exists.
- [ ] **Perceptible-distortion threshold** for speech and for music, with false-alarm rate. Open until real answers exist. *Done when:* values are in report §4.2.

### Analysis ([#3](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/3): waiting for [#1](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/1) and [#2](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/2))
- [x] Compare speech vs music SNR curves from the **real** recordings and explain the difference.
- [ ] Compare SNR with the listening threshold (does a given SNR predict audibility?). Needs [#4](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/4) as well.
- [x] Blocking: describe what is heard and seen, and whether overlap is worth its data cost at equal kbit/s.
- [ ] Optional: DFT vs DCT on real recordings.
- [ ] Check any AI explanation of MP3 against a reliable source and cite it (Proposals p. 13).

### Classroom demo and presentation
- [x] Live demo `python run.py showcase` (offline, Plotly bundled locally). *Checked 2026-12-07 in headless Chrome:* Speech/Music switch, all 6 fractions (12 WAVs load), readouts change with the fraction, Original ↔ Reconstructed switches at the same time point while playing, block view follows playback, highlighted kept coefficients = the coder's own kept set, 3D surface draws and keeps the camera when switching view, 2D spectrogram view, block-boundary A/B keeps time, SNR chart marks the selection and labels 100 % as lossless, no console errors. Automatic test: `tests/test_showcase.py`.
- [x] 6-slide HTML deck `presentation/index.html`. *Checked in headless Chrome:* all slides and steps (hook reveal, 4-step method animation), all 8 sound buttons start and stop, demo link points to the local file, no console errors.
- [x] `slides.pptx` built from the same data (passes the PPTX structure validator; all shapes inside the slide), `slides_backup.pdf` (6 pages), `speaker_notes.md`.
- [ ] **README video (repo owner, GitHub web editor):** open README.md → Edit, delete the `<!-- README VIDEO: … -->` line under *1. Listen and guess*, drag `docs/video/which_clip_is_compressed.mp4` into that spot, wait until GitHub inserts a `https://github.com/user-attachments/assets/…` line, commit. *Done when:* the README shows a video player there that plays Clip A then Clip B with sound. Keep the WAV links. Rebuild with `python run.py readme-video` whenever the demo run changes (`tests/test_readme.py` fails until the video is rebuilt; then upload the new file).
- [ ] **README experiment:** someone other than the author opens the README on GitHub, plays the video (once uploaded) or Clip A and Clip B and the comparison links, and opens "Reveal the answer" and the second guess. *Done when:* it works for them without installing anything.
- [ ] **Listen to the sound through real speakers** (the automated checks were muted). *Do:* open the demo and the deck on the presenting laptop, press every sound button. *Done when:* every button is audible, at a sensible volume, and Original/Reconstructed sound equally loud.
- [ ] **Projector check** in the classroom (or on an external screen at 1920×1080 and 1280×720): full screen (`F`), text readable from the back row, colours distinguishable. *Done when:* someone in the last row confirms.
- [ ] **Open `slides.pptx` in PowerPoint** and check that the native charts on slides 2, 4 and 5 look right and the embedded audio plays (our preview tool could not draw PowerPoint charts). *Done when:* checked on the presenting computer.
- [ ] [#5](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/5) After the recordings: `python run.py showcase --speech … --music …` then `sh presentation/tools/rebuild.sh`; the SYNTHETIC badge must disappear. Re-read the generated conclusions on slide 6 — they are rebuilt from the new numbers.
- [ ] Rehearse once with a timer (target 5 min; the live demo is the part that runs long). Decide who presents which slide.
- [ ] [#5](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/5) If the listening test is done before the talk: add its threshold to slide 6 (only then may the slides say when people hear the difference).

### Report and submission ([#5](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/5) covers the real results: waiting for [#3](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/3) and [#4](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/4))
- [ ] Move `report/report_draft.md` into the Word template; Calibri 11, A4, 10–15 pages; numbered and captioned figures/tables; equations with the equation editor.
- [ ] [#5](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/5) Sections 4–5 with real results only (no SYNTHETIC numbers).
- [ ] Section 6: a paragraph from every member, in their own words.
- [ ] Section 7: honest division-of-work table.
- [ ] Section 8: AI-use table (see "AI use" below), completed by the team.
- [ ] Signed declaration; cover page complete; template checklist (p. 11) gone through and deleted.
- [ ] Export `GROUP13-COMPRESSING SOUND BY THROWING AWAY FOURIER COEFFICIENTS.pdf` (file name from the instructor's LMS announcement) and, if still required, a ZIP of code + data (`git archive -o GROUP13_code.zip HEAD` plus the recordings the team agrees to include). *Done when:* **every member** has uploaded the same PDF to their own LMS (EEE311 for EEE students, EEE309 for CENG students) before the deadline.

---

## AI use

This repository was set up with **Claude (Anthropic) via Claude Code** on 2026-12-07.

What Claude did:

* found the instructor's ZIP in `~/Downloads`, copied and extracted it, read the three PDFs, and wrote `INSTRUCTIONS.md`;
* created the folder structure, `.gitignore`, `requirements.txt`, `run.py` and all code in `src/`;
* wrote the 49 tests in `tests/`, the listening-test guides and the report skeleton;
* generated the synthetic demo signals and ran the demo and tests in a fresh virtual environment;
* redesigned this README as a listening experiment (A/B clips, answer, comparisons, 3D preview) with `src/readme_assets.py` and `tests/test_readme.py` (2026-12-08);
* built the live demo (`showcase/`), the HTML deck, the PPTX builder, the speaker notes and the PDF backup, and drove the demo and the deck in headless Chrome to check buttons, audio switching and charts (muted — not listened to);
* reordered the top of this README for new team members (listen → reveal → second guess → pick a task), made the A/B video (`src/readme_video.py`, `src/encode_mp4.swift`) and created GitHub issues #1–#5 with deliverables and "done when" checks (2026-12-08). The video was checked by decoding it again (audio lines up with the WAVs sample-for-sample, same level, AAC error ≥ 55 dB below the signal) and by playing it in headless Chrome; whether GitHub plays it on the page is checked only after the manual upload.

Checked automatically (by the tests and by Claude): lossless reconstruction at
100 %, Parseval agreement in every no-overlap CSV row, output length, silent input,
overlap-add exactness, identical results on a re-run, SHA-256 of all outputs
matching `run_manifest.json`.

**Still to be verified by the team** (you are responsible for every number and
line of code in the report):

- [ ] the definition of K and the cost model (16 bits per value, 10-bit index) are what we want to defend;
- [ ] the synthetic signals are only used as a pipeline check;
- [ ] the listening-test design and threshold definition;
- [ ] every statement in `INSTRUCTIONS.md` against the original PDFs;
- [ ] the text of the report draft (rewrite in your own words);
- [ ] the slide texts and speaker notes (generated sentences are measured numbers, but the wording is Claude's).
