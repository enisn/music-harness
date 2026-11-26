#!/usr/bin/env python3
"""
Minimal 8-bar smoke test & starter template for music-harness.
Run: python3 -m harness render examples/hello_steppe.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness import Session


def main():
    s = Session(bpm=96.0, bars=8, tail_sec=3.5, seed=42)

    # 1. Foundation drone & subtle steppe wind
    s.ambient("ocean_wind", 0.0, s.total_sec - 1.0, gain=0.11, pan=-0.25, fade_sec=1.2)
    s.drone("ikh_khuur", [
        (0.0 * s.bar, 4.2 * s.bar, ["D2", "A2"], 0.65),
        (4.0 * s.bar, 2.2 * s.bar, ["C2", "G2"], 0.65),
        (6.0 * s.bar, 2.5 * s.bar, ["D2", "A2"], 0.70),
    ], wet_send=0.24, gain=0.56)

    # 2. Opening bronze bell + single natural Kargyraa breath
    s.hit("ovoo_bell", 0.05, vel=0.38, pan=0.32, wet_send=0.44, jitter_ms=0.0)
    s.throat("v_karg_chest", 0.30, "D2", 5.2, vel=0.58, pan=0.0, wet_send=0.34)

    # 3. Rhythmic 2-string Kazakh Dombra + Khengereg frame drum groove
    for b in range(8):
        bt = b * s.bar
        drone = "C3" if b in (4, 5) else "D3"
        mel_hi = "G4" if b in (4, 5) else "A3"
        mel_lo = "C4" if b in (4, 5) else "D4"
        for off, note, dr, mut, tap in [
            (0.00, mel_hi, "down", False, 0.22),
            (0.50, mel_hi, "up",   True,  0.00),
            (0.75, mel_lo, "down", False, 0.12),
            (1.50, mel_hi, "down", False, 0.18),
            (2.00, mel_lo, "down", False, 0.20),
            (3.00, mel_hi, "down", False, 0.16),
        ]:
            s.lute_stroke(bt + off * s.beat, note, drone, dur_sec=0.35 * s.beat,
                          vel=0.72, direction=dr, pan=-0.28, body_tap=tap, muted=mut)
        s.hit("bd_soft", bt, vel=0.68, pan=0.0)
        s.hit("fd_low", bt, vel=0.74, pan=-0.12)
        s.hit("fd_rim", bt + 1.5 * s.beat, vel=0.54, pan=0.20)
        s.hit("fd_low", bt + 2.0 * s.beat, vel=0.68, pan=0.12)
        s.hit("fd_rim", bt + 3.0 * s.beat, vel=0.58, pan=-0.20)
        if b in (6, 7):
            s.hit("khomus_d2", bt, vel=0.42, pan=0.30)
            s.hit("khomus_d2", bt + 2.0 * s.beat, vel=0.40, pan=0.30)

    # 4. Expressive pentatonic Morin Khuur + Tsuur melody (bars 2..7)
    mel = [
        (8.0,  1.5, "D4", 0.88, -2.0, 0.0), (10.0, 1.0, "F4", 0.86, 0.0, 0.0),
        (11.0, 1.0, "G4", 0.90,  0.0, 0.0), (12.0, 2.4, "A4", 0.96, -2.0, -0.4),
        (16.0, 1.5, "G4", 0.92,  2.0, 0.0), (18.0, 1.0, "C5", 0.94, -1.0, 0.0),
        (19.5, 1.5, "G4", 0.88,  0.0, 0.0), (21.5, 1.5, "F4", 0.86, 0.0, 0.0),
        (24.0, 1.2, "A4", 0.94, -2.0, 0.0), (25.5, 1.2, "G4", 0.88, 0.0, 0.0),
        (27.0, 1.0, "F4", 0.86,  0.0, 0.0), (28.0, 3.6, "D4", 0.96, 2.0, -0.6),
    ]
    s.phrase("morin_lead", mel, pan=0.16, wet_send=0.30, gain=0.92, attack=0.04, release=0.20)
    s.baritone_igil(mel, pan=-0.16, wet_send=0.26, gain=0.60, octave_shift=-1)

    res = s.export(os.path.join(ROOT, "renders", "hello_steppe"), ir="ir_steppe", target_lufs=-15.5)
    print("[hello_steppe] Outputs:", res["outputs"])
    print("[hello_steppe] QC:", res["qc"])


if __name__ == "__main__":
    main()
