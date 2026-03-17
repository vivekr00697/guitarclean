"""
batch.py — Process an entire folder of recordings with GuitarClean.

Usage:
    python batch.py ./recordings ./cleaned
"""

import os
import sys
import argparse
from pathlib import Path
from main import process

SUPPORTED = {".wav", ".flac", ".mp3", ".ogg", ".aiff"}

def batch_process(input_dir: str, output_dir: str, **kwargs):
    input_dir  = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    files = [f for f in input_dir.iterdir() if f.suffix.lower() in SUPPORTED]
    if not files:
        print(f"[!] No supported audio files found in {input_dir}")
        return

    print(f"[+] Found {len(files)} file(s) to process\n")
    for i, f in enumerate(files, 1):
        out = output_dir / f"{f.stem}_clean.wav"
        print(f"── [{i}/{len(files)}] {f.name}")
        try:
            process(str(f), str(out), **kwargs)
        except Exception as e:
            print(f"    [!] Failed: {e}")
        print()

    print(f"[✓] Done. Cleaned files saved to: {output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch process audio files with GuitarClean")
    parser.add_argument("input_dir",  help="Folder containing raw recordings")
    parser.add_argument("output_dir", help="Folder to save cleaned recordings")
    parser.add_argument("--noise-reduction", type=float, default=0.85)
    parser.add_argument("--fret-suppression", type=float, default=0.6)
    parser.add_argument("--stationary", action="store_true")
    args = parser.parse_args()

    batch_process(
        args.input_dir,
        args.output_dir,
        noise_reduction=args.noise_reduction,
        fret_suppression=args.fret_suppression,
        stationary=args.stationary,
    )