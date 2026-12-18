"""The 「今天」 page against Apple's HIG: layout in a narrow window, hierarchy,
labels for assistive technology and the keyboard path.

Layout relations only, no pixel values.  All people are fictional
(tests/fixtures/library)."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

from PySide6.QtCore import QEvent, QPoint, Qt  # noqa: E402
from PySide6.QtGui import QKeySequence  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QComboBox, QLabel, QWidget  # noqa: E402

from forest import i18n  # noqa: E402
from forest import today as td  # noqa: E402
from forest.gui import today_view as tv  # noqa: E402
from forest.vault.library import Library  # noqa: E402
from test_gui import TODAY, app, lib, wait_for, win  # noqa: E402,F401

LONG_NAME = "Maximiliane Alexandra von Hohenstein-Waldenburg"
LONG_TASK = "寄一份病虫害识别的论文清单，包括近五年在广西和云南桉树种植园里的监测方法和防治效果对比"


def people_of(root):
    return Library(root).scan().people


def make_page(people, width=720):
    page = tv.TodayPage()
    page.show_today(td.build(people, TODAY), 7, people)
    page.resize(width, 900)
    page.show()
    for _ in range(3):
        QApplication.processEvents()
    return page


def rename(root, stem, old, new):
    f = root / "people" / f"{stem}.md"
    f.write_text(f.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")


def visible_actions(page):
    out = []
    for r in page.rows:
        out += [w for w in (r.button, r.menu_button) if w is not None and not w.isHidden()]
    return out


# ------------------------------------------------------------------ layout
def test_a_long_name_does_not_widen_the_page(app, lib):
    short = make_page(people_of(lib))
    base = short.column.minimumSizeHint().width()
    rename(lib, "lena-fischer", "name: Lena Fischer", f"name: {LONG_NAME}")
    long_ = make_page(people_of(lib))
    assert long_.column.minimumSizeHint().width() <= base
    assert long_.quick.person.sizeAdjustPolicy() != QComboBox.SizeAdjustPolicy.AdjustToContentsOnFirstShow
    # At 720 px every row's buttons stay inside the visible column.
    view = long_.scroll.viewport()
    for w in visible_actions(long_):
        right = w.mapTo(view, QPoint(w.width(), 0)).x()
        assert right <= view.width(), w.text()
    short.deleteLater()
    long_.deleteLater()


def test_long_text_ends_in_an_ellipsis_and_the_tooltip_has_it_all(app, lib):
    rename(lib, "chen-yu", "- [ ] 寄一份病虫害识别的论文清单", f"- [ ] {LONG_TASK}")
    page = make_page(people_of(lib))
    r = next(r for r in page.rows_in(tv.SECTION_TASKS) if r.title.text() == LONG_TASK)
    assert r.title.is_elided()
    assert r.title.shown_text().endswith("…") and r.title.shown_text() != LONG_TASK
    r.event(QEvent(QEvent.Type.ToolTip))
    assert LONG_TASK in r.toolTip()
    # A short title is not cut and its tooltip just says what a click does.
    short = next(r for r in page.rows_in(tv.SECTION_TODAY))
    assert not short.title.is_elided()
    short.event(QEvent(QEvent.Type.ToolTip))
    assert i18n.tr("打开 {name}", name=short.person_name) in short.toolTip()
    page.deleteLater()


# --------------------------------------------------------------- hierarchy
def test_headings_name_each_section_once_and_counts_stand_apart(app, lib):
    page = make_page(people_of(lib))
    titles = page.section_titles()
    assert page.title.text() not in titles                 # 「今天」 is the page, not a section
    assert titles[0] == "今天要联系" and page.section_count("今天要联系") == 1
    assert all(not t[-1].isdigit() for t in titles)
    count = page._heads()[0].findChild(QLabel, "SectionCount")
    head = page._heads()[0].findChild(QLabel, "CardTitle")
    assert count is not None and count.text() == "1"
    assert count.objectName() != head.objectName()        # styled apart: #SectionCount
    # Sections with nothing in them are left out rather than shown as 「0」.
    assert "最近互动" not in titles
    assert page.section_count("随手记录") is None
    page.deleteLater()


def test_subtitle_is_a_readable_date(app, lib):
    page = make_page(people_of(lib))
    assert page.subtitle.text() == "2027年3月5日星期五"
    assert TODAY.isoformat() not in page.subtitle.text()
    page.deleteLater()
    i18n.set_language(i18n.EN_)
    try:
        page = make_page(people_of(lib))
        assert page.subtitle.text() == "Friday, March 5, 2027"
        page.deleteLater()
    finally:
        i18n.set_language("zh")


def test_empty_library_says_so_once(app):
    page = make_page([])
    assert page.findChild(QLabel, "EmptyTitle").text() == "今天没有要处理的事"
    assert page.section_titles() == ["随手记录"]
    assert page.rows == []
    page.deleteLater()


def test_only_what_is_due_now_gets_the_accent(app, lib):
    page = make_page(people_of(lib))
    today_rows = page.rows_in(tv.SECTION_TODAY)
    assert today_rows and all(r.button.property("prominent") for r in today_rows)
    upcoming = page.rows_in(tv.SECTION_UPCOMING)
    assert upcoming and not any(r.button.property("prominent") for r in upcoming if r.button)
    tasks = page.rows_in(tv.SECTION_TASKS)
    assert all(bool(r.button.property("prominent")) == (r.tone == "overdue") for r in tasks)
    page.deleteLater()


# ----------------------------------------------------------------- labels
def test_row_controls_say_which_item_they_act_on(app, lib):
    page = make_page(people_of(lib))
    r = page.rows_in(tv.SECTION_TODAY)[0]
    assert r.button.accessibleName() == f"记一次联系：{r.title.text()}"
    assert r.pill.text() in r.button.accessibleDescription()
    assert r.menu_button.accessibleName() == f"{r.title.text()} 的更多操作"
    assert r.accessibleName() == r.title.text()
    assert page.quick.person.accessibleName() and page.quick.text.accessibleName()
    names = [w.accessibleName() for w in visible_actions(page)]
    assert len(names) == len(set(names))                    # none repeats
    page.deleteLater()


def test_task_rows_say_they_change_the_due_date(app, lib):
    page = make_page(people_of(lib))
    labels = {r.menu.actions()[0].text() for r in page.rows_in(tv.SECTION_TASKS)}
    assert labels <= {"改截止日期", "设截止日期"} and labels
    contact = page.rows_in(tv.SECTION_TODAY)[0]
    assert contact.menu.actions()[0].text() == "推迟提醒"
    page.deleteLater()


def test_rows_with_only_open_have_a_button_not_a_menu(app, lib):
    people = people_of(lib)
    for p in people:
        if p.stem == "chen-yu":
            p.read_only_reason = "symlink"
    page = make_page(people)
    r = page.rows_in(tv.SECTION_TODAY)[0]
    assert r.menu_button.isHidden()
    assert r.button.text() == "查看资料" and r.main_action == tv.OPEN
    assert r.pill.text() == "只读"
    r.event(QEvent(QEvent.Type.ToolTip))
    assert "不能在这里修改" in r.toolTip()
    page.deleteLater()


def test_right_click_offers_the_row_menu(app, lib):
    page = make_page(people_of(lib))
    r = page.rows_in(tv.SECTION_TODAY)[0]
    assert r.contextMenuPolicy() == Qt.ContextMenuPolicy.CustomContextMenu
    assert r.testAttribute(Qt.WidgetAttribute.WA_StyledBackground)   # for :hover
    page.deleteLater()


def test_english_titles_use_title_case(app, lib):
    i18n.set_language(i18n.EN_)
    try:
        page = make_page(people_of(lib))
        assert page.section_titles() == ["Get in Touch Today", "Coming Up", "To-Do", "Long Time No See", "Quick Note"]
        r = page.rows_in(tv.SECTION_TODAY)[0]
        assert r.button.text() == "Log Contact…"
        assert [a.text() for a in r.menu.actions() if not a.isSeparator()] == [
            "Remind Me Later", "Skip This Time", "View Profile"]
        assert page.btn_settings.text() == "Reminder Settings…"
        page.deleteLater()
    finally:
        i18n.set_language("zh")


# --------------------------------------------------------------- keyboard
def active(win):
    win.show()
    win.activateWindow()
    assert wait_for(QApplication.instance(), win.isActiveWindow, timeout=5.0), "window never activated"
    return win.reminders_page


def keyboard_to(win, widget):
    """Put the focus on ``widget`` the way a person would: with Tab."""
    widget.setFocus()
    QTest.keyClick(widget, Qt.Key.Key_Backtab)
    QTest.keyClick(win.focusWidget(), Qt.Key.Key_Tab)
    QApplication.processEvents()
    assert win.focusWidget() is widget


def test_keyboard_stays_on_the_page_after_an_action(win, lib):
    # QApplication.focusWidget() can be None on the offscreen platform; the
    # window's focusWidget() is the focused child of this window.
    page = active(win)
    path = lib / "people" / "chen-yu.md"
    before = path.read_bytes()
    task = next(r for r in page.rows_in(tv.SECTION_TASKS) if r.title.text() == "寄一份病虫害识别的论文清单")
    index = page.rows.index(task)
    keyboard_to(win, task.button)
    QTest.keyClick(task.button, Qt.Key.Key_Space)
    # The offscreen platform drops window activation when the page rebuilds
    # (it did before these changes too); a desktop window stays active.
    active(win)
    # The change is written and the result's 撤销 has the focus, so it is
    # read out and Return takes it back.
    assert path.read_bytes() != before
    assert not page.undo_bar.isHidden()
    assert win.focusWidget() is page.undo_button
    assert page.undo_bar.accessibleName() == page.undo_label.text()
    QTest.keyClick(page.undo_button, Qt.Key.Key_Return)
    active(win)
    assert path.read_bytes() == before and page.undo_bar.isHidden()
    # ... and the keyboard is back on the row it acted on, not at the top.
    back = win.focusWidget()
    assert back is not None and page.rows[min(index, len(page.rows) - 1)].isAncestorOf(back)
    # Tab carries on down the page from there.
    QTest.keyClick(back, Qt.Key.Key_Tab)
    assert page.isAncestorOf(win.focusWidget())


def test_a_click_leaves_the_focus_alone(win, lib):
    """Only a keyboard user is moved to 撤销; a click doesn't jump the focus."""
    page = active(win)
    task = next(r for r in page.rows_in(tv.SECTION_TASKS) if r.title.text() == "寄一份病虫害识别的论文清单")
    page.scroll.ensureWidgetVisible(task.button)
    QApplication.processEvents()
    QTest.mouseClick(task.button, Qt.MouseButton.LeftButton)
    QApplication.processEvents()
    assert not page.undo_bar.isHidden()
    assert win.focusWidget() is not page.undo_button


