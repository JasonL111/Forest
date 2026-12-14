"""Dialogs, behind one ``Prompter`` object so tests can answer them.

Every dialog has the same shape: a bold title, one line of explanation, the
fields in a rounded card, and the buttons at the bottom right with the main
action last and highlighted.
"""

from __future__ import annotations

from html import escape

import datetime as dt

from PySide6.QtCore import Qt, QUrl
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

from .. import mail
from ..vault.naming import is_valid_stem, suggest_stem
from . import avatars, pickers
from .editor import _Card
from .widgets import ChevronCombo, DateEdit


def _label(text: str, name: str) -> QLabel:
    lab = QLabel()
    lab.setTextFormat(Qt.TextFormat.PlainText)
    lab.setText(text)
    lab.setObjectName(name)
    lab.setWordWrap(True)
    return lab


class _Shell(QDialog):
    """Title, text, a body and a row of buttons."""

    def __init__(self, parent: QWidget | None, title: str, text: str = "", width: int = 420):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(width)
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(24, 22, 24, 20)
        self.v.setSpacing(10)
        self.v.addWidget(_label(title, "DialogTitle"))
        if text:
            self.v.addWidget(_label(text, "DialogText"))
        self.body = QVBoxLayout()
        self.body.setSpacing(8)
        self.v.addLayout(self.body)
        self.buttons = QHBoxLayout()
        self.buttons.setSpacing(8)
        self.buttons.addStretch(1)
        self.v.addSpacing(6)
        self.v.addLayout(self.buttons)

    def add_button(self, text: str, slot, primary: bool = False, danger: bool = False) -> QPushButton:
        b = QPushButton(text)
        b.setMinimumWidth(84)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        if primary:
            b.setProperty("primary", True)
            b.setDefault(True)
        else:
            b.setAutoDefault(False)
        if danger:
            b.setProperty("danger", True)
        b.clicked.connect(slot)
        self.buttons.addWidget(b)
        return b


class _FormDialog(_Shell):
    def __init__(self, parent: QWidget | None, title: str, text: str = "", action: str = "完成"):
        super().__init__(parent, title, text)
        self.card = _Card()
        self.body.addWidget(self.card)
        self.error = _label("", "DialogError")
        self.error.setVisible(False)
        self.body.addWidget(self.error)
        self.cancel_button = self.add_button("取消", self.reject)
        self.ok_button = self.add_button(action, self._try_accept, primary=True)

    def add_row(self, label: str, widget: QWidget) -> None:
        self.card.add_row(label, widget)

    def validate(self) -> str:
        return ""

    def _try_accept(self) -> None:
        msg = self.validate()
        if msg:
            self.error.setText(msg)
            self.error.setVisible(True)
        else:
            self.accept()


class ContactDialog(_FormDialog):
    """Log a contact. The date defaults to today and can be changed."""

    def __init__(self, parent, today: dt.date, occasion: str = ""):
        super().__init__(parent, "记一次联系", "会写在「往来记录」最上面，并把上次联系改成这一天。", "记下")
        self.date = DateEdit(self)
        self.date.setText(today.isoformat())
        self.occasion = QLineEdit(occasion, self)
        self.occasion.setPlaceholderText("微信、office hour、校友聚餐…")
        self.content = QLineEdit(self)
        self.content.setPlaceholderText("聊了什么")
        self.add_row("日期", self.date)
        self.add_row("场合", self.occasion)
        self.add_row("内容", self.content)
        (self.content if occasion else self.occasion).setFocus()

    def validate(self) -> str:
        if not self.date.text().strip() or not self.date.is_valid():
            return "日期要写成 YYYY-MM-DD"
        return ""

    def values(self):
        return (dt.date.fromisoformat(self.date.text().strip()), self.occasion.text(), self.content.text())


class MailDialog(_FormDialog):
    """Who the email goes to, and its subject, before the mail program opens."""

    def __init__(self, parent, addresses: list[str], subject: str, name: str = ""):
        who = f"{name} 的资料里" if name else "资料里"
        if not addresses:
            text = f"{who}没有邮箱。可以在这里填，也可以留空，到邮件程序里再填。"
        else:
            text = f"{who}有 {len(addresses)} 个邮箱，选一个或者改写。"
        super().__init__(parent, "准备发送", text + "forest 不会自己发出去，在邮件程序里检查后再发。",
                         "打开邮件程序")
        self.setMinimumWidth(480)
        self.to = ChevronCombo(self)
        self.to.setEditable(True)
        self.to.addItems(addresses)
        self.to.setCurrentIndex(0 if addresses else -1)
        self.to.lineEdit().setPlaceholderText("name@example.com")
        self.to.setMinimumWidth(260)
        self.subject = QLineEdit(subject, self)
        self.subject.setMaxLength(mail.MAX_SUBJECT)
        self.subject.setPlaceholderText("可以不填")
        self.subject.setCursorPosition(0)
        self.add_row("收件人", self.to)
        self.add_row("主题", self.subject)
        self.to.setFocus()

    def validate(self) -> str:
        _good, bad = mail.parse_addresses(self.to.currentText())
        if bad:
            return f"这个地址看起来不对：{bad[0][:60]}"
        return ""

    def values(self):
        return mail.parse_addresses(self.to.currentText())[0], " ".join(self.subject.text().split())


