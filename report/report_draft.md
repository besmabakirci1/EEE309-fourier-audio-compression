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

We ran a small blind listening test to find the fraction of coefficients at which a difference becomes audible. We collected 12 answer forms (P01–P12). Each form has 16 trials, 8 for speech and 8 for music, which gives 192 answers with none missing.

The test used the first 5 s of our speech and music recordings. Of the 16 clips, 12 were coded: for each recording, versions with 2, 5, 10, 20, 30 and 50 % of the coefficients kept (DFT, blocks of 1024 samples, no overlap). The other 4 were catch clips, two hidden copies of the original per recording. They show how often a listener reports a difference when there is none (the false-alarm rate).

The clips had random code names and a different random order on each form, and were played on an offline web page. In each trial the clip was compared with the original recording (the reference). The listener then answered whether the clip sounded different (yes or no), how sure they were (1 to 5), and could add a comment. Listeners were told that some clips may be identical to the reference. The answer key was kept in a separate file that was not part of the test page.

Nine of the 12 listeners took the test quickly in one group session, with forms saved 78 to 103 s apart, so they may not have played every clip in full. Without these nine, the speech threshold stays at 30 % and the music threshold changes from 5 % to 10 %. We did not control the headphones, the room or the playback volume.

We define the threshold as the largest fraction at which at least half of the answers say "different".

## 4 Experiments and Results

### 4.1 Experiment 1 — SNR against the fraction of coefficients kept

Purpose: to compare how speech and music degrade as fewer coefficients are kept.

Figure 1 (REAL_snr_vs_fraction_speech_vs_music.png) shows the SNR of both recordings for block coding without overlap.

| Kept per block | Speech SNR (dB) | Music SNR (dB) | Difference (dB) |
|---|---|---|---|
| 1 % | 7.5 | 5.1 | 2.4 |
| 2 % | 11.3 | 7.9 | 3.4 |
| 5 % | 17.2 | 13.7 | 3.5 |
| 10 % | 21.5 | 18.4 | 3.0 |
| 20 % | 27.7 | 22.6 | 5.0 |
| 25 % | 30.3 | 24.2 | 6.1 |
| 30 % | 32.3 | 25.7 | 6.7 |
| 50 % | 36.6 | 30.9 | 5.6 |
| 75 % | 40.4 | 38.6 | 1.9 |

For both signals the SNR rises as more coefficients are kept, and speech is higher than music at every tested fraction below 100 %. The gap is largest at 30 % (6.7 dB). A likely explanation is that in each block the energy of our speech recording is concentrated in fewer strong frequency components, while the music spreads it over more components, so more of it is lost when the small ones are discarded. This result applies to our two recordings and not to all speech and music. With 100 % of the coefficients kept, the SNR is about 311 dB for both, which is only numerical rounding error and confirms that the chain reconstructs the input.

### 4.2 Experiment 2 — Listening test

Purpose: to find the fraction at which listeners start to hear a difference.

Table 2 — Answers "different" from all 12 listeners. The SNR is measured on the 5 s clips used in the test, so it differs slightly from Section 4.1, which uses the whole recordings.

| Kept per block | Speech: SNR (dB) | Speech: heard a difference | Music: SNR (dB) | Music: heard a difference |
|---|---|---|---|---|
| 2 % | 11.0 | 12 of 12 (100.0 %) | 7.8 | 12 of 12 (100.0 %) |
| 5 % | 16.3 | 12 of 12 (100.0 %) | 13.2 | 11 of 12 (91.7 %) |
| 10 % | 20.4 | 12 of 12 (100.0 %) | 16.5 | 4 of 12 (33.3 %) |
| 20 % | 26.8 | 10 of 12 (83.3 %) | 19.7 | 2 of 12 (16.7 %) |
| 30 % | 32.1 | 6 of 12 (50.0 %) | 22.3 | 1 of 12 (8.3 %) |
| 50 % | 36.8 | 2 of 12 (16.7 %) | 27.8 | 1 of 12 (8.3 %) |
| All coded clips | – | 54 of 72 (75.0 %) | – | 31 of 72 (43.1 %) |
| Hidden original (false alarms) | – | 3 of 24 (12.5 %) | – | 2 of 24 (8.3 %) |

