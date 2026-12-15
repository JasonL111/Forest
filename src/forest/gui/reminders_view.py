"""The 提醒 page: who is due, who has gone quiet, and open follow-ups.

Everything here is computed from the files by ``forest.reminders``; no model
is involved.  The page only reads.  Clicking a row opens that person.
"""

from __future__ import annotations

from html import escape

import datetime as dt

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout,
    QWidget,
)

from .. import reminders as rem
from ..i18n import tr, trn
from ..vault.body import THEIRS, Task
from ..vault.person import CONTACT_EVERY, MAX_CONTACT_EVERY, Person
from . import theme
from .editor import _Card, _centered, _label, field_label
from .people import detail_line

AVATAR = 32


def due_text(days: int) -> tuple[str, str]:
    """Human wording for a due date and its tone (overdue, today, soon)."""
    if days < 0:
        return trn("过期 {n} 天", -days), "overdue"
    if days == 0:
        return tr("今天"), "today"
    if days == 1:
        return tr("明天"), "soon"
    return trn("{n} 天后", days), "soon"


def follow_up_detail(person: Person, task: Task) -> str:
    """Who owes whom: 「我答应 Lena」 or 「Lena 答应我」."""
    if task.direction == THEIRS:
        return tr("{name} 答应我", name=person.name)
    return tr("我答应 {name}", name=person.name)


class _Row(QFrame):
    """One person (or one promise) in a card.  Clicking it opens the person."""

    clicked = Signal(str)

    def __init__(self, person: Person, title: str, detail: str, pill: str = "",
                 tone: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("ReminderRow")
        self.stem = person.stem
        self.person_name = person.name
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("<qt>" + escape(tr("打开 {name}", name=person.name)) + "</qt>")
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 4, 0, 4)
        h.setSpacing(12)
        self.avatar = QLabel()
        self.avatar.setTextFormat(Qt.TextFormat.PlainText)
        self.avatar.setFixedSize(AVATAR, AVATAR)
        self.avatar.setPixmap(theme.avatar_pixmap(person.name, person.stem, AVATAR, 2.0))
        h.addWidget(self.avatar)
        text = QVBoxLayout()
        text.setSpacing(1)
        self.title = _label(title, "ReminderTitle")
        self.detail = _label(detail, "ReminderDetail")
        self.detail.setVisible(bool(detail))
        for lab in (self.title, self.detail):
            lab.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
            lab.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        text.addWidget(self.title)
        text.addWidget(self.detail)
        h.addLayout(text, 1)
        self.pill = _label(pill, "Pill")
        self.pill.setProperty("tone", tone or "plain")
        self.pill.setVisible(bool(pill))
        h.addWidget(self.pill, 0, Qt.AlignmentFlag.AlignVCenter)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit(self.stem)
        super().mouseReleaseEvent(event)