class ReminderSettingsDialog(_FormDialog):
    def __init__(self, parent, due_days: int, stale_days: int):
        super().__init__(parent, "提醒设置", "只影响「提醒」里怎么列，不改任何文件。", "完成")
        self.due = QSpinBox(self)
        self.due.setRange(0, 365)
        self.due.setValue(due_days)
        self.due.setSuffix(" 天")
        self.stale = QSpinBox(self)
        self.stale.setRange(1, 3650)
        self.stale.setValue(stale_days)
        self.stale.setSuffix(" 天")
        self.add_row("提前提醒", self.due)
        self.add_row("久未联系", self.stale)
        tip = _label("下次联系在几天之内就列出来；上次联系超过几天算久未联系。", "Hint")
        tip.setContentsMargins(18, 0, 0, 0)
        self.body.insertWidget(1, tip)

    def values(self):
        return self.due.value(), self.stale.value()


class GiftDialog(_FormDialog):
    def __init__(self, parent, today: dt.date):
        super().__init__(parent, "记一次送礼", "会加到「送礼记录」表格的最后一行。", "记下")
        self.date = DateEdit(self)
        self.date.setText(today.isoformat())
        self.item = QLineEdit(self)
        self.item.setPlaceholderText("送了什么")
        self.occasion = QLineEdit(self)
        self.occasion.setPlaceholderText("生日、拜访、节日…")
        self.reaction = QLineEdit(self)
        self.reaction.setPlaceholderText("对方的反应，可以留空")
        self.add_row("日期", self.date)
        self.add_row("礼物", self.item)
        self.add_row("场合", self.occasion)
        self.add_row("反应", self.reaction)
        self.item.setFocus()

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
        super().__init__(parent, "新建联系人",
                         "保存为 people/<文件名>.md，中文名请填拼音。", "创建")
        self._exists = exists
        self._stem_touched = False
        self.name = QLineEdit(self)
        self.name.setPlaceholderText("姓名")
        self.stem = QLineEdit(self)
        self.stem.setPlaceholderText("xiao-wang")
        self.name.textEdited.connect(self._suggest)
        self.stem.textEdited.connect(lambda _t: setattr(self, "_stem_touched", True))
        self.add_row("姓名", self.name)
        self.add_row("文件名", self.stem)
        self.name.setFocus()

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


class AddFieldDialog(_FormDialog):
    """Name and value of a new 资料 field.  ``check(name)`` says what is
    wrong with a name, or "" when it can be added."""

    def __init__(self, parent, check):
        from . import labels as L
        super().__init__(parent, L.ADD_FIELD_TITLE, L.ADD_FIELD_TEXT, L.ADD_FIELD_OK)
        self._check = check
        self.name = QLineEdit(self)
        self.name.setPlaceholderText("微信")
        self.value = QLineEdit(self)
        self.value.setPlaceholderText("未填写")
        self.add_row(L.ADD_FIELD_NAME, self.name)
        self.add_row(L.ADD_FIELD_VALUE, self.value)
        self.name.setFocus()

    def validate(self) -> str:
        return self._check(self.name.text())

    def values(self):
        return self.name.text().strip(), self.value.text().strip()


def human_size(n: int) -> str:
    if n >= 1000**3:
        return f"{n / 1000**3:.1f} GB"
    if n >= 1000**2:
        return f"{n / 1000**2:.0f} MB"
    return f"{n} 字节"


