"""Optional GTK smoke for keyboard navigation through the Capture preview."""
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

from forest.gnome.capture_preview import CapturePreview


def verify():
    Adw.init()
    window = Adw.Window(default_width=430, default_height=680)
    capture = CapturePreview()
    window.set_content(capture)
    window.present()
    try:
        capture.draft.get_buffer().set_text("A fictional note.")
        assert capture.draft.grab_focus()
        assert not capture.draft.get_accepts_tab(), "Tab must navigate, not insert whitespace"
        assert window.child_focus(Gtk.DirectionType.TAB_FORWARD)
        assert window.get_focus() is capture.review_button, "Tab must reach Review Sample"
        assert window.child_focus(Gtk.DirectionType.TAB_BACKWARD)
        assert window.get_focus() is capture.draft, "Shift+Tab must return to the draft"
    finally:
        window.destroy()


if __name__ == "__main__":
    verify()
    print("GTK Capture draft keyboard navigation passed")
