"""Align an already-heard pulse to attacks in one section of an aligned mix."""
import argparse
from array import array
import json
import math
from pathlib import Path
from statistics import median
import subprocess
import sys

RATE = 12000
HOP = 48
STEP = HOP / RATE
BANDS = {"low": (36, 180), "mid": (180, 2200), "high": (2200, 5400)}


def attacks(path, ffmpeg, band):
    low, high = BANDS[band]
    filters = f"aresample={RATE}:async=1:first_pts=0,highpass=f={low},lowpass=f={high}"
    raw = subprocess.check_output([ffmpeg, "-nostdin", "-v", "error", "-i", str(path),
                                   "-map", "0:a:0", "-ac", "1", "-af", filters,
                                   "-ar", str(RATE), "-f", "s16le", "-"])
    samples = array("h", raw)
    if sys.byteorder != "little":
        samples.byteswap()
    if not samples:
        raise ValueError("No decoded audio samples.")
    envelope = []
    for offset in range(0, len(samples), HOP):
        block = samples[offset:offset + HOP]
        rms = math.sqrt(sum(x*x for x in block) / len(block)) / 32768
        envelope.append(math.log1p(40 * rms))
    rises = [max(0., level - envelope[max(0, i-2)]) for i, level in enumerate(envelope)]
    return rises, len(samples) / RATE


def score(rises, first, last, intervals, fps, window):
    period = (last-first) / intervals
    window = min(window, period * .28)
    candidates = []
    for i in range(intervals + 1):
        expected = first + i*period
        a = max(0, math.ceil((expected-window)/STEP))
        b = min(len(rises), math.floor((expected+window)/STEP)+1)
        if b <= a:
            raise ValueError("No samples within the attack window.")
        peak = max(range(a,b), key=lambda j: rises[j] / (1+.35*((j*STEP-expected)/window)**2))
        # Backtrack the rising edge of the selected attack, not a later bass maximum.
        lead = peak
        while lead > a and rises[lead-1] >= max(.001, .30*rises[peak]):
            lead -= 1
        candidates.append((expected, lead, rises[peak]))
    typical = median(sorted(value for _,_,value in candidates)[len(candidates)//2:])
    rows = []
    for i,(expected, lead, strength) in enumerate(candidates):
        present = strength >= max(.012, .16*typical)
        t = lead*STEP
        rows.append(dict(index=i, expected_seconds=round(expected,5),
                         status="candidate" if present else "review",
                         onset_seconds=round(t,5) if present else None,
                         frame=1+round(t*fps) if present else None,
                         attack_strength=round(strength,4)))
    return {"period_seconds": round(period,6), "fps": fps, "events": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mix", required=True, type=Path)
    parser.add_argument("--first", required=True, type=float, help="First tapped attack in film seconds.")
    parser.add_argument("--last", required=True, type=float, help="Last tapped attack in this section.")
    parser.add_argument("--intervals", required=True, type=int, help="Count gaps, including intentional rests.")
    parser.add_argument("--fps", required=True, type=float)
    parser.add_argument("--band", choices=BANDS, default="low")
    parser.add_argument("--window-ms", type=float, default=45.)
    parser.add_argument("--out", type=Path, required=True, help="New JSON path.")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if not all(map(math.isfinite,(args.first,args.last,args.fps,args.window_ms))) or not (
            0 <= args.first < args.last and args.fps > 0 and args.intervals >= 1 and args.window_ms >= 4):
        parser.error("Check the two tap times, positive fps, interval count and search window (>=4 ms).")
    try:
        rises,duration = attacks(args.mix,args.ffmpeg,args.band)
        if args.last >= duration:
            raise ValueError("The last anchor is outside the recording.")
        data = score(rises,args.first,args.last,args.intervals,args.fps,args.window_ms/1000)
        data["band"] = args.band
        args.out.parent.mkdir(parents=True,exist_ok=True)
        with args.out.open("x",encoding="utf8") as f:
            json.dump(data,f,indent=2,allow_nan=False)
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        parser.exit(1,f"Paper Vinyl: {exc}\n")


if __name__ == "__main__":
    main()
