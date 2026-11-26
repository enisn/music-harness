#!/usr/bin/env python3
"""
Browse and download CC0 1.0 acoustic instruments directly from Versilian Studios
Community Sample Library (github.com/sgossner/VCSL) — zero API key required!

Examples:
  python3 tools/fetch_vcsl.py --search harp
  python3 tools/fetch_vcsl.py --dir "Strings/Plucked Strings/Harp" --dest instruments/custom/vcsl_harp --filter "rr1" --limit 16
"""

import os
import sys
import json
import urllib.parse
import urllib.request
import argparse

API_BASE = "https://api.github.com/repos/sgossner/VCSL"
RAW_BASE = "https://raw.githubusercontent.com/sgossner/VCSL/master"


def gh_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "music-harness/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def cmd_search(query):
    tree = gh_json(f"{API_BASE}/git/trees/master?recursive=1")["tree"]
    q = query.lower()
    dirs = {}
    for item in tree:
        if item["type"] == "blob" and item["path"].lower().endswith(".wav") and q in item["path"].lower():
            d = os.path.dirname(item["path"])
            dirs[d] = dirs.get(d, 0) + 1
    if not dirs:
        print(f"No VCSL WAV directories matched '{query}'.")
        return
    for d, cnt in sorted(dirs.items()):
        print(f"  [{cnt:3d} wavs]  {d}")


def cmd_fetch(vcsl_dir, dest, name_filter=None, limit=20):
    enc = urllib.parse.quote(vcsl_dir.strip("/"))
    items = gh_json(f"{API_BASE}/contents/{enc}")
    wavs = [it for it in items if it["type"] == "file" and it["name"].lower().endswith(".wav")]
    if name_filter:
        nf = name_filter.lower()
        wavs = [it for it in wavs if nf in it["name"].lower()]
    wavs = wavs[:limit]
    if not wavs:
        sys.exit(f"No matching WAV files found in VCSL dir '{vcsl_dir}'.")

    os.makedirs(dest, exist_ok=True)
    downloaded = []
    for it in wavs:
        out_path = os.path.join(dest, it["name"])
        if os.path.exists(out_path):
            print(f"  [cached] {it['name']}")
            downloaded.append(out_path)
            continue
        url = it["download_url"]
        print(f"  [fetch]  {it['name']}")
        req = urllib.request.Request(url, headers={"User-Agent": "music-harness/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r, open(out_path, "wb") as f:
            f.write(r.read())
        downloaded.append(out_path)

    print(f"\nDownloaded {len(downloaded)} CC0 1.0 WAVs to {dest}")
    print("Next step (calibrate & generate custom registry manifest):")
    print(f"  python3 tools/analyze_sample.py {dest}/*.wav --emit-json {os.path.basename(dest)} --out {dest}/manifest.json")


def main():
    p = argparse.ArgumentParser(description="Search & download CC0 1.0 instruments from VCSL (GitHub).")
    p.add_argument("--search", default=None, help="Search VCSL WAV directories by keyword (e.g. 'harp', 'flute', 'taiko')")
    p.add_argument("--dir", default=None, help="Exact VCSL directory path to download WAVs from")
    p.add_argument("--dest", default=None, help="Destination directory (e.g. instruments/custom/harp)")
    p.add_argument("--filter", default=None, help="Optional filename substring filter (e.g. 'rr1' or 'Sus')")
    p.add_argument("--limit", type=int, default=20, help="Max WAV files to download (default 20)")
    args = p.parse_args()

    if args.search:
        cmd_search(args.search)
    elif args.dir and args.dest:
        cmd_fetch(args.dir, args.dest, name_filter=args.filter, limit=args.limit)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
