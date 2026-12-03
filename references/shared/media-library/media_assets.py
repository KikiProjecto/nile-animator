#!/usr/bin/env python3
"""Offline, license-recorded media selection, project staging and audio mixing."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import uuid

ROOT = Path(__file__).resolve().parent


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    temp.replace(path)


def run(args):
    proc = subprocess.run([str(x) for x in args], capture_output=True, text=True, timeout=7200)
    if proc.returncode:
        raise RuntimeError(proc.stderr[-3000:] or 'Media command failed')
    return proc.stdout


def probe(path):
    data = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format',
                          '-of', 'json', path]))
    return {'duration': float(data['format']['duration']),
            'audio': any(s['codec_type'] == 'audio' for s in data['streams']),
            'video': any(s['codec_type'] == 'video' for s in data['streams'])}


def catalogue():
    data = load(ROOT / 'manifest.json')
    if data.get('schema') != 1 or not isinstance(data.get('assets'), list):
        raise ValueError('Unsupported media manifest')
    return data['assets']


def resolve(asset_id):
    found = [a for a in catalogue() if a['id'] == asset_id]
    if len(found) != 1:
        raise ValueError(f'Unknown or duplicate asset ID: {asset_id}')
    asset = found[0]
    path = (ROOT / asset['path']).resolve(strict=True)
    if not path.is_relative_to(ROOT / 'assets') or not path.is_file():
        raise ValueError('Invalid asset path')
    if digest(path) != asset['sha256']:
        raise ValueError(f'Asset checksum mismatch: {asset_id}')
    if asset['license'] not in ('CC0-1.0',):
        raise ValueError(f'License requires review: {asset_id}')
    return asset, path


def stage(asset_id, project):
    asset, source = resolve(asset_id)
    project = Path(project).resolve(strict=True)
    directory = project / 'assets/library'
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / (asset['id'] + source.suffix.lower())
    if target.exists():
        if digest(target) != asset['sha256']:
            raise ValueError('Preserve changed project asset; choose a new project')
    else:
        copy_exclusive(source, target, asset['sha256'])
    record = {**asset, 'library_path': asset['path'],
              'path': str(target.relative_to(project))}
    license_source = (ROOT / asset['license_file']).resolve(strict=True)
    if not license_source.is_relative_to(ROOT / 'licenses'):
        raise ValueError('Invalid license evidence path')
    license_target = directory / (asset['id'] + '.license' + license_source.suffix)
    if license_target.exists():
        if digest(license_target) != digest(license_source):
            raise ValueError('Preserve changed license evidence; use a new project')
    else:
        copy_exclusive(license_source, license_target, digest(license_source))
    record['license_file'] = str(license_target.relative_to(project))
    record['license_sha256'] = digest(license_target)
    # One record per asset avoids lost updates from multiple staging clients.
    write(directory / (asset['id'] + '.license.json'), record)
    records = [load(p) for p in sorted(directory.glob('*.license.json'))]
    write(project / 'assets/ATTRIBUTION.json', {'schema': 1, 'assets': records})
    return record


def copy_exclusive(source, target, checksum):
    temp = target.with_name(target.name + '.' + uuid.uuid4().hex + '.partial')
    try:
        with temp.open('xb') as out, source.open('rb') as inp:
            shutil.copyfileobj(inp, out)
        if digest(temp) != checksum:
            raise ValueError('Asset copy failed checksum verification')
        try:
            os.link(temp, target)
        except FileExistsError:
            if digest(target) != checksum:
                raise ValueError('Concurrent asset staging mismatch')
    finally:
        temp.unlink(missing_ok=True)


def number(value, label, lower, upper):
    if isinstance(value, bool):
        raise ValueError(f'{label} must be numeric')
    value = float(value)
    if not math.isfinite(value) or not lower <= value <= upper:
        raise ValueError(f'{label} outside {lower}..{upper}')
    return value


def prepare_audio(project: Path, config: dict, duration: float) -> dict:
    project = Path(project).resolve(strict=True)
    duration = number(duration, 'duration', 0.001, 86400)
    if not isinstance(config, dict) or set(config) - {'music', 'sfx', 'source_gain_db'}:
        raise ValueError('Audio config accepts music, sfx and source_gain_db')
    prepared = {'project': str(project), 'duration': duration,
                'source_gain_db': number(config.get('source_gain_db', 0), 'source gain', -60, 12),
                'tracks': []}
    items = config.get('sfx', [])
    if not isinstance(items, list) or len(items) > 32:
        raise ValueError('sfx must be a list of at most 32 placements')
    music = config.get('music')
    placements = ([('music', music)] if music is not None else []) + [('sfx', s) for s in items]
    for kind, placement in placements:
        if not isinstance(placement, dict) or 'asset' not in placement:
            raise ValueError('Every audio placement needs an asset ID')
        allowed = {'asset', 'gain_db', 'at', 'offset', 'fade_in', 'fade_out', 'duck'}
        if set(placement) - allowed:
            raise ValueError('Unknown audio placement option')
        asset, _ = resolve(placement['asset'])
        if asset['kind'] != kind:
            raise ValueError(f'{kind} placement needs a {kind} asset')
        at = number(placement.get('at', 0), 'placement time', 0, duration)
        if at >= duration:
            raise ValueError('Audio placement starts after clip ends')
        offset = number(placement.get('offset', 0), 'offset', 0, asset['duration'])
        if offset >= asset['duration']:
            raise ValueError('Audio offset outside asset')
        duck = placement.get('duck', kind == 'music')
        if not isinstance(duck, bool):
            raise ValueError('duck must be boolean')
        record = stage(asset['id'], project)
        prepared['tracks'].append({
            'asset': record, 'kind': kind, 'at': at, 'offset': offset,
            'gain_db': number(placement.get('gain_db', -24 if kind == 'music' else -10),
                              'gain_db', -60, 6),
            'fade_in': number(placement.get('fade_in', min(.2, (duration-at)/2) if kind == 'music' else 0),
                              'fade_in', 0, duration-at),
            'fade_out': number(placement.get('fade_out', min(.4, (duration-at)/2) if kind == 'music' else 0),
                               'fade_out', 0, duration-at),
            'duck': duck,
        })
    return prepared


def mix_video(source: Path, target: Path, prepared: dict) -> dict:
    source, target = Path(source).resolve(strict=True), Path(target).absolute()
    if target.exists() or target == source:
        raise ValueError('Mix output must be a new file')
    media = probe(source)
    duration = prepared['duration']
    if abs(media['duration'] - duration) > .2:
        raise ValueError('Audio plan duration differs from source')
    project = Path(prepared['project']).resolve(strict=True)
    args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-n',
            '-filter_complex_threads', '1', '-i', source]
    graph, labels = [], ['voice']
    if media['audio']:
        voice_input = '0:a:0'
    else:
        args += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
        voice_input = '1:a:0'
    graph.append(f'[{voice_input}]aformat=sample_rates=48000:channel_layouts=stereo,'
                 f'atrim=duration={duration},asetpts=PTS-STARTPTS,'
                 f'volume={prepared["source_gain_db"]}dB,apad,atrim=duration={duration}[voice]')
    duck_count = sum(t['kind'] == 'music' and t['duck'] and media['audio']
                     for t in prepared['tracks'])
    if duck_count:
        # Separate branches keep speech in the final mix while driving the compressor.
        graph.append('[voice]asplit=2[voiceout][detector]')
        labels = ['voiceout']
    for i, track in enumerate(prepared['tracks']):
        record = track['asset']
        path = (project / record['path']).resolve(strict=True)
        if not path.is_relative_to(project / 'assets/library') or digest(path) != record['sha256']:
            raise ValueError('Staged media changed since preparation')
        index = i + (1 if media['audio'] else 2)
        if track['kind'] == 'music':
            args += ['-stream_loop', '-1']
        args += ['-i', path]
        remaining = duration - track['at']
        span = remaining if track['kind'] == 'music' else min(remaining, record['duration']-track['offset'])
        chain = (f'[{index}:a:0]aresample=48000,aformat=channel_layouts=stereo,'
                 f'atrim=start={track["offset"]}:duration={span},asetpts=PTS-STARTPTS,'
                 f'volume={track["gain_db"]}dB')
        fade_in, fade_out = min(track['fade_in'], span/2), min(track['fade_out'], span/2)
        if fade_in:
            chain += f',afade=t=in:d={fade_in}'
        if fade_out:
            chain += f',afade=t=out:st={span-fade_out}:d={fade_out}'
        chain += f',adelay={round(track["at"]*1000)}:all=1[t{i}]'
        graph.append(chain)
        label = f't{i}'
        if track['kind'] == 'music' and track['duck'] and media['audio']:
            graph.append(f'[{label}][detector]sidechaincompress=threshold=0.025:'
                         f'ratio=8:attack=15:release=250[duck{i}]')
            label = f'duck{i}'
        labels.append(label)
    graph.append(''.join(f'[{label}]' for label in labels) +
                 f'amix=inputs={len(labels)}:normalize=0:duration=longest,'
                 f'alimiter=limit=0.8414:level=false:latency=1,apad,atrim=duration={duration}[mixed]')
    args += ['-filter_complex', ';'.join(graph)]
    if media['video']:
        args += ['-map', '0:v:0', '-c:v', 'copy']
    args += ['-map', '[mixed]', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
             '-ac', '2', '-t', str(duration), '-movflags', '+faststart', target]
    target.parent.mkdir(parents=True, exist_ok=True)
    run(args)
    run(['ffmpeg', '-v', 'error', '-xerror', '-err_detect', 'explode', '-i', target,
         '-f', 'null', '-'])
    result = probe(target)
    if abs(result['duration'] - duration) > .15:
        raise RuntimeError('Mixed output duration mismatch')
    return {'path': str(target), 'sha256': digest(target), 'media': result,
            'assets': [t['asset']['id'] for t in prepared['tracks']],
            'ducking': bool(duck_count), 'qa': 'Full decode passed; listen before delivery'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    listing = sub.add_parser('list')
    listing.add_argument('--type', choices=['music', 'sfx', 'meme', 'transition'])
    listing.add_argument('--query', default='')
    info = sub.add_parser('info'); info.add_argument('id')
    staging = sub.add_parser('stage'); staging.add_argument('id')
    staging.add_argument('--project', type=Path, required=True)
    mixing = sub.add_parser('mix'); mixing.add_argument('input', type=Path)
    mixing.add_argument('--plan', type=Path, required=True)
    mixing.add_argument('--output', type=Path, required=True)
    mixing.add_argument('--project', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'list':
        result = [a for a in catalogue() if (not args.type or a['kind'] == args.type)
                  and args.query.casefold() in json.dumps(a).casefold()]
    elif args.command == 'info':
        result, _ = resolve(args.id)
    elif args.command == 'stage':
        result = stage(args.id, args.project)
    else:
        prepared = prepare_audio(args.project, load(args.plan), probe(args.input)['duration'])
        result = mix_video(args.input, args.output, prepared)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