def test_ctrl_z_undoes_the_last_change_from_the_page(win, lib):
    """Ctrl+Z on the page is the window's Edit › Undo; the page adds no
    shortcut of its own, which would make the key ambiguous."""
    page = active(win)
    undo = QKeySequence(QKeySequence.StandardKey.Undo)
    assert not [a for w in [page, *page.findChildren(QWidget)] for a in w.actions()
                if undo in a.shortcuts()]
    path = lib / "people" / "chen-yu.md"
    before = path.read_bytes()
    task = next(r for r in page.rows_in(tv.SECTION_TASKS) if r.title.text() == "寄一份病虫害识别的论文清单")
    task.button.click()
    active(win)
    assert path.read_bytes() != before
    page.rows[0].focus_target().setFocus()
    QTest.keySequence(win.focusWidget(), undo)
    QApplication.processEvents()
    assert path.read_bytes() == before
    assert page.undo_bar.isHidden()


def test_tab_walks_the_page_top_to_bottom(win):
    """Header, then each row's action and ⋯ in order, then 随手记录; every
    stop has a name (HIG Keyboards, Accessibility)."""
    page = active(win)
    page.btn_settings.setFocus(Qt.FocusReason.TabFocusReason)
    stops = []
    w = win.focusWidget()
    while page.isAncestorOf(w) and w not in stops and len(stops) < 60:
        stops.append(w)
        QTest.keyClick(w, Qt.Key.Key_Tab)
        w = win.focusWidget()
    expected = [page.btn_settings]
    for r in page.rows:
        expected += [x for x in (r.button, r.menu_button) if x is not None and not x.isHidden()]
    assert stops[:len(expected)] == expected
    assert page.quick.person in stops[len(expected):]
    assert all(s.accessibleName() or (hasattr(s, "text") and s.text()) for s in stops)


