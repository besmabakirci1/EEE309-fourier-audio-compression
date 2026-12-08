"""One entry point for everything in the project.

  python run.py demo                                   # synthetic signals, no recordings needed
  python run.py analyze --speech data/raw/speech.wav --music data/raw/music.wav
  python run.py showcase                               # live demo in the browser (offline)
  python run.py listening-test --speech data/raw/speech.wav --music data/raw/music.wav
  python run.py score --key listening_test/private/answer_key_<session>.csv \
                      --responses listening_test/responses/*.csv
  python run.py readme-video                           # README "Which clip is compressed?" MP4 (macOS)
  python run.py --help
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src import demo_signals, experiment, listening  # noqa: E402
from src.audio_io import read_wav, sha256_of, write_wav  # noqa: E402

RESULTS = ROOT / "results"
SHOWCASE = ROOT / "showcase"


def _load(args):
    signals, sources = {}, {}
    for name in ("speech", "music"):
        path = Path(getattr(args, name))
        fs, x = read_wav(path, args.start, args.duration)
        signals[name] = (fs, x)
        sources[name] = {"file": path.name, "sha256": sha256_of(path), "fs_hz": fs,
                         "start_s": args.start, "duration_s": round(len(x) / fs, 3)}
        print(f"  {name}: {path.name}, {fs} Hz, {len(x) / fs:.2f} s")
    return signals, sources


def _demo_signals():
    fs = demo_signals.DEMO_FS
    return ({"speech": (fs, demo_signals.synthetic_speech()),
             "music": (fs, demo_signals.synthetic_music())},
            {"speech": "synthetic_speech(seed=309)", "music": "synthetic_music(seed=309)"})


def _summary(manifest, tag):
    m = RESULTS / "metrics" / tag
    print(f"\nRun {manifest['run_id']} ({manifest['note']})")
    print("SNR (dB) for DFT, no overlap:")
    print(f"  {'kept %':>8} {'speech':>8} {'music':>8}")
    table = {}
    with open(m / "snr_measurements.csv") as f:
        for r in csv.DictReader(f):
            if r["transform"] == "dft" and r["framing"] == "rect":
                table.setdefault(float(r["requested_fraction"]), {})[r["signal"]] = float(r["snr_db"])
    for p, v in sorted(table.items()):
        print(f"  {p * 100:8.1f} {v.get('speech', float('nan')):8.1f} {v.get('music', float('nan')):8.1f}")
    print("\nOutputs:")
    for k in ("audio", "figures", "metrics"):
        print(f"  {(RESULTS / k / tag).relative_to(ROOT)}/")
    first = sorted((RESULTS / "audio" / tag).glob("*_speech_dft_rect_keep005p0pct.wav"))
    if first:
        print(f"\nListen first: {first[0].relative_to(ROOT)}  (compare with *_speech_original.wav)")


def cmd_demo(args):
    print("Making SYNTHETIC speech-like and music-like signals (not recordings) ...")
    signals, sources = _demo_signals()
    demo_dir = ROOT / "data" / "demo"
    for name, (fs, x) in signals.items():
        write_wav(demo_dir / f"SYNTHETIC_{name}.wav", fs, x)
    print(f"  inputs saved in {demo_dir.relative_to(ROOT)}/")
    manifest = experiment.run(signals, "demo", RESULTS, synthetic=True, sources=sources,
                              include_dct=not args.no_dct, showcase_dir=SHOWCASE / "data",
                              seed=demo_signals.DEMO_SEED)
    _summary(manifest, "demo")
    return manifest


def cmd_analyze(args):
    print("Reading recordings ...")
    signals, sources = _load(args)
    manifest = experiment.run(signals, args.tag, RESULTS, synthetic=False, sources=sources,
                              include_dct=not args.no_dct, showcase_dir=SHOWCASE / "data",
                              seed=int(sources["speech"]["sha256"][:8], 16))
    _summary(manifest, args.tag)
    return manifest


def cmd_showcase(args):
    """Run the normal experiment (demo or our recordings) and open the live demo."""
    if args.speech and args.music:
        args.tag, args.no_dct = "real", False
        cmd_analyze(args)
    elif args.speech or args.music:
        raise ValueError("give both --speech and --music, or neither (synthetic demo)")
    else:
        args.no_dct = False   # same outputs as `python run.py demo`
        cmd_demo(args)
    page = SHOWCASE / "index.html"
    print(f"\nLive demo: {page.relative_to(ROOT)}")
    print(f"Slides:    {(ROOT / 'presentation' / 'index.html').relative_to(ROOT)}")
    if not args.no_open:
        import webbrowser
        webbrowser.open(page.as_uri())


def cmd_listening(args):
    if args.speech and args.music:
        signals, _ = _load(args)
        synthetic = False
    else:
        print("No --speech/--music given: preparing a SYNTHETIC practice test only.")
        signals, _ = _demo_signals()
        synthetic = True
    info = listening.prepare(signals, ROOT / "listening_test", synthetic, args.participants)
    print(f"\nSession {info['session']}: {info['n_clips']} coded clips")
    print(f"  give listeners:   {info['stimuli'].relative_to(ROOT)}/  (WAVs + forms/)")
    print(f"  keep private:     {info['key'].relative_to(ROOT)}")


def cmd_score(args):
    rows, thr = listening.score(Path(args.key), [Path(p) for p in args.responses])
    out = RESULTS / "metrics" / "listening_test"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "listening_scores.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (out / "thresholds.json").write_text(json.dumps(thr, indent=2))
    for r in rows:
        print(r)
    print(json.dumps(thr, indent=2))
    print(f"Saved to {out.relative_to(ROOT)}/")


def cmd_readme_video(args):
    from src import readme_video
    info = readme_video.build(ROOT)
    out = ROOT / "docs" / "video" / info["video"]
    print(f"\nVideo for the README: {out}")
    print(f"  run {info['run_id']}, {info['timeline_s']['total']:.1f} s, details in {out.with_suffix('.json').name}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="EEE309 Project 13: compressing sound by "
                                 "throwing away Fourier coefficients.")
    sub = ap.add_subparsers(dest="command", required=True)

    d = sub.add_parser("demo", help="run everything on synthetic signals")
    d.add_argument("--no-dct", action="store_true", help="skip the optional DCT comparison")
    d.set_defaults(func=cmd_demo)

    def add_inputs(p, required):
        p.add_argument("--speech", required=required, help="speech WAV file")
        p.add_argument("--music", required=required, help="music WAV file")
        p.add_argument("--start", type=float, default=0.0, help="start time in seconds")
        p.add_argument("--duration", type=float, default=None, help="length in seconds (default: all)")

    a = sub.add_parser("analyze", help="run everything on your own WAV recordings")
    add_inputs(a, True)
    a.add_argument("--tag", default="real", help="output sub-folder name (default: real)")
    a.add_argument("--no-dct", action="store_true", help="skip the optional DCT comparison")
    a.set_defaults(func=cmd_analyze)

    sh = sub.add_parser("showcase", help="prepare and open the live classroom demo")
    add_inputs(sh, False)
    sh.add_argument("--no-open", action="store_true", help="do not open the browser")
    sh.set_defaults(func=cmd_showcase)

    lt = sub.add_parser("listening-test", help="make coded clips + forms for a blind test")
    add_inputs(lt, False)
    lt.add_argument("--participants", type=int, default=10, help="number of forms")
    lt.set_defaults(func=cmd_listening)

    s = sub.add_parser("score", help="score filled-in listening-test forms")
    s.add_argument("--key", required=True, help="private answer key CSV")
    s.add_argument("--responses", nargs="+", required=True, help="filled-in form CSVs")
    s.set_defaults(func=cmd_score)

    v = sub.add_parser("readme-video", help="make the README's A/B MP4 from the committed quiz clips (macOS)")
    v.set_defaults(func=cmd_readme_video)

    args = ap.parse_args(argv)
    try:
        args.func(args)
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
