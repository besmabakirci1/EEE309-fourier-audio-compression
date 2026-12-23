# What the instructor asks for — Project 13

Short reference of the course requirements, taken from the three PDFs in the
instructor's archive `EEE309_SIGNALS_AND_SYSTEMS_INTERDISCIPLINARY_TERM_PROJECT.zip`
(local copy in `course_materials/`, not on GitHub). Every line says where it
comes from. Our own implementation choices are kept apart in the last section.

Source abbreviations:

* **[P]** `Signals_and_Systems_Project_Proposals.pdf` (40 pages; Project 13 is on page 13)
* **[T]** `Signals_and_Systems_Project_Report_Template.pdf` (11 pages; worked example is Project 1 / DTMF — used only as a format example)
* **[G]** `Group List.pdf` (6 pages, EEE311/EEE309, 2627 Fall)
* **[A]** Instructor's announcement on LMS with the three PDFs (posted 3 December 2026; text pasted by a team member, not stored in the repo)

## 1. Assignment

| Item | Requirement | Source |
|---|---|---|
| Our project | Group 13 is assigned **Project 13 — Compressing Sound by Throwing Away Fourier Coefficients**. | [G] p. 2, group 13 rows |
| Course topics | Discrete Fourier transform, energy (Parseval), reconstruction. Phone used for recording speech and music. | [P] p. 13, header |
| Idea | Most energy of natural sounds sits in few frequency coefficients; keep the largest coefficients of each short block, drop the rest; the price is distortion; question: how much can be thrown away before people notice. Basis of transform coding (MP3 etc.). | [P] p. 13, "Background" |

## 2. Required work ("What is expected", [P] p. 13)

| # | Requirement | Source |
|---|---|---|
| 1 | Record **speech and music** with your phone, convert to WAV. | [P] p. 13, item 1 |
| 2 | Split the signal into **blocks of 1024 samples**; compute the **DFT** of each block. | [P] p. 13, item 2 |
| 3 | Keep only the **largest K coefficients** of each block, set the rest to zero, transform back. | [P] p. 13, item 3 |
| 4 | Plot **SNR against the fraction of coefficients kept**, for speech and for music. | [P] p. 13, item 4 |
| 5 | **Listen.** At what fraction do you start to hear the difference? Run a **small listening test**. | [P] p. 13, item 5 |
| 6 | Show the **blocking artefacts** at block edges and **reduce them with overlapping windows**. | [P] p. 13, item 6 |
| 7 | **Optional:** replace the DFT by the **DCT** and compare. | [P] p. 13, item 7 |

Hints given by the instructor ([P] p. 13, "Hints to get you started"):

* For a real signal, coefficients k and N−k are complex conjugates — keep or drop them together so the result stays real.
* Parseval: error energy = energy of the discarded coefficients (with the right scaling) — use it to check the code.
* Count storage fairly: a kept complex coefficient needs its **index, real part and imaginary part**.
* Overlapping windows: **50 % overlap** with a window whose **shifted copies sum to one**.
* Python: `numpy.fft.rfft`, `scipy.fft.dct`. MATLAB: `fft`, `dct`.
* Suggested (optional) division of work: one part builds the coding/decoding chain, another runs measurements and the listening test.
* General hint written under Project 1 (applies to phone audio in general): phones often save M4A/AAC; convert to WAV (Audacity or ffmpeg). — [P] p. 1

## 3. Use of AI tools

| Requirement | Source |
|---|---|
| AI may be used, e.g. to explain how MP3 differs from our simple scheme; **check its explanations against reliable sources and report AI use**. | [P] p. 13, "Using AI tools" |
| Report Section 8 "Use of AI Tools": which tools, for what, how the result was checked (table: Tool / What we used it for / How we checked). Every number, equation and line of code is the team's responsibility. | [T] p. 9 |
| The signed declaration states that AI use is described in Section 8. | [T] p. 2 |

## 4. Report format and submission

| Requirement | Source |
|---|---|
| Cover page: university, faculty, departments, title, "Project 13 of the Term Project Proposals", table of members (name, student ID, department, e-mail), instructor, submission date. | [T] p. 1 |
| Recommended length **10–15 pages** without appendices; **Calibri 11, single column, A4**. | [T] p. 2 |
| Number and caption every figure and table and refer to each in the text; equations with the Word equation editor, not pictures. | [T] p. 2 |
| Name the PDF **`GROUPXX-PROJECT TITLE.pdf`**, for us **`GROUP13-COMPRESSING SOUND BY THROWING AWAY FOURIER COEFFICIENTS.pdf`**. This replaces the template's `P01_TeamName_Report.pdf`. | [A] |
| The template also asks for **a ZIP with code and data**; the announcement does not mention it. | [T] p. 2 |
| **Every member uploads the same report** to the LMS assignment of their own course: EEE students to EEE311, CENG students to EEE309. | [A] |
| Follow the template; reports that do not follow it get a grade penalty. | [A] |
| Groups are interdisciplinary (EEE and CENG) and fixed; doing the project alone gives a zero grade. MATLAB or Python may be used. | [A] |
| Declaration of Originality and Use of AI Tools, signed by every member; measurements made by the team with their own phones. | [T] p. 2 |
| Structure: Abstract (150–200 words, written last) · 1 Introduction · 2 Background · 3 Method and Experimental Setup (incl. phone-recording table: phone model, app/format, sampling rate, software) · 4 Experiments and Results (purpose / what was done / figure or table / one-sentence result) · 5 Discussion · 6 What This Project Taught Us (**a paragraph by every member**) · 7 Division of Work (honest table) · 8 Use of AI Tools · 9 Conclusion · References (one style, IEEE shown, textbook included) · Appendix A Code (1–2 pages; full code in the ZIP) | [T] pp. 2–10 |
| Pre-submission checklist (axes with units, recording settings reported, every member in Section 6, …). Delete it from the final report. | [T] p. 11 |

**Not found in the documents or the announcement:** submission deadline,
presentation/demo requirement, grading weights, whether the ZIP is still required. Ask the instructor; do not guess.

## 5. Our implementation choices (NOT instructor requirements)

These are decisions we made; the report should present them as such.

* Language: Python 3 (NumPy, SciPy, Matplotlib); one entry point `run.py`.
* **Definition of K:** number of DFT coefficients kept per 1024-sample block, out of 1024. A conjugate pair counts 2; DC and Nyquist count 1. We store both the requested fraction and the actual kept fraction (can be one coefficient lower because pairs cost 2).
* Selection rule: rank by magnitude, keep the longest prefix that fits K. Last incomplete block is zero-padded; output trimmed to input length.
* Storage cost model: per block a 10-bit count; per kept position a 10-bit index (513 rfft positions); 16 bits per stored real number (real and imaginary parts; DC/Nyquist only real). No quantisation or entropy coding is simulated — reconstruction uses full precision.
* Overlap: 50 % overlap with sqrt-Hann analysis **and** synthesis windows (product = periodic Hann, which sums to one) as the main method; the literal hint (Hann analysis window only) is also measured. Overlap-add output is normalised by the summed window product. Overlap doubles the number of blocks, so we compare methods at equal coding cost (kbit/s).
* SNR = 10·log10(Σx² / Σ(x−y)²) over the whole signal.
* Listening test: same/different against a reference with hidden-reference catch trials; threshold = largest fraction at which ≥ 50 % of answers say "different".
* Demo mode uses clearly labelled **synthetic** signals until the phone recordings exist; synthetic numbers are not experimental results.
