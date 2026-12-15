"""The 「今天」 page: the daily start, with everything handled in place.

The sections come from ``forest.today``.  Each row has its main action as a
button and the rest under ⋯; clicking the row itself opens the person.  The
page never writes anything: it emits ``act`` and the main window changes
the file, then shows the page again.
"""

from __future__ import annotations

from html import escape

import datetime as dt

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QCompleter, QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton,
    QScrollArea, QSizePolicy, QToolButton, QVBoxLayout, QWidget,
)

from .. import important_dates as dates
from .. import reminders as rem
from .. import today as td
from ..i18n import tr, tr_noop, trn
from ..vault.body import THEIRS, Task
from ..vault.person import CONTACT_EVERY, MAX_CONTACT_EVERY, Person
from . import exchanges as X
from . import theme
from .editor import _Card, _Segmented, _centered, _label, field_label

AVATAR = 32

# What a row can do.  ``act`` carries one of these, the row's item and,
# for SNOOZE, the chosen day (None: ask for one).
CONTACT, SNOOZE, SKIP, DONE, OPEN, QUICK = "contact", "snooze", "skip", "done", "open", "quick"
CANCEL, EXCHANGE = "cancel", "exchange"
QUICK_CONTACT, QUICK_TODO = "contact", "todo"

SECTION_TODAY = tr_noop("今天")
SECTION_UPCOMING = tr_noop("即将到来")
SECTION_TASKS = tr_noop("待办事项")
SECTION_QUIET = tr_noop("好久不见")
SECTION_RECENT = tr_noop("最近互动")
SECTION_QUICK = tr_noop("随手记录")

LABELS = {
    CONTACT: tr_noop("记录联系"),
    SNOOZE: tr_noop("推迟提醒"),
    SKIP: tr_noop("忽略本次"),
    DONE: tr_noop("标记完成"),
    OPEN: tr_noop("查看资料"),
    CANCEL: tr_noop("标为已取消"),
    EXCHANGE: tr_noop("记一次往来"),
}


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


def postpone_label(days: int) -> str:
    if days == 1:
        return tr("明天")
    if days == 7:
        return tr("一周后")
    if days == 30:
        return tr("一个月后")
    return trn("{n} 天后", days)


def every_text(every: int | None) -> str:
    return trn("每 {n} 天联系一次", every) if every else ""


