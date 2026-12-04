"""Render a frame-aligned, sound-on excerpt from a baked Blender scene.

Run inside Blender with an existing .blend open. See references/beat-rehearsal.md.
"""

import argparse
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

import bpy


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mix", required=True, type=Path, help="Audio aligned to film time zero.")
    parser.add_argument("--start", required=True, type=Fraction, help="Start in film seconds.")
    parser.add_argument("--end", required=True, type=Fraction, help="Exclusive end in film seconds.")
    parser.add_argument("--out", required=True, type=Path, help="New MP4 file.")
    parser.add_argument("--percent", type=int, default=50, help="Maximum render percentage.")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args(argv)
    scene = bpy.context.scene
    rate = Fraction(scene.render.fps) / Fraction(str(round(scene.render.fps_base, 6)))
    count = scene.frame_end - scene.frame_start + 1
    if not 0 <= args.start < args.end <= count / rate:
        parser.error(f"Choose a range within the {float(count / rate):.6f} s scene.")
    if not 1 <= args.percent <= 100:
        parser.error("--percent must be from 1 to 100.")
    mix = args.mix.expanduser().resolve()
    out = args.out.expanduser().resolve()
    if not mix.is_file():
        parser.error(f"Aligned mix not found: {mix}")
    if out.suffix.lower() != ".mp4" or out.exists():
        parser.error("--out must name a new .mp4 file.")
    ffmpeg = shutil.which(args.ffmpeg)
    if not ffmpeg:
        parser.error(f"FFmpeg not found: {args.ffmpeg}")

    # Include every display frame touched by [start, end). Cut the audio to the same bounds.
    first = floor(args.start * rate)
    stop = ceil(args.end * rate)
    sample_rate = 48000
    sample_in = round(first * sample_rate / rate)
    sample_out = round(stop * sample_rate / rate)
    out.parent.mkdir(parents=True, exist_ok=True)
    command = [ffmpeg, "-nostdin", "-v", "error", "-xerror", "-n"]
    with tempfile.TemporaryDirectory(prefix="paper-vinyl-", dir=out.parent) as scratch:
        temp = Path(scratch)
        wav = temp / "phrase.wav"
        filters = (f"aresample={sample_rate}:async=1:first_pts=0,"
                   f"atrim=start_sample={sample_in}:end_sample={sample_out},asetpts=PTS-STARTPTS")
        subprocess.run(command + ["-i", str(mix), "-map", "0:a:0", "-af", filters,
                                  "-ac", "2", "-c:a", "pcm_s16le", str(wav)], check=True)
        with wave.open(str(wav), "rb") as audio:
            if audio.getnframes() != sample_out - sample_in:
                raise ValueError("The aligned mix does not cover the requested scene frames.")

        render = scene.render
        render.resolution_percentage = min(render.resolution_percentage, args.percent)
        if hasattr(render.image_settings, "media_type"):
            render.image_settings.media_type = "IMAGE"
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        render.image_settings.color_depth = "8"
        render.use_file_extension = True
        # Drivers, caches and camera cuts can depend on the original scene range.
        for index, offset in enumerate(range(first, stop)):
            frame = scene.frame_start + offset
            scene.frame_set(frame)
            render.filepath = str(temp / f"frame_{index:06d}.png")
            if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
                raise RuntimeError(f"Blender did not render scene frame {frame}.")

        video = temp / "rehearsal.mp4"
        subprocess.run(command + [
            "-framerate", str(rate), "-start_number", "0",
            "-i", str(temp / "frame_%06d.png"), "-i", str(wav),
            "-map", "0:v:0", "-map", "1:a:0", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-b:a", "192k", "-movflags", "+faststart", str(video)
        ], check=True)
        with video.open("rb") as source, out.open("xb") as dest:
            try:
                shutil.copyfileobj(source, dest)
            except OSError:
                dest.close()
                out.unlink(missing_ok=True)
                raise
    print(f"Rehearsal: {out} | film {float(first / rate):.6f} to {float(stop / rate):.6f} s"
          f" | {stop - first} frames at {rate} fps")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
