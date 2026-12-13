"""Sidebar list rows: avatar, name, one line of detail."""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath
from PySide6.QtWidgets import QStyle, QStyledItemDelegate, QStyleOptionViewItem

from . import theme

STEM_ROLE = Qt.ItemDataRole.UserRole
DETAIL_ROLE = Qt.ItemDataRole.UserRole + 1

ROW_HEIGHT = 54
AVATAR = 34


class PersonDelegate(QStyledItemDelegate):
    def __init__(self, parent=None, avatar=None):
        super().__init__(parent)
        self.avatar = avatar or (lambda stem: None)

    def sizeHint(self, option, index) -> QSize:
        return QSize(option.rect.width(), ROW_HEIGHT)

    def paint(self, p: QPainter, option: QStyleOptionViewItem, index) -> None:
        t = theme.current()
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(option.rect).adjusted(8, 2, -8, -2)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hover = bool(option.state & QStyle.StateFlag.State_MouseOver)
        if selected or hover:
            path = QPainterPath()
            path.addRoundedRect(r, 9, 9)
            bg = QColor(t.accent) if selected else QColor(t.field if not t.dark else t.chip)
            if hover and not selected:
                bg.setAlpha(180)
            p.fillPath(path, bg)

        name = index.data(Qt.ItemDataRole.DisplayRole) or ""
        stem = index.data(STEM_ROLE) or ""
        detail = index.data(DETAIL_ROLE) or ""
        a = QRectF(r.left() + 8, r.center().y() - AVATAR / 2, AVATAR, AVATAR)
        theme.paint_avatar(p, a, name, stem, self.avatar(stem))

        x = a.right() + 11
        w = r.right() - 10 - x
        base = QFont(option.font)
        name_font = QFont(base)
        name_font.setWeight(QFont.Weight.DemiBold)
        detail_font = QFont(base)
        detail_font.setPointSizeF(max(8.0, base.pointSizeF() - 1.5))
        fg = QColor(t.accent_text) if selected else QColor(t.text)
        sub = QColor(t.accent_text) if selected else QColor(t.secondary)
        if selected:
            sub.setAlpha(210)

        nm = QFontMetrics(name_font)
        dm = QFontMetrics(detail_font)
        if detail:
            total = nm.height() + 1 + dm.height()
            y = r.center().y() - total / 2
        else:
            y = r.center().y() - nm.height() / 2
        p.setFont(name_font)
        p.setPen(fg)
        p.drawText(QRectF(x, y, w, nm.height()), Qt.AlignmentFlag.AlignVCenter,
                   nm.elidedText(name, Qt.TextElideMode.ElideRight, int(w)))
        if detail:
            p.setFont(detail_font)
            p.setPen(sub)
            p.drawText(QRectF(x, y + nm.height() + 1, w, dm.height()), Qt.AlignmentFlag.AlignVCenter,
                       dm.elidedText(detail, Qt.TextElideMode.ElideRight, int(w)))
        p.restore()


def detail_line(person) -> str:
    role, org = person.field("role"), person.field("org")
    if role and org:
        return f"{role} · {org}"
    if role or org:
        return role or org
    return " · ".join(person.tags[:3])
