#!/usr/bin/env python3
"""Bounded Linux acquisition for an explicitly requested native skill update.

Only the caller's pinned npx argv performs acquisition. Bubblewrap gives the
command a read-only runtime and one 512 MiB writable tmpfs; user homes and /run
are not mounted. POSIX limits bound each process's virtual address space
(16 GiB), CPU (180 s), file size (64 MiB), file descriptors (128), and process
count (64). NODE_OPTIONS additionally caps V8's old heap at 256 MiB. These are
rlimits, not a cgroup aggregate-RSS guarantee. A 300 s outer deadline tears down
the PID namespace, including descendants which create new process sessions.
The host accepts at most 64 MiB of tar framing and 48 MiB/12,000 payload entries.
Missing or unusable isolation fails closed; there is no unsandboxed fallback.
"""
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import threading

DISK_BYTES = 512 * 1024 * 1024
MAX_STREAM_BYTES = 64 * 1024 * 1024
MAX_PAYLOAD_BYTES = 48 * 1024 * 1024
MAX_ENTRIES = 12000
MAX_PATH_BYTES = 4096
MAX_DEPTH = 64
MAX_SECONDS = 300
MAX_LOG_BYTES = 64 * 1024
ADDRESS_BYTES = 16 * 1024 * 1024 * 1024
CPU_SECONDS = 180
PROCESS_COUNT = 64
FILE_BYTES = 64 * 1024 * 1024
OPEN_FILES = 128
SANDBOX_VERIFIER = '/nile-trusted/scripts/verify_compact.py'
TRUSTED_COMPANIONS = ('packed_resources.py', 'theo_catalog.py', 'animated_shorts.py')


class BoundedReader:
    def __init__(self, stream, limit=MAX_STREAM_BYTES):
        self.stream, self.limit, self.count = stream, limit, 0

    def read(self, size=-1):
        remaining = self.limit - self.count
        requested = remaining + 1 if size < 0 else min(size, remaining + 1)
        block = self.stream.read(requested)
        self.count += len(block)
        if self.count > self.limit:
            raise ValueError('Acquisition stream exceeds its byte budget')
        return block


def _relative(name):
    if (not isinstance(name, str) or not name
            or len(name.encode('utf-8', errors='surrogatepass')) > MAX_PATH_BYTES):
        raise ValueError('Unsafe acquisition member path')
    value = PurePosixPath(name)
    if (not value.parts or len(value.parts) > MAX_DEPTH
            or name != value.as_posix() or value.is_absolute()
            or any(part in {'.', '..'} for part in value.parts)
            or '\\' in name or ':' in name or '\x00' in name
            or value.parts[0] == '.git'):
        raise ValueError('Unsafe acquisition member path')
    return value


def _physical(path):
    path = Path(os.path.abspath(path))
    for item in [path, *path.parents]:
        if item.is_symlink():
            raise ValueError('Acquisition paths must not have symlinked ancestors')
    return path


