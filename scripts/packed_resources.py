"""Deterministic lossless byte resources with bounded, inert streaming reads."""
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile


MAX_PACK_BYTES = 16 * 1024 * 1024
MAX_LOGICAL_BYTES = 96 * 1024 * 1024
MAX_MEMBER_BYTES = 8 * 1024 * 1024
MAX_FILES = 12000
MAX_INDEX_BYTES = 4 * 1024 * 1024
CHUNK = 1024 * 1024
MEMORY_LIMIT = 64 * 1024 * 1024
FORMAT = 'nile-packed-bytes-xz-v1'
DIRECTORY_HANDLES_SUPPORTED = (os.name == 'posix' and hasattr(os, 'O_NOFOLLOW')
                               and hasattr(os, 'O_DIRECTORY') and os.open in os.supports_dir_fd
                               and os.stat in os.supports_dir_fd and os.stat in os.supports_follow_symlinks)


def relative(name):
    if (not isinstance(name, str) or not name or '\\' in name or ':' in name
            or any(ord(c) < 32 or ord(c) == 127 for c in name)):
        raise ValueError('Unsafe packed resource path')
    path = PurePosixPath(name)
    if path.is_absolute() or name != '/'.join(path.parts) or any(p in ('.', '..') for p in path.parts):
        raise ValueError('Unsafe packed resource path: ' + name)
    return name


def names_checked(names):
    result, seen = [], set()
    for name in names:
        relative(name)
        folded = name.casefold()
        if len(result) >= MAX_FILES or folded in seen:
            raise ValueError('Duplicate/casefold path or packed file count exceeds bounds')
        result.append(name)
        seen.add(folded)
    if not result:
        raise ValueError('Packed library requires at least one resource')
    for name in result:
        parts = name.casefold().split('/')
        if any('/'.join(parts[:i]) in seen for i in range(1, len(parts))):
            raise ValueError('Packed file/parent path conflict')
    return sorted(result)


def regular(root, name):
    relative(name)
    if not DIRECTORY_HANDLES_SUPPORTED:
        raise ValueError('Safe packed reads require no-follow directory handles')
    root = Path(os.path.abspath(root))
    parts = PurePosixPath(name).parts
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent, handle = None, None
    try:
        parent = os.open('/', directory_flags)
        for part in (*root.parts[1:], *parts[:-1]):
            before = os.stat(part, dir_fd=parent, follow_symlinks=False)
            if not stat.S_ISDIR(before.st_mode):
                raise ValueError('Linked or non-directory packed parent: ' + name)
            child = os.open(part, directory_flags, dir_fd=parent)
            after = os.fstat(child)
            if (not stat.S_ISDIR(after.st_mode)
                    or (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino)):
                os.close(child)
                raise ValueError('Packed parent changed while opening: ' + name)
            os.close(parent)
            parent = child
        before = os.stat(parts[-1], dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('Packed resources require regular files: ' + name)
        flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, 'O_NONBLOCK', 0)
        handle = os.open(parts[-1], flags, dir_fd=parent)
        after = os.fstat(handle)
        attributes = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
        if (not stat.S_ISREG(after.st_mode)
                or any(getattr(before, key) != getattr(after, key) for key in attributes)):
            raise ValueError('Packed resource changed while opening: ' + name)
        result = os.fdopen(handle, 'rb')
        handle = None
        return result
    except OSError as error:
        raise ValueError('Packed resource cannot be safely opened: ' + name) from error
    finally:
        if parent is not None:
            os.close(parent)
        if handle is not None:
            os.close(handle)


def bounded_file(root, name, limit):
    with regular(root, name) as source:
        size = os.fstat(source.fileno()).st_size
        if size > limit:
            raise ValueError('Packed resource exceeds file bounds: ' + name)
        data = source.read(limit + 1)
        if len(data) != size or len(data) > limit:
            raise ValueError('Packed resource changed or exceeds file bounds: ' + name)
        return data


def integer(value, maximum, label):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError('Invalid packed ' + label)
    return value