def test_a_rebuild_keeps_the_keyboard_on_the_same_row(win):
    """When the page is shown again with nothing to undo, the keyboard stays
    on the row at the same place rather than falling to the window's top."""
    page = active(win)
    row = page.rows[1]
    keyboard_to(win, row.focus_target())
    page.show_today(page.data, 7, list(win.people.values()))
    QApplication.processEvents()
    assert win.focusWidget() is page.rows[1].focus_target()
    assert row not in page.rows                             # a new row, same place


def in_view(page, widget):
    view = page.scroll.viewport()
    top = widget.mapTo(view, QPoint(0, 0)).y()
    return top >= 0 and top + widget.height() <= view.height()


def test_focus_moved_for_the_user_is_scrolled_into_view(win):
    """When the page moves the keyboard focus (to 撤销 at the top after an
    action, or back to a row), it scrolls there: the focus is never off
    screen (HIG Focus and selection)."""
    win.resize(720, 520)
    page = active(win)
    last = page.rows[-1].focus_target()
    keyboard_to(win, last)
    page.scroll.ensureWidgetVisible(last)
    QApplication.processEvents()
    assert not in_view(page, page.btn_settings)
    page.show_undo("done")
    page._keyboard_focus(page.undo_button)
    QApplication.processEvents()
    assert win.focusWidget() is page.undo_button and in_view(page, page.undo_button)
    page._keyboard_focus(last)
    QApplication.processEvents()
    assert in_view(page, last)
