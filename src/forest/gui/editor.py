"""The person page: a profile header, grouped field cards, promises, notes.

The Person's Document is the single source of truth.  The 资料 page edits its
frontmatter, the 笔记 page its Markdown body; the 笔记 page also shows the
filled-in 资料 fields above the text, so both pages show the whole file.  ``flush()`` copies only
the widgets whose value differs from what was loaded into the Document, so a
field you did not touch is never rewritten.  ``refresh()`` loads the widgets
again from the Document.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QToolButton, QVBoxLayout,
    QWidget,
)

from .. import reminders as rem
from ..i18n import language, tr, tr_noop
from ..vault import body as bodyops
from ..vault.frontmatter import FrontmatterError, _yaml_printable
from ..vault.library import sha256
from ..vault.person import CONTACT_FIELDS, VALIDATORS, Person
from . import labels as L
from . import theme
from .people import detail_line
from .preview import SafeBrowser
from .promises import PromisePanel
from .widgets import DateEdit, TagEdit, valid_date_text

TEXT, LIST, DATE = "text", "list", "date"

KINDS: list[tuple[str, str]] = [
    ("name", TEXT),
    ("aliases", LIST),
    ("tags", LIST),
    ("email", LIST),
    ("phone", LIST),
    ("role", TEXT),
    ("org", TEXT),
    ("field", TEXT),
    ("met", DATE),
    ("met_via", TEXT),
    ("introduced_by", TEXT),
    ("hometown", TEXT),
    ("birthday", TEXT),      # free text: people write 1998, 2007/11 or 1998-05-20
    ("location", TEXT),      # 常驻地; took the place of timezone
    ("language", TEXT),
    ("last_contact", DATE),
    ("next_contact", DATE),
    ("next_reason", TEXT),
]
KNOWN_FIELDS: list[tuple[str, str, str]] = [(k, L.FIELD_LABELS[k], kind) for k, kind in KINDS]
_KNOWN = {k for k, _, _ in KNOWN_FIELDS}

GROUPS: list[tuple[str, list[str]]] = [
    (L.GROUP_IDENTITY, ["name", "aliases", "tags"]),
    (L.GROUP_CONTACT, ["email", "phone"]),
    (L.GROUP_WORK, ["role", "org", "field"]),
    (L.GROUP_MET, ["met", "met_via", "introduced_by"]),
    (L.GROUP_OTHER, ["hometown", "birthday", "location", "language"]),  # other keys follow
]
field_label = L.field_label
PROMISES_AFTER = L.GROUP_CONTACT
# last_contact / next_contact / next_reason are kept in the file untouched but
# not shown as fields: contact is logged with 记一次联系, which sets last_contact.
HIDDEN_KEYS = {"last_contact", "next_contact", "next_reason"}
# Shown in the header already, so the 笔记 page's 资料 summary leaves it out.
SUMMARY_SKIP = {"name"}
COLUMN_WIDTH = 720
LABEL_WIDTH = 84


def label_width() -> int:
    """The profile's label column: 84 px, or wider when a known field's
    label needs it (English labels run longer, e.g. "Introduced by")."""
    font = QApplication.font()
    key = (language(), font.key())
    if key not in _label_widths:
        fm = QFontMetrics(font)
        need = max(fm.horizontalAdvance(field_label(k)) for k in L.FIELD_LABELS) + 2
        _label_widths[key] = max(LABEL_WIDTH, need)
    return _label_widths[key]


_label_widths: dict[tuple[str, str], int] = {}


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


def _label(text: str, name: str) -> QLabel:
    lab = QLabel()
    lab.setTextFormat(Qt.TextFormat.PlainText)
    lab.setText(text)
    lab.setObjectName(name)
    return lab


def _hairline() -> QFrame:
    f = QFrame()
    f.setObjectName("Hairline")
    f.setFrameShape(QFrame.Shape.NoFrame)
    return f


class _Card(QFrame):
    """A rounded card with rows separated by inset hairlines."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 6, 0, 6)
        self.lay.setSpacing(0)
        self._rows = 0

    def add_row(self, label: str | None, widget: QWidget, inset: int | None = None) -> None:
        if self._rows:
            sep = QHBoxLayout()
            if inset is None:
                inset = 18 + (label_width() + 12 if label is not None else 0)
            sep.setContentsMargins(inset, 0, 0, 0)
            sep.addWidget(_hairline())
            self.lay.addLayout(sep)
        row = QHBoxLayout()
        row.setContentsMargins(18, 5, 14, 5)
        row.setSpacing(12)
        if label is not None:
            lab = _label(label, "FieldLabel")
            lab.setFixedWidth(label_width())
            lab.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(lab)
        row.addWidget(widget, 1)
        self.lay.addLayout(row)
        self._rows += 1


