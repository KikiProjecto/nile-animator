#!/usr/bin/env python3
"""Measure low, mid and high RMS energy per film frame in an aligned mix."""

import argparse
import csv
from array import array
from fractions import Fraction
from math import log10
from pathlib import Path
import subprocess
import sys

RATE = 24000
BANDS = ((35, 140), (300, 2000), (3500, 10500))


def measure(mix, ffmpeg, fps):
    filters = [
        f"[0:a:0]aresample={RATE}:async=1:first_pts=0,"
        "aformat=sample_fmts=fltp:channel_layouts=mono,asplit=3[a0][a1][a2]"
    ]
    for i, (low, high) in enumerate(BANDS):
        filters.append(f"[a{i}]highpass=f={low},lowpass=f={high}[b{i}]")
    filters.append("[b0][b1][b2]join=inputs=3:channel_layout=3.0:"
                   "map=0.0-FL|1.0-FR|2.0-FC[bands]")
    raw = subprocess.run(
        [ffmpeg, "-v", "error", "-xerror", "-i", str(mix),
         "-filter_complex", ";".join(filters), "-map", "[bands]",
         "-c:a", "pcm_f32le", "-f", "f32le", "-"],
        check=True, stdout=subprocess.PIPE,
    ).stdout
    samples = array("f")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    if not samples:
        raise ValueError("The mix contains no audio samples.")
    length = len(samples) // len(BANDS)
    frame, start = 0, 0
    while start < length:
        end = min(length, round((frame + 1) * RATE / fps))
        levels = []
        for band in range(len(BANDS)):
            chunk = samples[3 * start + band:3 * end:3]
            power = sum(x * x for x in chunk) / len(chunk)
            levels.append(round(10 * log10(max(1e-12, power)), 2))
        yield (frame + 1, round(float(frame / fps), 6), *levels)
        frame, start = frame + 1, end


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mix", required=True, type=Path, help="Short final mix starting at film time zero.")
    parser.add_argument("--out", required=True, type=Path, help="CSV path, separate from the input.")
    parser.add_argument("--fps", type=Fraction, default=Fraction(24), help="Film frame rate, e.g. 24 or 30000/1001.")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if not 0 < args.fps <= RATE:
        parser.error(f"The frame rate must be positive and at most {RATE}.")
    if args.mix.resolve() == args.out.resolve() or (args.out.exists() and args.mix.exists() and args.mix.samefile(args.out)):
        parser.error("Choose a CSV path separate from the input mix.")
    try:
        rows = list(measure(args.mix, args.ffmpeg, args.fps))
        with args.out.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(("frame", "film_seconds", "low_dbfs", "mid_dbfs", "high_dbfs"))
            writer.writerows(rows)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Could not measure the mix. {error}\n")


if __name__ == "__main__":
    main()
