#!/usr/bin/env python3
"""
Analyze one or more audio files and measure exact fundamental pitch (Hz, float MIDI, note+cents),
duration, RMS, and spectral centroid. Optionally emits a ready-to-use custom instrument JSON!

Usage:
  python3 tools/analyze_sample.py path/to/sample.wav [more.wav ...]
  python3 tools/analyze_sample.py instruments/custom/oud/*.wav --emit-json oud --category plucked --sustain-loop
"""

import os
import sys
import json
import math
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import dsp

NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def midi_to_name_cents(midi_val):
    nearest = int(round(midi_val))
    cents = int(round((midi_val - nearest) * 100.0))
    name = f"{NAMES[nearest % 12]}{(nearest // 12) - 1}"
    return f"{name}{cents:+d}c"


def estimate_f0_hps(mono, sr=dsp.SR, fmin=55.0, fmax=1600.0):
    """Harmonic Product Spectrum + parabolic interpolation for accurate acoustic pitch measurement."""
    n = len(mono)
    # Analyze steady middle region (skip initial attack click)
    s0 = min(int(0.06 * sr), n // 5)
    s1 = min(n, s0 + int(1.8 * sr))
    seg = mono[s0:s1]
    if len(seg) < 1024:
        seg = mono
    seg = seg - np.mean(seg)
    nfft = 1 << max(14, (len(seg) - 1).bit_length())
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n=nfft))
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)

    # Harmonic Product Spectrum (harmonics 1..4)
    hps = spec.copy()
    for h in (2, 3, 4):
        dec = spec[::h]
        hps[: len(dec)] *= dec

    mask = (freqs >= fmin) & (freqs <= fmax)
    idxs = np.where(mask)[0]
    if len(idxs) == 0:
        return 0.0, 0.0
    best = idxs[int(np.argmax(hps[idxs]))]
    # Parabolic refinement on fundamental magnitude spectrum near best bin
    lo = max(1, best - 2)
    hi = min(len(spec) - 2, best + 2)
    k = lo + int(np.argmax(spec[lo : hi + 1]))
    y0, y1, y2 = spec[k - 1], spec[k], spec[k + 1]
    denom = (y0 - 2.0 * y1 + y2)
    delta = 0.5 * (y0 - y2) / denom if abs(denom) > 1e-12 else 0.0
    f0 = (k + delta) * sr / nfft
    tonality = float(spec[k] / (np.median(spec[idxs]) + 1e-12))
    return float(f0), tonality


def analyze_file(path, fmin=55.0, fmax=1600.0):
    stereo = dsp.load_audio_stereo(path, trim_onset_thresh=0.02)
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    dur = len(mono) / dsp.SR
    rms = math.sqrt(float(np.mean(mono ** 2)) + 1e-12)
    spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) + 1e-12
    freqs = np.fft.rfftfreq(len(mono), 1.0 / dsp.SR)
    cent = float(np.sum(freqs * spec) / np.sum(spec))
    f0, tonality = estimate_f0_hps(mono, dsp.SR, fmin=fmin, fmax=fmax)
    midi = dsp.hz_to_midi(f0) if f0 > 0 else 0.0
    return {
        "path": os.path.abspath(path),
        "file": os.path.basename(path),
        "dur_sec": round(dur, 3),
        "rms": round(rms, 4),
        "centroid_hz": round(cent, 1),
        "f0_hz": round(f0, 2),
        "midi": round(midi, 3),
        "note": midi_to_name_cents(midi) if f0 > 0 else "N/A",
        "tonality": round(tonality, 1),
    }


def main():
    p = argparse.ArgumentParser(description="Analyze audio sample pitch & build custom registry manifests.")
    p.add_argument("files", nargs="+", help="Audio files (.wav/.mp3/.ogg/.flac)")
    p.add_argument("--fmin", type=float, default=55.0)
    p.add_argument("--fmax", type=float, default=1600.0)
    p.add_argument("--emit-json", default=None, help="Instrument ID to emit as instruments/custom/<id>.json JSON")
    p.add_argument("--type", choices=("multisampler", "hit_kit"), default="multisampler")
    p.add_argument("--category", default="custom")
    p.add_argument("--license", default="CC0 1.0")
    p.add_argument("--source", default="Custom CC0 sample pack")
    p.add_argument("--sustain-loop", action="store_true")
    p.add_argument("--out", default=None, help="Write emitted JSON directly to this file path")
    args = p.parse_args()

    results = [analyze_file(f, fmin=args.fmin, fmax=args.fmax) for f in args.files]
    print(f"{'FILE':44s} {'DUR':>6s} {'F0(Hz)':>8s} {'MIDI':>7s} {'NOTE':>9s} {'CENT':>7s} {'TONAL':>7s}")
    print("-" * 96)
    for r in results:
        print(f"{r['file'][:44]:44s} {r['dur_sec']:5.2f}s {r['f0_hz']:8.2f} {r['midi']:7.3f} {r['note']:>9s} {r['centroid_hz']:7.0f} {r['tonality']:6.1f}x")

    if args.emit_json:
        base_dir = os.path.dirname(os.path.abspath(args.out)) if args.out else os.path.dirname(results[0]["path"])
        if args.type == "multisampler":
            zones = sorted(
                [[r["midi"], os.path.relpath(r["path"], base_dir)] for r in results],
                key=lambda z: z[0],
            )
            entry = {
                "type": "multisampler",
                "category": args.category,
                "license": args.license,
                "source": args.source,
                "tags": [args.emit_json, args.category, "custom"],
                "trim_thresh": 0.04,
                "norm_rms": 0.20,
                "sustain_loop": bool(args.sustain_loop),
                "eq": {"hp_hz": 100.0, "lp_hz": 7500.0},
                "zones": zones,
            }
        else:
            entry = {
                "type": "hit_kit",
                "category": args.category,
                "license": args.license,
                "source": args.source,
                "tags": [args.emit_json, args.category, "custom"],
                "norm_pk": 0.80,
                "eq": {"hp_hz": 50.0, "lp_hz": 8000.0},
                "files": [os.path.relpath(r["path"], base_dir) for r in results],
            }
        payload = {"instruments": {args.emit_json: entry}}
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            print(f"\nWrote manifest: {args.out}")
        else:
            print("\n" + json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