class _Row(QFrame):
    """One item: avatar, what it is, a pill, the main action and ⋯.

    Clicking the row (not a button) opens the person."""

    clicked = Signal(str)
    act = Signal(str, object, object)        # action, item, day or None

    def __init__(self, person: Person, item, title: str, detail: str, pill: str = "",
                 tone: str = "", main: str | None = None, more: tuple[str, ...] = (),
                 snooze_after: dt.date | None = None, today: dt.date | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("ReminderRow")
        self.stem = person.stem
        self.person_name = person.name
        self.item = item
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

        read_only = bool(person.read_only_reason)
        if read_only:
            main, more = None, ()
        self.main_action = main
        self.button: QPushButton | None = None
        if main is not None:
            self.button = QPushButton(tr(LABELS[main]))
            self.button.setObjectName("RowAction")
            self.button.setCursor(Qt.CursorShape.PointingHandCursor)
            self.button.clicked.connect(lambda _=False: self.trigger(main))
            h.addWidget(self.button, 0, Qt.AlignmentFlag.AlignVCenter)

        self.menu_button = QToolButton()
        self.menu_button.setObjectName("RowMenu")
        self.menu_button.setText("⋯")
        self.menu_button.setToolTip(tr("更多操作"))
        self.menu_button.setAccessibleName(tr("更多操作"))
        self.menu_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.menu_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.menu = QMenu(self.menu_button)
        self.actions_shown: list[str] = []
        for key in more:
            if key == SNOOZE:
                sub = self.menu.addMenu(tr(LABELS[SNOOZE]))
                base = today or dt.date.today()
                for n in td.POSTPONE_DAYS:
                    day = base + dt.timedelta(days=n)
                    if snooze_after is not None and day <= snooze_after:
                        continue      # not later than it already is
                    a = sub.addAction(tr("{when}（{date}）", when=postpone_label(n),
                                         date=f"{day.month}/{day.day}"))
                    a.triggered.connect(lambda _c=False, d=day: self.trigger(SNOOZE, d))
                sub.addSeparator()
                a = sub.addAction(tr("选日期…"))
                a.triggered.connect(lambda _c=False: self.trigger(SNOOZE, None))
            else:
                if key == OPEN and self.actions_shown:
                    self.menu.addSeparator()
                a = self.menu.addAction(tr(LABELS[key]))
                a.triggered.connect(lambda _c=False, k=key: self.trigger(k))
            self.actions_shown.append(key)
        if OPEN not in more:
            if self.actions_shown:
                self.menu.addSeparator()
            a = self.menu.addAction(tr(LABELS[OPEN]))
            a.triggered.connect(lambda _c=False: self.trigger(OPEN))
            self.actions_shown.append(OPEN)
        self.menu_button.setMenu(self.menu)
        h.addWidget(self.menu_button, 0, Qt.AlignmentFlag.AlignVCenter)

    def trigger(self, action: str, day: dt.date | None = None) -> None:
        if action == OPEN:
            self.clicked.emit(self.stem)
        else:
            self.act.emit(action, self.item, day)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit(self.stem)
        super().mouseReleaseEvent(event)


class QuickNote(QWidget):
    """随手记录: a person, what kind of note, and the text."""

    submitted = Signal(str, str, str)        # stem, QUICK_CONTACT / QUICK_TODO, text

    def __init__(self, parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 6, 0, 6)
        v.setSpacing(8)
        top = QHBoxLayout()
        top.setSpacing(10)
        self.person = QComboBox()
        self.person.setObjectName("QuickPerson")
        self.person.setEditable(True)
        self.person.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.person.lineEdit().setPlaceholderText(tr("选择联系人"))
        self.person.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.person.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.person.completer().setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.person.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.kind = _Segmented([tr("记一次联系"), tr("记一条待办")])
        top.addWidget(self.person, 1)
        top.addWidget(self.kind, 0)
        v.addLayout(top)
        bottom = QHBoxLayout()
        bottom.setSpacing(10)
        self.text = QLineEdit()
        self.text.setObjectName("PromiseInput")
        self.text.returnPressed.connect(self.submit)
        self.button = QPushButton(tr("记下"))
        self.button.setProperty("primary", True)
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.clicked.connect(self.submit)
        bottom.addWidget(self.text, 1)
        bottom.addWidget(self.button, 0)
        v.addLayout(bottom)
        self.hint = _label("", "Hint")
        self.hint.setWordWrap(True)
        v.addWidget(self.hint)
        self.kind.group.idToggled.connect(lambda *_: self._update())
        self.person.currentTextChanged.connect(lambda *_: self._update())
        self.text.textChanged.connect(lambda *_: self._update())
        self._people: list[tuple[str, str]] = []
        self._update()

    def set_people(self, people: list[Person]) -> None:
        keep = self.person.currentText()
        self._people = sorted(((p.name, p.stem) for p in people if not p.read_only_reason),
                              key=lambda ns: ns[0].casefold())
        self.person.blockSignals(True)
        self.person.clear()
        for name, stem in self._people:
            self.person.addItem(name, stem)
        self.person.setCurrentIndex(-1)
        self.person.setEditText(keep)
        self.person.blockSignals(False)
        self._update()

    def kind_key(self) -> str:
        return QUICK_TODO if self.kind.group.checkedId() == 1 else QUICK_CONTACT

    def stem(self) -> str | None:
        text = self.person.currentText().strip()
        for name, stem in self._people:
            if text and (text == name or text == stem):
                return stem
        matches = [stem for name, stem in self._people if text and text.casefold() in name.casefold()]
        return matches[0] if len(matches) == 1 else None

    def _update(self) -> None:
        todo = self.kind_key() == QUICK_TODO
        self.text.setPlaceholderText(tr("要做什么？") if todo else tr("聊了什么？"))
        self.hint.setText(tr("记在这个人「待跟进事项」的「我答应对方的」里。") if todo else
                          tr("记在这个人的「往来记录」最上面，日期是今天。"))
        self.button.setEnabled(self.stem() is not None and bool(self.text.text().strip()))

    def submit(self) -> None:
        stem = self.stem()
        if stem is None or not self.text.text().strip():
            return
        self.submitted.emit(stem, self.kind_key(), self.text.text().strip())

    def clear(self) -> None:
        self.text.clear()
        self.person.setCurrentIndex(-1)
        self.person.setEditText("")


class TodayPage(QWidget):
    open_person = Signal(str)
    settings_requested = Signal()
    act = Signal(str, object, object)        # action, item, extra
    undo_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data: td.Today | None = None
        self.rows: list[_Row] = []
        self.avatar = lambda stem: None      # the person's own picture, if any

        self.title = _label(tr("今天"), "Display")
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

        # After an action: what was written, and a way to take it back.
        self.undo_bar = QFrame()
        self.undo_bar.setObjectName("UndoBar")
        ub = QHBoxLayout(self.undo_bar)
        ub.setContentsMargins(14, 6, 8, 6)
        self.undo_label = _label("", "UndoText")
        self.undo_label.setWordWrap(True)
        self.undo_button = QPushButton(tr("撤销"))
        self.undo_button.setProperty("flat", True)
        self.undo_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.undo_button.clicked.connect(self.undo_requested)
        ub.addWidget(self.undo_label, 1)
        ub.addWidget(self.undo_button, 0)
        self.undo_bar.hide()

        self.quick = QuickNote()
        self._quick_card: _Card | None = None
        self.quick.submitted.connect(lambda stem, kind, text: self.act.emit(QUICK, stem, (kind, text)))

        self.column = QWidget()
        self.column_lay = QVBoxLayout(self.column)
        self.column_lay.setContentsMargins(0, 0, 0, 28)
        self.column_lay.setSpacing(8)
        holder = QWidget()
        hv = QVBoxLayout(holder)
        hv.setContentsMargins(0, 0, 0, 0)
        hv.setSpacing(0)
        hv.addWidget(_centered(head))
        undo_wrap = QWidget()
        uw = QVBoxLayout(undo_wrap)
        uw.setContentsMargins(0, 8, 0, 0)
        uw.addWidget(self.undo_bar)
        hv.addWidget(_centered(undo_wrap))
        hv.addWidget(_centered(self.column))
        hv.addStretch(1)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setWidget(holder)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.scroll)

    # ------------------------------------------------------------- undo bar
    def show_undo(self, text: str, can_undo: bool = True) -> None:
        self.undo_label.setText(text)
        self.undo_button.setVisible(can_undo)
        self.undo_bar.show()

    def hide_undo(self) -> None:
        self.undo_bar.hide()

    # ------------------------------------------------------------- content
    def section_titles(self) -> list[str]:
        out = []
        for i in range(self.column_lay.count()):
            w = self.column_lay.itemAt(i).widget()
            if w is not None and w.objectName() == "CardTitle":
                out.append(w.text())
        return out

    def rows_in(self, title: str) -> list[_Row]:
        return [r for r in self.rows if r.property("section") == title]

    def _clear(self) -> None:
        while self.column_lay.count():
            item = self.column_lay.takeAt(0)
            w = item.widget()
            if w is self._quick_card:
                w.setParent(None)          # kept, with whatever is typed in it
            elif w is not None:
                w.hide()                   # gone now, not when Qt gets round to it
                w.deleteLater()
        self.rows = []

    def _title(self, title: str, count: int | None) -> None:
        text = tr(title) if count is None else f"{tr(title)}  {count}"
        head = _label(text, "CardTitle")
        head.setContentsMargins(18, 14, 0, 2)
        self.column_lay.addWidget(head)

    def _section(self, title: str, rows: list[_Row], empty: str, note: str = "") -> None:
        self._title(title, len(rows))
        if rows:
            card = _Card()
            for r in rows:
                image = self.avatar(r.stem)
                if image is not None:
                    r.avatar.setPixmap(theme.avatar_pixmap(r.person_name, r.stem, AVATAR, 2.0, image))
                r.setProperty("section", title)
                r.clicked.connect(self.open_person)
                r.act.connect(self.act)
                card.add_row(None, r, inset=18 + AVATAR + 12)
                self.rows.append(r)
            self.column_lay.addWidget(card)
        else:
            n = _label(empty, "Hint")
            n.setContentsMargins(18, 0, 0, 4)
            n.setWordWrap(True)
            self.column_lay.addWidget(n)
        if note:
            n = _label(note, "Hint")
            n.setContentsMargins(18, 2, 0, 0)
            n.setWordWrap(True)
            self.column_lay.addWidget(n)

    def show_today(self, data: td.Today, due_days: int, people: list[Person]) -> None:
        self.data = data
        today = data.today
        self._clear()
        self.subtitle.setText(tr("{date} · 下次联系提前 {due_days} 天列出",
                                 date=today.isoformat(), due_days=due_days))
        self._section(SECTION_TODAY, [self._contact_row(c, today) for c in data.contacts],
                      tr("今天没有要联系的人。"))
        self._section(SECTION_UPCOMING, [self._upcoming_row(u, today) for u in data.upcoming],
                      tr("这几天没有生日、重要日期或约好的联系。"))
        self._section(SECTION_TASKS, [self._task_row(p, t, today, due_days) for p, t in data.tasks],
                      tr("没有没做完的事。"))
        self._section(SECTION_QUIET, [self._contact_row(c, today) for c in data.quiet],
                      tr("没有超过联系频率的人。"),
                      tr("在资料里设好「联系频率」，超过这么多天没联系就会列在这里。")
                      if not data.quiet else "")
        self._section(SECTION_RECENT, [self._recent_row(r) for r in data.recent],
                      trn("最近 {n} 天没有联系记录。", td.RECENT_DAYS))
        self._title(SECTION_QUICK, None)
        if self._quick_card is None:
            card = _Card()
            card.add_row(None, self.quick)
            self._quick_card = card
        self.quick.set_people(people)
        self.column_lay.addWidget(self._quick_card)
        if data.bad_fields:
            self._bad_section(data.bad_fields)

    # ------------------------------------------------------------- rows
    def _contact_row(self, c: td.ContactItem, today: dt.date) -> _Row:
        more = (SNOOZE, SKIP, OPEN)
        if c.kind == td.PLANNED:
            pill, tone = due_text(c.days)
            detail = c.reason or tr("约在 {date}", date=c.date.isoformat())
        elif c.kind == td.CYCLE:
            if c.days == 0:
                pill, tone = tr("今天"), "today"
            else:
                pill, tone = trn("超出 {n} 天", -c.days), "overdue"
            detail = tr("上次联系 {date} · {every}", date=c.last.isoformat(), every=every_text(c.every))
        else:
            pill, tone = "", ""
            detail = tr("还没有联系记录 · {every}", every=every_text(c.every))
        return _Row(c.person, c, c.person.name, detail, pill, tone, CONTACT, more, today=today)

    def _upcoming_row(self, u: td.Upcoming, today: dt.date) -> _Row:
        pill, tone = due_text(u.days)
        when = f"{u.date.month}/{u.date.day}"
        if u.kind == td.PLANNED:
            title = u.person.name
            detail = tr("约好联系 · {reason}", reason=u.reason) if u.reason else tr("约好联系")
            return _Row(u.person, u, title, detail, pill, tone, CONTACT, (SNOOZE, SKIP, OPEN),
                        snooze_after=u.date, today=today)
        if u.kind == "birthday":
            title = tr("{name} 的生日", name=u.person.name)
            age = dates.age_on(dates.full_date(u.person.field("birthday")), u.date)
            detail = tr("{date} · 满 {n} 岁", date=when, n=age) if age else when
        else:
            title = u.title
            detail = f"{u.person.name} · {when}"
        return _Row(u.person, u, title, detail, pill, tone, DONE, (CONTACT, EXCHANGE, SKIP, OPEN), today=today)

    def _task_row(self, p: Person, t, today: dt.date, due_days: int) -> _Row:
        pill, tone = rem.promise_due(t, today, due_days)
        return _Row(p, (p, t), t.title or t.text, follow_up_detail(p, t), pill, tone, DONE, (SNOOZE, CANCEL, OPEN),
                    snooze_after=t.due, today=today)

    def _recent_row(self, r: td.Recent) -> _Row:
        pill = tr("今天") if r.days == 0 else trn("{n} 天前", r.days)
        if r.exchange is not None:
            detail = tr("{kind} · {item}", kind=X.type_label(r.exchange.kind), item=r.exchange.item)
        else:
            detail = r.entry or tr("上次联系 {date}", date=r.last.isoformat())
        return _Row(r.person, r, r.person.name, detail, pill, "neutral", None, (CONTACT, EXCHANGE, OPEN))

    def _bad_section(self, bad: list[tuple[Person, str]]) -> None:
        rows = [_Row(p, None, p.name,
                     (tr("{field}要写成 1 到 {max} 之间的天数", field=field_label(k), max=MAX_CONTACT_EVERY)
                      if k == CONTACT_EVERY else
                      tr("{field}的日期要写成 YYYY-MM-DD", field=field_label(k))))
                for p, k in bad]
        title = tr_noop("资料写法不对")
        self._title(title, len(rows))
        card = _Card()
        for r in rows:
            r.setProperty("section", title)
            r.clicked.connect(self.open_person)
            card.add_row(None, r, inset=18 + AVATAR + 12)
            self.rows.append(r)
        self.column_lay.addWidget(card)
        n = _label(tr("这些字段在「今天」里被跳过了，请在文本编辑器里改正。"), "Hint")
        n.setContentsMargins(18, 2, 0, 0)
        n.setWordWrap(True)
        self.column_lay.addWidget(n)
