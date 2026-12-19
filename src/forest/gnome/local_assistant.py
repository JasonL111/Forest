"""Library-backed Assistant. Only explicit, saved references enter a turn."""
from gi.repository import GLib, Gtk, Pango

from .. import settings
from ..i18n import tr, tr_noop, trn
from ..llm import prompts
from .assistant_preview import AssistantPreview, _LABELS, _PROMPT_TITLES
from .assistant_session import AssistantSession
from .local_model import LocalTurn


class LocalAssistant(AssistantPreview):
    ready_message = tr_noop("在设置的模型页选择模型，按 Ctrl+Enter 生成。")

    def __init__(self, library):
        self.announcement_id = 0
        self.library = library
        self.turn = None
        super().__init__(sample=False)
        self.partial = Gtk.Label(xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR,
                                 selectable=True, visible=False)
        self.compose.add(self.partial)

    def refresh_contacts(self, contacts):
        if self.locked:
            return
        names = {c.key: f"{c.name} · {c.key}" for c in contacts}
        if any(names.get(k) != self.contacts.get(k) for k in self.references):
            self.references.clear()
            self._idle_status()
        self.contacts = names
        self._render_references()

    def _reference_subtitle(self):
        return tr("引用已保存的笔记和资料")

    def _reference_count(self, count):
        return trn("已选 {n} 篇笔记", count)

    def _translate_controls(self):
        self.controls.set_title(tr("本地模型"))
        self.controls.set_description(tr("仅使用所选联系人的已保存资料和笔记。建议不会自动发送或写入。"))
        self.mode.set_title(tr("模式"))
        self.references_group.set_title(tr("关于谁"))
        self.picker.set_label(tr("添加…"))
        self.picker.set_tooltip_text(tr("选择引用"))
        self.picker.update_property([Gtk.AccessibleProperty.LABEL], [tr("选择引用")])
        self.question.update_property([Gtk.AccessibleProperty.DESCRIPTION], [tr(self.ready_message)])
        self.try_button.set_label(tr("生成建议"))
        self.stop_button.set_label(tr("停止"))
        self.result.set_description(tr("请核实模型生成的建议。不会自动发送或写入。"))
        self.back_button.set_label(tr("返回输入"))

    def _translate_prompt(self, task):
        self.mode_help.set_text(tr("试着提个普通问题。默认不引用联系人。")
                                if task == prompts.CHAT else tr("请先在「关于谁」中选择要引用的联系人。"))
        self.compose.set_title(tr(_PROMPT_TITLES[task]))
        self.question.update_property([Gtk.AccessibleProperty.LABEL], [tr(_PROMPT_TITLES[task])])

    def _translate_result(self, task):
        self.result.set_title(GLib.markup_escape_text(tr(_LABELS[task])))

    def _announce(self, text):
        # Orca coalesces rapid announcements. A fast failure (such as no
        # installed model) must supersede the loading message, not be lost.
        def speak():
            self.announcement_id = 0
            if not self.locked and self.get_mapped():
                super(LocalAssistant, self)._announce(text)
            return GLib.SOURCE_REMOVE

        self.announcement_id = GLib.timeout_add(180, speak)

    def _idle_status(self, message=None):
        if self.announcement_id:
            GLib.source_remove(self.announcement_id)
            self.announcement_id = 0
        super()._idle_status(message)
        self.turn = None
        if hasattr(self, "partial"):
            self.partial.set_text("")
            self.partial.set_visible(False)

    def start(self):
        if self.locked or self.source_id:
            return
        task = prompts.TASKS[self.mode.get_selected()]
        buffer = self.question.get_buffer()
        question = buffer.get_text(*buffer.get_bounds(), True)
        if task != prompts.CHAT and not self.references:
            self._idle_status(tr_noop("请先在「关于谁」中选择要引用的联系人。"))
            return
        if task in (prompts.CHAT, prompts.ASK) and not question.strip():
            self._idle_status(tr_noop("先写下问题"))
            return
        saved = settings.load()
        notes = []
        try:
            # LibraryAdapter.load changes the editor's active revision. Use the
            # unlocked backend and its existing key map without selecting a row.
            library = self.library._active()
            for key in sorted(self.references):
                person = library.load(self.library._paths[key])
                if f"{person.name} · {person.stem}" != self.contacts[key]:
                    raise ValueError
                notes.append(prompts.Note(f"{person.stem}.md", person.text()))
        except Exception:
            self._idle_status(tr_noop("无法读取所选笔记。请重新选择联系人。"))
            return
        self._begin(tr_noop("正在检查沙箱、加载模型并生成建议…"))
        self.turn = LocalTurn(saved)
        self._session = AssistantSession(self.turn)
        self._session.start(task, question, selected_notes=notes, language=saved.draft_language)
        self.source_id = GLib.timeout_add(50, self._poll_session, task)

    def _poll_session(self, task):
        events = self._session.drain()
        for event in events:
            if event.kind == "piece":
                self._reply_pieces.append(event.text)
                continue
            self.source_id = 0
            reply = "".join(self._reply_pieces)
            if event.kind != "done" or not reply.strip():
                self._idle_status(self.turn.error)
                return GLib.SOURCE_REMOVE
            self._idle_status(tr_noop("建议已生成。"))
            self._translate_result(task)
            self.answer.set_text(reply)
            self.pages.set_visible_child_name("result")
            self.footer.set_visible(False)
            self.answer.select_region(0, 0)
            return GLib.SOURCE_REMOVE
        if events:
            self.partial.set_text("".join(self._reply_pieces))
            self.partial.set_visible(True)
        return GLib.SOURCE_CONTINUE

    def stop(self):
        if self.source_id:
            self._idle_status(tr_noop("已停止生成。"))

    def lock(self):
        if not self.locked:
            super().lock()
            self.library = None
