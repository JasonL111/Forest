"""Memory-only Capture review. Only the GUI thread owns the active library."""

import threading
from copy import deepcopy
from dataclasses import replace
from datetime import date

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QComboBox,
    QLineEdit,
    QCheckBox,
    QFrame,
)

from ..capture import plain
from ..i18n import tr
from ..llm.capture import Session, Capacity, identity
from ..vault import batch
from .labels import field_label
from .exchanges import type_label
from .storage import confirm


def label(text):
    w = QLabel(text)
    w.setTextFormat(Qt.TextFormat.PlainText)
    w.setWordWrap(True)
    return w


def button(layout, text, callback):
    w = QPushButton(text)
    w.clicked.connect(lambda: callback())
    layout.addWidget(w)
    return w


def line(layout):
    row = QHBoxLayout()
    layout.addLayout(row)
    return row


def title(c):
    names = dict(
        impression=tr("人物印象"),
        interests=tr("近期关注"),
        help=tr("我能提供的帮助"),
        expertise=tr("专长与资源"),
        introduction=tr("引荐"),
        interaction=tr("往来记录"),
        exchange=tr("人情往来"),
        mine=tr("我答应对方的"),
        theirs=tr("对方答应我的"),
        complete=tr("完成待办"),
        important=tr("重要日期"),
        remove=tr("删除资料"),
    )
    return names.get(c.op, field_label(c.key)) + (
        " · " + field_label(c.key) if c.op == "remove" else ""
    )


class Item:
    def __init__(self, layout, c, p, update):
        self.change = c
        self.editors = {}
        old = c.old(p)
        self.safe = not (old or c.uncertain or c.op == "remove")
        self.check = QCheckBox(title(c))
        self.check.setChecked(self.safe)
        layout.addWidget(self.check)
        if not self.safe:
            layout.addWidget(label(tr("存在冲突") if old else tr("待确认")))
        row = line(layout)
        if old:
            row.addWidget(label(tr("原有内容") + " · " + old))
        if c.op not in ("remove", "complete"):
            editor = QLineEdit(c.value)
            editor.setAccessibleName(tr("建议内容"))
            row.addWidget(editor)
            self.editors["value"] = editor
        elif not old:
            row.addWidget(label(c.value))
        if c.kind:
            layout.addWidget(label(type_label(c.kind)))
        if c.repeat:
            layout.addWidget(
                label(
                    dict(
                        once=tr("一次"),
                        weekly=tr("每周"),
                        monthly=tr("每月"),
                        yearly=tr("每年"),
                    )[c.repeat]
                )
            )
        for key, name in (
            ("day", tr("日期")),
            ("occasion", tr("场合")),
            ("amount", tr("金额")),
            ("note", tr("备注")),
        ):
            value = getattr(c, key)
            if (
                value
                or key == "day"
                and c.op in ("mine", "theirs")
                or key != "day"
                and c.op == "exchange"
            ):
                row = line(layout)
                row.addWidget(label(name))
                editor = QLineEdit(str(value or ""))
                editor.setAccessibleName(name)
                row.addWidget(editor)
                self.editors[key] = editor
        if c.defaulted:
            layout.addWidget(label(tr("未指定日期，默认今天")))
        layout.addWidget(label("“" + c.source + "”"))
        self.check.toggled.connect(update)
        for editor in self.editors.values():
            editor.textChanged.connect(update)

    def read(self, p):
        edits = {k: w.text().strip() for k, w in self.editors.items()}
        if "day" in edits:
            edits["day"] = date.fromisoformat(edits["day"]) if edits["day"] else None
        c = replace(self.change, **edits)
        c.validate(p)
        return c


