"""The AppImage bundle (packaging/): where its parts are, if this is one.

A bundle is the repository layout plus ``BUNDLE.json``, ``python/``,
``llama/``, ``libexec/bwrap`` and ``fonts/`` (see packaging/assemble.py).
It runs from the AppImage, mounted read-only (or unpacked into a temporary
folder) at $APPDIR.  Run from a git checkout, ``active()`` is False and
everything here returns None or nothing.

Adding forest to the application menu is optional (设置 › 添加到应用菜单):
it writes the same menu entry and icon paths as scripts/install-desktop.sh,
which 设置 › 卸载 forest… removes again.
"""

from __future__ import annotations

import hashlib
import os
import stat
from dataclasses import dataclass
from pathlib import Path
from .i18n import tr

ROOT = Path(__file__).resolve().parents[2]       # src/forest/bundle.py -> bundle root
MANIFEST = "BUNDLE.json"
BUILTIN = "builtin"                              # settings.server_path value: the bundled server
BUILTIN_BACKENDS = ("Vulkan0",)                  # devices the bundled llama-server can use


def active(root: Path = ROOT) -> bool:
    return (root / MANIFEST).is_file()


def appimage(root: Path = ROOT) -> Path | None:
    """The AppImage file this forest runs from, or None.  Its runtime sets
    APPIMAGE and APPDIR; both are checked against where this code really is."""
    if not active(root):
        return None
    image, appdir = os.environ.get("APPIMAGE", ""), os.environ.get("APPDIR", "")
    if not (os.path.isabs(image) and os.path.isabs(appdir)):
        return None
    try:
        if Path(appdir).resolve() != root.resolve() or not os.path.isfile(image):
            return None
    except OSError:
        return None
    return Path(image)


# ------------------------------------------------------------- menu entry
ENTRY_MARK = "X-Forest-AppImage=true"
EARLIER_ICONS = {
    "fd16d5272ffcb77c4eb63d9eb56e340acbca3f360df5fb6a773f69b3e74c3036",   # 1.0.1: outlined circle
    "e0224274ab9a1e58d98fcac3750bc761104b8fba56d4a9e2c8da6bc2b2313334",   # 0.1: two triangles
}


def _data_home() -> Path:
    d = os.environ.get("XDG_DATA_HOME", "")
    return Path(d) if os.path.isabs(d) else Path.home() / ".local" / "share"


def menu_entry() -> Path:
    return _data_home() / "applications" / "forest.desktop"


def menu_icon() -> Path:
    return _data_home() / "icons" / "hicolor" / "scalable" / "apps" / "forest.svg"


def _exec_quote(path: str) -> str:
    """Quote a path for a desktop entry's Exec key (freedesktop rules: the
    quoting of Exec arguments, then the escaping of a string value)."""
    out = path
    for ch in ("\\", '"', "`", "$"):
        out = out.replace(ch, "\\" + ch)
    return ('"' + out.replace("%", "%%") + '"').replace("\\", "\\\\")


def entry_text(image: Path, root: Path = ROOT) -> str:
    text = (root / "data" / "forest.desktop.in").read_text(encoding="utf-8")
    text = text.replace("@FOREST_BIN@", _exec_quote(str(image)))
    return text.rstrip("\n") + f"\n{ENTRY_MARK}\n"


def menu_state(image: Path | None, root: Path = ROOT) -> str:
    """"none" (not in the menu), "this" (points at this AppImage) or "other"."""
    try:
        text = menu_entry().read_text(encoding="utf-8")
    except OSError:
        return "none"
    if image is not None and text == entry_text(image, root):
        return "this"
    return "other"


