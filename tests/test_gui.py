"""GUI tests, run headless with the Qt "offscreen" platform.

They are skipped where PySide6 is not installed, so the data-layer tests still
run everywhere.  All people are fictional (tests/fixtures/library).
"""

from __future__ import annotations

import datetime as dt
import difflib
import json
import os
import shutil
import stat
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

from PySide6.QtCore import QUrl  # noqa: E402

from forest import settings as settings_mod  # noqa: E402
from forest.gui.main_window import MainWindow  # noqa: E402
from forest.gui.preview import SafeBrowser  # noqa: E402
from forest.gui.widgets import DateEdit, TagEdit  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures" / "library"
TODAY = dt.date(2027, 3, 5)


@pytest.fixture(scope="session")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class FakePrompter:
    """Answers every dialog from a queue and records what was asked."""

    def __init__(self):
        self.answers: dict[str, list] = {}
        self.asked: list[tuple] = []

    def queue(self, kind, *values):
        self.answers.setdefault(kind, []).extend(values)

    def _next(self, kind, default=None):
        q = self.answers.get(kind) or []
        return q.pop(0) if q else default

    def unsaved(self, parent, name):
        self.asked.append(("unsaved", name))
        return self._next("unsaved", "cancel")

    def conflict(self, parent, name, reason):
        self.asked.append(("conflict", name, reason))
        return self._next("conflict", "cancel")

    def show_diff(self, parent, title, text):
        self.asked.append(("diff", text))

    def confirm_link(self, parent, url):
        self.asked.append(("link", url))
        return self._next("link", False)

    def contact(self, parent, today):
        self.asked.append(("contact", today))
        return self._next("contact")

    def reminder_settings(self, parent, due_days, stale_days):
        self.asked.append(("reminder_settings", due_days, stale_days))
        return self._next("reminder_settings")

    def gift(self, parent, today):
        self.asked.append(("gift", today))
        return self._next("gift")

    def new_person(self, parent, exists):
        self.asked.append(("new_person",))
        r = self._next("new_person")
        if r is not None:
            assert not exists(r[1])
        return r

    def choose_library(self, parent, start):
        return self._next("library")

    def info(self, parent, title, text):
        self.asked.append(("info", title))

    def kinds(self):
        return [a[0] for a in self.asked]


@pytest.fixture()
def lib(tmp_path):
    root = tmp_path / "library"
    shutil.copytree(FIXTURES, root)
    return root


@pytest.fixture()
def win(app, lib, tmp_path):
    prompter = FakePrompter()
    w = MainWindow(settings_mod.Settings(), settings_path=tmp_path / "cfg" / "settings.json",
                   prompter=prompter, today=lambda: TODAY)
    assert w.open_library(lib)
    yield w
    w.editor.set_person(None)
    w.current = None
    w.close()
    w.deleteLater()


def snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def diff_lines(before: bytes, after: bytes) -> list[str]:
    a = before.decode().splitlines()
    b = after.decode().splitlines()
    return [l for l in difflib.unified_diff(a, b, lineterm="", n=0)
            if l[:1] in "+-" and not l.startswith(("+++", "---"))]


# ------------------------------------------------------------------ list
def test_list_search_and_tags(win):
    assert sorted(win.visible_stems()) == ["alex-morgan", "chen-yu", "lena-fischer", "wang-xiao"]
    assert win.count_label.text() == "4 人"
    tags = [win.tag_filter.itemText(i) for i in range(win.tag_filter.count())]
    assert tags[0] == "全部标签" and "forestry" in tags and "校友" in tags

    win.search.setText("小王")              # alias
    assert win.visible_stems() == ["wang-xiao"]
    win.search.setText("lena")              # file name, any case
    assert win.visible_stems() == ["lena-fischer"]
    win.search.setText("LiDAR")             # body
    assert win.visible_stems() == ["lena-fischer"]
    win.search.setText("")
    win.tag_filter.setCurrentIndex(win.tag_filter.findText("forestry"))
    assert sorted(win.visible_stems()) == ["alex-morgan", "wang-xiao"]
    win.search.setText("王")
    assert win.visible_stems() == ["wang-xiao"]


