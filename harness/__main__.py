"""
CLI for music-harness:
  python3 -m harness list [--category CAT] [--tag TAG]
  python3 -m harness render <script.py>
  python3 -m harness qc <audio_file>
  python3 -m harness verify
"""

import os
import sys
import json
import runpy
import argparse
from .library import InstrumentBank
from . import dsp


def cmd_list(args):
    bank = InstrumentBank()
    rows = bank.list_instruments(category=args.category, tag=args.tag)
    if args.json:
        print(json.dumps(rows, indent=2))
        return
    print(f"{'ID':18s} {'TYPE':16s} {'CATEGORY':12s} {'LICENSE':9s} {'ORIGIN':10s} TAGS")
    print("-" * 92)
    for r in rows:
        tags = ", ".join(r["tags"][:5])
        print(f"{r['id']:18s} {r['type']:16s} {r['category']:12s} {r['license']:9s} {r['origin']:10s} {tags}")
    print(f"\nTotal: {len(rows)} instruments")


def cmd_render(args):
    script = os.path.abspath(args.script)
    if not os.path.exists(script):
        sys.exit(f"Script not found: {script}")
    runpy.run_path(script, run_name="__main__")


def cmd_qc(args):
    res = dsp.qc_audio_file(args.audio)
    print(json.dumps(res, indent=2))


def cmd_verify(_args):
    bank = InstrumentBank()
    rows = bank.list_instruments()
    ok = 0
    for r in rows:
        _ = bank.get(r["id"])
        ok += 1
    print(f"[verify] OK — loaded and calibrated all {ok}/{len(rows)} instruments cleanly.")


def main():
    p = argparse.ArgumentParser(prog="python3 -m harness", description="Acoustic Music Production Harness CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List all built-in and custom instruments")
    p_list.add_argument("--category", default=None)
    p_list.add_argument("--tag", default=None)
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_ren = sub.add_parser("render", help="Run a composition script")
    p_ren.add_argument("script")
    p_ren.set_defaults(func=cmd_render)

    p_qc = sub.add_parser("qc", help="Measure LUFS, LRA, True Peak, duration, DC offset, and loop seam")
    p_qc.add_argument("audio")
    p_qc.set_defaults(func=cmd_qc)

    p_ver = sub.add_parser("verify", help="Smoke-test loading every instrument in the registry")
    p_ver.set_defaults(func=cmd_verify)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