def refresh_menu_icon(root: Path = ROOT) -> bool:
    """Update our old launcher icon when a new AppImage is launched.

    A compositor without window-icon protocol support falls back to the
    desktop entry. That SVG lives outside the AppImage and otherwise keeps
    the old artwork. Do not enroll an AppImage, change the launcher command,
    replace hand-edited artwork, or follow a symlink.
    """
    image = appimage(root)
    if image is None:
        return False
    entry, icon = menu_entry(), menu_icon()
    try:
        # Avoid reading arbitrary/special files or following a leaf symlink.
        def read_owned(path: Path) -> tuple[bytes, os.stat_result]:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
                    raise OSError("not a Forest-owned candidate")
                return stream.read(65537), info

        installed_entry, _ = read_owned(entry)
        installed = installed_entry.decode("utf-8").splitlines()
        expected = entry_text(image, root).splitlines()
        exec_index = next(i for i, line in enumerate(expected) if line.startswith("Exec="))
        if (len(installed) != len(expected)
                or not (installed[exec_index].startswith('Exec="/')
                        and installed[exec_index].endswith('.AppImage"'))):
            return False
        # The new file may have a different filename. Compare the whole
        # literal template (including the ownership marker) except Exec;
        # a refresh never changes the user's current launcher command.
        installed[exec_index] = expected[exec_index]
        if installed != expected:
            return False
        previous, info = read_owned(icon)
        if hashlib.sha256(previous).hexdigest() not in EARLIER_ICONS:
            return False
        artwork = (root / "data" / "forest.svg").read_bytes()
        after = icon.lstat()
        if artwork == previous or (after.st_dev, after.st_ino, after.st_ctime_ns) != (
                info.st_dev, info.st_ino, info.st_ctime_ns):
            return False
        from .vault.library import atomic_replace
        atomic_replace(icon, artwork, stat.S_IMODE(info.st_mode))
        return True
    except (OSError, ValueError, StopIteration):
        # A missing/unwritable menu entry must never stop the app opening.
        return False


def add_to_menu(image: Path, root: Path = ROOT) -> None:
    """Write the menu entry and icon for this AppImage.  Replaces only a
    forest entry (one that runs forest), never another program's file."""
    if any(ord(c) < 32 or ord(c) == 127 for c in str(image)):
        raise OSError(tr("AppImage 文件的路径里有控制字符，没法写进菜单项"))
    entry, icon = menu_entry(), menu_icon()
    for p in (entry, icon):
        if p.is_symlink():
            raise OSError(tr("{path} 是一个链接，没有改它", path=p))
    entry.parent.mkdir(parents=True, exist_ok=True)
    icon.parent.mkdir(parents=True, exist_ok=True)
    tmp = entry.with_name(".forest.desktop.tmp")
    tmp.write_text(entry_text(image, root), encoding="utf-8")
    os.replace(tmp, entry)
    tmp = icon.with_name(".forest.svg.tmp")
    tmp.write_bytes((root / "data" / "forest.svg").read_bytes())
    os.replace(tmp, icon)


def llama_dir(root: Path = ROOT) -> Path | None:
    d = root / "llama"
    return d if active(root) and (d / "llama-server").is_file() else None


def bwrap(root: Path = ROOT) -> str | None:
    p = root / "libexec" / "bwrap"
    return str(p) if active(root) and p.is_file() else None


def font_files(root: Path = ROOT) -> list[Path]:
    d = root / "fonts"
    if not active(root) or not d.is_dir():
        return []
    return sorted(p for p in d.iterdir() if p.suffix.lower() in (".ttf", ".otf"))


@dataclass(frozen=True)
class ServerChoice:
    path: str                 # absolute path of the llama-server to run
    root: Path | None         # the bundle's llama folder (bound at /opt/llama), or None
    builtin: bool


def resolve_server(server_path: str, root: Path = ROOT) -> ServerChoice:
    """Which llama-server to run for the 程序 setting.

    "builtin" means the bundle's own.  A path is used as it is, except that a
    bundle falls back to its own server when the path does not exist (say the
    system's llamacpp package was removed).  Outside a bundle "builtin" means
    the usual /usr/bin/llama-server."""
    d = llama_dir(root)
    if d is not None and (server_path == BUILTIN or not os.path.isfile(server_path)):
        return ServerChoice(str(d / "llama-server"), d, True)
    if server_path == BUILTIN:
        return ServerChoice("/usr/bin/llama-server", None, False)
    return ServerChoice(server_path, None, False)


def backend_for(choice: ServerChoice, backend: str) -> str:
    """The bundled llama-server is built for Vulkan only (ROCm would add
    gigabytes), so it always runs on Vulkan0."""
    if choice.builtin and backend not in BUILTIN_BACKENDS:
        return BUILTIN_BACKENDS[0]
    return backend
