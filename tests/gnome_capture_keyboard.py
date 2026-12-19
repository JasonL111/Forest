"""Optional GTK smoke for keyboard navigation through the Capture preview."""
from time import monotonic, sleep
from types import SimpleNamespace

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from forest.i18n import EN_, set_language
from forest.gnome.capture_preview import CapturePreview


def wait_for_allocation(*widgets):
    # Focus order can depend on the widget allocation. present() alone only
    # requests a frame; wait until both controls actually have a layout.
    context = GLib.MainContext.default()
    deadline = monotonic() + 2
    while monotonic() < deadline:
        context.iteration(False)
        if all(w.get_mapped() and w.get_width() > 0 and w.get_height() > 0
               for w in widgets):
            return
        sleep(0.01)
    raise AssertionError("Capture draft and review button never received an allocation")


def verify():
    Adw.init()
    set_language(EN_)
    window = Adw.Window(default_width=430, default_height=680)
    capture = CapturePreview()
    window.set_content(capture)
    window.present()
    try:
        wait_for_allocation(capture.draft, capture.review_button)
        capture.draft.get_buffer().set_text("A fictional note.")
        assert capture.draft.grab_focus()
        assert not capture.draft.get_accepts_tab(), "Tab must navigate, not insert whitespace"
        assert window.child_focus(Gtk.DirectionType.TAB_FORWARD)
        assert window.get_focus() is capture.review_button, "Tab must reach Review Sample"
        assert window.child_focus(Gtk.DirectionType.TAB_BACKWARD)
        focus = window.get_focus()
        # Honor GTK's own scroll-container focus stop, but don't permit a
        # focus loop or an unrelated control before returning to the draft.
        if focus is capture.draft.get_parent():
            assert window.child_focus(Gtk.DirectionType.TAB_BACKWARD)
            focus = window.get_focus()
        assert focus is capture.draft, f"Shift+Tab must return to the draft, got {focus!r}"

        capture.review()
        check, other = capture.selected
        row = check.get_ancestor(Adw.ActionRow)
        assert row is not None and row.get_activatable()
        assert row.get_activatable_widget() is check
        wait_for_allocation(row, check)
        assert check.grab_focus() and window.get_focus() is check
        assert check.get_accessible_role() == Gtk.AccessibleRole.CHECKBOX

        toggles = []
        check.connect("toggled", lambda button: toggles.append(button.get_active()))
        rows = row.get_parent()
        assert isinstance(rows, Gtk.ListBox) and rows.get_activate_on_single_click()
        # Exercise native dispatch paths, not synthetic mouse/key events:
        # the list's row signal and the focused checkbox's keybinding action.
        rows.emit("row-activated", row)
        assert toggles == [True] and not other.get_active()
        assert capture.selection_summary.get_text() == "1 selected · Preview only"
        assert check.activate()
        assert toggles == [True, False] and not other.get_active()
        assert capture.selection_summary.get_text() == "0 selected · Preview only"
    finally:
        window.destroy()


def verify_live_review():
    saved = []
    proposal = SimpleNamespace(name="Fictional <name>", change=SimpleNamespace(
        key="location", op="location", value="River District", source="River District"))
    other = SimpleNamespace(name="Second fictional contact", change=SimpleNamespace(
        key="location", op="location", value="Hilltown", source="Hilltown"))
    filing = SimpleNamespace(clear=lambda: None, prepare=lambda *_: (proposal, other),
                             commit=saved.append)
    window = Adw.Window(default_width=360, default_height=410)
    capture = CapturePreview(filing=filing)
    window.set_content(capture)
    window.present()
    try:
        wait_for_allocation(capture.draft, capture.review_button)
        draft = "Fictional note about River District and Hilltown."
        capture.draft.get_buffer().set_text(draft)
        capture.set_visible(False)
        capture.set_visible(True)
        wait_for_allocation(capture.draft, capture.review_button)
        assert capture._text() == draft
        capture.listen_button.emit("clicked")
        assert "microphone is off" in capture.voice_status.get_text() and not capture.voice.busy
        capture.offer(draft, ())
        wait_for_allocation(capture.back_button, capture.commit_button)
        assert all(not check.get_active() for check in capture.selected)
        assert not capture.commit_button.get_sensitive()
        capture.commit_button.emit("clicked")
        assert not saved
        capture.back()
        assert capture._text() == draft
        capture.offer(draft, ())
        capture.selected[0].set_active(True)
        assert capture.commit_button.get_sensitive() and not saved
        capture.commit_button.emit("clicked")
        assert saved == [(proposal,)]
        assert capture._text() == draft  # keep the draft if there were unfiled rows
        capture.lock()
        assert not capture._text() and not capture.proposals
    finally:
        window.destroy()


if __name__ == "__main__":
    verify()
    verify_live_review()
    print("GTK Capture draft keyboard navigation passed")
