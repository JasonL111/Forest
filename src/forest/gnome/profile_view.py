"""The read-only Profile pane in the GNOME contact detail."""
from gi.repository import Adw, Gtk


class ProfileView(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=24,
                         valign=Gtk.Align.START)

    def clear(self):
        while child := self.get_first_child():
            self.remove(child)

    def render(self, profile):
        self.clear()
        if profile is None:
            self.append(Gtk.Label(label="Could not read this profile.", xalign=0, wrap=True))
            return
        repeat = {"once": "One time", "weekly": "Weekly", "monthly": "Monthly", "yearly": "Yearly"}
        entries = []
        for entry in profile.important:
            lead = (f"{entry.lead} day{'s' if entry.lead != 1 else ''} before"
                    if entry.lead else "On the date")
            entries.append((entry.title, f"{entry.date:%d %b %Y} · {repeat[entry.repeat]} · {lead}"))
        if profile.unsupported_dates:
            entries.append(("Some dates could not be displayed", "Stored data was not changed."))
        for title, items in (("Basic Information", profile.basic), ("Important Dates", entries),
                             ("Other", profile.other)):
            if items:
                group = Adw.PreferencesGroup(title=title)
                for label, value in items:
                    group.add(Adw.ActionRow(title=label, subtitle=value, use_markup=False,
                                            activatable=False))
                self.append(group)
        if self.get_first_child() is None:
            self.append(Gtk.Label(label="No profile details yet.", xalign=0, wrap=True))
