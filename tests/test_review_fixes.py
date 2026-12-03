import hashlib
import io
import json
import os
from pathlib import Path, PureWindowsPath
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from test_tools import load


def windows_relative_paths():
    original = Path.relative_to

    def relative(path, *parents, **kwargs):
        return PureWindowsPath(original(path, *parents, **kwargs).as_posix())

    return patch.object(Path, 'relative_to', relative)


class PortableManifestTests(unittest.TestCase):
    def test_snapshot_writes_portable_source_and_origin_keys(self):
        module = load('snapshot_nile')
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / 'source', Path(directory) / 'package'
            skill = source / '.agents/skills/example/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('Fixture skill')
            (skill.parent / '.gitattributes').write_bytes(b'* text eol=crlf\r\n')
            (skill.parent / '.gitignore').write_bytes(b'SKILL.md\r\n')
            (source / 'animator-skills.json').write_text('{"skills": []}')
            (output / 'manifests').mkdir(parents=True)
            with windows_relative_paths():
                module.build(source, output)
            source_keys = [row['path'] for row in json.loads(
                (output / 'manifests/source-files.json').read_text())['files']]
            origins = json.loads((output / 'manifests/origin-map.json').read_text())
            self.assertIn('references/nile/.agents/skills/example/SKILL.md', source_keys)
            self.assertTrue(all('\\' not in key for key in [*source_keys, *origins.values()]))
            self.assertTrue(all((output / key).is_file() for key in origins.values()))
            bundled = output / 'references/nile/.agents/skills/example'
            self.assertEqual((bundled / '.gitattributes.reference').read_bytes(), b'* text eol=crlf\r\n')
            self.assertEqual((bundled / '.gitignore.reference').read_bytes(), b'SKILL.md\r\n')
            self.assertFalse((bundled / '.gitattributes').exists())
            self.assertFalse((bundled / '.gitignore').exists())

    def test_windows_keys_survive_resealing_and_verification(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'manifests').mkdir()
            (root / 'docs').mkdir()
            (root / 'SKILL.md').write_text('---\nname: nile-animator\ndescription: Test fixture.\n---\n')
            (root / 'README.md').write_text('[Guide](docs/guide.md)')
            (root / 'docs/guide.md').write_text('Fixture guide')
            skill = root / 'references/nile/.agents/skills/example/SKILL.md'
            skill.parent.mkdir(parents=True)
            skill.write_text('Fixture skill')
            entry = {'path': skill.relative_to(root).as_posix(),
                     'sha256': hashlib.sha256(skill.read_bytes()).hexdigest()}
            (root / 'manifests/source-files.json').write_text(json.dumps({'files': [entry]}))
            (root / 'manifests/skills.json').write_text(json.dumps({
                'named_entries': 1, 'skills': [{**entry, 'slug': 'example'}]}))
            (root / 'manifests/verification.json').write_text('{}')
            sealer, verifier = load('seal_package'), load('verify_package')
            sealer.ROOT = root
            with windows_relative_paths():
                sealer.main()
                sealer.main()
                self.assertEqual(verifier.verify(root)['errors'], [])
            keys = {entry['path'] for entry in json.loads(
                (root / 'manifests/package-files.json').read_text())['files']}
            self.assertIn('docs/guide.md', keys)
            self.assertFalse(any('\\' in key for key in keys))
            self.assertNotIn('manifests/package-files.json', keys)
            self.assertNotIn('manifests/verification.json', keys)

    def test_kokoro_stage_and_check_use_windows_independent_keys(self):
        module = load('kokoro_setup')
        with tempfile.TemporaryDirectory() as directory:
            package = Path(directory) / 'package'
            source = package / 'references/nile/tools/kokoro-fastapi'
            source.mkdir(parents=True)
            app = source / 'app.py'
            app.write_text('fixture source')
            (package / 'manifests').mkdir()
            (package / 'manifests/source-files.json').write_text(json.dumps({'files': [{
                'path': app.relative_to(package).as_posix(), 'sha256': module.sha(app)}]}))
            module.ROOT, module.SOURCE = package, source
            runtime = Path(directory) / 'runtime'
            with patch.object(module, 'assets', return_value={
                    'source_commit': 'fixture', 'model': [], 'voices': []}), windows_relative_paths():
                module.stage(runtime)
                self.assertEqual(module.verify(runtime)['status'], 'verified')
            receipt = json.loads((runtime / 'runtime.json').read_text())
            self.assertEqual(receipt['source_files'][0]['path'], 'source/app.py')


