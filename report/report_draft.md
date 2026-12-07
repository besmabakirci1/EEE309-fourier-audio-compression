<!--
DRAFT. Structure follows Signals_and_Systems_Project_Report_Template.pdf (pp. 1-11).
Final report: copy into the Word template, Calibri 11, A4, 10-15 pages,
equations with the Word equation editor, save as P13_<TeamName>_Report.pdf.
Everything in [square brackets] is still to be filled in by the team.
NO number in Sections 4-5 may come from the SYNTHETIC demo: use only
results/*/real/ produced from our own phone recordings and real listeners.
-->

# Compressing Sound by Throwing Away Fourier Coefficients

OSTIM Technical University · Faculty of Engineering
Department of Electrical and Electronics Engineering & Department of Computer Engineering
Signals and Systems — Term Project · **Project 13 of the Term Project Proposals**

| Team member | Student ID | Department | E-mail |
|---|---|---|---|
| [Name Surname] | [ID] | [EEE/CompEng] | [e-mail] |
| [Name Surname] | [ID] | [EEE/CompEng] | [e-mail] |
| [Name Surname] | [ID] | [EEE/CompEng] | [e-mail] |
| [Name Surname] | [ID] | [EEE/CompEng] | [e-mail] |
| [Name Surname] | [ID] | [EEE/CompEng] | [e-mail] |
| [Name Surname] | [ID] | [EEE/CompEng] | [e-mail] |

Instructor: [as on the template cover page] · Submission date: [DD Month YYYY]

## Declaration of Originality and Use of AI Tools

[Copy the declaration text from the template, page 2, and let every member sign.]

## Abstract

[150–200 words, written last: problem, method, one or two key numbers from the
REAL recordings and the listening test, and what it means.]

## 1 Introduction

Audio files are large: one minute of CD-quality stereo sound needs about 10 MB.
Formats such as MP3 store far less by describing each short piece of sound in
the frequency domain and keeping only what matters most. This project tests the
simplest version of that idea. We cut a recording into blocks of 1024 samples,
compute the discrete Fourier transform (DFT) of each block, keep only the
largest coefficients, and rebuild the sound from them. We then ask two
questions: how much distortion does this cause, measured as a signal-to-noise
ratio, and at what point do people start to hear it?

The objectives of this project were:

1. to build a block DFT coder and decoder that keeps the K largest coefficients per block;
2. to measure SNR against the fraction of coefficients kept for our own speech and music recordings;
3. to find, with a small blind listening test, the fraction at which the difference becomes audible;
4. to show the blocking artefacts at block edges and reduce them with 50 % overlapping windows, counting the extra data this costs;
5. (optional) to compare the DFT with the discrete cosine transform (DCT).

## 2 Background

### 2.1 The DFT of a block

For a block x[n], n = 0,…,N−1 with N = 1024, the DFT is

X[k] = Σ_{n=0}^{N−1} x[n] e^{−j2πkn/N},  k = 0,…,N−1, with bin frequency f_k = k f_s / N.

For real x[n], X[N−k] = X*[k]. X[0] (DC) and X[N/2] (Nyquist) are real. Only
the N/2+1 = 513 values X[0..512] need to be computed (`numpy.fft.rfft`) [1].

### 2.2 Parseval's relation and the error

Σ|x[n]|² = (1/N) Σ|X[k]|². If a set D of coefficients is set to zero, the
time-domain error e = x − y has energy E_e = (1/N) Σ_{k∈D}|X[k]|². Keeping the
largest |X[k]| therefore minimises the error energy for a given number of kept
coefficients. We use this relation to check our code (Section 3.4).

### 2.3 Signal-to-noise ratio

SNR = 10 log10( Σ x[n]² / Σ (x[n] − y[n])² ) dB, computed over the whole recording.

### 2.4 Blocking and overlapping windows

Errors in neighbouring blocks are independent, so the reconstruction can jump
at block edges ("blocking"). With 50 % overlap (hop N/2) and an analysis window
w_a and synthesis window w_s whose product w_a·w_s = w_Hann satisfies
Σ_m w_Hann[n − mN/2] = 1, overlap-add reconstructs the signal exactly when
nothing is discarded, and the synthesis window fades the coding error at block
edges. [Cite a reference for COLA/overlap-add, e.g. the textbook or [2].]

### 2.5 DCT (optional)

[Orthonormal DCT-II definition; real coefficients; why it suffers less from
the implicit periodic extension of the DFT.]

## 3 Method and Experimental Setup

### 3.1 Coding chain

[Block diagram: WAV → mono → blocks of 1024 → (window) → DFT → keep largest K →
inverse DFT → (window) → overlap-add → WAV.]

* **Definition of K.** K is the number of DFT coefficients kept per block, out of
  N = 1024. A conjugate pair counts 2, DC and Nyquist count 1. The fraction kept
  is K/N. Because pairs cost 2, the actual kept count can be one below the
  requested K; we report the actual fraction.
* The last, incomplete block is zero-padded; the output is cut back to the input length.
* Overlap: 50 % overlap with sqrt-Hann analysis and synthesis windows; the
  output is divided by the summed window product (overlap-add normalisation).

### 3.2 Counting the storage cost

Per block: a 10-bit count. Per kept position: a 10-bit index (513 positions),
plus 16 bits for the real part and 16 bits for the imaginary part (DC and
Nyquist: real part only). With 50 % overlap there are about twice as many
blocks, so the same fraction per block costs about twice as many bits;
overlapping and non-overlapping coding are therefore compared at equal kbit/s.
The exported WAV files are always 16-bit PCM for listening, so their file size
does not show the compression; the coding cost is reported separately.
[Note the limitation: values are not quantised in the reconstruction.]

### 3.3 Phone recordings

Table 1 — Recording setup. [Fill in.]

| Item | Value |
|---|---|
| Phone model | [ ] |
| Recording app and format | [e.g. Voice Memos, M4A, converted with afconvert] |
| Sampling rate after conversion | [ ] |
| Speech recording | [who/what text, length, room] |
| Music recording | [source, genre, length, distance] |
| Software | Python [version], NumPy, SciPy, Matplotlib (see requirements.txt) |

### 3.4 Verification of the code

Automated tests (`python -m pytest`) check that keeping all coefficients
returns the input to numerical precision, that the error energy equals the
energy of the discarded coefficients (Parseval), that conjugate pairs are kept
together so the output is real, that silent input and incomplete last blocks
are handled, and that overlap-add with the chosen windows is exact.
[State the number of passing tests at submission time.]

### 3.5 Listening test

[Number of listeners, headphones, room, clips (2, 5, 10, 20, 30, 50 % kept +
hidden reference), randomised codes, answer key kept separate, threshold
definition.]

## 4 Experiments and Results

### 4.1 Experiment 1 — SNR against the fraction of coefficients kept
Purpose: to compare how speech and music degrade as fewer coefficients are kept.
[Figure: results/figures/real/REAL_snr_vs_fraction_speech_vs_music.png; table from
results/metrics/real/snr_measurements.csv. One-sentence result.]

### 4.2 Experiment 2 — Listening test
Purpose: to find the fraction at which listeners start to hear a difference.
[Table from results/metrics/listening_test/listening_scores.csv, false-alarm rate, threshold.]

### 4.3 Experiment 3 — Blocking artefacts and overlapping windows
Purpose: to show blocking at block edges and how 50 % overlap reduces it.
[Figure: REAL_speech_blocking_before_after.png; table from blocking_comparison.csv;
SNR vs kbit/s figure for the data cost.]

### 4.4 Experiment 4 — Storage cost
Purpose: to relate the kept fraction to the real number of bits.
[Table from wav_files_vs_coding_cost.csv: coding bits vs PCM bits vs WAV file size.]

### 4.5 Experiment 5 (optional) — DFT versus DCT
[REAL_OPTIONAL_dft_vs_dct.png.]

## 5 Discussion
[Interpret: why speech and music differ, where SNR and listening disagree, cost
of indices, limitations (no quantisation, no psychoacoustic model, small listener
group), how MP3 differs — check any AI explanation against reliable sources.]

## 6 What This Project Taught Us
[One paragraph per member, in their own words.]

## 7 Division of Work
Table — Division of work. [Fill in honestly; every member in several rows.]

| Task | Main contributors |
|---|---|
| Theory (Section 2) | [Names] |
| Coding/decoding chain | [Names] |
| Tests | [Names] |
| Phone recordings | [Names] |
| Listening test | [Names] |
| Analysis and figures | [Names] |
| Report writing | [Names] |

## 8 Use of AI Tools

| Tool | What we used it for | How we checked the result |
|---|---|---|
| Claude (Anthropic), via Claude Code | Set up the repository; drafted the Python code, tests, README, INSTRUCTIONS and this report skeleton | [Team: describe how you reviewed the code, re-ran the tests, checked Parseval and SNR by hand] |
| [ ] | [e.g. explanation of MP3] | [compared with reference [ ]] |

## 9 Conclusion
[Main results with numbers; one or two next steps.]

## References
[1] A. V. Oppenheim, A. S. Willsky and S. H. Nawab, *Signals and Systems*, 2nd ed. Prentice Hall, 1997.
[2] [Reference for overlap-add / windowing, e.g. a DSP textbook.]
[3] [Reference for MP3 / transform coding, with URL and access date if online.]

## Appendix A — Code
[1–2 pages: `compress()` from src/codec.py. Full code in the ZIP; run instructions in README.md.]
