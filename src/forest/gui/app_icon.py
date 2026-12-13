"""forest's own icon for its windows (title bar, task switcher, Alt+Tab).

The desktop shows the icon of the menu entry that matches the window, but the
AppImage usually has no menu entry on the host, so the window would get the
compositor's generic one.  forest therefore sets its icon on the application
itself: Qt passes it to X11 (_NET_WM_ICON) and to Wayland compositors that
take a window icon (xdg-toplevel-icon, KWin 6.1+).

The icon comes from data/forest.svg next to the sources (a checkout or the
AppImage), else from the icon theme under the desktop file's name (Flatpak
installs it as io.github.jasonl111.Forest).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon

ROOT = Path(__file__).resolve().parents[3]       # src/forest/gui/app_icon.py -> checkout / bundle
SIZES = (16, 22, 24, 32, 48, 64, 128, 256)


def icon_file(root: Path = ROOT) -> Path | None:
    p = root / "data" / "forest.svg"
    return p if p.is_file() else None


def app_icon(theme_name: str = "forest", root: Path = ROOT) -> QIcon:
    """The icon as bitmaps at the usual sizes: Qt hands a window system
    (Wayland's xdg-toplevel-icon, X11's _NET_WM_ICON) the sizes an icon
    lists, and an SVG icon lists none.  The theme's icon as it is when there
    is no file, and an empty QIcon when neither has one."""
    path = icon_file(root)
    if path is None:
        return QIcon.fromTheme(theme_name) if QIcon.hasThemeIcon(theme_name) else QIcon()
    svg = QIcon(str(path))
    icon = QIcon()
    for s in SIZES:
        # The compositor consumes these bitmaps directly. Downsample a
        # higher-resolution render for clean alpha coverage on the tiny
        # title-bar circle, without softening the large launcher icon.
        render_size = s * 4 if s <= 32 else s
        pm = svg.pixmap(QSize(render_size, render_size), 1.0)
        if pm.isNull() or pm.size() != QSize(render_size, render_size):
            return svg                         # no SVG plugin: let Qt do what it can
        if render_size != s:
            pm = pm.scaled(s, s, Qt.AspectRatioMode.IgnoreAspectRatio,
                           Qt.TransformationMode.SmoothTransformation)
        pm.setDevicePixelRatio(1.0)
        icon.addPixmap(pm)
    return icon