Over both signals, a difference was reported in 85 of 144 coded trials (59.0 %) and in 5 of 48 catch trials (10.4 %). Counting "yes" for a coded clip and "no" for a catch clip as correct, 128 of 192 answers were correct (66.7 %). This is not a score for the listeners: "no" for a coded clip can simply mean that the distortion was not audible.

Table 3 — Thresholds and false-alarm rates (12 listeners).

| | Speech | Music |
|---|---|---|
| Threshold | 30 % (0.30) | 5 % (0.05) |
| False-alarm rate | 12.5 % (3 of 24) | 8.3 % (2 of 24) |

For speech, all listeners reported a difference up to 10 %, and the number then falls to 10 of 12 at 20 %. The threshold of 30 % is only just reached, with exactly 6 of 12. For music, detection falls quickly between 5 % (11 of 12) and 10 % (4 of 12).

In this test the SNR did not predict which signal sounded worse. At every fraction the speech clip had the higher SNR, but from 5 % upwards its distortion was reported more often than that of the music. At 30 %, for example, 6 of 12 listeners reported a difference in speech at 32.1 dB, but only 1 of 12 in music at 22.3 dB. A possible reason is that clicks at block edges stand out in the pauses of speech and are partly hidden by continuous music. The music clip was also about 8 dB quieter than the speech clip, which may have made its distortion harder to hear. We did not test these explanations separately.

The mean confidence was 4.91 of 5, so it says little about which clips were harder to judge. Comments were written in 15 of the 192 trials, all by P01 and P05. P01 described the coded speech as "metallic, robotic" at 2 % and "choppy" at 10 %, and P05 described the music at 2 % as "watery, warbling". The comments are not proof of audible distortion: P05 also wrote "clicks" for a hidden original.

These thresholds are an indication for our two recordings and this small group, and not a general result. As methodological background we used two ITU-R recommendations on listening tests, BS.1116-3 [4] and BS.1284-2 [5]. Our test is much simpler and does not claim to comply with either.

### 4.3 Experiment 3 — Blocking artefacts and overlapping windows

Purpose: to show blocking at block edges and how 50 % overlap reduces it.

Figure 2 (REAL_speech_blocking_before_after.png) shows one block edge of the speech recording with 5 % of the coefficients kept. Without overlap the reconstructed waveform jumps suddenly at the edge and the error there exceeds 0.1 in amplitude. With 50 % overlap and sqrt-Hann windows the jump disappears and the reconstruction follows the original closely. The music recording is shown in REAL_music_blocking_before_after.png.

| Signal (5 % kept) | Framing | SNR (dB) | Edge jump ratio | Coding cost (kbit/s) |
|---|---|---|---|---|
| Speech | no overlap | 17.2 | 14.46 | 50.5 |
| Speech | 50 % overlap | 18.9 | 1.01 | 100.9 |
| Music | no overlap | 13.7 | 8.88 | 46.3 |
| Music | 50 % overlap | 15.3 | 1.02 | 92.0 |

In the listening check the speech at 5 % without overlap was very clear, while a crackling noise could be heard in the compressed music. With 50 % overlap the crackling in the music was reduced and it sounded better, while the speech sounded about the same with and without overlap.

At the same fraction, overlap raises the SNR by about 1.5 to 1.7 dB and brings the edge jump ratio close to 1, but it roughly doubles the bit rate. At a similar bit rate, coding without overlap and keeping 10 % gives a higher SNR than overlap with 5 %: 21.5 dB against 18.9 dB for speech (about 100 kbit/s), and 18.4 dB against 15.3 dB for music (about 92 kbit/s). In terms of SNR, the extra kbit/s are therefore not worth it at low and medium bit rates (Figure 3, REAL_snr_vs_bitrate_overlap_cost.png). For speech, overlap only gives a higher SNR above roughly 500 to 600 kbit/s. SNR does not measure how annoying clicks at block edges sound, so overlap may still be preferred for listening.