def test_opening_a_non_library_is_refused(win, tmp_path):
    (tmp_path / "empty").mkdir()
    assert not win.open_library(tmp_path / "empty")
    assert "info" in win.prompter.kinds()


# ----------------------------------------------------------------- edits
def test_edit_one_field_changes_one_line(win, lib):
    path = lib / "people" / "lena-fischer.md"
    before = path.read_bytes()
    assert win.select("lena-fischer")
    win.editor.binding("org").widget.setText("Cascade Timber")
    assert win.windowTitle().startswith("* ") or win.editor.has_changes()
    assert win.save_current()
    after = path.read_bytes()
    assert diff_lines(before, after) == ["-org: Cascade Timber Co.", "+org: Cascade Timber"]
    assert not win.editor.has_changes()


def test_comment_after_value_is_kept(win, lib):
    path = lib / "people" / "lena-fischer.md"
    win.select("lena-fischer")
    win.editor.binding("role").widget.setText("Senior GIS analyst")
    assert win.save_current()
    assert "role: Senior GIS analyst  # 去年刚升职" in path.read_text(encoding="utf-8")


def test_untouched_save_writes_nothing(win, lib):
    before = snapshot(lib)
    mtimes = {p: p.stat().st_mtime_ns for p in (lib / "people").iterdir()}
    for stem in ["alex-morgan", "chen-yu", "lena-fischer", "wang-xiao"]:
        assert win.select(stem)
        assert not win.editor.has_changes(), stem
        assert win.save_current()
    assert snapshot(lib) == before
    assert {p: p.stat().st_mtime_ns for p in (lib / "people").iterdir()} == mtimes
    assert "unsaved" not in win.prompter.kinds()


def test_block_list_is_shown_but_kept_verbatim(win, lib):
    path = lib / "people" / "chen-yu.md"
    before = path.read_bytes()
    win.select("chen-yu")
    b = win.editor.binding("aliases")
    assert b is not None and not b.editable
    win.editor.binding("role").widget.setText("项目经理")
    assert win.save_current()
    assert diff_lines(before, path.read_bytes()) == ["-role: 经理", "+role: 项目经理"]


def test_tags_and_dates(win, lib):
    path = lib / "people" / "wang-xiao.md"
    before = path.read_bytes()
    win.select("wang-xiao")
    tags = win.editor.binding("tags").widget
    tags.remove("数据")
    tags.add("gis，python")
    win.editor.binding("met").widget.setText("2026-09-03")
    assert win.save_current()
    assert diff_lines(before, path.read_bytes()) == [
        "-tags: [同学, forestry, 数据]",
        "+tags: [同学, forestry, gis, python]",
        "-met: 2026-09-02",
        "+met: 2026-09-03",
    ]
    assert "gis" in [win.tag_filter.itemText(i) for i in range(win.tag_filter.count())]


def test_contact_fields_hidden_but_kept(win, lib):
    path = lib / "people" / "alex-morgan.md"
    before = path.read_bytes()
    win.select("alex-morgan")
    for key in ("last_contact", "next_contact", "next_reason"):
        assert win.editor.binding(key) is None
    assert "下次联系 2027-03-10" in win.editor.hint.text()
    win.editor.binding("org").widget.setText("OSU")
    assert win.save_current()
    after = path.read_bytes()
    assert b"next_contact: 2027-03-10" in after and b"next_reason:" in after
    assert len(diff_lines(before, after)) == 2


def test_bad_date_is_not_saved(win, lib):
    path = lib / "people" / "wang-xiao.md"
    before = path.read_bytes()
    win.select("wang-xiao")
    win.editor.binding("met").widget.setText("2027-02-30")
    assert not win.save_current()
    assert path.read_bytes() == before
    assert "info" in win.prompter.kinds()


