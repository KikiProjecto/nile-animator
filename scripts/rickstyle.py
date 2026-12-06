#!/usr/bin/env python3
"""Scaffold and render Rickstyle proof frames with no setup or network actions."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
RESOURCE = ROOT / 'resources/rickstyle'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_resources():
    data = json.loads((RESOURCE / 'SOURCES.json').read_text())
    for row in data['files']:
        path = (RESOURCE / 'upstream' / row['path']).resolve()
        if not path.is_relative_to(RESOURCE) or not path.is_file() or sha(path) != row['sha256']:
            raise ValueError('Pinned Rickstyle source failed integrity: ' + row['path'])
    runtime = json.loads((RESOURCE / 'RUNTIME.json').read_text())
    for row in runtime['files']:
        path = (ROOT / row['path']).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file() or sha(path) != row['sha256']:
            raise ValueError('Rickstyle runtime failed integrity: ' + row['path'])
    return data


def executable(value):
    found = shutil.which(value)
    if not found:
        raise ValueError('Blender was not found; pass --blender /path/to/blender')
    return found


def check(blender):
    verify_resources()
    if importlib.util.find_spec('PIL') is None:
        raise ValueError('Pillow is missing from this Python; use a Python environment with Pillow')
    from PIL import __version__
    result = subprocess.run([executable(blender), '--version'], capture_output=True,
                            text=True, check=True, timeout=30)
    return {'status': 'prerequisites found', 'blender': result.stdout.splitlines()[0],
            'pillow': __version__, 'python': sys.executable,
            'scope': 'Presence and source integrity only. Run preview for actual rendering.'}


def project_path(value):
    path = value.expanduser().resolve()
    if path == ROOT or path.is_relative_to(ROOT):
        raise ValueError('Keep projects outside the installed skill')
    return path


def scaffold(args):
    source = verify_resources()
    path = project_path(args.project)
    if path.exists() or args.project.expanduser().is_symlink():
        raise ValueError('Project already exists; choose a fresh path')
    width, height = (1080, 1920) if args.format == '9:16' else (1920, 1080)
    width = width if args.width is None else args.width
    height = height if args.height is None else args.height
    if min(width, height) < 64 or width % 2 or height % 2:
        raise ValueError('Dimensions must be even integers of at least 64 pixels')
    if not math.isfinite(args.seconds) or args.seconds < 1 or args.seconds > 3600:
        raise ValueError('Seconds must be finite and between 1 and 3600')
    if not math.isclose(args.seconds * 30, round(args.seconds * 30), abs_tol=1e-7, rel_tol=0):
        raise ValueError('Seconds must represent a whole number of frames at 30 fps')
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.nile-rickstyle-', dir=path.parent) as temporary:
        staged = Path(temporary) / path.name
        shutil.copytree(ROOT / 'templates/rickstyle', staged)
        scene = staged / 'scene_rickstyle.py'
        scene.write_text(scene.read_text().replace('__WIDTH__', str(width)).replace('__HEIGHT__', str(height)))
        for name in ['audio', 'frames', 'out', 'evidence']:
            (staged / name).mkdir()
        frames = round(args.seconds * 30)
        (staged / 'timeline.json').write_text(json.dumps({'fps': 30, 'duration': args.seconds,
                                                        'total_frames': frames}, indent=2) + '\n')
        (staged / 'project.json').write_text(json.dumps({
            'engine': 'Blender EEVEE', 'style': 'Rickstyle', 'technique': 'real mesh 3D with curve limbs',
            'width': width, 'height': height, 'fps': 30, 'duration': args.seconds,
            'source_commit': source['commit'], 'purpose': 'Technical proof starter; not a finished film',
            'audio': 'Not produced. Retain measured narration, captions and complete soundtrack for films.'
        }, indent=2) + '\n')
        shutil.copyfile(RESOURCE / 'upstream/LICENSE', staged / 'LICENSE-GrabityMan.txt')
        shutil.copyfile(RESOURCE / 'RUNTIME.json', staged / 'ADAPTATION.json')
        # mkdir is exclusive so a concurrently created user project cannot be overwritten.
        path.mkdir()
        for child in staged.iterdir():
            shutil.move(str(child), path / child.name)
    return {'project': str(path), 'frames': frames, 'status': 'scaffolded; render pending'}


def preview(args):
    check(args.blender)
    path = project_path(args.project)
    scene = path / 'scene_rickstyle.py'
    if not scene.is_file():
        raise ValueError('Scaffold a Rickstyle project first')
    timeline = json.loads((path / 'timeline.json').read_text())
    frames = [int(value) for value in args.frames.split(',')]
    if not frames or any(frame < 1 or frame > timeline['total_frames'] for frame in frames):
        raise ValueError('Every preview frame must be inside the project timeline')
    runs = path / '.gm_logs/lookdev'
    runs.mkdir(parents=True, exist_ok=True)
    proof = Path(tempfile.mkdtemp(prefix='run-', dir=runs))
    # User project scripts are executed only by this explicit preview action.
    generator = path / 'rickstyle_textures.py'
    spec = importlib.util.spec_from_file_location('nile_project_textures', generator)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    textures = path / 'textures'
    receipt = path / 'evidence/texture-source.json'
    identity = {'generator_sha256': sha(generator)}
    if not textures.exists():
        module.generate_rickstyle_pack(textures)
        identity['files'] = [p.name for p in sorted(textures.glob('*.png'))]
        identity['created_in'] = str(path)
        receipt.write_text(json.dumps(identity, indent=2) + '\n')
    else:
        if not receipt.is_file():
            raise ValueError('Existing textures have no generator receipt; preserve them and review manually')
        previous = json.loads(receipt.read_text())
        if any(previous.get(key) != value for key, value in identity.items()):
            raise ValueError('Texture generator changed; review and regenerate in a fresh project')
        missing = [name for name in previous.get('files', []) if not (textures / name).is_file()]
        if missing:
            raise ValueError('Generated textures are missing: ' + ', '.join(missing))
    env = os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1', BUILD_ONLY='0', PREVIEW_ONLY='1',
               PREVIEW_FRAMES=','.join(map(str, frames)), NILE_PREVIEW_DIR=str(proof),
               NILE_BUILD_PATH=str(proof / 'scene_rickstyle.blend'),
               NILE_FACTS_PATH=str(proof / 'scene-facts.json'))
    log = proof / 'preview.log'
    with log.open('w') as stream:
        result = subprocess.run([executable(args.blender), '--background', '--factory-startup',
                                 '--disable-autoexec', '--python-exit-code', '1',
                                 '--python', str(scene)], cwd=path, env=env,
                                stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError('Blender preview failed; inspect ' + str(log))
    if 'RICKSTYLE_LOOKDEV_FRAMES:' not in log.read_text():
        raise RuntimeError('Project did not report a completed preview; inspect ' + str(log))
    from PIL import Image, ImageDraw
    images = []
    contract = json.loads((path / 'project.json').read_text())
    for frame in frames:
        file = proof / f'lookdev_{frame:04d}.png'
        with Image.open(file) as image:
            image.load()
            if image.size != (contract['width'], contract['height']):
                raise RuntimeError('Preview dimensions differ from project.json: ' + str(file))
            images.append(image.convert('RGB'))
    cell_width = min(360, images[0].width)
    cell_height = round(cell_width * images[0].height / images[0].width)
    columns = min(3, len(images))
    sheet = Image.new('RGB', (cell_width * columns, (cell_height + 24) * math.ceil(len(images) / columns)), '#171d25')
    draw = ImageDraw.Draw(sheet)
    for index, (frame, image) in enumerate(zip(frames, images)):
        x, y = index % columns * cell_width, index // columns * (cell_height + 24)
        sheet.paste(image.resize((cell_width, cell_height)), (x, y))
        draw.text((x + 8, y + cell_height + 4), f'Frame {frame}', fill='white')
    sheet_path = proof / 'rickstyle-proof-sheet.png'
    sheet.save(sheet_path)
    report = {'status': 'rendered', 'project': str(path), 'frames': frames,
              'sheet': str(sheet_path), 'blend': str(proof / 'scene_rickstyle.blend'),
              'scene_facts': json.loads((proof / 'scene-facts.json').read_text()),
              'outputs': [{'path': str(proof / f'lookdev_{f:04d}.png'),
                           'sha256': sha(proof / f'lookdev_{f:04d}.png')} for f in frames],
              'limits': 'Technical proof stills. Human visual review and finished-film audio/export checks are separate.'}
    (path / 'evidence/preview.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    doctor = sub.add_parser('check')
    doctor.add_argument('--blender', default='blender')
    create = sub.add_parser('scaffold')
    create.add_argument('project', type=Path)
    create.add_argument('--format', choices=['9:16', '16:9'], default='9:16')
    create.add_argument('--width', type=int)
    create.add_argument('--height', type=int)
    create.add_argument('--seconds', type=float, default=6)
    proof = sub.add_parser('preview')
    proof.add_argument('project', type=Path)
    proof.add_argument('--blender', default='blender')
    proof.add_argument('--frames', default='1,30,60,120,180')
    args = parser.parse_args()
    try:
        result = {'check': lambda: check(args.blender), 'scaffold': lambda: scaffold(args),
                  'preview': lambda: preview(args)}[args.command]()
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError, ImportError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
