"""Dialogs, behind one ``Prompter`` object so tests can answer them."""

from __future__ import annotations

import datetime as dt

from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QLabel, QLineEdit,
    QMessageBox, QPlainTextEdit, QVBoxLayout, QWidget,
)

from ..vault.naming import is_valid_stem, suggest_stem
from .widgets import DateEdit


class _FormDialog(QDialog):
    def __init__(self, parent: QWidget | None, title: str):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.form = QFormLayout()
        self.error = QLabel("")
        self.error.setStyleSheet("color: #c0392b;")
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(self._try_accept)
        box.rejected.connect(self.reject)
        v = QVBoxLayout(self)
        v.addLayout(self.form)
        v.addWidget(self.error)
        v.addWidget(box)

    def validate(self) -> str:
        return ""

    def _try_accept(self) -> None:
        msg = self.validate()
        if msg:
            self.error.setText(msg)
        else:
            self.accept()


class ContactDialog(_FormDialog):
    def __init__(self, parent, today: dt.date):
        super().__init__(parent, "记一次联系")
        self.date = DateEdit(self)
        self.date.setText(today.isoformat())
        self.occasion = QLineEdit(self)
        self.occasion.setPlaceholderText("比如：微信、office hour、校友聚餐")
        self.content = QLineEdit(self)
        self.form.addRow("日期", self.date)
        self.form.addRow("场合", self.occasion)
        self.form.addRow("内容", self.content)

    def validate(self) -> str:
        if not self.date.text().strip() or not self.date.is_valid():
            return "日期要写成 YYYY-MM-DD"
        return ""

    def values(self):
        return dt.date.fromisoformat(self.date.text().strip()), self.occasion.text(), self.content.text()


class GiftDialog(_FormDialog):
    def __init__(self, parent, today: dt.date):
        super().__init__(parent, "记一次送礼")
        self.date = DateEdit(self)
        self.date.setText(today.isoformat())
        self.item = QLineEdit(self)
        self.occasion = QLineEdit(self)
        self.reaction = QLineEdit(self)
        self.form.addRow("日期", self.date)
        self.form.addRow("送了什么", self.item)
        self.form.addRow("场合", self.occasion)
        self.form.addRow("反应", self.reaction)

    def validate(self) -> str:
        if not self.date.text().strip() or not self.date.is_valid():
            return "日期要写成 YYYY-MM-DD"
        if not self.item.text().strip():
            return "请填写送了什么"
        return ""

    def values(self):
        return (dt.date.fromisoformat(self.date.text().strip()), self.item.text(),
                self.occasion.text(), self.reaction.text())


class NewPersonDialog(_FormDialog):
    def __init__(self, parent, exists):
        super().__init__(parent, "新建人物")
        self._exists = exists
        self._stem_touched = False
        self.name = QLineEdit(self)
        self.stem = QLineEdit(self)
        self.stem.setPlaceholderText("小写拼音或英文，用连字符连接，如 xiao-wang")
        self.name.textEdited.connect(self._suggest)
        self.stem.textEdited.connect(lambda _t: setattr(self, "_stem_touched", True))
        self.form.addRow("姓名", self.name)
        self.form.addRow("文件名", self.stem)
        self.form.addRow("", QLabel("中文名请自己填拼音；文件会保存为 people/<文件名>.md"))

    def _suggest(self, text: str) -> None:
        if not self._stem_touched:
            self.stem.setText(suggest_stem(text))

    def validate(self) -> str:
        if not self.name.text().strip():
            return "请填写姓名"
        stem = self.stem.text().strip()
        if not is_valid_stem(stem):
            return "文件名只能用小写字母、数字和连字符，比如 xiao-wang"
        if self._exists(stem):
            return "这个文件名已经有人用了"
        return ""

    def values(self):
        return self.name.text().strip(), self.stem.text().strip()


class Prompter:
    """Real dialogs.  Tests replace this with an object that returns fixed answers."""

    def unsaved(self, parent, name: str) -> str:
        box = QMessageBox(parent)
        box.setWindowTitle("有未保存的修改")
        box.setText(f"「{name}」有未保存的修改。")
        save = box.addButton("保存", QMessageBox.ButtonRole.AcceptRole)
        discard = box.addButton("放弃修改", QMessageBox.ButtonRole.DestructiveRole)
        box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        clicked = box.clickedButton()
        return "save" if clicked is save else "discard" if clicked is discard else "cancel"

    def conflict(self, parent, name: str, reason: str) -> str:
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("文件在别处被改过")
        if reason == "deleted":
            box.setText(f"「{name}」的文件已经被删除或改名。为了不覆盖，没有保存。")
        else:
            box.setText(f"「{name}」的文件在别处被修改过。为了不覆盖那边的修改，没有保存。")
        reload_ = box.addButton("重新加载（放弃我的修改）", QMessageBox.ButtonRole.DestructiveRole)
        diff = box.addButton("查看差异", QMessageBox.ButtonRole.ActionRole)
        copy = box.addButton("另存为副本", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
        if reason == "deleted":
            diff.setEnabled(False)
            reload_.setEnabled(False)
        box.exec()
        c = box.clickedButton()
        return {id(reload_): "reload", id(diff): "diff", id(copy): "copy"}.get(id(c), "cancel")

    def show_diff(self, parent, title: str, text: str) -> None:
        dlg = QDialog(parent)
        dlg.setWindowTitle(title)
        dlg.resize(760, 520)
        view = QPlainTextEdit(dlg)
        view.setReadOnly(True)
        view.setPlainText(text or "（没有差异）")
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dlg)
        box.rejected.connect(dlg.reject)
        v = QVBoxLayout(dlg)
        v.addWidget(QLabel("以 - 开头的行是磁盘上的版本，以 + 开头的是你这里的版本。"))
        v.addWidget(view)
        v.addWidget(box)
        dlg.exec()

    def confirm_link(self, parent, url: str) -> bool:
        r = QMessageBox.question(parent, "打开链接？", f"要用系统默认程序打开这个链接吗？\n\n{url}")
        return r == QMessageBox.StandardButton.Yes

    def contact(self, parent, today: dt.date):
        dlg = ContactDialog(parent, today)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def gift(self, parent, today: dt.date):
        dlg = GiftDialog(parent, today)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def new_person(self, parent, exists):
        dlg = NewPersonDialog(parent, exists)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def choose_library(self, parent, start: str) -> str | None:
        path = QFileDialog.getExistingDirectory(parent, "选择库目录", start)
        return path or None

    def info(self, parent, title: str, text: str) -> None:
        QMessageBox.information(parent, title, text)