class _Segmented(QFrame):
    def __init__(self, labels: list[str], parent=None):
        super().__init__(parent)
        self.setObjectName("Segmented")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(3, 3, 3, 3)
        lay.setSpacing(2)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons: list[QPushButton] = []
        for i, text in enumerate(labels):
            b = QPushButton(text)
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            self.group.addButton(b, i)
            lay.addWidget(b)
            self.buttons.append(b)
        self.buttons[0].setChecked(True)


class _ProfileSummary(QWidget):
    """The filled-in 资料 fields, read-only, at the top of the 笔记 page.

    Short values sit two to a row; a long one (an email address, say) gets a
    row of its own so it is never cut off.  「修改资料」 switches to the 资料
    page, where the fields are edited."""

    edit_requested = Signal()
    LONG = 22

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 4)
        lay.setSpacing(2)
        head = QHBoxLayout()
        title = _label(tr("资料"), "CardTitle")
        title.setContentsMargins(18, 0, 0, 0)
        self.btn_edit = QPushButton(tr("修改资料"))
        self.btn_edit.setProperty("flat", True)
        self.btn_edit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_edit.clicked.connect(self.edit_requested)
        head.addWidget(title)
        head.addStretch(1)
        head.addWidget(self.btn_edit)
        lay.addLayout(head)
        self.card = QFrame()
        self.card.setObjectName("Card")
        self.grid = QGridLayout(self.card)
        self.grid.setContentsMargins(18, 10, 14, 10)
        self.grid.setHorizontalSpacing(12)
        self.grid.setVerticalSpacing(6)
        lay.addWidget(self.card)
        self.rows: list[tuple[str, str]] = []

    def set_rows(self, rows: list[tuple[str, str]] | None) -> None:
        """``None`` hides the summary (no person, or a file without frontmatter)."""
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.deleteLater()
        self.rows = list(rows or [])
        self.setVisible(rows is not None)
        if rows is None:
            return
        if not rows:
            self.grid.addWidget(_label(tr("资料页还没有填写内容。"), "Hint"), 0, 0, 1, 4)
            return
        r = c = 0
        for label, value in rows:
            long = len(value) > self.LONG
            if long and c:
                r, c = r + 1, 0
            lab = _label(label, "FieldLabel")
            lab.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
            val = _label(value, "SummaryValue")
            val.setWordWrap(True)
            val.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.grid.addWidget(lab, r, c * 2)
            self.grid.addWidget(val, r, c * 2 + 1, 1, 3 if long else 1)
            if long or c:
                r, c = r + 1, 0
            else:
                c = 1
        for col, stretch in ((0, 0), (1, 1), (2, 0), (3, 1)):
            self.grid.setColumnStretch(col, stretch)
        self.grid.setColumnMinimumWidth(0, 0)


def _centered(widget: QWidget) -> QWidget:
    """Wrap ``widget`` so that it stays a readable column in the middle."""
    outer = QWidget()
    h = QHBoxLayout(outer)
    h.setContentsMargins(28, 0, 28, 0)
    h.addStretch(1)
    widget.setMaximumWidth(COLUMN_WIDTH)
    widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
    h.addWidget(widget, 100)
    h.addStretch(1)
    return outer