def checksum(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Invalid packed SHA-256')
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate packed JSON key')
        result[key] = value
    return result


class PackedLibrary:
    def __init__(self, root, index_relative):
        self.root = Path(root)
        self.index_relative = relative(index_relative)
        try:
            data = json.loads(bounded_file(root, index_relative, MAX_INDEX_BYTES), object_pairs_hook=unique_object)
        except (UnicodeError, json.JSONDecodeError) as error:
            raise ValueError('Invalid packed index JSON') from error
        if (not isinstance(data, dict) or type(data.get('schema_version')) is not int
                or data.get('schema_version') != 1 or data.get('format') != FORMAT):
            raise ValueError('Unsupported packed index format')
        pack = data.get('pack')
        if not isinstance(pack, dict):
            raise ValueError('Invalid packed file metadata')
        self.pack_path = relative(pack.get('path'))
        if self.pack_path == self.index_relative:
            raise ValueError('Packed data and index paths collide')
        self.pack_bytes = integer(pack.get('bytes'), MAX_PACK_BYTES, 'file size')
        self.pack_sha256 = checksum(pack.get('sha256'))
        self.logical_bytes = integer(data.get('logical_bytes'), MAX_LOGICAL_BYTES, 'logical size')
        count = integer(data.get('file_count'), MAX_FILES, 'file count')
        rows = data.get('files')
        if not isinstance(rows, list) or not count or len(rows) != count or any(not isinstance(row, dict) for row in rows):
            raise ValueError('Invalid packed inventory')
        names = names_checked(row.get('path') for row in rows)
        if names != [row['path'] for row in rows]:
            raise ValueError('Packed inventory must use canonical sorted paths')
        offset = 0
        self.files = {}
        for row in rows:
            name = row['path']
            if name in {self.pack_path, self.index_relative}:
                raise ValueError('Packed inventory collides with its storage')
            if integer(row.get('offset'), MAX_LOGICAL_BYTES, 'offset') != offset:
                raise ValueError('Packed offsets must be contiguous')
            size = integer(row.get('bytes'), MAX_MEMBER_BYTES, 'member size')
            checksum(row.get('sha256'))
            self.files[name] = dict(row)
            offset += size
            if offset > MAX_LOGICAL_BYTES:
                raise ValueError('Packed logical size exceeds bounds')
        if offset != self.logical_bytes:
            raise ValueError('Packed logical total mismatch')
        with regular(root, self.pack_path) as source:
            if os.fstat(source.fileno()).st_size != self.pack_bytes:
                raise ValueError('Packed file size mismatch')

    def _chunks(self):
        decompressor = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=MEMORY_LIMIT)
        packed_hash, packed_size, logical_size = hashlib.sha256(), 0, 0
        try:
            with regular(self.root, self.pack_path) as source:
                if os.fstat(source.fileno()).st_size != self.pack_bytes:
                    raise ValueError('Packed file size mismatch')
                while True:
                    block = source.read(min(CHUNK, MAX_PACK_BYTES - packed_size + 1))
                    if not block:
                        break
                    packed_size += len(block)
                    packed_hash.update(block)
                    if packed_size > self.pack_bytes or packed_size > MAX_PACK_BYTES:
                        raise ValueError('Packed stream exceeds physical bounds')
                    if decompressor.eof:
                        raise ValueError('Packed stream contains trailing bytes')
                    while True:
                        body = decompressor.decompress(block, max_length=CHUNK)
                        block = b''
                        logical_size += len(body)
                        if logical_size > self.logical_bytes or logical_size > MAX_LOGICAL_BYTES:
                            raise ValueError('Packed stream exceeds logical bounds')
                        if body:
                            yield body
                        if decompressor.eof:
                            if decompressor.unused_data:
                                raise ValueError('Packed stream contains trailing or concatenated data')
                            break
                        if decompressor.needs_input:
                            break
            if not decompressor.eof:
                raise ValueError('Truncated packed stream')
            if logical_size != self.logical_bytes or packed_size != self.pack_bytes:
                raise ValueError('Packed stream size mismatch')
            if packed_hash.hexdigest() != self.pack_sha256:
                raise ValueError('Packed stream hash mismatch')
        except lzma.LZMAError as error:
            raise ValueError('Invalid or over-budget packed XZ stream') from error

    def _scan(self, selected=()):
        rows = list(self.files.values())
        index, used, digest = 0, 0, hashlib.sha256()
        selected_data = {name: bytearray() for name in selected}

        def finish():
            nonlocal index, used, digest
            if digest.hexdigest() != rows[index]['sha256']:
                raise ValueError('Packed member hash mismatch: ' + rows[index]['path'])
            index += 1
            used, digest = 0, hashlib.sha256()

        for body in self._chunks():
            position = 0
            while position < len(body):
                while index < len(rows) and used == rows[index]['bytes']:
                    finish()
                if index == len(rows):
                    raise ValueError('Packed data exceeds inventory')
                row = rows[index]
                amount = min(len(body) - position, row['bytes'] - used)
                piece = body[position:position + amount]
                digest.update(piece)
                if row['path'] in selected_data:
                    selected_data[row['path']].extend(piece)
                used += amount
                position += amount
        while index < len(rows) and used == rows[index]['bytes']:
            finish()
        if index != len(rows):
            raise ValueError('Packed inventory incomplete')
        return {name: bytes(body) for name, body in selected_data.items()}

    def read_bytes(self, name):
        return self.read_many([name])[name]

    def read_many(self, names):
        selected, seen = [], set()
        for name in names:
            relative(name)
            if name not in self.files or name in seen:
                raise ValueError('Unknown or duplicate packed reference: ' + name)
            selected.append(name)
            seen.add(name)
        return self._scan(selected)

    def verify(self):
        self._scan()
        return {'status': 'passed', 'file_count': len(self.files),
                'logical_bytes': self.logical_bytes, 'pack_bytes': self.pack_bytes}


