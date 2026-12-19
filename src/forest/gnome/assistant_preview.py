"""Design-only Assistant workspace. No model or library is available here."""
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

from ..llm import prompts


_LABELS = {
    prompts.CHAT: "Free Chat", prompts.ASK: "People Q&A",
    prompts.DRAFT: "Draft Message", prompts.TOPICS: "Meeting Prep",
}
_SAMPLE_CONTACTS = ("Alex Rivera", "Mina Park", "Renée Dubois")


class AssistantPreview(Gtk.ScrolledWindow):
    def __init__(self):
        super().__init__(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
        self.references = set()
        self.source_id = 0
        self.locked = False
        clamp = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        self.set_child(clamp)
        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20,
                               margin_top=24, margin_bottom=24, margin_start=24, margin_end=24)
        clamp.set_child(self.content)

        self.notice = Adw.Banner(title="Design preview. No AI, model, or contact notes are accessed.",
                                 revealed=True)
        self.content.append(self.notice)
        controls = Adw.PreferencesGroup(title="Conversation")
        self.mode = Adw.ComboRow(title="Mode", selected=prompts.TASKS.index(prompts.CHAT),
                                 model=Gtk.StringList.new([_LABELS[t] for t in prompts.TASKS]))
        self.mode.connect("notify::selected", self._mode_changed)
        controls.add(self.mode)
        self.content.append(controls)

        references = Adw.PreferencesGroup(title="References",
                                          description="Fictional names only. Nothing is sent.")
        self.reference_summary = Adw.ActionRow(title="No contact notes")
        self.picker = Gtk.MenuButton(label="Add Reference", valign=Gtk.Align.CENTER)
        popover = Gtk.Popover()
        self.options = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6,
                               margin_top=8, margin_bottom=8, margin_start=8, margin_end=8)
        popover.set_child(self.options)
        self.picker.set_popover(popover)
        self.reference_summary.add_suffix(self.picker)
        references.add(self.reference_summary)
        self.reference_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.reference_list.add_css_class("boxed-list")
        self.content.append(references)
        self.content.append(self.reference_list)

        question_label = Gtk.Label(label="Your Message", xalign=0)
        question_label.add_css_class("heading")
        self.content.append(question_label)
        self.question = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, height_request=110,
                                     top_margin=10, bottom_margin=10,
                                     left_margin=12, right_margin=12)
        self.question.update_property([Gtk.AccessibleProperty.LABEL], ["Your Message"])
        self.question.add_css_class("card")
        self.content.append(self.question)
        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self._key_pressed)
        self.question.add_controller(keys)

        self.try_button = Gtk.Button(label="Run Simulation", halign=Gtk.Align.END)
        self.try_button.add_css_class("suggested-action")
        self.try_button.connect("clicked", lambda *_: self.start())
        self.stop_button = Gtk.Button(label="Stop", halign=Gtk.Align.END, visible=False)
        self.stop_button.connect("clicked", lambda *_: self.stop())
        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8, halign=Gtk.Align.END)
        actions.append(self.try_button)
        actions.append(self.stop_button)
        self.content.append(actions)

        self.status = Gtk.Label(xalign=0, wrap=True)
        self.status.add_css_class("dim-label")
        self.answer = Gtk.Label(xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR,
                                selectable=True)
        self.error = Gtk.Label(xalign=0, wrap=True)
        self.error.add_css_class("error")
        self.spinner = Gtk.Spinner(halign=Gtk.Align.START)
        self.content.append(self.spinner)
        self.content.append(self.status)
        self.content.append(self.error)
        self.content.append(self.answer)
        self._render_references()
        self._idle_status()

    def _key_pressed(self, _controller, key, _code, modifiers):
        if key in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and modifiers & Gdk.ModifierType.CONTROL_MASK:
            self.start()
            return True
        if key == Gdk.KEY_Escape and self.source_id:
            self.stop()
            return True
        if key == Gdk.KEY_at and modifiers & Gdk.ModifierType.CONTROL_MASK:
            self.picker.popup()
            return True
        return False

    def _render_references(self):
        while child := self.reference_list.get_first_child():
            self.reference_list.remove(child)
        while child := self.options.get_first_child():
            self.options.remove(child)
        for name in _SAMPLE_CONTACTS:
            if name in self.references:
                row = Adw.ActionRow(title=name, subtitle="Fictional reference", use_markup=False)
                remove = Gtk.Button(icon_name="list-remove-symbolic", valign=Gtk.Align.CENTER,
                                    tooltip_text=f"Remove {name}")
                remove.update_property([Gtk.AccessibleProperty.LABEL], [f"Remove {name}"])
                remove.connect("clicked", lambda _, n=name: self.change_reference(n, False))
                row.add_suffix(remove)
                self.reference_list.append(row)
            else:
                option = Gtk.Button(label=name)
                option.connect("clicked", lambda _, n=name: self.change_reference(n, True))
                self.options.append(option)
        self.reference_summary.set_title(f"{len(self.references)} fictional references"
                                         if self.references else "No contact notes")
        self.reference_list.set_visible(bool(self.references))
        self.picker.set_sensitive(not self.locked and len(self.references) < len(_SAMPLE_CONTACTS))

    def change_reference(self, name, enabled):
        if self.locked or name not in _SAMPLE_CONTACTS:
            return
        self.picker.popdown()
        if enabled:
            self.references.add(name)
        else:
            self.references.discard(name)
        self._render_references()
        self._idle_status()
        self.question.grab_focus()

    def _mode_changed(self, *_args):
        self.references.clear()
        self._render_references()
        self._idle_status()

    def _idle_status(self, message="Ready to simulate"):
        if self.source_id:
            GLib.source_remove(self.source_id)
            self.source_id = 0
        self.spinner.stop()
        self.spinner.set_visible(False)
        self.stop_button.set_visible(False)
        self.try_button.set_sensitive(not self.locked)
        self.status.set_text(message)
        self.answer.set_text("")
        self.error.set_text("")

    def start(self):
        if self.locked or self.source_id:
            return
        task = prompts.TASKS[self.mode.get_selected()]
        self._idle_status("Running a fictional conversation…")
        self.spinner.set_visible(True)
        self.spinner.start()
        self.stop_button.set_visible(True)
        self.try_button.set_sensitive(False)
        self.source_id = GLib.timeout_add(650, self._finish, task, bool(self.references))

    def _finish(self, task, has_references):
        self.source_id = 0
        self._idle_status("Simulation finished")
        if task == prompts.ASK and not has_references:
            self.error.set_text("Add a fictional reference to simulate answering a contact question.")
        else:
            self.answer.set_text("Sample text (not generated): Start with one clear question, then confirm the next step.")
        return GLib.SOURCE_REMOVE

    def stop(self):
        if self.source_id:
            self._idle_status("Simulation stopped")
            if self.question.get_mapped():
                self.question.grab_focus()

    def lock(self):
        self.locked = True
        self.references.clear()
        self._idle_status("Library locked. Preview cleared.")
        old_buffer = self.question.get_buffer()
        old_buffer.set_enable_undo(False)
        old_buffer.set_text("")
        self.question.set_buffer(Gtk.TextBuffer())
        self.mode.set_selected(prompts.TASKS.index(prompts.CHAT))
        self._idle_status("Library locked. Preview cleared.")
        self._render_references()
        self.content.set_sensitive(False)