def extract_payload(stream, target):
    """Extract only new regular files/directories; never call extractall."""
    target = _physical(target)
    if target.exists():
        raise ValueError('Acquisition destination already exists')
    target.mkdir(parents=True)
    count, total, seen, created = 0, 0, set(), set()
    bounded = BoundedReader(stream, MAX_STREAM_BYTES)
    try:
        with tarfile.open(fileobj=bounded, mode='r|') as archive:
            for member in archive:
                count += 1
                if count > MAX_ENTRIES:
                    raise ValueError('Acquisition payload exceeds its entry budget')
                relative = _relative(member.name)
                name = relative.as_posix()
                if name in seen:
                    raise ValueError('Duplicate acquisition member')
                seen.add(name)
                if (not (member.isdir() or member.isreg()) or member.sparse is not None
                        or any(key.startswith('GNU.sparse') for key in member.pax_headers)):
                    raise ValueError('Acquisition payload contains a nonregular member')
                if member.size < 0 or (member.isdir() and member.size):
                    raise ValueError('Invalid acquisition member size')
                total += member.size
                if total > MAX_PAYLOAD_BYTES:
                    raise ValueError('Acquisition payload exceeds its expanded-byte budget')
                # Missing directory headers must not multiply host filesystem
                # entries beyond the advertised limit during extraction.
                parents = [PurePosixPath(*relative.parts[:index]).as_posix()
                           for index in range(1, len(relative.parts))]
                additions = set([*parents, name]) - created
                if len(created) + len(additions) > MAX_ENTRIES:
                    raise ValueError('Acquisition payload exceeds its filesystem-entry budget')
                destination = target.joinpath(*relative.parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                if member.isdir():
                    destination.mkdir(exist_ok=True)
                    destination.chmod(0o755)
                    created.update(additions)
                    continue
                with archive.extractfile(member) as source, destination.open('xb') as output:
                    remaining = member.size
                    while remaining:
                        block = source.read(min(1024 * 1024, remaining))
                        if not block:
                            raise ValueError('Truncated acquisition member')
                        output.write(block)
                        remaining -= len(block)
                destination.chmod(0o755 if member.mode & 0o111 else 0o644)
                created.update(additions)
        while bounded.read(1024 * 1024):
            pass
        if not seen:
            raise ValueError('Acquisition payload is empty')
        return target
    except BaseException:
        shutil.rmtree(target)
        raise


def _set_limits():
    import resource
    for name, value in [
        ('RLIMIT_AS', ADDRESS_BYTES), ('RLIMIT_CPU', CPU_SECONDS),
        ('RLIMIT_NPROC', PROCESS_COUNT), ('RLIMIT_FSIZE', FILE_BYTES),
        ('RLIMIT_NOFILE', OPEN_FILES), ('RLIMIT_CORE', 0),
    ]:
        resource.setrlimit(getattr(resource, name), (value, value))


def _acquire(command):
    """Run only inside the freshly mounted namespace, before exporting bytes."""
    _set_limits()
    work = Path('/work/project')
    work.mkdir()
    with Path('/work/acquire.log').open('wb') as log:
        result = subprocess.run(command, cwd=work, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT, check=False)
    if result.returncode:
        raise ValueError(f'npx staging command failed (exit {result.returncode})')
    candidate = work / '.agents/skills/nile-animator'
    spec = importlib.util.spec_from_file_location('nile_trusted_verifier', SANDBOX_VERIFIER)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    report = verifier.verify(candidate)
    if report.get('status') != 'passed':
        raise ValueError('The staged payload failed the current trusted verifier')
    paths, total = [], 0
    for current, directories, files in os.walk(candidate, followlinks=False):
        for name in sorted(directories + files):
            path = Path(current) / name
            info = path.lstat()
            if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
                raise ValueError('The staged payload contains a nonregular entry')
            relative = _relative(path.relative_to(candidate).as_posix())
            total += info.st_size if stat.S_ISREG(info.st_mode) else 0
            paths.append((path, relative, info))
            if len(paths) > MAX_ENTRIES or total > MAX_PAYLOAD_BYTES:
                raise ValueError('The staged payload exceeds its compact budgets')
    if not paths:
        raise ValueError('The staged payload is empty')
    with tarfile.open(fileobj=sys.stdout.buffer, mode='w|', format=tarfile.PAX_FORMAT) as archive:
        for path, relative, info in sorted(paths, key=lambda item: item[1].as_posix()):
            member = tarfile.TarInfo(relative.as_posix())
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ''
            if stat.S_ISDIR(info.st_mode):
                member.type, member.mode = tarfile.DIRTYPE, 0o755
                archive.addfile(member)
                continue
            descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
            with os.fdopen(descriptor, 'rb') as source:
                current = os.fstat(source.fileno())
                if not stat.S_ISREG(current.st_mode) or current.st_size != info.st_size:
                    raise ValueError('A staged file changed before export')
                member.size = info.st_size
                member.mode = 0o755 if info.st_mode & 0o111 else 0o644
                archive.addfile(member, source)


def sandbox_command(command, verifier_path):
    if os.name != 'posix' or not sys.platform.startswith('linux'):
        raise ValueError('Native update acquisition requires Linux bubblewrap and POSIX limits')
    try:
        import resource
        for name in ['RLIMIT_AS', 'RLIMIT_CPU', 'RLIMIT_NPROC', 'RLIMIT_FSIZE', 'RLIMIT_NOFILE']:
            getattr(resource, name)
    except (ImportError, AttributeError):
        raise ValueError('Native update acquisition requires POSIX resource limits') from None
    bubblewrap = shutil.which('bwrap')
    if not bubblewrap:
        raise ValueError('Native update acquisition requires bubblewrap; no unsafe fallback is used')
    if (not isinstance(command, (list, tuple)) or not command
            or any(not isinstance(arg, str) or '\x00' in arg for arg in command)):
        raise ValueError('Acquisition requires an explicit command argv')
    executable = Path(command[0])
    if not executable.is_absolute() or not executable.resolve().is_relative_to('/usr'):
        raise ValueError('Acquisition requires an installed runtime visible under /usr')
    verifier = _physical(verifier_path)
    if not stat.S_ISREG(verifier.lstat().st_mode):
        raise ValueError('The trusted verifier must be a regular file')
    helper = _physical(__file__)
    args = [bubblewrap, '--unshare-all', '--share-net', '--die-with-parent', '--new-session']
    for source in ['/usr', '/bin', '/lib', '/lib64']:
        if Path(source).exists():
            args += ['--ro-bind', source, source]
    for source in ['/etc/resolv.conf', '/etc/hosts', '/etc/nsswitch.conf', '/etc/ssl']:
        if Path(source).exists():
            args += ['--ro-bind', source, source]
    args += ['--ro-bind', str(helper), '/nile-update-fetch.py',
             '--dir', '/nile-trusted', '--dir', '/nile-trusted/scripts',
             '--ro-bind', str(verifier), SANDBOX_VERIFIER]
    for name in TRUSTED_COMPANIONS:
        companion = verifier.parent / name
        try:
            info = companion.lstat()
        except FileNotFoundError:
            continue
        companion = _physical(companion)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError('Trusted verifier companions must be regular physical files')
        args += ['--ro-bind', str(companion), str(Path(SANDBOX_VERIFIER).parent / name)]
    args += ['--size', str(DISK_BYTES), '--tmpfs', '/work',
             '--dir', '/work/home', '--dir', '/work/tmp', '--dir', '/work/npm-cache',
             '--dir', '/work/config', '--symlink', '/work/tmp', '/tmp',
             '--dir', '/var', '--symlink', '/work/tmp', '/var/tmp',
             '--dir', '/home', '--dir', '/root', '--dir', '/run',
             '--dev', '/dev', '--proc', '/proc', '--remount-ro', '/dev',
             '--remount-ro', '/proc', '--remount-ro', '/', '--clearenv']
    environment = {
        'PATH': '/usr/bin:/bin:/usr/local/bin', 'HOME': '/work/home',
        'TMPDIR': '/work/tmp', 'XDG_CACHE_HOME': '/work/npm-cache',
        'XDG_CONFIG_HOME': '/work/config', 'npm_config_cache': '/work/npm-cache',
        'npm_config_registry': 'https://registry.npmjs.org/', 'npm_config_logs_max': '2',
        'DO_NOT_TRACK': '1', 'DISABLE_TELEMETRY': '1', 'CI': '1',
        'NODE_OPTIONS': '--max-old-space-size=256', 'PYTHONNOUSERSITE': '1',
        'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_SYSTEM': '/dev/null',
        'GIT_CONFIG_NOSYSTEM': '1', 'GIT_TERMINAL_PROMPT': '0',
        'GIT_ASKPASS': '/bin/false', 'SSH_ASKPASS': '/bin/false',
        'GIT_ALLOW_PROTOCOL': 'https', 'LC_ALL': 'C.UTF-8',
    }
    for name, value in environment.items():
        args += ['--setenv', name, value]
    args += ['--chdir', '/work', '--', sys.executable, '-I', '-B',
             '/nile-update-fetch.py', '--acquire', json.dumps(list(command))]
    return args


def _kill(process):
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def fetch(work, command, verifier_path):
    """Acquire into bounded namespace; return a new regular-file candidate."""
    work = _physical(work)
    if not work.is_dir():
        raise ValueError('Acquisition work directory does not exist')
    target = _physical(work / '.agents/skills/nile-animator')
    if target.exists():
        raise ValueError('Acquisition destination already exists')
    args = sandbox_command(command, verifier_path)
    process = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True,
                               env={'PATH': os.defpath, 'LC_ALL': 'C.UTF-8'})
    expired, noisy = threading.Event(), threading.Event()
    errors = bytearray()

    def deadline():
        expired.set()
        _kill(process)

    def diagnostics():
        while True:
            block = process.stderr.read(4096)
            if not block:
                break
            remaining = MAX_LOG_BYTES - len(errors)
            errors.extend(block[:remaining])
            if len(block) > remaining:
                noisy.set()
                _kill(process)

    reader = threading.Thread(target=diagnostics, daemon=True)
    timer = threading.Timer(MAX_SECONDS, deadline)
    reader.start()
    timer.start()
    completed = False
    problem = None
    try:
        extract_payload(process.stdout, target)
        process.wait()
        completed = process.returncode == 0 and not expired.is_set() and not noisy.is_set()
        if not completed:
            raise ValueError('Acquisition process did not finish successfully')
        return target
    except (OSError, ValueError, tarfile.TarError) as error:
        problem = error
    finally:
        timer.cancel()
        _kill(process)
        process.wait(timeout=5)
        reader.join(timeout=5)
        process.stdout.close()
        process.stderr.close()
        (work / 'fetch.log').write_bytes(errors)
        if not completed and target.exists():
            shutil.rmtree(target)
    if expired.is_set():
        raise ValueError(f'Acquisition exceeded its {MAX_SECONDS} second deadline') from problem
    if noisy.is_set():
        raise ValueError('Acquisition diagnostics exceeded their byte budget') from problem
    detail = errors.decode('utf-8', errors='replace').strip()[:4096]
    if process.returncode:
        raise ValueError('Bounded acquisition failed; existing install unchanged. ' + detail) from problem
    raise ValueError(f'Acquisition payload rejected: {problem}') from problem


if __name__ == '__main__':
    try:
        if len(sys.argv) != 3 or sys.argv[1] != '--acquire':
            raise ValueError('This helper is called only by the native updater')
        _acquire(json.loads(sys.argv[2]))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(str(error)[:4096], file=sys.stderr)
        sys.exit(2)
