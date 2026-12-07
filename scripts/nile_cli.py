#!/usr/bin/env python3
"""Nile's local command interface; payload installation stays with npx Skills."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
LEXICAL_SCRIPT = Path(__file__)
if not LEXICAL_SCRIPT.is_absolute():
    LEXICAL_SCRIPT = Path.cwd() / LEXICAL_SCRIPT
ROOT = LEXICAL_SCRIPT.resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import reference
import verify_compact
import update_fetch

TOPICS = {
    'workflow': ('workflow', 'Production workflow and delivery gates'),
    'style': ('styles', 'Style catalog and selection guides'),
    'audio': ('voice', 'Voice, music, effects and audio checks'),
    'camera': ('camera', 'Camera staging, movement and composition'),
    'blender': ('blender', 'Blender methods and runtime prerequisites'),
    'effects': ('effects', 'Creative effects and isolated runtimes'),
    'shorts': ('animated-shorts', 'Complete Animated Shorts Kit, Lite/Full and portable scaffold'),
    'whatif': ('stickman-whatif', 'Complete Stickman What-If source, guide extractions and inert scaffold'),
}
HELPERS = {
    'doctor': 'doctor.py', 'verify': 'verify_compact.py',
    'new': 'new_project.py', 'rickstyle': 'rickstyle.py',
    'animated-shorts': 'animated_shorts.py',
    'stickman-whatif': 'stickman_whatif.py',
    'theo': 'theo_catalog.py',
    'references': 'reference.py',
    'captions': 'captions.py', 'verify-media': 'verify_media.py',
}
TERMS = {
    'style': ('style', 'toon', 'cartoon', 'anime', 'pixel', 'rickstyle'),
    'audio': ('audio', 'voice', 'narration', 'music', 'sound', 'caption', 'kokoro', 'tts'),
    'camera': ('camera', 'cinematograph', 'staging'),
    'blender': ('blender',), 'effects': ('effect', 'particle', 'shader', 'fluid'),
    'workflow': ('workflow', 'director', 'production'),
    'shorts': ('animated-shorts', 'shorts-', 'animated shorts'),
    'whatif': ('whatif', 'what-if', 'stickman-whatif'),
}


def cell(value):
    """Keep catalog text from breaking a Markdown table or emitting terminal codes."""
    return ''.join(c for c in str(value) if c >= ' ' and c != '\x7f').replace('|', '\\|').replace('<', '&lt;').replace('>', '&gt;')


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(map(cell, headers)) + ' |',
                      '| ' + ' | '.join('---' for _ in headers) + ' |',
                      *['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows]])


def emit(markdown, args, data=None):
    if args.json:
        print(json.dumps(data if data is not None else {'markdown': markdown}, indent=2, ensure_ascii=False))
        return 0
    glow = shutil.which('glow') if args.render != 'never' and not os.environ.get('NO_COLOR') else None
    if glow and (args.render == 'always' or sys.stdout.isatty()):
        try:
            result = subprocess.run([glow, '-'], input=markdown + '\n', text=True, check=False)
            if result.returncode == 0:
                return 0
        except OSError:
            pass
        print('Glow could not render; showing Markdown.', file=sys.stderr)
    print(markdown)
    return 0


def command_rows():
    return [
        ('explain', 'Explain the skill, limits and command groups'),
        ('list [overview|skills|blender|routes|files|logical]', 'Indexed tables; logical includes all packed original paths'),
        ('search WORD', 'Search skill and Blender catalogs'),
        ('read ROUTE', 'Read an alias, skill:slug, blender-method:id or bundled path'),
        *[(f'{name} [list|QUERY]', description) for name, (_, description) in TOPICS.items()],
        ('rickstyle [check|scaffold|preview]', 'Read guidance or explicitly run the 3D starter'),
        ('animated-shorts [verify|scaffold|doctor|check]', 'Complete pinned kit, fresh project and explicit local checks'),
        ('stickman-whatif [verify|scaffold|doctor]', 'Complete pinned source, inert fresh project and read-only inspection'),
        ('theo [list|read|verify|scaffold|doctor]', 'All 20 complete local Theo resources; no source execution'),
        ('references [read|read-link|resolve-link|materialize]', 'Read logical references or make a fresh external physical tree'),
        ('captions [ARGS]', 'Read audio guidance or create SRT from measured word events'),
        ('new PATH [ARGS]', 'Create a fresh Three.js or Blender project'),
        ('doctor', 'Inspect local renderer and audio prerequisites'),
        ('verify', 'Check compact hashes, catalogs and limits'),
        ('verify-media ARGS', 'Check a final media file'),
        ('update [--check]', 'Stage latest GitHub via npx; verify, back up and replace only this install'),
        ('help [COMMAND]', 'Show command help'),
    ]


def catalog(kind, query='', topic=None):
    skills, blender = reference.catalogs()
    rows = []
    if kind in {'skills', 'all'}:
        rows.extend({'id': 'skill:' + r['slug'], 'kind': 'skill', 'description': r['description'],
                     'path': r['path'], 'status': r['access']} for r in skills)
    if kind in {'blender', 'all'}:
        rows.extend({'id': 'blender-method:' + r['id'], 'kind': 'blender', 'description': r['description'],
                     'path': r['path'], 'status': r['status']} for r in blender)
    if kind in {'routes', 'all'}:
        rows.extend({'id': name, 'kind': 'route', 'description': name + ' guidance',
                     'path': path, 'status': 'bundled guide'} for name, path in reference.ALIASES.items())
        if (ROOT / 'resources/theo-catalog/registry.json').is_file():
            from theo_catalog import Catalog, RESOURCE
            rows.extend({'id': 'theo:' + r['id'], 'kind': 'theo', 'description': r['title'] + ': ' + r['technique'],
                         'path': 'packed:' + RESOURCE + '/' + r['files'][r['primary']]['path'],
                         'status': 'complete reference; renderer untested'} for r in Catalog(ROOT).resources.values())
    if kind == 'files':
        seal = json.loads((ROOT / 'manifests/compact-files.json').read_text())
        rows = [{'id': r['path'], 'kind': 'file', 'description': str(r['bytes']) + ' bytes',
                 'path': r['path'], 'status': r['sha256']} for r in seal['files']]
        rows.append({'id': 'manifests/compact-files.json', 'kind': 'seal', 'description': 'Integrity index',
                     'path': 'manifests/compact-files.json', 'status': 'self excluded from seal'})
    if kind == 'logical':
        library = reference.packed_library()
        rows = [{'id': name, 'kind': 'packed file', 'description': str(row['bytes']) + ' original bytes',
                 'path': 'packed:' + name, 'status': row['sha256']}
                for name, row in library.files.items()] if library is not None else []
    if topic:
        rows = [r for r in rows if any(t in (r['id'] + ' ' + r['description']).casefold() for t in TERMS[topic])]
    if query:
        rows = [r for r in rows if query.casefold() in ' '.join(r.values()).casefold()]
    return rows


def listing(args, kind=None, topic=None):
    kind = kind or args.kind
    if kind == 'overview':
        rows = [{'section': 'Skill guides', 'count': len(reference.catalogs()[0]), 'command': 'list skills'},
                {'section': 'Blender methods', 'count': len(reference.catalogs()[1]), 'command': 'list blender'},
                {'section': 'Named routes', 'count': len(reference.ALIASES), 'command': 'list routes'},
                {'section': 'All payload files + seal', 'count': len(catalog('files')), 'command': 'list files --all'}]
        return emit('# Nile contents\n\n' + table(['Section', 'Count', 'Command'], [r.values() for r in rows]) +
                    '\n\nUse `--query WORD`, `--limit N`, `--offset N`, `--all`, or `--json`. Guides do not activate runtimes.', args, rows)
    rows = catalog(kind, getattr(args, 'query', ''), topic)
    shown = rows[args.offset:] if args.all else rows[args.offset:args.offset + args.limit]
    data = {'total': len(rows), 'offset': args.offset, 'shown': len(shown), 'items': shown}
    return emit('# Nile ' + (topic or kind) + '\n\n' + table(['ID', 'Kind', 'Description'],
                [(r['id'], r['kind'], r['description'][:157] + '...' if len(r['description']) > 160 else r['description']) for r in shown]) +
                f'\n\n{len(rows)} matches; showing {len(shown)} from offset {args.offset}.\n\nRead an ID with `nile-animator read ID`.', args, data)


def read(value, args):
    path = reference.resolve(value)
    markdown = reference.relocated(path.read_text(encoding='utf-8'))
    return emit(markdown, args, {'route': value, 'path': str(path), 'markdown': markdown})


def seal_hash(root):
    return hashlib.sha256((root / 'manifests/compact-files.json').read_bytes()).hexdigest()


def checked(root):
    result = verify_compact.verify(root)
    if result['status'] != 'passed':
        raise ValueError('Compact verification failed: ' + '; '.join(result['errors'][:5]))
    return result


def fetch_candidate(work):
    """Use the sole supported payload route within enforced acquisition bounds."""
    route = json.loads((ROOT / 'manifests/install-route.json').read_text())
    npx = shutil.which('npx.cmd' if os.name == 'nt' else 'npx')
    if not npx:
        raise ValueError('npx is required; see docs/INSTALL.md')
    command = [npx, '--yes', 'skills@' + route['cli_version'], 'add', route['source'],
               '--skill', 'nile-animator', '--agent', 'codex', '--copy', '--yes']
    return update_fetch.fetch(work, command, ROOT / 'scripts/verify_compact.py')


def install_identity(root):
    """Refuse lexical aliases and tracked source trees before any acquisition."""
    for path in [LEXICAL_SCRIPT, *LEXICAL_SCRIPT.parents, root, *root.parents]:
        if path.is_symlink():
            raise ValueError('Update requires a physical --copy installation without symlinked ancestors.')
    if LEXICAL_SCRIPT.resolve().parents[1] != root:
        raise ValueError('The invoking script no longer identifies this installation.')
    if root.name != 'nile-animator' or root.parent.name != 'skills' or (root / '.git').exists():
        raise ValueError('Run update from an installed skill under a host skills/nile-animator folder; source checkouts are never replaced.')
    enclosing = next((path for path in root.parents if (path / '.git').exists()), None)
    if enclosing is not None:
        git = shutil.which('git')
        if not git:
            raise ValueError('git is required to determine whether this nested installation is tracked source.')
        # Caller Git overrides must not redirect the ownership check to an
        # unrelated index, worktree or config-injected repository.
        git_environment = {key: value for key, value in os.environ.items()
                           if not key.startswith('GIT_')}
        git_environment.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                               GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')
        result = subprocess.run([git, '--no-optional-locks', '-c', 'core.fsmonitor=false',
                                 '-C', str(enclosing), 'ls-files', '--cached', '-z', '--',
                                 root.relative_to(enclosing).as_posix() + '/'],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15,
                                env=git_environment, check=False)
        if result.returncode:
            raise ValueError('Could not verify enclosing checkout ownership; installation is unchanged.')
        if result.stdout:
            raise ValueError('This skill contains tracked source files in an enclosing checkout; source checkouts are never replaced.')
    state = root.stat()
    return state.st_dev, state.st_ino


def update(args):
    root = ROOT
    identity = install_identity(root)
    checked(root)
    original = seal_hash(root)
    lock = root.parent / '.nile-animator-update.lock'
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError('Another update owns the lock. If interrupted, inspect and remove only the stale .nile-animator-update.lock directory.')
    try:
        with tempfile.TemporaryDirectory(prefix='.nile-update-', dir=root.parent) as temp:
            work = Path(temp)
            candidate = fetch_candidate(work)
            try:
                checked(candidate)  # Never execute fetched code for validation.
            except ValueError as error:
                raise ValueError('Latest published snapshot is incompatible or failed integrity checks; '
                                 'your installation is unchanged. It may predate the reviewed compact/CLI update. '
                                 + str(error)) from None
            route = json.loads((candidate / 'manifests/install-route.json').read_text())
            if (route.get('native_cli') != 'scripts/nile_cli.py'
                    or not (candidate / 'bin/nile-animator').is_file()):
                raise ValueError('Published snapshot lacks this CLI contract; existing installation is unchanged. Publish the reviewed compact update first.')
            latest = seal_hash(candidate)
            data = {'status': 'current' if latest == original else 'update available',
                    'source': route['source'], 'current_seal': original, 'candidate_seal': latest,
                    'target': str(root), 'check_only': args.check}
            if args.check or latest == original:
                return emit('# Nile update\n\n' + table(['Property', 'Value'], data.items()), args, data)
            # Recheck after network work so concurrent local edits are preserved.
            if install_identity(root) != identity:
                raise ValueError('Installation identity changed while downloading; no replacement was made.')
            checked(root)
            if seal_hash(root) != original:
                raise ValueError('Installation changed while downloading; retry after reviewing the changes.')
            backup = Path(tempfile.mkdtemp(prefix='.nile-animator-backup-', dir=root.parent))
            previous = backup / 'nile-animator'
            root.rename(previous)
            try:
                candidate.rename(root)
                checked(root)
            except BaseException:
                if root.exists():
                    root.rename(work / 'rejected-nile-animator')
                previous.rename(root)
                backup.rmdir()
                raise
            data.update(status='updated', backup=str(previous))
            return emit('# Nile updated\n\n' + table(['Property', 'Value'], data.items()) +
                        '\n\nOnly this installed folder changed. Backup retained; no renderer or other skill was updated.', args, data)
    finally:
        lock.rmdir()


def output_options(parser):
    parser.add_argument('--json', action='store_true', help='Machine-readable JSON; never passed through Glow')
    parser.add_argument('--render', choices=['auto', 'always', 'never'], default='auto',
                        help='Glow on interactive terminals when present; otherwise Markdown')


class UsageError(ValueError):
    pass


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def page_options(parser):
    parser.add_argument('--query', default='', help='Case-insensitive text filter')
    parser.add_argument('--limit', type=int, default=30)
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--all', action='store_true', help='Show every matching entry')


def make_parser():
    parser = ArgumentParser(prog='nile-animator', description=__doc__)
    parser.add_argument('--version', action='version', version='nile-animator CLI 1')
    subs = parser.add_subparsers(dest='command')
    for name in ['explain', 'commands']:
        output_options(subs.add_parser(name, help='Explain Nile and list commands'))
    for name, (_, description) in TOPICS.items():
        p = subs.add_parser(name, help=description)
        p.add_argument('selection', nargs='?', default='', help='list, search words, or an exact bundled route/skill slug')
        page_options(p)
        output_options(p)
    p = subs.add_parser('list', help='Browse every indexed guide or payload file')
    p.add_argument('kind', nargs='?', choices=['overview', 'skills', 'blender', 'routes', 'files', 'logical'], default='overview')
    page_options(p)
    output_options(p)
    p = subs.add_parser('search', help='Search every catalog')
    p.add_argument('query')
    p.add_argument('--limit', type=int, default=30)
    p.add_argument('--offset', type=int, default=0)
    p.add_argument('--all', action='store_true')
    output_options(p)
    p = subs.add_parser('read', help='Read an exact route, skill or method')
    p.add_argument('route')
    output_options(p)
    p = subs.add_parser('update', help='Verify and update only the invoking installation from latest GitHub')
    p.add_argument('--check', action='store_true', help='Download/verify candidate without replacing the install')
    output_options(p)
    for name in HELPERS:
        p = subs.add_parser(name, help='Run ' + HELPERS[name], add_help=False)
        p.add_argument('args', nargs=argparse.REMAINDER)
    p = subs.add_parser('help', help='Show help for any command')
    p.add_argument('topic', nargs='?')
    return parser, subs


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # Pass helper options exactly, including --help, to their existing parsers.
    if argv and argv[0] in HELPERS:
        if len(argv) == 1 and argv[0] in {'rickstyle', 'captions', 'theo'}:
            args = argparse.Namespace(json=False, render='auto')
            return read({'rickstyle': 'rickstyle', 'captions': 'voice', 'theo': 'theo'}[argv[0]], args)
        return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / HELPERS[argv[0]]), *argv[1:]], check=False).returncode
    parser, subs = make_parser()
    args = None
    try:
        args = parser.parse_args(argv)
        if hasattr(args, 'limit') and (args.limit < 1 or args.offset < 0):
            raise ValueError('--limit must be positive and --offset nonnegative')
        if not args.command or args.command == 'help':
            topic = getattr(args, 'topic', None)
            if topic in HELPERS:
                return main([topic, '--help'])
            if topic and topic not in subs.choices:
                raise ValueError('Unknown command: ' + topic)
            (subs.choices[topic] if topic else parser).print_help()
            return 0
        if args.command in {'explain', 'commands'}:
            markdown = ('# Nile Animator\n\nA compact guidance library for 2D, 2.5D and real 3D animation, '
                        'narration, captions, sound and checked delivery.\n\n' + table(['Command', 'Purpose'], command_rows()) +
                        '\n\n504 skill guides and 366 Blender method guides. Renderers, models and stock media stay outside the skill. '
                        'Presence of a guide does not certify a runtime.\n\nInstallation and updates acquire the payload through '
                        'npx Skills CLI only. Updates are explicit, preserve local edits and retain a backup. '
                        'Glow is optional; redirected output stays Markdown.\n\nUse `help COMMAND` for arguments.')
            return emit(markdown, args, {'commands': [{'command': a, 'purpose': b} for a, b in command_rows()],
                                         'skills': len(reference.catalogs()[0]), 'blender_methods': len(reference.catalogs()[1])})
        if args.command == 'list':
            return listing(args)
        if args.command == 'search':
            return listing(args, 'all')
        if args.command == 'read':
            return read(args.route, args)
        if args.command == 'update':
            return update(args)
        if args.command in TOPICS:
            if not args.selection:
                return read(TOPICS[args.command][0], args)
            if args.selection != 'list':
                value = args.selection
                skills, _ = reference.catalogs()
                if value in reference.ALIASES or ':' in value:
                    return read(value, args)
                if any(r['slug'] == value for r in skills):
                    return read('skill:' + value, args)
                args.query = value
            return listing(args, 'all', args.command)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        if getattr(args, 'json', False) or '--json' in argv:
            print(json.dumps({'schema_version': 1, 'status': 'error',
                              'error': {'code': 'usage_error' if isinstance(error, UsageError) else 'command_failed',
                                        'message': str(error)}}, ensure_ascii=False))
        else:
            print('nile-animator: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
