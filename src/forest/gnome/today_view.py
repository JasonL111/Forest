"""Read-only native Today dashboard for the disposable preview."""
from gi.repository import Adw, Gtk


class TodayView(Gtk.Stack):
    def __init__(self, open_contact, find_contacts):
        super().__init__(vexpand=True)
        self.open_contact = open_contact
        self.groups = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24,
                              margin_start=24, margin_end=24, margin_top=24, margin_bottom=24)
        clamp = Adw.Clamp(maximum_size=680)
        clamp.set_child(self.groups)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(clamp)
        self.add_named(scroll, "summary")
        self.status = Adw.StatusPage(icon_name="x-office-calendar-symbolic")
        self.find_button = Gtk.Button(label="Find Contacts", halign=Gtk.Align.CENTER)
        self.find_button.connect("clicked", lambda *_: find_contacts())
        self.status.set_child(self.find_button)
        self.add_named(self.status, "status")

    def render(self, day, summary=None, *, locked=False, unavailable=False):
        while child := self.groups.get_first_child():
            self.groups.remove(child)
        if locked or unavailable or summary is None or (summary.empty() and not summary.bad_fields):
            self.status.set_title("Library Locked" if locked else "Could Not Read Today" if unavailable
                                  else "Nothing on the Agenda")
            self.status.set_description("Your reminders are hidden." if locked else
                                        "Reopen the library to try again." if unavailable else
                                        "Upcoming reminders and follow-ups will appear here.")
            self.find_button.set_visible(not locked and not unavailable)
            self.set_visible_child_name("status")
            return
        header = Gtk.Label(label=f"{day:%A, %B} {day.day}", xalign=0)
        header.add_css_class("title-1")
        self.groups.append(header)
        sections = (
            ("Reach Out Today", [(i.person, i.reason or "Contact reminder", i.date)
                                  for i in summary.contacts]),
            ("Coming Up", [(i.person, i.title or ("Birthday" if i.kind == "birthday"
                                                  else "Planned contact"), i.date)
                            for i in summary.upcoming]),
            ("Follow-Ups", [(person, task.title, task.due) for person, task in summary.tasks]),
            ("Out of Touch", [(i.person, "Time to check in", i.last) for i in summary.quiet]),
            ("Recent Interactions", [(i.person, "Last contacted", i.last) for i in summary.recent]),
            ("Needs Review", [(person, "Invalid date or reminder", None)
                              for person, _ in summary.bad_fields]),
        )
        for title, items in sections:
            if not items:
                continue
            group = Adw.PreferencesGroup(title=title)
            self.groups.append(group)
            for person, detail, when in items:
                label = " · ".join(filter(None, (detail, when.isoformat() if when else "")))
                row = Adw.ActionRow(title=person.name, subtitle=label, use_markup=False,
                                    activatable=True)
                row.add_suffix(Gtk.Image(icon_name="go-next-symbolic"))
                row.connect("activated", lambda _, key=person.stem: self.open_contact(key))
                group.add(row)
        self.set_visible_child_name("summary")
