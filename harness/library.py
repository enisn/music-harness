"""
Declarative instrument registry & lazy loader for music-harness.
Loads built-in CC0 instruments from instruments/registry.json AND auto-discovers
any user/agent-added manifests in instruments/custom/*.json.
"""

import os
import glob
import json
from . import dsp
from .samplers import MultiSampler, HitKit, NaturalPhraseVoice, AmbientBed

HARNESS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTRUMENTS_DIR = os.path.join(HARNESS_ROOT, "instruments")


def _normalize_eq(eq_dict):
    if not eq_dict:
        return None
    out = {}
    for k in ("hp_hz", "lp_hz"):
        if k in eq_dict and eq_dict[k] is not None:
            out[k] = float(eq_dict[k])
    for k in ("low_shelf", "high_shelf"):
        if k in eq_dict and eq_dict[k] is not None:
            out[k] = (float(eq_dict[k][0]), float(eq_dict[k][1]))
    if "bells" in eq_dict and eq_dict["bells"]:
        out["bells"] = [(float(fc), float(q), float(db)) for fc, q, db in eq_dict["bells"]]
    return out


class InstrumentBank:
    """Lazy-loading acoustic instrument registry supporting built-in + custom CC0 packs."""

    def __init__(self, instruments_dir=INSTRUMENTS_DIR):
        self.instruments_dir = os.path.abspath(instruments_dir)
        self.specs = {}
        self._cache = {}
        self._load_manifests()

    def _resolve_path(self, rel_or_abs, base_dir):
        if os.path.isabs(rel_or_abs):
            return rel_or_abs
        p1 = os.path.join(base_dir, rel_or_abs)
        if os.path.exists(p1):
            return p1
        return os.path.join(self.instruments_dir, rel_or_abs)

    def _load_manifests(self):
        builtin_reg = os.path.join(self.instruments_dir, "registry.json")
        if os.path.exists(builtin_reg):
            with open(builtin_reg, "r", encoding="utf-8") as f:
                data = json.load(f)
            for name, spec in data.get("instruments", {}).items():
                spec_copy = dict(spec)
                spec_copy["_base_dir"] = self.instruments_dir
                spec_copy["_origin"] = "builtin"
                self.specs[name] = spec_copy

        custom_dir = os.path.join(self.instruments_dir, "custom")
        if os.path.isdir(custom_dir):
            for jf in sorted(glob.glob(os.path.join(custom_dir, "**", "*.json"), recursive=True)):
                with open(jf, "r", encoding="utf-8") as f:
                    data = json.load(f)
                entries = data.get("instruments", data) if isinstance(data, dict) else {}
                # Support either {"instruments": {"foo": {...}}} or a single instrument JSON with "id"
                if "type" in data and "id" in data:
                    entries = {data["id"]: data}
                for name, spec in entries.items():
                    if not isinstance(spec, dict) or "type" not in spec:
                        continue
                    spec_copy = dict(spec)
                    spec_copy["_base_dir"] = os.path.dirname(jf)
                    spec_copy["_origin"] = f"custom:{os.path.relpath(jf, custom_dir)}"
                    self.specs[name] = spec_copy

    def list_instruments(self, category=None, tag=None):
        rows = []
        for name, spec in sorted(self.specs.items()):
            if category and spec.get("category") != category:
                continue
            if tag and tag not in spec.get("tags", []):
                continue
            rows.append({
                "id": name,
                "type": spec.get("type"),
                "category": spec.get("category", "misc"),
                "license": spec.get("license", "unknown"),
                "origin": spec.get("_origin", "builtin"),
                "tags": spec.get("tags", []),
                "source": spec.get("source", ""),
            })
        return rows

    def __contains__(self, name):
        return name in self.specs

    def __getitem__(self, name):
        return self.get(name)

    def get(self, name):
        if name in self._cache:
            return self._cache[name]
        if name not in self.specs:
            raise KeyError(f"Unknown instrument '{name}'. Available: {sorted(self.specs.keys())}")
        spec = self.specs[name]
        base = spec["_base_dir"]
        itype = spec["type"]
        eq = _normalize_eq(spec.get("eq"))

        if itype == "multisampler":
            zones = [(float(m), self._resolve_path(p, base)) for m, p in spec["zones"]]
            obj = MultiSampler(
                zones,
                trim_thresh=float(spec.get("trim_thresh", 0.04)),
                norm_rms=float(spec.get("norm_rms", 0.20)),
                eq_kwargs=eq,
                sustain_loop=bool(spec.get("sustain_loop", False)),
            )
        elif itype == "hit_kit":
            paths = [self._resolve_path(p, base) for p in spec["files"]]
            obj = HitKit(
                paths,
                norm_pk=float(spec.get("norm_pk", 0.80)),
                eq_kwargs=eq,
                pitch_ratio=float(spec.get("pitch_ratio", 1.0)),
                max_sec=spec.get("max_sec"),
                decay_tau=spec.get("decay_tau"),
            )
        elif itype == "natural_phrase":
            obj = NaturalPhraseVoice(
                self._resolve_path(spec["file"], base),
                start_sec=float(spec.get("start_sec", 0.0)),
                end_sec=spec.get("end_sec"),
                native_midi=float(spec["native_midi"]),
                norm_rms=float(spec.get("norm_rms", 0.22)),
                eq_kwargs=eq,
            )
        elif itype == "ambient":
            obj = AmbientBed(
                self._resolve_path(spec["file"], base),
                norm_rms=float(spec.get("norm_rms", 0.14)),
                eq_kwargs=eq,
                start_sec=spec.get("start_sec"),
                end_sec=spec.get("end_sec"),
            )
        elif itype == "impulse_response":
            obj = dsp.load_room_ir(
                self._resolve_path(spec["file"], base),
                max_sec=float(spec.get("max_sec", 1.35)),
                decay_tau=float(spec.get("decay_tau", 0.55)),
                hp_hz=float(spec.get("hp_hz", 140.0)),
                lp_hz=float(spec.get("lp_hz", 4400.0)),
            )
        else:
            raise ValueError(f"Unsupported instrument type '{itype}' for '{name}'")

        self._cache[name] = obj
        return obj
