"""The contacts-import preview and write, against Apple's HIG (Progress
indicators, Lists and tables, Accessibility, Focus and selection, Writing).

All people are fictional; every write goes to a copy of the test library.
"""

from __future__ import annotations

from pathlib import Path

import pytest

QtWidgets = pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

from PySide6.QtCore import QEvent, Qt  # noqa: E402
from PySide6.QtGui import QKeyEvent  # noqa: E402
from PySide6.QtWidgets import QApplication, QHeaderView, QProgressBar  # noqa: E402

from forest import contacts_import as ci, i18n  # noqa: E402
from forest.gui import import_dialog  # noqa: E402
from forest.gui.import_dialog import (  # noqa: E402
    COL_ACTION, COL_NAME, COL_NOTE, COL_STEM, ImportDialog, WriteProgressDialog,
)
from forest.vault import Library  # noqa: E402

CONTACTS = Path(__file__).parent / "fixtures" / "contacts"


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def _library(lib_dir):
    library = Library(lib_dir)
    return library, (lambda s: library.exists(library.people_dir / f"{s}.md"))


def _dialog(lib_dir, name="iphone-30.vcf"):
    library, taken = _library(lib_dir)
    people = library.scan().people
    result = ci.parse((CONTACTS / name).read_bytes(), name)
    entries = ci.plan(result.contacts, people, taken)
    dlg = ImportDialog(None, result, entries, name, {p.stem: p.name for p in people}, taken)
    return dlg, entries


def _many(n: int) -> bytes:
    cards = [f"BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Test Person {i:03d}\r\n"
             f"EMAIL:test{i:03d}@example.invalid\r\nEND:VCARD\r\n" for i in range(n)]
    return "".join(cards).encode()


def _plan_many(library, taken, n):
    result = ci.parse(_many(n), "many.vcf")
    return ci.plan(result.contacts, library.scan().people, taken)


# ------------------------------------------------------------------ preview

def test_rows_are_named_for_assistive_tech(app, lib_dir):
    dlg, entries = _dialog(lib_dir)
    assert dlg.table.accessibleName() == "要导入的联系人"
    assert dlg.bulk.accessibleName() == "库里已有的人"
    for e, combo in zip(entries, dlg.combos):
        assert combo.accessibleName() == f"{e.contact.name} 的导入方式"
    dlg.deleteLater()


def test_merge_label_is_short_and_combos_line_up(app, lib_dir):
    dlg, entries = _dialog(lib_dir)
    row = next(i for i, e in enumerate(entries) if e.match)
    labels = [dlg.combos[row].itemText(k) for k in range(dlg.combos[row].count())]
    assert labels == ["跳过", "合并", "仍然新建"]        # 说明 names the person, not the combo
    widths = {c.minimumWidth() for c in dlg.combos}
    assert len(widths) == 1
    h = dlg.table.horizontalHeader()
    assert h.sectionResizeMode(COL_ACTION) == QHeaderView.ResizeMode.Interactive
    assert dlg.table.columnWidth(COL_ACTION) >= widths.pop()
    assert dlg.table.textElideMode() == Qt.TextElideMode.ElideMiddle   # addresses, file names
    for col in (COL_NAME, COL_NOTE):                                     # names, sentences
        delegate = dlg.table.itemDelegateForColumn(col)
        option = QtWidgets.QStyleOptionViewItem()
        delegate.initStyleOption(option, dlg.table.model().index(0, col))
        assert option.textElideMode == Qt.TextElideMode.ElideRight
    dlg.deleteLater()


def test_explanation_column_keeps_room_in_a_narrow_window(app, lib_dir):
    dlg, _entries = _dialog(lib_dir)
    dlg.show()
    dlg.resize(dlg.minimumWidth(), 520)
    app.processEvents()
    t = dlg.table
    assert dlg.width() <= 720                               # fits over a 720 px window
    assert t.columnWidth(COL_NOTE) >= import_dialog.NOTE_MIN
    assert t.columnWidth(COL_NAME) < dlg.preferred_widths[COL_NAME]
    dlg.resize(1100, 600)
    app.processEvents()
    for col, width in dlg.preferred_widths.items():         # sized to content, within a cap
        assert t.columnWidth(col) == width <= import_dialog.COLUMN_WIDTHS[col]
    assert t.columnWidth(COL_NOTE) > import_dialog.NOTE_MIN  # the spare room goes to 说明
    t.setColumnWidth(COL_NAME, 260)                         # the person's own width stays
    dlg.resize(dlg.minimumWidth(), 520)
    app.processEvents()
    assert t.columnWidth(COL_NAME) == 260
    dlg.close()
    dlg.deleteLater()


