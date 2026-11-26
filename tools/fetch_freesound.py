#!/usr/bin/env python3
"""
Search & download strictly CC0 1.0 sounds from Freesound API v2.
Automatically converts HQ previews to 44.1 kHz stereo WAV and logs provenance
to instruments/CREDITS.tsv!

Token lookup order:
  1. $FREESOUND_TOKEN environment variable
  2. ~/.config/music-harness/freesound.token
  3. ~/.config/steppe-kings-soundtrack/freesound.token

Examples:
  python3 tools/fetch_freesound.py --search "oud note" --limit 10
  python3 tools/fetch_freesound.py --download 361576 361573 --dest instruments/custom/my_lute
"""

import os
import sys
import json
import subprocess
import urllib.parse
import urllib.request
import argparse

HARNESS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDITS_TSV = os.path.join(HARNESS_ROOT, "instruments", "CREDITS.tsv")


def get_token():
    if os.environ.get("FREESOUND_TOKEN"):
        return os.environ["FREESOUND_TOKEN"].strip()
    for p in (
        os.path.expanduser("~/.config/music-harness/freesound.token"),
        os.path.expanduser("~/.config/steppe-kings-soundtrack/freesound.token"),
    ):
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                tok = f.read().strip()
            if tok:
                return tok
    sys.exit(
        "No Freesound API token found. Get a free API key at https://freesound.org/apiv2/apply/ "
        "and save it to ~/.config/music-harness/freesound.token (chmod 600) or set $FREESOUND_TOKEN."
    )


def fs_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "music-harness/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def cmd_search(query, limit=12):
    tok = get_token()
    params = urllib.parse.urlencode({
        "query": query,
        "filter": 'license:"Creative Commons 0"',
        "fields": "id,name,username,duration,license",
        "page_size": limit,
        "token": tok,
    })
    data = fs_json(f"https://freesound.org/apiv2/search/text/?{params}")
    results = data.get("results", [])
    print(f"Found {data.get('count', 0)} CC0 sounds for '{query}' (showing {len(results)}):\n")
    for s in results:
        print(f"  ID={s['id']:8d}  dur={s['duration']:5.1f}s  by={s['username'][:18]:18s}  {s['name']}")


def cmd_download(ids, dest):
    tok = get_token()
    os.makedirs(dest, exist_ok=True)
    if not os.path.exists(CREDITS_TSV):
        with open(CREDITS_TSV, "w", encoding="utf-8") as f:
            f.write("id\tfile\tauthor\tlicense\turl\n")

    for sid in ids:
        info = fs_json(
            f"https://freesound.org/apiv2/sounds/{sid}/?fields=id,name,username,license,url,previews&token={tok}"
        )
        lic = info.get("license", "")
        if "zero/1.0" not in lic and "Creative Commons 0" not in lic:
            print(f"  [SKIP] ID={sid} is NOT CC0 1.0 ({lic})! Refusing non-CC0 download.")
            continue
        mp3_url = info.get("previews", {}).get("preview-hq-mp3")
        if not mp3_url:
            print(f"  [SKIP] ID={sid} has no HQ preview URL.")
            continue
        safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in info["name"])[:48].strip("_")
        tmp_mp3 = os.path.join(dest, f"{sid}_{safe}.mp3")
        out_wav = os.path.join(dest, f"{sid}_{safe}.wav")
        print(f"  [fetch] ID={sid} -> {os.path.basename(out_wav)}")
        req = urllib.request.Request(mp3_url, headers={"User-Agent": "music-harness/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r, open(tmp_mp3, "wb") as f:
            f.write(r.read())
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", tmp_mp3, "-ar", "44100", "-ac", "2", out_wav],
            check=True,
        )
        os.remove(tmp_mp3)
        with open(CREDITS_TSV, "a", encoding="utf-8") as f:
            f.write(f"{sid}\t{os.path.relpath(out_wav, HARNESS_ROOT)}\t{info['username']}\tCC0 1.0\t{info.get('url', '')}\n")

    print(f"\nDone! Next step (calibrate & emit custom manifest):")
    print(f"  python3 tools/analyze_sample.py {dest}/*.wav --emit-json {os.path.basename(dest)} --out {dest}/manifest.json")


def main():
    p = argparse.ArgumentParser(description="Search & download strictly CC0 1.0 sounds from Freesound API v2.")
    p.add_argument("--search", default=None, help="Search query (strictly filtered to CC0 1.0)")
    p.add_argument("--limit", type=int, default=12)
    p.add_argument("--download", nargs="+", type=int, default=None, help="One or more Freesound sound IDs")
    p.add_argument("--dest", default=None, help="Destination directory under instruments/custom/<name>")
    args = p.parse_args()

    if args.search:
        cmd_search(args.search, limit=args.limit)
    elif args.download and args.dest:
        cmd_download(args.download, args.dest)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
