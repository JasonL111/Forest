"""The 答应过的事 card on the person page.

The promises themselves live in the notes, as ``- [ ]`` / ``- [x]`` lines
under 「答应过的事」.  This panel only shows them and asks for changes: it
emits a signal and the editor changes the notes, then hands the new list back
with ``set_tasks``.  So the panel and the notes can never disagree.
"""

from __future__ import annotations

import datetime as dt
from typing import Callable

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPainterPath, QPen, QShortcut
from PySide6.QtWidgets import (
    QAbstractButton, QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton, QSizePolicy,
    QToolButton, QVBoxLayout, QWidget,
)

from .. import reminders as rem
from ..i18n import tr, tr_noop
from ..vault.body import Task
from . import theme
from .widgets import DateEdit, valid_date_text

EMPTY_HINT = tr_noop("还没有。在下面写下答应对方的事，按回车就记上了。")
ADD_PLACEHOLDER = tr_noop("答应了什么？写好按回车")
DUE_PLACEHOLDER = tr_noop("截止日期（可不填）")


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


def _due_of(edit: DateEdit) -> dt.date | None:
    text = edit.text().strip()
    return dt.date.fromisoformat(text) if text else None


class Tick(QAbstractButton):
    """A round tick box: an empty ring while open, a filled circle with a
    check mark once kept."""

    SIZE = 18

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(self.SIZE + 4, self.SIZE + 4)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def sizeHint(self):
        return QSize(self.SIZE + 4, self.SIZE + 4)

    def paintEvent(self, _event) -> None:
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(2.75, 2.75, self.SIZE - 1.5, self.SIZE - 1.5)
        on = self.isChecked()
        hover = self.underMouse() and self.isEnabled()
        ring = QColor(t.accent if on or hover or self.hasFocus() else t.border)
        fill = QColor(t.accent if on else t.card)
        if not self.isEnabled():
            ring.setAlphaF(0.45)
            fill.setAlphaF(0.45 if on else 1.0)
        p.setPen(QPen(ring, 1.5))
        p.setBrush(fill)
        p.drawEllipse(r)
        if on:
            path = QPainterPath(QPointF(r.left() + r.width() * 0.28, r.top() + r.height() * 0.52))
            path.lineTo(QPointF(r.left() + r.width() * 0.44, r.top() + r.height() * 0.67))
            path.lineTo(QPointF(r.left() + r.width() * 0.72, r.top() + r.height() * 0.36))
            pen = QPen(QColor(t.accent_text), 1.8)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
        p.end()

    def enterEvent(self, event) -> None:
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self.update()
        super().leaveEvent(event)


class _Entry(QWidget):
    """A text box and an optional due date: the add row, and a row being edited."""

    submitted = Signal(str, object)      # text, due date (or None)
    cancelled = Signal()

    def __init__(self, placeholder: str, button: str, cancel: bool, parent=None):
        super().__init__(parent)
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        self.text = QLineEdit()
        self.text.setObjectName("PromiseInput")
        self.text.setPlaceholderText(placeholder)
        self.text.setAccessibleName(tr("答应的事"))
        self.due = DateEdit()
        self.due.setObjectName("PromiseDue")
        self.due.line.setPlaceholderText(tr(DUE_PLACEHOLDER))
        self.due.line.setAccessibleName(tr("截止日期"))
        self.due.line.setFixedWidth(158)
        self.btn = QPushButton(button)
        self.btn.setProperty("primary", True)
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        h.addWidget(self.text, 1)
        h.addWidget(self.due)
        h.addWidget(self.btn)
        self.btn_cancel = None
        if cancel:
            self.btn_cancel = QPushButton(tr("取消"))
            self.btn_cancel.setProperty("flat", True)
            self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_cancel.clicked.connect(self.cancelled)
            h.addWidget(self.btn_cancel)
        self.text.returnPressed.connect(self.submit)
        self.due.line.returnPressed.connect(self.submit)
        self.btn.clicked.connect(self.submit)
        self.text.textChanged.connect(self._update)
        self.due.changed.connect(self._update)
        esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        esc.activated.connect(self._escape)
        self._update()

    def ready(self) -> bool:
        return bool(self.text.text().strip()) and valid_date_text(self.due.text())

    def _update(self, *_a) -> None:
        self.btn.setEnabled(self.ready())

    def submit(self) -> None:
        if self.ready():
            self.submitted.emit(self.text.text().strip(), _due_of(self.due))

    def _escape(self) -> None:
        if self.btn_cancel is not None:
            self.cancelled.emit()
        else:
            self.clear()

    def set_values(self, text: str, due: dt.date | None) -> None:
        self.text.setText(text)
        self.due.setText(due.isoformat() if due else "")
        self._update()

    def clear(self) -> None:
        self.set_values("", None)


