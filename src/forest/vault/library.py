"""The library directory: scanning, loading, atomic saving, conflict detection.

Reading never writes anything.  Saving re-reads the file first and refuses to
overwrite it if it changed on disk since it was loaded (someone edited it in
another editor).  Writes go to a temporary file in the same directory, are
fsynced, then renamed over the original, and the directory is fsynced.

Exceptions carry the file name only, never file contents.
"""

from __future__ import annotations

import errno
import hashlib
import os
import stat
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .frontmatter import Document, DecodeError, FrontmatterError
from .naming import is_valid_stem
from .person import Person

PEOPLE_DIR = "people"
TEMPLATE = "_template.md"
NEW_FILE_MODE = 0o600
TMP_PREFIX = ".forest-"


class LibraryError(Exception):
    pass


class ConflictError(LibraryError):
    """The file on disk is not the version that was loaded."""

    def __init__(self, path: Path, reason: str):
        super().__init__(f"{path.name}: {reason}")
        self.path = path
        self.reason = reason  # "modified" or "deleted"


class ReadOnlyError(LibraryError):
    pass


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fsync_dir(directory: Path) -> None:
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write_temp(directory: Path, data: bytes, mode: int) -> str:
    fd, tmp = tempfile.mkstemp(prefix=TMP_PREFIX, suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(), mode)
            os.fsync(f.fileno())
    except BaseException:
        _unlink_quiet(tmp)
        raise
    return tmp


def _unlink_quiet(path: str) -> None:
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass


def atomic_replace(path: Path, data: bytes, mode: int) -> None:
    """Replace ``path`` with ``data`` atomically (temp file + fsync + rename)."""
    tmp = _write_temp(path.parent, data, mode)
    try:
        os.replace(tmp, path)
    except BaseException:
        _unlink_quiet(tmp)
        raise
    _fsync_dir(path.parent)


def atomic_create(path: Path, data: bytes, mode: int = NEW_FILE_MODE) -> None:
    """Create ``path`` with ``data``; fails with FileExistsError if it exists."""
    tmp = _write_temp(path.parent, data, mode)
    try:
        os.link(tmp, path)  # atomic and never overwrites
    finally:
        _unlink_quiet(tmp)
    _fsync_dir(path.parent)


@dataclass
class ScanResult:
    people: list[Person] = field(default_factory=list)
    errors: list[tuple[Path, str]] = field(default_factory=list)  # (path, kind)


class Library:
    def __init__(self, root: str | os.PathLike):
        self.root = Path(root).expanduser().resolve()
        self.people_dir = self.root / PEOPLE_DIR
        self.template_path = self.root / TEMPLATE

    def is_library(self) -> bool:
        return self.people_dir.is_dir()

    def person_paths(self) -> list[Path]:
        if not self.people_dir.is_dir():
            return []
        out = []
        for p in sorted(self.people_dir.iterdir()):
            if p.name.startswith(".") or p.suffix != ".md":
                continue
            if p.is_file():
                out.append(p)
        return out

    def load(self, path: Path) -> Person:
        data = path.read_bytes()
        doc = Document.from_bytes(data)
        person = Person(path=path, doc=doc, disk_hash=sha256(data))
        if path.is_symlink():
            person.read_only_reason = "symlink"
        elif doc.problem:
            person.read_only_reason = doc.problem
        return person

    def scan(self) -> ScanResult:
        result = ScanResult()
        for path in self.person_paths():
            try:
                result.people.append(self.load(path))
            except DecodeError:
                result.errors.append((path, "not-utf8"))
            except FrontmatterError:
                result.errors.append((path, "frontmatter"))
            except OSError:
                result.errors.append((path, "unreadable"))
        return result

    # ------------------------------------------------------------ saving
    def changed_on_disk(self, person: Person) -> bool:
        try:
            return sha256(person.path.read_bytes()) != person.disk_hash
        except FileNotFoundError:
            return True

    def save(self, person: Person) -> bool:
        """Write the person back.  Returns False if there was nothing to write."""
        if person.read_only_reason:
            raise ReadOnlyError(f"{person.path.name}: {person.read_only_reason}")
        data = person.doc.to_bytes()
        try:
            current = person.path.read_bytes()
            st = person.path.stat()
        except FileNotFoundError:
            raise ConflictError(person.path, "deleted") from None
        if sha256(current) != person.disk_hash:
            raise ConflictError(person.path, "modified")
        if current == data:
            person.dirty = False
            return False
        atomic_replace(person.path, data, stat.S_IMODE(st.st_mode))
        person.disk_hash = sha256(data)
        person.dirty = False
        return True

    def reload(self, person: Person) -> Person:
        return self.load(person.path)

    # ---------------------------------------------------------- creating
    def create_person(self, stem: str, name: str) -> Person:
        """Create ``people/<stem>.md`` from ``_template.md`` with ``name`` filled in."""
        if not is_valid_stem(stem):
            raise ValueError("file name must be lowercase letters, digits and hyphens")
        path = self.people_dir / f"{stem}.md"
        if path.exists():
            raise FileExistsError(errno.EEXIST, "already exists", path.name)
        try:
            template = self.template_path.read_bytes()
        except FileNotFoundError:
            template = b"---\nname:\n---\n"
        doc = Document.from_bytes(template)
        if not doc.has_frontmatter:
            raise LibraryError("template has no frontmatter")
        doc.set("name", name)
        data = doc.to_bytes()
        atomic_create(path, data)
        return Person(path=path, doc=doc, disk_hash=sha256(data))