class ReferenceArchiveTests(unittest.TestCase):
    def setUp(self):
        self.module = load('fetch_reference')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / 'snapshot'

    def archive(self, entries):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
            for name, data in entries:
                info = tarfile.TarInfo(name)
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        return buffer.getvalue()

    def capture(self, archive):
        with patch.object(self.module.urllib.request, 'urlopen', return_value=io.BytesIO(archive)):
            return self.module.capture('fixture/repo', 'a' * 40, self.output)

    def test_valid_capture_preserves_code_and_omits_media(self):
        result = self.capture(self.archive([('repo/code.py', b'fixture source'),
                                            ('repo/stock.wav', b'excluded audio')]))
        self.assertEqual(result['files'], 1)
        self.assertEqual((self.output / 'code.py').read_bytes(), b'fixture source')
        manifest = json.loads((self.output / 'SNAPSHOT.json').read_text())
        self.assertEqual(manifest['omitted'][0]['path'], 'stock.wav')
        self.assertFalse((self.output / 'stock.wav').exists())

    def test_member_limit_rejects_without_publishing_partial_snapshot(self):
        with patch.object(self.module, 'MAX_MEMBERS', 1):
            with self.assertRaisesRegex(ValueError, 'member-count'):
                self.capture(self.archive([('repo/a.py', b'a'), ('repo/b.py', b'b')]))
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_actual_expansion_is_bounded(self):
        with patch.object(self.module, 'MAX_EXPANDED_BYTES', 12 * 1024):
            with self.assertRaisesRegex(ValueError, 'expanded-byte'):
                self.capture(self.archive([('repo/large.py', b'x' * 20 * 1024)]))
        self.assertFalse(self.output.exists())

    def test_tar_trailer_cannot_bypass_expansion_bound(self):
        with patch.object(self.module, 'MAX_EXPANDED_BYTES', 4096):
            with self.assertRaisesRegex(ValueError, 'expanded-byte'):
                self.capture(self.archive([('repo/small.py', b'x')]))
        self.assertFalse(self.output.exists())

    def test_download_is_bounded(self):
        with patch.object(self.module, 'MAX_DOWNLOAD_BYTES', 10):
            with self.assertRaisesRegex(ValueError, '250 MiB'):
                self.capture(self.archive([('repo/file.py', b'x')]))
        self.assertFalse(self.output.exists())

    def test_path_escape_is_rejected_on_both_path_flavors(self):
        for name in ['repo/../escape.py', '/repo/absolute.py',
                     'repo/C:\\escape.py', 'repo/..\\escape.py']:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'Unsafe'):
                self.capture(self.archive([(name, b'x')]))
            self.assertFalse(self.output.exists())


class HyperFramesPrivacyTests(unittest.TestCase):
    def test_windows_bypasses_batch_shell_for_metacharacter_paths(self):
        module = load('hyperframes')
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            shim = base / 'npx.cmd'
            cli = base / 'node_modules/npm/bin/npx-cli.js'
            cli.parent.mkdir(parents=True)
            cli.write_text('// fixture, never executed')
            with patch.object(module.sys, 'platform', 'win32'), \
                    patch.object(module.shutil, 'which', side_effect=lambda name: str(shim) if name == 'npx.cmd' else '/fixture/node'), \
                    patch.object(module.subprocess, 'call', return_value=0) as call:
                module.run(['render', '--output', 'film & music | final.mp4'])
            self.assertEqual(call.call_args.args[0][:2], ['/fixture/node', str(cli)])
            self.assertEqual(call.call_args.args[0][-1], 'film & music | final.mp4')
            self.assertNotIn('shell', call.call_args.kwargs)

    def test_cli_forces_telemetry_opt_out_and_preserves_arguments_and_status(self):
        module = load('hyperframes')
        with patch.dict(os.environ, {'HYPERFRAMES_NO_TELEMETRY': '0', 'DO_NOT_TRACK': '0'}), \
                patch.object(module.shutil, 'which', return_value='/fixture/npx'), \
                patch.object(module.subprocess, 'call', return_value=7) as call:
            self.assertEqual(module.run(['render', '--output', 'film with spaces.mp4']), 7)
        command = call.call_args.args[0]
        environment = call.call_args.kwargs['env']
        self.assertEqual(command, ['/fixture/npx', '--yes', 'hyperframes@0.10.10',
                                   'render', '--output', 'film with spaces.mp4'])
        self.assertEqual(environment['HYPERFRAMES_NO_TELEMETRY'], '1')
        self.assertEqual(environment['DO_NOT_TRACK'], '1')


if __name__ == '__main__':
    unittest.main()
