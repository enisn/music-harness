"""
Core stereo DSP primitives for music-harness (pure NumPy + ffmpeg CLI).
Supports both one-shot mastering and mathematically click-free circular game loops.
"""

import os
import math
import wave
import tempfile
import subprocess
import numpy as np

SR = 44100

NOTE_MAP = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10,
    "Bb": 10, "B": 11,
}


def note_to_midi(name):
    """Convert note string like 'D4', 'Bb3', 'C#5' or numeric MIDI value to float MIDI."""
    if isinstance(name, (int, float)):
        return float(name)
    s = name.strip()
    if len(s) >= 2 and s[1] in ("#", "b"):
        pc = NOTE_MAP[s[:2]]
        octv = int(s[2:])
    else:
        pc = NOTE_MAP[s[:1]]
        octv = int(s[1:])
    return float((octv + 1) * 12 + pc)


def midi_to_hz(midi_val):
    return 440.0 * (2.0 ** ((float(midi_val) - 69.0) / 12.0))


def hz_to_midi(hz):
    return 69.0 + 12.0 * math.log2(max(float(hz), 1e-6) / 440.0)


def load_audio_stereo(path, trim_onset_thresh=0.0, max_sec=None):
    """Load any ffmpeg-supported audio file to float64 stereo [N, 2] at 44100 Hz."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR)]
    if max_sec is not None:
        cmd += ["-t", f"{max_sec:.3f}"]
    cmd += ["-"]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0 or len(proc.stdout) == 0:
        raise RuntimeError(f"Failed loading audio {path}: {proc.stderr.decode(errors='ignore')}")
    data = np.frombuffer(proc.stdout, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    if trim_onset_thresh > 0.0 and len(data) > 64:
        env = np.max(np.abs(data), axis=1)
        pk = float(np.max(env))
        if pk > 1e-6:
            idx = int(np.argmax(env > trim_onset_thresh * pk))
            start = max(0, idx - int(0.003 * SR))
            data = data[start:]
    return data


def pan_stereo(buf, pan):
    """Equal-power pan (-1=L, 0=C, +1=R) preserving stereo coherence."""
    pan = float(np.clip(pan, -1.0, 1.0))
    angle = (pan + 1.0) * (math.pi / 4.0)
    gl = math.cos(angle) * math.sqrt(2.0)
    gr = math.sin(angle) * math.sqrt(2.0)
    mid = 0.5 * (buf[:, 0] + buf[:, 1])
    side = 0.5 * (buf[:, 0] - buf[:, 1]) * (1.0 - 0.35 * abs(pan))
    out = np.empty_like(buf)
    out[:, 0] = (mid + side) * gl
    out[:, 1] = (mid - side) * gr
    return out


def eq_fft(buf, hp_hz=None, lp_hz=None, bells=None, low_shelf=None, high_shelf=None, circular=False):
    """Zero-phase frequency-domain EQ. Set circular=True for exact length-N seamless loops."""
    n = len(buf)
    if n < 16:
        return buf
    nfft = n if circular else (1 << (n - 1).bit_length())
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    gain = np.ones_like(freqs)

    if hp_hz is not None and hp_hz > 0:
        f_safe = np.maximum(freqs, 1e-3)
        gain *= 1.0 / np.sqrt(1.0 + (hp_hz / f_safe) ** 4)
        if circular:
            gain[0] = 0.0
    if lp_hz is not None and lp_hz > 0:
        gain *= 1.0 / np.sqrt(1.0 + (freqs / lp_hz) ** 4)
    if low_shelf is not None:
        fc, db = low_shelf
        g_lin = 10.0 ** (db / 20.0)
        gain *= 1.0 + (g_lin - 1.0) / (1.0 + (freqs / fc) ** 3)
    if high_shelf is not None:
        fc, db = high_shelf
        g_lin = 10.0 ** (db / 20.0)
        gain *= 1.0 + (g_lin - 1.0) / (1.0 + (fc / np.maximum(freqs, 1e-3)) ** 3)
    if bells:
        for fc, q, db in bells:
            g_lin = 10.0 ** (db / 20.0)
            bw = fc / max(q, 0.2)
            gain *= 1.0 + (g_lin - 1.0) * np.exp(-0.5 * ((freqs - fc) / (bw * 0.6)) ** 2)

    out = np.empty_like(buf)
    for ch in range(2):
        out[:, ch] = np.fft.irfft(np.fft.rfft(buf[:, ch], n=nfft) * gain, n=nfft)[:n]
    return out


def resample_pitch_curve(src, ratio_curve):
    """Vectorized Catmull-Rom cubic Hermite resampler supporting continuous pitch glides & vibrato."""
    m = len(src)
    pos = np.cumsum(ratio_curve) - ratio_curve[0]
    valid = pos < (m - 3)
    if not np.any(valid):
        return np.zeros((len(ratio_curve), 2), dtype=np.float64)
    last_v = int(np.argmin(valid)) if not np.all(valid) else len(ratio_curve)
    if last_v == 0:
        last_v = len(ratio_curve)
    p = pos[:last_v]
    i1 = np.floor(p).astype(np.int64)
    t = p - i1
    i0 = np.maximum(i1 - 1, 0)
    i2 = np.minimum(i1 + 1, m - 1)
    i3 = np.minimum(i1 + 2, m - 1)

    t2 = t * t
    t3 = t2 * t
    out = np.zeros((len(ratio_curve), 2), dtype=np.float64)
    for ch in range(2):
        y0, y1, y2, y3 = src[i0, ch], src[i1, ch], src[i2, ch], src[i3, ch]
        a = -0.5 * y0 + 1.5 * y1 - 1.5 * y2 + 0.5 * y3
        b = y0 - 2.5 * y1 + 2.0 * y2 - 0.5 * y3
        c = -0.5 * y0 + 0.5 * y2
        d = y1
        out[:last_v, ch] = ((a * t + b) * t + c) * t + d
    return out


def extend_sustain_loop(src, target_len, loop_start_frac=0.28, loop_end_frac=0.78):
    """Seamlessly extend a sustained stereo recording using equal-power crossfade looping."""
    m = len(src)
    if m >= target_len:
        return src[:target_len].copy()
    ls = int(m * loop_start_frac)
    le = int(m * loop_end_frac)
    seg_len = le - ls
    xfade = min(int(0.45 * SR), seg_len // 3)
    if seg_len <= xfade * 2 + 64:
        return np.resize(src, (target_len, 2))

    out = np.zeros((target_len, 2), dtype=np.float64)
    head = min(le - xfade, target_len)
    out[:head] = src[:head]
    cursor = head
    stride = seg_len - xfade
    t = np.linspace(0.0, 1.0, xfade, dtype=np.float64)
    fade_out = np.cos(t * 0.5 * math.pi)[:, None]
    fade_in = np.sin(t * 0.5 * math.pi)[:, None]

    while cursor < target_len:
        cf = min(xfade, target_len - cursor)
        out[cursor : cursor + cf] = (
            src[le - xfade : le - xfade + cf] * fade_out[:cf]
            + src[ls : ls + cf] * fade_in[:cf]
        )
        cursor += cf
        if cursor >= target_len:
            break
        body = min(stride - xfade, target_len - cursor)
        if body > 0:
            out[cursor : cursor + body] = src[ls + xfade : ls + xfade + body]
            cursor += body
    return out


def add_to_bus(bus, clip, start_sec, gain=1.0, wrap=False):
    """Add stereo clip into stereo bus at start_sec (wraps modulo bus length if wrap=True)."""
    n = len(bus)
    m = len(clip)
    if m == 0:
        return
    s = int(round(start_sec * SR))
    if wrap:
        s = s % n
        if s + m <= n:
            bus[s : s + m] += clip * gain
        else:
            first = n - s
            bus[s:] += clip[:first] * gain
            rem = m - first
            pos = first
            while rem > 0:
                chunk = min(rem, n)
                bus[:chunk] += clip[pos : pos + chunk] * gain
                pos += chunk
                rem -= chunk
    else:
        if s >= n or s + m <= 0:
            return
        src_start = max(0, -s)
        dst_start = max(0, s)
        length = min(n - dst_start, m - src_start)
        if length > 0:
            bus[dst_start : dst_start + length] += clip[src_start : src_start + length] * gain


def load_room_ir(ir_path, max_sec=1.35, decay_tau=0.55, hp_hz=140.0, lp_hz=4400.0):
    """Load stereo room IR, shape decay & bandwidth, and normalize energy."""
    ir = load_audio_stereo(ir_path, trim_onset_thresh=0.05, max_sec=max_sec)
    n = len(ir)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-t / decay_tau)
    fade_end = min(int(0.08 * SR), n // 4)
    env[-fade_end:] *= np.linspace(1.0, 0.0, fade_end)
    ir = eq_fft(ir * env[:, None], hp_hz=hp_hz, lp_hz=lp_hz)
    energy = math.sqrt(float(np.sum(ir ** 2)) / 2.0) + 1e-12
    return ir / energy


def convolve_stereo(bus, ir, circular=False):
    """FFT stereo convolution. circular=True wraps reverb tails seamlessly for game loops."""
    n = len(bus)
    m = len(ir)
    if circular:
        ir_pad = np.zeros((n, 2), dtype=np.float64)
        k = min(m, n)
        ir_pad[:k] = ir[:k]
        out = np.empty_like(bus)
        for ch in range(2):
            out[:, ch] = np.fft.irfft(
                np.fft.rfft(bus[:, ch], n=n) * np.fft.rfft(ir_pad[:, ch], n=n), n=n
            )
        return out
    nfft = 1 << (n + m - 2).bit_length()
    out = np.empty((n, 2), dtype=np.float64)
    for ch in range(2):
        out[:, ch] = np.fft.irfft(
            np.fft.rfft(bus[:, ch], n=nfft) * np.fft.rfft(ir[:, ch], n=nfft), n=nfft
        )[:n]
    return out


def circular_lookahead_limiter(buf, ceiling_db=-1.2, lookahead_ms=5.0, circular=False):
    """Zero-latency stereo lookahead peak limiter (mathematically seamless when circular=True)."""
    n = len(buf)
    if n < 64:
        return buf
    ceil = 10.0 ** (ceiling_db / 20.0)
    peak_env = np.max(np.abs(buf), axis=1)
    if float(np.max(peak_env)) <= ceil:
        return buf

    la = max(1, int(round(lookahead_ms * 0.001 * SR)))
    if circular:
        padded = np.concatenate([peak_env[-la:], peak_env, peak_env[:la]])
    else:
        padded = np.pad(peak_env, (la, la), mode="constant")

    step = 8
    rem = (step - (len(padded) % step)) % step
    if rem:
        padded = np.pad(padded, (0, rem), mode="edge")
    blocks = padded.reshape(-1, step).max(axis=1)
    win_b = max(2, (2 * la) // step + 1)
    b_max = np.empty_like(blocks)
    half_w = win_b // 2
    for k in range(len(blocks)):
        lo = max(0, k - half_w)
        hi = min(len(blocks), k + half_w + 1)
        b_max[k] = blocks[lo:hi].max()

    env_up = np.repeat(b_max, step)[la : la + n]
    raw_gain = np.minimum(1.0, ceil / np.maximum(env_up, 1e-9))

    smooth_len = max(16, int(round(0.018 * SR)))
    if smooth_len % 2 == 0:
        smooth_len += 1
    kern = np.hanning(smooth_len)
    kern /= np.sum(kern)
    half_k = smooth_len // 2
    if circular:
        g_pad = np.concatenate([raw_gain[-half_k:], raw_gain, raw_gain[:half_k]])
    else:
        g_pad = np.pad(raw_gain, (half_k, half_k), mode="edge")
    nfft = 1 << (len(g_pad) + smooth_len - 1).bit_length()
    sm = np.fft.irfft(np.fft.rfft(g_pad, n=nfft) * np.fft.rfft(kern, n=nfft), n=nfft)[half_k : half_k + n]
    gain = np.minimum(raw_gain, sm)
    out = buf * gain[:, None]
    if float(np.max(np.abs(out))) > ceil:
        out = np.clip(out, -ceil, ceil)
    return out


def write_wav_int16(buf, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    b = np.nan_to_num(buf, nan=0.0, posinf=0.0, neginf=0.0)
    pcm = np.clip(b * 32767.0, -32768.0, 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def qc_audio_file(path):
    """Run EBU R128 loudness, True Peak, duration, DC offset, and loop-seam analysis."""
    m = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    info = {"path": path, "lufs": None, "lra": None, "true_peak_db": None}
    for line in reversed(m.stderr.splitlines()):
        s = line.strip()
        if info["lufs"] is None and s.startswith("I:") and "LUFS" in s:
            try:
                info["lufs"] = float(s.split("I:")[1].strip().split()[0])
            except Exception:
                pass
        elif info["lra"] is None and s.startswith("LRA:") and "LU" in s:
            try:
                info["lra"] = float(s.split("LRA:")[1].strip().split()[0])
            except Exception:
                pass
        elif info["true_peak_db"] is None and s.startswith("Peak:") and "dBFS" in s:
            try:
                info["true_peak_db"] = float(s.split("Peak:")[1].strip().split()[0])
            except Exception:
                pass

    data = load_audio_stereo(path)
    info["duration_sec"] = round(len(data) / SR, 3)
    info["dc_offset"] = round(float(np.max(np.abs(np.mean(data, axis=0)))), 6)
    info["seam_jump"] = round(float(np.max(np.abs(data[0] - data[-1]))), 5) if len(data) > 2 else 0.0
    return info


def measure_lufs_buffer(buf):
    b = np.nan_to_num(buf, nan=0.0, posinf=0.0, neginf=0.0)
    pk = float(np.max(np.abs(b)))
    scale = (0.90 / pk) if pk > 0.90 else 1.0
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp = tf.name
    try:
        write_wav_int16(b * scale, tmp)
        res = qc_audio_file(tmp)
        if res["lufs"] is not None:
            return res["lufs"] - 20.0 * math.log10(scale)
        return -18.0
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def master_and_export(
    dry_bus, wet_bus, ir, out_base_path,
    target_lufs=-15.0, ceiling_db=-1.2, seamless=False,
    master_eq=None, fade_out_sec=2.0, formats=("wav", "ogg", "mp3"),
    ogg_bitrate="192k", mp3_bitrate="256k",
):
    """Convolve reverb, apply master EQ, calibrate LUFS, limit peaks, and export WAV/OGG/MP3."""
    rev = convolve_stereo(wet_bus, ir, circular=seamless)
    mix = np.nan_to_num(dry_bus + rev, nan=0.0, posinf=0.0, neginf=0.0)

    eq_kw = dict(master_eq or {})
    eq_kw.setdefault("hp_hz", 32.0)
    mix = eq_fft(mix, circular=seamless, **eq_kw)

    if not seamless and fade_out_sec and fade_out_sec > 0.0:
        fn = min(len(mix) // 2, int(fade_out_sec * SR))
        if fn > 8:
            mix[-fn:] *= (np.cos(np.linspace(0.0, 0.5 * math.pi, fn)) ** 1.5)[:, None]

    if target_lufs is not None:
        cur = measure_lufs_buffer(mix)
        if -55.0 < cur < 0.0:
            gain_db = float(np.clip(target_lufs - cur, -14.0, 18.0))
            mix = mix * (10.0 ** (gain_db / 20.0))

    mix = circular_lookahead_limiter(mix, ceiling_db=ceiling_db, lookahead_ms=5.0, circular=seamless)

    if seamless and len(mix) > 512:
        m_tap = int(0.004 * SR)
        tt = np.linspace(0.0, 1.0, m_tap, dtype=np.float64)
        mix = mix.copy()
        mix[:m_tap] *= (np.sin(tt * 0.5 * math.pi) ** 2)[:, None]
        mix[-m_tap:] *= (np.cos(tt * 0.5 * math.pi) ** 2)[:, None]

    wav_path = out_base_path + ".wav"
    write_wav_int16(mix, wav_path)
    outputs = {}
    if "wav" in formats:
        outputs["wav"] = wav_path
    if "ogg" in formats:
        ogg_path = out_base_path + ".ogg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", wav_path, "-c:a", "libvorbis", "-b:a", ogg_bitrate, ogg_path],
            check=True,
        )
        outputs["ogg"] = ogg_path
    if "mp3" in formats:
        mp3_path = out_base_path + ".mp3"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", wav_path, "-c:a", "libmp3lame", "-b:a", mp3_bitrate, mp3_path],
            check=True,
        )
        outputs["mp3"] = mp3_path

    qc = qc_audio_file(wav_path)
    if "wav" not in formats and os.path.exists(wav_path):
        os.remove(wav_path)
    return {"outputs": outputs, "qc": qc, "buffer": mix}