class Card(QFrame):
    def __init__(self, page, m):
        super().__init__()
        self.setObjectName("Card")
        self.m = m
        self.items = []
        self.page = page
        layout = QVBoxLayout(self)
        self.inner = QWidget()
        toggle = button(
            layout,
            m.mention.replace("&", "&&"),
            lambda: self.inner.setVisible(toggle.isChecked()),
        )
        toggle.setCheckable(True)
        toggle.setChecked(True)
        layout.addWidget(self.inner)
        content = QVBoxLayout(self.inner)
        self.combo = QComboBox()
        self.combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.combo.addItem(tr("待确认"), None)
        self.combo.addItem(tr("新增人物"), "new")
        self.combo.addItem(tr("忽略此人"), "skip")
        for k in [*m.ids, *(k for k in page.people if k not in m.ids)]:
            info = " · ".join(filter(None, identity(page.people[k])))
            self.combo.addItem(tr("更新资料") + " · " + info, k)
        self.combo.setCurrentIndex(max(0, self.combo.findData(m.target)))
        content.addWidget(self.combo)
        self.create = QCheckBox(tr("新增人物"))
        self.create.toggled.connect(self.creation_changed)
        content.addWidget(self.create)
        self.name = QLineEdit(m.mention)
        self.name.setAccessibleName(tr("姓名"))
        self.name.textChanged.connect(page.summary)
        content.addWidget(self.name)
        self.container = content
        self.body = None
        self.render()
        self.combo.activated.connect(self.choose)

    def creation_changed(self, checked):
        if self.body:
            self.body.setEnabled(checked or self.m.target != "new")
        self.page.summary()

    def choose(self, index):
        target = self.combo.itemData(index)
        if target == self.m.target:
            return
        self.m.target = target
        self.m.changes = []
        self.render(ready=False)
        self.page.summary()
        if target and target != "skip":
            self.page.run(self)

    def render(self, ready=True):
        self.name.setVisible(self.m.target == "new")
        if self.body:
            self.body.hide()
            self.body.deleteLater()
        self.body = QWidget()
        self.container.addWidget(self.body)
        layout = QVBoxLayout(self.body)
        self.items = []
        new = self.m.target == "new" and ready
        self.create.setVisible(new)
        self.create.setChecked(new)
        if self.m.changes:
            row = line(layout)
            button(row, tr("全部选择"), lambda: self.select(True))
            button(row, tr("全部取消"), lambda: self.select(False))
            p = self.page.people.get(self.m.target)
            for c in sorted(self.m.changes, key=lambda c: c.op):
                self.items.append(Item(layout, c, p, self.page.summary))
        elif ready and self.m.target and self.m.target not in ("skip", "new"):
            layout.addWidget(label(tr("没有可归档的建议")))

    def select(self, on):
        if self.m.target == "new" and not self.create.isHidden():
            self.create.setChecked(on)
        for item in self.items:
            if not on or item.safe:
                item.check.setChecked(on)