def test_body_edit_and_crlf_preserved(win, lib):
    path = lib / "people" / "lena-fischer.md"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    win.rescan()
    win.select("lena-fischer")
    text = win.editor.body_edit.toPlainText()
    win.editor.body_edit.setPlainText(text.replace("LiDAR 的实习生", "LiDAR 的暑期实习生"))
    assert win.save_current()
    data = path.read_bytes()
    assert b"LiDAR \xe7\x9a\x84\xe6\x9a\x91\xe6\x9c\x9f" in data
    assert data.count(b"\r\n") == data.count(b"\n")


def test_unsaved_prompt_on_switch(win, lib):
    win.select("lena-fischer")
    win.editor.binding("org").widget.setText("Somewhere else")
    win.prompter.queue("unsaved", "cancel")
    assert not win.select("alex-morgan")
    assert win.current.stem == "lena-fischer"
    assert win.editor.binding("org").widget.text() == "Somewhere else"

    win.prompter.queue("unsaved", "discard")
    assert win.select("alex-morgan")
    assert b"Cascade Timber Co." in (lib / "people" / "lena-fischer.md").read_bytes()
    win.select("lena-fischer")
    assert win.editor.binding("org").widget.text() == "Cascade Timber Co."

    win.editor.binding("org").widget.setText("Saved on switch")
    win.prompter.queue("unsaved", "save")
    assert win.select("alex-morgan")
    assert b"org: Saved on switch" in (lib / "people" / "lena-fischer.md").read_bytes()


# --------------------------------------------------------- quick actions
def test_record_contact(win, lib):
    path = lib / "people" / "lena-fischer.md"
    before = path.read_bytes()
    win.select("lena-fischer")
    win.prompter.queue("contact", (TODAY, "咖啡", "聊了实习"))
    win.action_contact()
    assert win.save_current()
    assert diff_lines(before, path.read_bytes()) == [
        "-last_contact:", "+last_contact: 2027-03-05", "+- 2027-03-05 咖啡 聊了实习"]


def test_record_gift(win, lib):
    path = lib / "people" / "wang-xiao.md"
    before = path.read_bytes()
    win.select("wang-xiao")
    win.prompter.queue("gift", (TODAY, "一本书", "生日", "很喜欢"))
    win.action_gift()
    assert win.save_current()
    assert diff_lines(before, path.read_bytes()) == ["+| 2027-03-05 | 一本书 | 生日 | 很喜欢 |"]


def test_cancelled_quick_action_changes_nothing(win, lib):
    before = snapshot(lib)
    win.select("lena-fischer")
    win.action_contact()
    win.action_gift()
    assert not win.editor.has_changes()
    assert snapshot(lib) == before


def test_toggle_task(win, lib):
    from PySide6.QtCore import Qt
    path = lib / "people" / "alex-morgan.md"
    before = path.read_bytes()
    win.select("alex-morgan")
    lst = win.editor.tasks_list
    assert lst.count() == 2
    assert lst.item(0).checkState() == Qt.CheckState.Unchecked
    lst.item(0).setCheckState(Qt.CheckState.Checked)
    assert win.save_current()
    d = diff_lines(before, path.read_bytes())
    assert d == ["-- [ ] 把样地照片按编号整理好发给他", "+- [x] 把样地照片按编号整理好发给他"]
    assert win.editor.tasks_list.item(0).checkState() == Qt.CheckState.Checked


# ------------------------------------------------------------- conflicts
def test_conflict_cancel_keeps_both_versions(win, lib):
    path = lib / "people" / "lena-fischer.md"
    win.select("lena-fischer")
    win.editor.binding("org").widget.setText("Mine")
    outside = path.read_bytes().replace(b"GIS analyst", b"GIS lead")
    path.write_bytes(outside)
    win.prompter.queue("conflict", "diff", "cancel")
    assert not win.save_current()
    assert path.read_bytes() == outside
    kinds = win.prompter.kinds()
    assert kinds.count("conflict") == 2 and "diff" in kinds
    diff_text = next(a[1] for a in win.prompter.asked if a[0] == "diff")
    assert "+org: Mine" in diff_text and "-role: GIS lead" in diff_text
    assert win.editor.binding("org").widget.text() == "Mine"


