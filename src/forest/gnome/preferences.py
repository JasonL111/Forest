"""Transient preferences for the disposable GNOME UI preview."""
from gi.repository import Adw, Gtk


class PreviewPreferences(Adw.PreferencesDialog):
    def __init__(self, *, language, due_days, set_language, set_due_days):
        super().__init__(title="Preferences")
        general = Adw.PreferencesPage(name="general", title="General",
                                      icon_name="preferences-system-symbolic")
        appearance = Adw.PreferencesGroup(title="Interface")
        self.language = Adw.ComboRow(title="Language",
                                     subtitle="Preview only. Language changes require a restart.",
                                     model=Gtk.StringList.new(["System", "Simplified Chinese", "English"]),
                                     selected=language)
        self.language.connect("notify::selected", lambda row, _: set_language(row.get_selected()))
        appearance.add(self.language)
        general.add(appearance)
        self.add(general)

        reminders = Adw.PreferencesPage(name="reminders", title="Reminders",
                                        icon_name="x-office-calendar-symbolic")
        upcoming = Adw.PreferencesGroup(title="Upcoming Contacts")
        adjustment = Gtk.Adjustment(value=due_days, lower=1, upper=365, step_increment=1,
                                    page_increment=7)
        self.due = Adw.SpinRow.new(adjustment, 1.0, 0)
        self.due.set_title("Show Contacts in Advance")
        self.due.set_subtitle("Number of days ahead to include in Today")
        self.due.connect("notify::value", lambda row, _: set_due_days(int(row.get_value())))
        upcoming.add(self.due)
        reminders.add(upcoming)
        self.add(reminders)
