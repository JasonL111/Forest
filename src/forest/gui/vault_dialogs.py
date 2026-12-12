"""Dialogs for encrypted export and import (stage 6).

Same shape as the other dialogs: a bold title, one line of explanation, the
fields in a rounded card, a hint, and the buttons at the bottom right.  The
passphrase never leaves these widgets except as the value handed back to the
caller, and the fields are cleared when the dialog closes.

All of it sits behind ``VaultPrompter`` so tests can answer it.
"""

from __future__ import annotations

import threading
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QProgressBar, QPushButton, QWidget,
)

from .. import vaultcrypt as vc
from . import theme
from .dialogs import ChoiceDialog, _FormDialog, _Shell, _label


def _human_size(n: int) -> str:
    if n < 1024:
        return f"{n} 字节"
    if n < 1024 * 1024:
        return f"{n / 1024:.0f} KB"
    return f"{n / 1024 / 1024:.1f} MB"


class _PathRow(QWidget):
    """A path field with a 选择… button beside it."""

    def __init__(self, placeholder: str, parent=None):
        super().__init__(parent)
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(4)
        self.edit = QLineEdit(self)
        self.edit.setPlaceholderText(placeholder)
        self.button = QPushButton("选择…", self)
        self.button.setProperty("flat", True)
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.setAutoDefault(False)
        h.addWidget(self.edit, 1)
        h.addWidget(self.button)

    def text(self) -> str:
        return self.edit.text().strip()

    def setText(self, text: str) -> None:
        self.edit.setText(text)
        self.edit.end(False)          # show the file name end of a long path


def _password_field(parent, placeholder: str) -> QLineEdit:
    f = QLineEdit(parent)
    f.setEchoMode(QLineEdit.EchoMode.Password)
    f.setPlaceholderText(placeholder)
    # Keep input methods away from the passphrase (no prediction, no history).
    f.setInputMethodHints(Qt.InputMethodHint.ImhSensitiveData | Qt.InputMethodHint.ImhNoPredictiveText
                          | Qt.InputMethodHint.ImhHiddenText)
    f.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
    return f


class _Warning(QFrame):
    """The calm yellow notice used for things that cannot be undone."""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName("Banner")
        h = QHBoxLayout(self)
        h.setContentsMargins(12, 8, 12, 8)
        lab = QLabel()
        lab.setTextFormat(Qt.TextFormat.PlainText)
        lab.setText(text)
        lab.setWordWrap(True)
        h.addWidget(lab, 1)


class _PassphraseDialog(_FormDialog):
    def __init__(self, parent, title: str, text: str, action: str):
        super().__init__(parent, title, text, action)
        self.setMinimumWidth(560)
        self.show_box = QCheckBox("显示口令", self)
        self.show_box.toggled.connect(self._toggle_echo)
        self.hint = _label("", "Hint")
        hint_row = QHBoxLayout()
        hint_row.setContentsMargins(18, 0, 4, 0)
        hint_row.addWidget(self.hint, 1)
        hint_row.addWidget(self.show_box)
        self.body.insertLayout(1, hint_row)
        self.secret_fields: list[QLineEdit] = []

    def _toggle_echo(self, on: bool) -> None:
        mode = QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password
        for f in self.secret_fields:
            f.setEchoMode(mode)

    def done(self, r: int) -> None:
        values = self.values() if r == QDialog.DialogCode.Accepted else None
        self._result_values = values
        for f in self.secret_fields:           # drop the text from the widgets
            f.clear()
        super().done(r)

    def result_values(self):
        return getattr(self, "_result_values", None)