class RemindersPage(QWidget):
    open_person = Signal(str)
    settings_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data: rem.Reminders | None = None
        self.rows: list[_Row] = []
        self.avatar = lambda stem: None      # the person's own picture, if any

        self.title = _label(tr("提醒"), "Display")
        self.subtitle = _label("", "Subtitle")
        self.subtitle.setWordWrap(True)   # English runs longer
        self.btn_settings = QPushButton(tr("提醒设置…"))
        self.btn_settings.setProperty("flat", True)
        self.btn_settings.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_settings.clicked.connect(self.settings_requested)
        head = QWidget()
        hl = QHBoxLayout(head)
        hl.setContentsMargins(4, 28, 0, 4)
        tv = QVBoxLayout()
        tv.setSpacing(2)
        tv.addWidget(self.title)
        tv.addWidget(self.subtitle)
        hl.addLayout(tv, 1)
        hl.addWidget(self.btn_settings, 0, Qt.AlignmentFlag.AlignBottom)

        self.column = QWidget()
        self.column_lay = QVBoxLayout(self.column)
        self.column_lay.setContentsMargins(0, 0, 0, 28)
        self.column_lay.setSpacing(8)
        holder = QWidget()
        hv = QVBoxLayout(holder)
        hv.setContentsMargins(0, 0, 0, 0)
        hv.setSpacing(0)
        hv.addWidget(_centered(head))
        hv.addWidget(_centered(self.column))
        hv.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(holder)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)

    # ------------------------------------------------------------- content
    def section_titles(self) -> list[str]:
        out = []
        for i in range(self.column_lay.count()):
            w = self.column_lay.itemAt(i).widget()
            if w is not None and w.objectName() == "CardTitle":
                out.append(w.text())
        return out

    def _clear(self) -> None:
        while self.column_lay.count():
            item = self.column_lay.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        self.rows = []

    def _section(self, title: str, count: int, rows: list[_Row], note: str = "") -> None:
        head = _label(f"{title}  {count}", "CardTitle")
        head.setContentsMargins(18, 14, 0, 2)
        self.column_lay.addWidget(head)
        card = _Card()
        for r in rows:
            image = self.avatar(r.stem)
            if image is not None:
                r.avatar.setPixmap(theme.avatar_pixmap(r.person_name, r.stem, AVATAR, 2.0, image))
            r.clicked.connect(self.open_person)
            card.add_row(None, r, inset=18 + AVATAR + 12)
            self.rows.append(r)
        self.column_lay.addWidget(card)
        if note:
            n = _label(note, "Hint")
            n.setContentsMargins(18, 2, 0, 0)
            n.setWordWrap(True)
            self.column_lay.addWidget(n)

    def show_reminders(self, data: rem.Reminders, today: dt.date, due_days: int) -> None:
        self.data = data
        self._clear()
        self.subtitle.setText(tr("今天 {today} · 联系提前 {due_days} 天提醒", today=today.isoformat(), due_days=due_days))
        if not (data.due or data.stale or data.never or data.open_tasks or data.bad_dates or data.important):
            box = QWidget()
            bv = QVBoxLayout(box)
            bv.setContentsMargins(0, 80, 0, 0)
            t = _label(tr("都处理好了"), "EmptyTitle")
            s = _label(tr("没有到期的联系，也没有没做完的事。"), "EmptyText")
            for w in (t, s):
                w.setAlignment(Qt.AlignmentFlag.AlignCenter)
                bv.addWidget(w)
            self.column_lay.addWidget(box)
            return
        if data.due:
            rows = []
            for d in data.due:
                pill, tone = due_text(d.days)
                detail = d.reason or tr("约在 {date}", date=d.date.isoformat())
                rows.append(_Row(d.person, d.person.name, detail, pill, tone))
            self._section(tr("该联系了"), len(data.due), rows)
        if data.important:
            rows = [_Row(d.person, d.title, f"{d.person.name} · {d.date.isoformat()}",
                         *due_text(d.days)) for d in data.important]
            self._section(tr("重要日期"), len(data.important), rows)
        if data.open_tasks:
            rows = [_Row(p, t.title or t.text, follow_up_detail(p, t), *rem.promise_due(t, today, due_days))
                    for p, t in data.open_tasks]
            self._section(tr("待跟进事项"), len(data.open_tasks), rows)
        if data.stale:
            rows = [_Row(s.person, s.person.name,
                         tr("上次联系 {date} · {every}", date=s.last.isoformat(),
                            every=trn("每 {n} 天联系一次", s.every)),
                         trn("{n} 天", s.days))
                    for s in data.stale]
            self._section(tr("很久没联系"), len(data.stale), rows)
        if data.never:
            rows = [_Row(p, p.name, detail_line(p)) for p in data.never]
            self._section(tr("还没有联系记录"), len(data.never), rows,
                          tr("点开一个人，用「记一次互动」记下第一次联系。"))
        if data.bad_dates:
            rows = [_Row(p, p.name, (tr("{field}要写成 1 到 {max} 之间的天数", field=field_label(k),
                                         max=MAX_CONTACT_EVERY) if k == CONTACT_EVERY else
                                      tr("{field}的日期要写成 YYYY-MM-DD", field=field_label(k))), "", "")
                    for p, k in data.bad_dates]
            dates_only = all(k != CONTACT_EVERY for _, k in data.bad_dates)
            self._section(tr("日期写法不对") if dates_only else tr("资料写法不对"), len(data.bad_dates), rows,
                          tr("这些字段在提醒里被跳过了，请在文本编辑器里改正。"))