def test_focus_on_a_row_combo_selects_its_row(app, lib_dir):
    dlg, _entries = _dialog(lib_dir)
    dlg.show()
    app.processEvents()
    last = len(dlg.combos) - 1
    assert last > 0
    dlg.combos[last].setFocus(Qt.FocusReason.TabFocusReason)
    app.processEvents()
    assert [i.row() for i in dlg.table.selectionModel().selectedRows()] == [last]
    assert not dlg.table.tabKeyNavigation()                  # Tab leaves the table
    dlg.close()
    dlg.deleteLater()


def test_editable_file_names_say_so(app, lib_dir):
    dlg, entries = _dialog(lib_dir)
    new = next(i for i, e in enumerate(entries) if e.action == ci.CREATE)
    skip = next(i for i, e in enumerate(entries) if e.action == ci.SKIP)
    assert "F2" in dlg.table.item(new, COL_STEM).toolTip()
    assert dlg.table.item(new, COL_STEM).flags() & Qt.ItemFlag.ItemIsEditable
    assert dlg.table.item(skip, COL_STEM).toolTip() == ""
    assert not dlg.table.item(skip, COL_STEM).flags() & Qt.ItemFlag.ItemIsEditable
    dlg.deleteLater()


def test_file_name_error_shows_at_the_row_with_a_real_example(app, lib_dir):
    dlg, entries = _dialog(lib_dir)
    dlg.show()
    app.processEvents()
    rows = [i for i, e in enumerate(entries) if e.action == ci.CREATE]
    bad = rows[-1]
    dlg.table.item(bad, COL_STEM).setText("Bad Name")
    dlg.ok_button.click()
    app.processEvents()
    assert dlg.isVisible() and dlg.error.isVisible()
    assert "xiao-wang" not in dlg.error.text()
    suggestion = ci.stem_for(entries[bad].contact, lambda s: False)
    assert suggestion.split("-")[0] in dlg.error.text()
    assert dlg.table.currentRow() == bad and dlg.table.currentColumn() == COL_STEM
    assert dlg.table.state() == dlg.table.State.EditingState   # the name is open to fix
    # Fixing the name clears the message without another click.
    dlg.table.closePersistentEditor(dlg.table.item(bad, COL_STEM))
    dlg.table.setCurrentCell(0, COL_NAME)
    dlg.table.item(bad, COL_STEM).setText("a-fine-new-name")
    assert not dlg.error.isVisible()
    dlg.close()
    dlg.deleteLater()


def test_check_stems_still_answers_with_text(app, lib_dir):
    library, taken = _library(lib_dir)
    entries = _plan_many(library, taken, 2)
    entries[1].stem = entries[0].stem
    assert import_dialog.find_stem_problem(entries, taken)[0] == 1
    assert "已经有人用了" in import_dialog.check_stems(entries, taken)


def test_import_is_the_default_and_cancel_is_not(app, lib_dir):
    dlg, _entries = _dialog(lib_dir)
    buttons = dlg.findChildren(QtWidgets.QPushButton)
    cancel = next(b for b in buttons if b.text() == "取消")
    assert dlg.ok_button.isDefault() and not cancel.isDefault() and not cancel.autoDefault()
    dlg.show()
    app.processEvents()
    QApplication.sendEvent(dlg, QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Escape, Qt.KeyboardModifier.NoModifier))
    assert not dlg.isVisible()
    dlg.deleteLater()


def test_english_titles_and_buttons_use_title_case(app, lib_dir):
    i18n.set_language(i18n.EN_)
    dlg, entries = _dialog(lib_dir)
    assert dlg.windowTitle() == "Import Contacts"
    assert dlg.bulk.itemText(0) == "Skip All" and dlg.bulk.itemText(1) == "Merge All"
    assert dlg.ok_button.text().startswith("Import ") and dlg.ok_button.text().endswith(("Person", "People"))
    row = next(i for i, e in enumerate(entries) if e.match)
    assert dlg.combos[row].itemText(2) == "Add Anyway"
    p = WriteProgressDialog(None, 80)
    assert p.windowTitle() == "Importing Contacts" and p.stop_button.text() == "Stop"
    assert import_dialog.result_message(import_dialog.Outcome(stopped=True, left=3))[0] == "Import Stopped"
    dlg.deleteLater()
    p.deleteLater()


# -------------------------------------------------------------- writing

def test_small_imports_need_no_progress_window(app, lib_dir, monkeypatch):
    library, taken = _library(lib_dir)
    entries = _plan_many(library, taken, import_dialog.PROGRESS_FROM - 1)
    monkeypatch.setattr(import_dialog, "WriteProgressDialog", None)   # would fail if used
    out = import_dialog.write_with_progress(None, library, entries)
    assert len(out.created) == import_dialog.PROGRESS_FROM - 1 and not out.stopped