def output_path(root, name):
    relative(name)
    path = Path(os.path.abspath(root)) / name
    missing = []
    parent = path.parent
    while not parent.exists() and not parent.is_symlink():
        missing.append(parent)
        parent = parent.parent
    for current in [*reversed(parent.parents), parent]:
        if current.is_symlink() or not current.is_dir():
            raise ValueError('Unsafe packed output parent')
    for current in reversed(missing):
        current.mkdir()
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError('Unsafe packed output file')
    return path


def build_pack(root, names, pack_path, index_path):
    names = names_checked(names)
    relative(pack_path)
    relative(index_path)
    if pack_path == index_path or pack_path in names or index_path in names:
        raise ValueError('Packed output paths collide with inputs')
    packed = output_path(root, pack_path)
    indexed = output_path(root, index_path)
    handle, temporary = tempfile.mkstemp(prefix='.nile-packed-', dir=packed.parent)
    temporary = Path(temporary)
    index_temporary = None
    try:
        compressor = lzma.LZMACompressor(format=lzma.FORMAT_XZ, preset=8)
        rows, offset, physical, packed_hash = [], 0, 0, hashlib.sha256()
        with os.fdopen(handle, 'wb') as destination:
            def write(body):
                nonlocal physical
                physical += len(body)
                if physical > MAX_PACK_BYTES:
                    raise ValueError('Packed output exceeds physical bounds')
                packed_hash.update(body)
                destination.write(body)

            for name in names:
                with regular(root, name) as source:
                    before = os.fstat(source.fileno())
                    size = integer(before.st_size, MAX_MEMBER_BYTES, 'source member size')
                    if offset + size > MAX_LOGICAL_BYTES:
                        raise ValueError('Packed source logical size exceeds bounds')
                    digest, consumed = hashlib.sha256(), 0
                    while True:
                        body = source.read(min(CHUNK, size - consumed + 1))
                        if not body:
                            break
                        consumed += len(body)
                        if consumed > size:
                            raise ValueError('Packed source changed during read: ' + name)
                        digest.update(body)
                        write(compressor.compress(body))
                    after = os.fstat(source.fileno())
                    if (consumed != size or (before.st_size, before.st_mtime_ns, before.st_ctime_ns)
                            != (after.st_size, after.st_mtime_ns, after.st_ctime_ns)):
                        raise ValueError('Packed source changed during read: ' + name)
                    rows.append({'path': name, 'offset': offset, 'bytes': size, 'sha256': digest.hexdigest()})
                    offset += size
            write(compressor.flush())
        data = {'schema_version': 1, 'format': FORMAT,
                'pack': {'path': pack_path, 'bytes': physical, 'sha256': packed_hash.hexdigest()},
                'file_count': len(rows), 'logical_bytes': offset, 'files': rows}
        encoded = (json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + '\n').encode()
        if len(encoded) > MAX_INDEX_BYTES:
            raise ValueError('Packed index exceeds bounds')
        index_handle, index_name = tempfile.mkstemp(prefix='.nile-packed-', dir=indexed.parent)
        index_temporary = Path(index_name)
        with os.fdopen(index_handle, 'wb') as destination:
            destination.write(encoded)
        temporary.chmod(0o644)
        index_temporary.chmod(0o644)
        os.replace(temporary, packed)
        os.replace(index_temporary, indexed)
        return data
    finally:
        temporary.unlink(missing_ok=True)
        if index_temporary is not None:
            index_temporary.unlink(missing_ok=True)
