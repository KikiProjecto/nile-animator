import gzip
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / 'install.sh'
VERIFY = '''from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
if (root / 'verification-fails').exists():
    sys.exit(7)
(root / 'verified').write_text('checked')
'''
INSTALL = '''import argparse
import json
from pathlib import Path
import sys
p = argparse.ArgumentParser()
p.add_argument('--directory', required=True)
p.add_argument('--target')
p.add_argument('--scope')
p.add_argument('--project')
p.add_argument('--dry-run', action='store_true')
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
if not (root / 'verified').is_file():
    sys.exit(8)
destination = Path(a.directory) / 'nile-animator'
if destination.exists():
    sys.exit(2)
if a.dry_run:
    print(json.dumps(vars(a)))
    sys.exit(0)
destination.mkdir(parents=True)
(destination / 'arguments.json').write_text(json.dumps(vars(a)))
'''


@unittest.skipUnless(shutil.which('sh'), 'POSIX sh is required for this installer')
class RemoteInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='nile remote fixture ')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.destination = self.root / 'skill destination with spaces'
        self.temp_directory = self.root / 'temporary staging'
        self.temp_directory.mkdir()

    def archive(self, extras=(), verify=VERIFY, install=INSTALL):
        target = self.root / 'source archive.tar.gz'
        with tarfile.open(target, 'w:gz') as archive:
            for name, value in [('package/scripts/verify_package.py', verify),
                                ('package/scripts/install.py', install)]:
                payload = value.encode()
                member = tarfile.TarInfo(name)
                member.size = len(payload)
                archive.addfile(member, io.BytesIO(payload))
            for member, payload in extras:
                archive.addfile(member, io.BytesIO(payload) if payload is not None else None)
        return target

    def run_installer(self, archive=None, *arguments, cwd=None):
        environment = os.environ.copy()
        environment['TMPDIR'] = str(self.temp_directory)
        environment['NILE_ANIMATOR_REF'] = 'main'
        command = [shutil.which('sh'), str(INSTALLER)]
        if archive is not None:
            command.extend(['--archive', str(archive)])
        command.extend(arguments)
        result = subprocess.run(command, text=True, capture_output=True, env=environment,
                                cwd=cwd, timeout=30)
        self.assertEqual(list(self.temp_directory.iterdir()), [], 'Installer left its staging directory')
        return result

    def test_local_archive_forwards_options_and_supports_spaces(self):
        result = self.run_installer(self.archive(), '--ref', 'test/fixture',
                                    '--directory', str(self.destination), '--target', 'codex',
                                    '--scope', 'project', '--project', str(self.root / 'project with spaces'))
        self.assertEqual(result.returncode, 0, result.stderr)
        arguments = json.loads((self.destination / 'nile-animator/arguments.json').read_text())
        self.assertEqual(arguments['directory'], str(self.destination))
        self.assertEqual(arguments['target'], 'codex')
        self.assertEqual(arguments['scope'], 'project')
        self.assertEqual(arguments['project'], str(self.root / 'project with spaces'))

    def test_relative_directory_uses_caller_directory(self):
        skill = b'# Fixture skill\n'
        member = tarfile.TarInfo('package/SKILL.md')
        member.size = len(skill)
        archive = self.archive([(member, skill)], install=(ROOT / 'scripts/install.py').read_text())
        result = self.run_installer(archive, '--directory', './relative skills', cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        destination = self.root / 'relative skills/nile-animator'
        self.assertEqual((destination / 'SKILL.md').read_bytes(), skill)
        self.assertTrue((destination / 'scripts/install.py').is_file())

    def test_relative_project_uses_caller_directory(self):
        caller = self.root / 'caller with spaces'
        caller.mkdir()
        skill = b'# Fixture skill\n'
        member = tarfile.TarInfo('package/SKILL.md')
        member.size = len(skill)
        archive = self.archive([(member, skill)], install=(ROOT / 'scripts/install.py').read_text())
        result = self.run_installer(archive, '--target', 'codex', '--scope', 'project',
                                    '--project', '../relative project', cwd=caller)
        self.assertEqual(result.returncode, 0, result.stderr)
        destination = self.root / 'relative project/.codex/skills/nile-animator'
        self.assertEqual((destination / 'SKILL.md').read_bytes(), skill)
        self.assertTrue((destination / 'scripts/install.py').is_file())

    def test_verification_failure_prevents_installation(self):
        member = tarfile.TarInfo('package/verification-fails')
        result = self.run_installer(self.archive([(member, b'')]), '--directory', str(self.destination))
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertFalse(self.destination.exists())

    def test_existing_destination_is_preserved(self):
        destination = self.destination / 'nile-animator'
        destination.mkdir(parents=True)
        (destination / 'existing').write_text('preserve me')
        result = self.run_installer(self.archive(), '--directory', str(self.destination))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual((destination / 'existing').read_text(), 'preserve me')
        self.assertEqual([p.name for p in destination.iterdir()], ['existing'])

    def test_dry_run_does_not_create_destination(self):
        result = self.run_installer(self.archive(), '--directory', str(self.destination), '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"dry_run": true', result.stdout)
        self.assertFalse(self.destination.exists())

    def test_help_does_not_need_archive_or_network(self):
        result = self.run_installer(None, '--archive', str(self.root / 'missing.tar.gz'), '--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Usage: sh install.sh', result.stdout)

    def test_unsafe_paths_are_rejected(self):
        for name in ['package/../../escape', '/package/absolute', 'package/../escape',
                     'package/C:/escape', 'C:/package/escape', 'package/dir\\escape']:
            with self.subTest(name=name):
                member = tarfile.TarInfo(name)
                result = self.run_installer(self.archive([(member, b'')]),
                                            '--directory', str(self.destination))
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn('Unsafe source archive path', result.stderr)
                self.assertFalse(self.destination.exists())
        self.assertFalse((self.root / 'escape').exists())

    def test_links_and_special_files_are_rejected(self):
        for kind in [tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE]:
            with self.subTest(kind=kind):
                member = tarfile.TarInfo('package/link')
                member.type = kind
                member.linkname = '/tmp/unused'
                result = self.run_installer(self.archive([(member, None)]),
                                            '--directory', str(self.destination))
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn('links or special files', result.stderr)
                self.assertFalse(self.destination.exists())

    def test_multiple_roots_are_rejected(self):
        member = tarfile.TarInfo('other/source.py')
        result = self.run_installer(self.archive([(member, b'')]), '--directory', str(self.destination))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('exactly one root', result.stderr)

    def test_declared_expanded_size_limit_is_enforced(self):
        archive = self.root / 'oversized declaration.tar.gz'
        member = tarfile.TarInfo('package/oversized')
        member.size = 2 * 1024 * 1024 * 1024 + 1
        with gzip.open(archive, 'wb') as output:
            output.write(member.tobuf())
            output.write(b'\0' * 1024)
        result = self.run_installer(archive, '--directory', str(self.destination))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('Expanded source archive exceeds its size limit', result.stderr)
        self.assertFalse(self.destination.exists())

    def test_missing_helper_is_rejected(self):
        archive = self.root / 'missing helper.tar.gz'
        with tarfile.open(archive, 'w:gz') as output:
            member = tarfile.TarInfo('package/README.md')
            output.addfile(member, io.BytesIO(b''))
        result = self.run_installer(archive, '--directory', str(self.destination))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('missing Nile Animator installation helpers', result.stderr)


if __name__ == '__main__':
    unittest.main()
