"""Library creation, privacy lock and local recycle bin."""
from __future__ import annotations

import datetime as dt
import os
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QTimer, Slot
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QHBoxLayout,
                               QInputDialog, QLabel, QLineEdit, QListWidget, QPushButton,
                               QVBoxLayout)

from .. import vaultcrypt as vc
from ..i18n import tr
from ..vault import Library, trash
from ..vault.encrypted import META, PrivateLibrary
from . import pickers
from .dialogs import ChoiceDialog

ERRORS = (OSError, ValueError, vc.VaultError, ImportError, RecursionError)


def confirm(parent, title, message, button):
    return ChoiceDialog(parent, title, message, [
        ("cancel", tr("取消"), "primary"), ("ok", button, "danger")
    ]).exec_choice() == "ok"


def password(parent, title, prompt=tr("请输入资料库密码")):
    value, ok = QInputDialog.getText(parent, title, prompt, QLineEdit.EchoMode.Password)
    return value if ok else None


def new_password(parent):
    value = password(parent, tr("设置密码"), tr("至少 12 个字符，建议使用密码管理器。忘记密码无法恢复。"))
    if value is None:
        return None
    if len(value) < vc.MIN_PASSPHRASE or not value.strip():
        parent.prompter.info(parent, tr("密码太短"), tr("请使用至少 12 个字符，不能全为空白。"))
        return None
    again = password(parent, tr("确认密码"), tr("请再输入一次新密码"))
    if again == value:
        return value
    if again is not None:
        parent.prompter.info(parent, tr("密码不一致"), tr("没有保存。"))
    return None


class IdleLock(QObject):
    """Suspend the UI (including nested dialogs) without discarding edits."""
    def __init__(self, window):
        super().__init__(window)
        self.win = window
        self.running = False
        self.enabled = False
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(10 * 60 * 1000)
        self.timer.timeout.connect(self.lock)
        try:
            from PySide6.QtDBus import QDBusConnection
            bus = QDBusConnection.sessionBus()
            for iface in ("org.freedesktop.ScreenSaver", "org.gnome.ScreenSaver"):
                bus.connect("", "", iface, "ActiveChanged", self, "1screen(bool)")
        except ImportError:
            pass

    def arm(self, enabled):
        app = QApplication.instance()
        app.removeEventFilter(self)
        self.timer.stop()
        self.enabled = enabled
        if enabled:
            app.installEventFilter(self)
            self.timer.start()

    def eventFilter(self, obj, event):
        if not self.running and event.type() in (
                QEvent.Type.KeyPress, QEvent.Type.MouseButtonPress, QEvent.Type.Wheel,
                QEvent.Type.TouchBegin, QEvent.Type.MouseMove):
            self.timer.start()
        return False

    @Slot(bool)
    def screen(self, active):
        if active:
            self.lock()

    @Slot()
    def lock(self):
        if self.running or not self.enabled:
            return
        self.running = True
        self.timer.stop()
        self.win._rescan_timer.stop()
        lib = self.win.library
        self.win.capture_page.reset()
        lib.lock()
        # Hide native surfaces without ending pending QDialog.exec() calls.
        windows = [w for w in QApplication.topLevelWidgets() if w.isVisible() and w.windowHandle()]
        for w in windows:
            w.windowHandle().hide()
        self.win.setWindowTitle(tr("forest · 已锁定"))
        self.win.assistant_page.reset()
        self.win.models.stop(wait=True)
        prompt = tr("资料库已锁定。请输入密码继续。")
        while True:
            secret = password(None, tr("forest · 已锁定"), prompt)
            if secret is None:
                if confirm(None, tr("退出 forest？"), tr("未保存的修改将丢失。取消可返回解锁。"), tr("退出")):
                    QApplication.exit(0)
                    return
                continue
            try:
                lib.resume(secret)
                break
            except ERRORS:
                prompt = tr("密码有误或资料库已改变，请重试。")
        self.win._update_title()
        for w in windows:
            try:
                if w.windowHandle():
                    w.show()
            except RuntimeError:
                pass  # A transient popup may already have been destroyed.
        self.running = False
        self.timer.start()


