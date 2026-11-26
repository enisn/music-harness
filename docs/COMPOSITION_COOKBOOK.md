# Composition, Mixing & DSP Cookbook

Proven techniques distilled from `steppe-kings-soundtrack`, `nomadic-drunken-sailor`, and `nomadic-katibim`.

---

## 1. Arrangement Architecture (The 5-Act Formula)

For standalone 1:45–2:15 instrumental pieces, avoid static repetition by structuring 48 bars into 5 distinct acts:

1. **Act I — Dawn / Intro (Bars 0–7):** Atmosphere (wind/bell/breath) + foundation drone + sparse solo statement of the main theme (e.g. `tsuur` or warm lute). Drums enter softly at bar 6 with a turnaround fill at bar 7.
2. **Act II — Full Groove (Bars 8–15):** Rhythm section locks in. Lead instrument (`morin_lead` + octave-below `baritone_igil`) carries Theme A & Theme B. Subtle secondary color (`khomus_d2`, hooves) enters on the chorus.
3. **Act III — Virtuoso Breakdown & Call-Response (Bars 16–23):** Pull bowed leads back for 4 bars so a rhythmic/plucked lead (`dombra_tokpe` + `khomus`) takes center stage; follow with 4 bars of instrument call-and-response (`tsuur` vs `kobyz`).
4. **Act IV — Half-Time Breath & Build-up (Bars 24–31):** Drop drums to half-time war drum heartbeat + featured natural vocal/throat breaths + slow stretched melody echo (bars 24–27), then a 4-bar accelerating crescendo with rising melody & bar 31 drum roll (bars 28–31).
5. **Act V — Full Climax & Playful Outro (Bars 32–47):** Full ensemble at maximum energy (bars 32–43), huge unison slam on Bar 44 Beat 1, then a charming slowing-down (*ritardando*) solo tag resolving cleanly into silence/wind tail!

---

## 2. Lead / Accompaniment Separation (Avoid Buried Melodies!)

- **Give leads their own register & pan pocket**:
  - When `morin_lead` or `tsuur` sings at `A4..D5` (pan `+0.14..+0.20`), keep rhythm `dombra_tokpe` panned opposite (`-0.30`) at moderate energy (`0.68–0.74`).
  - Double leads an octave below with `s.baritone_igil(..., octave_shift=-1, gain=0.64)` for chest weight without cluttering the upper midrange.
- **Keep bass foundations open**:
  - Open fifths (`["D2", "A2"]`, `["C2", "G2"]`, `["G2", "D3"]`, `["A2", "E3"]`) on `ikh_khuur` sound huge, clean, and modal (zero muddy low-mid thirds).
- **Master EQ sweet spot**:
  ```python
  master_eq = dict(
      hp_hz=34.0,
      low_shelf=(105.0, +1.8),
      bells=[(280.0, 1.2, -1.8), (2800.0, 1.5, +1.0)],
      high_shelf=(6200.0, +1.0),
  )
  ```
  Carving `-1.8 dB` around `260–300 Hz` removes boxiness when drums, cello drones, and lutes all play together.

---

## 3. Crisp Articulation vs Expressive Legato

- **Fast rhythmic phrases (96–112 BPM, 16th-note gallops / folk ornaments):**
  - Trim note durations slightly (`0.19–0.23` beats for 16ths, `0.38–0.44` beats for 8ths) so repeated pitches separate cleanly!
  - Tight attacks & releases: `attack=0.018..0.022`, `release=0.09..0.11`, `jitter_ms=3.5`.
  - Apply portamento glides (`-1.0` to `-2.0` semitones) ONLY on accented starts or sustained notes — keep fast 16ths clean (`glide=0.0`).
- **Slow lyrical / pastoral phrases (68–76 BPM):**
  - Longer attacks & decays: `attack=0.12..0.20`, `release=0.35..0.55`, `vib_hz=4.5..5.0`, `vib_cents=10..14`.

---

## 4. Seamless Game Loops (`seamless=True`)

When composing adaptive stems or looping background cues for games:
- Construct `Session(bpm=72.0, bars=32, seamless=True)`.
- Every bus add, FFT room convolution (`convolve_stereo(..., circular=True)`), FFT EQ (`eq_fft(..., circular=True)`), and lookahead peak limiter (`circular_lookahead_limiter(..., circular=True)`) wraps mathematically modulo exact buffer length `N`.
- Verify with `python3 -m harness qc renders/my_loop.ogg` that `seam_jump < 0.002` and `duration_sec` matches exact bar math!

---

## 5. Natural Vocal & Throat Singing Rules ("Sacred Spice")

- Keep natural throat singing to ~10–20% duty cycle in balanced instrumental cues so every entrance hits with emotional gravity.
- Never loop a human breath phrase past its natural duration; use distinct slices (`v_karg_chest`, `v_karg_swell`, `v_karg_silky`, `v_cave_p2`, `v_cave_p3`, `v_khoomei_d4`, `v_sygyt_d3`).
- Never shift vocal samples upward more than `+2.25` semitones (`NaturalPhraseVoice` enforces this automatically).
