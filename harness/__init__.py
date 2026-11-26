"""
music-harness — Real-Instrument Acoustic Music Production Harness

Public names are loaded lazily so `python3 -m harness doctor` can run and
report a missing numpy instead of crashing on import.
"""

import importlib

_EXPORTS = {
    "SR": "dsp",
    "note_to_midi": "dsp",
    "midi_to_hz": "dsp",
    "hz_to_midi": "dsp",
    "qc_audio_file": "dsp",
    "InstrumentBank": "library",
    "HARNESS_ROOT": "library",
    "INSTRUMENTS_DIR": "library",
    "Session": "session",
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    mod = _EXPORTS.get(name)
    if mod is None:
        raise AttributeError(f"module 'harness' has no attribute {name!r}")
    value = getattr(importlib.import_module(f".{mod}", __name__), name)
    globals()[name] = value
    return value
