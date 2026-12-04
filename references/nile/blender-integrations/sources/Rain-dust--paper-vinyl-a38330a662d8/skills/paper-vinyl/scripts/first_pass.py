"""Measure a recurring physical action in decoded frames against the identical pose with the actor at rest."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(movie, spec_path, ffmpeg="ffmpeg"):
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    w, h = spec["size"]
    if not (w>0 and h>0 and 1<=spec["min_delta"]<=255 and 1<=spec["min_area_px"]<=w*h):
        raise ValueError("Use positive display dimensions and a measurable area/contrast threshold.")
    qx,qy,qX,qY=spec["quiet_roi"]
    if not 0<=qx<qX<=w or not 0<=qy<qY<=h:
        raise ValueError("Quiet patch lies outside the frame.")
    events = spec["contacts"]
    if len(events) < 3 or len({e["frame"] for e in events}) != len(events):
        raise ValueError("Supply at least three distinct contact frames.")
    frames = [e["frame"] for e in events]
    if frames != sorted(frames) or min(frames) < 0:
        raise ValueError("Frames must be ordered zero-based display indices.")
    exp = "+".join("eq(n\\,%d)" % f for f in frames)
    raw = subprocess.check_output([ffmpeg,"-v","error","-i",str(movie),"-an","-vf",
        f"select={exp},scale={w}:{h}:flags=lanczos","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"])
    a = np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
    if len(a) != len(frames):
        raise ValueError("Movie ends before the last contact.")
    rows = []
    for current, event in zip(a,events):
        rest = np.asarray(Image.open(spec_path.parent/event["rest"]).convert("RGB"))
        if rest.shape != current.shape:
            raise ValueError("Control image must use the declared display dimensions.")
        x,y,X,Y = event["roi"]
        if not 0<=x<X<=w or not 0<=y<Y<=h:
            raise ValueError("Invalid actor region.")
        diff = np.abs(current.astype("int16")-rest).max(axis=2)
        # A quiet reference patch compensates for JPEG and display resampling.
        qx,qy,qX,qY=spec["quiet_roi"]
        quiet = diff[qy:qY,qx:qX]
        threshold=max(spec["min_delta"],int(np.percentile(quiet,99))+3)
        mask=diff[y:Y,x:X]>=threshold
        count=int(mask.sum())
        row=dict(frame=event["frame"],pixels=count,threshold=threshold,pass_contact=count>=spec["min_area_px"])
        if "min_peak_fraction" in spec:
            if not 0 < spec["min_peak_fraction"] <= 1:
                raise ValueError("Peak coverage must be in (0,1].")
            peak=np.asarray(Image.open(spec_path.parent/event["peak"]).convert("RGB"))
            if peak.shape!=rest.shape:
                raise ValueError("Designed stroke and rest frame must share dimensions.")
            target=peak[y:Y,x:X].astype("int16")-rest[y:Y,x:X]
            intended=np.abs(target).max(axis=2)>=threshold
            if int(intended.sum()) < spec["min_area_px"]:
                raise ValueError("Designed full stroke has insufficient visible area.")
            # Check the direction of the intended color change as well as its location.
            observed=current[y:Y,x:X].astype("float32")-rest[y:Y,x:X]
            projected=np.sum(observed*target,axis=2)/np.maximum(1,np.sum(target.astype("float32")**2,axis=2))
            matched=mask & intended & (projected>=.25)
            coverage=float(matched.sum()/intended.sum())
            row.update(designed_pixels=int(intended.sum()),peak_fraction=round(coverage,4))
            row["pass_contact"] = bool(row["pass_contact"] and coverage>=spec["min_peak_fraction"])
        rows.append(row)
    return dict(movie_sha256=digest(movie),spec_sha256=digest(spec_path),size=[w,h],
                passed=all(r["pass_contact"] for r in rows),contacts=rows)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie",type=Path)
    parser.add_argument("spec",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--ffmpeg",default="ffmpeg")
    args=parser.parse_args()
    result=run(args.movie,args.spec,args.ffmpeg)
    args.out.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(f'{sum(e["pass_contact"] for e in result["contacts"])}/{len(result["contacts"])} contacts')
    raise SystemExit(0 if result["passed"] else 1)
