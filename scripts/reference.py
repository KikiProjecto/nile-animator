#!/usr/bin/env python3
"""Search/read the compact skill and Blender-method entrypoints."""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ALIASES = {
    'workflow': 'SKILL.md',
    'styles': 'references/nile/ANIMATION_STYLES.md',
    'creative': 'references/nile/.agents/skills/nile-creative-direction/SKILL.md',
    'content': 'references/nile/.agents/skills/awesome-content-voice/SKILL.md',
    'camera': 'references/nile/.agents/skills/camera-systems/SKILL.md',
    'craft3d': 'references/nile/.agents/skills/blender-core/SKILL.md',
    'voice': 'docs/AUDIO.md',
    'blender': 'docs/BLENDER.md',
    'effects': 'docs/CREATIVE-EFFECTS.md',
    'contents': 'docs/CONTENTS.md',
    'lemo': 'references/nile/.agents/skills/lemo-opuscar/SKILL.md',
    'stickman': 'references/nile/.agents/skills/stick-figure/SKILL.md',
    'cartoon': 'references/nile/.agents/skills/cartoon-3d-short/SKILL.md',
    'lab': 'references/nile/.agents/skills/animation-libraries/SKILL.md',
    'rickstyle': 'docs/RICKSTYLE.md',
    'v5': 'docs/RICKSTYLE.md',
    'grabityman': 'docs/RICKSTYLE.md',
    'rickstyle-mode': 'resources/rickstyle/upstream/skills/grabityman/modes/v5-rickstyle.md',
    'rickstyle-camera': 'resources/rickstyle/upstream/skills/grabityman/references/rickstyle-cinematography.md',
    'animated-shorts': 'docs/ANIMATED-SHORTS.md',
    'shorts-original': 'resources/animated-shorts-kit/source/SKILL.md',
    'shorts-workflow': 'resources/animated-shorts-kit/source/references/01_WORKFLOW.md',
    'shorts-camera': 'resources/animated-shorts-kit/source/references/03_CAMERA_GRAMMAR.md',
    'shorts-light': 'resources/animated-shorts-kit/source/references/08_PREMIUM_LIGHT.md',
    'shorts-characters': 'resources/animated-shorts-kit/source/library/characters/CHARACTERS.md',
    'shorts-environments': 'resources/animated-shorts-kit/source/library/environments/ENVIRONMENTS.md',
    'shorts-code': 'resources/animated-shorts-kit/source/code/CODE_README.md',
    'effectcraft': 'docs/OPERATING.md',
    'video-references': 'references/nile/.agents/skills/rea-video/SKILL.md',
}


def safe_file(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError('Reference is not included in this compact package')
    return path


def catalogs():
    skills = json.loads((ROOT / 'manifests/skills.json').read_text())['skills']
    blender = json.loads((ROOT / 'manifests/blender-methods.json').read_text())['methods']
    return skills, blender


def relocated(text):
    origins = json.loads((ROOT / 'manifests/origin-map.json').read_text())
    for original, relative in sorted(origins.items(), key=lambda row: len(row[0]), reverse=True):
        text = text.replace(original, str(ROOT / relative))
    source = json.loads((ROOT / 'manifests/source-root.json').read_text())['source_workspace']
    return text.replace(source, str(ROOT / 'references/nile'))


def resolve(value):
    skills, blender = catalogs()
    if value.startswith('skill:'):
        name = value.split(':', 1)[1]
        matches = [item for item in skills if item['slug'] == name]
        if len(matches) != 1:
            raise ValueError(f'Unknown skill: {name}')
        return safe_file(matches[0]['path'])
    if value.startswith('blender-method:'):
        name = value.split(':', 1)[1]
        matches = [item for item in blender if item['id'] == name or item['name'] == name]
        if len(matches) != 1:
            raise ValueError('Use one exact Blender method ID from search')
        return safe_file(matches[0]['path'])
    if value in ALIASES:
        return safe_file(ALIASES[value])
    return safe_file(value)


def search(query, limit):
    skills, blender = catalogs()
    needle = query.casefold()
    hits = []
    for identifier, relative in ALIASES.items():
        if 'rickstyle' in relative.casefold() and needle in (identifier + ' rickstyle grabityman v5 blender toon character').casefold():
            hits.append((identifier, 'Rickstyle bundled route', relative))
        elif ('shorts' in identifier and needle in
              (identifier + ' animated shorts cartoon lite full characters environments camera story').casefold()):
            hits.append((identifier, 'Animated Shorts bundled route', relative))
    for item in skills:
        text = ' '.join((item['slug'], item['category'], item['description'])).casefold()
        if needle in text:
            hits.append(('skill:' + item['slug'], item['category'], item['path']))
    for item in blender:
        text = ' '.join((item['id'], item['name'], item['description'], item['repository'])).casefold()
        if needle in text:
            hits.append(('blender-method:' + item['id'], item['repository'], item['path']))
    for identifier, category, path in hits[:limit]:
        print(f'{identifier}\t{category}\t{path}')
    print(f'{len(hits)} matches; showing {min(len(hits), limit)}', file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['search', 'read', 'path', 'list'])
    parser.add_argument('query', nargs='?', default='')
    parser.add_argument('--limit', type=int, default=30)
    args = parser.parse_args()
    try:
        if args.command in {'read', 'path'}:
            path = resolve(args.query)
            print(relocated(path.read_text(encoding='utf-8')) if args.command == 'read' else path)
            return 0
        if args.limit < 1:
            raise ValueError('--limit must be positive')
        search(args.query, args.limit)
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        parser.exit(2, f'{error}\n')


if __name__ == '__main__':
    sys.exit(main())