class ExportDialog(_PassphraseDialog):
    def __init__(self, parent, default_path: str):
        super().__init__(parent, "加密导出",
                         "把 _template.md 和 people/ 打包成一个加密文件，方便拷到 U 盘随身带。"
                         "回收站、ai/ 和 tools/ 不会导出，库里的文件不会被改动。", "导出")
        self.path = _PathRow("~/forest.forest", self)
        self.path.setText(default_path)
        self.path.button.clicked.connect(self._choose)
        self.pass1 = _password_field(self, f"至少 {vc.MIN_PASSPHRASE} 个字符")
        self.pass2 = _password_field(self, "再输一次")
        self.secret_fields = [self.pass1, self.pass2]
        self.add_row("保存到", self.path)
        self.add_row("口令", self.pass1)
        self.add_row("再输一次", self.pass2)
        self.body.addWidget(_Warning("忘了口令就打不开，没有找回办法。请把口令另外记好，"
                                     "比如记在密码管理器里，不要和导出文件放在一起。", self))
        for f in (self.pass1, self.pass2):
            f.textChanged.connect(self._update_hint)
        self._update_hint()
        self.pass1.setFocus()

    def _choose(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "保存加密文件", self.path.text() or str(Path.home()),
                                              "forest 加密文件 (*.forest)")
        if path:
            self.path.setText(str(vc.export_path(path)))

    def _update_hint(self) -> None:
        n = len(self.pass1.text())
        if n == 0:
            self.hint.setText(f"口令至少 {vc.MIN_PASSPHRASE} 个字符，中文、英文、数字和空格都可以。")
        elif n < vc.MIN_PASSPHRASE:
            self.hint.setText(f"已输入 {n} 个字符，还差 {vc.MIN_PASSPHRASE - n} 个。")
        elif len(set(self.pass1.text())) == 1:
            self.hint.setText("口令只有一种字符，容易被猜到。建议使用多个无关的词。")
        elif self.pass2.text() and self.pass2.text() != self.pass1.text():
            self.hint.setText("两次输入的口令不一样。")
        elif self.pass2.text():
            self.hint.setText(f"口令 {n} 个字符，两次一致。")
        else:
            self.hint.setText(f"口令 {n} 个字符。请在下面再输一次。")

    def validate(self) -> str:
        target = self.path.text()
        if not target:
            return "请选择保存位置"
        if not vc.export_path(target).parent.is_dir():
            return "保存位置所在的文件夹不存在"
        if len(self.pass1.text()) < vc.MIN_PASSPHRASE:
            return f"口令至少 {vc.MIN_PASSPHRASE} 个字符"
        if self.pass1.text() != self.pass2.text():
            return "两次输入的口令不一样"
        return ""

    def values(self):
        return str(vc.export_path(self.path.text())), self.pass1.text()


class ImportDialog(_PassphraseDialog):
    def __init__(self, parent, default_dest: str):
        super().__init__(parent, "从加密文件导入",
                         "解到一个新的空文件夹，成为一个新的明文库。不会覆盖或合并任何已有的库。", "导入")
        self.source = _PathRow("选择 .forest 文件", self)
        self.source.button.clicked.connect(self._choose_source)
        self.dest = _PathRow("新文件夹的位置", self)
        self.dest.setText(default_dest)
        self.dest.button.clicked.connect(self._choose_dest)
        self.passphrase = _password_field(self, "导出时设的口令")
        self.secret_fields = [self.passphrase]
        self.add_row("加密文件", self.source)
        self.add_row("解到", self.dest)
        self.add_row("口令", self.passphrase)
        self.hint.setText("口令不对或文件被改动过时会拒绝导入，不会写任何文件。")
        self._default_name = Path(default_dest).name if default_dest else "forest-restored"

    def _choose_source(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "选择加密文件", self.source.text() or str(Path.home()),
                                              "forest 加密文件 (*.forest);;所有文件 (*)")
        if path:
            self.source.setText(path)
            self.passphrase.setFocus()

    def _choose_dest(self) -> None:
        start = self.dest.text() or str(Path.home())
        while start and not Path(start).is_dir() and Path(start).parent != Path(start):
            start = str(Path(start).parent)
        path = QFileDialog.getExistingDirectory(self, "选择放新库的位置", start)
        if not path:
            return
        chosen = Path(path)
        try:
            empty = chosen.is_dir() and not any(chosen.iterdir())
        except OSError:
            empty = False
        self.dest.setText(str(chosen if empty else chosen / self._default_name))

    def validate(self) -> str:
        src = Path(self.source.text()).expanduser() if self.source.text() else None
        if src is None or not src.is_file():
            return "请选择要导入的加密文件"
        if not self.dest.text():
            return "请填写解到哪个文件夹"
        try:
            vc.check_destination(self.dest.text())
        except vc.DestinationNotEmpty:
            return "这个文件夹已经有东西了。导入只会解到新的空文件夹，请换一个名字。"
        except vc.VaultError:
            return "新文件夹的上一级文件夹不存在"
        if len(self.passphrase.text()) < vc.MIN_PASSPHRASE:
            return f"口令至少 {vc.MIN_PASSPHRASE} 个字符"
        return ""

    def values(self):
        return (str(Path(self.source.text()).expanduser()), str(Path(self.dest.text()).expanduser()),
                self.passphrase.text())


