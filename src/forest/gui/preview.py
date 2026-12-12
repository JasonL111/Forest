"""Markdown preview with QTextBrowser (no web engine).

Decision 14 in the design notes: clicking a link asks first; images from the
network are never loaded, local images are.  QTextBrowser has no network
access of its own; ``loadResource`` makes the rule explicit anyway.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QTextBrowser

LOCAL_SCHEMES = {"", "file"}


class SafeBrowser(QTextBrowser):
    def __init__(self, parent=None, confirm: Callable[[str], bool] | None = None,
                 opener: Callable[[QUrl], object] | None = None):
        super().__init__(parent)
        self.setOpenLinks(False)
        self.setOpenExternalLinks(False)
        self._confirm = confirm or (lambda url: False)
        self._opener = opener or QDesktopServices.openUrl
        self.blocked: list[str] = []
        self.anchorClicked.connect(self._on_anchor)

    def show_markdown(self, text: str, base_dir: Path | None) -> None:
        self.blocked.clear()
        if base_dir is not None:
            self.document().setBaseUrl(QUrl.fromLocalFile(str(base_dir) + "/"))
            self.setSearchPaths([str(base_dir)])
        self.setMarkdown(text)

    def loadResource(self, rtype: int, url: QUrl):
        if url.scheme().lower() not in LOCAL_SCHEMES:
            self.blocked.append(url.toString())
            return None
        return super().loadResource(rtype, url)

    def _on_anchor(self, url: QUrl) -> None:
        target = url.toString()
        if self._confirm(target):
            self._opener(url)
