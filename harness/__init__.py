"""
music-harness — Real-Instrument Acoustic Music Production Harness
"""

from .dsp import SR, note_to_midi, midi_to_hz, hz_to_midi, qc_audio_file
from .library import InstrumentBank, HARNESS_ROOT, INSTRUMENTS_DIR
from .session import Session

__all__ = [
    "SR",
    "note_to_midi",
    "midi_to_hz",
    "hz_to_midi",
    "qc_audio_file",
    "InstrumentBank",
    "Session",
    "HARNESS_ROOT",
    "INSTRUMENTS_DIR",
]
