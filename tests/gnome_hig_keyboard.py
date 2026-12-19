"""G14 X11 integration test. Run only in a private xvfb-run session."""
from subprocess import run
from unittest.mock import patch

import gi

gi.require_version("GdkX11", "4.0")
from gnome_smoke import Session, settle_frames, widget_descendants
from forest.gnome.window import ForestWindow
from gi.repository import Adw, GdkX11, Gio, Gtk


def press(key):
    run(["xdotool", "key", key], check=True)
    settle_frames()


def assert_fully_visible(widget, page):
    ok, bounds = widget.compute_bounds(page)
    assert ok and bounds.get_y() >= 0
    assert bounds.get_y() + bounds.get_height() <= page.get_height()


def check(app):
    session = Session()
    w = ForestWindow(app, session)
    w.set_default_size(360, 294)
    w.present()
    settle_frames()
    try:
        run(["xdotool", "windowfocus", str(GdkX11.X11Surface.get_xid(w.get_surface()))], check=True)
        assert w.split.get_collapsed() and w.search.get_mapped()
        for widget in (w.search, w.rows[0], w.edit_button, w.editor, w.save_button, w.cancel_button,
                       w.contact_switcher, w.clear_search, *w.menus, w.assistant_preview.mode,
                       w.assistant_preview.try_button, w.assistant_preview.stop_button,
                       w.capture_preview.draft, w.capture_preview.review_button):
            assert Gtk.test_accessible_has_property(widget, Gtk.AccessibleProperty.DESCRIPTION), widget
        assert not Gtk.test_accessible_has_relation(w.rows[0], Gtk.AccessibleRelation.DESCRIBED_BY)
        assert w.rows[0].grab_focus()
        press("m")
        press("i")
        assert w.search.get_text() == "mi" and not w.rows[0].get_visible()
        press("Escape")
        assert not w.search.get_text() and w.get_focus() is w.rows[0]
        press("ctrl+f")
        press("z")
        assert_fully_visible(w.clear_search, w.list_status)
        assert w.clear_search.get_mapped() and w.list_status.get_title() != w.status.get_title()
        press("Escape")
        press("Return")
        assert w.key == "a" and w.edit_button.get_mapped()
        assert not any(button.get_mapped() for button in w.menus)
        w.contact_switcher.set_active_name("profile")
        assert w.contact_views.get_visible_child_name() == "profile"
        w.contact_switcher.set_active_name("notes")
        press("ctrl+e")
        assert w.editing and not w.save_action.get_enabled()
        assert w.save_button.get_mapped() and not w.detail.get_can_pop()
        assert not w.sidebar.get_sensitive() and not w.switcher_bar.get_sensitive()
        assert not w.contact_switcher.get_sensitive() and not w.editor.get_accepts_tab()
        for key in ("alt+2", "alt+Left", "ctrl+f", "F10"):
            press(key)
            assert w.views.get_visible_child_name() == "contacts" and w.split.get_show_content()
            assert w.editing and not w.get_visible_dialog()
        press("Tab")
        assert w.get_focus() is not w.editor
        press("Escape")
        assert not w.editing and w.sidebar.get_sensitive() and not session.writes
        press("ctrl+e")
        w.editor.get_buffer().set_text("Uncommitted")
        with patch.object(session, "save", side_effect=OSError):
            press("ctrl+w")
            dialog = w.get_visible_dialog()
            assert dialog.get_default_response() == "save"
            assert dialog.get_extra_child().has_css_class("destructive-action")
            assert not any(label.get_layout().is_ellipsized() for label in widget_descendants(dialog)
                           if isinstance(label, Gtk.Label) and label.get_mapped())
            press("Return")
            assert w.get_mapped() and w.editing and w.pending["a"] == "Uncommitted"
        press("ctrl+s")
        assert session.writes == [("a", "Uncommitted")] and not w.editing
        press("alt+Left")
        assert w.get_focus() is w.rows[0]
        press("F10")
        assert sum(b.get_popover().get_mapped() for b in w.menus) == 1
        press("Escape")
        press("alt+2")
        assert_fully_visible(w.today_view.find_button, w.today_view.status)
        w.set_default_size(360, 640)
        settle_frames()
        assert w.today_view.status.get_description()
        w.set_default_size(360, 294)
        settle_frames()
        assert_fully_visible(w.today_view.find_button, w.today_view.status)
        press("alt+4")
        capture = w.capture_preview
        capture.load_sample()
        assert not capture.fill.get_visible()
        press("ctrl+Return")
        assert capture.result_header.get_mapped()
        for check in capture.selected:
            for relation in (Gtk.AccessibleRelation.LABELLED_BY, Gtk.AccessibleRelation.DESCRIBED_BY):
                assert not Gtk.test_accessible_has_relation(check, relation)
            assert Gtk.test_accessible_has_property(check, Gtk.AccessibleProperty.DESCRIPTION)
        press("alt+Left")
        assert capture.review_button.is_focus() and capture._text() and not capture.selected
        press("alt+3")
        assistant = w.assistant_preview
        assistant.question.grab_focus()
        press("ctrl+Return")
        for _ in range(8):
            if assistant.result_header.get_mapped():
                break
            settle_frames()
        assert assistant.result_header.get_mapped() and assistant.answer.get_text()
        press("Escape")
        assert assistant.question.is_focus() and not assistant.answer.get_text()
        press("ctrl+l")
        assert w.lock_page.get_mapped() and not w.views.get_mapped()
        assert not w.switcher_bar.get_mapped() and not capture._text()
        assert not any(w.lookup_action(name).get_enabled() for name in ("search", "today", "edit"))
    finally:
        w.destroy()


if __name__ == "__main__":
    app = Adw.Application(application_id="io.github.jasonl111.Forest.Keyboard",
                          flags=Gio.ApplicationFlags.NON_UNIQUE)
    assert app.register()
    settings = Gtk.Settings.get_default()
    settings.set_property("gtk-enable-animations", False)
    settings.set_property("gtk-decoration-layout", ":close")
    settings.set_property("gtk-xft-dpi", 144 * 1024)
    check(app)
    app.quit()