def test_progress_is_determinate_and_counts_every_note(app, lib_dir, monkeypatch):
    library, taken = _library(lib_dir)
    n = import_dialog.PROGRESS_FROM + 12
    entries = _plan_many(library, taken, n)
    seen = []

    class Watched(WriteProgressDialog):
        def set_done(self, done):
            super().set_done(done)
            seen.append((self.bar.minimum(), self.bar.maximum(), self.bar.value(), self.status.text()))

    monkeypatch.setattr(import_dialog, "WriteProgressDialog", Watched)
    monkeypatch.setattr(import_dialog, "TICK_SECONDS", 0)       # one note per turn
    out = import_dialog.write_with_progress(None, library, entries)
    assert len(out.created) == n and not out.stopped and out.left == 0
    assert all(lo == 0 and hi == n for lo, hi, _v, _t in seen)   # a real range, not a busy bar
    assert [v for _lo, _hi, v, _t in seen][-1] == n
    assert any(f"/ {n} 人" in text for *_x, text in seen)
    assert {p.stem for p in library.scan().people} >= set(out.created)


def test_stop_keeps_whole_notes_and_says_what_is_left(app, lib_dir, monkeypatch):
    library, taken = _library(lib_dir)
    n = import_dialog.PROGRESS_FROM + 30
    entries = _plan_many(library, taken, n)
    before = {p.stem for p in library.scan().people}

    class StopEarly(WriteProgressDialog):
        def set_done(self, done):
            super().set_done(done)
            if done == 7:
                assert self.stop_button.isEnabled() and not self.stop_button.isDefault()
                self.reject()                                    # Esc stops, like the button
                assert not self.stop_button.isEnabled()

    monkeypatch.setattr(import_dialog, "WriteProgressDialog", StopEarly)
    monkeypatch.setattr(import_dialog, "TICK_SECONDS", 0)
    out = import_dialog.write_with_progress(None, library, entries)
    assert out.stopped and len(out.created) == 7 and out.left == n - 7
    scan = library.scan()
    assert not scan.errors and not scan.has_temporary_files
    assert {p.stem for p in scan.people} == before | set(out.created)   # each one whole
    title, text = import_dialog.result_message(out)
    assert title == "导入已停止"
    assert "新建 7 人" in text and f"另外 {n - 7} 人没有导入" in text


def test_nothing_is_written_while_the_library_is_locked(app, lib_dir, monkeypatch):
    library, taken = _library(lib_dir)
    n = import_dialog.PROGRESS_FROM + 5
    entries = _plan_many(library, taken, n)
    locked = {"ticks": 0}

    def paused():
        # Locked for the first few turns of the loop: nothing may be written then.
        locked["ticks"] += 1
        if locked["ticks"] <= 5:
            assert not any(library.exists(library.people_dir / f"{e.stem}.md") for e in entries)
            return True
        return False

    monkeypatch.setattr(import_dialog, "TICK_SECONDS", 0)
    monkeypatch.setattr(import_dialog, "PAUSED_POLL_MS", 1)
    out = import_dialog.write_with_progress(None, library, entries, paused=paused)
    assert locked["ticks"] > 5 and len(out.created) == n


def test_a_stop_during_the_lock_waits_for_the_unlock(app, lib_dir, monkeypatch):
    """The lock hides every window; the progress window must not close (and
    be shown again by the unlock) behind it."""
    library, taken = _library(lib_dir)
    entries = _plan_many(library, taken, import_dialog.PROGRESS_FROM + 5)
    state = {"ticks": 0, "dlg": None}

    class Remember(WriteProgressDialog):
        def __init__(self, *a):
            super().__init__(*a)
            state["dlg"] = self
            self.request_stop()                     # asked for just before the lock

    def paused():
        state["ticks"] += 1
        if state["ticks"] <= 3:
            assert state["dlg"].result() == 0 and state["dlg"].isVisible()
            return True
        return False

    monkeypatch.setattr(import_dialog, "WriteProgressDialog", Remember)
    monkeypatch.setattr(import_dialog, "PAUSED_POLL_MS", 1)
    out = import_dialog.write_with_progress(None, library, entries, paused=paused)
    assert state["ticks"] > 3 and out.stopped and not out.created


def test_progress_window_has_a_named_bar_and_no_close_button(app):
    p = WriteProgressDialog(None, 120)
    bar = p.findChild(QProgressBar)
    assert bar.accessibleName() == "导入进度" and bar.maximum() == 120
    assert not p.windowFlags() & Qt.WindowType.WindowCloseButtonHint
    p.set_done(40)
    assert p.status.text() == "正在写入第 41 / 120 人…"
    p.deleteLater()


def test_result_message_unchanged_when_finished(app):
    out = import_dialog.Outcome(created=["a"], merged=["b", "b"], skipped=2, kept=1)
    title, text = import_dialog.result_message(out)
    assert title == "导入完成"
    assert text.startswith("新建 1 人，合并 1 人，跳过 2 人。")
    out.failed = ["X"]
    assert import_dialog.result_message(out)[0] == "部分没有导入"