def test_conflict_reload(win, lib):
    path = lib / "people" / "lena-fischer.md"
    win.select("lena-fischer")
    win.editor.binding("org").widget.setText("Mine")
    path.write_bytes(path.read_bytes().replace(b"GIS analyst", b"GIS lead"))
    win.prompter.queue("conflict", "reload")
    assert not win.save_current()
    assert win.editor.binding("role").widget.text() == "GIS lead"
    assert win.editor.binding("org").widget.text() == "Cascade Timber Co."
    assert not win.editor.has_changes()


def test_conflict_save_copy(win, lib):
    path = lib / "people" / "lena-fischer.md"
    win.select("lena-fischer")
    win.editor.binding("org").widget.setText("Mine")
    outside = path.read_bytes().replace(b"GIS analyst", b"GIS lead")
    path.write_bytes(outside)
    win.prompter.queue("conflict", "copy")
    assert win.save_current()
    assert path.read_bytes() == outside
    copies = list((lib / "people").glob("lena-fischer-copy-*.md"))
    assert len(copies) == 1
    assert b"org: Mine" in copies[0].read_bytes()
    assert stat.S_IMODE(copies[0].stat().st_mode) == 0o600


def test_conflict_deleted(win, lib):
    path = lib / "people" / "lena-fischer.md"
    win.select("lena-fischer")
    win.editor.binding("org").widget.setText("Mine")
    path.unlink()
    win.prompter.queue("conflict", "cancel")
    assert not win.save_current()
    assert ("conflict", "Lena Fischer", "deleted") in win.prompter.asked
    assert not path.exists()


def test_external_change_shows_reload_bar(win, lib):
    path = lib / "people" / "alex-morgan.md"
    win.select("alex-morgan")
    assert not win.check_external()
    assert win.ext_bar.isHidden()
    path.write_bytes(path.read_bytes().replace(b"Alex Morgan", b"Alexandra Morgan", 1))
    assert win.check_external()
    assert not win.ext_bar.isHidden()
    win.ext_reload.click()
    assert win.ext_bar.isHidden()
    assert win.editor.binding("name").widget.text() == "Alexandra Morgan"


def test_rescan_picks_up_new_and_removed_files(win, lib):
    shutil.copy(lib / "people" / "lena-fischer.md", lib / "people" / "lena-two.md")
    (lib / "people" / "chen-yu.md").unlink()
    win.rescan()
    assert sorted(win.visible_stems()) == ["alex-morgan", "lena-fischer", "lena-two", "wang-xiao"]


def test_read_only_symlink(win, lib):
    link = lib / "people" / "alias-link.md"
    link.symlink_to(lib / "people" / "alex-morgan.md")
    win.rescan()
    win.select("alias-link")
    assert not win.editor.banner.isHidden()
    assert not win.act_save.isEnabled()
    assert not win.editor.btn_contact.isEnabled()
    assert win.editor.body_edit.isReadOnly()


# ---------------------------------------------------------- new person
def test_new_person(win, lib):
    win.prompter.queue("new_person", ("赵六", "zhao-liu"))
    win.action_new_person()
    path = lib / "people" / "zhao-liu.md"
    assert path.exists()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert "name: 赵六" in path.read_text(encoding="utf-8")
    assert win.current.stem == "zhao-liu"
    assert "zhao-liu" in win.visible_stems()


