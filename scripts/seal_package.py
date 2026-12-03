#!/usr/bin/env python3
"""Record checksums of this finished package, excluding self-referential reports."""
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {'manifests/package-files.json', 'manifests/verification.json'}

def main():
    files = []
    for p in sorted(ROOT.rglob('*')):
        if p.relative_to(ROOT).parts[0] == '.git':
            continue
        if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.suffix == '.pyc':
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel in EXCLUDED:
            continue
        h = hashlib.sha256()
        with p.open('rb') as f:
            for data in iter(lambda: f.read(1024 * 1024), b''):
                h.update(data)
        files.append({'path': rel, 'sha256': h.hexdigest(), 'bytes': p.stat().st_size})
    data = {'schema_version': 1, 'sealed_at': datetime.now(timezone.utc).isoformat(),
            'excluded': sorted(EXCLUDED), 'files': files}
    (ROOT / 'manifests/package-files.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'files': len(files), 'bytes': sum(x['bytes'] for x in files)}))

if __name__ == '__main__':
    main()
