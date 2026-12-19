"""Exercise G06 on disposable plain and private libraries under GTK."""
from tempfile import TemporaryDirectory
import sys

from forest.gnome.library_adapter import LibraryAdapter
from forest.gnome.window import ForestWindow
from forest.i18n import set_language, tr
from gi.repository import Adw, Gio, GLib, Gtk


def settle():
    loop = GLib.MainLoop()
    GLib.timeout_add(100, loop.quit)
    loop.run()


def verify(app, password, width, language):
    with TemporaryDirectory() as root:
        session = LibraryAdapter()
        session.create(root, password=password)
        w = ForestWindow(app, session)
        set_language(language)
        w._translate_controls()
        w.set_default_size(width, 294 if width == 360 else 680)
        w.present()
        settle()
        ui = w.contacts_ui

        def command(name):
            action = w.lookup_action(name)
            assert action.get_enabled()
            action.activate(None)
            settle()
            return w.get_visible_dialog()

        def create(name, stem=""):
            dialog = command("new-contact")
            dialog.name.set_text("   ")
            assert not dialog.create.get_sensitive()
            dialog.name.set_text(name)
            dialog.stem.set_text(stem)
            assert dialog.create.has_css_class("suggested-action")
            assert dialog.get_default_widget() is dialog.create
            dialog.create.emit("clicked")
            settle()
            assert not dialog.name.get_text() and not dialog.stem.get_text()
            assert w.list.get_selected_row().contact.key == w.key
            assert w.identity_name.get_text() == name and w.split.get_show_content()
            if width != 360:
                assert w.get_focus() is w.list.get_selected_row(), w.get_focus()
            return w.key

        def confirm(trash, choice):
            settle()
            alert = w.get_visible_dialog()
            assert alert.get_default_response() == alert.get_close_response() == "cancel"
            assert alert.get_response_appearance("delete") == Adw.ResponseAppearance.DESTRUCTIVE
            alert.emit("response", choice)
            alert.force_close()
            settle()
            assert w.get_visible_dialog() is trash

        w.search.set_text("unmatched")
        key = create("小林")
        command("trash-contact")
        assert not w.rows and not w.key and not w.identity_name.get_text()
        ui.undo.emit("button-clicked")
        settle()
        assert w.rows[0].contact.key == key and not session.trash_entries()
        w._open_today_contact(key)
        command("trash-contact")
        trash = command("trash")
        assert trash.entries[0].name == key + ".md"
        trash.buttons[0].emit("clicked")
        assert not trash.entries and trash.status.get_visible() and not ui.entry
        trash.close()
        settle()
        create("Sam", "sam")
        command("trash-contact")
        create("Another Sam", "sam")
        trash = command("trash")
        trash.buttons[0].emit("clicked")
        assert len(trash.entries) == 1 and w.identity_name.get_text() == "Another Sam"
        trash.buttons[1].emit("clicked")
        confirm(trash, "cancel")
        assert len(session.trash_entries()) == 1
        trash.buttons[1].emit("clicked")
        confirm(trash, "delete")
        assert not session.trash_entries()
        trash.close()
        settle()
        command("trash-contact")
        w._open_today_contact(key)
        command("trash-contact")
        trash = command("trash")
        trash.buttons[2].emit("clicked")
        assert "2" in trash.confirmation.get_body()
        assert ("无法恢复" if language == "zh" else "cannot be undone") in trash.confirmation.get_body()
        confirm(trash, "delete")
        assert not session.trash_entries()
        trash.close()
        settle()
        create("Hidden", "hidden")
        command("trash-contact")
        undo = ui.undo
        trash = command("trash")
        row = trash.rows.get_first_child()
        trash.buttons[1].emit("clicked")
        alert = trash.confirmation
        w._lock()
        assert not row.get_title() and not trash.entries and not alert.get_body()
        assert not ui.entry and not ui.dialog and not w.rows
        session.unlock(password)
        alert.emit("response", "delete")
        undo.emit("button-clicked")
        assert len(session.trash_entries()) == 1
        w.destroy()
        w = ForestWindow(app, session)
        w.present()
        draft = command("new-contact")
        draft.name.set_text("Secret")
        draft.stem.set_text("secret")
        w._lock()
        assert not draft.name.get_text() and not draft.stem.get_text()
        w.destroy()
        session.close()


if __name__ == "__main__":
    sys.excepthook = lambda *args: (sys.__excepthook__(*args), sys.exit(1))
    app = Adw.Application(application_id="io.github.jasonl111.Forest.ContactSmoke",
                          flags=Gio.ApplicationFlags.NON_UNIQUE)
    assert app.register()
    settings = Gtk.Settings.get_default()
    settings.set_property("gtk-enable-animations", False)
    verify(app, None, 960, "en")
    settings.set_property("gtk-xft-dpi", 144 * 1024)
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    verify(app, "synthetic-password", 360, "zh")
    print("GTK contact lifecycle passed")
