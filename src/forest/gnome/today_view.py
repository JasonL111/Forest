"""Read-only native Today dashboard for the disposable preview."""
from datetime import date

from gi.repository import Adw, Gtk


def _date_label(day: date, when: date | None) -> str:
    if when is None:
        return ""
    distance = (when - day).days
    if distance == 0:
        return "Today"
    if distance == 1:
        return "Tomorrow"
    label = f"{when:%b} {when.day}"
    return f"{label}, {when.year}" if when.year != day.year else label


class TodayView(Gtk.Stack):
    def __init__(self, open_contact, find_contacts):
        super().__init__(vexpand=True)
        self.open_contact = open_contact
        self.groups = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24, valign=Gtk.Align.START,
                              margin_start=18, margin_end=18, margin_top=24, margin_bottom=24)
        clamp = Adw.Clamp(maximum_size=640, tightening_threshold=480)
        clamp.set_child(self.groups)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(clamp)
        self.add_named(scroll, "summary")
        self.status = Adw.StatusPage()
        self.status.add_css_class("compact")
        self.find_button = Gtk.Button(label="Find Contacts", halign=Gtk.Align.CENTER)
        self.find_button.connect("clicked", lambda *_: find_contacts())
        self.status.set_child(self.find_button)
        status_scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        status_scroll.set_child(self.status)
        self.add_named(status_scroll, "status")

    def render(self, day, summary=None, *, locked=False, unavailable=False):
        while child := self.groups.get_first_child():
            self.groups.remove(child)
        if locked or unavailable or summary is None or (summary.empty() and not summary.bad_fields):
            self.status.set_icon_name("changes-prevent-symbolic" if locked else
                                      "dialog-warning-symbolic" if unavailable else
                                      "forest-preview-today-symbolic")
            self.status.set_title("Library Locked" if locked else "Could Not Read Today" if unavailable
                                  else "Nothing on the Agenda")
            self.status.set_description("Your reminders are hidden." if locked else
                                        "Close and reopen the library to try again." if unavailable else
                                        "You have no reminders or follow-ups to review right now.")
            self.find_button.set_visible(not locked and not unavailable)
            self.set_visible_child_name("status")
            return
        intro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        heading = Gtk.Label(label=f"{day:%A, %B} {day.day}", xalign=0, wrap=True)
        heading.add_css_class("title-1")
        intro.append(heading)
        subtitle = Gtk.Label(label="Contact reminders and follow-ups", xalign=0, wrap=True)
        subtitle.add_css_class("dim-label")
        intro.append(subtitle)
        self.groups.append(intro)
        sections = (
            ("Reach Out Today", [(i.person, i.reason or "Contact reminder", i.date)
                                  for i in summary.contacts]),
            ("Follow-Ups", [(person, task.title, task.due) for person, task in summary.tasks]),
            ("Coming Up", [(i.person, i.title or ("Birthday" if i.kind == "birthday"
                                                  else "Planned contact"), i.date)
                            for i in summary.upcoming]),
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
                label = " · ".join(filter(None, (detail, _date_label(day, when))))
                row = Adw.ActionRow(title=person.name, subtitle=label, use_markup=False,
                                    activatable=True)
                chevron = Gtk.Image(icon_name="go-next-symbolic", valign=Gtk.Align.CENTER)
                chevron.add_css_class("dim-label")
                row.add_suffix(chevron)
                row.connect("activated", lambda _, key=person.stem: self.open_contact(key))
                group.add(row)
        self.set_visible_child_name("summary")