### 4.4 Experiment 4 — Storage cost

Purpose: to relate the kept fraction to the real number of bits.

Coding without overlap, compared with 16-bit mono PCM:

| Kept per block | Speech (bits) | Speech ratio | Music (bits) | Music ratio |
|---|---|---|---|---|
| PCM (original) | 10 829 824 | 1 | 11 714 560 | 1 |
| 2 % | 281 462 | 38.5 : 1 | 305 834 | 38.3 : 1 |
| 5 % | 711 606 | 15.2 : 1 | 768 560 | 15.2 : 1 |
| 10 % | 1 414 200 | 7.7 : 1 | 1 529 144 | 7.7 : 1 |
| 20 % | 2 853 570 | 3.8 : 1 | 3 087 422 | 3.8 : 1 |
| 50 % | 7 103 330 | 1.5 : 1 | 7 683 662 | 1.5 : 1 |

The compression ratio is much smaller than the fraction of coefficients suggests (keeping 10 % gives about 7.7 : 1, not 10 : 1), because the position of every kept coefficient must also be stored and the values use 16 bits for each real and imaginary part. When all coefficients are kept, the coded data is larger than the PCM original. The exported WAV files all have the same size for a given recording, because they are saved as ordinary 16-bit PCM for listening. These bit counts assume no quantisation loss in the values, as noted in Section 3.2.

### 4.5 Experiment 5 (optional) — DFT versus DCT
[REAL_OPTIONAL_dft_vs_dct.png.]

## 5 Discussion
[Interpret: why speech and music differ, where SNR and listening disagree, cost
of indices, limitations (no quantisation, no psychoacoustic model, small listener
group), how MP3 differs — check any AI explanation against reliable sources.]

## 6 What This Project Taught Us
[One paragraph per member, in their own words.]

## 7 Division of Work
Table 4 — Division of work. [Fill in honestly; every member in several rows.]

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
| Claude (Anthropic), chat | Drafted the text of Sections 4.1, 4.3 and 4.4 from our results | [Team: describe how you checked the numbers against the CSV files] |
| Claude (Anthropic), via Claude Code | Built the offline web page for the listening test, ran the scoring script and drafted Sections 3.5 and 4.2 from the answer forms | Claude recounted all 192 answers against the answer key and recalculated the SNR of the test clips; [Team: add the checks done by a team member] |
| ChatGPT (OpenAI) | Combined the 12 answer forms, calculated the updated statistics and prepared the listening test results report | Claude recounted the totals from the 12 forms and they agreed; [Team: add the checks done by a team member] |
| [ ] | [e.g. explanation of MP3] | [compared with reference [ ]] |

## 9 Conclusion
[Main results with numbers; one or two next steps.]

## References
[1] A. V. Oppenheim, A. S. Willsky and S. H. Nawab, *Signals and Systems*, 2nd ed. Prentice Hall, 1997.
[2] [Reference for overlap-add / windowing, e.g. a DSP textbook.]
[3] [Reference for MP3 / transform coding, with URL and access date if online.]
[4] ITU-R, "Methods for the subjective assessment of small impairments in audio systems," Recommendation ITU-R BS.1116-3, Feb. 2015. Available: https://www.itu.int/rec/R-REC-BS.1116-3-201502-I/en
[5] ITU-R, "General methods for the subjective assessment of sound quality," Recommendation ITU-R BS.1284-2, Jan. 2019. Available: https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1284-2-201901-I!!PDF-E.pdf

## Appendix A — Code
[1–2 pages: `compress()` from src/codec.py. Full code in the ZIP; run instructions in README.md.]
