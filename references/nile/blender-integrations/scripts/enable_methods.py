#!/usr/bin/env python3
"""Preview or add local method links without replacing an existing skill."""
import argparse
import json
from pathlib import Path

from library import BASE, entries, read_skill, verify


def enable(workspace, apply=False):
    result = verify()
    if result['status'] != 'passed':
        raise ValueError('Source verification failed: ' + str(result['errors']))
    destination = Path(workspace).resolve() / '.agents/skills'
    added, retained, existing = [], [], []
    pending = []
    for entry in entries():
        if entry['repository'] != 'EL4CTEO/blender-skills':
            continue
        name = entry['name']
        if Path(name).name != name or name in {'.', '..'} or '\\' in name:
            raise ValueError('Unsafe skill name')
        _, source = read_skill(entry['id'])
        target = destination / name
        if target.exists() or target.is_symlink():
            (existing if target.resolve() == source.parent.resolve() else retained).append(name)
        else:
            pending.append((target, source.parent))
            added.append(name)
    if apply:
        destination.mkdir(parents=True, exist_ok=True)
        for target, source in pending:
            target.symlink_to(source, target_is_directory=True)
    return {'status': 'applied' if apply else 'preview', 'methods': len(added) + len(existing) + len(retained),
            'added' if apply else 'would_add': added, 'already_linked': existing,
            'preserved_local_variants': retained, 'workspace': str(Path(workspace).resolve()),
            'limits': 'Local instruction discovery only; no addon, dependency or MCP activation'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, default=BASE.parent)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    print(json.dumps(enable(args.workspace, args.apply), indent=2))
