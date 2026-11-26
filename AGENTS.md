# AGENTS.md — AI Agent Operating Manual for `music-harness`

This repository is a self-contained, real-instrument acoustic music production harness designed for AI coding agents and composers. Every built-in instrument is **100% CC0 1.0 (Public Domain)**, pitch-calibrated to A=440 Hz, and rendered with pure NumPy + `ffmpeg` (zero DAWs, zero SoundFonts required, zero AI-generated audio artifacts).

---

## 1. Quick Orientation Commands

Always start by checking prerequisites and available instruments. This harness does **not** use LMMS, any other DAW, SoundFonts or MIDI synths — do not install or drive them. Everything is Python (NumPy) plus the `ffmpeg` CLI.

```bash
python3 -m harness doctor                     # Check Python 3.10+, numpy, ffmpeg + libvorbis/libmp3lame/ebur128
python3 -m harness list                       # Inspect all built-in + custom instruments
python3 -m harness verify                     # Verify all instrument files load cleanly
python3 -m harness render examples/hello_steppe.py
python3 -m harness qc renders/hello_steppe.wav
```

If `doctor` fails: `pip install -r requirements.txt` for numpy; install ffmpeg with the system package manager (`apt install ffmpeg`, `brew install ffmpeg`, `winget install Gyan.FFmpeg`). See the Installation section of `README.md`.

---

## 2. Standard Production Flow (Follow in Order)

1. **Clarify musical brief**: key/mode (e.g. D minor, D Dorian, D Nihavend), tempo (BPM), meter, target duration, and **one-shot vs seamless loop** (`seamless=True` for game loops).
2. **Verify melody & harmony BEFORE writing audio code**:
   - Never guess a known melody by memory alone if unsure — verify exact intervals, accidentals, and bar alignment first.
   - Check that drone/percussion/throat voices match the chosen key (built-in `khomus_d2` is D2, `khomus_c2` is C2; throat voices `v_karg_*` are native ~C#2/D2, `v_karg_silky`/`v_cave_*` are ~G2/A2).
3. **Check whether built-in instruments fit**:
   - Run `python3 -m harness list`.
   - If the requested genre needs an instrument not in `instruments/registry.json` (e.g. harp, piano, oud, brass, taiko, clarinet), **follow [`docs/ADDING_INSTRUMENTS.md`](docs/ADDING_INSTRUMENTS.md)** to fetch strictly **CC0 1.0** samples, pitch-calibrate them with `tools/analyze_sample.py`, and register them in `instruments/custom/<name>/manifest.json`.
4. **Compose using `harness.Session`**:
   - Put new tracks in `songs/<track_name>.py` (or `examples/`), outputting to `renders/<track_name>`.
   - See [`docs/COMPOSITION_COOKBOOK.md`](docs/COMPOSITION_COOKBOOK.md) for proven gain staging, articulation, and multi-act arrangement structure.
5. **Render & Run Objective QC**:
   - `Session.export()` automatically applies shared stereo room IR convolution, master EQ, linear EBU R128 LUFS calibration, zero-latency lookahead peak limiting, and returns QC metrics:
     - **Standalone tracks / covers**: target `-14.5` to `-16.0 LUFS`, True Peak `<= -1.0 dBFS`.
     - **Background game music stems**: target `-18.0` to `-20.0 LUFS`, True Peak `<= -1.2 dBFS`, `seamless=True` (`seam_jump < 0.002`).
6. **Mandatory Self-Audition & Mix Polish Pass**:
   - If your agent runtime supports audio inspection (`read_file` on `.mp3`/`.wav`), **ALWAYS listen to the rendered MP3** after Pass 1!
   - Check for: buried melodies, overly sharp/synth-like EQ peaks, sloppy 16th-note attacks, harmonic clashes, or vocal pitch-shift artifacts. Fix and re-render Pass 2 before delivering.

---

## 3. Hard Guardrails

- **License Hygiene**: Built-in assets are **CC0 1.0 only**. Never add copyrighted, NC/ND, CC-BY-SA, or unverified scraped audio into `instruments/builtin/` or `instruments/custom/`. Log every external download in `instruments/CREDITS.tsv`.
- **Vocal / Throat Pitch Rule**: `NaturalPhraseVoice` refuses upward pitch shifts `> +2.25 semitones`. Never loop a human breath sample beyond its natural phrase length.
- **No Secrets in Repo**: Never hardcode Freesound tokens. Read from `$FREESOUND_TOKEN` or `~/.config/music-harness/freesound.token` (`chmod 600`).
- **Keep `renders/` clean**: Generated `.wav/.ogg/.mp3` files are gitignored; keep scripts reproducible with fixed `seed=...`.

---

## 4. Deep-Dive Guides

- **Adding New CC0 Instruments:** [`docs/ADDING_INSTRUMENTS.md`](docs/ADDING_INSTRUMENTS.md)
- **Arrangement, Mix & DSP Recipes:** [`docs/COMPOSITION_COOKBOOK.md`](docs/COMPOSITION_COOKBOOK.md)
- **Built-in Asset Licenses:** [`LICENSE-ASSETS.md`](LICENSE-ASSETS.md)