class BusyDialog(_Shell):
    """A small modal with a moving bar while the key is derived and the
    files are packed.  It cannot be dismissed; the work takes about a second."""

    def __init__(self, parent, title: str, text: str):
        super().__init__(parent, title, text, width=380)
        bar = QProgressBar(self)
        bar.setRange(0, 0)
        bar.setTextVisible(False)
        bar.setFixedHeight(6)
        t = theme.current()
        bar.setStyleSheet(f"QProgressBar {{ background: {t.field}; border: none; border-radius: 3px; }}"
                          f"QProgressBar::chunk {{ background: {t.accent}; border-radius: 3px; }}")
        self.body.addWidget(bar)
        self.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, False)

    def reject(self) -> None:          # Esc does nothing while working
        pass


class VaultPrompter:
    """Real dialogs.  Tests replace this with an object that returns fixed answers."""

    def export(self, parent, default_path: str):
        dlg = ExportDialog(parent, default_path)
        dlg.exec()
        return dlg.result_values()

    def import_(self, parent, default_dest: str):
        dlg = ImportDialog(parent, default_dest)
        dlg.exec()
        return dlg.result_values()

    def export_unsaved(self, parent, name: str) -> str:
        return ChoiceDialog(parent, f"「{name}」有没保存的修改", "导出的是磁盘上的文件，没保存的修改不会导出。",
                            [("cancel", "取消", ""), ("skip", "不保存，直接导出", ""),
                             ("save", "保存后导出", "primary")]).exec_choice()

    def confirm_overwrite(self, parent, path: str) -> bool:
        return ChoiceDialog(parent, "替换已有的文件？", f"{Path(path).name} 已经存在，导出会替换它。",
                            [("cancel", "取消", ""), ("replace", "替换", "danger")]).exec_choice() == "replace"

    def run_busy(self, parent, title: str, text: str, fn):
        """Run ``fn`` in a worker thread behind a modal.  Returns its result or
        raises its exception."""
        dlg = BusyDialog(parent, title, text)
        box: dict = {}

        def work():
            try:
                box["value"] = fn()
            except BaseException as e:      # handed back to the caller below
                box["error"] = e

        worker = threading.Thread(target=work, name="forest-vault", daemon=True)
        timer = QTimer(dlg)
        timer.setInterval(40)
        timer.timeout.connect(lambda: (not worker.is_alive()) and dlg.done(0))
        QTimer.singleShot(0, lambda: (worker.start(), timer.start()))
        dlg.exec()
        worker.join()
        if "error" in box:
            raise box["error"]
        return box.get("value")

    def export_done(self, parent, result: vc.ExportResult) -> None:
        text = (f"保存在 {result.path}（{_human_size(result.size)}）。已经读回核对过，用这个口令能解开。\n\n"
                "口令请另外记好，忘了就打不开。")
        if result.skipped:
            text += f"\n\n有 {len(result.skipped)} 个隐藏文件或链接没有导出。"
        ChoiceDialog(parent, f"已导出 {result.people} 人", text, [("ok", "好", "primary")]).exec_choice()

    def import_done(self, parent, result: vc.ImportResult) -> bool:
        return ChoiceDialog(parent, f"已导入 {result.people} 人",
                            f"新库在 {result.root}。现在打开它吗？",
                            [("later", "以后再说", ""), ("open", "打开这个库", "primary")]).exec_choice() == "open"
