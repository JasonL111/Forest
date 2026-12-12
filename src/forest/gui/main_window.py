"""Main window: library, people list with search and tag filter, editor."""

from __future__ import annotations

import datetime as dt
import difflib
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QEvent, QFileSystemWatcher, Qt, QTimer
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMainWindow, QPushButton, QSplitter, QStackedWidget, QVBoxLayout, QWidget,
)

from .. import settings as settings_mod
from ..search.filter import all_tags, filter_people
from ..vault import ConflictError, Library, ReadOnlyError
from ..vault.frontmatter import FrontmatterError
from ..vault.library import atomic_create, sha256
from ..vault.person import Person
from .dialogs import Prompter
from .editor import PersonEditor
from .people import DETAIL_ROLE, STEM_ROLE, PersonDelegate, detail_line

ALL_TAGS = "全部标签"


def _label(text: str, name: str) -> QLabel:
    lab = QLabel(text)
    lab.setObjectName(name)
    return lab


class MainWindow(QMainWindow):
    def __init__(self, settings: settings_mod.Settings, settings_path: Path | None = None,
                 prompter: Prompter | None = None,
                 today: Callable[[], dt.date] = dt.date.today):
        super().__init__()
        self.settings = settings
        self.settings_path = settings_path
        self.prompter = prompter or Prompter()
        self.today = today
        self.library: Library | None = None
        self.people: dict[str, Person] = {}
        self.scan_errors: list[tuple[Path, str]] = []
        self.current: Person | None = None
        self._switching = False

        self.setWindowTitle("forest")
        self.resize(1200, 800)

        # ---- sidebar: title, search, tag filter, list
        self.search = QLineEdit()
        self.search.setObjectName("SearchField")
        self.search.setPlaceholderText("搜索")
        self.search.setToolTip("匹配姓名、别名、文件名和正文")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._refill_list)
        self.tag_filter = QComboBox()
        self.tag_filter.setObjectName("TagFilter")
        self.tag_filter.addItem(ALL_TAGS)
        self.tag_filter.currentIndexChanged.connect(self._refill_list)
        self.list = QListWidget()
        self.list.setObjectName("PeopleList")
        self.list.setItemDelegate(PersonDelegate(self.list))
        self.list.setMouseTracking(True)
        self.list.setUniformItemSizes(True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.currentItemChanged.connect(self._on_select)
        self.count_label = _label("", "SidebarFooter")
        self.btn_add = QPushButton("+")
        self.btn_add.setObjectName("AddButton")
        self.btn_add.setToolTip("新建联系人")
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.clicked.connect(self.action_new_person)
        self.sidebar_title = _label("联系人", "SidebarTitle")

        left = QWidget()
        left.setObjectName("Sidebar")
        left.setMinimumWidth(240)
        left.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        ll = QVBoxLayout(left)
        ll.setContentsMargins(12, 16, 12, 10)
        ll.setSpacing(8)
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
        self.ext_label = QLabel("这个文件在别处被修改了。")
        self.ext_reload = QPushButton("重新加载")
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
        self.editor.edited.connect(self._update_title)
        self.editor.message.connect(lambda m: self.notify(m, 8000))
        self.editor.btn_contact.clicked.connect(self.action_contact)
        self.editor.btn_gift.clicked.connect(self.action_gift)
        self.editor.btn_save.clicked.connect(self.save_current)

        self.empty = QWidget()
        ev = QVBoxLayout(self.empty)
        ev.addStretch(1)
        self.empty_title = _label("", "EmptyTitle")
        self.empty_text = _label("", "EmptyText")
        self.empty_button = QPushButton("打开库…")
        self.empty_button.setProperty("primary", True)
        self.empty_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.empty_button.clicked.connect(self.action_open_library)
        for w in (self.empty_title, self.empty_text):
            w.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ev.addWidget(w)
        ev.addSpacing(10)
        ev.addWidget(self.empty_button, 0, Qt.AlignmentFlag.AlignHCenter)
        ev.addStretch(2)

        self.content = QStackedWidget()
        self.content.addWidget(self.empty)
        self.content.addWidget(self.editor)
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

        self._build_menu()
        self._update_title()

    # ---------------------------------------------------------------- menu
    def _build_menu(self) -> None:
        m = self.menuBar().addMenu("库")
        self.act_open = QAction("打开库…", self)
        self.act_open.setShortcut(QKeySequence.StandardKey.Open)
        self.act_open.triggered.connect(self.action_open_library)
        m.addAction(self.act_open)
        self.recent_menu = m.addMenu("最近的库")
        m.addSeparator()
        quit_ = QAction("退出", self)
        quit_.setShortcut(QKeySequence.StandardKey.Quit)
        quit_.triggered.connect(self.close)
        m.addAction(quit_)

        p = self.menuBar().addMenu("人物")
        self.act_new = QAction("新建人物…", self)
        self.act_new.setShortcut(QKeySequence.StandardKey.New)
        self.act_new.triggered.connect(self.action_new_person)
        self.act_save = QAction("保存", self)
        self.act_save.setShortcut(QKeySequence.StandardKey.Save)
        self.act_save.triggered.connect(self.save_current)
        self.act_reload = QAction("从磁盘重新加载", self)
        self.act_reload.triggered.connect(self.reload_current)
        self.act_contact = QAction("记一次联系…", self)
        self.act_contact.triggered.connect(self.action_contact)
        self.act_gift = QAction("记一次送礼…", self)
        self.act_gift.triggered.connect(self.action_gift)
        for a in (self.act_new, self.act_save, self.act_reload, self.act_contact, self.act_gift):
            p.addAction(a)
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
        self.act_save.setEnabled(editable)
        self.act_reload.setEnabled(has_person)
        self.act_contact.setEnabled(editable)
        self.act_gift.setEnabled(editable)

    def _update_title(self) -> None:
        title = "forest"
        if self.library:
            title += f" — {self.library.root.name}"
        dirty = False
        if self.current:
            dirty = self.editor.has_changes()
            title = f"{'* ' if dirty else ''}{self.current.name} — {title}"
        self.setWindowTitle(title)
        self.editor.set_dirty(dirty)
        self._update_content()

    def _update_content(self) -> None:
        if self.current is not None:
            self.content.setCurrentWidget(self.editor)
            return
        self.content.setCurrentWidget(self.empty)
        if self.library is None:
            self.empty_title.setText("欢迎使用 forest")
            self.empty_text.setText("打开你的笔记库，就能看到里面的每一个人。")
            self.empty_button.setVisible(True)
        elif not self.people:
            self.empty_title.setText("这个库里还没有人")
            self.empty_text.setText("点左上角的 + 新建第一位联系人。")
            self.empty_button.setVisible(False)
        else:
            self.empty_title.setText("选择一位联系人")
            self.empty_text.setText(f"库里共有 {len(self.people)} 人。")
            self.empty_button.setVisible(False)

    def notify(self, text: str, ms: int = 5000) -> None:
        """A short, quiet notice at the bottom of the sidebar."""
        self.notice_label.setText(text)
        self._notice_timer.start(ms)

    def _show_ext(self, on: bool) -> None:
        self.ext_bar.setVisible(on)
        self.ext_wrap.setVisible(on)

    def _save_settings(self) -> None:
        try:
            settings_mod.save(self.settings, self.settings_path)
        except OSError:
            self.notify("设置没能保存", 8000)

    # ------------------------------------------------------------- library
    def action_open_library(self) -> None:
        start = self.settings.library or str(Path.home())
        path = self.prompter.choose_library(self, start)
        if path:
            self.open_library(path)

    def open_library(self, path: str | Path) -> bool:
        if not self._confirm_leave():
            return False
        lib = Library(path)
        if not lib.is_library():
            self.prompter.info(self, "不是库目录", "这个目录里没有 people/ 子目录。")
            return False
        self.library = lib
        self.current = None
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
        if self.library:
            self.watcher.addPath(str(self.library.people_dir))

    def rescan(self) -> None:
        if not self.library:
            return
        result = self.library.scan()
        fresh = {p.stem: p for p in result.people}
        if self.current is not None and self.current.stem in fresh:
            fresh[self.current.stem] = self.current      # keep unsaved edits
        self.people = fresh
        self.scan_errors = result.errors
        self._refill_tags()
        self._refill_list()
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
        self.tag_filter.addItem(ALL_TAGS)
        tags = all_tags(list(self.people.values()))
        self.tag_filter.addItems(tags)
        idx = self.tag_filter.findText(cur) if cur in tags else 0
        self.tag_filter.setCurrentIndex(max(idx, 0))
        self.tag_filter.blockSignals(False)

    def selected_tag(self) -> str | None:
        t = self.tag_filter.currentText()
        return None if t in ("", ALL_TAGS) else t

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
                item.setToolTip(f"{p.stem}.md")
                self.list.addItem(item)
                if self.current is not None and p.stem == self.current.stem:
                    self.list.setCurrentItem(item)
        finally:
            self._switching = False
        text = f"{len(shown)} / {len(self.people)} 人" if len(shown) != len(self.people) \
            else f"{len(self.people)} 人"
        if self.scan_errors:
            text += f"，{len(self.scan_errors)} 个文件无法打开"
            self.count_label.setToolTip("\n".join(f"{p.name}（{kind}）" for p, kind in self.scan_errors))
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
        self._show_ext(False)
        self.editor.set_person(self.current)
        self._watch_current()
        self._update_actions()
        self._update_title()

    def _watch_current(self) -> None:
        files = self.watcher.files()
        if files:
            self.watcher.removePaths(files)
        if self.current is not None and self.current.path.exists():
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
            self.prompter.info(self, "有字段格式不对", "这些日期要写成 YYYY-MM-DD 或留空：" + "、".join(bad))
            return False
        while True:
            try:
                wrote = self.library.save(p)
            except ReadOnlyError:
                self.prompter.info(self, "只读文件", "这个文件是只读的，应用不会修改它。")
                return False
            except ConflictError as e:
                choice = self.prompter.conflict(self, p.name, e.reason)
                if choice == "diff":
                    self.prompter.show_diff(self, "和磁盘上的版本对比", self._diff_with_disk(p))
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
        self.notify("已保存" if wrote else "没有需要保存的修改", 4000)
        self._refill_tags()
        self._refill_list()
        self._update_title()
        return True

    def _diff_with_disk(self, p: Person) -> str:
        try:
            disk = p.path.read_bytes().decode("utf-8", errors="replace")
        except FileNotFoundError:
            disk = ""
        mine = p.doc.render()
        return "".join(difflib.unified_diff(
            disk.splitlines(keepends=True), mine.splitlines(keepends=True),
            fromfile="磁盘上的版本", tofile="我这里的版本"))

    def _save_copy(self, p: Person) -> bool:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        target = p.path.with_name(f"{p.stem}-copy-{stamp}.md")
        try:
            atomic_create(target, p.doc.to_bytes())
        except FileExistsError:
            self.prompter.info(self, "没能另存", "副本文件名已存在，请稍后再试。")
            return False
        self.prompter.info(self, "已另存为副本", f"你的版本保存在 {target.name}，原文件没有改动。")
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
            self.prompter.info(self, "无法打开", "这个文件现在读不了。")
            return
        self.people[p.stem] = fresh
        self.current = fresh
        self.editor.set_person(fresh)
        self._show_ext(False)
        self._watch_current()
        self._refill_tags()
        self._refill_list()
        self._update_actions()
        self._update_title()

    def check_external(self) -> bool:
        """Show the reload bar if the open file changed on disk.  Returns True if it did."""
        p = self.current
        if p is None or self.library is None:
            return False
        changed = self.library.changed_on_disk(p)
        if changed:
            self.ext_label.setText("这个文件在别处被删除或改名了。" if not p.path.exists()
                                   else "这个文件在别处被修改了。重新加载会放弃这里未保存的修改。")
            self.ext_reload.setEnabled(p.path.exists())
        self._show_ext(changed)
        # Editors that save by rename make the watcher lose the path.
        if p.path.exists() and str(p.path) not in self.watcher.files():
            self.watcher.addPath(str(p.path))
        return changed

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.ActivationChange and self.isActiveWindow():
            self.check_external()
        super().changeEvent(event)

    # -------------------------------------------------------- quick actions
    def action_contact(self) -> None:
        if self.current is None or self.current.read_only_reason:
            return
        r = self.prompter.contact(self, self.today())
        if r:
            self.editor.record_contact(*r)

    def action_gift(self) -> None:
        if self.current is None or self.current.read_only_reason:
            return
        r = self.prompter.gift(self, self.today())
        if r:
            self.editor.record_gift(*r)

    def action_new_person(self) -> None:
        if self.library is None:
            return
        r = self.prompter.new_person(self, lambda stem: (self.library.people_dir / f"{stem}.md").exists())
        if not r:
            return
        name, stem = r
        if not self._confirm_leave():
            return
        try:
            person = self.library.create_person(stem, name)
        except FileExistsError:
            self.prompter.info(self, "文件已存在", "这个文件名已经有人用了。")
            return
        except (ValueError, OSError, FrontmatterError):
            self.prompter.info(self, "没能新建", "请检查文件名，以及库目录能否写入。")
            return
        self.current = None
        self.people[person.stem] = person
        self.search.clear()
        self.tag_filter.setCurrentIndex(0)
        self._refill_list()
        self.select(person.stem)

    # ---------------------------------------------------------------- close
    def closeEvent(self, event) -> None:
        if self._confirm_leave():
            event.accept()
        else:
            event.ignore()
