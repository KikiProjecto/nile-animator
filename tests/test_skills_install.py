import base64
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from test_tools import load


class SkillsCopyCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.module = load('complete_install')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'manifests').mkdir()
        self.fixture = self.root / 'references/example/metadata.json'
        self.fixture.parent.mkdir(parents=True)
        self.fixture.write_bytes(b'{"fixture":true}\n')
        self.entry = {'path': 'references/example/metadata.json',
                      'sha256': hashlib.sha256(self.fixture.read_bytes()).hexdigest()}
        (self.root / 'manifests/source-files.json').write_text(json.dumps({'files': [self.entry]}))
        self.module.build(self.root)
        self.payload = self.root / self.module.COMPAT
        self.seal_payload()

    def seal_payload(self):
        (self.root / 'manifests/package-files.json').write_text(json.dumps({'files': [
            self.entry, {'path': self.module.COMPAT,
                         'sha256': hashlib.sha256(self.payload.read_bytes()).hexdigest()}]}))

    def test_filtered_fixture_restores_exact_bytes_and_is_idempotent(self):
        original = self.fixture.read_bytes()
        self.fixture.unlink()
        self.assertEqual(self.module.complete(self.root)['restored'], 1)
        self.assertEqual(self.fixture.read_bytes(), original)
        self.assertEqual(self.module.complete(self.root)['restored'], 0)

    def test_modified_existing_fixture_is_preserved(self):
        self.fixture.write_bytes(b'preserve this')
        with self.assertRaisesRegex(ValueError, 'preserving'):
            self.module.complete(self.root)
        self.assertEqual(self.fixture.read_bytes(), b'preserve this')

    def test_tampered_compatibility_payload_is_rejected_before_writes(self):
        self.fixture.unlink()
        value = json.loads(self.payload.read_text())
        value['files'][0]['base64'] = base64.b64encode(b'unreviewed').decode()
        self.payload.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'sealed package'):
            self.module.complete(self.root)
        self.assertFalse(self.fixture.exists())

    def test_escaping_path_is_rejected_even_with_resealed_payload(self):
        value = json.loads(self.payload.read_text())
        value['files'][0]['path'] = '../metadata.json'
        self.payload.write_text(json.dumps(value))
        self.entry['path'] = '../metadata.json'
        self.seal_payload()
        with self.assertRaisesRegex(ValueError, 'Unsafe'):
            self.module.complete(self.root)


if __name__ == '__main__':
    unittest.main()
