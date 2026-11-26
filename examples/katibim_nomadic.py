#!/usr/bin/env python3
"""
Nomadic Kâtibim (Üsküdar'a Gider İken) — Full 48-bar example using harness.Session.
100% CC0 built-in instruments, D Nihavend, 96 BPM (Turkish Düyek × Kazakh Tökpe gallop).

Run: python3 -m harness render examples/katibim_nomadic.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness import Session, note_to_midi


def katibim_aranagme(start_bar, ornamental=True, final_cadence=True):
    b0 = start_bar * 4.0
    g_up = -1.5 if ornamental else 0.0
    g_sm = -1.0 if ornamental else 0.0
    raw = [
        (0.00, 0.23, "A4",  0.94, g_up, 0.0), (0.25, 0.23, "Bb4", 0.88, 0.0, 0.0),
        (0.50, 0.23, "A4",  0.86, 0.0,  0.0), (0.75, 0.23, "G4",  0.84, 0.0, 0.0),
        (1.00, 0.23, "F4",  0.88, 0.0,  0.0), (1.25, 0.23, "E4",  0.82, 0.0, 0.0),
        (1.50, 0.23, "F4",  0.84, 0.0,  0.0), (1.75, 0.23, "G4",  0.88, 0.0, 0.0),
        (2.00, 0.23, "A4",  0.95, g_sm, 0.0), (2.25, 0.23, "Bb4", 0.90, 0.0, 0.0),
        (2.50, 0.23, "A4",  0.86, 0.0,  0.0), (2.75, 0.23, "G4",  0.84, 0.0, 0.0),
        (3.00, 0.23, "F4",  0.88, 0.0,  0.0), (3.25, 0.23, "E4",  0.84, 0.0, 0.0),
        (3.50, 0.45, "D4",  0.90, 0.0,  0.0),
        (4.00, 0.45, "E4",  0.90, 0.0,  0.0), (4.50, 0.45, "G4",  0.92, g_sm, 0.0),
        (5.00, 0.45, "F4",  0.88, 0.0,  0.0), (5.50, 0.45, "E4",  0.86, 0.0,  0.0),
        (6.00, 0.23, "E4",  0.86, 0.0,  0.0), (6.25, 0.23, "D4",  0.84, 0.0,  0.0),
        (6.50, 0.45, "C#4", 0.90, 0.0,  0.0),
    ]
    if final_cadence:
        raw.append((7.00, 0.92, "D4", 0.96, g_sm, -0.4 if ornamental else 0.0))
    else:
        raw.append((7.00, 0.46, "D4", 0.92, g_sm, 0.0))
        raw.append((7.50, 0.44, "E4", 0.84, 0.0,  0.0))
    return [(b0 + p, d, n, v, g, f) for p, d, n, v, g, f in raw]


def katibim_part_a(start_bar, ornamental=True):
    b0 = start_bar * 4.0
    g_5 = -2.0 if ornamental else 0.0
    g_sm = -1.0 if ornamental else 0.0
    raw = [
        (0.00, 0.44, "D4",  0.90, 0.0,  0.0), (0.50, 0.44, "A4",  0.96, g_5, 0.0),
        (1.00, 0.44, "A4",  0.90, 0.0,  0.0), (1.50, 0.44, "A4",  0.92, 0.0, 0.0),
        (2.00, 0.23, "Bb4", 0.94, g_sm, 0.0), (2.25, 0.23, "A4",  0.86, 0.0, 0.0),
        (2.50, 0.23, "Bb4", 0.90, 0.0,  0.0), (2.75, 0.23, "C5",  0.96, 0.0, 0.0),
        (3.00, 0.92, "A4",  0.96, 1.0 if ornamental else 0.0, -0.3 if ornamental else 0.0),
        (4.00, 0.44, "G4",  0.92, 0.0,  0.0), (4.50, 0.44, "G4",  0.86, 0.0, 0.0),
        (5.00, 0.44, "G4",  0.90, 0.0,  0.0), (5.50, 0.44, "F4",  0.86, 0.0, 0.0),
        (6.00, 0.46, "G4",  0.92, g_sm, 0.0), (6.50, 1.38, "A4",  0.98, g_sm, -0.4 if ornamental else 0.0),
    ]
    return [(b0 + p, d, n, v, g, f) for p, d, n, v, g, f in raw]


def katibim_part_b(start_bar, ornamental=True, final_cadence=True):
    b0 = start_bar * 4.0
    g_sm = -1.0 if ornamental else 0.0
    raw = [
        (0.00, 0.44, "D4",  0.90, 0.0,  0.0), (0.50, 0.44, "E4",  0.88, 0.0, 0.0),
        (1.00, 0.44, "F4",  0.92, 0.0,  0.0), (1.50, 0.44, "G4",  0.94, 0.0, 0.0),
        (2.00, 0.23, "A4",  0.98, g_sm, 0.0), (2.25, 0.23, "Bb4", 0.94, 0.0, 0.0),
        (2.50, 0.23, "A4",  0.90, 0.0,  0.0), (2.75, 0.23, "G4",  0.88, 0.0, 0.0),
        (3.00, 0.23, "F4",  0.90, 0.0,  0.0), (3.25, 0.23, "E4",  0.86, 0.0, 0.0),
        (3.50, 0.46, "D4",  0.92, 0.0,  0.0),
        (4.00, 0.44, "E4",  0.92, 0.0,  0.0), (4.50, 0.44, "G4",  0.94, g_sm, 0.0),
        (5.00, 0.44, "F4",  0.90, 0.0,  0.0), (5.50, 0.44, "E4",  0.88, 0.0,  0.0),
        (6.00, 0.23, "E4",  0.88, 0.0,  0.0), (6.25, 0.23, "D4",  0.86, 0.0,  0.0),
        (6.50, 0.45, "C#4", 0.92, 0.0,  0.0),
    ]
    if final_cadence:
        raw.append((7.00, 0.95, "D4", 0.98, g_sm, -0.5 if ornamental else 0.0))
    else:
        raw.append((7.00, 0.46, "D4", 0.94, g_sm, 0.0))
        raw.append((7.50, 0.44, "E4", 0.84, 0.0,  0.0))
    return [(b0 + p, d, n, v, g, f) for p, d, n, v, g, f in raw]


def pair(fn, start_bar, ornamental=True):
    if fn is katibim_part_a:
        return fn(start_bar, ornamental) + fn(start_bar + 2, ornamental)
    return fn(start_bar, ornamental, final_cadence=False) + fn(start_bar + 2, ornamental, final_cadence=True)


def bar_profile(b):
    if b < 4 or b >= 44 or b in (4, 6, 16, 28, 30, 40, 42):
        return "Dm"
    if b in (5, 7, 17, 29, 31, 41, 43, 13, 15, 21, 23, 37, 39):
        return "A_to_Dm"
    if b in (8, 10, 18, 24, 26, 32, 34, 12, 14, 20, 22, 36, 38):
        return "Dm_Gm_Dm"
    return "Gm_to_Dm"


def dombra_duyek(s, b, energy=0.72, pan=-0.30, wet_send=0.16, dense=True):
    bt = b * s.bar
    prof = bar_profile(b)
    cells = [
        (0.00, 0.94, "down", False, 0.24), (0.50, 0.54, "up", True, 0.00),
        (0.75, 0.72, "down", False, 0.12), (1.00, 0.64, "up", True, 0.00),
        (1.50, 0.88, "down", False, 0.20), (2.00, 0.92, "down", False, 0.22),
        (2.50, 0.56, "up",   True,  0.00), (2.75, 0.74, "down", False, 0.12),
        (3.00, 0.86, "down", False, 0.18), (3.50, 0.68, "up", False, 0.08),
    ]
    if not dense:
        cells = [c for c in cells if c[0] in (0.00, 0.75, 1.50, 2.00, 3.00, 3.50)]
    for off, vm, dr, mut, tap in cells:
        if prof == "Dm":
            mn, dn = ("A3", "D3") if off not in (1.5, 3.0) else ("D4", "D3")
        elif prof == "A_to_Dm":
            mn, dn = (("E4", "A2") if off in (0.0, 1.5, 2.0) else ("A3", "A2")) if off < 3.0 else ("D4", "D3")
        elif prof == "Dm_Gm_Dm":
            mn, dn = (("D4", "G3") if off == 2.0 else ("Bb3", "G3")) if 2.0 <= off < 3.0 else (("A3", "D3") if off != 1.5 else ("D4", "D3"))
        else:
            mn, dn = (("D4", "G3") if off in (0.0, 1.5) else ("G3", "G3")) if off < 2.0 else (("A3", "D3") if off == 2.0 else ("D4", "D3"))
        s.lute_stroke(bt + off * s.beat, mn, dn, dur_sec=0.32 * s.beat, vel=vm * energy,
                      direction=dr, pan=pan, wet_send=wet_send, body_tap=tap * energy, muted=mut)


def dombra_lead(s, events, pan=-0.10, vel_scale=1.16, shimmer=0.25):
    for idx, (bp, bd, note, vel, _g, _f) in enumerate(events):
        bib = bp % 4.0
        midi_n = note_to_midi(note)
        dn = "A2" if midi_n in (61.0, 64.0) and bib >= 2.0 else "D3"
        dr = "up" if (bib % 0.5) == 0.25 or (idx % 2 == 1 and bd <= 0.25) else "down"
        tap = 0.22 if bib in (0.0, 2.0) else (0.12 if bib in (1.5, 3.0) else 0.0)
        s.lute_stroke(bp * s.beat, note, dn, dur_sec=max(0.15, bd * s.beat * 1.12),
                      vel=vel * vel_scale, direction=dr, pan=pan, wet_send=0.20,
                      body_tap=tap, shimmer=shimmer if bib in (0.0, 2.0) else 0.0)


def duyek_drums(s, b, intensity=0.80, fill_end=False, half_time=False, light=False):
    bt = b * s.bar
    if half_time:
        s.hit("bd_hard", bt, vel=0.90 * intensity, pan=0.0, wet_send=0.22)
        s.hit("fd_low", bt, vel=0.80 * intensity, pan=-0.12, wet_send=0.24)
        s.hit("fd_muted", bt + 1.5 * s.beat, vel=0.44 * intensity, pan=0.18, wet_send=0.22)
        s.hit("bd_soft", bt + 2.0 * s.beat, vel=0.72 * intensity, pan=0.0, wet_send=0.22)
        s.hit("fd_low", bt + 2.0 * s.beat, vel=0.70 * intensity, pan=0.12, wet_send=0.24)
        s.hit("fd_rim", bt + 3.0 * s.beat, vel=0.46 * intensity, pan=-0.20, wet_send=0.24)
        return
    if light:
        s.hit("bd_soft", bt, vel=0.58 * intensity, pan=0.0, wet_send=0.18)
        s.hit("fd_low", bt, vel=0.66 * intensity, pan=-0.10, wet_send=0.20)
        s.hit("fd_rim", bt + 1.5 * s.beat, vel=0.50 * intensity, pan=0.18, wet_send=0.20)
        s.hit("fd_low", bt + 2.0 * s.beat, vel=0.62 * intensity, pan=0.10, wet_send=0.20)
        s.hit("fd_rim", bt + 3.0 * s.beat, vel=0.52 * intensity, pan=-0.18, wet_send=0.20)
        if fill_end:
            for off, vv, pp in [(3.25, 0.52, 0.20), (3.50, 0.64, -0.18), (3.75, 0.78, 0.14)]:
                s.hit("fd_rim", bt + off * s.beat, vel=vv * intensity, pan=pp, wet_send=0.20, jitter_ms=3.0)
        return

    bd = "bd_hard" if intensity >= 0.82 else "bd_soft"
    s.hit(bd, bt, vel=0.92 * intensity)
    s.hit("bd_soft", bt + 0.75 * s.beat, vel=0.46 * intensity)
    s.hit(bd, bt + 2.0 * s.beat, vel=0.88 * intensity)
    s.hit("bd_soft", bt + 3.0 * s.beat, vel=0.54 * intensity)
    s.hit("fd_low", bt, vel=0.86 * intensity, pan=-0.16)
    s.hit("fd_muted", bt + 0.5 * s.beat, vel=0.42 * intensity, pan=0.18)
    s.hit("fd_rim", bt + 0.75 * s.beat, vel=0.54 * intensity, pan=-0.22)
    s.hit("fd_rim", bt + 1.5 * s.beat, vel=0.72 * intensity, pan=0.22)
    s.hit("fd_low", bt + 2.0 * s.beat, vel=0.84 * intensity, pan=-0.14)
    s.hit("fd_muted", bt + 2.5 * s.beat, vel=0.44 * intensity, pan=0.18)
    s.hit("fd_rim", bt + 3.0 * s.beat, vel=0.74 * intensity, pan=-0.20)
    if fill_end:
        s.hit("fd_rim", bt + 3.25 * s.beat, vel=0.66 * intensity, pan=0.24, jitter_ms=3.0)
        s.hit("fd_rim", bt + 3.50 * s.beat, vel=0.74 * intensity, pan=-0.24, jitter_ms=3.0)
        s.hit("fd_low", bt + 3.75 * s.beat, vel=0.88 * intensity, pan=0.10, jitter_ms=3.0)
        s.hit("bd_hard", bt + 3.75 * s.beat, vel=0.74 * intensity, pan=0.0, jitter_ms=3.0)
    else:
        s.hit("fd_muted", bt + 3.50 * s.beat, vel=0.52 * intensity, pan=0.20)
        s.hit("fd_rim", bt + 3.75 * s.beat, vel=0.56 * intensity, pan=-0.22)
    for bi in range(4):
        s.hit("shaker_d", bt + bi * s.beat, vel=0.32 * intensity, pan=0.44)
        s.hit("shaker_u", bt + (bi + 0.5) * s.beat, vel=0.22 * intensity, pan=-0.42)


def main():
    s = Session(bpm=96.0, bars=48, tail_sec=5.5, seed=18772026)

    # Ikh Khuur modal open-5th drone bed
    chords = [(0.0, 4.15 * s.bar, ["D2", "A2"], 0.62)]
    for b in range(4, 44):
        vel = 0.64 if b < 8 else (0.72 if b < 16 else (0.68 if b < 24 else (0.76 if b < 32 else 0.84)))
        p = bar_profile(b)
        if p == "Dm":
            chords.append((b * s.bar, 1.08 * s.bar, ["D2", "A2"], vel))
        elif p == "A_to_Dm":
            chords.append((b * s.bar, 0.78 * s.bar, ["A2", "E3"], vel * 0.96))
            chords.append(((b + 0.75) * s.bar, 0.34 * s.bar, ["D2", "A2"], vel * 1.04))
        elif p == "Dm_Gm_Dm":
            chords.append((b * s.bar, 0.56 * s.bar, ["D2", "A2"], vel))
            chords.append(((b + 0.50) * s.bar, 0.30 * s.bar, ["G2", "D3"], vel * 0.96))
            chords.append(((b + 0.75) * s.bar, 0.34 * s.bar, ["D2", "A2"], vel))
        else:
            chords.append((b * s.bar, 0.56 * s.bar, ["G2", "D3"], vel * 0.98))
            chords.append(((b + 0.50) * s.bar, 0.58 * s.bar, ["D2", "A2"], vel * 1.02))
    chords.append((44.0 * s.bar, 3.8 * s.bar, ["D2", "A2", "D3"], 0.68))
    s.drone("ikh_khuur", chords, wet_send=0.22, gain=0.55, attack=0.20, release=0.42)

    # Steppe wind & hooves
    s.ambient("ocean_wind", 0.0, 7.5 * s.bar, gain=0.13, pan=-0.30, fade_sec=1.6, wet_send=0.34)
    s.ambient("ocean_wind", 24.0 * s.bar, 4.2 * s.bar, gain=0.11, pan=0.28, fade_sec=0.8, wet_send=0.34)
    s.ambient("ocean_wind", 44.0 * s.bar, 4.0 * s.bar + 3.8, gain=0.14, pan=-0.24, fade_sec=2.0, wet_send=0.36)
    s.ambient("hooves_dirt", 12.0 * s.bar, 4.0 * s.bar, gain=0.12, pan=-0.46, fade_sec=0.45, wet_send=0.12)
    s.ambient("hooves_dirt", 12.0 * s.bar, 4.0 * s.bar, gain=0.10, pan=0.46, fade_sec=0.45, wet_send=0.12, offset_sec=1.6)
    s.ambient("hooves_dirt", 28.0 * s.bar, 16.0 * s.bar, gain=0.16, pan=-0.50, fade_sec=0.40, wet_send=0.12)
    s.ambient("hooves_dirt", 28.0 * s.bar, 16.0 * s.bar, gain=0.13, pan=0.50, fade_sec=0.40, wet_send=0.12, offset_sec=1.6)

    # ACT I (Bars 0..7): Dawn + Tsuur Aranağme × 2
    s.hit("ovoo_bell", 0.08, vel=0.38, pan=0.36, wet_send=0.44, jitter_ms=0.0)
    s.throat("v_karg_chest", 0.35, "D2", 6.2, vel=0.62, pan=0.0, wet_send=0.36, attack_sec=0.80, release_sec=1.3)
    for b in range(2, 8):
        dombra_duyek(s, b, energy=0.56 if b < 4 else 0.50, pan=-0.30, wet_send=0.22, dense=(b >= 6))
    s.phrase("tsuur", pair(katibim_aranagme, 4), pan=0.14, wet_send=0.36, gain=1.08, attack=0.022, release=0.12)
    duyek_drums(s, 6, intensity=0.58, light=True)
    duyek_drums(s, 7, intensity=0.72, light=True, fill_end=True)

    # ACT II (Bars 8..15): Full Groove Part A × 2 & Part B × 2
    for b in range(8, 16):
        dombra_duyek(s, b, energy=0.68 if b < 12 else 0.74, pan=-0.32)
        duyek_drums(s, b, intensity=0.78 if b < 12 else 0.84, fill_end=(b in (11, 15)))
    pa1 = pair(katibim_part_a, 8)
    s.phrase("morin_lead", pa1, pan=0.14, wet_send=0.28, gain=1.00)
    s.baritone_igil(pa1, pan=-0.16, gain=0.64, octave_shift=-1)
    pb1 = pair(katibim_part_b, 12)
    s.phrase("morin_lead", pb1, pan=0.16, wet_send=0.26, gain=1.02)
    s.phrase("kobyz", pb1, pan=-0.16, wet_send=0.22, gain=0.56)
    s.baritone_igil(pb1, pan=0.0, gain=0.66, octave_shift=-1)
    for b in range(12, 16):
        pat = [(0.0, 1.0), (1.5, 0.76), (3.0, 0.84)] if b in (12, 14) else [(3.0, 0.94), (3.5, 0.66)]
        for off, vm in pat:
            s.hit("khomus_d2", b * s.bar + off * s.beat, vel=0.44 * vm, pan=0.34, wet_send=0.18)

    # ACT III (Bars 16..23): Solo Dombra Showcase + Tsuur/Kobyz Call-Response
    dombra_lead(s, katibim_aranagme(16, ornamental=False) + katibim_part_a(18, ornamental=False), pan=-0.10)
    for b in range(16, 20):
        dombra_duyek(s, b, energy=0.40, pan=0.38, wet_send=0.18)
        duyek_drums(s, b, intensity=0.76, fill_end=(b == 19))
        pat = [(0.0, 1.0), (0.75, 0.72), (1.5, 0.82), (2.0, 0.92), (3.0, 0.80)] if b in (16, 18) else [(2.0, 0.78), (3.0, 0.92), (3.5, 0.68)]
        for off, vm in pat:
            s.hit("khomus_d2", b * s.bar + off * s.beat, vel=0.48 * vm, pan=0.16, wet_send=0.18)

    s.phrase("tsuur", katibim_part_b(20, final_cadence=False), pan=0.22, wet_send=0.32, gain=1.10)
    pb_join = katibim_part_b(22, final_cadence=True)
    s.phrase("morin_lead", pb_join, pan=-0.16, wet_send=0.26, gain=0.98)
    s.phrase("kobyz", pb_join, pan=0.18, wet_send=0.24, gain=0.78)
    s.phrase("tsuur", pb_join, pan=0.28, wet_send=0.32, gain=0.72)
    s.baritone_igil(pair(katibim_part_b, 20), pan=0.0, gain=0.58, octave_shift=-1)
    for b in range(20, 24):
        dombra_duyek(s, b, energy=0.72, pan=-0.32)
        duyek_drums(s, b, intensity=0.84, fill_end=(b == 23))

    # ACT IV (Bars 24..31): Half-time Twilight Throat Drop + Build-up
    for b in range(24, 28):
        duyek_drums(s, b, intensity=0.90, half_time=True)
        mn, dn = ("D4", "G3") if b in (25, 27) else ("A3", "D3")
        s.lute_stroke(b * s.bar, mn, dn, dur_sec=1.6 * s.beat, vel=0.74, pan=-0.26, wet_send=0.28, body_tap=0.22)
        s.lute_stroke(b * s.bar + 2.0 * s.beat, mn, dn, dur_sec=1.4 * s.beat, vel=0.66, pan=-0.26, wet_send=0.28, body_tap=0.14)
    s.throat("v_karg_battle", 24.0 * s.bar, "D2", 5.6, vel=0.84, pan=0.0, wet_send=0.30, attack_sec=0.35, release_sec=1.2)
    s.throat("v_khoomei_d4",  24.5 * s.bar, "D4", 4.8, vel=0.48, pan=0.30, wet_send=0.40, attack_sec=0.80, release_sec=1.2)
    s.throat("v_karg_silky",  26.0 * s.bar, "A2", 5.2, vel=0.70, pan=-0.16, wet_send=0.36, attack_sec=0.55, release_sec=1.2)
    twilight = [
        (24*4+0.0, 1.0, "D4", 0.80, 0.0, 0.0), (24*4+1.0, 2.6, "A4", 0.88, -2.0, -0.3),
        (25*4+0.0, 1.0, "Bb4", 0.86, -1.0, 0.0), (25*4+1.0, 1.0, "A4", 0.82, 0.0, 0.0),
        (25*4+2.0, 1.8, "C5", 0.90, -1.0, -0.3), (26*4+0.0, 1.8, "A4", 0.88, 1.0, 0.0),
        (26*4+2.0, 1.0, "G4", 0.84, 0.0, 0.0), (26*4+3.0, 1.0, "F4", 0.82, 0.0, 0.0),
        (27*4+0.0, 1.2, "G4", 0.86, -1.0, 0.0), (27*4+1.25, 2.4, "A4", 0.90, -1.0, -0.5),
    ]
    s.phrase("kobyz", twilight, pan=0.22, wet_send=0.38, gain=0.74, attack=0.10, release=0.32, vib_hz=4.5, vib_cents=14.0)

    for i, b in enumerate(range(28, 32)):
        cresc = 0.72 + 0.09 * i
        dombra_duyek(s, b, energy=cresc * 0.85, pan=-0.30, wet_send=0.14)
        dombra_duyek(s, b, energy=cresc * 0.60, pan=0.32, wet_send=0.16)
        duyek_drums(s, b, intensity=cresc, fill_end=(b == 31))
        for off, vm in [(0.0, 1.0), (1.5, 0.80), (2.0, 0.92), (3.0, 0.88)]:
            s.hit("khomus_d2", b * s.bar + off * s.beat, vel=0.44 * cresc * vm, pan=0.0, wet_send=0.16)
    ab = pair(katibim_aranagme, 28)
    s.phrase("kobyz", ab, pan=0.20, wet_send=0.24, gain=0.84, attack=0.018, release=0.09)
    s.phrase("morin_lead", [e for e in ab if e[0] >= 30 * 4.0], pan=-0.18, wet_send=0.26, gain=0.88)
    for sub in [3.0, 3.25, 3.50, 3.75]:
        s.hit("bd_hard", 31 * s.bar + sub * s.beat, vel=0.86 + 0.04 * (sub - 3.0) * 4, jitter_ms=2.0)

    # ACT V (Bars 32..43): Full Silk Road Steppe Climax!
    for b in range(32, 44):
        fin = b >= 40
        e = 0.78 if fin else 0.74
        dombra_duyek(s, b, energy=e, pan=-0.36, wet_send=0.14)
        dombra_duyek(s, b, energy=e * 0.62, pan=0.38, wet_send=0.16)
        duyek_drums(s, b, intensity=0.92 if fin else 0.88, fill_end=(b in (35, 39, 43)))
        pat = [(0.0, 1.0), (1.5, 0.80), (2.0, 0.92), (3.0, 0.86)] if bar_profile(b) in ("Dm", "Dm_Gm_Dm") else [(3.0, 0.94), (3.5, 0.76)]
        for off, vm in pat:
            s.hit("khomus_d2", b * s.bar + off * s.beat, vel=0.44 * vm, pan=0.0, wet_send=0.16)

    for start_b, fn, m_g, k_g, t_g in [(32, katibim_part_a, 1.04, 0.84, 0.72),
                                       (36, katibim_part_b, 1.06, 0.86, 0.76),
                                       (40, katibim_aranagme, 1.06, 0.88, 0.80)]:
        ev = pair(fn, start_b)
        s.phrase("morin_lead", ev, pan=0.18, wet_send=0.24, gain=m_g, attack=0.018, release=0.10)
        s.phrase("kobyz",      ev, pan=-0.18, wet_send=0.22, gain=k_g, attack=0.018, release=0.09)
        s.phrase("tsuur",      ev, pan=0.30 if start_b != 36 else -0.30, wet_send=0.30, gain=t_g)
        s.baritone_igil(ev, pan=0.0, gain=0.74, octave_shift=-1)
    dombra_lead(s, pair(katibim_aranagme, 40, ornamental=False), pan=0.0, vel_scale=0.80, shimmer=0.24)
    s.throat("v_sygyt_d3",   34.0 * s.bar, "D3", 4.6, vel=0.50, pan=0.36, wet_send=0.34, attack_sec=0.55, release_sec=1.0)
    s.throat("v_karg_swell", 36.0 * s.bar, "D2", 5.8, vel=0.78, pan=0.0,  wet_send=0.26, attack_sec=0.50, release_sec=1.1)
    for sub, vv in [(3.0, 0.85), (3.25, 0.78), (3.5, 0.90), (3.75, 0.96)]:
        s.hit("fd_low", 43 * s.bar + sub * s.beat, vel=vv, pan=-0.12 if sub in (3.0, 3.5) else 0.12, jitter_ms=2.0)

    # OUTRO (Bars 44..47): Slam + Ritardando Solo Dombra Cadence
    t44 = 44.0 * s.bar
    s.hit("bd_hard", t44, vel=1.00, jitter_ms=0.0)
    s.hit("fd_low", t44, vel=0.95, pan=-0.12, jitter_ms=0.0)
    s.hit("ovoo_bell", t44, vel=0.52, pan=0.34, wet_send=0.46, jitter_ms=0.0)
    s.lute_stroke(t44, "D4", "D3", dur_sec=2.4 * s.beat, vel=0.96, pan=-0.20, wet_send=0.30, body_tap=0.30)
    s.phrase("morin_lead", [(44 * 4.0, 2.8, "D4", 0.86, 2.0, -0.5)], pan=0.22, wet_send=0.36, gain=0.82, attack=0.035, release=0.80)

    for off, mn, dn, dur_s, vv, dr in [
        (2.60, "E4",  "A2", 0.50, 0.86, "down"), (3.15, "G4", "A2", 0.52, 0.88, "up"),
        (3.75, "F4",  "A2", 0.55, 0.84, "down"), (4.40, "E4", "A2", 0.58, 0.82, "up"),
        (5.10, "D4",  "A2", 0.56, 0.82, "down"), (5.80, "C#4", "A2", 0.78, 0.86, "up"),
        (6.85, "D4",  "D3", 2.40, 0.98, "down"),
    ]:
        s.lute_stroke(t44 + off * s.beat, mn, dn, dur_sec=dur_s, vel=vv, direction=dr,
                      pan=-0.12, wet_send=0.28, body_tap=0.24 if mn == "D4" and dn == "D3" else 0.08)
    t_end = t44 + 6.85 * s.beat
    s.hit("fd_low", t_end, vel=0.68, pan=0.08, wet_send=0.26, jitter_ms=0.0)
    s.hit("khomus_d2", t_end + 0.05, vel=0.56, pan=0.22, wet_send=0.26, jitter_ms=0.0)

    res = s.export(
        os.path.join(ROOT, "renders", "katibim_nomadic"),
        ir="ir_steppe", target_lufs=-15.0, ceiling_db=-1.2,
        master_eq=dict(hp_hz=34.0, low_shelf=(105.0, +1.8), bells=[(280.0, 1.2, -1.8), (2800.0, 1.5, +1.0)], high_shelf=(6200.0, +1.0)),
    )
    print("[katibim_nomadic] Outputs:", res["outputs"])
    print("[katibim_nomadic] QC:", res["qc"])


if __name__ == "__main__":
    main()
