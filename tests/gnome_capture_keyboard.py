"""Optional GTK smoke for keyboard navigation through the Capture preview."""
from time import monotonic, sleep

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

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
    finally:
        window.destroy()


if __name__ == "__main__":
    verify()
    print("GTK Capture draft keyboard navigation passed")
