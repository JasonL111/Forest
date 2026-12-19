"""Disposable GTK assertions: PYTHONPATH=src python3 tests/gnome_today_settings_smoke.py."""
from datetime import date
from types import SimpleNamespace

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk

from forest.gnome.preferences import PreviewPreferences
from forest.gnome.today_view import TodayView, _date_label


def main():
    Adw.init()
    opened, searches, languages, horizons = [], [], [], []
    today = TodayView(opened.append, lambda: searches.append(True))
    now = date(2026, 12, 31)
    assert _date_label(now, None) == ""
    assert _date_label(now, now) == "Today"
    assert _date_label(now, date(2027, 1, 1)) == "Tomorrow"
    later = date(2027, 1, 2)
    assert _date_label(now, later) == f"{later:%b} 2, 2027"

    today.render(now)
    assert today.get_visible_child_name() == "status"
    assert today.find_button.get_visible()
    today.find_button.emit("clicked")
    assert searches == [True]
    person = SimpleNamespace(name="River <Test>", stem="test")
    reminder = SimpleNamespace(person=person, reason="Check in", date=now)
    summary = SimpleNamespace(empty=lambda: False, contacts=[reminder], upcoming=[], tasks=[],
                              quiet=[], recent=[], bad_fields=[])
    today.render(now, summary)
    assert today.get_visible_child_name() == "summary"
    assert today.groups.get_last_child().get_title() == "Reach Out Today"

    def action_row(widget):
        if isinstance(widget, Adw.ActionRow):
            return widget
        child = widget.get_first_child()
        while child is not None:
            found = action_row(child)
            if found is not None:
                return found
            child = child.get_next_sibling()
        return None

    row = action_row(today.groups)
    assert row.get_title() == person.name and not row.get_use_markup()
    assert row.get_subtitle() == "Check in · Today"
    assert row.get_activatable()
    row.emit("activated")
    assert opened == ["test"]
    today.render(now, locked=True)
    assert not today.find_button.get_visible() and today.groups.get_first_child() is None
    assert today.status.get_title() == "Library Locked"
    today.render(now, unavailable=True)
    assert not today.find_button.get_visible() and today.status.get_title() == "Could Not Read Today"

    preferences = PreviewPreferences(language=0, due_days=7, set_language=languages.append,
                                     set_due_days=horizons.append)
    assert not preferences.get_search_enabled()
    assert preferences.get_visible_page_name() == "general"
    assert "stays in English" in preferences.language.get_subtitle()
    preferences.language.set_selected(2)
    preferences.due.set_value(14)
    assert languages == [2] and horizons == [14]
    print("Today and preview preferences smoke passed")


if __name__ == "__main__":
    main()
