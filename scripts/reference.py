#!/usr/bin/env python3
"""Search/read the compact skill and Blender-method entrypoints."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote, urlsplit

sys.dont_write_bytecode = True
from packed_resources import PackedLibrary, bounded_file

ROOT = Path(__file__).resolve().parents[1]
ALIASES = {
    'workflow': 'SKILL.md',
    'theo': 'docs/THEO-CATALOG.md',
    'theo-catalog': 'docs/THEO-CATALOG.md',
    'packed-references': 'docs/PACKED-REFERENCES.md',
    'graphics-quality': 'GRAPHICS_QUALITY.md',
    'graphics-quality-skill': '.agents/skills/nile-graphics-quality/SKILL.md',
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
    'stickman-whatif': 'docs/STICKMAN-WHATIF.md',
    'whatif-original': 'resources/stickman-whatif-studio/source/stickman_guide.md',
    'whatif-proof': 'resources/stickman-whatif-studio/source/PROOF.md',
    'whatif-studio': 'resources/stickman-whatif-studio/embedded/kit/studio.py',
    'whatif-characters': 'resources/stickman-whatif-studio/embedded/kit/chars.py',
    'whatif-rater': 'resources/stickman-whatif-studio/source/rater/RATER_PROMPT.md',
    'whatif-example': 'resources/stickman-whatif-studio/embedded/examples/bridge/scene.py',
    'effectcraft': 'docs/OPERATING.md',
    'video-references': 'references/nile/.agents/skills/rea-video/SKILL.md',
}


PACK_INDEX = 'resources/packed-library/index.json'


class PackedReference:
    """A logical reference, explicitly distinguished from a physical file path."""
    def __init__(self, library, name):
        self.library, self.name = library, name

    def read_bytes(self):
        return self.library.read_bytes(self.name)

    def read_text(self, encoding='utf-8'):
        try:
            return self.read_bytes().decode(encoding)
        except UnicodeDecodeError:
            raise ValueError('Binary reference: use materialize for exact bytes') from None

    def __str__(self):
        return 'packed:' + self.name


class PhysicalReference:
    def __init__(self, name):
        self.name = name

    def read_bytes(self):
        return bounded_file(ROOT, self.name, 8 * 1024 * 1024)

    def read_text(self, encoding='utf-8'):
        try:
            return self.read_bytes().decode(encoding)
        except UnicodeDecodeError:
            raise ValueError('Binary reference: use materialize for exact bytes') from None

    def __str__(self):
        return str(ROOT / self.name)


def packed_library():
    return PackedLibrary(ROOT, PACK_INDEX) if (ROOT / PACK_INDEX).is_file() else None


def safe_file(relative):
    if not isinstance(relative, str) or relative.startswith(('packed:', 'theo:')):
        relative = relative.removeprefix('packed:') if isinstance(relative, str) else ''
    from packed_resources import relative as canonical
    canonical(relative)
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('Reference is not included in this compact package')
    library = packed_library()
    if library is not None and relative in library.files:
        if (ROOT / relative).exists() or (ROOT / relative).is_symlink():
            raise ValueError('Ambiguous physical/packed reference collision')
        return PackedReference(library, relative)
    if not path.is_file():
        raise ValueError('Reference is not included in this compact package')
    return PhysicalReference(relative)


def catalogs():
    skills = json.loads(bounded_file(ROOT, 'manifests/skills.json', 4 * 1024 * 1024))['skills']
    extra = ROOT / 'manifests/theo-skills.json'
    if extra.is_file():
        skills += json.loads(bounded_file(ROOT, 'manifests/theo-skills.json', 1024 * 1024))['skills']
    blender = json.loads(bounded_file(ROOT, 'manifests/blender-methods.json', 4 * 1024 * 1024))['methods']
    return skills, blender


def relocated(text):
    origins = json.loads(bounded_file(ROOT, 'manifests/origin-map.json', 4 * 1024 * 1024))
    for original, relative in sorted(origins.items(), key=lambda row: len(row[0]), reverse=True):
        text = text.replace(original, str(ROOT / relative))
    source = json.loads(bounded_file(ROOT, 'manifests/source-root.json', 65536))['source_workspace']
    return text.replace(source, str(ROOT / 'references/nile'))


def resolve(value):
    if value.startswith('theo:'):
        from theo_catalog import Catalog, RESOURCE
        catalog = Catalog(ROOT)
        resource = catalog.select(value.split(':', 1)[1])
        return safe_file(RESOURCE + '/' + resource['files'][resource['primary']]['path'])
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


def resolve_link(base, target):
    """Resolve an original relative Markdown target inside the logical namespace."""
    source = resolve(base)
    relative = source.name
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or parsed.path.startswith('/') or '\\' in parsed.path:
        raise ValueError('Use a relative local Markdown link')
    if not parsed.path:
        return source
    import posixpath
    name = posixpath.normpath(posixpath.join(str(Path(relative).parent), unquote(parsed.path)))
    return safe_file(name)


def materialize(destination):
    """Create a complete external reference tree so its original links are physical."""
    import animated_shorts as portable
    destination = portable.no_links(Path(destination).expanduser())
    if destination == ROOT.resolve() or destination.is_relative_to(ROOT.resolve()):
        raise ValueError('Materialize outside the installed package')
    library = packed_library()
    selected = [name for name in library.files if name.startswith('references/')] if library else []
    packed = library.read_many(selected) if library else {}
    physical = []
    for path in (ROOT / 'references').rglob('*'):
        mode = path.lstat().st_mode
        if stat.S_ISREG(mode):
            physical.append(path)
        elif not stat.S_ISDIR(mode):
            raise ValueError('Reference tree contains a linked or special node')
    seal = json.loads(bounded_file(ROOT, 'manifests/compact-files.json', 4 * 1024 * 1024))
    pins = {row['path']: row for row in seal['files'] if row['path'].startswith('references/')}
    if set(pins) != {path.relative_to(ROOT).as_posix() for path in physical}:
        raise ValueError('Physical reference inventory is missing or has unexpected files')
    with portable.fresh_project(destination) as staged:
        for name, body in packed.items():
            target = staged / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
        for path in physical:
            path = portable.no_links(path)
            name = path.relative_to(ROOT).as_posix()
            if name in packed:
                raise ValueError('Ambiguous physical/packed reference path')
            target = staged / name
            target.parent.mkdir(parents=True, exist_ok=True)
            body = bounded_file(ROOT, name, 8 * 1024 * 1024)
            if len(body) != pins[name]['bytes'] or hashlib.sha256(body).hexdigest() != pins[name]['sha256']:
                raise ValueError('Physical reference source changed: ' + name)
            target.write_bytes(body)
        graphics = bounded_file(ROOT, 'GRAPHICS_QUALITY.md', 65536)
        if hashlib.sha256(graphics).hexdigest() != 'c9f49c57c2176a1a384ebfad07d2092196c41142f56a11374b5623e60abce747':
            raise ValueError('Mandatory graphics contract missing or changed')
        (staged / 'GRAPHICS_QUALITY.md').write_bytes(graphics)
        from theo_catalog import QUALITY_TEMPLATE
        (staged / 'quality-review.md').write_text(QUALITY_TEMPLATE, encoding='utf-8')
        (staged / 'README-NILE.md').write_text(
            '# Complete materialized Nile references\n\nRead GRAPHICS_QUALITY.md before production. '
            'Original entrypoints, support documents and licence notices are below references/. '
            'Their bytes and relative links are retained. These are reference data; no upstream '
            'setup, source code, dependency, model, provider or film was executed or installed. '
            'The installed Nile skill and actual user brief still govern use.\n', encoding='utf-8')
    return {'status': 'materialized', 'project': str(destination),
            'reference_files': len(packed) + len(physical), 'executed': False, 'installed': False}


def search(query, limit):
    skills, blender = catalogs()
    needle = query.casefold()
    hits = []
    if (ROOT / 'resources/theo-catalog/registry.json').is_file():
        from theo_catalog import Catalog
        for resource in Catalog(ROOT).resources.values():
            if needle in (resource['id'] + ' ' + resource['title'] + ' ' + resource['technique']).casefold():
                hits.append(('theo:' + resource['id'], resource['technique'],
                             'packed:resources/theo-catalog/' + resource['files'][resource['primary']]['path']))
    for identifier, relative in ALIASES.items():
        if identifier.startswith('graphics-quality') and needle in (identifier + ' shadow contact materials animation evidence').casefold():
            hits.append((identifier, 'Mandatory graphics quality contract', relative))
        elif 'rickstyle' in relative.casefold() and needle in (identifier + ' rickstyle grabityman v5 blender toon character').casefold():
            hits.append((identifier, 'Rickstyle bundled route', relative))
        elif (('whatif' in identifier) and needle in
              (identifier + ' stickman whatif what-if studio blender history cartoon').casefold()):
            hits.append((identifier, 'Stickman What-If bundled route', relative))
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
    parser.add_argument('command', choices=['search', 'read', 'path', 'list', 'read-link', 'resolve-link', 'materialize'])
    parser.add_argument('query', nargs='?', default='')
    parser.add_argument('target', nargs='?')
    parser.add_argument('--limit', type=int, default=30)
    args = parser.parse_args()
    try:
        if args.command == 'materialize':
            print(json.dumps(materialize(args.query), indent=2))
            return 0
        if args.command in {'read-link', 'resolve-link'}:
            if args.target is None:
                raise ValueError('A base route and relative Markdown target are required')
            path = resolve_link(args.query, args.target)
            print(relocated(path.read_text(encoding='utf-8')) if args.command == 'read-link' else path)
            return 0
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
