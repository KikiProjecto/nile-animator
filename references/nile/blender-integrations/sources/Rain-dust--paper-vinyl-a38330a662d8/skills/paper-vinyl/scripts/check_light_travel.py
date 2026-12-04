#!/usr/bin/env python3
"""Read travelling light back from fixed regions of a short, encoded shot."""

import argparse
from bisect import bisect_left, bisect_right
import json
from math import isfinite
import subprocess


def point(value):
    try:
        x, y = map(int, value.split(","))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use a pixel position such as 240,180.") from exc
    return x, y


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--film", required=True)
    p.add_argument("--at", type=float, nargs="+", required=True, help="Attack times from the first picture, in seconds.")
    p.add_argument("--points", type=point, nargs="+", required=True, help="Fixed pixels ordered along propagation, from near to far.")
    p.add_argument("--radius", type=int, default=1, help="Half-width of each square averaging region in pixels.")
    p.add_argument("--before", type=float, default=.10, help="Quiet baseline before each attack, in seconds.")
    p.add_argument("--after", type=float, default=.30, help="End of each response window after the attack, in seconds.")
    p.add_argument("--min-rise", type=int, help="Require this increase in gray level above the pre-attack baseline (0–255).")
    p.add_argument("--expect-order", action="store_true", help="Fail if a farther region does not peak on a later picture.")
    p.add_argument("--ffmpeg", default="ffmpeg")
    p.add_argument("--ffprobe", default="ffprobe")
    args = p.parse_args()
    coords = args.points
    if len(set(coords)) != len(coords) or len(coords) < 2:
        p.error("Provide at least two distinct sample regions.")
    if args.radius < 0 or not all(isfinite(t) and t > 0 for t in (args.before, args.after, *args.at)):
        p.error("Use positive finite times and a nonnegative radius.")
    if args.min_rise is not None and not 0 <= args.min_rise <= 255:
        p.error("--min-rise uses the 0–255 gray scale.")

    def run(command):
        return subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout

    try:
        metadata = json.loads(run([args.ffprobe, "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height:frame=best_effort_timestamp_time", "-of", "json", args.film]))
        stream = metadata["streams"][0]
        pts = [float(f["best_effort_timestamp_time"]) for f in metadata["frames"]]
        times = [v - pts[0] for v in pts]
        r = args.radius
        if any(x-r < 0 or y-r < 0 or x+r >= stream["width"] or y+r >= stream["height"] for x,y in coords):
            p.error("One of the regions extends outside the coded picture.")
        n = len(coords)
        filters = [f"[0:v:0]format=gray,split={n}" + "".join(f"[p{i}]" for i in range(n))]
        for i,(x,y) in enumerate(coords):
            filters.append(f"[p{i}]crop={2*r+1}:{2*r+1}:{x-r}:{y-r},scale=1:1:flags=area[s{i}]")
        filters.append("".join(f"[s{i}]" for i in range(n)) + f"hstack=inputs={n}[trace]")
        trace = run([args.ffmpeg, "-v", "error", "-xerror", "-noautorotate", "-i", args.film,
            "-filter_complex_threads", "1", "-filter_complex", ";".join(filters), "-map", "[trace]",
            "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"])
        if not times or len(trace) != n * len(times):
            p.error("Decoded sample count and video timestamps disagree.")
        rows = []
        passed = True
        for hit in args.at:
            first, contact, end = bisect_left(times, hit-args.before), bisect_left(times, hit), bisect_right(times, hit+args.after)
            if not first < contact < end:
                p.error(f"At {hit:g}s the requested window has no baseline or response pictures.")
            regions = []
            for i, xy in enumerate(coords):
                baseline = sorted(trace[start*n+i] for start in range(first, contact))
                peak = max(range(contact, end), key=lambda j: trace[j*n+i])
                rise = trace[peak*n+i] - baseline[len(baseline)//2]
                regions.append(dict(pixel=xy, frame=peak+1, delay_ms=round(1000*(times[peak]-hit),1), rise=rise))
            ordered = all(a["frame"] < b["frame"] for a,b in zip(regions,regions[1:]))
            rows.append(dict(onset=hit, ordered=ordered, regions=regions))
            if args.expect_order and not ordered:
                passed = False
            if args.min_rise is not None and min(s["rise"] for s in regions) < args.min_rise:
                passed = False
        print(json.dumps(rows, indent=2))
        return 0 if passed else 1
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        p.exit(2, f"Cannot read the light response: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
