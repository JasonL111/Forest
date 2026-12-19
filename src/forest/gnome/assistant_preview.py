"""Design-only Assistant workspace. No model or library is available here."""
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

from ..llm import prompts


_LABELS = {
    prompts.CHAT: "Free Chat", prompts.ASK: "People Q&A",
    prompts.DRAFT: "Draft Message", prompts.TOPICS: "Meeting Prep",
}
_MODE_HELP = {
    prompts.CHAT: "Try a general question, with no references by default.",
    prompts.ASK: "Choose a sample contact before trying this mode.",
    prompts.DRAFT: "Try a request to draft a message.",
    prompts.TOPICS: "Try a request to prepare for a meeting.",
}
_SAMPLE_REPLIES = {
    prompts.CHAT: "Start with one clear question, then confirm the next step.",
    prompts.ASK: "The sample contact is organizing a workshop.",
    prompts.DRAFT: "Hi, would you have time to catch up next week?",
    prompts.TOPICS: "Ask how the workshop went, then agree on a follow-up.",
}
_SAMPLE_CONTACTS = ("Alex Rivera", "Mina Park", "Renée Dubois")


class AssistantPreview(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, vexpand=True)
        toolbar = Adw.ToolbarView(vexpand=True)
        self.append(toolbar)
        self.references = set()
        self.source_id = 0
        self.locked = False
        clamp = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(clamp)
        toolbar.set_content(scroll)
        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                               margin_top=16, margin_bottom=16, margin_start=16, margin_end=16)
        clamp.set_child(self.content)

        intro = Gtk.Label(label="Preview only. No AI or real contacts.",
                          xalign=0, wrap=True)
        intro.add_css_class("dim-label")
        self.content.append(intro)
        controls = Adw.PreferencesGroup()
        self.mode = Adw.ComboRow(title="Mode", selected=prompts.TASKS.index(prompts.CHAT),
                                 model=Gtk.StringList.new([_LABELS[t] for t in prompts.TASKS]))
        self.mode.connect("notify::selected", self._mode_changed)
        controls.add(self.mode)
        self.mode_help = Gtk.Label(xalign=0, wrap=True, margin_top=4)
        self.mode_help.add_css_class("dim-label")
        self.content.append(controls)
        controls.add(self.mode_help)

        references = Adw.PreferencesGroup(title="References")
        self.reference_summary = Gtk.Label(label="No sample references", xalign=0, wrap=True)
        self.reference_summary.add_css_class("dim-label")
        self.picker = Gtk.MenuButton(label="Add Sample Reference", halign=Gtk.Align.START,
                                    tooltip_text="Only fictional contacts can be added.")
        self.picker.update_property([Gtk.AccessibleProperty.LABEL], ["Add Sample Reference"])
        popover = Gtk.Popover()
        self.options = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6,
                               margin_top=8, margin_bottom=8, margin_start=8, margin_end=8)
        popover.set_child(self.options)
        self.picker.set_popover(popover)
        references.add(self.reference_summary)
        self.picker.set_margin_top(4)
        self.picker.set_margin_bottom(4)
        references.add(self.picker)
        self.reference_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.reference_list.add_css_class("boxed-list")
        self.content.append(references)
        references.add(self.reference_list)

        compose = Adw.PreferencesGroup(title="Try a Prompt",
                                       description="Your draft stays in this preview.")
        self.content.append(compose)
        self.question = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, height_request=88,
                                     top_margin=10, bottom_margin=10,
                                     left_margin=12, right_margin=12)
        self.question.update_property(
            [Gtk.AccessibleProperty.LABEL, Gtk.AccessibleProperty.DESCRIPTION],
            ["Example prompt", "Press Control and Enter to run the simulation."],
        )
        editor = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                    min_content_height=88, max_content_height=200,
                                    propagate_natural_height=True)
        editor.add_css_class("card")
        editor.set_child(self.question)
        compose.add(editor)
        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self._key_pressed)
        self.question.add_controller(keys)
        escape = Gtk.EventControllerKey()
        escape.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        escape.connect("key-pressed", self._escape_pressed)
        self.add_controller(escape)

        self.try_button = Gtk.Button(label="Run Simulation", halign=Gtk.Align.END)
        self.try_button.add_css_class("suggested-action")
        self.try_button.connect("clicked", lambda *_: self.start())
        self.stop_button = Gtk.Button(label="Stop", halign=Gtk.Align.END, visible=False)
        self.stop_button.connect("clicked", lambda *_: self.stop())
        actions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.END)
        actions.append(self.try_button)
        actions.append(self.stop_button)
        actions.set_margin_top(8)
        actions.set_margin_bottom(8)
        actions.set_margin_start(16)
        actions.set_margin_end(16)
        footer = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        footer.set_child(actions)
        toolbar.add_bottom_bar(footer)

        self.status = Gtk.Label(xalign=0, wrap=True)
        self.status.add_css_class("dim-label")
        self.answer = Gtk.Label(xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR,
                                selectable=True)
        self.error = Gtk.Label(xalign=0, wrap=True)
        self.error.add_css_class("error")
        self.spinner = Gtk.Spinner(halign=Gtk.Align.START)
        activity = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        activity.append(self.spinner)
        activity.append(self.status)
        compose.add(activity)
        self.result = Adw.PreferencesGroup(title="Sample Reply", visible=False)
        reply_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        reply_card.add_css_class("card")
        self.answer.set_margin_top(12)
        self.answer.set_margin_bottom(12)
        self.answer.set_margin_start(12)
        self.answer.set_margin_end(12)
        reply_card.append(self.answer)
        self.result.add(reply_card)
        self.content.append(self.result)
        self.content.append(self.error)
        self._mode_changed()

    def _key_pressed(self, _controller, key, _code, modifiers):
        if key in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and modifiers & Gdk.ModifierType.CONTROL_MASK:
            self.start()
            return True
        if (key == Gdk.KEY_at and modifiers & Gdk.ModifierType.CONTROL_MASK
                and self.picker.get_sensitive()):
            self.picker.popup()
            return True
        return False

    def _escape_pressed(self, _controller, key, _code, _modifiers):
        if key != Gdk.KEY_Escape or not self.source_id:
            return False
        self.stop()
        return True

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
        count = len(self.references)
        title = f"{count} sample references" if count != 1 else "1 sample reference"
        self.reference_summary.set_text(title if count else "No sample references")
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
        self.mode_help.set_text(_MODE_HELP[prompts.TASKS[self.mode.get_selected()]])
        self._render_references()
        self._idle_status()

    def _idle_status(self, message="Ready to simulate"):
        if self.source_id:
            GLib.source_remove(self.source_id)
            self.source_id = 0
        self.spinner.stop()
        self.spinner.set_visible(False)
        self.stop_button.set_visible(False)
        self.try_button.set_visible(True)
        self.try_button.set_sensitive(not self.locked)
        self.status.set_text(message)
        self.answer.set_text("")
        self.error.set_text("")
        self.result.set_visible(False)
        self.error.set_visible(False)

    def start(self):
        if self.locked or self.source_id:
            return
        task = prompts.TASKS[self.mode.get_selected()]
        self._idle_status("Running a fictional conversation…")
        self.spinner.set_visible(True)
        self.spinner.start()
        self.stop_button.set_visible(True)
        self.try_button.set_visible(False)
        if self.stop_button.get_mapped():
            self.stop_button.grab_focus()
        self.source_id = GLib.timeout_add(650, self._finish, task, bool(self.references))

    def _finish(self, task, has_references):
        self.source_id = 0
        restore_focus = self.stop_button.has_focus()
        self._idle_status("Simulation finished")
        if restore_focus:
            self.try_button.grab_focus()
        if task == prompts.ASK and not has_references:
            self.error.set_text("Add a sample reference to continue with People Q&A.")
            self.error.set_visible(True)
        else:
            self.answer.set_text(_SAMPLE_REPLIES[task])
            self.result.set_description("Fixed example. This reply was not generated.")
            self.result.set_visible(True)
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
