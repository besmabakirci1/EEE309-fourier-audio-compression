# EEE309/EEE311 Signals and Systems — Group 13

## Project 13 — Compressing Sound by Throwing Away Fourier Coefficients

**The idea in one question:** if we cut a recording into short pieces and, in
every piece, keep only the strongest Fourier coefficients, how much data can we
throw away — and when do people start to hear it?

How it works: the sound is split into blocks of 1024 samples. For each block we
compute the discrete Fourier transform (DFT), keep the K largest coefficients,
set the rest to zero and transform back. We measure the damage as a
signal-to-noise ratio (SNR), listen to the result, look at the clicks that
appear at block edges ("blocking"), and reduce them with 50 % overlapping
windows. This is the core idea behind MP3-style transform coding.

* What the instructor requires, with page references: **[INSTRUCTIONS.md](INSTRUCTIONS.md)**
* Report draft (follows the instructor's template): [report/report_draft.md](report/report_draft.md)
* GitHub: **not created yet** — no GitHub login on the setup computer (see Team TODO → Setup).
  The URL will be `https://github.com/<owner>/eee309-fourier-audio-compression` (private).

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

Run the tests: `python -m pytest` (expected: `49 passed`).

All commands: `python run.py --help`.

| Command | What it does |
|---|---|
| `python run.py demo` | everything on synthetic signals |
| `python run.py analyze --speech S.wav --music M.wav` | everything on our recordings |
| `python run.py listening-test --speech S.wav --music M.wav` | coded clips + forms for the blind test |
| `python run.py score --key KEY.csv --responses FORMS...` | scores the listening test |

---

## Folder guide

```
eee309-fourier-audio-compression/
├── README.md                      this page: overview, how to run, team task list
├── INSTRUCTIONS.md                the instructor's requirements with PDF page references
├── requirements.txt               Python packages to install
├── .gitignore                     files that stay on our own computers (course PDFs, recordings, answers)
├── run.py                         the ONE command to run: demo / analyze / listening-test / score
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
│   └── listening.py               makes blind-test clips/forms and scores the answers
├── tests/
│   └── test_codec.py              49 checks: lossless at 100 %, Parseval, silence, last block, overlap …
├── results/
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
environment), `results/*/real/` (results of our recordings),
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
| Same set for our recordings | `results/*/real/` (after `analyze`) | **real — not produced yet** |
| Listening-test scores and threshold | `results/metrics/listening_test/` (after `score`) | **real — not produced yet** |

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

Tick a box only when the "done when" check really holds. Owners: write your
name next to a task when you take it — no one is assigned yet.

### Setup
- [x] Local folder and Git repository with `.gitignore` (course PDFs, recordings, listener answers, `.venv/` kept local). *Done when:* `git status` is clean and `git check-ignore course_materials data/raw/x.wav` lists both.
- [ ] **Create the private GitHub repo and push.** Not done: on the setup Mac `gh` had no login and the SSH key is not registered with GitHub. *Do:* run `gh auth login` once, then in the project folder
  `gh repo create eee309-fourier-audio-compression --private --source=. --remote=origin --push`.
  *Output:* private repo with all commits. *Done when:* `git ls-remote origin main` shows the same hash as `git rev-parse HEAD`, and the URL is written at the top of this README.
- [ ] Invite all group members as collaborators on GitHub. *Done when:* every member can open the repo.
- [ ] Every member runs the Quick start on their own computer. *Done when:* each sees `49 passed` and the demo table.

### Course documents
- [x] Instructor's ZIP copied to `course_materials/original/`, three PDFs extracted to `course_materials/extracted/` (originals in Downloads untouched).
- [x] Group 13 → Project 13 checked in `Group List.pdf` (p. 2).
- [x] Requirements summarised with page references in `INSTRUCTIONS.md`.
- [ ] Ask the instructor for the **deadline**, whether there is a presentation, and the team name to use in `P13_TeamName_Report.pdf` (none of these are in the PDFs). *Done when:* answers are written into `INSTRUCTIONS.md` §4.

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
- [x] Automated tests: 100 % kept = lossless (all framings, DFT and DCT), Parseval energy check, silent signal, incomplete last block and very short signals, overlap windows sum to one, overlap reduces blocking, cost model, listening scorer. *Result:* `49 passed` in a fresh `.venv` (2026-12-07).
- [ ] Hand check for the report: pick one block of a real recording, compute its energy and the discarded-coefficient energy by hand (or in a notebook) and compare with the CSV. *Done when:* the numbers are in report §3.4.

### Recordings
- [ ] Record speech (10–20 s) with a phone. *Output:* `data/raw/speech.wav` (+ original file). *Done when:* `afinfo data/raw/speech.wav` shows a WAV and it sounds clean.
- [ ] Record music (10–20 s) with a phone. *Output:* `data/raw/music.wav`. *Done when:* as above.
- [ ] Fill the recording table (phone, app, format, sampling rate, room, distance). *Output:* report §3.3.
- [ ] Run `python run.py analyze --speech data/raw/speech.wav --music data/raw/music.wav`. *Output:* `results/*/real/`. *Done when:* `results/metrics/real/run_manifest.json` lists the SHA-256 of both recordings and all figures open.

### Listening experiment
- [ ] Rehearse with the synthetic practice session (`python run.py listening-test`) and fix anything unclear in `listening_test/LISTENER_INSTRUCTIONS.md`.
- [ ] Generate the real session from our recordings (`listening-test --speech … --music …`). *Output:* `listening_test/stimuli/<session>/`, key in `listening_test/private/`.
- [ ] Run the test with real listeners (aim ≥ 8; same headphones; organiser not a listener; no names on forms). *Output:* `listening_test/responses/form_P*.csv`.
- [ ] Score it (`python run.py score …`). *Output:* `results/metrics/listening_test/`. *Done when:* `thresholds.json` exists.
- [ ] **Perceptible-distortion threshold** for speech and for music, with false-alarm rate. Open until real answers exist. *Done when:* values are in report §4.2.

### Analysis
- [ ] Compare speech vs music SNR curves from the **real** recordings and explain the difference.
- [ ] Compare SNR with the listening threshold (does a given SNR predict audibility?).
- [ ] Blocking: describe what is heard and seen, and whether overlap is worth its data cost at equal kbit/s.
- [ ] Optional: DFT vs DCT on real recordings.
- [ ] Check any AI explanation of MP3 against a reliable source and cite it (Proposals p. 13).

### Report and submission
- [ ] Move `report/report_draft.md` into the Word template; Calibri 11, A4, 10–15 pages; numbered and captioned figures/tables; equations with the equation editor.
- [ ] Sections 4–5 with real results only (no SYNTHETIC numbers).
- [ ] Section 6: a paragraph from every member, in their own words.
- [ ] Section 7: honest division-of-work table.
- [ ] Section 8: AI-use table (see "AI use" below), completed by the team.
- [ ] Signed declaration; cover page complete; template checklist (p. 11) gone through and deleted.
- [ ] Export `P13_<TeamName>_Report.pdf` and a ZIP of code + data (`git archive -o P13_code.zip HEAD` plus the recordings the team agrees to include). *Done when:* both are uploaded before the deadline.

---

## AI use

This repository was set up with **Claude (Anthropic) via Claude Code** on 2026-12-07.

What Claude did:

* found the instructor's ZIP in `~/Downloads`, copied and extracted it, read the three PDFs, and wrote `INSTRUCTIONS.md`;
* created the folder structure, `.gitignore`, `requirements.txt`, `run.py` and all code in `src/`;
* wrote the 49 tests in `tests/`, the listening-test guides and the report skeleton;
* generated the synthetic demo signals and ran the demo and tests in a fresh virtual environment.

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
- [ ] the text of the report draft (rewrite in your own words).
