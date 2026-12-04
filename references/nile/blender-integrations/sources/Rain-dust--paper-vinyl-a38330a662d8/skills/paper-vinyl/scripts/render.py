#!/usr/bin/env python3
"""Render the bundled or adapted Paper Vinyl scene with Blender and FFmpeg."""
import argparse
import json
from math import isfinite
from pathlib import Path
import re
import shutil
import subprocess
import sys

from score import CUES, LENGTH, TRACK_LENGTH, write_score

ASSETS = Path(__file__).resolve().parent.parent / "assets"
sys.path.insert(0, str(ASSETS))
from control_room_cues import LENGTH as CONTROL_ROOM_LENGTH, cue_times
from control_room_score import write_control_room_score
from world_timeline import read_timeline


def executable(value, label):
    path = Path(value).expanduser()
    match = shutil.which(value) or (str(path.resolve()) if path.is_file() else None)
    if not match and label == "Blender" and sys.platform == "darwin":
        mac_path = Path("/Applications/Blender.app/Contents/MacOS/Blender")
        match = str(mac_path) if mac_path.is_file() else None
    if not match:
        raise ValueError(f"{label} executable not found. Pass its path using --{label.lower()}.")
    return match


def read_config(path, control_room=False):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("The scene configuration must be a JSON object.")
    common = {"title", "materials", "sans_font"}
    scene_keys = {"artist_credit", "onsets"} if control_room else {"street_backdrop", "shore_backdrop", "serif_font"}
    unknown = set(data) - common - scene_keys
    if unknown:
        raise ValueError(f"Unknown scene setting(s): {', '.join(sorted(unknown))}")
    if "title" in data and (not isinstance(data["title"], str) or not 1 <= len(data["title"].strip()) <= 38):
        raise ValueError("title must contain 1–38 characters.")
    if "artist_credit" in data and (not isinstance(data["artist_credit"], str)
                                    or not 1 <= len(data["artist_credit"].strip()) <= 26):
        raise ValueError("artist_credit must contain 1–26 characters.")
    if control_room:
        cue_times(data)

    def hex_color(color):
        return isinstance(color, str) and bool(re.fullmatch(r"[0-9a-fA-F]{6}", color))
    for key in ("street_backdrop", "shore_backdrop"):
        if key in data and (not isinstance(data[key], list) or len(data[key]) != 2 or not all(map(hex_color, data[key]))):
            raise ValueError(f"{key} must contain two six-digit hex colors without #.")
    if "materials" in data and (not isinstance(data["materials"], dict)
                                or not all(map(hex_color, data["materials"].values()))):
        raise ValueError("materials must map an existing material name to a six-digit hex color.")
    for key in ("sans_font", "serif_font"):
        if key in data:
            font = data[key]
            if not isinstance(font,str) or not (path.parent / Path(font).expanduser()).is_file():
                raise ValueError(f"{key} must point to a readable font, relative to the config or absolute.")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New or empty output directory")
    parser.add_argument("--preset", choices=("sidewalk","control-room"), default="sidewalk")
    parser.add_argument("--scene", type=Path)
    parser.add_argument("--world", type=Path, help="New world Python module for the blank stylus rig")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--mode", choices=("proof","preview","final"), default="final")
    parser.add_argument("--engine", choices=("eevee","cycles"), default="eevee")
    parser.add_argument("--blender", default="blender")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--review-spec",type=Path,help="Same-pose rest controls for a recurring physical action. Verify the encoded movie before reporting completion.")
    parser.add_argument("--tracks", nargs=2, metavar=("SIDE_A","SIDE_B"), type=Path,
                        help="Optional local audio tracks you can use in the output")
    parser.add_argument("--soundtrack", type=Path,
                        help="Local master aligned to film time zero, for --world or Control Room.")
    parser.add_argument("--track-starts", nargs=2, type=float, default=(0.,0.), metavar=("A","B"),
                        help="Cue offsets in the input tracks, in seconds")
    args = parser.parse_args()
    try:
        if args.review_spec and (args.mode=="proof" or not args.review_spec.is_file()):
            raise ValueError("--review-spec requires a readable control spec and a movie output mode.")
        blender = executable(args.blender,"Blender")
        control_room = args.preset == "control-room"
        world = args.world.expanduser().resolve() if args.world else None
        if world:
            if args.scene or control_room or args.tracks:
                raise ValueError("--world uses the blank stylus rig and a single aligned soundtrack.")
            if not world.is_file():
                raise ValueError(f"World module not found: {world}")
            scene = ASSETS/"stylus_stage.py"
            config = args.config.expanduser().resolve() if args.config else None
            timeline = read_timeline(json.loads(config.read_text(encoding="utf-8-sig")) if config else {})
            length, fps = timeline.duration, timeline.fps
        else:
            fps = 24
            scene = (args.scene or ASSETS/("control_room.py" if control_room else "sidewalk_groove.py")).resolve()
            config = (args.config or ASSETS/("control_room.json" if control_room else "scene.json")).resolve()
            length = CONTROL_ROOM_LENGTH if control_room else LENGTH
            settings = read_config(config, control_room)
        if control_room and args.tracks:
            raise ValueError("Control Room uses --soundtrack for an aligned single-track master.")
        if args.soundtrack and not (control_room or world):
            raise ValueError("--soundtrack requires --world or --preset control-room.")
        out = args.out.expanduser().resolve()
        if not scene.is_file():
            raise ValueError(f"Scene not found: {scene}")
        if out.exists() and (not out.is_dir() or any(out.iterdir())):
            raise ValueError(f"Choose a new or empty output directory: {out}")
        ffmpeg = executable(args.ffmpeg,"FFmpeg") if args.mode != "proof" else None
        if args.tracks and any(not path.expanduser().is_file() for path in args.tracks):
            raise ValueError("Both audio inputs must be readable local files.")
        if any(not isfinite(n) or n < 0 for n in args.track_starts):
            raise ValueError("Track offsets must be finite and nonnegative.")
        if args.soundtrack:
            sound = args.soundtrack.expanduser().resolve()
            if not sound.is_file():
                raise ValueError("The soundtrack must be a readable local file.")
            if ffmpeg:
                subprocess.run([ffmpeg,"-v","error","-xerror","-i",str(sound),
                                "-map","0:a:0","-t","0.5","-f","null","-"],check=True)
        if args.tracks and ffmpeg:
            for track,start in zip(args.tracks,args.track_starts):
                subprocess.run([ffmpeg,"-v","error","-xerror","-ss",str(start),"-i",str(track.expanduser().resolve()),
                                "-map","0:a:0","-t","0.5","-f","null","-"],check=True)
        out.mkdir(parents=True,exist_ok=True)
        bake = [blender,"-b","--factory-startup","--python-exit-code","1","-P",str(scene),
                "--","--out",str(out),"--mode",args.mode,"--engine",args.engine]
        if config:
            bake += ["--config",str(config)]
        if world:
            bake += ["--world",str(world)]
            if args.soundtrack:
                bake += ["--project-sound",str(sound)]
        subprocess.run(bake,check=True)
        if args.mode=="proof":
            print(f"Proof frames and editable scene: {out}")
            return 0
        video_input=out/"frames"/"s_%04d.png"
        for frame in range(1,round(length*fps)+1):
            if not (video_input.parent / f"s_{frame:04d}.png").is_file():
                raise ValueError(f"Missing rendered frame {frame}.")
        if not args.soundtrack and not world:
            sound=out/"soundtrack.wav"
            if control_room:
                write_control_room_score(sound, settings)
            else:
                write_score(sound,music=not args.tracks)
        command=[ffmpeg,"-hide_banner","-loglevel","error","-n","-framerate",str(fps),"-i",str(video_input)]
        if world and not args.soundtrack:
            command+=["-f","lavfi","-t",str(length),"-i","anullsrc=r=48000:cl=stereo"]
        else:
            command+=["-i",str(sound)]
        if args.tracks:
            for path in args.tracks:
                command+=["-i",str(path.expanduser().resolve())]
            filters=[]
            for i,(start,cue) in enumerate(zip(args.track_starts,CUES)):
                filters.append(f"[{i+2}:a]atrim=start={start}:duration={TRACK_LENGTH},asetpts=PTS-STARTPTS,"
                               f"aresample=48000,aformat=channel_layouts=stereo,volume=0.70,"
                               f"afade=t=in:d=0.03,afade=t=out:st={TRACK_LENGTH-.1}:d=0.1,"
                               f"adelay={round(cue*48000)}S:all=1[track{i}]")
            filters.append("[1:a][track0][track1]amix=inputs=3:duration=first:normalize=0,"
                           "alimiter=limit=0.91:level=false:latency=1[audio]")
            command+=["-filter_complex",";".join(filters),"-map","0:v:0","-map","[audio]"]
        else:
            command+=["-map","0:v:0","-map","1:a:0"]
        if args.soundtrack:
            command+=["-af",f"aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={length}"]
        output=out/"paper-vinyl.mp4"
        command+=["-vf","scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p",
                  "-colorspace","bt709","-color_range","tv","-color_primaries","bt709","-color_trc","iec61966-2-1" if control_room or world else "bt709",
                  "-c:v","libx264","-crf","17","-c:a","aac","-b:a","192k","-movflags","+faststart",str(output)]
        subprocess.run(command,check=True)
        subprocess.run([ffmpeg,"-v","error","-xerror","-i",str(output),"-map","0:v:0","-map","0:a:0",
                        "-f","null","-"],check=True)
        if args.review_spec:
            subprocess.run([sys.executable,str(Path(__file__).with_name("first_pass.py")),str(output),str(args.review_spec),"--out",str(out/"contact-readback.json"),"--ffmpeg",ffmpeg],check=True)
        print(f"Finished film: {output}")
        return 0
    except (OSError,ValueError,subprocess.CalledProcessError) as error:
        parser.exit(1,f"Paper Vinyl: {error}\n")


if __name__=="__main__":
    sys.exit(main())
