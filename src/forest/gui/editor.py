"""The right-hand editor: frontmatter form, body editor/preview, quick actions.

The Person's Document is the single source of truth.  ``flush()`` copies only
the widgets whose value differs from what was loaded into the Document, so a
field you did not touch is never rewritten.  ``refresh()`` loads the widgets
again from the Document.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QPlainTextEdit, QPushButton, QScrollArea, QSplitter,
    QStackedWidget, QVBoxLayout, QWidget,
)

from ..vault import body as bodyops
from ..vault.frontmatter import _yaml_printable
from ..vault.library import sha256
from ..vault.person import Person
from .preview import SafeBrowser
from .widgets import DateEdit, TagEdit, valid_date_text

TEXT, LIST, DATE = "text", "list", "date"

KNOWN_FIELDS: list[tuple[str, str, str]] = [
    ("name", "姓名", TEXT),
    ("aliases", "别名", LIST),
    ("tags", "标签", LIST),
    ("role", "角色", TEXT),
    ("org", "单位", TEXT),
    ("field", "领域", TEXT),
    ("met", "认识日期", DATE),
    ("met_via", "怎么认识的", TEXT),
    ("introduced_by", "介绍人", TEXT),
    ("timezone", "时区", TEXT),
    ("language", "语言", TEXT),
    ("last_contact", "上次联系", DATE),
    ("next_contact", "下次联系", DATE),
    ("next_reason", "下次联系的理由", TEXT),
]
_KNOWN = {k for k, _, _ in KNOWN_FIELDS}


def _as_list(v) -> list[str]:
    if v is None or v == "":
        return []
    return list(v) if isinstance(v, list) else [v]


def _single_line_ok(s: str) -> bool:
    return all(_yaml_printable(c) for c in s)


@dataclass
class _Binding:
    key: str
    kind: str
    widget: QWidget
    original: object          # value as loaded (None if the key was absent)
    editable: bool

    def current(self):
        if self.kind == LIST:
            return self.widget.values()
        return self.widget.text()

    def unchanged(self) -> bool:
        cur = self.current()
        if self.kind == LIST:
            return cur == _as_list(self.original)
        return cur == ("" if self.original is None else self.original)


class PersonEditor(QWidget):
    edited = Signal()                 # any widget edited by the user
    message = Signal(str)             # short notice for the status bar

    def __init__(self, parent=None, confirm_link: Callable[[str], bool] | None = None,
                 today: Callable[[], dt.date] = dt.date.today):
        super().__init__(parent)
        self.person: Person | None = None
        self._bindings: list[_Binding] = []
        self._body_touched = False
        self._loading = False
        self._today = today
        self._tasks: list[bodyops.Task] = []

        self.banner = QLabel("")
        self.banner.setWordWrap(True)
        self.banner.setVisible(False)
        self.banner.setStyleSheet("background: #fdf2d0; padding: 6px;")

        # frontmatter form
        self.form_box = QWidget()
        self.form = QFormLayout(self.form_box)
        form_scroll = QScrollArea()
        form_scroll.setWidgetResizable(True)
        form_scroll.setWidget(self.form_box)
        form_scroll.setMinimumWidth(420)

        # quick actions + tasks
        self.btn_contact = QPushButton("记一次联系")
        self.btn_gift = QPushButton("记一次送礼")
        self.tasks_list = QListWidget()
        self.tasks_list.itemChanged.connect(self._on_task_toggled)
        actions = QGroupBox("快捷操作")
        al = QVBoxLayout(actions)
        row = QHBoxLayout()
        row.addWidget(self.btn_contact)
        row.addWidget(self.btn_gift)
        row.addStretch(1)
        al.addLayout(row)
        al.addWidget(QLabel("答应过的事"))
        al.addWidget(self.tasks_list)

        top = QSplitter(Qt.Orientation.Horizontal)
        top.addWidget(form_scroll)
        top.addWidget(actions)
        top.setStretchFactor(0, 3)
        top.setStretchFactor(1, 2)
        top.setSizes([600, 380])
        actions.setMinimumWidth(260)

        # body
        self.body_edit = QPlainTextEdit()
        self.body_edit.textChanged.connect(self._on_body_changed)
        self.preview = SafeBrowser(confirm=confirm_link)
        self.body_stack = QStackedWidget()
        self.body_stack.addWidget(self.body_edit)
        self.body_stack.addWidget(self.preview)
        self.btn_preview = QPushButton("预览")
        self.btn_preview.setCheckable(True)
        self.btn_preview.toggled.connect(self._toggle_preview)
        body_box = QWidget()
        bl = QVBoxLayout(body_box)
        bl.setContentsMargins(0, 0, 0, 0)
        brow = QHBoxLayout()
        brow.addWidget(QLabel("正文"))
        brow.addStretch(1)
        brow.addWidget(self.btn_preview)
        bl.addLayout(brow)
        bl.addWidget(self.body_stack)

        split = QSplitter(Qt.Orientation.Vertical)
        split.addWidget(top)
        split.addWidget(body_box)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 1)
        split.setSizes([420, 400])

        lay = QVBoxLayout(self)
        lay.addWidget(self.banner)
        lay.addWidget(split)
        self.set_person(None)

    # ------------------------------------------------------------- loading
    def set_person(self, person: Person | None) -> None:
        self.person = person
        self.refresh()

    def refresh(self) -> None:
        self._loading = True
        try:
            self._build_form()
            p = self.person
            self.body_edit.setPlainText(p.body if p else "")
            self._body_touched = False
            self._refresh_tasks()
            if self.btn_preview.isChecked():
                self._render_preview()
            ro = p is None or p.read_only_reason is not None
            self.body_edit.setReadOnly(ro)
            self.btn_contact.setEnabled(not ro)
            self.btn_gift.setEnabled(not ro)
            self.tasks_list.setEnabled(not ro)
            if p is not None and p.read_only_reason:
                reason = {"symlink": "这是一个软链接文件", "unclosed": "frontmatter 没有闭合的 ---"}
                self.show_banner(f"只读：{reason.get(p.read_only_reason, p.read_only_reason)}，应用不会修改它。")
            else:
                self.hide_banner()
        finally:
            self._loading = False

    def _clear_form(self) -> None:
        while self.form.rowCount():
            self.form.removeRow(0)
        self._bindings = []

    def _build_form(self) -> None:
        self._clear_form()
        p = self.person
        if p is None:
            self.form.addRow(QLabel("在左边选一个人，或者新建一个。"))
            return
        doc = p.doc
        if not doc.has_frontmatter:
            self.form.addRow(QLabel("这个文件没有 frontmatter，只能编辑正文。"))
            return
        keys = [k for k, _, _ in KNOWN_FIELDS] + [k for k in doc.keys() if k not in _KNOWN]
        labels = {k: (lab, kind) for k, lab, kind in KNOWN_FIELDS}
        read_only_person = p.read_only_reason is not None
        for key in keys:
            label, kind = labels.get(key, (key, None))
            present = doc.has(key)
            original = doc.get(key) if present else None
            editable = doc.is_editable(key) and not read_only_person
            if kind is None:
                kind = LIST if isinstance(original, list) else TEXT
            if kind == DATE and isinstance(original, list):
                kind = LIST
            if kind == TEXT and isinstance(original, list):
                kind = LIST
            if isinstance(original, str) and not _single_line_ok(original):
                editable = False
            widget = self._make_widget(kind, original, editable, present, key)
            self.form.addRow(label, widget)
            self._bindings.append(_Binding(key, kind, widget, original, editable and widget.isEnabled()))

    def _make_widget(self, kind, original, editable, present, key) -> QWidget:
        if present and not self.person.doc.is_editable(key) and original is None:
            w = QLabel("（多行或特殊写法，原样保留，请在文本编辑器里修改）")
            w.setEnabled(False)
            return w
        if kind == LIST:
            w = TagEdit()
            w.set_values(_as_list(original))
            w.changed.connect(self._on_edited)
        elif kind == DATE:
            w = DateEdit()
            w.setText(original or "")
            w.changed.connect(self._on_edited)
        else:
            w = QLineEdit()
            w.setText(original or "")
            w.textEdited.connect(self._on_edited)
        if not editable:
            w.setReadOnly(True)
            w.setToolTip("这个字段的写法在界面里只读，原样保留")
        return w

    def _refresh_tasks(self) -> None:
        self.tasks_list.blockSignals(True)
        self.tasks_list.clear()
        self._tasks = self.person.tasks() if self.person else []
        for t in self._tasks:
            item = QListWidgetItem(t.text)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if t.done else Qt.CheckState.Unchecked)
            self.tasks_list.addItem(item)
        self.tasks_list.blockSignals(False)

    # ------------------------------------------------------------ editing
    def binding(self, key: str) -> _Binding | None:
        return next((b for b in self._bindings if b.key == key), None)

    def _on_edited(self, *_a) -> None:
        if not self._loading:
            self.edited.emit()

    def _on_body_changed(self) -> None:
        if not self._loading:
            self._body_touched = True
            self.edited.emit()

    def validate(self) -> list[str]:
        """Labels of fields that cannot be saved as they are."""
        bad = []
        for b in self._bindings:
            if b.editable and b.kind == DATE and not b.unchanged() and not valid_date_text(b.current()):
                bad.append(b.key)
        return bad

    def flush(self) -> list[str]:
        """Copy changed widgets into the Document.  Returns fields that were invalid."""
        p = self.person
        if p is None or p.read_only_reason:
            return []
        bad = self.validate()
        for b in self._bindings:
            if not b.editable or b.key in bad or b.unchanged():
                continue
            value = b.current()
            if b.kind == DATE:
                value = value.strip()
            if b.original is None and value in ("", []):
                continue
            p.set(b.key, value)
            b.original = p.doc.get(b.key)
        if self._body_touched:
            text = self.body_edit.toPlainText()
            orig = p.body.replace("\r\n", "\n").replace("\r", "\n")
            if text != orig:
                nl = p.doc.newline
                p.set_body(text.replace("\n", nl) if nl != "\n" else text)
            self._body_touched = False
        return bad

    def has_changes(self) -> bool:
        """True if the Document (after flushing) differs from the file as loaded."""
        p = self.person
        if p is None or p.read_only_reason:
            return False
        self.flush()
        return sha256(p.doc.to_bytes()) != p.disk_hash or bool(self.validate())

    # ------------------------------------------------------- quick actions
    def record_contact(self, day: dt.date, occasion: str, content: str) -> None:
        self.flush()
        self.person.record_contact(day, occasion, content)
        self.refresh()
        self.edited.emit()

    def record_gift(self, day: dt.date, item: str, occasion: str, reaction: str) -> None:
        self.flush()
        self.person.record_gift(day, item, occasion, reaction)
        self.refresh()
        self.edited.emit()

    def toggle_task(self, index: int, done: bool) -> None:
        self.flush()
        fresh = self.person.tasks()
        old = self._tasks[index]
        match = next((t for t in fresh if t.line == old.line and t.raw == old.raw), None)
        if match is None:
            self.message.emit("正文已改动，任务列表已刷新，请再勾一次。")
            self.refresh()
            return
        try:
            self.person.set_task(match, done)
        except bodyops.LineMismatch:
            self.message.emit("正文已改动，任务列表已刷新，请再勾一次。")
        self.refresh()
        self.edited.emit()

    def _on_task_toggled(self, item: QListWidgetItem) -> None:
        if self._loading:
            return
        row = self.tasks_list.row(item)
        self.toggle_task(row, item.checkState() == Qt.CheckState.Checked)

    # ------------------------------------------------------------ preview
    def _toggle_preview(self, on: bool) -> None:
        if on:
            self._render_preview()
            self.body_stack.setCurrentWidget(self.preview)
            self.btn_preview.setText("编辑")
        else:
            self.body_stack.setCurrentWidget(self.body_edit)
            self.btn_preview.setText("预览")

    def _render_preview(self) -> None:
        base = self.person.path.parent if self.person else None
        self.preview.show_markdown(self.body_edit.toPlainText(), base)

    # ------------------------------------------------------------- banner
    def show_banner(self, text: str) -> None:
        self.banner.setText(text)
        self.banner.setVisible(True)

    def hide_banner(self) -> None:
        self.banner.setVisible(False)