class CapturePage(QWidget):
    result = Signal(object, object, object)
    referenced = Signal(object, str)

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.models = win.models
        self.stop = None
        self.waiting = False
        self.pending = None
        self.saving = False
        self.cards = []
        outer = QHBoxLayout(self)
        left = QVBoxLayout()
        right = QVBoxLayout()
        outer.addLayout(left, 2)
        outer.addLayout(right, 3)
        left.addWidget(label(tr("速记")))
        self.input = QPlainTextEdit()
        self.input.setPlaceholderText(
            tr("今天发生了什么？记下你遇见的人、聊过的事，或者任何值得记住的细节。")
        )
        left.addWidget(self.input, 1)
        self.counter = label("")
        left.addWidget(self.counter)
        self.model = label(self.models.status.text)
        left.addWidget(self.model)
        button(left, tr("模型管理"), win.show_model)
        self.status = label("")
        left.addWidget(self.status)
        row = line(left)
        button(row, tr("清空"), self.reset)
        self.analyze = button(row, tr("智能整理"), self.start)
        self.cancel = button(row, tr("取消"), self.invalidate)
        self.refs = QPlainTextEdit()
        self.refs.setReadOnly(True)
        self.refs.setMaximumHeight(110)
        self.refs.hide()
        button(
            left,
            tr("引用资料"),
            lambda: self.refs.setVisible(not self.refs.isVisible()),
        )
        left.addWidget(self.refs)
        row = line(right)
        button(row, tr("全部选择"), lambda: self.select(True))
        button(row, tr("全部取消"), lambda: self.select(False))
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        right.addWidget(self.scroll)
        self.count = label("")
        right.addWidget(self.count)
        self.save = button(right, tr("确认归档"), self.commit)
        self.accepted_text = ""
        self.input.textChanged.connect(self.input_changed)
        for key in ("Ctrl+Return", "Ctrl+Enter"):
            QShortcut(QKeySequence(key), self.input, activated=self.start)
        self.models.status_changed.connect(self.model_changed)
        self.result.connect(self.finished)
        self.referenced.connect(self.reference)
        self.invalidate()

    def input_changed(self):
        text = self.input.toPlainText()
        if len(text) > 2000:
            self.input.blockSignals(True)
            try:
                self.input.setPlainText(self.accepted_text)
                self.input.moveCursor(self.input.textCursor().MoveOperation.End)
            finally:
                self.input.blockSignals(False)
            self.invalidate()
            self.status.setText(tr("超过 2000 字，请缩短后再整理。"))
            return
        self.accepted_text = text
        self.invalidate()

    def reset(self):
        self.input.clear()
        self.input.document().clearUndoRedoStacks()
        self.invalidate()

    def invalidate(self):
        if self.stop:
            self.stop.set()
        self.stop = None
        self.waiting = False
        self.pending = None
        self.library = None
        self.people = {}
        self.cards = []
        self.refs.clear()
        self.scroll.setWidget(label(tr("整理后在此核对建议")))
        n = len(self.input.toPlainText())
        self.counter.setText(f"{n} / 2000")
        self.status.clear()
        self.busy(False)

    def busy(self, value):
        self.cancel.setVisible(value)
        self.scroll.setEnabled(not value)
        text = self.input.toPlainText()
        self.analyze.setEnabled(not value and bool(text.strip()) and len(text) <= 2000)
        if value:
            self.status.setText(tr("正在整理…"))
        self.summary()

    def start(self):
        if not self.analyze.isEnabled() or not self.win.library:
            return
        self.invalidate()
        if self.win.scan_errors:
            self.status.setText(tr("有资料无法读取，请检查资料库。"))
            return
        self.library = self.win.library
        self.refs.setPlainText(tr("用于匹配的资料共 {n} 份", n=len(self.win.people)))
        self.today = self.win.today()
        self.people = {
            f"p{i}": deepcopy(p) for i, p in enumerate(self.win.people.values())
        }
        self.run(None)

    def run(self, card):
        self.busy(True)
        if self.models.status.phase != "ready":
            m = self.models.current_model()
            if (
                not m.present
                or m.expected is None
                or self.models.status.phase == "stopping"
            ):
                self.status.setText(tr("请在模型管理中检查模型。"))
                self.busy(False)
                return
            self.waiting = True
            self.pending = card
            if not self.models.busy():
                self.models.start()
            return
        stop = self.stop = threading.Event()
        server = self.models.server
        session = Session(
            server.socket_path,
            server.key,
            self.models.running_ctx,
            stop,
            self.input.toPlainText(),
            self.today,
            self.people,
            lambda k: self.referenced.emit(stop, k),
        )
        match = card.m if card else None

        def work():
            try:
                if match:
                    data = session.detail(match)
                else:
                    data = session.discover()
                    for m in data:
                        if m.target:
                            m.changes = session.detail(m)
                error = ""
            except Capacity:
                data, error = None, tr("上下文不足，请缩短输入或调整模型。")
            except Exception:
                data, error = None, tr("整理失败")
            if not stop.is_set():
                self.result.emit(stop, card, (data, error))

        threading.Thread(target=work, daemon=True).start()

    def model_changed(self, status):
        self.model.setText(status.text)
        if self.stop and status.phase != "ready":
            self.invalidate()
            self.status.setText(tr("整理失败"))
        if self.waiting and status.phase in ("ready", "failed", "idle", "exited"):
            self.waiting = False
            if status.phase == "ready":
                self.run(self.pending)
            else:
                self.status.setText(tr("整理失败"))
                self.busy(False)

    def reference(self, stop, key):
        if stop is self.stop:
            self.refs.appendPlainText(
                " · ".join(filter(None, identity(self.people[key])))
            )

    def finished(self, stop, card, outcome):
        if stop is not self.stop:
            return
        self.stop = None
        self.pending = None
        data, error = outcome
        self.status.setText(error)
        if error and card:
            card.m.target = None
            card.combo.setCurrentIndex(0)
            card.render()
        if not error:
            if card:
                card.m.changes = data
                card.render()
            else:
                widget = QWidget()
                layout = QVBoxLayout(widget)
                self.cards = [Card(self, m) for m in data]
                for card in self.cards:
                    layout.addWidget(card)
                if not data:
                    layout.addWidget(label(tr("没有可归档的建议")))
                layout.addStretch()
                self.scroll.setWidget(widget)
        self.busy(False)

    def select(self, on):
        for card in self.cards:
            card.select(on)

    def groups(self):
        groups = []
        for card in self.cards:
            p = self.people.get(card.m.target)
            if not p and not card.create.isChecked():
                continue
            changes = [i.read(p) for i in card.items if i.check.isChecked()]
            if changes or card.create.isChecked():
                keys = [
                    c.key
                    for c in changes
                    if c.key and c.key not in ("phone", "email", "tags", "aliases")
                ]
                if (
                    len(set(keys)) != len(keys)
                    or p
                    and any(existing is p for existing, _, _ in groups)
                ):
                    raise ValueError
                groups.append((p, plain(card.name.text()) if not p else "", changes))
        return groups

    def summary(self):
        try:
            n = sum(len(changes) + int(p is None) for p, _, changes in self.groups())
            self.count.setText(tr("已选择 {n} 项", n=n))
        except ValueError:
            n = 0
            self.count.setText(tr("请检查所选内容和日期。"))
        self.save.setEnabled(bool(n) and self.scroll.isEnabled() and not self.saving)

    def commit(self):
        if self.saving or not self.save.isEnabled():
            return
        self.saving = True
        self.save.setEnabled(False)
        lib = self.library
        try:
            groups = self.groups()
            for p, _, changes in groups:
                for c in changes:
                    if c.op == "remove" and not confirm(
                        self,
                        tr("删除资料"),
                        f"{p.name} · {field_label(c.key)} · {c.value}",
                        tr("删除"),
                    ):
                        return
            if (
                lib is not self.library
                or lib is not self.win.library
                or self.win.current
            ):
                return
            batch.save(lib, groups)
            self.win._today_undo = None
            self.win.reminders_page.hide_undo()
            self.reset()
            self.win.rescan()
            self.status.setText(
                tr("归档成功")
                + " · "
                + tr(
                    "已选择 {n} 项",
                    n=sum(len(g[2]) + int(g[0] is None) for g in groups),
                )
            )
        except Exception:
            if lib is self.library:
                self.invalidate()
                self.status.setText(tr("归档失败，请检查资料库并重新整理。"))
        finally:
            self.saving = False
            self.summary()