class _Row(QWidget):
    """One promise: a tick, its text, when it is due, and a ⋯ menu."""

    def __init__(self, task: Task, pill: tuple[str, str], parent=None):
        super().__init__(parent)
        self.task = task
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 4, 0, 4)
        h.setSpacing(10)
        self.check = Tick()
        self.check.setObjectName("PromiseCheck")
        self.check.setChecked(task.done)
        self.check.setAccessibleName(task.title)
        self.check.setToolTip(tr("标记为没做完") if task.done else tr("标记为做到了"))
        self.label = _label(task.title or task.text, "PromiseText")
        self.label.setProperty("done", task.done)
        self.label.setWordWrap(True)
        self.label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.label.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        self.label.setCursor(Qt.CursorShape.PointingHandCursor)
        if task.due is not None:
            self.label.setToolTip(tr("截止 {date}", date=task.due.isoformat()))
        self.pill = _label(pill[0], "Pill")
        self.pill.setProperty("tone", pill[1] or "plain")
        self.pill.setVisible(bool(pill[0]))
        self.menu_button = QToolButton()
        self.menu_button.setObjectName("RowMenu")
        self.menu_button.setText("⋯")
        self.menu_button.setToolTip(tr("编辑或删除"))
        self.menu_button.setAccessibleName(tr("编辑或删除"))
        self.menu_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.menu_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.menu = QMenu(self.menu_button)
        self.act_edit = self.menu.addAction(tr("编辑"))
        self.act_delete = self.menu.addAction(tr("删除"))
        self.menu_button.setMenu(self.menu)
        h.addWidget(self.check, 0, Qt.AlignmentFlag.AlignTop)
        h.addWidget(self.label, 1)
        h.addWidget(self.pill, 0, Qt.AlignmentFlag.AlignVCenter)
        h.addWidget(self.menu_button, 0, Qt.AlignmentFlag.AlignVCenter)
        self.on_double_click: Callable[[], None] = lambda: None

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.on_double_click()
        super().mouseDoubleClickEvent(event)


class PromisePanel(QWidget):
    """Promises with a tick each, plus a row to add one.

    Signals carry the promise's position in the list; the editor checks that
    the notes still hold the same promise there before it changes anything."""

    toggled = Signal(int, bool)
    added = Signal(str, object)            # text, due date or None
    edited = Signal(int, str, object)      # index, text, due date or None
    deleted = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("PromiseList")
        self.tasks: list[Task] = []
        self.rows: list[_Row] = []
        self.editing: int | None = None
        self._read_only = False
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 2, 0, 2)
        self.lay.setSpacing(0)
        self.list = QWidget()
        self.list_lay = QVBoxLayout(self.list)
        self.list_lay.setContentsMargins(0, 0, 0, 0)
        self.list_lay.setSpacing(0)
        self.empty = _label(tr(EMPTY_HINT), "Hint")
        self.empty.setWordWrap(True)
        self.empty.setContentsMargins(0, 6, 0, 6)
        self.add_line = _hairline()
        self.entry = _Entry(tr(ADD_PLACEHOLDER), tr("添加"), cancel=False)
        self.entry.setContentsMargins(0, 8, 0, 2)
        self.entry.submitted.connect(self._on_add)
        self.edit_entry: _Entry | None = None
        self.lay.addWidget(self.list)
        self.lay.addWidget(self.empty)
        self.lay.addWidget(self.add_line)
        self.lay.addWidget(self.entry)

    # ------------------------------------------------------------- content
    def set_tasks(self, tasks: list[Task], today: dt.date, due_days: int = rem.DEFAULT_DUE_DAYS) -> None:
        """Show ``tasks``; any row being edited goes back to plain text."""
        self.tasks = list(tasks)
        self.editing = None
        self.edit_entry = None
        while self.list_lay.count():
            w = self.list_lay.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.deleteLater()
        self.rows = []
        for i, t in enumerate(self.tasks):
            if i:
                self.list_lay.addWidget(_hairline())
            row = _Row(t, rem.promise_due(t, today, due_days))
            row.check.toggled.connect(lambda on, i=i: self.toggled.emit(i, on))
            row.act_edit.triggered.connect(lambda _c=False, i=i: self.start_edit(i))
            row.act_delete.triggered.connect(lambda _c=False, i=i: self.deleted.emit(i))
            row.on_double_click = lambda i=i: self.start_edit(i)
            self.list_lay.addWidget(row)
            self.rows.append(row)
        self.list.setVisible(bool(self.tasks))
        self.empty.setVisible(not self.tasks)
        self._apply_read_only()

    def set_read_only(self, ro: bool) -> None:
        self._read_only = ro
        self._apply_read_only()

    def _apply_read_only(self) -> None:
        ro = self._read_only
        for row in self.rows:
            row.check.setEnabled(not ro)
            row.menu_button.setVisible(not ro)
        self.add_line.setVisible(not ro)
        self.entry.setVisible(not ro)
        self.empty.setText(tr("还没有。") if ro else tr(EMPTY_HINT))

    def reset_input(self) -> None:
        self.entry.clear()

    # ------------------------------------------------------------- editing
    def _on_add(self, text: str, due) -> None:
        self.added.emit(text, due)

    def start_edit(self, index: int) -> None:
        """Swap the row at ``index`` for a text box and a due date."""
        if self._read_only or not (0 <= index < len(self.rows)):
            return
        if self.editing is not None:
            self.cancel_edit()
        row = self.rows[index]
        entry = _Entry(tr("答应了什么？"), tr("保存"), cancel=True)
        entry.setContentsMargins(0, 4, 0, 4)
        entry.set_values(row.task.title or row.task.text, row.task.due)
        entry.submitted.connect(lambda text, due, i=index: self.edited.emit(i, text, due))
        entry.cancelled.connect(self.cancel_edit)
        at = self.list_lay.indexOf(row)
        row.hide()
        self.list_lay.insertWidget(at + 1, entry)
        self.editing = index
        self.edit_entry = entry
        entry.text.setFocus()
        entry.text.selectAll()

    def cancel_edit(self) -> None:
        if self.editing is None or self.edit_entry is None:
            return
        entry = self.edit_entry
        self.rows[self.editing].show()
        self.list_lay.removeWidget(entry)
        entry.hide()
        entry.deleteLater()
        self.editing = None
        self.edit_entry = None
