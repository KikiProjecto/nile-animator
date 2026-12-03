import hashlib
import importlib.util
import json
import math
from pathlib import Path
import tempfile
import unittest
import sys

sys.dont_write_bytecode = True


ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location('nile_test_' + name, ROOT / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.module = load('install')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        (self.source / 'SKILL.md').write_text('fixture')
        self.module.ROOT = self.source

    def test_dry_run_does_not_write(self):
        destination = self.root / 'target/nile-animator'
        result = self.module.install(destination, dry_run=True)
        self.assertEqual(result['status'], 'dry-run')
        self.assertFalse(destination.parent.exists())

    def test_existing_destination_is_preserved(self):
        destination = self.root / 'installed'
        destination.mkdir()
        original = destination / 'keep.txt'
        original.write_text('keep')
        with self.assertRaises(ValueError):
            self.module.install(destination)
        self.assertEqual(original.read_text(), 'keep')

    def test_nested_destination_is_refused(self):
        with self.assertRaises(ValueError):
            self.module.install(self.source / 'nested')

    def test_install_copies_complete_fixture(self):
        nested = self.source / 'references'
        nested.mkdir()
        (nested / 'guide.md').write_text('retained guide')
        destination = self.root / 'installed'
        self.assertEqual(self.module.install(destination)['status'], 'installed')
        self.assertEqual((destination / 'references/guide.md').read_text(), 'retained guide')

    def test_project_scope_requires_explicit_project(self):
        with self.assertRaises(ValueError):
            self.module.destination('generic', 'project', None)


class CaptionTests(unittest.TestCase):
    def setUp(self):
        self.module = load('captions')

    def test_measured_events_generate_valid_srt(self):
        words = [{'text': 'Hello', 'start': 0.2, 'end': 0.5},
                 {'text': 'world.', 'start': 0.55, 'end': 1.1}]
        self.assertEqual(self.module.validate(words, 1.2), words)
        result = self.module.srt(words)
        self.assertIn('00:00:00,200 --> 00:00:01,100', result)
        self.assertIn('Hello world.', result)

    def test_invalid_events_are_rejected(self):
        samples = [[], [{'text': '', 'start': 0, 'end': 1}],
                   [{'text': 'a', 'start': float('nan'), 'end': 1}],
                   [{'text': 'a', 'start': 0, 'end': float('inf')}],
                   [{'text': 'a', 'start': -0.1, 'end': 1}],
                   [{'text': 'a', 'start': 0, 'end': 2}],
                   [{'text': 'a', 'start': 1, 'end': 1}],
                   [{'text': 'a', 'start': True, 'end': 1}],
                   [{'text': 'a', 'start': 0.5, 'end': 1},
                    {'text': 'b', 'start': 0.1, 'end': 0.2}]]
        for words in samples:
            with self.subTest(words=words), self.assertRaises(ValueError):
                self.module.validate(words, 1.2)

    def test_srt_rejects_unrepresentable_interval(self):
        with self.assertRaises(ValueError):
            self.module.srt([{'text': 'a', 'start': 0.00001, 'end': 0.00002}])


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.module = load('new_project')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def test_fresh_project_preserves_brief_duration(self):
        project = self.module.create(self.base / 'film', 'threejs', duration=60)
        data = json.loads((project / 'project.json').read_text())
        self.assertEqual(data['duration'], 60)
        self.assertTrue((project / 'shot-ledger.csv').is_file())
        self.assertTrue((project / 'world.js').is_file())

    def test_existing_project_is_preserved(self):
        project = self.base / 'film'
        project.mkdir()
        (project / 'keep.txt').write_text('keep')
        with self.assertRaises(ValueError):
            self.module.create(project, 'threejs')
        self.assertEqual((project / 'keep.txt').read_text(), 'keep')

    def test_nonfinite_duration_is_rejected(self):
        for number in [float('nan'), float('inf'), -float('inf'), 0, -1]:
            with self.subTest(duration=number), self.assertRaises(ValueError):
                self.module.create(self.base / ('film-' + str(number)), 'threejs', duration=number)

    def test_fractional_frame_duration_is_refused_before_writing(self):
        project = self.base / 'fractional'
        with self.assertRaises(ValueError):
            self.module.create(project, 'threejs', duration=1.01, fps=30)
        self.assertFalse(project.exists())


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.module = load('reference')

    def test_named_skill_resolves_inside_package(self):
        path = self.module.resolve('skill:motion-animation-style')
        self.assertTrue(path.is_file())
        self.assertTrue(path.is_relative_to(ROOT))

    def test_snapshot_origin_relocates_to_current_package(self):
        mapping = json.loads((ROOT / 'manifests/origin-map.json').read_text())
        original, relative = next(iter(mapping.items()))
        self.assertEqual(self.module.resolve(original), (ROOT / relative).resolve())
        self.assertEqual(self.module.relocated(original), str(ROOT / relative))

    def test_relocated_markdown_links_support_install_paths_with_spaces(self):
        self.assertEqual(
            self.module.markdown_links_with_spaces('[Guide](/tmp/nile skill/docs/guide.md)'),
            '[Guide](</tmp/nile skill/docs/guide.md>)')
        self.assertEqual(
            self.module.markdown_links_with_spaces('[Guide](/tmp/nile/docs/guide.md)'),
            '[Guide](/tmp/nile/docs/guide.md)')

    def test_outside_reference_is_refused(self):
        with self.assertRaises(ValueError):
            self.module.resolve('../../outside-secret.txt')


class SnapshotTests(unittest.TestCase):
    def test_rights_exclusion_preserves_code_and_omission_hash(self):
        module = load('snapshot_nile')
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'source'
            output = Path(directory) / 'package'
            (source / '.agents/skills').mkdir(parents=True)
            (output / 'manifests').mkdir(parents=True)
            (source / 'animator-skills.json').write_text('{"skills": []}')
            library = source / 'creative-effects/sources/example'
            library.mkdir(parents=True)
            (library / 'code.js').write_text('export const value = 1;')
            fixture = library / 'logical || operator'
            fixture.mkdir()
            (fixture / 'metadata.json').write_text('{}')
            restricted = library / 'reserved.woff2'
            restricted.write_bytes(b'reserved font fixture')
            (source / 'creative-effects/registry.json').write_text(json.dumps({
                'portable_asset_exclusions': [{'source': 'sources/example/reserved.woff2',
                                               'reason': 'reserved fixture font'}]}))
            module.build(source, output, include_study_media=True)
            copied = output / 'references/nile/creative-effects/sources/example'
            self.assertTrue((copied / 'code.js').is_file())
            self.assertTrue((copied / 'logical %7C%7C operator/metadata.json').is_file())
            mapping = json.loads((output / 'manifests/origin-map.json').read_text())
            self.assertEqual(mapping[str(fixture.resolve())], (copied / 'logical %7C%7C operator').relative_to(output).as_posix())
            self.assertFalse((copied / 'reserved.woff2').exists())
            omissions = json.loads((output / 'manifests/external-files.json').read_text())['excluded']
            item = next(row for row in omissions if row['source'] == str(restricted.resolve()))
            self.assertEqual(item['sha256'], hashlib.sha256(restricted.read_bytes()).hexdigest())
            self.assertIn('asset rights exclusion', item['reason'])
            (copied / 'reserved.woff2').write_bytes(restricted.read_bytes())
            with self.assertRaisesRegex(ValueError, 'Excluded destination already exists'):
                module.build(source, output)


class PackageVerifierTests(unittest.TestCase):
    def setUp(self):
        self.module = load('verify_package')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'manifests').mkdir()
        (self.root / 'docs').mkdir()
        (self.root / 'SKILL.md').write_text('---\nname: nile-animator\ndescription: A valid test fixture.\n---\n')
        (self.root / 'README.md').write_text('[Guide](docs/guide.md)\n')
        (self.root / 'docs/guide.md').write_text('Fixture guide\n')
        skill = self.root / 'references/nile/.agents/skills/example/SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_text('Example source\n')
        digest = hashlib.sha256(skill.read_bytes()).hexdigest()
        entry = {'path': skill.relative_to(self.root).as_posix(), 'sha256': digest, 'bytes': skill.stat().st_size}
        (self.root / 'manifests/source-files.json').write_text(json.dumps({'files': [entry]}))
        (self.root / 'manifests/skills.json').write_text(json.dumps({'named_entries': 1, 'skills': [{**entry, 'slug': 'example'}]}))
        self.skill = skill

    def test_valid_fixture_passes(self):
        self.assertEqual(self.module.verify(self.root)['status'], 'passed')

    def test_repository_metadata_does_not_enter_or_invalidate_payload(self):
        metadata = self.root / '.git/config'
        metadata.parent.mkdir()
        metadata.write_text('Repository metadata fixture')
        sealer = load('seal_package')
        sealer.ROOT = self.root
        sealer.main()
        manifest = json.loads((self.root / 'manifests/package-files.json').read_text())
        self.assertFalse(any(item['path'].startswith('.git/') for item in manifest['files']))
        metadata.write_text('Changed repository metadata fixture')
        self.assertEqual(self.module.verify(self.root)['status'], 'passed')

    def test_changed_source_is_detected(self):
        self.skill.write_text('Modified source\n')
        report = self.module.verify(self.root)
        self.assertEqual(report['status'], 'failed')
        self.assertTrue(any('mismatch' in error for error in report['errors']))

    def test_escape_manifest_path_is_rejected(self):
        with self.assertRaises(ValueError):
            self.module.contained(self.root, '../escape')

    def test_forbidden_state_and_native_binary_are_detected(self):
        (self.root / 'service.json').write_text('{}')
        (self.root / 'native').write_bytes(b'\x7fELFfixture')
        report = self.module.verify(self.root)
        self.assertEqual(report['status'], 'failed')
        self.assertTrue(any('state' in error for error in report['errors']))
        self.assertTrue(any('Native executable' in error for error in report['errors']))

    def test_broken_authored_link_is_detected(self):
        (self.root / 'README.md').write_text('[Missing](docs/missing.md)\n')
        report = self.module.verify(self.root)
        self.assertEqual(report['status'], 'failed')
        self.assertTrue(any('Broken' in error for error in report['errors']))

    def test_excluded_asset_is_rejected_even_when_other_manifests_pass(self):
        asset = self.root / 'reserved.woff2'
        asset.write_bytes(b'reserved fixture font')
        (self.root / 'manifests/external-files.json').write_text(json.dumps({
            'excluded': [{'destination': 'reserved.woff2', 'reason': 'reserved fixture font'}]}))
        report = self.module.verify(self.root)
        self.assertEqual(report['status'], 'failed')
        self.assertTrue(any('Excluded payload remains' in error for error in report['errors']))


if __name__ == '__main__':
    unittest.main()
