#!/usr/bin/env python3
"""Search and load bundled Nile references with relocated local paths."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
NILE = ROOT / 'references/nile'
ALIASES = {
    'workflow': 'ANIMATOR_WORKFLOW.md', 'styles': 'ANIMATION_STYLES.md',
    'creative': 'creative-direction/README.md', 'content': 'creative-direction/content.md',
    'camera': 'creative-direction/camera-motion.md', 'craft3d': 'creative-direction/three-dimensional-craft.md',
    'voice': 'KOKORO_VOICE_WORKFLOW.md', 'lemo': 'LEMO_OPUSCAR.md',
    'stickman': 'STICKMAN_VIDEO_DIRECTOR.md', 'cartoon': 'DUMBLE_2_5D_MOTION_STUDIO.md',
    'lab': 'cartoon-shorts-lab/README.md', 'effectcraft': 'EFFECTCRAFT_HELPER.md',
    'video-references': 'VIDEO_REFERENCE_LIBRARY.md', 'effects': 'CREATIVE_EFFECTS.md',
    'blender': 'BLENDER_WORKFLOW.md',
}

def markdown_links_with_spaces(text):
    """Keep relocated absolute Markdown destinations valid when install paths contain spaces."""
    import re
    pattern = re.compile(r'(\]\()(/[^)\n]*\s[^)\n]*)(\))')
    return pattern.sub(lambda m: m.group(1) + '<' + m.group(2) + '>' + m.group(3), text)

def catalog():
    return json.loads((ROOT / 'manifests/skills.json').read_text())['skills']

def resolve(value):
    if value.startswith('skill:'):
        slug = value.split(':', 1)[1]
        matches = [s for s in catalog() if s['slug'] == slug]
        if not matches:
            raise ValueError(f'Unknown skill: {slug}')
        path = ROOT / matches[0]['path']
    elif value in ALIASES:
        path = NILE / ALIASES[value]
    else:
        origins = json.loads((ROOT / 'manifests/origin-map.json').read_text())
        path = ROOT / origins[value] if value in origins else ROOT / relocated(value)
    path = path.resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError('Reference is absent or outside this package; consult manifests/external-files.json')
    return path

def relocated(text):
    origins = json.loads((ROOT / 'manifests/origin-map.json').read_text())
    # Longest paths first: a directory mapping must not mask a specific file.
    mappings = dict(origins)
    for src, dst in list(origins.items()):
        srcp, dstp = Path(src), Path(dst)
        if srcp.name == 'SKILL.md':
            mappings.setdefault(str(srcp.parent), str(dstp.parent))
    source = json.loads((ROOT / 'manifests/source-files.json').read_text())['source_workspace']
    mappings[source] = 'references/nile'
    mappings[str(Path(source).parent.parent / 'Shared')] = 'references/shared'
    for old in sorted(mappings, key=len, reverse=True):
        text = text.replace(old, str(ROOT / mappings[old]))
    text = text.replace('](AGENTS.md)', '](' + str(NILE / 'NILE_AGENT_INSTRUCTIONS.md') + ')')
    text = text.replace('](historical-what-if-s01-20261203/VIDEOS-06-10-WORKFLOW.md)',
                        '](' + str(NILE / 'case-studies/VIDEOS-06-10-WORKFLOW.md') + ')')
    text = text.replace('](historical-what-if-s01-20261203/full60-r2/WORKFLOW.md)',
                        '](' + str(NILE / 'case-studies/FULL60-R2-WORKFLOW.md') + ')')
    return markdown_links_with_spaces(text)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['search', 'read', 'path', 'list'])
    parser.add_argument('query', nargs='?', default='')
    parser.add_argument('--limit', type=int, default=30)
    a = parser.parse_args()
    try:
        if a.command in {'read', 'path'}:
            p = resolve(a.query)
            print(relocated(p.read_text()) if a.command == 'read' else p)
        else:
            query = a.query.casefold()
            hits = [s for s in catalog() if query in ' '.join([s['slug'], s['category'], s['description']]).casefold()]
            for s in hits[:a.limit]:
                print(f"{s['slug']}\t{s['category']}\t{s['path']}")
            print(f'{len(hits)} matches; showing {min(len(hits), a.limit)}', file=sys.stderr)
    except (ValueError, OSError) as e:
        parser.exit(2, f'{e}\n')

if __name__ == '__main__':
    main()
