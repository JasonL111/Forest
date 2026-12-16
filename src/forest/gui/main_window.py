"""Main window: library, people list with search and tag filter, editor."""

from __future__ import annotations

from html import escape

import datetime as dt
import difflib
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QEvent, QFileSystemWatcher, QPointF, QRectF, QStandardPaths, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QColor, QKeySequence, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMenu, QPushButton, QSplitter, QStackedWidget, QVBoxLayout, QWidget,
)

from .. import today as today_mod
from .. import settings as settings_mod
from .. import bundle, relaunch, uninstall
from .. import vaultcrypt
from .. import contacts_import
from .. import i18n
from ..i18n import tr, tr_noop, trn
from ..search.filter import all_tags, filter_people
from ..vault import ConflictError, Library, ReadOnlyError
from ..vault.frontmatter import Document, FrontmatterError
from .storage import StorageActions, IdleLock, confirm
from .capture_page import CapturePage
from ..vault import batch
from ..vault import trash
from ..vault.body import CANCELLED, BodyError
from ..vault.person import BadField, Person
from .dialogs import Prompter
from . import import_dialog
from .avatars import AvatarError, AvatarStore, encode, load_source
from . import theme
from .editor import PersonEditor
from .people import DETAIL_ROLE, STEM_ROLE, PersonDelegate, detail_line
from . import today_view as tv
from .today_view import TodayPage
from .llm_control import ModelController
from .model_page import ModelPage
from .vault_dialogs import VaultPrompter
from .assistant import AssistantController
from .assistant_page import AssistantPage

ALL_TAGS = tr_noop("全部标签")


IMPORT_ERRORS = {
    "unreadable": tr_noop("打不开这个文件，请检查权限。"),
    "not-file": tr_noop("这不是一个普通文件。"),
    "too-large": tr_noop("文件太大了（最多 64 MB）。"),
    "encoding": tr_noop("读不出文件的文字编码。请另存为 UTF-8 再试。"),
    "format": tr_noop("这不像是通讯录导出的 vCard 或 CSV 文件，或者文件已损坏（比如引号没有配对）。"),
    "empty": tr_noop("文件里没有可导入的联系人。"),
}


def _breakable(path: Path) -> str:
    """A path that a word-wrapped label may break after each "/"."""
    return str(path).replace("/", "/\u200b")


def not_a_library_text(lib: Library) -> str:
    """Why ``lib.root`` cannot be opened, for the 不是库目录 message."""
    root, people = lib.root, lib.people_dir
    where = tr("你选的是：{root}", root=_breakable(root))
    if not root.is_dir():
        return tr("找不到这个文件夹，可能已经被移走或删掉了。\n\n{where}", where=where)
    if people.is_symlink():
        return (tr("这里的 people 是软链接。为了不读到库以外的文件，forest 只打开真实的 people 文件夹。请把它换成真正的文件夹再打开。\n\n{where}", where=where))
    if people.exists() and not people.is_dir():
        return tr("这里的 people 不是文件夹。\n\n{where}", where=where)
    return tr("请选择里面有 people 文件夹的那个目录。\n\n{where}", where=where)


def _label(text: str, name: str) -> QLabel:
    lab = QLabel()
    lab.setTextFormat(Qt.TextFormat.PlainText)
    lab.setText(text)
    lab.setObjectName(name)
    return lab


class _NavIcon(QWidget):
    """Draw at the active scale and palette, including after appearance changes."""

    def __init__(self, symbol: str):
        super().__init__()
        self.symbol = symbol
        self.setFixedSize(22, 22)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(theme.current().text), 1.55)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        if self.symbol == "capture":
            path = QPainterPath(QPointF(12, 4))
            path.lineTo(6, 4)
            path.quadTo(3, 4, 3, 7)
            path.lineTo(3, 16)
            path.quadTo(3, 19, 6, 19)
            path.lineTo(15, 19)
            path.quadTo(18, 19, 18, 16)
            path.lineTo(18, 10)
            p.drawPath(path)
            p.drawPolygon([QPointF(8, 14), QPointF(9, 11), QPointF(17, 3),
                           QPointF(19, 5), QPointF(11, 13)])
        elif self.symbol == "chat":
            path = QPainterPath(QPointF(7, 16))
            path.cubicTo(0, 13, 1, 4, 11, 4)
            path.cubicTo(23, 4, 23, 17, 11, 17)
            path.lineTo(6, 19)
            path.closeSubpath()
            p.drawPath(path)
            for x in (7, 11, 15):
                p.drawPoint(QPointF(x, 10.5))
        else:
            p.drawRoundedRect(QRectF(3, 4, 16, 15), 3, 3)
            p.drawLine(3, 9, 19, 9)
            for x in (7, 15):
                p.drawLine(x, 2, x, 6)
            p.drawPolyline([QPointF(8, 13), QPointF(10, 15), QPointF(14, 11.5)])
        p.end()


class NavRow(QPushButton):
    """A sidebar entry with a count on the right, like a smart list."""

    def __init__(self, text: str, parent=None, icon: str = "check"):
        super().__init__(parent)
        self.setAccessibleName(text)
        self.setObjectName("NavRow")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        h = QHBoxLayout(self)
        h.setContentsMargins(10, 0, 12, 0)
        h.setSpacing(9)
        self.text_label = _label(text, "NavText")
        self.badge = _label("", "NavBadge")
        h.addWidget(_NavIcon(icon))
        h.addWidget(self.text_label)
        h.addStretch(1)
        h.addWidget(self.badge)
        self.toggled.connect(self._restyle)
        self._restyle()

    def set_count(self, n: int) -> None:
        self.badge.setText(str(n) if n else "")

    def _restyle(self, *_):
        on = self.isChecked()
        for w in (self.text_label, self.badge):
            w.setProperty("on", on)
            w.style().unpolish(w)
            w.style().polish(w)