class TrustDialog(_FormDialog):
    """Trust a model file you put in the folder yourself."""

    def __init__(self, parent, name: str, size: int):
        super().__init__(parent, f"信任「{name}」？",
                         f"这个文件（{human_size(size)}）不是预设模型。forest 会算出它的 SHA-256 记下来，"
                         "以后每次启动都核对，文件变了就拒绝加载。下载页面上有官方的 SHA-256 的话，"
                         "贴在下面比对。模型可以读取选中的笔记，请检查草稿再发送。", "信任")
        self.official = QLineEdit(self)
        self.official.setPlaceholderText("可以留空")
        self.add_row("SHA-256", self.official)

    def validate(self) -> str:
        v = self.official.text().strip()
        if v and not (len(v) == 64 and all(c in "0123456789abcdefABCDEF" for c in v)):
            return "SHA-256 是 64 位十六进制，或者留空"
        return ""

    def values(self) -> str:
        return self.official.text().strip().lower()


class ChoiceDialog(_Shell):
    """A question with named answers.  ``exec_choice`` returns the chosen key."""

    def __init__(self, parent, title: str, text: str, choices: list[tuple[str, str, str]]):
        # choices: (key, label, kind) with kind "" / "primary" / "danger"; shown left to right
        super().__init__(parent, title, text, width=440)
        self.choice = "cancel"
        self.button_for: dict[str, QPushButton] = {}
        for key, label, kind in choices:
            b = self.add_button(label, lambda _=False, k=key: self._pick(k),
                                primary=kind == "primary", danger=kind == "danger")
            self.button_for[key] = b

    def _pick(self, key: str) -> None:
        self.choice = key
        self.accept()

    def exec_choice(self) -> str:
        self.exec()
        return self.choice


class UninstallDialog(_Shell):
    """List what forest put on this machine; remove it only on 卸载."""

    def __init__(self, parent, items, keep: list[tuple[str, str]]):
        super().__init__(parent, "卸载 forest？",
                         "下面是 forest 在这台电脑上放的东西。点「卸载」会把它们一起删掉，"
                         "删掉的模型要重新下载才能再用。删完 forest 会退出。", width=640)
        card = _Card()
        for it in items:
            card.add_row(it.label, _item_label(it))
        self.body.addWidget(card)
        self.body.addSpacing(4)
        self.body.addWidget(_label("不会动", "CardTitle"))
        kept = _Card()
        for label, text in keep:
            kept.add_row(label, _label(text, "ReminderDetail"))
        self.body.addWidget(kept)
        self.add_button("取消", self.reject, primary=True)
        self.remove_button = self.add_button("卸载", self.accept, danger=True)


def _item_label(it) -> QWidget:
    """Path on top, size or why it is kept underneath.  A long path breaks
    after a slash instead of being cut off; the full path is in the tooltip."""
    from ..uninstall import human_size
    tail = it.blocked or " · ".join(x for x in (human_size(it.size) if it.kind != "link" else "",
                                                it.detail) if x)
    box = QWidget()
    v = QVBoxLayout(box)
    v.setContentsMargins(0, 2, 0, 2)
    v.setSpacing(1)
    path = _label(str(it.path).replace("/", "/\u200b"), "UninstallPath")
    path.setToolTip("<qt>" + escape(str(it.path)) + "</qt>")
    v.addWidget(path)
    v.addWidget(_label(tail, "ReminderDetail"))
    return box


class CropDialog(_Shell):
    """Pick the round part of a photo to use as an avatar."""

    def __init__(self, parent, image):
        super().__init__(parent, "调整头像", "拖动照片调整位置，用滚轮或滑块缩放，圆圈里就是头像。")
        self.view = avatars.CropView(image, self)
        self.body.addWidget(self.view, 0, Qt.AlignmentFlag.AlignHCenter)
        self.slider = avatars.zoom_slider(self.view)
        self.body.addWidget(self.slider)
        self.add_button("取消", self.reject)
        self.add_button("用作头像", self.accept, primary=True)

    def result_image(self):
        return avatars.render(self.view.image, self.view.square())


