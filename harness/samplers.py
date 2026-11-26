"""
Acoustic sample-articulated instrument classes for music-harness:
  - MultiSampler       : chromatic multi-zone instrument with glides, vibrato, swells, damping
  - HitKit             : round-robin stereo percussion / tuned jaw harp hits
  - NaturalPhraseVoice : non-looped vocal/throat phrase with pitch-shift guardrails
  - AmbientBed         : seamless crossfade-tiled environmental texture
"""

import math
import numpy as np
from . import dsp

SR = dsp.SR


class MultiSampler:
    """Zone-aware real acoustic multisampler with continuous pitch glides & organic shaping."""

    def __init__(self, zones, trim_thresh=0.05, norm_rms=0.18, eq_kwargs=None, sustain_loop=False):
        self.zones = []
        for midi_val, path in zones:
            wav = dsp.load_audio_stereo(path, trim_onset_thresh=trim_thresh)
            if eq_kwargs:
                wav = dsp.eq_fft(wav, **eq_kwargs)
            s0 = min(int(0.05 * SR), len(wav) // 4)
            s1 = min(s0 + int(1.2 * SR), len(wav))
            rms = math.sqrt(float(np.mean(wav[s0:s1] ** 2)) + 1e-12)
            wav = wav * (norm_rms / rms)
            self.zones.append((float(midi_val), wav))
        self.zones.sort(key=lambda z: z[0])
        self.sustain_loop = sustain_loop

    def render_note(
        self, midi_target, dur_sec, vel=0.8,
        attack_sec=0.012, release_sec=0.18,
        glide_from_semi=0.0, glide_sec=0.12,
        end_fall_semi=0.0, end_fall_sec=0.10,
        vib_hz=0.0, vib_cents=0.0, vib_delay=0.35,
        swell_peak_pos=None, dampen_tau=None,
    ):
        midi_target = dsp.note_to_midi(midi_target)
        best_midi, best_wav = min(
            self.zones,
            key=lambda z: abs(z[0] - midi_target) + (0.35 if midi_target > z[0] + 2 else 0.0),
        )
        total_sec = dur_sec + release_sec
        L = max(64, int(round(total_sec * SR)))
        base_ratio = 2.0 ** ((midi_target - best_midi) / 12.0)

        t = np.arange(L, dtype=np.float64) / SR
        semi_mod = np.zeros(L, dtype=np.float64)

        if abs(glide_from_semi) > 1e-3 and glide_sec > 0.005:
            g_n = min(L, int(glide_sec * SR))
            gt = np.linspace(0.0, 1.0, g_n)
            semi_mod[:g_n] += glide_from_semi * ((1.0 - gt) ** 2.2)

        if abs(end_fall_semi) > 1e-3 and end_fall_sec > 0.01:
            fn = min(L, int(end_fall_sec * SR))
            f0 = max(0, int(dur_sec * SR) - fn)
            f1 = min(L, f0 + fn)
            ft = np.linspace(0.0, 1.0, f1 - f0)
            semi_mod[f0:f1] += end_fall_semi * (ft ** 2.0)
            if f1 < L:
                semi_mod[f1:] += end_fall_semi

        if vib_hz > 0.0 and vib_cents > 0.0:
            v_ramp = np.clip((t - dur_sec * vib_delay) / max(0.18, dur_sec * 0.25), 0.0, 1.0)
            semi_mod += (vib_cents / 100.0) * v_ramp * np.sin(2.0 * math.pi * vib_hz * t)

        ratio_curve = base_ratio * (2.0 ** (semi_mod / 12.0))
        needed_src = int(np.sum(ratio_curve)) + 16
        src = best_wav
        if self.sustain_loop and needed_src > len(src) - 16:
            src = dsp.extend_sustain_loop(src, needed_src + 1024)

        audio = dsp.resample_pitch_curve(src, ratio_curve)

        env = np.ones(L, dtype=np.float64)
        a_n = min(L, max(8, int(attack_sec * SR)))
        env[:a_n] = np.sin(np.linspace(0.0, 0.5 * math.pi, a_n)) ** 1.3

        if swell_peak_pos is not None:
            pk_t = max(attack_sec + 0.05, dur_sec * swell_peak_pos)
            arc = np.where(
                t < pk_t,
                0.68 + 0.32 * np.sin(np.clip(t / pk_t, 0.0, 1.0) * 0.5 * math.pi),
                0.72 + 0.28 * np.cos(np.clip((t - pk_t) / max(0.08, dur_sec - pk_t), 0.0, 1.0) * 0.5 * math.pi),
            )
            env *= arc

        if dampen_tau is not None:
            env *= np.exp(-t / dampen_tau)

        r_start = min(L, int(dur_sec * SR))
        r_len = L - r_start
        if r_len > 4:
            env[r_start:] *= np.cos(np.linspace(0.0, 0.5 * math.pi, r_len)) ** 1.4

        return audio * (env * (vel ** 1.25))[:, None]


class HitKit:
    """Round-robin stereo one-shot kit (percussion, bells, tuned jaw harps)."""

    def __init__(self, paths, norm_pk=0.80, eq_kwargs=None, pitch_ratio=1.0, max_sec=None, decay_tau=None):
        self.hits = []
        max_n = int(max_sec * SR) if max_sec else None
        for p in paths:
            w = dsp.load_audio_stereo(p, trim_onset_thresh=0.04)
            if abs(pitch_ratio - 1.0) > 1e-4:
                L_out = max(64, int(len(w) / pitch_ratio))
                if max_n:
                    L_out = min(L_out, max_n)
                w = dsp.resample_pitch_curve(w, np.full(L_out, pitch_ratio, dtype=np.float64))
            elif max_n and len(w) > max_n:
                w = w[:max_n].copy()

            if decay_tau is not None:
                n = len(w)
                t = np.arange(n, dtype=np.float64) / SR
                env = np.exp(-t / decay_tau)
                tail = min(int(0.09 * SR), n // 2)
                env[-tail:] *= np.cos(np.linspace(0.0, 0.5 * math.pi, tail))
                w = w * env[:, None]

            if eq_kwargs:
                w = dsp.eq_fft(w, **eq_kwargs)
            pk = float(np.max(np.abs(w))) + 1e-12
            self.hits.append(w * (norm_pk / pk))

    def pick(self, rng):
        return self.hits[int(rng.integers(0, len(self.hits)))]


class NaturalPhraseVoice:
    """
    Natural non-looped vocal/throat phrase slice.
    Enforces a strict upward pitch-shift guardrail (<= +2.25 semitones) to prevent
    chipmunk/formant artifacts.
    """

    def __init__(self, path, start_sec, end_sec, native_midi, norm_rms=0.22, eq_kwargs=None):
        raw = dsp.load_audio_stereo(path, trim_onset_thresh=0.0)
        s0 = max(0, int(start_sec * SR))
        s1 = min(len(raw), int(end_sec * SR)) if end_sec else len(raw)
        seg = raw[s0:s1].copy()
        if eq_kwargs:
            seg = dsp.eq_fft(seg, **eq_kwargs)
        rms = math.sqrt(float(np.mean(seg ** 2)) + 1e-12)
        self.wav = seg * (norm_rms / rms)
        self.native_midi = float(native_midi)

    def render(self, target_midi, dur_sec, vel=0.75, attack_sec=0.8, release_sec=1.2):
        target_midi = dsp.note_to_midi(target_midi)
        semi = target_midi - self.native_midi
        if semi > 2.25:
            raise ValueError(
                f"Refusing upward vocal pitch shift of {semi:+.2f} semitones "
                f"(target={target_midi}, native={self.native_midi}). Choose a closer voice or pitch down!"
            )
        ratio = 2.0 ** (semi / 12.0)
        max_avail_sec = (len(self.wav) - 16) / (SR * ratio)
        actual_total = min(dur_sec + release_sec, max_avail_sec)
        L = max(64, int(round(actual_total * SR)))
        audio = dsp.resample_pitch_curve(self.wav, np.full(L, ratio, dtype=np.float64))

        env = np.ones(L, dtype=np.float64)
        a_n = min(L // 2, max(16, int(attack_sec * SR)))
        r_n = min(L // 2, max(16, int(release_sec * SR)))
        env[:a_n] = np.sin(np.linspace(0.0, 0.5 * math.pi, a_n)) ** 1.25
        env[-r_n:] = np.cos(np.linspace(0.0, 0.5 * math.pi, r_n)) ** 1.35
        return audio * (env * vel)[:, None]


class AmbientBed:
    """Seamless stereo ambient bed (wind, hooves, rain, etc.)."""

    def __init__(self, path, norm_rms=0.14, eq_kwargs=None, start_sec=None, end_sec=None):
        raw = dsp.load_audio_stereo(path, trim_onset_thresh=0.0)
        if start_sec is not None or end_sec is not None:
            s0 = int((start_sec or 0.0) * SR)
            s1 = int(end_sec * SR) if end_sec is not None else len(raw)
            raw = raw[s0:s1].copy()
        if eq_kwargs:
            raw = dsp.eq_fft(raw, **eq_kwargs)
        rms = math.sqrt(float(np.mean(raw ** 2)) + 1e-12)
        self.wav = raw * (norm_rms / rms)

    def render(self, dur_sec, fade_sec=0.6, offset_sec=0.0):
        n = int(round(dur_sec * SR))
        if n < 32:
            return np.zeros((0, 2), dtype=np.float64)
        src = self.wav
        if offset_sec > 0.0:
            off = int(offset_sec * SR) % len(src)
            src = np.concatenate([src[off:], src[:off]], axis=0)
        out = dsp.extend_sustain_loop(src, n, 0.15, 0.85)
        f = min(int(fade_sec * SR), n // 3)
        if f > 8:
            env = np.ones(n, dtype=np.float64)
            env[:f] = np.sin(np.linspace(0.0, 0.5 * math.pi, f))
            env[-f:] = np.cos(np.linspace(0.0, 0.5 * math.pi, f))
            out *= env[:, None]
        return out