class MainWindow(StorageActions, QMainWindow):
    def __init__(self, settings: settings_mod.Settings, settings_path: Path | None = None,
                 prompter: Prompter | None = None,
                 today: Callable[[], dt.date] = dt.date.today):
        super().__init__()
        self.settings = settings
        self.settings_path = settings_path
        self.prompter = prompter or Prompter()
        self.vault_prompts = VaultPrompter()      # encrypted export / import dialogs
        self.today = today
        # 设置 › 界面语言 › 现在重启: the command to run after this window has
        # closed (read by __main__), and where it comes from (tests replace it).
        self.restart_command: list[str] | None = None
        self.relaunch_command: Callable[[], list[str] | None] = relaunch.command
        self.library: Library | None = None
        self.people: dict[str, Person] = {}
        self.scan_errors: list[tuple[Path, str]] = []
        self.current: Person | None = None
        self._switching = False
        self.view = "reminders"           # what to show when nobody is selected (今天)
        self.reminders: today_mod.Today | None = None
        # The last change made from 今天, so it can be taken back:
        # (path, the bytes before, the hash of what was written).
        self._today_undo: tuple[Path, bytes, str] | None = None
        self._reminders_day: dt.date | None = None
        self.appimage: Path | None = bundle.appimage()   # the AppImage file, when run from one

        self.setWindowTitle("Forest")
        self.resize(1200, 800)

        # ---- sidebar: 提醒 and 助手, then the 联系人 group (title, search, tag filter, list)
        self.search = QLineEdit()
        self.search.setObjectName("SearchField")
        self.search.setPlaceholderText(tr("搜索"))
        self.search.setToolTip(tr("匹配姓名、别名、文件名和正文"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._refill_list)
        self.tag_filter = QComboBox()
        self.tag_filter.setObjectName("TagFilter")
        self.tag_filter.addItem(tr(ALL_TAGS))
        self.tag_filter.currentIndexChanged.connect(self._refill_list)
        self.list = QListWidget()
        self.list.setObjectName("PeopleList")
        self.avatars = AvatarStore()
        self.list.setItemDelegate(PersonDelegate(self.list, avatar=self.avatars.image))
        self.list.setMouseTracking(True)
        self.list.setUniformItemSizes(True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.currentItemChanged.connect(self._on_select)
        self.count_label = _label("", "SidebarFooter")
        self.btn_add = QPushButton("+")
        self.btn_add.setObjectName("AddButton")
        self.btn_add.setToolTip(tr("新建联系人"))
        self.btn_add.setAccessibleName(self.btn_add.toolTip())
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.clicked.connect(self.action_new_person)
        self.sidebar_title = _label(tr("联系人"), "SidebarTitle")
        self.nav_reminders = NavRow(tr("今天"))
        self.nav_reminders.setToolTip(tr("今天要联系的人、即将到来的日子和待办事项"))
        self.nav_reminders.clicked.connect(lambda _=False: self.show_reminders())
        self.models = ModelController(self.settings, self.prompter, lambda: self,
                                      save_settings=self._save_settings)
        self.assistant = AssistantController(self.models)
        self._assistant_autostarted = False
        self._uninstalled = False
        self.nav_capture = NavRow(tr("速记"), icon="capture")
        self.nav_capture.clicked.connect(lambda: self.show_capture())
        self.nav_assistant = NavRow(tr("助手"), icon="chat")
        self.nav_assistant.setToolTip(tr("根据笔记问答、起草消息、想想下次聊什么"))
        self.nav_assistant.clicked.connect(lambda _=False: self.show_assistant())

        left = QWidget()
        left.setObjectName("Sidebar")
        left.setMinimumWidth(240)
        left.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(12, 16, 12, 10)
        ll.setSpacing(8)
        # 今天 and 助手 are pages of their own, so they sit above the 联系人
        # group; everything under the 联系人 heading is about contacts.
        ll.addWidget(self.nav_reminders)
        ll.addWidget(self.nav_capture)
        ll.addWidget(self.nav_assistant)
        ll.addSpacing(12)
        head = QHBoxLayout()
        head.setContentsMargins(6, 0, 0, 0)
        head.addWidget(self.sidebar_title)
        head.addStretch(1)
        head.addWidget(self.btn_add)
        ll.addLayout(head)
        ll.addWidget(self.search)
        ll.addWidget(self.tag_filter)
        ll.addWidget(self.list, 1)
        foot = QHBoxLayout()
        foot.setContentsMargins(8, 0, 0, 0)
        foot.addWidget(self.count_label)
        foot.addStretch(1)
        self.notice_label = _label("", "SidebarFooter")
        foot.addWidget(self.notice_label)
        ll.addLayout(foot)

        # ---- content: external-change bar + person page, or an empty state
        self.ext_bar = QFrame()
        self.ext_bar.setObjectName("Banner")
        eb = QHBoxLayout(self.ext_bar)
        eb.setContentsMargins(14, 6, 8, 6)
        self.ext_label = QLabel(tr("这个文件在别处被修改了。"))
        self.ext_reload = QPushButton(tr("重新加载"))
        self.ext_reload.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ext_reload.clicked.connect(self.reload_current)
        eb.addWidget(self.ext_label, 1)
        eb.addWidget(self.ext_reload)
        self.ext_bar.hide()
        ext_wrap = QWidget()
        ew = QVBoxLayout(ext_wrap)
        ew.setContentsMargins(28, 14, 28, 0)
        ew.addWidget(self.ext_bar)

        self.editor = PersonEditor(confirm_link=lambda url: self.prompter.confirm_link(self, url),
                                   today=today)
        self.editor.due_days = lambda: self.settings.due_days
        self.editor.edited.connect(self._update_title)
        self.editor.message.connect(lambda m: self.notify(m, 8000))
        self.editor.btn_contact.clicked.connect(self.action_contact)
        self.editor.btn_exchange.clicked.connect(self.action_exchange)
        self.editor.exchange_edit_requested.connect(self.action_edit_exchange)
        self.editor.btn_save.clicked.connect(self.save_current)
        self.editor.btn_delete.clicked.connect(self.move_to_trash)
        self.editor.avatar_image = self.avatars.image
        self.editor.avatar_clicked.connect(self._avatar_menu)
        self.editor.add_field_requested.connect(self.action_add_field)

        self.empty = QWidget()
        ev = QVBoxLayout(self.empty)
        ev.addStretch(1)
        self.empty_title = _label("", "EmptyTitle")
        self.empty_text = _label("", "EmptyText")
        self.empty_button = QPushButton(tr("打开库…"))
        self.empty_button.setProperty("primary", True)
        self.empty_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.empty_button.clicked.connect(self.action_open_library)
        for w in (self.empty_title, self.empty_text):
            w.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ev.addWidget(w)
        ev.addSpacing(10)
        ev.addWidget(self.empty_button, 0, Qt.AlignmentFlag.AlignHCenter)
        ev.addStretch(2)

        self.reminders_page = TodayPage()
        self.reminders_page.avatar = self.avatars.image
        self.reminders_page.open_person.connect(self.open_person)
        self.reminders_page.settings_requested.connect(self.action_reminder_settings)
        self.reminders_page.act.connect(self.today_action)
        self.reminders_page.undo_requested.connect(self.undo_today)

        self.content = QStackedWidget()
        self.content.addWidget(self.empty)
        self.content.addWidget(self.editor)
        self.content.addWidget(self.reminders_page)
        self.model_page = ModelPage(self.models)
        self.content.addWidget(self.model_page)
        self.assistant_page = AssistantPage(self.assistant, self.models, prompter=self.prompter)
        self.assistant_page.open_model_page.connect(self.show_model)
        self.assistant_page.record_contact.connect(self.log_contact_from_assistant)
        self.content.addWidget(self.assistant_page)
        self.capture_page = CapturePage(self)
        self.content.addWidget(self.capture_page)
        right = QWidget()
        right.setObjectName("Content")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)
        rl.addWidget(ext_wrap)
        rl.addWidget(self.content, 1)
        self.ext_wrap = ext_wrap
        ext_wrap.setVisible(False)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        split.setHandleWidth(1)
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([270, 1010])
        self.setCentralWidget(split)
        self.statusBar().hide()
        self._notice_timer = QTimer(self)
        self._notice_timer.setSingleShot(True)
        self._notice_timer.timeout.connect(lambda: self.notice_label.setText(""))

        self.watcher = QFileSystemWatcher(self)
        self.watcher.directoryChanged.connect(self._on_dir_changed)
        self.watcher.fileChanged.connect(lambda _p: self.check_external())
        self._rescan_timer = QTimer(self)
        self._rescan_timer.setSingleShot(True)
        self._rescan_timer.setInterval(300)
        self._rescan_timer.timeout.connect(self.rescan)
        self._calendar_timer = QTimer(self)
        self._calendar_timer.setInterval(60_000)
        self._calendar_timer.timeout.connect(self._check_calendar_day)
        self._calendar_timer.start()

        self.idle_lock = IdleLock(self)
        self._build_menu()
        self._update_title()

    # ---------------------------------------------------------------- menu
    def _build_menu(self) -> None:
        m = self.menuBar().addMenu(tr("库"))
        self.act_open = QAction(tr("打开库…"), self)
        self.act_open.setShortcut(QKeySequence.StandardKey.Open)
        self.act_open.triggered.connect(self.action_open_library)
        m.addAction(self.act_open)
        self.storage_menu(m)
        self.recent_menu = m.addMenu(tr("最近的库"))
        m.addSeparator()
        self.act_export = QAction(tr("加密导出…"), self)
        self.act_export.triggered.connect(self.action_export)
        m.addAction(self.act_export)
        self.act_import = QAction(tr("从加密文件导入…"), self)
        self.act_import.triggered.connect(self.action_import)
        m.addAction(self.act_import)
        self.act_import_contacts = QAction(tr("导入通讯录（vCard / CSV）…"), self)
        self.act_import_contacts.triggered.connect(self.action_import_contacts)
        m.addAction(self.act_import_contacts)
        m.addSeparator()
        # The contact list already has a + button; retain its keyboard route.
        self.act_new = QAction(tr("新建人物…"), self)
        self.act_new.setShortcut(QKeySequence.StandardKey.New)
        self.act_new.triggered.connect(self.action_new_person)
        self.addAction(self.act_new)
        self.act_save = QAction(tr("保存"), self)
        self.act_save.setShortcut(QKeySequence.StandardKey.Save)
        self.act_save.triggered.connect(self.save_current)
        self.act_reload = QAction(tr("从磁盘重新加载"), self)
        self.act_reload.triggered.connect(self.reload_current)
        m.addAction(self.act_save)
        m.addAction(self.act_reload)
        self.act_bin = m.addAction(tr("回收站…"), self.open_trash)
        m.addSeparator()
        quit_ = QAction(tr("退出"), self)
        quit_.setShortcut(QKeySequence.StandardKey.Quit)
        quit_.triggered.connect(self.close)
        m.addAction(quit_)

        # Keep Ctrl+R on the window without adding a redundant View menu.
        self.act_reminders = QAction(tr("今天"), self)
        self.act_reminders.setShortcut(QKeySequence("Ctrl+R"))
        self.act_reminders.triggered.connect(lambda _=False: self.show_reminders())
        self.addAction(self.act_reminders)
        # 设置: the machine room.  本地模型 lives here, not in the sidebar.
        s = self.menuBar().addMenu(tr("设置"))
        self.act_model = QAction(tr("本地模型…"), self)
        self.act_model.setShortcut(QKeySequence("Ctrl+,"))
        self.act_model.triggered.connect(lambda _=False: self.show_model())
        s.addAction(self.act_model)
        self.act_reminder_settings = QAction(tr("提醒设置…"), self)
        self.act_reminder_settings.triggered.connect(self.action_reminder_settings)
        s.addAction(self.act_reminder_settings)
        fonts = s.addMenu(tr("中文字体"))
        group = QActionGroup(self)
        group.setExclusive(True)
        self.font_actions = {}
        for key, (label, _names) in theme.CHINESE_FONTS.items():
            a = QAction(tr(label), self, checkable=True)
            a.setChecked(key == self.settings.chinese_font)
            a.triggered.connect(lambda _=False, key=key: self.action_chinese_font(key))
            group.addAction(a)
            fonts.addAction(a)
            self.font_actions[key] = a
        langs = s.addMenu(tr("界面语言（Language）"))
        group = QActionGroup(self)
        group.setExclusive(True)
        self.language_actions = {}
        # Each language is named in itself, so it can be found in either UI.
        for key, label in (("", tr("跟随系统")), ("zh", "中文"), ("en", "English")):
            a = QAction(label, self, checkable=True)
            a.setChecked(key == self.settings.ui_language)
            a.triggered.connect(lambda _=False, key=key: self.action_ui_language(key))
            group.addAction(a)
            langs.addAction(a)
            self.language_actions[key] = a
        # Only in the AppImage: an optional menu entry pointing at its file.
        self.act_menu_entry = QAction(tr("添加到应用菜单"), self)
        self.act_menu_entry.triggered.connect(self.action_add_to_menu)
        s.addAction(self.act_menu_entry)
        s.aboutToShow.connect(self._update_menu_entry_action)
        self._update_menu_entry_action()
        s.addSeparator()
        self.act_uninstall = QAction(tr("卸载 forest…"), self)
        self.act_uninstall.triggered.connect(self.action_uninstall)
        s.addAction(self.act_uninstall)
        self._rebuild_recent()
        self._update_actions()

    def _rebuild_recent(self) -> None:
        self.recent_menu.clear()
        for path in self.settings.recent_libraries:
            a = QAction(path, self)
            a.triggered.connect(lambda _=False, path=path: self.open_library(path))
            self.recent_menu.addAction(a)
        self.recent_menu.setEnabled(bool(self.settings.recent_libraries))

    def _update_actions(self) -> None:
        has_lib = self.library is not None
        has_person = self.current is not None
        editable = has_person and self.current.read_only_reason is None
        self.act_new.setEnabled(has_lib)
        self.act_bin.setEnabled(has_lib)
        private = has_lib and self.library.encrypted
        self.act_convert.setEnabled(has_lib and not private)
        for action in self.private_actions:
            action.setEnabled(private)
        self.act_export.setEnabled(has_lib)
        self.act_import_contacts.setEnabled(has_lib)
        self.act_save.setEnabled(editable)
        self.act_reload.setEnabled(has_person)
        self.act_reminders.setEnabled(has_lib)
        self.nav_reminders.setEnabled(has_lib)
        self.nav_capture.setEnabled(has_lib)
        self.nav_assistant.setEnabled(has_lib)

    def action_add_field(self) -> None:
        """「添加资料」: ask for a name and a value, add it under 其他."""
        if self.current is None or self.current.read_only_reason:
            return
        got = self.prompter.add_field(self, self.editor.check_field_name)
        if got:
            err = self.editor.add_field(*got)
            if err:
                self.prompter.info(self, tr("没能添加"), err)

    def _update_title(self) -> None:
        title = "Forest"
        if self.library:
            title += f" — {self.library.root.name}" + (tr(" · 加密库") if self.library.encrypted else "")
        dirty = False
        if self.current:
            dirty = self.editor.has_changes()
            title = f"{'* ' if dirty else ''}{self.current.name} — {title}"
        self.setWindowTitle(title)
        self.editor.set_dirty(dirty)
        self._update_content()

    def _update_content(self) -> None:
        capture = self.current is None and self.view == "capture" and self.library is not None
        self.nav_capture.setChecked(capture)
        if capture:
            self.nav_reminders.setChecked(False)
            self.nav_assistant.setChecked(False)
            self.content.setCurrentWidget(self.capture_page)
            return
        if self.current is not None:
            self.nav_reminders.setChecked(False)
            self.nav_assistant.setChecked(False)
            self.content.setCurrentWidget(self.editor)
            return
        self.nav_assistant.setChecked(self.view == "assistant" and self.library is not None)
        if self.view == "model":
            self.nav_reminders.setChecked(False)
            self.content.setCurrentWidget(self.model_page)
            return
        if self.view == "assistant" and self.library is not None:
            self.nav_reminders.setChecked(False)
            self.content.setCurrentWidget(self.assistant_page)
            return
        showing = self.library is not None and self.view == "reminders" and self.reminders is not None
        self.nav_reminders.setChecked(showing)
        if showing:
            self.content.setCurrentWidget(self.reminders_page)
            return
        self.content.setCurrentWidget(self.empty)
        if self.library is None:
            self.empty_title.setText(tr("欢迎使用 forest"))
            self.empty_text.setText(tr("打开你的笔记库，就能看到里面的每一个人。"))
            self.empty_button.setVisible(True)
        elif not self.people:
            self.empty_title.setText(tr("这个库里还没有人"))
            self.empty_text.setText(tr("点左上角的 + 新建第一位联系人。"))
            self.empty_button.setVisible(False)
        else:
            self.empty_title.setText(tr("选择一位联系人"))
            self.empty_text.setText(trn("库里共有 {n} 人。", len(self.people)))
            self.empty_button.setVisible(False)

    def notify(self, text: str, ms: int = 5000) -> None:
        """A short, quiet notice at the bottom of the sidebar."""
        self.notice_label.setText(text)
        self._notice_timer.start(ms)

    def _show_ext(self, on: bool) -> None:
        self.ext_bar.setVisible(on)
        self.ext_wrap.setVisible(on)

    def _save_settings(self) -> bool:
        if self._uninstalled:
            return False
        try:
            settings_mod.save(self.settings, self.settings_path)
        except OSError:
            self.notify(tr("设置没能保存"), 8000)
            return False
        return True

    # ------------------------------------------------------------- library
    def action_open_library(self) -> None:
        start = self.settings.library or str(Path.home())
        path = self.prompter.choose_library(self, start)
        if path:
            self.open_library(path)

    def open_library(self, path: str | Path) -> bool:
        if not self._confirm_leave():
            return False
        lib = Library.for_choice(path)
        if self.private_marker(lib.root):
            lib = self.unlock_private(lib.root)
            if lib is None:
                return False
        if not lib.is_library():
            self.prompter.info(self, tr("不是库目录"), not_a_library_text(lib))
            return False
        return self.activate_library(lib)

    def activate_library(self, lib):
        if batch.pending(lib):
            if not confirm(self, tr("速记"), tr("发现未完成的归档。仅在信任此库时恢复原文件并移除该次新增的人物。"), tr("恢复")):
                return False
            try:
                batch.recover(lib)
            except Exception:
                self.prompter.info(self, tr("速记"), tr("恢复失败，请检查资料库。"))
                return False
        self.capture_page.reset()
        self._today_undo = None
        self.reminders_page.hide_undo()
        if self.library and self.library.encrypted and self.library is not lib:
            self.library.lock()
            self.models.stop(wait=True)
        if self.library is None or self.library.root != lib.root or lib.encrypted or self.library.encrypted:
            self.assistant_page.reset()
        self.library = lib
        self.avatars.reset(lib)
        self.search.clear()
        self.tag_filter.setCurrentIndex(0)
        self.idle_lock.arm(lib.encrypted)
        self.editor.preview.asset_reader = lib.read_asset
        self.editor.preview.show_markdown("", None)
        self._rescan_timer.stop()
        try:
            trash.expire(lib)
        except OSError:
            self.notify(tr("回收站清理未完成，请检查权限或重新打开库。"), 15000)
        self.current = None
        self.view = "reminders"
        self.editor.set_person(None)
        self._show_ext(False)
        self.settings.remember_library(lib.root)
        self._save_settings()
        self._rebuild_recent()
        self._watch()
        self.rescan()
        return True

    def _watch(self) -> None:
        for paths in (self.watcher.files(), self.watcher.directories()):
            if paths:
                self.watcher.removePaths(paths)
        if self.library and not self.library.encrypted:
            self.watcher.addPath(str(self.library.people_dir))

    def rescan(self) -> None:
        if not self.library:
            return
        result = self.library.scan()
        self.avatars.reset(self.library)
        fresh = {p.stem: p for p in result.people}
        if self.current is not None and self.current.stem in fresh:
            fresh[self.current.stem] = self.current      # keep unsaved edits
        self.people = fresh
        self.scan_errors = result.errors
        if result.has_temporary_files:
            self.notify(tr("发现未清理的保存临时文件，可能含有未保存的笔记。请检查 people/.forest-*.tmp。"), 15000)
        self._refill_tags()
        self._refill_list()
        self.assistant_page.set_people(self.people)
        self.refresh_reminders()
        if self.current is not None and self.current.stem not in fresh:
            self.check_external()
        self._update_actions()
        self._update_title()

    def _on_dir_changed(self, _path: str) -> None:
        self._rescan_timer.start()
        self.check_external()

    def _refill_tags(self) -> None:
        cur = self.tag_filter.currentText()
        self.tag_filter.blockSignals(True)
        self.tag_filter.clear()
        self.tag_filter.addItem(tr(ALL_TAGS))
        tags = all_tags(list(self.people.values()))
        self.tag_filter.addItems(tags)
        idx = self.tag_filter.findText(cur) if cur in tags else 0
        self.tag_filter.setCurrentIndex(max(idx, 0))
        self.tag_filter.blockSignals(False)

    def selected_tag(self) -> str | None:
        t = self.tag_filter.currentText()
        return None if self.tag_filter.currentIndex() <= 0 or not t else t

    def visible_stems(self) -> list[str]:
        return [self.list.item(i).data(STEM_ROLE) for i in range(self.list.count())]

    def _refill_list(self) -> None:
        shown = filter_people(list(self.people.values()), self.search.text(), self.selected_tag())
        self._switching = True
        try:
            self.list.clear()
            for p in shown:
                item = QListWidgetItem(p.name)
                item.setData(STEM_ROLE, p.stem)
                item.setData(DETAIL_ROLE, detail_line(p))
                item.setToolTip("<qt>" + escape(f"{p.stem}.md") + "</qt>")
                self.list.addItem(item)
                if self.current is not None and p.stem == self.current.stem:
                    self.list.setCurrentItem(item)
        finally:
            self._switching = False
        text = trn("{shown} / {n} 人", len(self.people), shown=len(shown)) if len(shown) != len(self.people) \
            else trn("{n} 人", len(self.people))
        if self.scan_errors:
            text += trn("，{n} 个文件无法打开", len(self.scan_errors))
            self.count_label.setToolTip("<qt>" + escape("\n".join(tr("{name}（{kind}）", name=p.name, kind=kind) for p, kind in self.scan_errors)) + "</qt>")
        else:
            self.count_label.setToolTip("")
        self.count_label.setText(text)

    # ----------------------------------------------------------- selection
    def select(self, stem: str) -> bool:
        for i in range(self.list.count()):
            if self.list.item(i).data(STEM_ROLE) == stem:
                self.list.setCurrentRow(i)
                return self.current is not None and self.current.stem == stem
        return False

    def _on_select(self, item: QListWidgetItem | None, previous: QListWidgetItem | None) -> None:
        if self._switching:
            return
        stem = item.data(STEM_ROLE) if item else None
        if self.current is not None and stem == self.current.stem:
            return
        if not self._confirm_leave():
            self._switching = True
            self.list.setCurrentItem(previous)
            self._switching = False
            return
        if self.current is not None and self.current.stem in self.people:
            # Drop discarded edits: reload that person from disk next time.
            try:
                self.people[self.current.stem] = self.library.load(self.current.path)
            except (OSError, FrontmatterError):
                self.people.pop(self.current.stem, None)
        self.current = self.people.get(stem) if stem else None
        if self.current is not None:
            self._today_undo = None
            self.reminders_page.hide_undo()
        self._show_ext(False)
        self.editor.set_person(self.current)
        self._watch_current()
        self._update_actions()
        self._update_title()

    def _watch_current(self) -> None:
        files = self.watcher.files()
        if files:
            self.watcher.removePaths(files)
        if self.current is not None and not self.library.encrypted and self.current.path.exists():
            self.watcher.addPath(str(self.current.path))

    def _confirm_leave(self) -> bool:
        """Ask about unsaved changes.  True means it is fine to move on."""
        if self.current is None or not self.editor.has_changes():
            return True
        choice = self.prompter.unsaved(self, self.current.name)
        if choice == "save":
            return self.save_current()
        return choice == "discard"

    # --------------------------------------------------------------- saving
    def save_current(self) -> bool:
        p = self.current
        if p is None or self.library is None:
            return False
        bad = self.editor.flush()
        if bad:
            self.prompter.info(self, tr("有字段格式不对"), self.editor.problem_text(bad))
            return False
        while True:
            try:
                wrote = self.library.save(p)
            except OSError:
                self.prompter.info(self, tr("保存失败"), tr("请检查空间和权限。若库已被其他窗口修改，请先保留编辑内容再重新打开。"))
                return False
            except ReadOnlyError:
                self.prompter.info(self, tr("只读文件"), tr("文件只读、已不可安全访问，或保存后会超过 5 MiB。"))
                return False
            except ConflictError as e:
                choice = self.prompter.conflict(self, p.name, e.reason)
                if choice == "diff":
                    self.prompter.show_diff(self, tr("和磁盘上的版本对比"), self._diff_with_disk(p))
                    continue
                if choice == "reload":
                    self.reload_current(force=True)
                    return False
                if choice == "copy":
                    return self._save_copy(p)
                return False
            break
        self._show_ext(False)
        self._watch_current()
        self.notify(tr("已保存") if wrote else tr("没有需要保存的修改"), 4000)
        self._refill_tags()
        self._refill_list()
        self.refresh_reminders()
        self._update_title()
        return True

    def _diff_with_disk(self, p: Person) -> str:
        try:
            disk = self.library.read_note(p.path).decode("utf-8", errors="replace")
        except OSError:
            disk = ""
        mine = p.doc.render()
        return "".join(difflib.unified_diff(
            disk.splitlines(keepends=True), mine.splitlines(keepends=True),
            fromfile=tr("磁盘上的版本"), tofile=tr("我这里的版本")))

    def _save_copy(self, p: Person) -> bool:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        target = p.path.with_name(f"{p.stem}-copy-{stamp}.md")
        try:
            if not self.library.is_library():
                raise OSError("invalid people directory")
            self.library.create_note(target, p.doc.to_bytes())
        except FileExistsError:
            self.prompter.info(self, tr("没能另存"), tr("副本文件名已存在，请稍后再试。"))
            return False
        except OSError:
            self.prompter.info(self, tr("没能另存"), tr("请检查资料库状态。"))
            return False
        self.prompter.info(self, tr("已另存为副本"), tr("你的版本保存在 {name}，原文件没有改动。", name=target.name))
        self.reload_current(force=True)
        self.rescan()
        return True

    def reload_current(self, force: bool = False) -> None:
        p = self.current
        if p is None or self.library is None:
            return
        if not force and self.editor.has_changes():
            if self.prompter.unsaved(self, p.name) != "discard":
                return
        try:
            fresh = self.library.load(p.path)
        except FileNotFoundError:
            self.people.pop(p.stem, None)
            self.current = None
            self.editor.set_person(None)
            self._show_ext(False)
            self.rescan()
            return
        except (OSError, FrontmatterError):
            self.prompter.info(self, tr("无法打开"), tr("这个文件现在读不了。"))
            return
        self.people[p.stem] = fresh
        self.current = fresh
        self.editor.set_person(fresh)
        self._show_ext(False)
        self._watch_current()
        self._refill_tags()
        self._refill_list()
        self.refresh_reminders()
        self._update_actions()
        self._update_title()

    def check_external(self) -> bool:
        """Show the reload bar if the open file changed on disk.  Returns True if it did."""
        p = self.current
        if p is None or self.library is None:
            return False
        if self.library.encrypted:
            return False
        changed = self.library.changed_on_disk(p)
        if changed:
            self.ext_label.setText(tr("这个文件在别处被删除或改名了。") if not p.path.exists()
                                   else tr("这个文件在别处被修改了。重新加载会放弃这里未保存的修改。"))
            self.ext_reload.setEnabled(p.path.exists())
        self._show_ext(changed)
        # Editors that save by rename make the watcher lose the path.
        if p.path.exists() and str(p.path) not in self.watcher.files():
            self.watcher.addPath(str(p.path))
        return changed

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.ActivationChange and self.isActiveWindow():
            self.check_external()
            self._check_calendar_day()
        super().changeEvent(event)

    # -------------------------------------------------------- quick actions
    def action_contact(self) -> None:
        if self.current is None or self.current.read_only_reason:
            return
        p = self.current
        r = self.prompter.contact(self, self.today())
        if r:
            self.editor.record_contact(*r)

    def action_exchange(self) -> None:
        """「记一次往来」: a row in the 人情往来 table."""
        if self.current is None or self.current.read_only_reason:
            return
        r = self.prompter.exchange(self, self.today())
        if r:
            self.editor.record_exchange(*r)

    def action_edit_exchange(self, index: int) -> None:
        if self.current is None or self.current.read_only_reason:
            return
        entry = self.editor.exchange_at(index)
        if entry is None:
            return
        r = self.prompter.exchange(self, self.today(), entry)
        if r:
            self.editor.edit_exchange(index, *r)

    # -------------------------------------------------------------- avatars
    def _avatar_menu(self) -> None:
        if self.current is None or self.current.read_only_reason:
            return
        menu = QMenu(self)
        menu.addAction(tr("选择图片…"), self.action_choose_avatar)
        if self.avatars.has(self.current.stem):
            menu.addAction(tr("移除头像…"), self.action_remove_avatar)
        avatar = self.editor.avatar
        menu.exec(avatar.mapToGlobal(avatar.rect().bottomLeft()))

    def _avatar_changed(self, stem: str) -> None:
        self.avatars.forget(stem)
        self.editor.refresh_avatar()
        self.list.viewport().update()
        self.refresh_reminders()
        self._update_actions()

    def action_choose_avatar(self) -> bool:
        """Pick a photo, crop it, and store a small clean copy as the avatar."""
        if self.current is None or self.current.read_only_reason or self.library is None:
            return False
        person = self.current
        start = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.PicturesLocation)
        if not start or not Path(start).is_dir():
            start = str(Path.home())
        path = self.prompter.choose_image(self, start)
        if not path:
            return False
        try:
            image = load_source(path)
        except AvatarError as e:
            self.prompter.info(self, tr("不能用这张图片"), str(e))
            return False
        cropped = self.prompter.crop_avatar(self, image)
        del image
        if cropped is None or self.current is not person:
            return False
        try:
            self.library.set_avatar(person.stem, encode(cropped))
        except (OSError, ValueError):
            self.prompter.info(self, tr("头像没有保存"), tr("请检查库的状态、空间和权限。"))
            return False
        self._avatar_changed(person.stem)
        self.notify(tr("头像已更新"), 4000)
        return True

    def action_remove_avatar(self) -> bool:
        if self.current is None or self.current.read_only_reason or self.library is None:
            return False
        person = self.current
        if not self.prompter.remove_avatar(self, person.name):
            return False
        try:
            removed = self.library.remove_avatar(person.stem)
        except (OSError, ValueError):
            self.prompter.info(self, tr("头像没有移除"), tr("请检查库的状态和权限。"))
            return False
        self._avatar_changed(person.stem)
        self.notify(tr("头像已移除") if removed else tr("没有可移除的头像"), 4000)
        return removed

    def action_new_person(self) -> None:
        if self.library is None:
            return
        r = self.prompter.new_person(self, lambda stem: self.library.exists(self.library.people_dir / f"{stem}.md"))
        if not r:
            return
        name, stem = r
        if not self._confirm_leave():
            return
        try:
            person = self.library.create_person(stem, name)
        except FileExistsError:
            self.prompter.info(self, tr("文件已存在"), tr("这个文件名已经有人用了。"))
            return
        except (ValueError, OSError, FrontmatterError):
            self.prompter.info(self, tr("没能新建"), tr("请检查文件名，以及库目录能否写入。"))
            return
        self.current = None
        self.people[person.stem] = person
        self.search.clear()
        self.tag_filter.setCurrentIndex(0)
        self._refill_list()
        self.select(person.stem)

    # ------------------------------------------------------------ reminders
    def _check_calendar_day(self) -> None:
        if self.library is not None and self._reminders_day != self.today():
            self.refresh_reminders()

    def refresh_reminders(self) -> None:
        if self.library is None:
            self.reminders = None
            self.nav_reminders.set_count(0)
            return
        today = self.today()
        self._reminders_day = today
        people = list(self.people.values())
        self.reminders = today_mod.build(people, today, self.settings.due_days)
        self.nav_reminders.set_count(self.reminders.badge())
        self.editor.refresh_date_display()
        self.reminders_page.show_today(self.reminders, self.settings.due_days, people)
        self._update_content()

    # ------------------------------------------------------- 今天: actions
    def today_action(self, action: str, item, extra=None) -> bool:
        """Handle a row's action on 今天 (or 随手记录) by changing the
        person's file at once.  Returns True if the file was written."""
        if self.library is None:
            return False
        today = self.today()
        if action == tv.QUICK:
            stem = item
        elif isinstance(item, tuple):
            stem = item[0].stem
        else:
            stem = item.person.stem
        person = self.people.get(stem)
        if person is None or person.read_only_reason:
            return False
        if self.current is not None and self.current.stem == stem:
            return False          # the profile is open: its own buttons apply
        name = person.name
        when = lambda d: d.isoformat()   # noqa: E731

        if action == tv.QUICK:
            kind, text = extra
            if kind == tv.QUICK_TODO:
                def change(p):
                    p.add_task(text)
                    return tr("已加到 {name} 的待办事项", name=name)
            else:
                def change(p):
                    if not today_mod.record_contact(p, today, "", text):
                        self.notify(tr("下次联系的写法特殊，没有自动清掉，请在文本编辑器里改。"), 8000)
                    return tr("已记在 {name} 的往来记录里", name=name)
            if self._change_person(stem, change):
                self.reminders_page.quick.clear()
                return True
            return False

        if action == tv.CONTACT:
            occasion = ""
            if isinstance(item, today_mod.Upcoming) and item.kind != today_mod.PLANNED:
                occasion = item.title or tr("生日")
            r = self.prompter.contact(self, today, occasion, name=name)
            if not r:
                return False

            def change(p):
                if not today_mod.record_contact(p, *r):
                    self.notify(tr("下次联系的写法特殊，没有自动清掉，请在文本编辑器里改。"), 8000)
                # Wishing someone a happy birthday also takes care of the birthday.
                if isinstance(item, today_mod.Upcoming) and item.kind != today_mod.PLANNED:
                    today_mod.mark_date(p, item, today_mod.DATES_DONE, today)
                return tr("已记下和 {name} 的联系（{date}）", name=name, date=when(r[0]))
            return self._change_person(stem, change)

        if action == tv.EXCHANGE:
            r = self.prompter.exchange(self, today)
            if not r:
                return False
            day, kind, what, occasion, note, amount = r

            def change(p):
                p.record_exchange(day, kind, what, occasion, note, amount)
                # A gift for a birthday or a date also takes care of the day.
                if isinstance(item, today_mod.Upcoming) and item.kind != today_mod.PLANNED:
                    today_mod.mark_date(p, item, today_mod.DATES_DONE, today)
                return tr("已记在 {name} 的人情往来里", name=name)
            return self._change_person(stem, change)

        if action == tv.SNOOZE:
            if isinstance(item, tuple):
                task = item[1]
                earliest = max(today, task.due or today) + dt.timedelta(days=1)
                title = task.title or task.text
                day = extra or self.prompter.postpone(
                    self, tr("推迟这件事"), tr("「{task}」（{name}）推迟到哪天？", task=title, name=name),
                    earliest, earliest)
                if day is None:
                    return False

                def change(p):
                    p.postpone_task(task, day)
                    return tr("「{task}」推迟到 {date}", task=title, date=when(day))
                return self._change_person(stem, change)
            current = item.date if isinstance(item, today_mod.Upcoming) else None
            earliest = max(today, current or today) + dt.timedelta(days=1)
            day = extra or self.prompter.postpone(
                self, tr("推迟提醒"), tr("哪天再提醒你联系 {name}？", name=name), earliest, earliest)
            if day is None:
                return False

            def change(p):
                today_mod.postpone_contact(p, day)
                return tr("{date} 再提醒你联系 {name}", date=when(day), name=name)
            return self._change_person(stem, change)

        if action == tv.SKIP:
            if isinstance(item, today_mod.Upcoming) and item.kind == today_mod.PLANNED:
                def change(p):
                    today_mod.drop_plan(p)
                    return tr("已取消和 {name} 约好的联系", name=name)
            elif isinstance(item, today_mod.Upcoming):
                def change(p):
                    today_mod.mark_date(p, item, today_mod.DATES_SKIPPED, today)
                    return tr("这次的{what}不再提醒", what=self._date_name(item))
            else:
                def change(p):
                    nxt = today_mod.skip_contact(p, today)
                    if nxt is None:
                        return tr("这次不再提醒你联系 {name}", name=name)
                    return tr("这次不再提醒你联系 {name}，下次提醒在 {date}", name=name, date=when(nxt))
            return self._change_person(stem, change)

        if action == tv.CANCEL and isinstance(item, tuple):
            task = item[1]

            def change(p):
                p.set_task_state(task, CANCELLED)
                return tr("「{task}」已取消", task=task.title or task.text)
            return self._change_person(stem, change)

        if action == tv.DONE:
            if isinstance(item, tuple):
                task = item[1]

                def change(p):
                    p.set_task(task, True)
                    return tr("「{task}」已完成", task=task.title or task.text)
            else:
                def change(p):
                    today_mod.mark_date(p, item, today_mod.DATES_DONE, today)
                    return tr("{what}已标记完成", what=self._date_name(item))
            return self._change_person(stem, change)
        return False

    @staticmethod
    def _date_name(item) -> str:
        if item.kind == "birthday":
            return tr("{name} 的生日", name=item.person.name)
        return tr("{name}的「{title}」", name=item.person.name, title=item.title)

    def _change_person(self, stem: str, change) -> bool:
        """Read the person fresh from disk, apply ``change`` (which returns
        the line to show), write it and show 今天 again with an undo."""
        old = self.people.get(stem)
        if old is None or self.library is None:
            return False
        try:
            fresh = self.library.load(old.path)
        except (OSError, FrontmatterError):
            self.prompter.info(self, tr("无法打开"), tr("这个文件现在读不了。"))
            self.rescan()
            return False
        if fresh.read_only_reason:
            self.prompter.info(self, tr("只读文件"), tr("这个文件只能看，不能在这里修改。"))
            return False
        before = fresh.doc.to_bytes()
        try:
            message = change(fresh)
        except (BadField, BodyError, today_mod.NotEditable, ValueError):
            self.prompter.info(self, tr("没能修改"),
                               tr("这一项在文件里的写法特殊，或者文件刚刚被改过。请打开资料或在文本编辑器里修改。"))
            self.people[stem] = fresh
            self.refresh_reminders()
            return False
        try:
            wrote = self.library.save(fresh)
        except ConflictError:
            self.prompter.info(self, tr("没能修改"), tr("这个文件刚刚在别处被改过，请再试一次。"))
            self.rescan()
            return False
        except (OSError, ReadOnlyError):
            self.prompter.info(self, tr("保存失败"), tr("请检查空间和权限。"))
            return False
        self.people[stem] = fresh
        self._today_undo = (fresh.path, before, fresh.disk_hash) if wrote else None
        self._refill_list()
        self.refresh_reminders()
        self.reminders_page.show_undo(message, can_undo=wrote)
        return True

    def undo_today(self) -> bool:
        """Put back the file as it was before the last change from 今天,
        if nothing else has changed it since."""
        undo, self._today_undo = self._today_undo, None
        self.reminders_page.hide_undo()
        if undo is None or self.library is None:
            return False
        path, before, written = undo
        try:
            fresh = self.library.load(path)
        except (OSError, FrontmatterError):
            fresh = None
        if fresh is None or fresh.disk_hash != written:
            self.prompter.info(self, tr("没能撤销"), tr("这个文件之后又被改过了，请打开资料检查。"))
            return False
        fresh.doc = Document.from_bytes(before)
        try:
            self.library.save(fresh)
        except (OSError, ConflictError, ReadOnlyError):
            self.prompter.info(self, tr("没能撤销"), tr("请检查空间和权限。"))
            return False
        self.people[fresh.stem] = fresh
        self._refill_list()
        self.refresh_reminders()
        self.notify(tr("已撤销"), 4000)
        return True

    def show_reminders(self) -> bool:
        """Leave the open person (asking about unsaved edits) and show 今天."""
        if self.library is None:
            return False
        if self.current is not None:
            self.view = "reminders"
            self.list.setCurrentRow(-1)
            if self.current is not None:          # the user kept the person open
                self._update_content()
                return False
        self.view = "reminders"
        self.refresh_reminders()
        return True

    def open_person(self, stem: str) -> bool:
        if stem not in self.people:
            return False
        if stem not in self.visible_stems():
            self.search.clear()
            self.tag_filter.setCurrentIndex(0)
        return self.select(stem)

    def action_reminder_settings(self) -> None:
        r = self.prompter.reminder_settings(self, self.settings.due_days)
        if r is None:
            return
        self.settings.due_days = r
        self._save_settings()
        self.refresh_reminders()
        self.editor.refresh_promises()

    def action_ui_language(self, key: str) -> None:
        """设置 › 界面语言: remembered now, used from the next start (every
        window and dialog is built in one language), so offer to restart."""
        if key not in settings_mod.UI_LANGUAGES:
            return
        self.language_actions[key].setChecked(True)
        if key == self.settings.ui_language:
            return
        self.settings.ui_language = key
        if not self._save_settings():
            return                      # a restart would come back in the old language
        lang = i18n.resolve(key)
        if lang == i18n.language():
            self.notify(tr("界面语言已经是这个了。"), 6000)
            return
        if not self.restart_for_language(lang):
            self.notify(tr("下次启动 forest 时换成新的界面语言。"), 10000)

    def restart_for_language(self, lang: str) -> bool:
        """Ask to restart now.  True when this window has closed the way a
        quit closes it and __main__ will start forest again; False when the
        user said 稍后, cancelled the unsaved-changes question, or forest
        cannot start itself again (then the user is told to reopen it)."""
        cmd = self.relaunch_command()
        if self.prompter.language_restart(self, lang, cmd is not None) != "restart" or cmd is None:
            return False
        self.restart_command = cmd
        if self.close():                # closeEvent: unsaved changes, lock, stop the model
            return True
        self.restart_command = None
        return False

    def action_chinese_font(self, key: str) -> None:
        """设置 › 中文字体: switch at once and remember it."""
        if key not in theme.CHINESE_FONTS:
            return
        self.font_actions[key].setChecked(True)
        if key == self.settings.chinese_font:
            return
        self.settings.chinese_font = key
        self._save_settings()
        theme.set_chinese_font(key)
        # avatars drawn into pixmaps keep the old font until redrawn
        self.editor.refresh_avatar()
        self.refresh_reminders()
        self.list.viewport().update()

    # ---------------------------------------------------------------- model
    def show_model(self) -> bool:
        """Leave the open person (asking about unsaved edits) and show 本地模型."""
        self.view = "model"
        if self.current is not None:
            self.list.setCurrentRow(-1)
            if self.current is not None:
                self.view = "reminders"
                self._update_content()
                return False
        self._update_content()
        return True

    # ------------------------------------------------------------ assistant
    def show_capture(self):
        if not self.show_reminders():
            return False
        self.view = "capture"
        self._update_content()
        self.capture_page.input.setFocus()
        return True

    def show_assistant(self) -> bool:
        """Leave the open person (asking about unsaved edits) and show 助手.

        The first visit in a session starts the model if it is ready to go
        (spec 3: llama-server starts when the AI panel opens)."""
        if self.library is None:
            return False
        self.view = "assistant"
        if self.current is not None:
            self.list.setCurrentRow(-1)
            if self.current is not None:
                self.view = "reminders"
                self._update_content()
                return False
        self.assistant_page.set_people(self.people)
        self._update_content()
        if not self._assistant_autostarted and self.models.status.phase == "idle":
            m = self.models.current_model()
            if m.present and m.expected is not None:
                self._assistant_autostarted = True
                self.models.start()
        return True

    def log_contact_from_assistant(self, stem: str, occasion: str) -> None:
        """「记入往来记录」: open the person and the usual contact dialog.  The
        draft itself is never written; the change waits for 保存 like any edit."""
        if stem not in self.people or not self.open_person(stem):
            return
        if self.current is None or self.current.stem != stem or self.current.read_only_reason:
            return
        r = self.prompter.contact(self, self.today(), occasion)
        if r:
            self.editor.record_contact(*r)
            self.notify(tr("已记在往来记录里，检查后保存。"))
    # ------------------------------------------------------ menu entry
    def _update_menu_entry_action(self) -> None:
        image = self.appimage
        self.act_menu_entry.setVisible(image is not None)
        here = image is not None and bundle.menu_state(image) == "this"
        self.act_menu_entry.setText(tr("已在应用菜单里") if here else tr("添加到应用菜单"))
        self.act_menu_entry.setEnabled(not here)

    def action_add_to_menu(self) -> bool:
        """Optional: a menu entry and icon that start this AppImage file."""
        image = self.appimage
        if image is None:
            return False
        try:
            bundle.add_to_menu(image)
        except OSError as e:
            self.prompter.info(self, tr("没能添加到应用菜单"), str(e) or type(e).__name__)
            return False
        self._update_menu_entry_action()
        self.prompter.info(self, tr("已添加到应用菜单"),
                           tr("在应用菜单的「办公」里能找到 forest，它启动的是 {image}。以后把这个文件挪了位置或换了新版本，再点一次「添加到应用菜单」就行。「卸载 forest…」会把菜单项一起删掉。", image=image))
        return True

    # ------------------------------------------------------------ uninstall
    def action_uninstall(self) -> bool:
        """设置 › 卸载 forest…: list what forest put here, remove it after 卸载, quit."""
        if not self._confirm_leave():
            return False
        libraries = [self.settings.library, *self.settings.recent_libraries]
        if self.library is not None:
            libraries.append(str(self.library.root))
        items = uninstall.plan(libraries)
        if not [it for it in items if not it.blocked]:
            self.prompter.info(self, tr("没有要删的"), tr("没有找到 forest 在这台电脑上放的东西。"))
            return False
        libs = sorted({str(p) for p, why in uninstall.protected(libraries) if why == tr("笔记库")})
        keep = [(tr("笔记库"), "\n".join(libs) or tr("（还没打开过）"))]
        if self.appimage is not None:
            keep += [(tr("程序文件"), tr("{appimage}\n这是 forest 的 AppImage，退出后自己删掉它，forest 就完全没了", appimage=self.appimage))]
        elif not uninstall.running_bundle():
            keep += uninstall.program_notes()
        if not self.prompter.uninstall(self, items, keep):
            return False
        # Stop everything that could write into those folders first.
        for name in list(self.models._downloads):
            self.models.cancel_download(name)
        self.models.stop(wait=True)
        self.assistant.stop()
        deadline = dt.datetime.now() + dt.timedelta(seconds=15)
        while self.models._downloads and dt.datetime.now() < deadline:
            QApplication.processEvents()
        self._uninstalled = True
        failed = uninstall.remove(items)
        if failed:
            lines = "\n".join(tr("{path}（{error}）", path=it.path, error=err) for it, err in failed)
            self.prompter.info(self, tr("有几项没删掉"), tr("下面这些没能删除，可以退出后自己删：\n{lines}", lines=lines))
        elif self.appimage is not None:
            self.prompter.info(self, tr("已卸载"), tr("forest 放的东西都删掉了，笔记库没有动。最后一步：退出后删掉 AppImage 文件 {appimage}。", appimage=self.appimage))
        elif uninstall.running_bundle():
            self.prompter.info(self, tr("已卸载"), tr("forest 放的东西都删掉了。笔记库没有动。"))
        else:
            self.prompter.info(self, tr("已卸载"), uninstall.done_message())
        self.close()
        return True

    # -------------------------------------------------- encrypted export
    def action_export(self) -> bool:
        """Pack _template.md and people/ into one encrypted file."""
        if self.library is None:
            return False
        if not vaultcrypt.argon2id_available():
            self.prompter.info(self, tr("没法加密"), tr("这台机器上的 cryptography 没有 Argon2id，"
                               "请更新 python313-cryptography 后再试。"))
            return False
        if self.current is not None and self.editor.has_changes():
            choice = self.vault_prompts.export_unsaved(self, self.current.name)
            if choice == "cancel" or (choice == "save" and not self.save_current()):
                return False
        default = Path.home() / f"{self.library.root.name}-{self.today().isoformat()}{vaultcrypt.SUFFIX}"
        r = self.vault_prompts.export(self, str(default))
        if not r:
            return False
        target, passphrase = r
        overwrite = False
        if Path(target).exists():
            if not self.vault_prompts.confirm_overwrite(self, target):
                return False
            overwrite = True
        root = self.library.root
        try:
            result = self.vault_prompts.run_busy(
                self, tr("正在加密…"), tr("正在打包、加密并读回核对，大约一两秒。"),
                lambda: (vaultcrypt.export_private(self.library, target, passphrase, overwrite=overwrite)
                         if self.library.encrypted else
                         vaultcrypt.export_library(root, target, passphrase, overwrite=overwrite)))
        except FileExistsError:
            self.prompter.info(self, tr("没有导出"), tr("目标文件已经存在，没有替换。请换一个文件名。"))
            return False
        except vaultcrypt.VaultError:
            self.prompter.info(self, tr("没有导出"), tr("加密导出失败，库里的文件没有变化。"))
            return False
        except OSError:
            self.prompter.info(self, tr("没有导出"), tr("写不进保存位置。请检查 U 盘是否已挂载、有没有空间。"))
            return False
        finally:
            passphrase = r = None
        self.vault_prompts.export_done(self, result)
        return True

    def action_import(self) -> bool:
        """Unpack an encrypted export into a new, empty folder."""
        if not vaultcrypt.argon2id_available():
            self.prompter.info(self, tr("没法解密"), tr("这台机器上的 cryptography 没有 Argon2id，"
                               "请更新 python313-cryptography 后再试。"))
            return False
        default = Path.home() / f"forest-restored-{self.today().isoformat()}"
        r = self.vault_prompts.import_(self, str(default))
        if not r:
            return False
        src, dest, passphrase = r
        try:
            result = self.vault_prompts.run_busy(
                self, tr("正在解密…"), tr("正在核对口令并解开文件，大约一秒。"),
                lambda: vaultcrypt.import_library(src, dest, passphrase))
        except vaultcrypt.WrongPassphraseOrDamaged:
            self.prompter.info(self, tr("解不开"), tr("口令不对，或者文件被改动过、损坏了。没有写任何文件。"))
            return False
        except vaultcrypt.NotAnExport:
            self.prompter.info(self, tr("不是加密导出文件"), tr("这个文件不是 forest 导出的加密文件。"))
            return False
        except vaultcrypt.DestinationNotEmpty:
            self.prompter.info(self, tr("没有导入"), tr("目标文件夹已经有东西了。导入只会解到新的空文件夹，"
                               "已有的文件一个都没动。"))
            return False
        except vaultcrypt.UnsupportedExport:
            self.prompter.info(self, tr("没有导入"), tr("这个文件的格式版本或参数不受支持，可能来自更新版本的 forest。"))
            return False
        except vaultcrypt.UnsafeArchive:
            self.prompter.info(self, tr("没有导入"), tr("文件里有导出时不会出现的内容，已拒绝，没有写任何文件。"))
            return False
        except (vaultcrypt.VaultError, OSError):
            self.prompter.info(self, tr("没有导入"), tr("导入失败，没有留下任何文件。"))
            return False
        finally:
            passphrase = r = None
        if self.vault_prompts.import_done(self, result):
            self.open_library(result.root)
        return True

    # ------------------------------------------------------ contacts import
    def _stem_taken(self, stem: str) -> bool:
        """A note of this name exists, or waits in the 回收站 (its picture
        would otherwise pass to the new note)."""
        name = f"{stem}.md"
        return (self.library.exists(self.library.people_dir / name)
                or any(item.name == name for item in self.library.trashed()))

    def action_import_contacts(self) -> bool:
        """Read a .vcf or CSV file, show what would happen, write on 导入."""
        if self.library is None:
            return False
        path = self.prompter.choose_contacts_file(self, str(Path.home()))
        if not path:
            return False
        try:
            result = contacts_import.parse(contacts_import.read_source(path), Path(path).name)
        except contacts_import.ContactsError as e:
            self.prompter.info(self, tr("没有导入"), tr(IMPORT_ERRORS.get(e.reason, IMPORT_ERRORS["format"])))
            return False
        if not result.contacts:
            self.prompter.info(self, tr("没有导入"), tr("文件里没有带姓名、邮箱或电话的联系人。"))
            return False
        entries = contacts_import.plan(result.contacts, list(self.people.values()), self._stem_taken)
        names = {stem: p.name for stem, p in self.people.items()}
        if not self.prompter.import_contacts(self, result, entries, Path(path).name, names, self._stem_taken):
            return False
        merging_current = self.current is not None and any(
            e.action == contacts_import.MERGE and e.match == self.current.stem for e in entries)
        if merging_current and not self._confirm_leave():
            return False
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            out = import_dialog.write(self.library, entries)
        finally:
            QApplication.restoreOverrideCursor()
        for stem in out.created + out.merged:
            self.avatars.forget(stem)
        self.rescan()
        if merging_current:
            self.reload_current(force=True)
        text = tr("新建 {created} 人，合并 {merged} 人，跳过 {skipped} 人。",
                  created=len(out.created), merged=len(set(out.merged)), skipped=out.skipped)
        if out.kept:
            text += trn("\n合并时有 {n} 项和库里不一样，保留了库里的。", out.kept)
        if out.failed:
            text += trn("\n{n} 人没有写入：{names}。请检查库的状态、空间和权限。", len(out.failed),
                        names=tr("、").join(out.failed[:5]) + (tr("等") if len(out.failed) > 5 else ""))
        self.prompter.info(self, tr("导入完成") if not out.failed else tr("部分没有导入"), text)
        if len(out.created) == 1 and not out.merged:
            self.open_person(out.created[0])
        return bool(out.created or out.merged)

    # ---------------------------------------------------------------- close
    def closeEvent(self, event) -> None:
        if self._confirm_leave():
            self.capture_page.reset()
            self.idle_lock.arm(False)
            if self.library and self.library.encrypted:
                self.library.lock()
            self.models.stop(wait=True)
            event.accept()
        else:
            event.ignore()