class Prompter:
    """Real dialogs.  Tests replace this with an object that returns fixed answers."""

    def unsaved(self, parent, name: str) -> str:
        return ChoiceDialog(parent, f"保存对「{name}」的修改吗？", "不保存的话，这些修改会丢失。",
                            [("discard", "不保存", "danger"), ("cancel", "取消", ""),
                             ("save", "保存", "primary")]).exec_choice()

    def conflict(self, parent, name: str, reason: str) -> str:
        if reason == "deleted":
            text = "这个文件已经被删除或改名。为了安全，没有保存。你可以把这里的版本另存为一个新文件。"
            choices = [("cancel", "取消", ""), ("copy", "另存为副本", "primary")]
        else:
            text = "这个文件在别处被修改过。为了不覆盖那边的修改，没有保存。"
            choices = [("reload", "放弃我的修改", "danger"), ("diff", "查看差异", ""),
                       ("cancel", "取消", ""), ("copy", "另存为副本", "primary")]
        return ChoiceDialog(parent, f"「{name}」在别处被改过", text, choices).exec_choice()

    def show_diff(self, parent, title: str, text: str) -> None:
        dlg = _Shell(parent, title, "以 - 开头的行是磁盘上的版本，以 + 开头的是你这里的版本。", width=760)
        dlg.resize(780, 540)
        view = QPlainTextEdit(dlg)
        view.setObjectName("DiffView")
        view.setReadOnly(True)
        view.setPlainText(text or "（没有差异）")
        dlg.body.addWidget(view, 1)
        dlg.add_button("关闭", dlg.accept, primary=True)
        dlg.exec()

    def confirm_link(self, parent, url: str) -> bool:
        host = QUrl(url).host(QUrl.ComponentFormattingOption.FullyEncoded)
        target = f"目标主机：{host}\n" if host else ""
        return ChoiceDialog(parent, "打开这个链接？", f"{target}会用系统默认程序打开：\n{url}",
                            [("cancel", "取消", ""), ("open", "打开", "primary")]).exec_choice() == "open"

    def contact(self, parent, today: dt.date, occasion: str = ""):
        dlg = ContactDialog(parent, today, occasion)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def prepare_mail(self, parent, addresses: list[str], subject: str, name: str = ""):
        dlg = MailDialog(parent, addresses, subject, name)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def reminder_settings(self, parent, due_days: int, stale_days: int):
        dlg = ReminderSettingsDialog(parent, due_days, stale_days)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def gift(self, parent, today: dt.date):
        dlg = GiftDialog(parent, today)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def new_person(self, parent, exists):
        dlg = NewPersonDialog(parent, exists)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def add_field(self, parent, check):
        dlg = AddFieldDialog(parent, check)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def choose_library(self, parent, start: str) -> str | None:
        path = pickers.folder(parent, "选择库目录（里面有 people 文件夹的那个）", start)
        return path or None

    def info(self, parent, title: str, text: str) -> None:
        ChoiceDialog(parent, title, text, [("ok", "好", "primary")]).exec_choice()

    def confirm_download(self, parent, preset) -> bool:
        text = (f"约 {human_size(preset.size)}，从 Hugging Face 的 {preset.repo} 下载到本机的模型文件夹。"
                "下载完会核对 SHA-256，不对就删掉。")
        return ChoiceDialog(parent, f"下载 {preset.label}？", text,
                            [("cancel", "取消", ""), ("ok", "下载", "primary")]).exec_choice() == "ok"

    def trust_model(self, parent, name: str, size: int) -> str | None:
        dlg = TrustDialog(parent, name, size)
        return dlg.values() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def delete_model(self, parent, label: str, name: str, size: int, running: bool) -> bool:
        if label != name:
            text = f"会从模型文件夹里删掉 {name}，腾出 {human_size(size)}。以后要用，再点「下载」就行。"
        else:
            text = (f"会从模型文件夹里删掉你放进去的这个文件，腾出 {human_size(size)}，"
                    "记录的哈希也一起去掉。文件直接删除，不进回收站。")
        if running:
            text += "\n\n这个模型正在运行，会先把它停掉。"
        return ChoiceDialog(parent, f"删除 {label}？", text,
                            [("cancel", "取消", ""), ("delete", "删除", "danger")]).exec_choice() == "delete"

    def uninstall(self, parent, items, keep: list[tuple[str, str]]) -> bool:
        return UninstallDialog(parent, items, keep).exec() == QDialog.DialogCode.Accepted

    # ------------------------------------------------------------- avatars
    def choose_image(self, parent, start: str) -> str | None:
        names = {b"jpeg": "*.jpg *.jpeg *.JPG *.JPEG", b"png": "*.png *.PNG", b"webp": "*.webp *.WEBP"}
        pattern = " ".join(names[f] for f in avatars.readable_formats())
        path = pickers.open_file(parent, "选择头像图片", start, f"图片 ({pattern})")
        return path or None

    def crop_avatar(self, parent, image):
        dlg = CropDialog(parent, image)
        return dlg.result_image() if dlg.exec() == QDialog.DialogCode.Accepted else None

    def remove_avatar(self, parent, name: str) -> bool:
        return ChoiceDialog(parent, f"移除「{name}」的头像？",
                            "会删掉库里存的这张头像，改回显示名字的首字。你原来的照片文件不受影响。",
                            [("cancel", "取消", ""), ("remove", "移除", "danger")]).exec_choice() == "remove"