# ------------------------------------------------------------- preview
def test_preview_links_ask_and_remote_images_blocked(app, tmp_path):
    opened = []
    answers = [False, True]
    asked = []

    def confirm(url):
        asked.append(url)
        return answers.pop(0)

    b = SafeBrowser(confirm=confirm, opener=opened.append)
    (tmp_path / "pic.png").write_bytes(b"")
    b.show_markdown("![x](https://example.invalid/t.png) ![y](pic.png) [link](https://example.invalid/)",
                    tmp_path)
    b.loadResource(2, QUrl("https://example.invalid/t.png"))
    b.loadResource(2, QUrl("http://example.invalid/u.png"))
    assert "https://example.invalid/t.png" in b.blocked
    assert "http://example.invalid/u.png" in b.blocked
    assert not any("pic.png" in u for u in b.blocked)
    b.anchorClicked.emit(QUrl("https://example.invalid/"))
    assert opened == []
    b.anchorClicked.emit(QUrl("https://example.invalid/"))
    assert [u.toString() for u in opened] == ["https://example.invalid/"]
    assert asked == ["https://example.invalid/"] * 2


def test_editor_preview_toggle(win):
    win.select("alex-morgan")
    win.editor.btn_preview.setChecked(True)
    assert win.editor.body_stack.currentWidget() is win.editor.preview
    assert "Avery" in win.editor.preview.toPlainText()
    win.editor.btn_preview.setChecked(False)
    assert win.editor.body_stack.currentWidget() is win.editor.body_edit


# ------------------------------------------------------------- widgets
def test_tag_edit(app):
    t = TagEdit()
    t.set_values(["a", "b"])
    t.add("c, d、e，a")
    assert t.values() == ["a", "b", "c", "d", "e"]
    t.remove("b")
    assert t.values() == ["a", "c", "d", "e"]
    t.input.setText("f")
    assert t.values() == ["a", "c", "d", "e", "f"]


def test_date_edit(app):
    d = DateEdit()
    d.setText("")
    assert d.is_valid()
    d.setText("2027-02-29")
    assert not d.is_valid()
    d.set_date(dt.date(2027, 3, 1))
    assert d.text() == "2027-03-01" and d.is_valid()


# ------------------------------------------------------------- settings
def test_settings_store_only_paths(win, lib, tmp_path):
    win.select("alex-morgan")
    win.editor.binding("org").widget.setText("OSU")
    win.save_current()
    path = tmp_path / "cfg" / "settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert set(data) == {"library", "recent_libraries", "stale_days", "due_days"}
    assert data["library"] == str(lib.resolve())
    text = path.read_text(encoding="utf-8")
    for word in ["Alex", "Morgan", "alex-morgan", "王晓", "OSU"]:
        assert word not in text
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


# ------------------------------------------------------------- reminders
def test_reminders_is_the_home_page(win):
    assert win.current is None
    assert win.content.currentWidget() is win.reminders_page
    assert win.nav_reminders.isChecked()
    assert win.nav_reminders.badge.text() == "3"
    assert win.reminders_page.section_titles() == [
        "该联系了  3", "答应过的事  5", "很久没联系  2", "还没有联系记录  1"]
    first = win.reminders_page.rows[0]
    assert first.stem == "chen-yu" and first.pill.text() == "过期 4 天"
    assert first.detail.text() == "春节后问候"


def test_reminder_row_opens_person(win):
    win.search.setText("Lena")
    row = next(r for r in win.reminders_page.rows if r.stem == "wang-xiao")
    row.clicked.emit(row.stem)
    assert win.current is not None and win.current.stem == "wang-xiao"
    assert win.content.currentWidget() is win.editor
    assert not win.nav_reminders.isChecked()
    assert win.search.text() == ""


def test_show_reminders_asks_about_unsaved_edits(win, lib):
    win.select("chen-yu")
    win.editor.binding("org").widget.setText("Somewhere")
    win.editor.binding("org").widget.textEdited.emit("Somewhere")
    win.prompter.queue("unsaved", "cancel")
    assert not win.show_reminders()
    assert win.current is not None and win.content.currentWidget() is win.editor
    win.prompter.queue("unsaved", "discard")
    assert win.show_reminders()
    assert win.current is None and win.content.currentWidget() is win.reminders_page
    assert b"Somewhere" not in (lib / "people" / "chen-yu.md").read_bytes()


