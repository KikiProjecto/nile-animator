#!/usr/bin/env python3
"""Copy this complete skill to a CLI skill directory; never overwrite a skill."""
import argparse
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'generic': '.agents/skills', 'codex': '.codex/skills',
           'claude': '.claude/skills', 'gemini': '.gemini/skills',
           'opencode': '.config/opencode/skills'}

def destination(target, scope, project, custom=None):
    if custom:
        return Path(custom).expanduser().resolve() / 'nile-animator'
    if scope == 'project':
        if project is None:
            raise ValueError('--project is required for project scope')
        base = project.expanduser().resolve()
        directory = '.opencode/skills' if target == 'opencode' else TARGETS[target]
    else:
        base, directory = Path.home(), TARGETS[target]
    return base / directory / 'nile-animator'

def install(dest, dry_run=False):
    dest = dest.resolve()
    if dest == ROOT or dest.is_relative_to(ROOT):
        raise ValueError('Choose a destination outside the source package')
    if dest.exists():
        raise ValueError(f'Destination already exists: {dest}; preserve it and choose another directory')
    symlinks = [p for p in ROOT.rglob('*')
                if p.is_symlink() and p.relative_to(ROOT).parts[0] != '.git']
    if symlinks:
        raise ValueError('Source package contains symlinks; validate the package before installation')
    if dry_run:
        return {'status': 'dry-run', 'source': str(ROOT), 'destination': str(dest)}
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Keep temporary work outside the discoverable skill name; do not run source scripts.
    temp = dest.with_name(dest.name + '.installing')
    if temp.exists():
        raise ValueError(f'An earlier temporary installation exists: {temp}')
    shutil.copytree(ROOT, temp, symlinks=False,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git', 'node_modules', '.venv'))
    temp.rename(dest)
    return {'status': 'installed', 'destination': str(dest), 'entrypoint': str(dest / 'SKILL.md')}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', choices=TARGETS, default='generic')
    p.add_argument('--scope', choices=['user', 'project'], default='user')
    p.add_argument('--project', type=Path)
    p.add_argument('--directory', help='Explicit parent directory; bypass host discovery conventions')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    try:
        print(json.dumps(install(destination(a.target, a.scope, a.project, a.directory), a.dry_run), indent=2))
    except (ValueError, OSError) as e:
        p.exit(2, f'{e}\n')

if __name__ == '__main__':
    main()
