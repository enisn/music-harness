# `music-harness` — Real-Instrument Acoustic Music Production Harness

[![License: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Assets: CC0 1.0](https://img.shields.io/badge/assets-CC0%201.0-lightgrey.svg)](LICENSE-ASSETS.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-only-013243.svg?logo=numpy&logoColor=white)](https://numpy.org/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-required-007808.svg?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Agent friendly](https://img.shields.io/badge/AI%20agents-AGENTS.md-8A2BE2.svg)](AGENTS.md)

A standalone, AI-agent-friendly Python music production harness for composing, mixing, mastering, and QC-testing real-instrument acoustic music using pure NumPy + `ffmpeg` (zero DAWs, zero SoundFonts required, zero AI-synthesized audio artifacts).

All **35 built-in instruments, percussion kits, natural vocal phrases, ambient beds, and stereo room impulse responses** are **100% CC0 1.0 (Public Domain)** and pitch-calibrated to A=440 Hz.

> Note: instrument names such as *dombra*, *morin khuur* or *tsuur* describe the timbre each patch is shaped toward. The underlying recordings are nylon guitar, erhu, cello section, bamboo flute and recorder samples processed with EQ — not recordings of those instruments themselves. See [`instruments/CREDITS.tsv`](instruments/CREDITS.tsv).

## Requirements

No DAW (LMMS, Reaper, Ardour…), SoundFont player or MIDI synth is needed. Everything is rendered in Python: NumPy does the sampling, mixing and DSP, and the `ffmpeg` command-line tool handles decoding, OGG/MP3 encoding and EBU R128 loudness measurement.

| Requirement | Why |
|---|---|
| Python 3.10+ | Runs the harness |
| `numpy` | All DSP and mixing |
| `ffmpeg` with `libvorbis`, `libmp3lame` and the `ebur128` filter | Audio I/O, OGG/MP3 export, LUFS / true-peak QC |

## Installation

```bash
git clone https://github.com/enisn/music-harness.git
cd music-harness
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Install ffmpeg:

| OS | Command |
|---|---|
| Debian / Ubuntu | `sudo apt install ffmpeg` |
| Fedora | `sudo dnf install ffmpeg` (RPM Fusion) |
| Arch | `sudo pacman -S ffmpeg` |
| macOS | `brew install ffmpeg` |
| Windows | `winget install Gyan.FFmpeg` |

Then check everything is in place:

```bash
python3 -m harness doctor
```

## Quick Start

```bash
cd music-harness

# 0. Check prerequisites (Python, numpy, ffmpeg encoders)
python3 -m harness doctor

# 1. See all built-in + custom CC0 instruments
python3 -m harness list

# 2. Verify all built-in samples load cleanly
python3 -m harness verify

# 3. Render the 8-bar smoke test (or full examples!)
python3 -m harness render examples/hello_steppe.py
python3 -m harness render examples/katibim_nomadic.py

# 4. Run objective loudness & seam QC on any render
python3 -m harness qc renders/hello_steppe.wav
```

## Architecture

```text
music-harness/
├── AGENTS.md                   # Operating manual for AI coding agents
├── README.md                   # Overview & quick start
├── LICENSE                     # MIT license (code)
├── requirements.txt            # Python dependencies (numpy)
├── LICENSE-ASSETS.md           # Full CC0 1.0 provenance for built-in samples
├── harness/
│   ├── dsp.py                  # FFT EQ, Catmull-Rom resampler, IR convolution, limiter, EBU R128 QC
│   ├── samplers.py             # MultiSampler, HitKit, NaturalPhraseVoice, AmbientBed
│   ├── library.py              # Declarative registry loader (builtin + instruments/custom/**)
│   ├── session.py              # High-level Session API (phrase, lute_stroke, hit, drone, throat, export)
│   └── __main__.py             # CLI: doctor | list | render | qc | verify
├── instruments/
│   ├── CREDITS.tsv             # Per-file source, author, license & URL
│   ├── registry.json           # Built-in 100% CC0 1.0 calibrated instrument manifest
│   ├── builtin/                # Built-in CC0 1.0 stereo WAV library (~98 MB)
│   └── custom/                 # Drop new CC0 packs + manifest.json here (auto-discovered!)
├── tools/
│   ├── analyze_sample.py       # Measure exact Hz/MIDI/cents & auto-generate manifest.json
│   ├── fetch_vcsl.py           # Browse & download CC0 1.0 instruments from VCSL (zero API key!)
│   └── fetch_freesound.py      # Search & download strictly CC0 1.0 samples via Freesound API v2
├── docs/
│   ├── ADDING_INSTRUMENTS.md   # Agent guide for finding, calibrating & registering new instruments
│   └── COMPOSITION_COOKBOOK.md # Arrangement, mix separation, articulation & seamless loop recipes
├── examples/                   # Working example tracks (hello_steppe, katibim)
└── renders/                    # Exported WAV / OGG / MP3 outputs (gitignored)
```

## Minimal Example

```python
from harness import Session

s = Session(bpm=96.0, bars=8, tail_sec=3.5, seed=42)
s.drone("ikh_khuur", [(0.0, 8 * s.bar, ["D2", "A2"], 0.65)])
s.phrase("tsuur", [
    (0.0, 1.0, "D4", 0.9, 0.0, 0.0),
    (1.0, 1.0, "F4", 0.9, 0.0, 0.0),
    (2.0, 2.0, "A4", 0.95, -2.0, -0.4),
])
res = s.export("renders/demo", ir="ir_steppe", target_lufs=-15.5)
print(res["qc"])
```

## Adding New Instruments (For Agents & Humans)

See [`docs/ADDING_INSTRUMENTS.md`](docs/ADDING_INSTRUMENTS.md) and [`AGENTS.md`](AGENTS.md). Any `.json` manifest placed in `instruments/custom/<name>/manifest.json` is automatically loaded by `InstrumentBank` with zero code edits.

## License

- **Code** (`harness/`, `tools/`, `examples/`, docs): [MIT](LICENSE).
- **Audio assets** (`instruments/builtin/`): CC0 1.0 Public Domain — see [`LICENSE-ASSETS.md`](LICENSE-ASSETS.md) and [`instruments/CREDITS.tsv`](instruments/CREDITS.tsv).
