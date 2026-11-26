# Agent Guide: Finding, Calibrating & Adding New Instruments

When a musical request needs an instrument that is not in `instruments/registry.json` (for example: harp, piano, clarinet, oud, marimba, taiko, solo violin, banjo, acoustic guitar, bagpipe), follow this exact 5-step pipeline.

> **License Rule:** Only add **CC0 1.0 (Public Domain)** samples unless the user explicitly approves CC-BY 4.0 and accepts attribution requirements. **Never** download CC-BY-NC, CC-BY-ND, CC-BY-SA, or unlicensed YouTube rips.

---

## Step 1: Pick the Best Free CC0 Source (Priority Order)

### Source A — VCSL on GitHub (**Best! Zero API Key, 100% CC0 1.0, Studio Multisamples**)
Versilian Studios Community Sample Library (`github.com/sgossner/VCSL`) contains hundreds of real studio multisampled instruments (orchestral strings, harp, winds, brass, mallets, percussion, folk instruments).

Search and fetch directly with `tools/fetch_vcsl.py`:

```bash
# 1. Search available instrument folders
python3 tools/fetch_vcsl.py --search harp
python3 tools/fetch_vcsl.py --search flute
python3 tools/fetch_vcsl.py --search marimba

# 2. Download a clean single-round-robin velocity layer (10-16 zones is plenty!)
python3 tools/fetch_vcsl.py \
  --dir "Strings/Plucked Strings/Harp" \
  --dest instruments/custom/vcsl_harp \
  --filter "rr1" \
  --limit 16
```

### Source B — FreePats (**Zero API Key, 100% CC0 1.0 / Public Domain**)
Browse `https://freepats.zenvoid.org/` (Ethnic, Percussion, Strings, Winds, Keyboards). Download SFZ/WAV archives, extract the raw `.wav` files into `instruments/custom/<name>/`, and delete unused `.sf2/.tar.*` archives.

### Source C — Freesound API v2 (**Requires Free Token, Strictly Filtered to CC0 1.0**)
Great for solo world instruments, textures, ambient beds, Foley, and room impulse responses.
- Never scrape Freesound HTML pages (JS-rendered). Always use `tools/fetch_freesound.py`.
- Token file: `~/.config/music-harness/freesound.token` (`chmod 600`, raw token on one line) or `$FREESOUND_TOKEN`.

```bash
# 1. Search strictly CC0 1.0 sounds
python3 tools/fetch_freesound.py --search "oud note" --limit 12
python3 tools/fetch_freesound.py --search "room impulse response" --limit 10

# 2. Download selected IDs (auto-converts to 44.1 kHz stereo WAV & logs to instruments/CREDITS.tsv!)
python3 tools/fetch_freesound.py --download 123456 123457 --dest instruments/custom/oud_cc0
```

### Source D — OpenAIR / EchoThief (Room Impulse Responses)
For new reverb spaces (cathedral, canyon, wooden hall, yurt), fetch CC0/CC-BY stereo `.wav` IRs, place in `instruments/custom/<ir_name>/`, and register with `"type": "impulse_response"`.

---

## Step 2: Pitch-Calibrate Every Sample (CRITICAL!)

**Never trust filenames alone for tuning!** Many recordings are 15–50 cents sharp/flat, or use Yamaha octave numbering (`C3 = middle C` instead of `C4 = MIDI 60`).

Run `tools/analyze_sample.py` on the downloaded WAVs:

```bash
python3 tools/analyze_sample.py instruments/custom/vcsl_harp/*.wav
```

It prints exact measured fundamental frequency (`F0(Hz)`), exact floating-point MIDI (`MIDI`), note+cents deviation (`NOTE`), spectral centroid (`CENT`), and tonality ratio (`TONAL`).

**Sanity-check the output:**
- If `F0(Hz)` jumped to a 2nd harmonic (an octave too high) on a very bright pluck, re-run with `--fmax 700` (or `--fmin 80` for bass instruments).
- Discard noisy, clipped, or low-tonality takes (`TONAL < 10x` for pitched instruments).
- For chromatic `multisampler` instruments, you want **1 zone every 2–4 semitones** across the playable range so resampling never stretches > ±2.5 semitones.

---

## Step 3: Emit & Sculpt the Custom Manifest

`InstrumentBank` **automatically discovers** every `.json` file inside `instruments/custom/**`!

Generate the initial manifest automatically:

```bash
# For pitched melodic instruments (plucked, bowed, winds, keys):
python3 tools/analyze_sample.py instruments/custom/vcsl_harp/*.wav \
  --emit-json harp \
  --type multisampler \
  --category plucked \
  --source "VCSL Harp (CC0 1.0)" \
  --out instruments/custom/vcsl_harp/manifest.json

# For percussion / one-shot kits:
python3 tools/analyze_sample.py instruments/custom/taiko/*.wav \
  --emit-json taiko \
  --type hit_kit \
  --category percussion \
  --source "VCSL Taiko (CC0 1.0)" \
  --out instruments/custom/taiko/manifest.json
```

Then inspect `manifest.json` and tune its acoustic EQ if needed:
- **`sustain_loop`**: set `true` for bowed strings, flutes, brass, organs, pads; `false` for plucks, harp, piano, percussion.
- **High-pass (`hp_hz`)**:
  - Bass / war drum: `38–55 Hz`
  - Bowed baritone / cello: `90–120 Hz`
  - Lute / guitar / harp / fiddle: `130–195 Hz`
  - Shakers / high chimes: `900–1400 Hz`
- **Resonance sculpting (`bells`)**: list of `[freq_hz, Q, gain_db]`:
  - Tame nasal string/woodwind spikes around `1750–2400 Hz` (`-2.5` to `-4.5 dB`).
  - Add hollow wooden body warmth around `260–680 Hz` (`+2.0` to `+4.0 dB`).

---

## Step 4: Verify Registration & Audition

```bash
python3 -m harness list
python3 -m harness verify
```

Write a 4-bar scale/arpeggio test using `Session` and listen to the rendered WAV/MP3 to confirm:
1. Every zone matches A=440 Hz tuning with zero abrupt timbre jumps between zones.
2. Onset trimming (`trim_thresh`) preserves the natural attack without cutting off transients or leaving lag.
3. No clicks on sustained loop crossfades (`sustain_loop: true`).

---

## Step 5: Document Provenance

Every new external instrument MUST have:
1. Accurate `"license"` and `"source"` fields in its `manifest.json`.
2. A row in `instruments/CREDITS.tsv` (automatically appended by `tools/fetch_freesound.py`; add manually for VCSL/FreePats).

---

## Custom Instrument Manifest Schema Reference

Supported `"type"` values in `instruments/custom/<name>/manifest.json`:

| Type | Required Fields | Optional Fields |
|---|---|---|
| `multisampler` | `zones: [[midi_float, "rel/path.wav"], ...]` | `trim_thresh`, `norm_rms`, `sustain_loop`, `eq` |
| `hit_kit` | `files: ["rel/path.wav", ...]` | `norm_pk`, `pitch_ratio`, `max_sec`, `decay_tau`, `eq` |
| `natural_phrase` | `file`, `native_midi` | `start_sec`, `end_sec`, `norm_rms`, `eq` |
| `ambient` | `file` | `start_sec`, `end_sec`, `norm_rms`, `eq` |
| `impulse_response` | `file` | `max_sec`, `decay_tau`, `hp_hz`, `lp_hz` |
