# Blind listening test — organiser guide

Goal (Proposals PDF, Project 13, item 5): find the fraction of kept DFT
coefficients at which listeners **start to hear** a difference.

## 1. Make the clips (only after the real recordings exist)

```bash
python run.py listening-test --speech data/raw/speech.wav --music data/raw/music.wav --participants 10
```

This creates, inside `listening_test/` (all git-ignored):

| Path | What it is | Who sees it |
|---|---|---|
| `stimuli/<session>/REFERENCE_speech.wav`, `REFERENCE_music.wav` | the unprocessed first 5 s | listeners |
| `stimuli/<session>/clip_<CODE>.wav` | 8 clips per signal: 6 coded versions (2, 5, 10, 20, 30, 50 % kept, no overlap) + 2 hidden copies of the original ("catch" trials) | listeners |
| `stimuli/<session>/forms/form_P01.csv` … | one form per listener, clips in a different random order | the listener with that number |
| `private/answer_key_<session>.csv` | which code is which condition | **organiser only** |

Running the command without `--speech/--music` makes a SYNTHETIC practice
session (file names start with `SYNTHETIC_`). Use it only to rehearse; never
report its answers.

## 2. Run the test

* Use the same headphones and a quiet room for everyone; let each listener set
  a comfortable volume with the reference first, then keep it fixed.
* Give each listener `LISTENER_INSTRUCTIONS.md`, the WAV folder and **their own**
  form. Do not tell them what the conditions are.
* The organiser should not be a listener (they have seen the key).
* No names on the forms: use P01, P02, …
* Save each filled form as `listening_test/responses/form_P01.csv` etc.
  (`responses/` is git-ignored).

## 3. Score

```bash
python run.py score --key listening_test/private/answer_key_<session>.csv \
                    --responses listening_test/responses/*.csv
```

Output: `results/metrics/listening_test/listening_scores.csv` (detection rate
per signal and fraction) and `thresholds.json`.

**Threshold definition used by us** (our choice, not the instructor's): the
largest kept fraction at which at least half of the answers say "different".
Always report it together with the catch-trial false-alarm rate; if listeners
often say "different" for the hidden original, the threshold is not reliable.

Note: catch clips are byte-identical copies of the reference, so listeners must
only listen — do not let them compare files in Finder.
