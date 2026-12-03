#!/usr/bin/env python3
"""Verify the actual final container, decode, audio measurements and brief limits."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        raise ValueError(f'{args[0]} failed: {r.stderr[-3000:]}')
    return r.stdout, r.stderr

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            h.update(data)
    return h.hexdigest()

def inspect(path, width=None, height=None, fps=None, duration=None, require_audio=False,
            lufs_min=-24, lufs_max=-12, true_peak_max=-1):
    before = sha(path)
    out, _ = run(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', str(path)])
    probe = json.loads(out)
    video = next((x for x in probe['streams'] if x['codec_type'] == 'video'), None)
    audio = next((x for x in probe['streams'] if x['codec_type'] == 'audio'), None)
    if not video:
        raise ValueError('No video stream')
    actual_fps = float(Fraction(video.get('avg_frame_rate', '0/1')))
    if actual_fps <= 0:
        raise ValueError('Invalid frame rate')
    tolerance = 1 / actual_fps + 0.001
    actual_duration = float(video.get('duration', probe['format']['duration']))
    failures = []
    for name, expected in [('width', width), ('height', height)]:
        if expected is not None and int(video[name]) != expected:
            failures.append(f'{name}: expected {expected}, got {video[name]}')
    if fps is not None and abs(actual_fps - fps) > 0.001:
        failures.append(f'fps: expected {fps}, got {actual_fps}')
    if duration is not None and abs(actual_duration - duration) > tolerance:
        failures.append(f'duration: expected {duration}, got {actual_duration}')
    frame_count = int(video.get('nb_read_frames', video.get('nb_frames', 0)))
    if duration is not None and fps is not None and frame_count != round(duration * fps):
        failures.append(f'frame count: expected {round(duration * fps)}, got {frame_count}')
    run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-map', '0:v:0', '-map', '0:a?', '-f', 'null', '-'])
    measurements = None
    if require_audio and audio is None:
        failures.append('Required audio stream missing')
    if audio:
        _, log = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-map', '0:a:0',
                      '-af', 'loudnorm=I=-16:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'])
        match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
        if not match:
            raise ValueError('FFmpeg did not return loudness measurements')
        measurement = json.loads(match.group())
        loudness, peak = float(measurement['input_i']), float(measurement['input_tp'])
        start_delta = abs(float(video.get('start_time', 0)) - float(audio.get('start_time', 0)))
        end_delta = abs(float(video.get('start_time', 0)) + actual_duration -
                        float(audio.get('start_time', 0)) - float(audio.get('duration', probe['format']['duration'])))
        measurements = {'integrated_lufs': loudness if math.isfinite(loudness) else None,
                        'true_peak_dbtp': peak if math.isfinite(peak) else None,
                        'start_difference_seconds': start_delta, 'end_difference_seconds': end_delta,
                        'sample_rate': int(audio['sample_rate']), 'channels': audio['channels']}
        if not math.isfinite(loudness) or not lufs_min <= loudness <= lufs_max:
            failures.append(f'Integrated loudness outside [{lufs_min}, {lufs_max}] LUFS: {loudness}')
        if not math.isfinite(peak) or peak > true_peak_max:
            failures.append(f'True peak exceeds {true_peak_max} dBTP or audio is silent: {peak}')
        if max(start_delta, end_delta) > tolerance:
            failures.append(f'A/V start or end differs by more than one frame: {start_delta}, {end_delta}')
    after = sha(path)
    if before != after:
        raise ValueError('Media changed during verification')
    return {'status': 'passed' if not failures else 'failed', 'file': str(path.resolve()), 'sha256': after,
            'bytes': path.stat().st_size, 'width': video['width'], 'height': video['height'],
            'fps': actual_fps, 'frames': frame_count, 'duration_seconds': actual_duration,
            'video_codec': video['codec_name'], 'audio_codec': audio['codec_name'] if audio else None,
            'strict_full_decode': 'passed', 'audio': measurements, 'failures': failures,
            'review': {'visual': 'not performed by this script', 'motion': 'not performed by this script',
                       'caption_semantics': 'not performed by this script', 'human_listening': 'not performed'},
            'limits': 'Signal/container checks only. Review picture, motion, speech, captions, rights and brief separately.'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file', type=Path)
    for key in ['width', 'height']:
        p.add_argument('--' + key, type=int)
    for key in ['fps', 'duration']:
        p.add_argument('--' + key, type=float)
    p.add_argument('--require-audio', action='store_true')
    p.add_argument('--lufs-min', type=float, default=-24)
    p.add_argument('--lufs-max', type=float, default=-12)
    p.add_argument('--true-peak-max', type=float, default=-1)
    p.add_argument('--report', type=Path)
    a = p.parse_args()
    try:
        values = vars(a).copy(); values.pop('report')
        values['path'] = values.pop('file')
        report = inspect(**values)
        text = json.dumps(report, indent=2, allow_nan=False) + '\n'
        if a.report:
            with a.report.open('x') as f:
                f.write(text)
        print(text, end='')
        if report['status'] != 'passed':
            sys.exit(1)
    except (OSError, ValueError, KeyError, StopIteration) as e:
        p.exit(2, f'Verification failed: {e}\n')

if __name__ == '__main__':
    main()
