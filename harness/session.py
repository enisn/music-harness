"""
High-level Session API for composing and mastering tracks cleanly with music-harness.
"""

import numpy as np
from . import dsp
from .library import InstrumentBank

SR = dsp.SR


class Session:
    """
    A complete stereo composition & mastering workspace.

    Example:
        s = Session(bpm=96.0, bars=16, tail_sec=4.0, seed=42)
        s.drone("ikh_khuur", [(0.0, 16 * s.bar, ["D2", "A2"], 0.65)])
        s.phrase("tsuur", [(0.0, 1.0, "D4", 0.9, 0.0, 0.0), ...])
        result = s.export("renders/my_track", ir="ir_steppe", target_lufs=-15.0)
    """

    def __init__(self, bpm=100.0, bars=32, beats_per_bar=4.0, tail_sec=4.5,
                 seamless=False, seed=2026, bank=None):
        self.bpm = float(bpm)
        self.beats_per_bar = float(beats_per_bar)
        self.beat = 60.0 / self.bpm
        self.bar = self.beats_per_bar * self.beat
        self.bars = int(bars)
        self.seamless = bool(seamless)
        self.tail_sec = 0.0 if self.seamless else float(tail_sec)
        self.total_sec = self.bars * self.bar + self.tail_sec
        self.n_samples = int(round(self.total_sec * SR))
        self.rng = np.random.default_rng(seed)
        self.bank = bank or InstrumentBank()
        self.dry = np.zeros((self.n_samples, 2), dtype=np.float64)
        self.wet = np.zeros((self.n_samples, 2), dtype=np.float64)

    def _add(self, clip, start_sec, pan=0.0, gain=1.0, wet_send=0.22):
        p = dsp.pan_stereo(clip, pan)
        dsp.add_to_bus(self.dry, p, start_sec, gain, wrap=self.seamless)
        if wet_send > 1e-4:
            dsp.add_to_bus(self.wet, p, start_sec, gain * wet_send, wrap=self.seamless)

    def phrase(
        self, inst_id, events, pan=0.16, wet_send=0.28, gain=0.80,
        attack=0.022, release=0.11, vib_hz=5.0, vib_cents=11.0,
        jitter_ms=3.5, octave_shift=0,
    ):
        """
        Render a melody phrase on any MultiSampler instrument.
        events: list of (beat_pos, dur_beats, note, vel[, glide_semi[, end_fall_semi]])
        """
        sampler = self.bank[inst_id]
        for ev in events:
            b_pos, b_dur, note, vel = ev[0], ev[1], ev[2], ev[3]
            glide = ev[4] if len(ev) > 4 else 0.0
            fall = ev[5] if len(ev) > 5 else 0.0
            midi_n = dsp.note_to_midi(note) + 12.0 * octave_shift
            t0 = b_pos * self.beat + self.rng.uniform(-jitter_ms, jitter_ms) * 0.001
            d = b_dur * self.beat
            atk = min(attack, d * 0.18)
            rel = min(release, max(0.045, d * 0.34))
            g_sec = min(0.085, max(0.028, d * 0.22)) if abs(glide) > 0.01 else 0.0
            f_sec = min(0.11, d * 0.26) if abs(fall) > 0.01 else 0.0
            vh = vib_hz if d >= 0.40 else 0.0
            vc = vib_cents if d >= 0.40 else 0.0
            clip = sampler.render_note(
                midi_n, dur_sec=d, vel=vel * gain,
                attack_sec=atk, release_sec=rel,
                glide_from_semi=glide, glide_sec=g_sec,
                end_fall_semi=fall, end_fall_sec=f_sec,
                vib_hz=vh, vib_cents=vc, vib_delay=0.35,
                swell_peak_pos=0.42 if d >= 0.45 else None,
            )
            self._add(clip, t0, pan=pan, gain=1.0, wet_send=wet_send)

    def baritone_igil(
        self, events, pan=-0.16, wet_send=0.26, gain=0.68,
        attack=0.028, release=0.12, vib_hz=4.4, vib_cents=9.0, octave_shift=0,
    ):
        """Composite baritone Morin Khuur / Igil voice (cello body + erhu horsehair bow grit)."""
        self.phrase("igil_body", events, pan=pan, wet_send=wet_send, gain=gain * 0.64,
                    attack=attack, release=release, vib_hz=vib_hz, vib_cents=vib_cents * 0.7,
                    octave_shift=octave_shift)
        self.phrase("igil_bow_grit", events, pan=pan + 0.05, wet_send=wet_send * 1.05, gain=gain * 0.50,
                    attack=attack * 1.1, release=release * 0.9, vib_hz=vib_hz, vib_cents=vib_cents,
                    octave_shift=octave_shift)

    def lute_stroke(
        self, t_sec, mel_note, drone_note="D3", dur_sec=0.40, vel=0.75,
        direction="down", pan=-0.28, wet_send=0.18, inst_id="dombra_tokpe",
        body_tap=0.0, muted=False, shimmer=0.0,
    ):
        """Authentic 2-string strummed lute stroke (open drone + melody roll + wood knock)."""
        sampler = self.bank[inst_id]
        t0 = t_sec + self.rng.uniform(-0.006, 0.006)
        roll = self.rng.uniform(0.006, 0.011)
        if muted:
            damp, rel = 0.075, 0.04
        elif inst_id == "dombra_tokpe":
            damp, rel = min(0.32, max(0.14, dur_sec * 0.90)), 0.09
        else:
            damp, rel = min(0.95, max(0.28, dur_sec * 1.05)), 0.14

        t_m = t0 + (roll if direction == "down" else 0.0)
        t_d = t0 + (0.0 if direction == "down" else roll)
        m_vel = vel * (1.0 if direction == "down" else 0.82) * (0.65 if muted else 1.0)
        mc = sampler.render_note(mel_note, dur_sec=max(0.08, dur_sec), vel=m_vel,
                                 attack_sec=0.004, release_sec=rel, dampen_tau=damp)
        self._add(mc, t_m, pan=pan, gain=1.0, wet_send=wet_send)

        if shimmer > 0.01 and not muted:
            sc = self.bank["strumstick"].render_note(
                mel_note, dur_sec=max(0.12, dur_sec * 0.85), vel=vel * shimmer,
                attack_sec=0.004, release_sec=0.10, dampen_tau=0.28,
            )
            self._add(sc, t_m, pan=pan + 0.05, gain=1.0, wet_send=wet_send * 0.85)

        if drone_note is not None:
            d_vel = vel * (0.66 if direction == "down" else 0.44) * (0.62 if muted else 1.0)
            dc = sampler.render_note(drone_note, dur_sec=max(0.10, dur_sec), vel=d_vel,
                                     attack_sec=0.004, release_sec=rel, dampen_tau=damp * 1.15)
            self._add(dc, t_d, pan=pan - 0.05, gain=1.0, wet_send=wet_send * 0.9)

        if body_tap > 0.01:
            self.hit("wood_tap", t0, vel=body_tap * vel, pan=pan + 0.04, wet_send=0.14, jitter_ms=0.0)

    def hit(self, kit_id, t_sec, vel=0.75, pan=0.0, wet_send=0.15, jitter_ms=4.0):
        """Trigger a round-robin stereo one-shot hit from any HitKit."""
        clip = self.bank[kit_id].pick(self.rng)
        t0 = t_sec + (self.rng.uniform(-jitter_ms, jitter_ms) * 0.001 if jitter_ms > 0 else 0.0)
        g = vel * self.rng.uniform(0.93, 1.07)
        self._add(clip, t0, pan=pan, gain=g, wet_send=wet_send)

    def drone(self, inst_id, chords, pan=0.0, wet_send=0.22, gain=0.55, attack=0.30, release=0.55):
        """
        Render a sustained bowed/wind drone bed.
        chords: list of (start_sec, dur_sec, [notes], vel)
        """
        sampler = self.bank[inst_id]
        for start_s, dur_s, notes, vel in chords:
            for idx, n in enumerate(notes):
                sub_pan = pan + ((-0.12 if idx % 2 == 0 else 0.12) if len(notes) > 1 else 0.0)
                clip = sampler.render_note(
                    n, dur_sec=dur_s, vel=vel * gain,
                    attack_sec=attack, release_sec=release, swell_peak_pos=0.45,
                )
                self._add(clip, start_s, pan=sub_pan, gain=1.0, wet_send=wet_send)

    def throat(
        self, voice_id, start_sec, target_note, dur_sec,
        vel=0.68, pan=0.0, wet_send=0.34, attack_sec=0.65, release_sec=1.2,
    ):
        """Place a natural non-looped vocal/throat phrase with pitch-shift guardrail."""
        clip = self.bank[voice_id].render(
            target_note, dur_sec=dur_sec, vel=vel, attack_sec=attack_sec, release_sec=release_sec
        )
        self._add(clip, start_sec, pan=pan, gain=1.0, wet_send=wet_send)

    def ambient(self, bed_id, start_sec, dur_sec, gain=0.13, pan=0.0, fade_sec=0.8, wet_send=0.20, offset_sec=0.0):
        """Place a seamless crossfade-tiled stereo ambient bed."""
        clip = self.bank[bed_id].render(dur_sec, fade_sec=fade_sec, offset_sec=offset_sec)
        self._add(clip, start_sec, pan=pan, gain=gain, wet_send=wet_send)

    def export(
        self, out_base_path, ir="ir_steppe", target_lufs=-15.0, ceiling_db=-1.2,
        master_eq=None, fade_out_sec=2.0, formats=("wav", "ogg", "mp3"),
    ):
        """Master (shared IR reverb + EQ + LUFS + lookahead limiter) and export."""
        ir_buf = self.bank[ir] if isinstance(ir, str) else ir
        return dsp.master_and_export(
            self.dry, self.wet, ir_buf, out_base_path,
            target_lufs=target_lufs, ceiling_db=ceiling_db,
            seamless=self.seamless, master_eq=master_eq,
            fade_out_sec=fade_out_sec, formats=formats,
        )
