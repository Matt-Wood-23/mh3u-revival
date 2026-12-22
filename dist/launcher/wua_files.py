"""Read files inside a .wua: Cemu's one-file game dump, a ZArchive (https://github.com/Exzap/ZArchive).

Its data is 64 KiB blocks, each zstd-compressed or stored as it is, then an index: where the
blocks are, the names, and the file tree (one folder per title, e.g. "0005000010118300_v0").
Everything is big-endian. Decompressing needs the zstandard package, which the launcher exe
carries; without it only the index can be read (`zstandard` is None).
"""
import fnmatch
from pathlib import Path

try:
    import zstandard
except ImportError:
    zstandard = None

BLOCK = 64 * 1024
MAGIC, FOOTER = 0x169F52D6, 144
RECORD, PER_RECORD = 40, 16                 # a record: offset (8), 16 block sizes - 1 (2 each)
MAX_INDEX = 64 << 20                        # no real index comes near this


def _be(b, at, n):
    return int.from_bytes(b[at:at + n], "big")


class Wua:
    """An archive's index. Raises OSError if `path` can't be read or isn't a .wua. The file is
    opened only while reading, so the player can move or delete it."""

    def __init__(self, path):
        self.path = Path(path)
        with open(self.path, "rb") as f:
            size = f.seek(0, 2)
            f.seek(max(0, size - FOOTER))
            foot = f.read(FOOTER)
            if len(foot) < FOOTER or _be(foot, FOOTER - 4, 4) != MAGIC:
                raise OSError(f"{self.path}: not a .wua file")
            sections = [(_be(foot, i * 16, 8), _be(foot, i * 16 + 8, 8)) for i in range(4)]
            if any(o + n > size for o, n in sections) or any(n > MAX_INDEX for _, n in sections[1:]):
                raise OSError(f"{self.path}: damaged .wua file")

            def section(i):
                f.seek(sections[i][0])
                return f.read(sections[i][1])
            self._data = sections[0][0]
            self._records, self._names, self._tree = section(1), section(2), section(3)
        self._cache = (-1, b"")
        if len(self._tree) < 16 or self.is_file(0):
            raise OSError(f"{self.path}: damaged .wua file")

    def is_file(self, node):
        return bool(self._tree[node * 16] & 0x80)

    def name(self, node):
        off = _be(self._tree, node * 16, 4) & 0x7FFFFFFF
        if off >= len(self._names):         # the root has none
            return ""
        n, at = self._names[off] & 0x7F, off + 1
        if self._names[off] & 0x80 and at < len(self._names):
            n |= self._names[at] << 7
            at += 1
        return self._names[at:at + n].decode("cp1252", "replace")

    def children(self, node):
        first, count = _be(self._tree, node * 16 + 4, 4), _be(self._tree, node * 16 + 8, 4)
        if self.is_file(node) or (first + count) * 16 > len(self._tree):
            return range(0)
        return range(first, first + count)

    def child(self, node, name):
        """The node called `name` (any case) in folder `node`, or None."""
        name = name.lower()
        return next((c for c in self.children(node) if self.name(c).lower() == name), None)

    def read(self, node):
        e = node * 16
        at = _be(self._tree, e + 4, 4) | _be(self._tree, e + 14, 2) << 32
        left = _be(self._tree, e + 8, 4) | _be(self._tree, e + 12, 2) << 32
        if at + left > len(self._records) // RECORD * PER_RECORD * BLOCK:
            raise OSError(f"{self.path}: damaged .wua file")
        out = []
        while left:
            part = self._block(at // BLOCK)[at % BLOCK:][:left]
            if not part:
                raise OSError(f"{self.path}: damaged .wua file")
            out.append(part)
            at += len(part)
            left -= len(part)
        return b"".join(out)

    def _block(self, index):
        if self._cache[0] == index:         # small files share a block
            return self._cache[1]
        r, slot = index // PER_RECORD * RECORD, index % PER_RECORD
        sizes = [_be(self._records, r + 8 + 2 * i, 2) + 1 for i in range(slot + 1)]
        with open(self.path, "rb") as f:
            f.seek(self._data + _be(self._records, r, 8) + sum(sizes[:slot]))
            data = f.read(sizes[slot])
        if sizes[slot] != BLOCK:            # a full-size block is stored as it is
            if zstandard is None:
                raise OSError("the zstandard package is missing")
            try:
                if zstandard.frame_content_size(data) > BLOCK:
                    raise OSError(f"{self.path}: damaged .wua file")
                data = zstandard.ZstdDecompressor().decompress(data, max_output_size=BLOCK)
            except zstandard.ZstdError as err:
                raise OSError(f"{self.path}: damaged .wua file ({err})") from err
        self._cache = (index, data)
        return data


class WuaPath:
    """A file or folder in a .wua, with the parts of pathlib.Path the launcher uses on a game's
    quest folder. One that isn't there raises FileNotFoundError when read, like a Path."""

    def __init__(self, wua, node=0, parts=()):
        self._wua, self._node, self._parts = wua, node, parts

    def __truediv__(self, rel):
        node, names = self._node, tuple(p for p in str(rel).replace("\\", "/").split("/") if p)
        for n in names:
            node = None if node is None else self._wua.child(node, n)
        return WuaPath(self._wua, node, self._parts + names)

    def __str__(self):
        return str(self._wua.path.joinpath(*self._parts))

    def __lt__(self, other):                # sorted() on a folder's entries
        return self._parts < other._parts

    @property
    def name(self):
        return self._parts[-1] if self._parts else self._wua.path.name

    def is_dir(self):
        return self._node is not None and not self._wua.is_file(self._node)

    def is_file(self):
        return self._node is not None and self._wua.is_file(self._node)

    def iterdir(self):
        for c in self._wua.children(self._node) if self.is_dir() else ():
            yield WuaPath(self._wua, c, self._parts + (self._wua.name(c),))

    def glob(self, pattern):
        """The entries of this folder (not deeper) whose names match."""
        return (p for p in self.iterdir() if fnmatch.fnmatchcase(p.name.lower(), pattern.lower()))

    def read_bytes(self):
        if not self.is_file():
            raise FileNotFoundError(str(self))
        return self._wua.read(self._node)