class _AvatarLabel(QLabel):
    """The big avatar in the header.  Clicking it offers to change the picture."""

    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setObjectName("PersonAvatar")
        self.setAccessibleName(tr("头像"))
        self._clickable = False

    def set_clickable(self, on: bool) -> None:
        self.setCursor(Qt.CursorShape.PointingHandCursor if on else Qt.CursorShape.ArrowCursor)
        self.setToolTip(tr("点击更换头像") if on else "")
        self._clickable = on

    def mouseReleaseEvent(self, event) -> None:
        if (self._clickable and event.button() == Qt.MouseButton.LeftButton
                and self.rect().contains(event.position().toPoint())):
            self.clicked.emit()
        super().mouseReleaseEvent(event)


class PersonEditor(QWidget):
    edited = Signal()                 # any widget edited by the user
    message = Signal(str)             # short notice for the status bar
    avatar_clicked = Signal()         # the header avatar was clicked
    add_field_requested = Signal()    # 「添加资料」 was clicked

    def __init__(self, parent=None, confirm_link: Callable[[str], bool] | None = None,
                 today: Callable[[], dt.date] = dt.date.today):
        super().__init__(parent)
        self.setObjectName("Content")
        self.person: Person | None = None
        self._bindings: list[_Binding] = []
        self._body_touched = False
        self._loading = False
        self._today = today
        self._tasks: list[bodyops.Task] = []
        self.due_days: Callable[[], int] = lambda: rem.DEFAULT_DUE_DAYS

        # ---- header
        self.avatar_image: Callable[[str], object] = lambda stem: None   # own picture, if any
        self.avatar = _AvatarLabel()
        self.avatar.setFixedSize(68, 68)
        self.avatar.clicked.connect(self.avatar_clicked)
        self.title = _label("", "Display")
        self.subtitle = _label("", "Subtitle")
        self.hint = _label("", "Hint")
        for lab in (self.title, self.subtitle, self.hint):
            lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        names = QVBoxLayout()
        names.setSpacing(2)
        names.addStretch(1)
        names.addWidget(self.title)
        names.addWidget(self.subtitle)
        names.addWidget(self.hint)
        names.addStretch(1)

        self.btn_contact = QPushButton(tr("记一次联系"))
        self.btn_gift = QPushButton(tr("记一次往来"))
        for b in (self.btn_contact, self.btn_gift):
            b.setProperty("pill", True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)

        top = QHBoxLayout()
        top.setSpacing(16)
        top.addWidget(self.avatar)
        top.addLayout(names, 1)
        top.addWidget(self.btn_contact, 0, Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(self.btn_gift, 0, Qt.AlignmentFlag.AlignVCenter)

        self.tabs = _Segmented([tr("资料"), tr("笔记")])
        self.btn_profile, self.btn_notes = self.tabs.buttons
        self.save_state = _label("", "SaveState")
        self.btn_save = QPushButton(tr("保存"))
        self.btn_save.setProperty("primary", True)
        self.btn_save.setToolTip("Ctrl+S")
        self.btn_save.setEnabled(False)
        bar = QHBoxLayout()
        bar.addWidget(self.tabs)
        bar.addStretch(1)
        bar.addWidget(self.save_state)
        bar.addSpacing(8)
        bar.addWidget(self.btn_save)

        self.banner = _label("", "Banner")
        self.banner.setWordWrap(True)
        self.banner.setVisible(False)

        header = QWidget()
        hv = QVBoxLayout(header)
        hv.setContentsMargins(0, 26, 0, 10)
        hv.setSpacing(14)
        hv.addLayout(top)
        hv.addWidget(self.banner)
        hv.addLayout(bar)

        # ---- profile page
        self.column = QWidget()
        self.column_lay = QVBoxLayout(self.column)
        self.column_lay.setContentsMargins(0, 8, 0, 28)
        self.column_lay.setSpacing(6)
        # 答应过的事: tick, add, edit and delete promises.  They are stored as
        # task lines in the notes, so every change goes through the notes.
        self.promises = PromisePanel()
        self.promises.toggled.connect(self.toggle_task)
        self.promises.added.connect(self.add_task)
        self.promises.edited.connect(self.edit_task)
        self.promises.deleted.connect(self.delete_task)
        # The promise panel outlives each rebuilt form (so a half-typed promise
        # survives a save).  Between forms it waits inside this hidden holder:
        # a widget with no parent that is shown becomes a window of its own.
        self._parked = QWidget(self)
        self._parked.hide()
        self.promises.setParent(self._parked)
        self.btn_delete = QPushButton(tr("删除…"), self._parked)
        self.btn_delete.setProperty("danger", True)
        self.btn_delete.setToolTip(tr("移入回收站，可恢复"))
        self.btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
        profile = QScrollArea()
        profile.setWidgetResizable(True)
        profile.setFrameShape(QFrame.Shape.NoFrame)
        profile.setWidget(_centered(self.column))

        # ---- notes page
        self.body_edit = QPlainTextEdit()
        self.body_edit.setObjectName("BodyEdit")
        self.body_edit.document().setDocumentMargin(20)
        self.body_edit.textChanged.connect(self._on_body_changed)
        self.preview = SafeBrowser(confirm=confirm_link)
        self.preview.setObjectName("Preview")
        self.preview.document().setDocumentMargin(20)
        self.body_stack = QStackedWidget()
        self.body_stack.addWidget(self.body_edit)
        self.body_stack.addWidget(self.preview)
        self.btn_preview = QPushButton(tr("预览"))
        self.btn_preview.setCheckable(True)
        self.btn_preview.setProperty("flat", True)
        self.btn_preview.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_preview.toggled.connect(self._toggle_preview)
        self.summary = _ProfileSummary()
        self.summary.edit_requested.connect(lambda: self.show_page(0))
        notes_col = QWidget()
        nl = QVBoxLayout(notes_col)
        nl.setContentsMargins(0, 4, 0, 24)
        nl.setSpacing(6)
        nl.addWidget(self.summary)
        nrow = QHBoxLayout()
        nrow.addWidget(_label("Markdown", "Hint"))
        nrow.addStretch(1)
        nrow.addWidget(self.btn_preview)
        nl.addLayout(nrow)
        nl.addWidget(self.body_stack, 1)
        notes = _centered(notes_col)

        self.pages = QStackedWidget()
        self.pages.addWidget(profile)
        self.pages.addWidget(notes)
        self.tabs.group.idClicked.connect(self.pages.setCurrentIndex)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(_centered(header))
        lay.addWidget(self.pages, 1)
        self.set_person(None)

    def show_page(self, index: int) -> None:
        self.tabs.buttons[index].setChecked(True)
        self.pages.setCurrentIndex(index)

    # ------------------------------------------------------------- loading
    def set_person(self, person: Person | None) -> None:
        if person is not self.person:
            self.promises.reset_input()
        self.person = person
        self.refresh()

    def refresh(self) -> None:
        self._loading = True
        try:
            self._build_form()
            p = self.person
            self.body_edit.setPlainText(p.body if p else "")
            self._body_touched = False
            self._refresh_tasks(force=True)
            if self.btn_preview.isChecked():
                self._render_preview()
            ro = p is None or p.read_only_reason is not None
            self.body_edit.setReadOnly(ro)
            self.btn_contact.setEnabled(not ro)
            self.btn_gift.setEnabled(not ro)
            self.promises.set_read_only(ro)
            if p is not None and p.read_only_reason:
                reason = {"symlink": tr("这是一个软链接文件"), "unclosed": tr("frontmatter 没有闭合的 ---")}
                self.show_banner(tr("只读：{reason}，应用不会修改它。", reason=reason.get(p.read_only_reason, p.read_only_reason)))
            else:
                self.hide_banner()
            self._update_header()
            self._update_summary()
            self.set_dirty(False)
        finally:
            self._loading = False

    def _clear_form(self) -> None:
        self.btn_add_field = None
        self.promises.setParent(self._parked)
        self.btn_delete.setParent(self._parked)
        self.btn_delete.hide()
        while self.column_lay.count():
            item = self.column_lay.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.deleteLater()
        self._bindings = []

    def _add_section(self, title: str, card: QWidget) -> None:
        head = _label(title, "CardTitle")
        head.setContentsMargins(18, 14, 0, 2)
        self.column_lay.addWidget(head)
        self.column_lay.addWidget(card)

    def _build_form(self) -> None:
        self._clear_form()
        p = self.person
        self.btn_delete.setEnabled(p is not None)
        if p is None:
            self.column_lay.addStretch(1)
            return
        doc = p.doc
        read_only_person = p.read_only_reason is not None
        promises_added = False
        if not doc.has_frontmatter:
            note = _Card()
            note.add_row(None, _label(tr("这个文件没有 frontmatter，只能在「笔记」里编辑正文。"), "Hint"))
            self._add_section(tr("资料"), note)
        else:
            labels = {k: (lab, kind) for k, lab, kind in KNOWN_FIELDS}
            extras = [k for k in doc.keys() if k not in _KNOWN and not self._retired(k)]
            for title, keys in GROUPS:
                if title == L.GROUP_OTHER:
                    keys = keys + extras
                card = _Card()
                for key in keys:
                    kind = labels[key][1] if key in labels else None
                    label = field_label(key)
                    present = doc.has(key)
                    original = doc.get(key) if present else None
                    editable = doc.is_editable(key) and not read_only_person
                    if kind is None:
                        kind = LIST if isinstance(original, list) else TEXT
                    if kind in (DATE, TEXT) and isinstance(original, list):
                        kind = LIST
                    if isinstance(original, str) and not _single_line_ok(original):
                        editable = False
                    widget = self._make_widget(kind, original, editable, present, key)
                    shown = widget
                    if key not in _KNOWN and not read_only_person:
                        shown = self._with_remove(widget, key)
                    card.add_row(label, shown)
                    self._bindings.append(_Binding(key, kind, widget, original,
                                                   editable and widget.isEnabled()))
                if title == L.GROUP_OTHER and not read_only_person:
                    self.btn_add_field = QPushButton(tr(L.ADD_FIELD))
                    self.btn_add_field.setProperty("flat", True)
                    self.btn_add_field.setCursor(Qt.CursorShape.PointingHandCursor)
                    self.btn_add_field.clicked.connect(self.add_field_requested)
                    row = QWidget()
                    rl = QHBoxLayout(row)
                    rl.setContentsMargins(0, 0, 0, 0)
                    rl.addWidget(self.btn_add_field)
                    rl.addStretch(1)
                    card.add_row("", row)
                self._add_section(tr(title), card)
                if title == PROMISES_AFTER:
                    self._add_promises()
                    promises_added = True
        if not promises_added:
            self._add_promises()
        # (btn_add_field is rebuilt with the form; None when there is none.)
        self.column_lay.addStretch(1)
        self.column_lay.addSpacing(20)
        self.column_lay.addWidget(self.btn_delete, 0, Qt.AlignmentFlag.AlignRight)
        self.btn_delete.show()

    def _retired(self, key: str) -> bool:
        """An empty field from an older template that is no longer built in."""
        doc = self.person.doc
        return (key in L.RETIRED_WHEN_EMPTY and doc.is_editable(key)
                and not _as_list(doc.get(key)))

    def _with_remove(self, widget: QWidget, key: str) -> QWidget:
        box = QWidget()
        h = QHBoxLayout(box)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(4)
        h.addWidget(widget, 1)
        btn = QToolButton()
        btn.setObjectName("RemoveField")
        btn.setText("×")
        btn.setAutoRaise(True)
        btn.setToolTip(tr(L.REMOVE_FIELD_TIP))
        btn.setAccessibleName(tr("{tip}：{label}", tip=tr(L.REMOVE_FIELD_TIP), label=field_label(key)))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setProperty("field_key", key)
        btn.clicked.connect(lambda _=False, k=key: self.remove_field(k))
        h.addWidget(btn)
        return box

    def remove_buttons(self) -> dict[str, QToolButton]:
        return {b.property("field_key"): b for b in self.column.findChildren(QToolButton)
                if b.objectName() == "RemoveField"}

    # ------------------------------------------------- adding and removing
    def check_field_name(self, name: str) -> str:
        """Why ``name`` can't be added as a field; "" if it can."""
        p = self.person
        if not name.strip():
            return tr(L.ERR_NAME_EMPTY)
        key = L.key_for_name(name, p.doc.keys() if p else [])
        if key is None:
            return tr(L.ERR_NAME_FORM)
        if key in HIDDEN_KEYS:
            return tr("「{label}」由「记一次联系」自动填写", label=field_label(key))
        if p is not None and p.doc.has(key) and not p.doc.is_editable(key):
            return tr("「{label}」是多行写法，请在文本编辑器里修改", label=field_label(key))
        return ""

    def add_field(self, name: str, value: str) -> str:
        """Add a 资料 field named ``name`` (a label or a key).  A field that
        is already there gets the value instead.  Returns an error or ""."""
        p = self.person
        if p is None or p.read_only_reason or not p.doc.has_frontmatter:
            return tr("这个文件不能添加资料")
        err = self.check_field_name(name)
        if err:
            return err
        key = L.key_for_name(name, p.doc.keys())
        value = value.strip()
        b = self.binding(key)
        if b is not None:
            if not b.editable:
                return tr("「{label}」在界面里只读", label=field_label(key))
            if value:
                if b.kind == LIST:
                    b.widget.add(value)
                else:
                    b.widget.setText(value)
                self._on_edited()
            self.message.emit(tr(L.MSG_FIELD_EXISTS, label=field_label(key)))
            (b.widget.input if b.kind == LIST else b.widget).setFocus()
            return ""
        self.flush()
        try:
            p.set(key, value)
        except (ValueError, TypeError, FrontmatterError):
            return tr("内容里有没法写进文件的字符")
        self.refresh()
        self.edited.emit()
        b = self.binding(key)
        if b is not None:
            b.widget.setFocus()
        return ""

    def remove_field(self, key: str) -> None:
        """Take a custom field out of the file (on the next save)."""
        p = self.person
        if p is None or p.read_only_reason or key in _KNOWN:
            return
        self.flush()
        if p.doc.remove(key):
            p.dirty = True
            self.refresh()
            self.edited.emit()

    def _add_promises(self) -> None:
        card = _Card()
        card.add_row(None, self.promises)
        self.promises.show()
        self._add_section(tr(L.PROMISES), card)

    def _make_widget(self, kind, original, editable, present, key) -> QWidget:
        if present and not self.person.doc.is_editable(key) and original is None:
            w = _label(tr("多行或特殊写法，原样保留；请在文本编辑器里修改"), "Verbatim")
            w.setEnabled(False)
            return w
        if kind == LIST:
            w = TagEdit(placeholder=tr(L.PLACEHOLDERS.get(key, tr_noop("添加…"))))
            w.set_values(_as_list(original))
            w.changed.connect(self._on_edited)
        elif kind == DATE:
            w = DateEdit()
            w.setText(original or "")
            w.changed.connect(self._on_edited)
        else:
            w = QLineEdit()
            w.setText(original or "")
            w.setPlaceholderText(tr("未填写"))
            w.textEdited.connect(self._on_edited)
        if not editable:
            w.setReadOnly(True)
            w.setToolTip(tr("这个字段的写法在界面里只读，原样保留"))
        return w

    def refresh_promises(self) -> None:
        """Redraw the promises, e.g. after the reminder settings changed."""
        self._refresh_tasks(force=True)

    def _refresh_tasks(self, force: bool = False) -> None:
        """Show the promises in the notes as they stand, unsaved edits included."""
        tasks = bodyops.list_tasks(self.body_edit.toPlainText()) if self.person else []
        if not force and [(t.done, t.text) for t in tasks] == [(t.done, t.text) for t in self._tasks]:
            self._tasks = tasks
            return
        self._tasks = tasks
        self.promises.set_tasks(tasks, self._today(), self.due_days())

    # -------------------------------------------------------------- header
    def _value(self, key: str) -> str:
        b = self.binding(key)
        if b is not None and b.kind != LIST and hasattr(b.widget, "text"):
            return b.current().strip()
        return self.person.field(key).strip() if self.person else ""

    def refresh_avatar(self) -> None:
        """Redraw the header avatar after its picture or the Chinese font changed."""
        self._update_header()

    def _update_header(self) -> None:
        p = self.person
        if p is None:
            self.avatar.clear()
            self.avatar.set_clickable(False)
            for lab in (self.title, self.subtitle, self.hint):
                lab.setText("")
            return
        name = self._value("name") or p.stem
        self.title.setText(name)
        self.avatar.setPixmap(theme.avatar_pixmap(name, p.stem, 68, max(2.0, self.devicePixelRatioF()),
                                                  self.avatar_image(p.stem)))
        self.avatar.set_clickable(p.read_only_reason is None)
        role, org = self._value("role"), self._value("org")
        sub = " · ".join(x for x in (role, org) if x) or detail_line(p)
        self.subtitle.setText(sub)
        self.subtitle.setVisible(bool(sub))
        nxt, why, last = self._value("next_contact"), self._value("next_reason"), self._value("last_contact")
        if nxt:
            hint = tr("下次联系 {date}", date=nxt) + (tr("，{why}", why=why) if why else "")
        elif last:
            hint = tr("上次联系 {date}", date=last)
        else:
            hint = tr("还没有联系记录")
        self.hint.setText(hint)

    def set_dirty(self, dirty: bool) -> None:
        p = self.person
        editable = p is not None and p.read_only_reason is None
        self.btn_save.setEnabled(dirty and editable)
        if p is None:
            text = ""
        elif not editable:
            text = tr("只读")
        else:
            text = tr("有未保存的修改") if dirty else tr("已保存")
        self.save_state.setText(text)
        self.save_state.setProperty("dirty", bool(dirty and editable))
        theme.repolish(self.save_state)

    # ------------------------------------------------------------ editing
    def binding(self, key: str) -> _Binding | None:
        return next((b for b in self._bindings if b.key == key), None)

    def _on_edited(self, *_a) -> None:
        if not self._loading:
            self._update_header()
            self._update_summary()
            self.edited.emit()

    def summary_rows(self) -> list[tuple[str, str]] | None:
        """(label, value) for every filled-in 资料 field, in the 资料 page's
        order and with unsaved edits; None when there is no frontmatter."""
        p = self.person
        if p is None or not p.doc.has_frontmatter:
            return None
        rows = []
        for b in self._bindings:
            if b.key in SUMMARY_SKIP or isinstance(b.widget, QLabel):
                continue      # QLabel: a verbatim multi-line value
            cur = b.current()
            values = [v.strip() for v in (_as_list(cur) if b.kind == LIST else [cur])]
            values = [v for v in values if v]
            if values:
                rows.append((field_label(b.key), tr("、").join(values)))
        return rows

    def _update_summary(self) -> None:
        self.summary.set_rows(self.summary_rows())

    def _on_body_changed(self) -> None:
        if not self._loading:
            self._body_touched = True
            self._refresh_tasks()
            self.edited.emit()

    def validate(self) -> list[str]:
        """Labels of fields that cannot be saved as they are."""
        bad = []
        for b in self._bindings:
            if not b.editable or b.unchanged():
                continue
            if b.kind == DATE and not valid_date_text(b.current()):
                bad.append(b.key)
            elif b.key in VALIDATORS and not all(VALIDATORS[b.key](v) for v in _as_list(b.current())):
                bad.append(b.key)
        return bad

    def problem_text(self, bad: list[str]) -> str:
        """One sentence per field that ``validate`` refused, for a dialog."""
        parts = []
        for key in bad:
            label = field_label(key)
            b = self.binding(key)
            if key in VALIDATORS and b is not None:
                wrong = [v for v in _as_list(b.current()) if not VALIDATORS[key](v)]
                parts.append(tr("{label}「{values}」{hint}", label=label,
                                values=tr("、").join(wrong), hint=tr(L.BAD_HINTS[key])))
            else:
                parts.append(tr("{label}要写成 YYYY-MM-DD 或留空", label=label))
        return tr("；").join(parts) + tr("。")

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
            if b.key in CONTACT_FIELDS and len(value) <= 1 and not isinstance(b.original, list):
                # One address stays a plain ``email: a@b.org`` line, as a
                # person would write it by hand; two or more become a list.
                value = value[0] if value else ""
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
        # A due (or overdue) next contact is done once you've been in touch.
        if self.person.clear_due_next_contact(day) is None:
            self.message.emit(tr("下次联系的写法特殊，没有自动清掉，请在文本编辑器里改。"))
        self.refresh()
        self.edited.emit()

    def record_gift(self, day: dt.date, item: str, occasion: str, reaction: str) -> None:
        self.flush()
        self.person.record_gift(day, item, occasion, reaction)
        self.refresh()
        self.edited.emit()

    # ----------------------------------------------------------- promises
    def _change_promises(self, index: int | None, change: Callable[[bodyops.Task | None], None]) -> bool:
        """Apply ``change`` to the notes and show the result in both places.

        Unsaved edits are kept: the notes text is copied into the Document
        first, and the form is not rebuilt, so a half-typed field stays as it
        is.  ``index`` is the promise's place in the panel; if the notes no
        longer hold that promise there, nothing changes."""
        p = self.person
        if p is None or p.read_only_reason:
            return False
        shown = list(self._tasks)
        self.flush()
        task = None
        if index is not None:
            fresh = p.tasks()
            if (not (0 <= index < len(shown)) or index >= len(fresh)
                    or (fresh[index].done, fresh[index].text) != (shown[index].done, shown[index].text)):
                self.message.emit(tr("笔记已改动，答应过的事已刷新，请再试一次。"))
                self._reload_body()
                return False
            task = fresh[index]
        try:
            change(task)
        except bodyops.LineMismatch:
            self.message.emit(tr("笔记已改动，答应过的事已刷新，请再试一次。"))
            self._reload_body()
            return False
        self._reload_body()
        self.edited.emit()
        return True

    def _reload_body(self) -> None:
        """Show the Document's body in the notes and the panel again."""
        self._loading = True
        try:
            self.body_edit.setPlainText(self.person.body)
            self._body_touched = False
            self._refresh_tasks(force=True)
            if self.btn_preview.isChecked():
                self._render_preview()
        finally:
            self._loading = False

    def toggle_task(self, index: int, done: bool) -> bool:
        return self._change_promises(index, lambda t: self.person.set_task(t, done))

    def add_task(self, text: str, due: dt.date | None = None) -> bool:
        if not text.strip():
            return False
        ok = self._change_promises(None, lambda _t: self.person.add_task(text, due))
        if ok:
            self.promises.reset_input()
        return ok

    def edit_task(self, index: int, text: str, due: dt.date | None = None) -> bool:
        if not text.strip():
            return False
        return self._change_promises(index, lambda t: self.person.edit_task(t, text, due))

    def delete_task(self, index: int) -> bool:
        return self._change_promises(index, lambda t: self.person.delete_task(t))

    # ------------------------------------------------------------ preview
    def _toggle_preview(self, on: bool) -> None:
        if on:
            self._render_preview()
            self.body_stack.setCurrentWidget(self.preview)
            self.btn_preview.setText(tr("编辑"))
        else:
            self.body_stack.setCurrentWidget(self.body_edit)
            self.btn_preview.setText(tr("预览"))

    def _render_preview(self) -> None:
        base = self.person.path.parent if self.person else None
        self.preview.show_markdown(self.body_edit.toPlainText(), base, root=base.parent if base else None)

    # ------------------------------------------------------------- banner
    def show_banner(self, text: str) -> None:
        self.banner.setText(text)
        self.banner.setVisible(True)

    def hide_banner(self) -> None:
        self.banner.setVisible(False)
