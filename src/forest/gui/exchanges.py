"""The 人情往来 card on the person page.

Exchanges live in the notes, as rows of the 「人情往来」 table.  Like the
promises card, this panel only shows them and asks for changes: the editor
changes the notes and hands the new rows back with ``set_entries``.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QMenu, QPushButton, QSizePolicy, QToolButton,
    QVBoxLayout, QWidget,
)

from ..i18n import tr, tr_noop
from ..vault.body import EXCHANGE_TYPES, Exchange

TYPE_LABELS = dict(zip(EXCHANGE_TYPES, (
    tr_noop("送礼"), tr_noop("收礼"), tr_noop("请客"), tr_noop("受邀"), tr_noop("帮忙"), tr_noop("受助"),
)))
TYPE_TIPS = dict(zip(EXCHANGE_TYPES, (
    tr_noop("我送给对方的礼物"), tr_noop("对方送给我的礼物"), tr_noop("我请对方吃饭、喝茶等"),
    tr_noop("对方请我吃饭、喝茶等"), tr_noop("我帮了对方的忙"), tr_noop("对方帮了我的忙"),
)))
ITEM_HINTS = dict(zip(EXCHANGE_TYPES, (
    tr_noop("送了什么，比如：茶叶"), tr_noop("收到什么，比如：一本书"), tr_noop("请了什么，比如：晚餐"),
    tr_noop("对方请了什么，比如：午餐"), tr_noop("帮了什么忙，比如：改简历"),
    tr_noop("对方帮了什么，比如：引荐朋友"),
)))
EMPTY_HINT = tr_noop("还没有。送礼、收礼、请客、帮忙……都可以在这里记一笔。")
ADD = tr_noop("＋ 记一次往来")
SHOWN = 5          # newest rows shown before 「显示全部」


def type_label(kind: str) -> str:
    """The type as the interface shows it; a type written by hand as is."""
    return tr(TYPE_LABELS[kind]) if kind in TYPE_LABELS else kind


def type_tone(entry: Exchange) -> str:
    """Pill colour: what I gave, what I received, or neither."""
    if entry.given:
        return "soon"
    if entry.received:
        return "ready"
    return "neutral"


def _label(text: str, name: str, wrap: bool = False) -> QLabel:
    lab = QLabel()
    lab.setTextFormat(Qt.TextFormat.PlainText)
    lab.setText(text)
    lab.setObjectName(name)
    if wrap:
        lab.setWordWrap(True)
        lab.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    return lab


def _hairline() -> QFrame:
    f = QFrame()
    f.setObjectName("Hairline")
    f.setFrameShape(QFrame.Shape.NoFrame)
    return f


def row_texts(panel: "ExchangePanel") -> list[tuple[str, ...]]:
    """What each shown row says, cell by cell (for tests and screenshots)."""
    return [tuple(lab.text() for lab in cells) for cells in panel.row_labels]


class ExchangePanel(QWidget):
    """The newest exchanges as a small table, a ⋯ menu on each, and a way to
    record one.  Signals carry the row's place in ``entries`` (file order);
    the editor checks that the notes still hold that row before changing it."""

    add_requested = Signal()
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    COLUMNS = (tr_noop("日期"), tr_noop("类型"), tr_noop("内容"), tr_noop("场合"),
               tr_noop("金额"), tr_noop("备注"))
    AMOUNT = 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ExchangeList")
        self.entries: list[Exchange] = []
        self.shown: list[int] = []            # indexes into entries, top to bottom
        self.menu_buttons: list[QToolButton] = []
        self.heads: list[QLabel] = []
        self.row_labels: list[list[QLabel]] = []   # the cells of each shown row
        self.show_all = False
        self._read_only = False
        self.has_amounts = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        lay.setSpacing(0)
        self.table = QWidget()
        self.grid = QGridLayout(self.table)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(12)
        self.grid.setVerticalSpacing(0)
        self.empty = _label(tr(EMPTY_HINT), "Hint", wrap=True)
        self.empty.setContentsMargins(0, 6, 0, 6)
        self.foot_line = _hairline()
        foot = QWidget()
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(0, 6, 0, 0)
        fl.setSpacing(8)
        self.btn_add = QPushButton(tr(ADD))
        self.btn_add.setObjectName("AddExchange")
        self.btn_add.setProperty("flat", True)
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.clicked.connect(self.add_requested)
        self.btn_more = QPushButton()
        self.btn_more.setProperty("flat", True)
        self.btn_more.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_more.clicked.connect(self._toggle_all)
        fl.addWidget(self.btn_add)
        fl.addStretch(1)
        fl.addWidget(self.btn_more)
        self.foot = foot
        lay.addWidget(self.table)
        lay.addWidget(self.empty)
        lay.addWidget(self.foot_line)
        lay.addWidget(foot)

    # ------------------------------------------------------------- content
    def set_entries(self, entries: list[Exchange]) -> None:
        """Show ``entries`` (as written in the notes), newest first."""
        self.entries = list(entries)
        self._rebuild()

    def collapse(self) -> None:
        """Back to the newest rows only (for another person)."""
        self.show_all = False

    def _order(self) -> list[int]:
        """Newest first; undated rows after dated ones, later rows first."""
        def key(i: int):
            d = self.entries[i].day
            return (d is not None, d.toordinal() if d else 0, i)
        return sorted(range(len(self.entries)), key=key, reverse=True)

    def _clear(self) -> None:
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.deleteLater()
        for c in range(self.grid.columnCount()):
            self.grid.setColumnStretch(c, 0)

    def _rebuild(self) -> None:
        self._clear()
        self.menu_buttons = []
        self.heads = []
        self.row_labels = []
        order = self._order()
        self.shown = order if self.show_all else order[:SHOWN]
        self.has_amounts = any(e.amount for e in self.entries)
        columns = [c for k, c in enumerate(self.COLUMNS) if self.has_amounts or k != self.AMOUNT]
        menu_col = len(columns)
        for c, title in enumerate(columns):
            head = _label(tr(title), "ColumnHead")
            head.setContentsMargins(0, 2, 0, 6)
            self.grid.addWidget(head, 0, c)
            self.heads.append(head)
        row = 1
        for i in self.shown:
            e = self.entries[i]
            self.grid.addWidget(_hairline(), row, 0, 1, menu_col + 1)
            row += 1
            date = _label(e.date, "ExchangeDate")
            pill = _label(type_label(e.kind), "Pill")
            pill.setProperty("tone", type_tone(e))
            if e.kind in TYPE_TIPS:
                pill.setToolTip(tr(TYPE_TIPS[e.kind]))
            cells = [date, pill, _label(e.item, "ExchangeText", wrap=True),
                     _label(e.occasion, "ExchangeMeta", wrap=True)]
            if self.has_amounts:
                cells.append(_label(e.amount, "ExchangeMeta"))
            cells.append(_label(e.note, "ExchangeMeta", wrap=True))
            self.row_labels.append(cells)
            for c, w in enumerate(cells):
                if w is pill:       # the pill keeps its own height, centred in the row
                    self.grid.addWidget(w, row, c, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                else:
                    w.setContentsMargins(0, 8, 0, 8)
                    self.grid.addWidget(w, row, c, Qt.AlignmentFlag.AlignVCenter)
            btn = QToolButton()
            btn.setObjectName("RowMenu")
            btn.setText("⋯")
            btn.setToolTip(tr("编辑或删除"))
            btn.setAccessibleName(tr("编辑或删除：{item}", item=e.item))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            menu = QMenu(btn)
            menu.addAction(tr("编辑"), lambda i=i: self.edit_requested.emit(i))
            menu.addAction(tr("删除"), lambda i=i: self.delete_requested.emit(i))
            btn.setMenu(menu)
            self.grid.addWidget(btn, row, menu_col, Qt.AlignmentFlag.AlignVCenter)
            self.menu_buttons.append(btn)
            row += 1
        item_col = 2
        self.grid.setColumnStretch(item_col, 3)
        self.grid.setColumnStretch(item_col + 1, 2)
        self.grid.setColumnStretch(menu_col - 1, 3)
        self.table.setVisible(bool(self.entries))
        self.empty.setVisible(not self.entries)
        hidden = len(self.entries) - SHOWN
        self.btn_more.setVisible(hidden > 0)
        self.btn_more.setText(tr("收起") if self.show_all
                              else tr("显示全部 {n} 条", n=len(self.entries)))
        self._apply_read_only()

    def _toggle_all(self) -> None:
        self.show_all = not self.show_all
        self._rebuild()

    def set_read_only(self, ro: bool) -> None:
        self._read_only = ro
        self._apply_read_only()

    def _apply_read_only(self) -> None:
        ro = self._read_only
        for b in self.menu_buttons:
            b.setVisible(not ro)
        self.btn_add.setVisible(not ro)
        more = not self.btn_more.isHidden()
        self.foot_line.setVisible(not ro or more)
        self.foot.setVisible(not ro or more)
        self.empty.setText(tr("还没有。") if ro else tr(EMPTY_HINT))
