import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / 'references/nile/blender-integrations/scripts/library.py'


def load_library():
    spec = importlib.util.spec_from_file_location('nile_blender_library_test', HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BlenderLibraryTests(unittest.TestCase):
    def setUp(self):
        self.module = load_library()
        self.temp = tempfile.TemporaryDirectory(prefix='nile blender library test ')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        source = self.base / 'sources/example'
        source.mkdir(parents=True)
        skill = source / 'SKILL.md'
        skill.write_text('---\nname: blender-example\ndescription: Fixture only.\n---\nBody.\n')
        ignore = source / '.gitignore.reference'
        ignore.write_text('original ignore bytes\n')
        example = source / '.env.example.reference'
        example.write_text('EXAMPLE_VALUE=placeholder\n')
        def row(path, name):
            return {'path': name, 'bytes': path.stat().st_size,
                    'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        snapshot = {'repository': 'example/blender', 'commit': 'a' * 40,
                    'files': [row(skill, 'SKILL.md'), row(ignore, '.gitignore'), row(example, '.env.example')]}
        manifest = source / 'SNAPSHOT.json'
        manifest.write_text(json.dumps(snapshot))
        (self.base / 'registry.json').write_text(json.dumps({
            'source_repositories': 1, 'bundled_repositories': 1,
            'sources': [{'repository': 'example/blender', 'commit': 'a' * 40,
                         'bundled': True, 'path': 'sources/example',
                         'snapshot_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest()}]}))
        index = {'id': 'example::blender-example', 'name': 'blender-example',
                 'path': 'sources/example/SKILL.md',
                 'sha256': hashlib.sha256(skill.read_bytes()).hexdigest()}
        (self.base / 'skill-index.json').write_text(json.dumps({'skills': [index]}))

    def test_portable_inert_ignore_keeps_source_integrity(self):
        result = self.module.verify(self.base)
        self.assertEqual(result['status'], 'passed', result)
        self.assertEqual(result['source_files_checked'], 3)

    def test_changed_skill_is_refused_before_read(self):
        (self.base / 'sources/example/SKILL.md').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.module.read_skill('example::blender-example', self.base)
        self.assertEqual(self.module.verify(self.base)['status'], 'failed')

    def test_source_manifest_cannot_be_replaced_silently(self):
        (self.base / 'sources/example/SNAPSHOT.json').write_text('{}')
        result = self.module.verify(self.base)
        self.assertEqual(result['status'], 'failed')
        self.assertIn('Source manifest changed', result['errors'][0])

    def test_path_traversal_and_foreign_absolute_paths_are_refused(self):
        for value in ['../outside', '/absolute', 'C:/outside', 'folder\\outside']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.module.locate(value, self.base)

    def test_ambiguous_method_names_require_exact_identifier(self):
        data = json.loads((self.base / 'skill-index.json').read_text())
        duplicate = dict(data['skills'][0], id='second::blender-example')
        data['skills'].append(duplicate)
        (self.base / 'skill-index.json').write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'exact skill id'):
            self.module.read_skill('blender-example', self.base)
        item, path = self.module.read_skill('example::blender-example', self.base)
        self.assertEqual(item['id'], 'example::blender-example')
        self.assertTrue(path.is_file())

    def test_library_survives_a_relocated_path_with_spaces(self):
        item, path = self.module.read_skill('example::blender-example', self.base)
        self.assertEqual(path, self.base / item['path'])

    def test_portable_blender_alias_resolves(self):
        spec = importlib.util.spec_from_file_location('nile_blender_reference_test', ROOT / 'scripts/reference.py')
        reference = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reference)
        self.assertEqual(reference.resolve('blender'), ROOT / 'references/nile/BLENDER_WORKFLOW.md')

    def test_snapshot_preserves_only_manifested_source_work_and_model_fixtures(self):
        spec = importlib.util.spec_from_file_location('nile_blender_snapshot_test', ROOT / 'scripts/snapshot_nile.py')
        snapshot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(snapshot)
        source = self.base / 'workspace'
        (source / '.agents/skills').mkdir(parents=True)
        (source / 'animator-skills.json').write_text('{"skills": []}')
        library = source / 'blender-integrations'
        pinned = library / 'sources/fixture'
        rows = []
        for name, text in [('work/check.py', 'print("fixture")'), ('models/README.md', 'Source fixture.'),
                           ('smoke/README.md', 'Pinned test instructions.'),
                           ('.env.example', 'TEST_VALUE=placeholder')]:
            path = pinned / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            rows.append({'path': name, 'bytes': path.stat().st_size,
                         'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        (pinned / 'models/unlisted-private.txt').write_text('must not be copied')
        (pinned / '.env').write_text('must not be copied')
        manifest = pinned / 'SNAPSHOT.json'
        manifest.write_text(json.dumps({'files': rows}))
        (library / 'registry.json').write_text(json.dumps({'sources': [{
            'bundled': True, 'path': 'sources/fixture',
            'snapshot_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest()}]}))
        output = self.base / 'portable package'
        (output / 'manifests').mkdir(parents=True)
        snapshot.build(source, output)
        copied = output / 'references/nile/blender-integrations/sources/fixture'
        self.assertEqual((copied / 'work/check.py').read_bytes(), (pinned / 'work/check.py').read_bytes())
        self.assertTrue((copied / 'models/README.md').is_file())
        self.assertTrue((copied / 'smoke/README.md').is_file())
        self.assertTrue((copied / '.env.example.reference').is_file())
        self.assertFalse((copied / 'models/unlisted-private.txt').exists())
        self.assertFalse((copied / '.env').exists())
        (pinned / 'work/check.py').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'source bytes changed'):
            snapshot.build(source, output)

    def test_snapshot_refuses_existing_destination_symlinks_before_writes(self):
        spec = importlib.util.spec_from_file_location('nile_blender_snapshot_link_test', ROOT / 'scripts/snapshot_nile.py')
        snapshot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(snapshot)
        source = self.base / 'workspace'
        (source / '.agents/skills').mkdir(parents=True)
        (source / 'animator-skills.json').write_text('{"skills": []}')
        outside = self.base / 'outside.txt'
        outside.write_text('preserved')
        output = self.base / 'destination'
        output.mkdir()
        (output / 'linked-file').symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'destination contains a symlink'):
            snapshot.build(source, output)
        self.assertEqual(outside.read_text(), 'preserved')
        (output / 'linked-file').unlink()
        (output / 'linked-directory').symlink_to(self.base / 'elsewhere', target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'destination contains a symlink'):
            snapshot.build(source, output)

    def test_unlisted_pinned_source_symlink_cannot_escape_capture(self):
        spec = importlib.util.spec_from_file_location('nile_blender_source_link_test', ROOT / 'scripts/snapshot_nile.py')
        snapshot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(snapshot)
        source = self.base / 'workspace'
        (source / '.agents/skills').mkdir(parents=True)
        (source / 'animator-skills.json').write_text('{"skills": []}')
        library = source / 'blender-integrations'
        pinned = library / 'sources/fixture'
        pinned.mkdir(parents=True)
        manifest = pinned / 'SNAPSHOT.json'
        manifest.write_text('{"files": []}')
        (library / 'registry.json').write_text(json.dumps({'sources': [{
            'bundled': True, 'path': 'sources/fixture',
            'snapshot_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest()}]}))
        outside = self.base / 'private.txt'
        outside.write_text('do not capture')
        (pinned / 'leak.txt').symlink_to(outside)
        output = self.base / 'destination'
        (output / 'manifests').mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'source symlinks are not allowed'):
            snapshot.build(source, output)
        self.assertFalse((output / 'references/nile/blender-integrations/sources/fixture/leak.txt').exists())


if __name__ == '__main__':
    unittest.main()
