import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import kokoro_setup


class KokoroSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'package/references/nile/tools/kokoro-fastapi'
        self.source.mkdir(parents=True)
        self.file = self.source / 'app.py'
        self.file.write_text('original source\n')
        (self.root / 'package/manifests').mkdir()
        entry = {'path': self.file.relative_to(self.root / 'package').as_posix(), 'sha256': kokoro_setup.sha(self.file)}
        (self.root / 'package/manifests/source-files.json').write_text(json.dumps({'files': [entry]}))
        self.runtime = self.root / 'runtime'
        self.asset_spec = {'source_commit': 'test-commit', 'model': [], 'voices': []}

    def test_stage_rejects_unmanifested_source_before_writing(self):
        (self.source / 'extra.py').write_text('unreviewed\n')
        with patch.object(kokoro_setup, 'ROOT', self.root / 'package'), patch.object(kokoro_setup, 'SOURCE', self.source), \
                patch.object(kokoro_setup, 'assets', return_value=self.asset_spec):
            with self.assertRaises(ValueError):
                kokoro_setup.stage(self.runtime)
        self.assertFalse(self.runtime.exists())

    def test_stage_preserves_source_and_refuses_existing_destination(self):
        with patch.object(kokoro_setup, 'ROOT', self.root / 'package'), patch.object(kokoro_setup, 'SOURCE', self.source), \
                patch.object(kokoro_setup, 'assets', return_value=self.asset_spec):
            kokoro_setup.stage(self.runtime)
            self.assertEqual((self.runtime / 'source/app.py').read_text(), self.file.read_text())
            with self.assertRaises(ValueError):
                kokoro_setup.stage(self.runtime)

    def test_source_and_receipt_tampering_cannot_authorize_execution(self):
        with patch.object(kokoro_setup, 'ROOT', self.root / 'package'), patch.object(kokoro_setup, 'SOURCE', self.source), \
                patch.object(kokoro_setup, 'assets', return_value=self.asset_spec):
            kokoro_setup.stage(self.runtime)
            self.assertEqual(kokoro_setup.verify(self.runtime)['status'], 'verified')
            app = self.runtime / 'source/app.py'
            app.write_text('reviewed changed source\n')
            with self.assertRaises(ValueError):
                kokoro_setup.verify(self.runtime)
            data = json.loads((self.runtime / 'runtime.json').read_text())
            data['source_files'][0]['sha256'] = kokoro_setup.sha(app)
            (self.runtime / 'runtime.json').write_text(json.dumps(data))
            with patch.object(kokoro_setup.subprocess, 'call', side_effect=AssertionError('No execution')):
                with self.assertRaisesRegex(ValueError, 'pinned package manifest'):
                    kokoro_setup.serve(self.runtime)

    def test_changed_commit_or_extra_receipt_path_is_rejected(self):
        with patch.object(kokoro_setup, 'ROOT', self.root / 'package'), patch.object(kokoro_setup, 'SOURCE', self.source), \
                patch.object(kokoro_setup, 'assets', return_value=self.asset_spec):
            kokoro_setup.stage(self.runtime)
            receipt = self.runtime / 'runtime.json'
            original = receipt.read_text()
            for change in ['commit', 'path']:
                data = json.loads(original)
                if change == 'commit':
                    data['source_commit'] = 'unreviewed-commit'
                else:
                    data['source_files'].append({'path': '../outside.py', 'sha256': '0' * 64})
                receipt.write_text(json.dumps(data))
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'pinned package manifest'):
                    kokoro_setup.verify(self.runtime)

    def test_bad_existing_asset_is_preserved_without_network(self):
        asset = self.root / 'model.pth'
        asset.write_bytes(b'preserve this')
        with patch('urllib.request.urlopen', side_effect=AssertionError('No network allowed')):
            with self.assertRaises(ValueError):
                kokoro_setup.fetch_one('https://example.invalid/model', asset, '0' * 64)
        self.assertEqual(asset.read_bytes(), b'preserve this')

    def test_matching_existing_asset_is_reused_without_network(self):
        asset = self.root / 'model.pth'
        asset.write_bytes(b'checked fixture')
        with patch('urllib.request.urlopen', side_effect=AssertionError('No network allowed')):
            kokoro_setup.fetch_one('https://example.invalid/model', asset, kokoro_setup.sha(asset))

    def test_download_hash_failure_never_publishes_asset(self):
        asset = self.root / 'model.pth'
        with patch('urllib.request.urlopen', return_value=io.BytesIO(b'wrong download')):
            with self.assertRaises(ValueError):
                kokoro_setup.fetch_one('https://example.invalid/model', asset, '0' * 64)
        self.assertFalse(asset.exists())


if __name__ == '__main__':
    unittest.main()