class StorageActions:
    def storage_menu(self, menu):
        menu.addAction(tr("新建标准库…"), lambda: self.new_library(False))
        menu.addAction(tr("新建加密库…"), lambda: self.new_library(True))
        self.act_convert = menu.addAction(tr("复制当前库为加密库…"), lambda: self.new_library(True, True))
        self.private_actions = [
            menu.addAction(tr("锁定加密库"), self.idle_lock.lock),
            menu.addAction(tr("修改加密库密码…"), self.change_password),
            menu.addAction(tr("导出明文 Markdown…"), self.export_plain),
        ]
        self.private_actions[0].setShortcut("Ctrl+L")

    @staticmethod
    def private_marker(root):
        return os.path.lexists(root / META)

    def unlock_private(self, root):
        secret = password(self, tr("打开加密库"))
        if secret is not None:
            try:
                return PrivateLibrary.unlock(root, secret)
            except ERRORS:
                self.prompter.info(self, tr("无法解锁"), tr("请检查密码、资料库完整性及 Argon2id 支持。"))

    def new_library(self, private, copy=False):
        if not self._confirm_leave():
            return
        if copy and not confirm(self, tr("复制到新的加密库？"),
                                tr("仅复制已保存的 people/ 和模板。回收站不复制，原库仍是明文。"), tr("复制")):
            return
        folder = pickers.folder(self, tr("选择独立的空目录"))
        if not folder:
            return
        dest = Path(folder)
        try:
            vc.check_destination(dest)
            if private:
                secret = new_password(self)
                if secret is None:
                    return
                source = self.library if copy else None
                lib = self.vault_prompts.run_busy(
                    self, tr("创建加密库"), tr("正在加密并核对文件…"),
                    lambda: PrivateLibrary.create(dest, secret, source))
            else:
                (dest / "people").mkdir(mode=0o700)
                lib = Library(dest)
        except ERRORS:
            self.prompter.info(self, tr("无法创建库"), tr("请使用独立空目录，检查权限、空间、隐藏文件、链接和加密支持。原库未删除。"))
            return
        self.activate_library(lib)
        if private:
            self.notify(tr("加密库已打开 · 闲置 10 分钟自动锁定 · Ctrl+L 立即锁定"), 12000)

    def change_password(self):
        old = password(self, tr("验证当前密码"))
        if old is None:
            return
        new = new_password(self)
        if new:
            try:
                self.library.change_password(old, new)
                self.notify(tr("已更新密码。此前的备份仍使用原密码。"))
            except ERRORS:
                self.prompter.info(self, tr("修改失败"), tr("请检查原密码和资料库状态。"))

    def export_plain(self):
        if self.editor.has_changes() and not self.save_current():
            return
        folder = pickers.folder(self, tr("选择空目录保存明文"))
        if folder and confirm(self, tr("导出未加密的资料？"), tr("将写出明文笔记、模板和附件，不含回收站。"), tr("导出明文")):
            try:
                self.library.export_plain(Path(folder))
                self.notify(tr("已导出明文资料，请妥善保管。"))
            except ERRORS:
                self.prompter.info(self, tr("未完成导出"), tr("请检查目标目录，可能已有部分明文写入。"))

    def move_to_trash(self):
        person = self.current
        if not person or not confirm(self, tr("移入回收站？"),
                tr("将移动当前笔记，保留附件和其他笔记中的引用。未保存的修改会先保存。"), tr("移入回收站")):
            return
        if self.current is not person:
            return
        if self.editor.has_changes() and not self.save_current():
            return
        if self.current is not person:
            return
        try:
            self.library.trash(person)
        except OSError:
            self.prompter.info(self, tr("移动失败"), tr("请检查文件是否变化、目录权限和回收站。不会改用永久删除。"))
            return
        self.current = None
        self.editor.set_person(None)
        self._watch_current()
        self._show_ext(False)
        self.assistant_page.reset()
        self.rescan()
        self.notify(tr("已移入回收站，可从「库 → 回收站」恢复。"))

    def open_trash(self):
        try:
            TrashDialog(self).exec()
        except OSError:
            self.prompter.info(self, tr("无法读取回收站"), tr("请检查目录和保留设置。"))
        self.rescan()


class TrashDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.lib = win.library
        self.setWindowTitle(tr("回收站"))
        self.resize(520, 370)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("到期的笔记将在下次打开库时永久删除。附件保留在原处。")))
        days = QComboBox()
        days.addItems([tr("保留 7 天"), tr("保留 30 天"), tr("保留 90 天"), tr("永久保留")])
        days.setCurrentIndex(trash.DAYS.index(self.lib.retention()))
        days.currentIndexChanged.connect(self.retention)
        layout.addWidget(days)
        self.list = QListWidget()
        layout.addWidget(self.list)
        row = QHBoxLayout()
        layout.addLayout(row)
        for label, fn in ((tr("恢复"), lambda: self.apply(True)), (tr("永久删除…"), lambda: self.apply(False)),
                          (tr("关闭"), self.accept)):
            button = QPushButton(label)
            button.clicked.connect(fn)
            row.addWidget(button)
        self.refresh()

    def refresh(self):
        self.items = sorted(self.lib.trashed(), key=lambda i: i.deleted, reverse=True)
        self.list.clear()
        for entry in self.items:
            stamp = dt.datetime.fromtimestamp(entry.deleted).strftime("%Y-%m-%d %H:%M")
            self.list.addItem(f"{stamp}    {entry.name}")

    def retention(self, index):
        try:
            self.lib.set_retention(trash.DAYS[index])
        except OSError:
            self.win.prompter.info(self, tr("设置失败"), tr("请检查权限或重新打开库。"))
            self.reject()

    def apply(self, restore):
        index = self.list.currentRow()
        if index < 0:
            return
        if not restore and not confirm(self, tr("永久删除所选笔记？"), tr("此操作无法撤销。"), tr("永久删除")):
            return
        try:
            self.lib.remove_entry(self.items[index], restore=restore)
            self.refresh()
        except FileExistsError:
            self.win.prompter.info(self, tr("未恢复"), tr("已有同名笔记。请先处理冲突，回收站中的版本仍保留。"))
        except OSError:
            self.win.prompter.info(self, tr("未完成"), tr("请重新打开库，检查文件完整性和目录权限。"))
