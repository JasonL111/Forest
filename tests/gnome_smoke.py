"""Run with PYTHONPATH=src xvfb-run -a /usr/bin/python3 tests/gnome_smoke.py."""
from dataclasses import dataclass

from forest.gnome.window import ForestWindow
from gi.repository import Adw, Gio, GLib


@dataclass(frozen=True)
class Contact:
    key: str
    name: str
    subtitle: str


class Session:
    def __init__(self):
        self.notes = {"a": "Synthetic note A", "b": "Synthetic note B"}
        self.writes = []
        self.locked = False

    def contacts(self):
        assert not self.locked
        return [Contact("a", "Alex <Rivera>", "Gardener"),
                Contact("b", "Mina Park", "Designer")]

    def load(self, key):
        assert not self.locked
        return self.notes[key]

    def save(self, key, text):
        assert not self.locked
        self.notes[key] = text
        self.writes.append((key, text))

    def lock(self):
        assert not self.locked
        self.locked = True


def read(buffer):
    return buffer.get_text(*buffer.get_bounds(), True)


def verify():
    app = Adw.Application(application_id="io.github.jasonl111.Forest.Smoke",
                          flags=Gio.ApplicationFlags.NON_UNIQUE)
    assert app.register()
    session = Session()
    win = ForestWindow(app, session)
    try:
        win.present()
        ctx = GLib.MainContext.default()
        for _ in range(50):
            if not ctx.pending():
                break
            ctx.iteration(False)
        assert len(win.rows) == 2, "contact construction failed"
        alex, mina = win.rows
        assert alex.get_title() == "Alex <Rivera>", "name must stay literal"
        win.list.emit("row-activated", alex)
        first = win.editor.get_buffer()
        assert read(first) == session.notes["a"]
        assert not first.get_can_undo(), "initial load must not enter edit history"

        first.begin_user_action()
        first.insert(first.get_end_iter(), " edited")
        first.end_user_action()
        assert first.get_can_undo(), "in-contact edits must support undo"
        save = win.lookup_action("save")
        assert save.get_enabled()
        save.activate(None)
        assert session.writes == [("a", "Synthetic note A edited")]
        assert not save.get_enabled()

        win.list.emit("row-activated", mina)
        second = win.editor.get_buffer()
        assert second is not first
        assert read(first) == "" and not first.get_can_undo() and not first.get_can_redo()
        assert read(second) == "Synthetic note B"
        assert not second.get_can_undo() and not second.get_can_redo()

        win.lookup_action("lock").activate(None)
        locked = win.editor.get_buffer()
        assert session.locked and win.locked
        assert locked is not second and read(second) == ""
        assert read(locked) == "" and not locked.get_can_undo() and not locked.get_can_redo()
        assert win.list.get_first_child() is None
        assert not win.pending and win.key is None
        assert not save.get_enabled() and not win.search.get_sensitive()
        assert len(session.writes) == 1, "switching and locking must not save"
    finally:
        win.destroy()
        app.quit()


if __name__ == "__main__":
    verify()
    print("GNOME GTK smoke check passed")
