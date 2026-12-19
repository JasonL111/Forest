"""Design-only Capture workspace. Review is fixed sample data, never a write."""
from gi.repository import Adw, Gdk, Gtk


_SAMPLE = "Ask Alex about the seed exchange. Send Mina the workshop date."
_SUGGESTIONS = (
    ("Alex Rivera", "Follow up about the seed exchange", "Ask Alex about the seed exchange."),
    ("Mina Park", "Send the workshop date", "Send Mina the workshop date."),
)


class CapturePreview(Gtk.Stack):
    def __init__(self):
        super().__init__(vhomogeneous=False)
        self.locked = False
        self.selected = []
        self.draft = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, height_request=160,
                                  top_margin=12, bottom_margin=12, left_margin=12, right_margin=12)
        self.draft.update_property(
            [Gtk.AccessibleProperty.LABEL, Gtk.AccessibleProperty.DESCRIPTION],
            ["Capture draft", "Press Control and Enter to open the sample review."],
        )
        compose = self._page("compose", "Capture a Note",
                             "Design preview. No microphone, model, or library writing.")
        editor_group = Adw.PreferencesGroup(title="Draft",
                                           description="Type a note or load a fictional example.")
        compose.append(editor_group)
        editor = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                    min_content_height=160, max_content_height=260,
                                    propagate_natural_height=True)
        editor.set_child(self.draft)
        editor.add_css_class("card")
        editor_group.add(editor)
        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8,
                          halign=Gtk.Align.END, margin_top=8)
        fill = Gtk.Button(label="Load Sample Draft")
        fill.connect("clicked", lambda *_: self.load_sample())
        self.draft.get_buffer().connect("changed", lambda buffer:
                                        fill.set_sensitive(not buffer.get_char_count()))
        actions.append(fill)
        self.review_button = Gtk.Button(label="Review Sample")
        self.review_button.add_css_class("suggested-action")
        self.review_button.connect("clicked", lambda *_: self.review())
        actions.append(self.review_button)
        editor_group.add(actions)
        hint = Gtk.Label(label="The sample review shows fixed examples, not changes inferred from your draft.",
                         xalign=0, wrap=True)
        hint.add_css_class("dim-label")
        compose.append(hint)

        self.review_content = self._page("review", "Review Suggestions",
                                         "Fixed fictional examples. Nothing can be saved.")
        self.suggestions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self.review_content.append(self.suggestions)
        self.selection_summary = Gtk.Label(xalign=0, wrap=True)
        self.selection_summary.add_css_class("dim-label")
        review_actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        back = Gtk.Button(label="Back to Draft", halign=Gtk.Align.START)
        back.connect("clicked", lambda *_: self.back())
        self.selection_summary.set_hexpand(True)
        self.selection_summary.set_halign(Gtk.Align.END)
        self.selection_summary.set_valign(Gtk.Align.CENTER)
        review_actions.append(back)
        review_actions.append(self.selection_summary)
        self.review_content.append(review_actions)
        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self._key_pressed)
        self.add_controller(keys)
        status = Adw.StatusPage(icon_name="changes-prevent-symbolic", title="Capture Locked",
                                description="The preview draft and review were cleared.")
        self.add_named(status, "locked")
        self.set_visible_child_name("compose")

    def _page(self, name, title, message):
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        clamp = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        scroll.set_child(clamp)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16,
                      margin_start=16, margin_end=16, margin_top=24, margin_bottom=24)
        clamp.set_child(box)
        heading = Gtk.Label(label=title, xalign=0)
        heading.add_css_class("title-1")
        box.append(heading)
        description = Gtk.Label(label=message, xalign=0, wrap=True)
        description.add_css_class("dim-label")
        box.append(description)
        self.add_named(scroll, name)
        return box

    def load_sample(self):
        if not self.locked and not self.draft.get_buffer().get_char_count():
            self.draft.get_buffer().set_text(_SAMPLE)
            self.draft.grab_focus()

    def _clear_suggestions(self):
        self.selected.clear()
        while child := self.suggestions.get_first_child():
            self.suggestions.remove(child)
        self.selection_summary.set_text("")

    def review(self):
        if self.locked:
            return
        self._clear_suggestions()
        for person, suggestion, source in _SUGGESTIONS:
            group = Adw.PreferencesGroup(title=person)
            row = Adw.ActionRow(title=suggestion, subtitle=f"Source: {source}", use_markup=False)
            check = Gtk.CheckButton(valign=Gtk.Align.CENTER)
            check.update_property([Gtk.AccessibleProperty.LABEL], [f"Select {suggestion}"])
            check.connect("toggled", lambda *_: self._update_count())
            self.selected.append(check)
            row.add_prefix(check)
            row.set_activatable_widget(check)
            group.add(row)
            self.suggestions.append(group)
        self._update_count()
        self.set_visible_child_name("review")
        self.selected[0].grab_focus()

    def _update_count(self):
        count = sum(check.get_active() for check in self.selected)
        self.selection_summary.set_text(f"{count} selected · Preview only")

    def _key_pressed(self, _controller, key, _code, _modifiers):
        page = self.get_visible_child_name()
        if key == Gdk.KEY_Escape and page == "review":
            self.back()
            return True
        if (page == "compose" and key in (Gdk.KEY_Return, Gdk.KEY_KP_Enter)
                and _modifiers & Gdk.ModifierType.CONTROL_MASK):
            self.review()
            return True
        return False

    def back(self):
        if not self.locked:
            self.set_visible_child_name("compose")
            self._clear_suggestions()
            self.review_button.grab_focus()

    def lock(self):
        self.locked = True
        old_buffer = self.draft.get_buffer()
        old_buffer.set_enable_undo(False)
        old_buffer.set_text("")
        self.draft.set_buffer(Gtk.TextBuffer())
        self._clear_suggestions()
        self.set_visible_child_name("locked")
