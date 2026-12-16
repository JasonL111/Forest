"""Editor for one important date; all information stays in the local library."""

from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
)

from ..important_dates import MAX_LEAD, REPEATS, ImportantDate, full_date
from ..i18n import tr, tr_noop, trn
from .widgets import Stepper

REPEAT_LABELS = dict(zip(REPEATS, (
    tr_noop("不重复"), tr_noop("每周"), tr_noop("每月"), tr_noop("每年"),
)))


def lead_label(days: int) -> str:
    return trn("提前 {n} 天", days) if days else tr("当天提醒")


class DateDialog(QDialog):
    def __init__(self, parent, today, current: ImportantDate | None = None):
        super().__init__(parent)
        self.setWindowTitle(tr("编辑重要日期") if current else tr("添加重要日期"))
        self.entry = None
        layout = QFormLayout(self)
        self.title = QLineEdit(current.title if current else "")
        self.title.setMaxLength(120)
        self.title.setPlaceholderText(tr("如：生日、纪念日、忌日"))
        layout.addRow(tr("名称"), self.title)
        self.day = QLineEdit((current.date if current else today).isoformat())
        self.day.setPlaceholderText("YYYY-MM-DD")
        layout.addRow(tr("日期"), self.day)
        self.repeat = QComboBox()
        for repeat, label in REPEAT_LABELS.items():
            self.repeat.addItem(tr(label), repeat)
        self.repeat.setCurrentIndex(self.repeat.findData(current.repeat if current else "yearly"))
        layout.addRow(tr("重复频率"), self.repeat)
        self.lead = Stepper()
        self.lead.setRange(0, MAX_LEAD)
        self.lead.setValue(current.lead if current else 7)
        layout.addRow(tr("提前提醒（天）"), self.lead)
        self.error = QLabel(tr("请填写名称和有效的完整日期（YYYY-MM-DD）。"))
        self.error.setWordWrap(True)
        layout.addRow(self.error)
        self.error.hide()
        self.buttons = QDialogButtonBox()
        self.buttons.addButton(tr("确定"), QDialogButtonBox.ButtonRole.AcceptRole)
        self.buttons.addButton(tr("取消"), QDialogButtonBox.ButtonRole.RejectRole)
        self.buttons.accepted.connect(self._accept_date)
        self.buttons.rejected.connect(self.reject)
        layout.addRow(self.buttons)
        self.title.setFocus()

    def _accept_date(self):
        title = self.title.text().strip()
        date = full_date(self.day.text())
        if not title or not title.isprintable() or date is None:
            self.error.show()
            return
        self.entry = ImportantDate(title, date, self.repeat.currentData(), self.lead.value())
        self.accept()
