"""Design-only Assistant workspace. No model or library is available here."""
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

from ..llm import prompts
from .assistant_session import AssistantSession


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
_PROMPT_TITLES = {
    prompts.CHAT: "Your Question", prompts.ASK: "Question About a Person",
    prompts.DRAFT: "Message Brief", prompts.TOPICS: "Meeting Details",
}
_RESULT_TITLES = {
    prompts.CHAT: "Example Reply", prompts.ASK: "Example Answer",
    prompts.DRAFT: "Example Message", prompts.TOPICS: "Example Talking Points",
}
_SAMPLE_REPLIES = {
    prompts.CHAT: "Start with one clear question, then confirm the next step.",
    prompts.ASK: "The sample contact is organizing a workshop.",
    prompts.DRAFT: "Hi, would you have time to catch up next week?",
    prompts.TOPICS: "Ask how the workshop went, then agree on a follow-up.",
}
_SAMPLE_CONTACTS = ("Alex Rivera", "Mina Park", "Renée Dubois")


def _sample_transport(task):
    def sample(_messages, *, should_stop, **_options):
        if not should_stop():
            yield _SAMPLE_REPLIES[task]
    return sample


class AssistantPreview(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, vexpand=True)
        toolbar = Adw.ToolbarView(vexpand=True)
        self.append(toolbar)
        self.references = set()
        self.source_id = 0
        self._session = None
        self._reply_pieces = []
        self.locked = False
        clamp = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.set_child(clamp)
        self.pages = Gtk.Stack(vhomogeneous=False)
        self.pages.add_named(scroll, "compose")
        toolbar.set_content(self.pages)
        self.content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                               margin_top=16, margin_bottom=16, margin_start=16, margin_end=16)
        clamp.set_child(self.content)

        controls = Adw.PreferencesGroup(title="Assistant Preview",
                                        description="Fixed examples only. No model or real contacts.")
        self.mode = Adw.ComboRow(title="Mode", selected=prompts.TASKS.index(prompts.CHAT),
                                 model=Gtk.StringList.new([_LABELS[t] for t in prompts.TASKS]))
        self.mode.connect("notify::selected", self._mode_changed)
        controls.add(self.mode)
        self.mode_help = Gtk.Label(xalign=0, wrap=True, margin_top=4)
        self.mode_help.add_css_class("dim-label")
        self.content.append(controls)
        controls.add(self.mode_help)

        self.references_group = Adw.PreferencesGroup(title="Sample References")
        self.picker = Gtk.MenuButton(label="Add", valign=Gtk.Align.CENTER,
                                    tooltip_text="Only fictional contacts can be added.")
        self.picker.update_property([Gtk.AccessibleProperty.LABEL], ["Add Sample Reference"])
        popover = Gtk.Popover()
        self.options = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6,
                               margin_top=8, margin_bottom=8, margin_start=8, margin_end=8)
        popover.set_child(self.options)
        self.picker.set_popover(popover)
        self.references_group.set_header_suffix(self.picker)
        self.reference_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.reference_list.add_css_class("boxed-list")
        self.references_group.add(self.reference_list)
        self.error = Gtk.Label(xalign=0, wrap=True, visible=False)
        self.error.add_css_class("error")
        self.references_group.add(self.error)

        self.compose = Adw.PreferencesGroup(description="Your draft stays in this preview.")
        self.content.append(self.compose)
        self.content.append(self.references_group)
        self.question = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, height_request=88,
                                     accepts_tab=False,
                                     top_margin=10, bottom_margin=10,
                                     left_margin=12, right_margin=12)
        self.question.update_property(
            [Gtk.AccessibleProperty.DESCRIPTION],
            ["Press Control and Enter to run the simulation."],
        )
        editor = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                    min_content_height=88, max_content_height=200,
                                    propagate_natural_height=True)
        editor.add_css_class("card")
        editor.set_child(self.question)
        self.compose.add(editor)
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
        self.footer = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        self.footer.set_child(actions)
        toolbar.add_bottom_bar(self.footer)

        self.status = Gtk.Label(xalign=0, wrap=True)
        self.status.add_css_class("dim-label")
        self.answer = Gtk.Label(xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR,
                                selectable=True)
        self.spinner = Gtk.Spinner(halign=Gtk.Align.START)
        activity = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        activity.append(self.spinner)
        activity.append(self.status)
        self.compose.add(activity)
        reply_scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        reply_clamp = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        reply_scroll.set_child(reply_clamp)
        reply = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16,
                        margin_top=24, margin_bottom=24, margin_start=16, margin_end=16)
        reply_clamp.set_child(reply)
        self.pages.add_named(reply_scroll, "result")
        self.result = Adw.PreferencesGroup(description="Fixed example. This reply was not generated.")
        reply_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        reply_card.add_css_class("card")
        self.answer.set_margin_top(12)
        self.answer.set_margin_bottom(12)
        self.answer.set_margin_start(12)
        self.answer.set_margin_end(12)
        reply_card.append(self.answer)
        self.result.add(reply_card)
        reply.append(self.result)
        self.back_button = Gtk.Button(label="Back to Prompt", halign=Gtk.Align.START)
        self.back_button.connect("clicked", lambda *_: self._back_to_prompt())
        reply.append(self.back_button)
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
        if key != Gdk.KEY_Escape:
            return False
        if self.source_id:
            self.stop()
            return True
        if self.pages.get_visible_child_name() == "result":
            self._back_to_prompt()
            return True
        return False

    def _back_to_prompt(self):
        self._idle_status()
        if self.question.get_mapped():
            self.question.grab_focus()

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
        self.references_group.set_description(title if count else "None added")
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
        task = prompts.TASKS[self.mode.get_selected()]
        self.mode_help.set_text(_MODE_HELP[task])
        # Most modes foreground the prompt. People Q&A puts its required
        # reference first, before the prompt can leave the narrow viewport.
        if task == prompts.ASK:
            self.content.reorder_child_after(self.compose, self.references_group)
        else:
            self.content.reorder_child_after(self.references_group, self.compose)
        self.compose.set_title(_PROMPT_TITLES[task])
        self.question.update_property([Gtk.AccessibleProperty.LABEL], [_PROMPT_TITLES[task]])
        self._render_references()
        self._idle_status()

    def _idle_status(self, message="Ready to simulate"):
        if self.source_id:
            GLib.source_remove(self.source_id)
            self.source_id = 0
        if self._session is not None:
            self._session.lock()
            self._session = None
        self._reply_pieces.clear()
        self.spinner.stop()
        self.spinner.set_visible(False)
        self.stop_button.set_visible(False)
        self.try_button.set_visible(True)
        self.try_button.set_sensitive(not self.locked)
        self.status.set_text(message)
        self.answer.set_text("")
        self.error.set_text("")
        self.pages.set_visible_child_name("compose")
        self.footer.set_visible(True)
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
        if task == prompts.ASK and not self.references:
            self.source_id = GLib.timeout_add(650, self._finish, task, None)
            return
        # This preview never sends the typed draft or opens contact files.
        # The selected names are from a fixed fictional list.
        notes = [prompts.Note(f"sample-{i}.md", f"Fictional example contact: {name}.")
                 for i, name in enumerate(_SAMPLE_CONTACTS) if name in self.references]
        self._session = AssistantSession(_sample_transport(task))
        self._session.start(task, "Run the fixed example.", selected_notes=notes)
        self.source_id = GLib.timeout_add(650, self._poll_session, task)

    def _poll_session(self, task):
        for event in self._session.drain():
            if event.kind == "piece":
                self._reply_pieces.append(event.text)
            elif event.kind == "done":
                return self._finish(task, "".join(self._reply_pieces))
            else:
                self.source_id = 0
                self._idle_status("Simulation stopped" if event.kind == "stopped"
                                  else "Sample unavailable. Try again.")
                return GLib.SOURCE_REMOVE
        return GLib.SOURCE_CONTINUE

    def _finish(self, task, answer):
        self.source_id = 0
        self._idle_status("Simulation finished")
        if answer is None:
            self.status.set_text("Sample reference required")
            self.error.set_text("Add a sample reference to continue with People Q&A.")
            self.error.set_visible(True)
            self.picker.grab_focus()
        else:
            self.result.set_title(_RESULT_TITLES[task])
            self.answer.set_text(answer)
            self.pages.set_visible_child_name("result")
            self.footer.set_visible(False)
            self.answer.grab_focus()
            # Gtk.Label can select all on entry. Keep the keyboard focus
            # and let the user choose what to select or copy.
            self.answer.select_region(0, 0)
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
