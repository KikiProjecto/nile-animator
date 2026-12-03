#!/usr/bin/env python3
"""Create an original Three.js or Blender project without downloading dependencies."""
import argparse
import json
import math
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]

def create(path, engine, duration=60, width=1080, height=1920, fps=30):
    path = path.expanduser().resolve()
    if path.exists():
        raise ValueError('Project already exists; choose a fresh path')
    if path == ROOT or path.is_relative_to(ROOT):
        raise ValueError('Keep production projects outside the installed skill')
    if (not math.isfinite(duration) or not 0 < duration or min(width, height, fps) <= 0
            or width % 2 or height % 2):
        raise ValueError('Duration/fps must be positive and dimensions must be positive even numbers for H.264')
    if not math.isclose(duration * fps, round(duration * fps), abs_tol=1e-7, rel_tol=0):
        raise ValueError('Duration must represent a whole number of frames at the selected fps')
    shutil.copytree(ROOT / 'templates' / engine, path)
    for directory in ['assets', 'audio', 'out', 'proof', 'evidence']:
        (path / directory).mkdir(exist_ok=True)
    contract = {'title': path.name, 'engine': engine, 'duration': duration, 'width': width,
                'height': height, 'fps': fps, 'technique': 'real mesh 3D',
                'language': None, 'style': 'unselected; set before production',
                'narration': 'pending measured recording', 'music': 'pending licensed/original selection',
                'sfx': 'pending action ledger', 'human_listening': 'not performed',
                'purpose': 'Original technical starter; not a completed film'}
    (path / 'project.json').write_text(json.dumps(contract, indent=2) + '\n')
    shutil.copyfile(ROOT / 'templates/shot-ledger.csv', path / 'shot-ledger.csv')
    return path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('path', type=Path)
    p.add_argument('--engine', choices=['threejs', 'blender'], default='threejs')
    p.add_argument('--duration', type=float, default=60)
    p.add_argument('--width', type=int, default=1080)
    p.add_argument('--height', type=int, default=1920)
    p.add_argument('--fps', type=int, default=30)
    a = p.parse_args()
    try:
        print(create(**vars(a)))
    except (ValueError, OSError) as e:
        p.exit(2, f'{e}\n')

if __name__ == '__main__':
    main()
