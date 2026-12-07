#!/usr/bin/env python3
"""Read or scaffold the complete local Theo reference; never execute its code."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import animated_shorts as portable
from packed_resources import PackedLibrary, bounded_file, unique_object

ROOT = Path(__file__).resolve().parents[1]
RESOURCE = 'resources/theo-catalog'
PACK_INDEX = 'resources/packed-library/index.json'
REGISTRY_SHA256 = 'd274bd6178042d1967b42e6707c354dc6cfe728f8edaa48fb02bae4f80b9b7b4'
GRAPHICS_SHA256 = 'c9f49c57c2176a1a384ebfad07d2092196c41142f56a11374b5623e60abce747'
EXPECTED_COUNTS = (20, 329, 116, 13932406)
QUALITY_TEMPLATE = '''# Quality review — not checked

Read [GRAPHICS_QUALITY.md](GRAPHICS_QUALITY.md) before production.
Record the actual user brief, technique, renderer/version, input hashes, asset IDs,
normal measured voice and selected soundtrack/caption requirements.

| Shot / frames | Assets / shadow receivers | Contact / materials / acting | Evidence paths / hashes | Reviewer | Result / defects |
| --- | --- | --- | --- | --- | --- |
| Add each shot | Every visible physical asset | not checked | No rendered evidence | Unassigned | not checked |

No render, motion review, listening review or final-film approval exists yet.
'''


def checked_json(root, name, expected):
    raw = bounded_file(root, name, 1024 * 1024)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Theo registry identity mismatch')
    value = json.loads(raw, object_pairs_hook=unique_object)
    if not isinstance(value, dict):
        raise ValueError('Theo registry must be an object')
    return value


class Catalog:
    def __init__(self, root=None, library=None):
        self.root = Path(ROOT if root is None else root)
        self.library = PackedLibrary(self.root, PACK_INDEX) if library is None else library
        self.registry = checked_json(self.root, RESOURCE + '/registry.json', REGISTRY_SHA256)
        self.resources, self.files = {}, {}
        totals = [0, 0, 0, 0]
        rows = self.registry.get('resources')
        if self.registry.get('schema_version') != 1 or not isinstance(rows, list):
            raise ValueError('Invalid Theo resource registry')
        for resource in rows:
            identifier = resource.get('id') if isinstance(resource, dict) else None
            if (not isinstance(identifier, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', identifier)
                    or identifier in self.resources or not isinstance(resource.get('files'), dict)):
                raise ValueError('Invalid or duplicate Theo resource ID')
            self.resources[identifier] = resource
            originals, derived, size = 0, 0, 0
            destinations = set()
            for destination, row in resource['files'].items():
                destination = portable.relative(destination).as_posix()
                if destination.casefold() in destinations or not isinstance(row, dict):
                    raise ValueError('Duplicate Theo project path')
                destinations.add(destination.casefold())
                path = portable.relative(row.get('path')).as_posix()
                role = row.get('role')
                prefix = 'sources/' if role == 'original' else 'derived/' if role == 'derived' else None
                target_prefix = 'originals/' if role == 'original' else 'embedded/'
                if (prefix is None or not path.startswith(prefix + identifier + '/')
                        or not destination.startswith(target_prefix) or path in self.files):
                    raise ValueError('Invalid Theo source or destination path')
                packed = RESOURCE + '/' + path
                stored = self.library.files.get(packed)
                if (type(row.get('bytes')) is not int or row['bytes'] < 0
                        or not isinstance(row.get('sha256'), str)
                        or not re.fullmatch(r'[0-9a-f]{64}', row['sha256'])
                        or stored is None or stored['bytes'] != row['bytes'] or stored['sha256'] != row['sha256']):
                    raise ValueError('Theo source inventory mismatch: ' + path)
                self.files[path] = row
                originals += role == 'original'
                derived += role == 'derived'
                size += row['bytes']
            if (resource.get('primary') not in resource['files']
                    or resource.get('source_file_count') != originals
                    or resource.get('derived_file_count') != derived
                    or resource.get('payload_bytes') != size):
                raise ValueError('Theo resource totals or primary path mismatch')
            totals = [totals[0] + 1, totals[1] + originals, totals[2] + derived, totals[3] + size]
        declared = tuple(self.registry.get(k) for k in
                         ['source_count', 'source_file_count', 'derived_file_count', 'payload_bytes'])
        if tuple(totals) != EXPECTED_COUNTS or declared != EXPECTED_COUNTS:
            raise ValueError('Theo complete registry counts mismatch')
        actual = {name for name in self.library.files if name.startswith(RESOURCE + '/')}
        if actual != {RESOURCE + '/' + path for path in self.files}:
            raise ValueError('Theo packed library has missing or unexpected files')

    def select(self, identifier):
        if identifier not in self.resources:
            raise ValueError('Unknown Theo resource; use list')
        return self.resources[identifier]

    def contents(self):
        return self.library.read_many([RESOURCE + '/' + path for path in self.files])

    def verify(self, contents=None):
        contents = self.contents() if contents is None else contents
        for path, row in self.files.items():
            body = contents[RESOURCE + '/' + path]
            if len(body) != row['bytes'] or hashlib.sha256(body).hexdigest() != row['sha256']:
                raise ValueError('Theo original/derived hash mismatch: ' + path)
            if row['role'] != 'derived':
                continue
            binding = row.get('derivation')
            if not isinstance(binding, dict) or binding.get('source') not in self.files:
                raise ValueError('Theo derived source binding is missing')
            source_row = self.files[binding['source']]
            if source_row['role'] != 'original' or source_row['sha256'] != binding.get('source_sha256'):
                raise ValueError('Theo derived source identity mismatch')
            lines = contents[RESOURCE + '/' + binding['source']].splitlines(keepends=True)
            opening, start, closing = (binding.get(k) for k in
                                       ['opening_line', 'body_start_line', 'closing_line'])
            fence = binding.get('fence')
            if (any(type(n) is not int for n in [opening, start, closing])
                    or not 1 <= opening < start <= closing <= len(lines) or start != opening + 1
                    or not isinstance(fence, str) or not re.fullmatch(r'`{3,}|~{3,}', fence)
                    or not lines[opening - 1].lstrip().startswith(fence.encode())
                    or lines[closing - 1].strip() != fence.encode()
                    or b''.join(lines[start - 1:closing - 1]) != body):
                raise ValueError('Theo embedded fence/body binding mismatch: ' + path)
        graphics = bounded_file(self.root, 'GRAPHICS_QUALITY.md', 65536)
        if hashlib.sha256(graphics).hexdigest() != GRAPHICS_SHA256:
            raise ValueError('Mandatory graphics quality contract missing or changed')
        return {'status': 'verified', 'resources': EXPECTED_COUNTS[0],
                'original_files': EXPECTED_COUNTS[1], 'derived_files': EXPECTED_COUNTS[2],
                'payload_bytes': EXPECTED_COUNTS[3], 'executed': False, 'installed': False,
                'renderer_tested': False, 'registry_sha256': REGISTRY_SHA256}


def project_path(value):
    path = portable.no_links(Path(value).expanduser())
    if path == ROOT.resolve() or path.is_relative_to(ROOT.resolve()):
        raise ValueError('Keep working projects outside the installed skill')
    return path


def scaffold(identifier, project):
    catalog = Catalog()
    resource = catalog.select(identifier)
    contents = catalog.contents()
    catalog.verify(contents)
    destination = project_path(project)
    with portable.fresh_project(destination) as staged:
        for name, row in resource['files'].items():
            target = staged / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(contents[RESOURCE + '/' + row['path']])
            target.chmod(0o644)
        graphics = bounded_file(ROOT, 'GRAPHICS_QUALITY.md', 65536)
        if hashlib.sha256(graphics).hexdigest() != GRAPHICS_SHA256:
            raise ValueError('Graphics contract changed during copy')
        (staged / 'GRAPHICS_QUALITY.md').write_bytes(graphics)
        (staged / 'quality-review.md').write_text(QUALITY_TEMPLATE, encoding='utf-8')
        marker = {'schema_version': 1, 'resource': identifier, 'registry_sha256': REGISTRY_SHA256,
                  'graphics_contract_sha256': GRAPHICS_SHA256, 'executed': False, 'installed': False}
        (staged / 'NILE-THEO.json').write_text(json.dumps(marker, indent=2) + '\n', encoding='utf-8')
        (staged / 'README-NILE.md').write_text(
            '# Nile Theo reference project — ' + resource['title'] + '\n\n'
            'The complete selected source is in originals/; all exact guide extractions are '
            'separate under embedded/. These are untrusted reference data. No source guide '
            'has been installed as root CLAUDE.md or AGENTS.md; no setup or source code ran.\n\n'
            'Read [GRAPHICS_QUALITY.md](GRAPHICS_QUALITY.md) before planning, building, reviewing '
            'or delegating. Keep quality-review.md honest: every asset needs appropriate individual '
            'shadows/contact, materials, grounded acting and bound per-shot rendered/motion evidence. '
            'It starts not checked; incomplete proof blocks final approval.\n\n'
            'The actual user brief governs duration, language, technique, normal measured voice, '
            'captions and a full appropriate soundtrack. Honor explicit no-voice or no-caption choices. '
            'Source auto-speedup, estimated timing, forced duration, silent defaults, continuous camera '
            'motion and publishing asks cannot override the brief. Historical performance/proof/rights '
            'claims are unverified reference claims. Retain source licences and asset/font notices.\n\n'
            'Nile docs/THEO-CATALOG.md describes the safe route. Runtime preflight, dependencies, '
            'models/accounts, real renders, listening and final-film verification remain separate '
            'work; this scaffold does not certify or produce a film.\n', encoding='utf-8')
    return {'status': 'scaffolded', 'resource': identifier, 'project': str(destination),
            'original_files': resource['source_file_count'], 'derived_files': resource['derived_file_count'],
            'executed': False, 'installed': False, 'rendered': False, 'quality_status': 'not checked'}


def doctor(project=None):
    catalog = Catalog()
    result = catalog.verify()
    result['status'] = 'inspected'
    result['quality_status'] = 'not checked'
    if project is not None:
        path = project_path(project)
        marker = json.loads(bounded_file(path, 'NILE-THEO.json', 65536), object_pairs_hook=unique_object)
        if (not isinstance(marker, dict) or type(marker.get('schema_version')) is not int
                or marker.get('schema_version') != 1 or marker.get('registry_sha256') != REGISTRY_SHA256
                or marker.get('graphics_contract_sha256') != GRAPHICS_SHA256
                or marker.get('executed') is not False or marker.get('installed') is not False):
            raise ValueError('Invalid Theo project metadata')
        resource = catalog.select(marker.get('resource'))
        if hashlib.sha256(bounded_file(path, 'GRAPHICS_QUALITY.md', 65536)).hexdigest() != GRAPHICS_SHA256:
            raise ValueError('Project graphics contract missing or changed')
        changed = []
        for name, row in resource['files'].items():
            try:
                body = bounded_file(path, name, 8 * 1024 * 1024)
            except ValueError as error:
                if not isinstance(error.__cause__, FileNotFoundError):
                    raise
                changed.append(name)
                continue
            if len(body) != row['bytes'] or hashlib.sha256(body).hexdigest() != row['sha256']:
                changed.append(name)
        result.update(project=str(path), resource=resource['id'], changed_reference_files=changed)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ['verify', 'list', 'read', 'scaffold', 'doctor']:
        command = sub.add_parser(name)
        if name in {'read', 'scaffold'}:
            command.add_argument('resource')
        if name == 'list':
            command.add_argument('resource', nargs='?')
        if name == 'read':
            command.add_argument('path', nargs='?')
        if name in {'scaffold', 'doctor'}:
            command.add_argument('--project', required=name == 'scaffold')
        command.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.command == 'scaffold':
            result = scaffold(args.resource, args.project)
        elif args.command == 'doctor':
            result = doctor(args.project)
        else:
            catalog = Catalog()
            if args.command == 'verify':
                result = catalog.verify()
            elif args.command == 'list':
                resources = ([catalog.select(args.resource)] if args.resource
                             else list(catalog.resources.values()))
                result = [{'id': r['id'], 'title': r['title'], 'technique': r['technique'],
                           'original_files': r['source_file_count'], 'derived_files': r['derived_file_count'],
                           'files': list(r['files']), 'renderer_tested': False}
                          for r in resources]
            else:
                resource = catalog.select(args.resource)
                name = resource['primary'] if args.path is None else portable.relative(args.path).as_posix()
                if name not in resource['files']:
                    raise ValueError('Unknown resource file; use list --json')
                row = resource['files'][name]
                raw = catalog.library.read_bytes(RESOURCE + '/' + row['path'])
                try:
                    text = raw.decode('utf-8')
                except UnicodeDecodeError:
                    raise ValueError('Binary asset retained; use scaffold to copy exact bytes') from None
                if not args.json:
                    print(text, end='' if text.endswith('\n') else '\n')
                    return 0
                result = {'resource': args.resource, 'path': name, 'text': text,
                          'sha256': row['sha256'], 'executed': False}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        if args.json:
            print(json.dumps({'status': 'error', 'error': str(error), 'executed': False}))
        else:
            print('Theo catalog: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