def test_reminder_settings_are_saved(win, tmp_path):
    win.prompter.queue("reminder_settings", (30, 100))
    win.action_reminder_settings()
    assert [s.person.stem for s in win.reminders.stale] == ["wang-xiao"]
    assert win.reminders_page.section_titles()[0] == "该联系了  3"
    saved = json.loads((tmp_path / "cfg" / "settings.json").read_text())
    assert saved["due_days"] == 30 and saved["stale_days"] == 100


def test_contact_clears_due_next_contact(win, lib):
    path = lib / "people" / "chen-yu.md"
    before = path.read_bytes()
    win.select("chen-yu")
    win.prompter.queue("contact", (TODAY, "微信", "拜了晚年"))
    win.action_contact()
    assert win.prompter.asked[-1] == ("contact", TODAY)
    assert win.save_current()
    assert diff_lines(before, path.read_bytes()) == [
        "-last_contact: 2026-12-28", "-next_contact: 2027-03-01", "-next_reason: 春节后问候",
        "+last_contact: 2027-03-05", "+next_contact:", "+next_reason:",
        "+- 2027-03-05 微信 拜了晚年"]
    assert "chen-yu" not in [d.person.stem for d in win.reminders.due]
    assert win.nav_reminders.badge.text() == "2"


def test_contact_keeps_future_next_contact(win, lib):
    path = lib / "people" / "lena-fischer.md"
    before = path.read_bytes()
    win.select("lena-fischer")
    win.prompter.queue("contact", (TODAY, "邮件", "约了下周"))
    win.action_contact()
    assert win.save_current()
    diff = diff_lines(before, path.read_bytes())
    assert not any("next_" in d for d in diff)
    assert "lena-fischer" in [d.person.stem for d in win.reminders.due]


def test_contact_dialog_values(app):
    from forest.gui.dialogs import ContactDialog
    d = ContactDialog(None, TODAY)
    assert not hasattr(d, "next_date")
    d.occasion.setText("微信")
    assert d.values() == (TODAY, "微信", "")
    d.date.setText("2027-02-30")
    assert d.validate()
    d.date.setText("2027-03-01")
    assert d.values()[0] == dt.date(2027, 3, 1)
    d.deleteLater()


@pytest.mark.parametrize("installed, expected", [
    (["Noto Sans", "JetBrains Mono", "Alibaba PuHuiTi 3.0"], ["JetBrains Mono", "Alibaba PuHuiTi 3.0", "Noto Sans"]),
    (["Alibaba PuHuiTi", "Alibaba PuHuiTi 2.0", "Alibaba PuHuiTi 3.0"], ["Alibaba PuHuiTi 3.0", "Noto Sans"]),
    (["Alibaba PuHuiTi 3.0 85 Bold", "Alibaba PuHuiTi 3.0 55 Regular", "Alibaba PuHuiTi 3.0 35 Thin"],
     ["Alibaba PuHuiTi 3.0 55 Regular", "Noto Sans"]),
    (["Alibaba-PuHuiTi", "JetBrains Mono NL"], ["JetBrains Mono NL", "Alibaba-PuHuiTi", "Noto Sans"]),
    (["阿里巴巴普惠体 3.0"], ["阿里巴巴普惠体 3.0", "Noto Sans"]),
    (["Alibaba PuHuiTi 3.0 115 Black"], ["Noto Sans"]),             # a lone heavy weight is not used
    (["jetbrains mono"], ["jetbrains mono", "Noto Sans"]),
    (["Noto Sans", "Inter", "HarmonyOS Sans SC"], ["Noto Sans"]),
])
def test_font_families(installed, expected):
    from forest.gui.theme import font_families
    assert font_families("Noto Sans", installed) == expected


def test_ui_font_keeps_size_and_weight(app):
    from PySide6.QtGui import QFont
    from forest.gui.theme import ui_font
    base = QFont("Sans Serif", 11)
    base.setWeight(QFont.Weight.Medium)
    f = ui_font(base)
    assert f.pointSizeF() == 11 and f.weight() == QFont.Weight.Medium
    assert f.families()[-1] == base.family() or f.family() == base.family()
