"""Transient preferences for the disposable GNOME UI preview."""
from gi.repository import Adw, Gtk


class PreviewPreferences(Adw.PreferencesDialog):
    def __init__(self, *, language, due_days, set_language, set_due_days):
        super().__init__(title="Preview Preferences", search_enabled=False)
        general = Adw.PreferencesPage(name="general", title="General")
        self.add(general)

        today = Adw.PreferencesGroup(
            title="Today",
            description="Changes only affect this preview and are not saved.",
        )
        adjustment = Gtk.Adjustment(value=due_days, lower=1, upper=365, step_increment=1,
                                    page_increment=7)
        self.due = Adw.SpinRow.new(adjustment, 1.0, 0)
        self.due.set_title("Reminder Look-Ahead")
        self.due.set_subtitle("Days ahead to show planned contacts in Today")
        self.due.connect("notify::value", lambda row, _: set_due_days(int(row.get_value())))
        today.add(self.due)
        general.add(today)

        interface = Adw.PreferencesGroup(title="Interface")
        self.language = Adw.ComboRow(
            title="Language",
            subtitle="You can try the selector, but this preview stays in English.",
            model=Gtk.StringList.new(["System", "Simplified Chinese", "English"]),
            selected=language,
        )
        self.language.connect("notify::selected", lambda row, _: set_language(row.get_selected()))
        interface.add(self.language)
        general.add(interface)
