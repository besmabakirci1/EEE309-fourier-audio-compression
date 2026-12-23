<!--
DRAFT. Structure follows Signals_and_Systems_Project_Report_Template.pdf (pp. 1-11).
Final report: copy into the Word template, Calibri 11, A4, 10-15 pages,
equations with the Word equation editor, save as
"GROUP13-COMPRESSING SOUND BY THROWING AWAY FOURIER COEFFICIENTS.pdf"
(name from the instructor's LMS announcement; every member uploads the same PDF).
Everything in [square brackets] is still to be filled in by the team.
NO number in Sections 4-5 may come from the SYNTHETIC demo: use only
results/*/real/ produced from our own phone recordings and real listeners.
-->

OSTIM Technical University
Faculty of Engineering
Department of Electrical and Electronics Engineering & Department of Computer Engineering
Signals and Systems — Term Project

# Compressing Sound by Throwing Away Fourier Coefficients

Project 13 of the Term Project Proposals

| Team member | Student ID | Department | E-mail |
|---|---|---|---|
| Faris Fayez Alfadl Mohamedelhassan | 210202876 | EEE | [e-mail] |
| Huseyn Karimov | 240202603 | EEE | [e-mail] |
| Necip Sökmen | 230202009 | EEE | [e-mail] |
| Besma Bakırcı | 230201921 | CompEng | [e-mail] |
| Abdelrahman Ahmed Abdelhamid Ahmed Elkhamisi | 200201863 | CompEng | [e-mail] |

Instructor: Prof. Dr. Ismail Avcibas · Submission date: 23 December 2026

## Declaration of Originality and Use of AI Tools

We declare that this report and the accompanying code are our own work. All
sources we used are cited in the References. All measurements were made by us
with our own phones. Where AI tools were used, this is described in Section 8.
We have checked the statements, numbers and code in this report and take
responsibility for them.

| Team member | Signature | Date |
|---|---|---|
| Faris Fayez Alfadl Mohamedelhassan | | |
| Huseyn Karimov | | |
| Necip Sökmen | | |
| Besma Bakırcı | | |
| Abdelrahman Ahmed Abdelhamid Ahmed Elkhamisi | | |

## Abstract

Coders such as MP3 store sound as frequency coefficients and discard the least
important ones. We tested the simplest form of this idea on our own
phone recordings of speech and music. Each recording was cut
into blocks of 1024 samples, the discrete Fourier transform (DFT) of each block
was computed, only the K largest coefficients were kept and the block was
rebuilt. Keeping 10 % of the coefficients gave a signal-to-noise ratio (SNR) of
21.5 dB for speech and 18.4 dB for music at a compression of 7.7 : 1,
including the cost of storing coefficient positions. In a blind listening test with
12 listeners, the difference was still reported by at least half of them at
30 % kept for speech, but only up to 5 % for music, although speech had the
higher SNR at every fraction. SNR did not predict audibility. Overlapping windows removed the jumps at block edges but doubled the bit
rate, and at equal bit rate they gave a lower SNR than coding without overlap.
The discrete cosine transform gave 0.4–2.6 dB higher SNR than the DFT at the
same bit rate. These results hold only for our two recordings and 12 listeners.

## 1 Introduction

Audio files are large: one minute of CD-quality stereo sound needs about 10 MB.
Formats such as MP3 store far less by describing each short piece of sound in
the frequency domain and keeping only what matters most [1]. This project tests the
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

$$ X[k]=\sum_{n=0}^{N-1} x[n]\,e^{-j2\pi kn/N},\qquad k=0,\dots,N-1 $$

and coefficient k belongs to the frequency f_k = k·f_s/N, where f_s is the sampling rate.
For real x[n], X[N−k] = X*[k]. X[0] (DC) and X[N/2] (Nyquist) are real. Only
the N/2+1 = 513 values X[0..512] need to be computed (`numpy.fft.rfft`) [2].

### 2.2 Parseval's relation and the error

Parseval's relation for the DFT is

$$ \sum_{n=0}^{N-1}|x[n]|^2=\frac{1}{N}\sum_{k=0}^{N-1}|X[k]|^2 $$

If a set D of coefficients is set to zero and y is the reconstruction, the
time-domain error e = x − y therefore has the energy

$$ E_e=\sum_{n=0}^{N-1}|e[n]|^2=\frac{1}{N}\sum_{k\in D}|X[k]|^2 $$

Keeping the largest |X[k]| therefore minimises the error energy for a given number of kept
coefficients [2]. We use this relation to check our code (Section 3.4).

### 2.3 Signal-to-noise ratio

The signal-to-noise ratio is computed over the whole recording:

$$ \mathrm{SNR}=10\log_{10}\frac{\sum_n x[n]^2}{\sum_n \left(x[n]-y[n]\right)^2}\ \mathrm{dB} $$

### 2.4 Blocking and overlapping windows

Errors in neighbouring blocks are independent, so the reconstruction can jump
at block edges ("blocking"). With 50 % overlap (hop N/2) and an analysis window
w_a and synthesis window w_s whose product w_a·w_s = w_Hann satisfies

$$ \sum_{m} w_{\mathrm{Hann}}\left[n-m\frac{N}{2}\right]=1 $$

overlap-add reconstructs the signal exactly when
nothing is discarded, and the synthesis window fades the coding error at block
edges. This "constant overlap-add" (COLA) condition and the use of a
square-root window on both sides are explained in [3].

### 2.5 DCT (optional)

The orthonormal DCT-II of a block is

$$ C[k]=\alpha_k\sum_{n=0}^{N-1} x[n]\cos\left(\frac{\pi(2n+1)k}{2N}\right),\qquad k=0,\dots,N-1 $$

with α_0 = √(1/N) and α_k = √(2/N) for k ≥ 1 [4].

Its N coefficients are real, so a kept coefficient needs one value instead of
two, and Parseval's relation holds without a scaling factor: Σx[n]² = ΣC[k]².
The DFT treats a block as one period of a periodic signal; if the first and
last samples of the block differ, this periodic extension has a jump, which
spreads energy over many coefficients. The DCT corresponds to an even
(mirrored) extension that has no such jump, so the energy of a typical audio
block is concentrated in fewer coefficients [4].

## 3 Method and Experimental Setup

### 3.1 Coding chain

Figure 1 shows the coding chain.

![Figure 1 — The coding chain. The window and overlap-add steps are used only with 50 % overlap.](report/figures/coding_chain.png)

The chain is implemented in Python with NumPy (`numpy.fft.rfft`/`irfft`) and
SciPy (`scipy.fft.dct`); the function `compress()` in `src/codec.py` is listed
in Appendix A.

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
This bit count is a model, not a real file: the kept values are reconstructed
at full floating-point precision and are not actually rounded to 16 bits, and
no entropy coding is applied to the indices or values. The SNR values in
Section 4 therefore contain only the error from discarded coefficients, not a
quantisation error.

### 3.3 Phone recordings

Table 1 — Recording setup.

| Item | Speech | Music |
|---|---|---|
| Phone model | Xiaomi Redmi Note 13 | Samsung Galaxy A52s |
| Recording app | Recorder | Voice Record |
| Original format | M4A (AAC, 128 kbit/s, stereo, 48 kHz), converted to 16-bit PCM WAV | WAV, 16-bit PCM, mono |
| Sampling rate | 48 kHz | 44.1 kHz |
| Length | 14.1 s | 16.6 s |
| Room and distance | Medium room, 20 cm | Small room, 15 cm |

Both files were read with our own `read_wav()` function, which averages stereo
to mono and scales integer samples to [−1, 1]. The software was Python 3.15.2
with NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2.

### 3.4 Verification of the code

Automated tests (`python -m pytest`) check that keeping all coefficients
returns the input to numerical precision, that the error energy equals the
energy of the discarded coefficients (Parseval), that conjugate pairs are kept
together so the output is real, that silent input and incomplete last blocks
are handled, and that overlap-add with the chosen windows is exact. At the time
of writing, all 57 tests pass.

As a check independent of the coder, one block of the speech recording was
recomputed separately with `numpy.fft.fft` (block 204, 4.352–4.373 s, a fairly
loud block). Its energy is Σx[n]² = 2.886092 in the time domain and
(1/N)Σ|X[k]|² = 2.886092 in the frequency domain. Keeping the 51 largest of
1024 coefficients (5 %), the energy of the discarded coefficients is 0.021525
(0.75 % of the block energy), and the energy of the time-domain error x − y is
also 0.021525, identical to the error of `compress()` in the same block. The
block SNR is 21.3 dB. Over the whole recordings, the error energy predicted
from the discarded coefficients and the measured error energy agree to at
least 14 significant digits at every fraction (`parseval_predicted_error` and
`measured_padded_error` in `snr_measurements.csv`). The analysis was run on two
computers from the same two recordings (identical SHA-256 checksums): by Necip
Sökmen on 12 December 2026 (Python 3.14.11) and again on 23 December 2026
(Python 3.15.2). All SNR, blocking and bit-count values agree; only the
rounding-error SNR at 100 % kept differs slightly (about 311 dB in both runs).

### 3.5 Listening test

We ran a small blind listening test to find the fraction of coefficients at which a difference becomes audible. We collected 12 answer forms (P01–P12). Each form has 16 trials, 8 for speech and 8 for music, which gives 192 answers with none missing.

The test used the first 5 s of our speech and music recordings. Of the 16 clips, 12 were coded: for each recording, versions with 2, 5, 10, 20, 30 and 50 % of the coefficients kept (DFT, blocks of 1024 samples, no overlap). The other 4 were catch clips, two hidden copies of the original per recording. They show how often a listener reports a difference when there is none (the false-alarm rate).

The clips had random code names and a different random order on each form, and were played on an offline web page. In each trial the clip was compared with the original recording (the reference). The listener then answered whether the clip sounded different (yes or no), how sure they were (1 to 5), and could add a comment. Listeners were told that some clips may be identical to the reference. The answer key was kept in a separate file that was not part of the test page.

Nine of the 12 listeners took the test quickly in one group session, with forms saved 78 to 103 s apart, so they may not have played every clip in full. Without these nine, the speech threshold stays at 30 % and the music threshold changes from 5 % to 10 %. We did not control the headphones, the room or the playback volume.

We define the threshold as the largest fraction at which at least half of the answers say "different".

## 4 Experiments and Results

### 4.1 Experiment 1 — SNR against the fraction of coefficients kept

Purpose: to compare how speech and music degrade as fewer coefficients are kept.

Figure 2 shows the SNR of both recordings for block coding without overlap; Table 2 lists the values.

![Figure 2 — SNR against the fraction of DFT coefficients kept per block, speech and music (1024-sample blocks, no overlap).](results/figures/real/REAL_snr_vs_fraction_speech_vs_music.png)

Table 2 — SNR against the fraction of coefficients kept (DFT, no overlap, whole recordings).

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

Table 3 — Answers "different" from all 12 listeners. The SNR is measured on the 5 s clips used in the test, so it differs slightly from Section 4.1, which uses the whole recordings.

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

Table 4 summarises the thresholds and false-alarm rates.

Table 4 — Thresholds and false-alarm rates (12 listeners).

| | Speech | Music |
|---|---|---|
| Threshold | 30 % (0.30) | 5 % (0.05) |
| False-alarm rate | 12.5 % (3 of 24) | 8.3 % (2 of 24) |

For speech, all listeners reported a difference up to 10 %, and the number then falls to 10 of 12 at 20 %. The threshold of 30 % is only just reached, with exactly 6 of 12. For music, detection falls quickly between 5 % (11 of 12) and 10 % (4 of 12).

In this test the SNR did not predict which signal sounded worse. At every fraction the speech clip had the higher SNR, but from 5 % upwards its distortion was reported more often than that of the music. At 30 %, for example, 6 of 12 listeners reported a difference in speech at 32.1 dB, but only 1 of 12 in music at 22.3 dB. A possible reason is that clicks at block edges stand out in the pauses of speech and are partly hidden by continuous music. The music clip was also about 8 dB quieter than the speech clip, which may have made its distortion harder to hear. We did not test these explanations separately.

The mean confidence was 4.91 of 5, so it says little about which clips were harder to judge. Comments were written in 15 of the 192 trials, all by P01 and P05. P01 described the coded speech as "metallic, robotic" at 2 % and "choppy" at 10 %, and P05 described the music at 2 % as "watery, warbling". The comments are not proof of audible distortion: P05 also wrote "clicks" for a hidden original.

These thresholds are an indication for our two recordings and this small group, and not a general result. As methodological background we used two ITU-R recommendations on listening tests, BS.1116-3 [5] and BS.1284-2 [6]. Our test is much simpler and does not claim to comply with either.

### 4.3 Experiment 3 — Blocking artefacts and overlapping windows

Purpose: to show blocking at block edges and how 50 % overlap reduces it.

Figure 3 shows one block edge of the speech recording with 5 % of the coefficients kept. Without overlap the reconstructed waveform jumps suddenly at the edge and the error there exceeds 0.1 in amplitude. With 50 % overlap and sqrt-Hann windows the jump disappears and the reconstruction follows the original closely. The music recording behaves in the same way. Table 5 compares the two framings.

![Figure 3 — One block edge of the speech recording, 5 % of the coefficients kept. Top: without overlap. Middle: 50 % overlap with sqrt-Hann windows. Bottom: reconstruction error.](results/figures/real/REAL_speech_blocking_before_after.png)

Table 5 — Blocking and data cost with 5 % of the coefficients kept.

| Signal (5 % kept) | Framing | SNR (dB) | Edge jump ratio | Coding cost (kbit/s) |
|---|---|---|---|---|
| Speech | no overlap | 17.2 | 14.46 | 50.5 |
| Speech | 50 % overlap | 18.9 | 1.01 | 100.9 |
| Music | no overlap | 13.7 | 8.88 | 46.3 |
| Music | 50 % overlap | 15.3 | 1.02 | 92.0 |

In the listening check the speech at 5 % without overlap was very clear, while a crackling noise could be heard in the compressed music. With 50 % overlap the crackling in the music was reduced and it sounded better, while the speech sounded about the same with and without overlap.

At the same fraction, overlap raises the SNR by about 1.5 to 1.7 dB and brings the edge jump ratio close to 1, but it roughly doubles the bit rate. At a similar bit rate, coding without overlap and keeping 10 % gives a higher SNR than overlap with 5 %: 21.5 dB against 18.9 dB for speech (about 100 kbit/s), and 18.4 dB against 15.3 dB for music (about 92 kbit/s). In terms of SNR, the extra kbit/s are therefore not worth it at low and medium bit rates (Figure 4). For speech, overlap only gives a higher SNR above roughly 500 to 600 kbit/s. SNR does not measure how annoying clicks at block edges sound, so overlap may still be preferred for listening.

![Figure 4 — SNR against coding cost (kbit/s) without overlap and with 50 % overlap, speech (left) and music (right).](results/figures/real/REAL_snr_vs_bitrate_overlap_cost.png)

### 4.4 Experiment 4 — Storage cost

Purpose: to relate the kept fraction to the real number of bits.

Table 6 — Coding cost without overlap, compared with 16-bit mono PCM.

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

Purpose: to see whether the DCT keeps more of the signal than the DFT for the
same number of bits.

At the same fraction kept, the DCT gives a higher SNR, for example 24.3 dB
against 21.5 dB for speech at 10 %. This comparison favours the DCT, however, because a kept DCT coefficient costs one value and a kept DFT
coefficient costs a share of a complex value. With our cost model a kept DCT
coefficient needs 10 + 16 = 26 bits, and a kept DFT conjugate pair, which
counts as 2, needs 10 + 2·16 = 42 bits, or 21 bits per counted coefficient.
Figure 5 and Table 7 therefore compare the two at about the same bit rate: for each DCT
fraction the DFT fraction was raised until its bit rate matched.

Table 7 — DFT and DCT at about the same bit rate (no overlap, whole recordings).
The DFT bit rate is up to 0.9 kbit/s lower than the DCT bit rate.

| Signal | DCT kept | DFT kept | Bit rate (kbit/s) | DCT SNR (dB) | DFT SNR (dB) | DCT − DFT (dB) |
|---|---|---|---|---|---|---|
| Speech | 2 % | 2.5 % | 24.9 | 12.9 | 12.5 | +0.4 |
| Speech | 5 % | 6.2 % | 62.7 | 19.3 | 18.5 | +0.8 |
| Speech | 10 % | 12.4 % | 124.8 | 24.3 | 23.0 | +1.3 |
| Speech | 20 % | 24.9 % | 250.4 | 32.8 | 30.2 | +2.6 |
| Music | 2 % | 2.5 % | 22.9 | 9.6 | 8.9 | +0.7 |
| Music | 5 % | 6.2 % | 57.6 | 15.8 | 15.3 | +0.5 |
| Music | 10 % | 12.4 % | 114.7 | 20.4 | 19.7 | +0.7 |
| Music | 20 % | 24.9 % | 230.0 | 25.3 | 24.1 | +1.2 |

![Figure 5 — SNR against coding cost for the DFT and the DCT-II without overlap, speech (left) and music (right).](results/figures/real/REAL_OPTIONAL_dft_vs_dct.png)

At equal bit rate the DCT is still better for both recordings, by 0.4 to
2.6 dB, and the advantage grows with the bit rate. This agrees with the
explanation in Section 2.5: without the jump of the periodic extension, the
energy of a block is packed into fewer coefficients. We did not include DCT
clips in the listening test, so we cannot say whether the difference is
audible.

## 5 Discussion

**Speech against music.** Speech had the higher SNR at every fraction (Table 2).
The most likely reason is that our speech recording has its energy in a few
strong harmonics in each block and contains pauses, while the music spreads
its energy over more frequencies. Two other differences between the recordings
may also play a part. First, the speech was recorded as AAC at 128 kbit/s
(Table 1), a lossy format that has already removed weak spectral components,
which may make it easier to compress again. Second, the recordings were made
with different phones, rooms and sampling rates (48 kHz and 44.1 kHz), so a
block of 1024 samples covers 21.3 ms of speech and 23.2 ms of music. With one
recording of each kind we cannot separate these effects from the difference
between speech and music itself.

**SNR against hearing.** The listening test turned the SNR ranking around
(Table 3): at 30 % kept, half of the listeners heard a difference in speech at
32.1 dB, but only 1 of 12 in music at 22.3 dB. SNR weighs every error sample
equally over the whole recording. The ear does not: an error is hidden
(masked) by loud sound at nearby frequencies and times, and stands out in
quiet passages [7]. Speech has pauses in which the clicks at block edges are
exposed, while continuous music masks them; in addition, the music clip was
about 8 dB quieter. SNR is therefore a useful check of the code (Section 3.4),
but not a measure of how audible the distortion is.

**The cost of the indices.** Keeping 10 % of the coefficients gave only 7.7 : 1
compression instead of 10 : 1 (Table 6). For a conjugate pair, the 10-bit index
is 10 of 42 bits, about a quarter of the cost. Because the largest coefficients
of a block change from block to block, their positions have to be sent every
time.

**Overlap.** Overlapping windows removed the jumps at block edges (Table 5) and
made the music sound less crackly, but with our scheme they doubled the number
of blocks and therefore the bit rate. At equal bit rate, coding without overlap
gave the higher SNR up to roughly 500 to 600 kbit/s (Figure 4). Real coders
avoid this cost with the modified DCT (MDCT), which uses 50 % overlap but
produces only N/2 new coefficients per block, because the aliasing it creates
cancels between neighbouring blocks [8].

**How MP3 differs from our coder.** MP3 (MPEG-1 Layer III) also codes short
blocks in the frequency domain, but differs in four main ways [1], [7]:
(1) a filter bank (32 subbands followed by an MDCT) with overlap and no extra
data cost, and shorter blocks for sudden sounds to avoid pre-echo;
(2) a psychoacoustic model that estimates, for each block, how much noise the
ear cannot hear at each frequency (the masking threshold);
(3) quantisation of the coefficients with a bit allocation that keeps the
quantisation noise below that threshold, instead of keeping the largest
coefficients and storing them exactly; and
(4) Huffman coding of the quantised values. Our coder decides only by
coefficient size, so it spends bits where the ear would not notice them and
removes components it might notice.

**Limitations.** The values are not quantised, so the bit counts are a model
(Section 3.2). We used one recording of each kind. The listening test had 12
listeners, uncontrolled headphones and rooms, nine quickly completed forms
(Section 3.5), and only six fractions, so a threshold of "30 %" means "between
30 % and 50 %" and should not be read more precisely.

## 6 What This Project Taught Us

**Faris Fayez Alfadl Mohamedelhassan** (EEE): [3–5 sentences in your own words.]

**Huseyn Karimov** (EEE): This project's goal was to record, decompose and analyze the recorded sound and music. The main part was dividing signal into parts and computing discrete Fourier transform of each one. Doing all steps mentioned before taught us how to work with real life signals and how to apply theoretical knowledge into practice. Another important lesson was using different software tools to accomplish our goals.

**Necip Sökmen** (EEE): [3–5 sentences in your own words.]

**Besma Bakırcı** (CompEng): [3–5 sentences in your own words.]

**Abdelrahman Ahmed Abdelhamid Ahmed Elkhamisi** (CompEng): [3–5 sentences in your own words.]

## 7 Division of Work
Table 8 shows who did what.

Table 8 — Division of work.

| Task | Main contributors |
|---|---|
| Theory (Section 2) | Besma Bakırcı |
| Coding/decoding chain and tests | Besma Bakırcı |
| Speech recording | Huseyn Karimov |
| Music recording | Faris Fayez Alfadl Mohamedelhassan |
| Analysis and figures | Necip Sökmen |
| Listening test | Abdelrahman Ahmed Abdelhamid Ahmed Elkhamisi |
| Report writing | Necip Sökmen (Sections 4.1, 4.3, 4.4); Abdelrahman Ahmed Abdelhamid Ahmed Elkhamisi (Sections 3.5, 4.2); Besma Bakırcı (other sections) |
| Presentation and live demo | Besma Bakırcı |

## 8 Use of AI Tools

Table 9 lists the AI tools we used, what we used them for and how the results were checked.

Table 9 — Use of AI tools.

| Tool | What we used it for | How we checked the result |
|---|---|---|
| Claude (Anthropic) | Code and tests: drafted the Python coder, the tests, the live demo and the slides | 57 automated tests pass, including the lossless and Parseval checks; one block was recomputed separately from the coder (Section 3.4) |
| Claude (Anthropic) | Report text: drafted the Abstract and Sections 2–5 and 9 from our results, including the explanation of how MP3 differs from our coder | Necip Sökmen's run of the analysis on his own computer and a second run gave the same values in Tables 2, 5 and 6 (Section 3.4); bibliographic details of all references were checked online, but the MP3 statements were not compared in detail with the full texts of [1] and [7] |
| Claude (Anthropic), ChatGPT (OpenAI) | Listening test: built the test page, combined the 12 answer forms and calculated the statistics | All 192 answers were recounted against the answer key, and the totals from both tools agreed |

## 9 Conclusion

We built a block DFT coder that keeps the K largest coefficients of each block
of 1024 samples and tested it on our own speech and music recordings. Keeping
10 % of the coefficients gave an SNR of 21.5 dB for speech and 18.4 dB for
music, but only 7.7 : 1 compression once the positions of the kept
coefficients are counted. In a blind test with 12 listeners, the difference
was reported by at least half of them up to 30 % kept for speech, but only up
to 5 % for music, even though speech had the higher SNR: SNR did not predict
what people heard. Overlapping windows removed the jumps at block edges but
doubled the bit rate, and the DCT gave 0.4 to 2.6 dB more SNR than the DFT at
the same bit rate.

Two next steps follow from this: repeat the listening test with more
recordings, more listeners and fractions between 30 % and 50 %, and replace
"keep the largest coefficients" with quantisation guided by a simple masking
model, as MP3 does, using the MDCT to get overlap without doubling the data.

## References
[1] D. Pan, "A tutorial on MPEG/audio compression," *IEEE MultiMedia*, vol. 2, no. 2, pp. 60–74, 1995, doi: 10.1109/93.388209.
[2] A. V. Oppenheim, A. S. Willsky and S. H. Nawab, *Signals and Systems*, 2nd ed. Upper Saddle River, NJ, USA: Prentice Hall, 1997.
[3] J. O. Smith III, *Spectral Audio Signal Processing*. W3K Publishing, 2011. Online: https://ccrma.stanford.edu/~jos/sasp/ (chapter "Overlap-Add (OLA) STFT Processing"), accessed 23 December 2026.
[4] N. Ahmed, T. Natarajan and K. R. Rao, "Discrete cosine transform," *IEEE Transactions on Computers*, vol. C-23, no. 1, pp. 90–93, Jan. 1974, doi: 10.1109/T-C.1974.223784.
[5] ITU-R, "Methods for the subjective assessment of small impairments in audio systems," Recommendation ITU-R BS.1116-3, Feb. 2015. Available: https://www.itu.int/rec/R-REC-BS.1116-3-201502-I/en, accessed 23 December 2026.
[6] ITU-R, "General methods for the subjective assessment of sound quality," Recommendation ITU-R BS.1284-2, Jan. 2019. Available: https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1284-2-201901-I!!PDF-E.pdf, accessed 23 December 2026.
[7] T. Painter and A. Spanias, "Perceptual coding of digital audio," *Proceedings of the IEEE*, vol. 88, no. 4, pp. 451–515, Apr. 2000, doi: 10.1109/5.842996.
[8] J. P. Princen and A. B. Bradley, "Analysis/synthesis filter bank design based on time domain aliasing cancellation," *IEEE Transactions on Acoustics, Speech, and Signal Processing*, vol. 34, no. 5, pp. 1153–1161, Oct. 1986, doi: 10.1109/TASSP.1986.1164954.

## Appendix A — Code

The central function of the coder, `compress()` from `src/codec.py`. The helper
functions it calls (`framing_params`, `split_into_blocks`, `forward`,
`select_largest`, `inverse`, `overlap_add`, `coefficient_costs`,
`coefficient_energy`) are in the same file. The full code, the tests and the
run instructions (README.md) are in the ZIP file. All results in Section 4 are
reproduced with `python run.py analyze --speech data/raw/speech.wav --music data/raw/music.wav`.

```python
def compress(
    x: np.ndarray,
    fraction: float,
    transform: str = "dft",
    framing: str = "rect",
    n: int = BLOCK,
    cost: CostModel | None = None,
) -> CodecResult:
    """Keep the largest round(fraction*n) coefficients of every block and
    reconstruct. Output has exactly len(x) samples."""
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("fraction must be in [0, 1]")
    cost = cost or CostModel()
    x = np.asarray(x, dtype=np.float64)
    hop, wa, ws, front = framing_params(framing, n)
    blocks, xp = split_into_blocks(x, n, hop, front)
    coeffs = forward(blocks * wa[None, :], transform)
    k_target = int(round(fraction * n))
    mask = select_largest(coeffs, k_target, transform, n)
    kept = np.where(mask, coeffs, 0)

    rec_blocks = inverse(kept, transform, n) * ws[None, :]
    total = len(xp)
    y_padded = overlap_add(rec_blocks, hop, total)
    norm = overlap_add(np.tile(wa * ws, (len(blocks), 1)), hop, total)
    good = norm > 1e-12
    y_padded[good] /= norm[good]
    y_padded[~good] = 0.0
    y = y_padded[front : front + len(x)]

    costs = coefficient_costs(transform, n)
    kept_per_block = (mask * costs[None, :]).sum(axis=1)
    n_positions = int(mask.sum())
    if transform == "dft":
        real_only = np.zeros(mask.shape[1], dtype=bool)
        real_only[0] = True
        if n % 2 == 0:
            real_only[-1] = True
        n_values = int((mask * np.where(real_only, 1, 2)[None, :]).sum())
    else:
        n_values = n_positions

    predicted = None
    if framing == "rect":
        discarded = coefficient_energy(np.where(mask, 0, coeffs), transform, n)
        predicted = float(discarded.sum())
    index_bits, header_bits = cost.per_block_bits(transform, n)
    return CodecResult(
        y=y,
        transform=transform,
        framing=framing,
        requested_fraction=float(fraction),
        k_target=k_target,
        n_blocks=len(blocks),
        kept_coeffs=int(kept_per_block.sum()),
        total_coeffs=len(blocks) * n,
        stored_indices=n_positions,
        stored_values=n_values,
        index_bits=index_bits,
        header_bits=header_bits,
        value_bits=cost.value_bits,
        parseval_predicted_error=predicted,
        # For overlapping framings the padded edges are covered by one window
        # only, so an error measured there says nothing; report it for "rect".
        padded_error_energy=float(np.sum((xp - y_padded) ** 2)) if framing == "rect" else None,
        blocks_kept=kept_per_block,
        keep_mask=mask,
    )
```
