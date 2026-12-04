"""Promote reviewed, licensed source captures; index canonical skills lazily."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import re
import shutil

BASE = Path(__file__).resolve().parents[1]
MCP = {'HoldMyBeer-gg/blenderwright', 'ahujasid/mcp-for-blender',
       'bpy-dev/blender-mcp', 'dcc-mcp/dcc-mcp-blender',
       'seehiong/blender-mcp-bridge', 'scenario-labs/blender-plugin',
       'ifBars/blender-agent-studio', 'sandraschi/blender-mcp',
       'sixtysevenlf/dsh-blender-plugin', 'shefq/blendrelay-mcp',
       'PoBruno/mcp-blender-agent'}
PRIMARY = {'EL4CTEO/blender-skills': 'Executable Blender 5.2+ production helpers and asset QA',
           'arjun988/blender-skills': 'Specialist direction, styles, modeling and game-asset pipelines',
           'HoldMyBeer-gg/blenderwright': 'Optional structured local MCP with authenticated socket',
           'ahujasid/mcp-for-blender': 'Optional Python-centric MCP with visual and asset tools',
           'scenario-labs/skills': 'Blender specialist knowledge; retain existing local variants',
           'Impertio-Studio/Blender-Bonsai-ifcOpenshell-Sverchok-Claude-Skill-Package':
               'AEC, Blender API, Bonsai/IFC and Sverchok reference workflows',
           'mromidev/claude-blender-skills': 'Cinematic car, forest and camera production references',
           'dcc-mcp/dcc-mcp-blender': 'Typed DCC pipeline tools and Blender domain skills'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def license_records(root):
    rows = []
    for path in sorted(root.iterdir()):
        if not path.is_file() or not path.name.lower().startswith(('license', 'licence', 'copying')):
            continue
        text = path.read_text(errors='replace')
        if 'GNU GENERAL PUBLIC LICENSE' in text:
            label = 'GPL-3.0-or-later' if 'Version 3' in text else 'GPL (see exact text)'
        elif 'Apache License' in text:
            label = 'Apache-2.0'
        elif 'Permission is hereby granted, free of charge' in text:
            label = 'MIT'
        elif 'Redistribution and use in source and binary forms' in text:
            label = 'BSD (see exact text)'
        elif 'CC0' in text:
            label = 'CC0-1.0'
        else:
            label = 'custom; manual review required'
        rows.append({'path': path.name, 'licence': label, 'sha256': sha(path)})
    return rows


def canonical_paths(repo, root):
    paths = sorted(root.rglob('SKILL.md'))
    if repo == 'arjun988/blender-skills':
        paths = [p for p in paths if p.relative_to(root).as_posix().startswith('.claude/skills/')]
    elif repo == 'RobLe3/cc-blender-skill':
        paths = [p for p in paths if p.relative_to(root).as_posix().startswith('plugin/skills/')]
    elif repo == 'SamuelAsherRivello/ai-skills-blender':
        paths = [p for p in paths if p.relative_to(root).as_posix().startswith('skills/')]
    elif repo == 'scenario-labs/skills':
        paths = [p for p in paths if p.parent.name.startswith('scenario-blender')]
    unique, aliases = {}, {}
    for path in paths:
        digest = sha(path)
        if digest in unique:
            aliases.setdefault(digest, []).append(path.relative_to(root).as_posix())
        else:
            unique[digest] = path
    return [(p, aliases.get(d, [])) for d, p in unique.items()]


def main():
    sources, skills = [], []
    for pin in json.loads((BASE / 'research/source-pins.json').read_text())['pins']:
        repo, commit = pin['repository'], pin.get('commit')
        if not commit:
            sources.append(dict(pin, status='unavailable', bundled=False))
            continue
        folder = repo.replace('/', '--') + '-' + commit[:12]
        reviewed = BASE / 'work/source-review' / folder
        snapshot_path = reviewed / 'SNAPSHOT.json'
        if not snapshot_path.is_file():
            sources.append(dict(pin, status='capture failed; link only', bundled=False))
            continue
        snapshot = json.loads(snapshot_path.read_text())
        licences = license_records(reviewed)
        accepted = bool(licences) and all(not r['licence'].startswith('custom') for r in licences)
        row = dict(pin, id=repo.replace('/', '--').lower(),
                   kind='mcp-server' if repo in MCP else 'resource-index' if repo == 'agmmnn/awesome-blender' else 'skill-pack',
                   licence_records=licences, bundled=accepted,
                   status='pinned reference available' if accepted else 'link only; redistribution licence unconfirmed',
                   role=PRIMARY.get(repo, 'Specialized alternative; select by the actual brief'),
                   archive_sha256=snapshot['archive_sha256'],
                   file_count=len(snapshot['files']), omitted_count=len(snapshot['omitted']),
                   runtime_status='not tested', reviewed='source inventory, licence and entrypoints',
                   upstream_claims_are_not_local_validation=True)
        if not accepted:
            row['canonical_skill_count'] = len(canonical_paths(repo, reviewed))
            sources.append(row)
            continue
        destination = BASE / 'sources' / folder
        if destination.exists():
            assert sha(destination / 'SNAPSHOT.json') == sha(snapshot_path), folder
        else:
            shutil.copytree(reviewed, destination)
        row.update({'path': destination.relative_to(BASE).as_posix(),
                    'snapshot_sha256': sha(destination / 'SNAPSHOT.json')})
        entries = canonical_paths(repo, destination)
        row['canonical_skill_count'] = len(entries)
        seen_ids = set()
        for path, mirrors in entries:
            text = path.read_text(errors='replace')
            match = re.search(r'^name:\s*[\'"]?([^\n\'"]+)', text, re.M)
            name = match.group(1).strip() if match else path.parent.name
            identifier = row['id'] + '::' + name
            if identifier in seen_ids:
                identifier += ':' + path.parent.relative_to(destination).as_posix().replace('/', ':')
            seen_ids.add(identifier)
            header = text.split('---', 2)[1] if text.startswith('---') else ''
            desc = re.search(r'^description:\s*(.*(?:\n[ \t]+[^\n]*)*)', header, re.M)
            description = re.sub(r'\s+', ' ', desc.group(1)).strip(' "\'|>-') if desc else ''
            skills.append({'id': identifier, 'name': name, 'repository': repo,
                           'commit': commit, 'path': path.relative_to(BASE).as_posix(),
                           'sha256': sha(path), 'description': description,
                           'mirrors_not_counted': mirrors,
                           'status': 'reference; read before use; runtime preflight required'})
        sources.append(row)
    stamp = datetime.now(timezone.utc).isoformat()
    registry = {'schema_version': 1, 'checked_at': stamp,
                'scope': '40 primary GitHub repositories selected from public Blender MCP/skill searches; not an exhaustive internet inventory',
                'selection': 'Task coverage, source/licence availability, inspectable tooling, compatibility and separation of reference claims from local tests; stars are not a quality gate',
                'source_repositories': len(sources),
                'bundled_repositories': sum(r['bundled'] for r in sources),
                'canonical_source_skills': len(skills),
                'sources': sources,
                'web_resources': [
                    {'url': 'https://docs.blender.org/api/current/', 'status': 'browser reviewed', 'observed_version': '5.3'},
                    {'url': 'https://docs.blender.org/api/current/info_gotcha.html', 'status': 'linked from official API index'},
                    {'url': 'https://docs.blender.org/api/current/info_best_practice.html', 'status': 'linked from official API index'},
                    {'url': 'https://docs.blender.org/api/current/change_log.html', 'status': 'linked from official API index'},
                    {'url': 'https://projects.blender.org/lab/blender_mcp', 'status': 'browser challenge; content not verified'},
                    {'url': 'https://www.blender.org/lab/mcp-server/', 'status': 'browser challenge; content not verified'},
                    {'url': 'https://docs.blender.org/manual/en/latest/', 'status': 'primary manual; link for task-specific reading'},
                    {'url': 'https://studio.blender.org/training/', 'status': 'primary training index; access/individual licence required'},
                    {'url': 'https://extensions.blender.org/', 'status': 'primary extension catalogue; check each selected extension'},
                ],
                'not_performed': ['No global addon/MCP activation', 'No paid generation, account or credential changes',
                                  'No claim to have found every internet resource', 'No git contribution commands']}
    (BASE / 'registry.json').write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n')
    (BASE / 'skill-index.json').write_text(json.dumps({'schema_version': 1, 'skills': skills}, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: registry[k] for k in ['source_repositories', 'bundled_repositories', 'canonical_source_skills']}, indent=2))


if __name__ == '__main__':
    main()
