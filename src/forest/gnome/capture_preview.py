"""Design-only Capture workspace. Review is fixed sample data, never a write."""
from gi.repository import Adw, Gdk, Gtk, Pango

from ..i18n import tr, tr_noop


_SAMPLE = tr_noop("问问 Alex 种子交换的事。把工作坊日期发给 Mina。")
_SUGGESTIONS = (
    ("Alex Rivera", tr_noop("跟进种子交换"), tr_noop("问问 Alex 种子交换的事。")),
    ("Mina Park", tr_noop("发送工作坊日期"), tr_noop("把工作坊日期发给 Mina。")),
)


class CapturePreview(Gtk.Stack):
    def __init__(self):
        super().__init__(vhomogeneous=False)
        self.locked = False
        self.selected = []
        self.rows = []
        self.draft = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, height_request=160,
                                  accepts_tab=False,
                                  top_margin=12, bottom_margin=12, left_margin=12, right_margin=12)
        self.page_labels = {}
        compose = self._page("compose")
        self.editor_group = editor_group = Adw.PreferencesGroup()
        compose.append(editor_group)
        editor = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                    min_content_height=160, max_content_height=260,
                                    propagate_natural_height=True)
        editor.set_child(self.draft)
        editor.add_css_class("card")
        self.fill = fill = Gtk.Button(halign=Gtk.Align.START, margin_bottom=8)
        fill.add_css_class("flat")
        fill.connect("clicked", lambda *_: self.load_sample())
        self.draft.get_buffer().connect("changed", lambda buffer:
                                        fill.set_sensitive(not buffer.get_char_count()))
        editor_group.add(fill)
        editor_group.add(editor)
        self.review_button = Gtk.Button(halign=Gtk.Align.END, margin_top=8)
        self.review_button.add_css_class("suggested-action")
        self.review_button.connect("clicked", lambda *_: self.review())
        editor_group.add(self.review_button)
        self.hint = hint = Gtk.Label(xalign=0, wrap=True)
        hint.add_css_class("dim-label")
        compose.append(hint)

        self.review_content = self._page("review")
        self.suggestions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self.review_content.append(self.suggestions)
        self.selection_summary = Gtk.Label(xalign=0, wrap=True)
        self.selection_summary.add_css_class("dim-label")
        self.review_content.append(self.selection_summary)
        self.back_button = back = Gtk.Button(halign=Gtk.Align.START)
        back.connect("clicked", lambda *_: self.back())
        self.review_content.append(back)
        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self._key_pressed)
        self.add_controller(keys)
        self.status = status = Adw.StatusPage(icon_name="changes-prevent-symbolic")
        self.add_named(status, "locked")
        self.set_visible_child_name("compose")
        self.retranslate()

    def _page(self, name):
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        clamp = Adw.Clamp(maximum_size=680, tightening_threshold=540)
        scroll.set_child(clamp)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16,
                      margin_start=16, margin_end=16, margin_top=24, margin_bottom=24)
        clamp.set_child(box)
        # Larger system text must wrap the heading instead of widening the view.
        heading = Gtk.Label(xalign=0, wrap=True,
                            wrap_mode=Pango.WrapMode.WORD_CHAR)
        heading.add_css_class("title-1")
        box.append(heading)
        description = Gtk.Label(xalign=0, wrap=True)
        description.add_css_class("dim-label")
        box.append(description)
        self.page_labels[name] = (heading, description)
        self.add_named(scroll, name)
        return box

    def retranslate(self):
        self.draft.update_property(
            [Gtk.AccessibleProperty.LABEL, Gtk.AccessibleProperty.DESCRIPTION],
            [tr("速记草稿"), tr("按 Ctrl+Enter 查看示例建议。")],
        )
        title, description = self.page_labels["compose"]
        title.set_text(tr("写速记"))
        description.set_text(tr("设计示例。不使用麦克风或模型，不写入资料库。"))
        title, description = self.page_labels["review"]
        title.set_text(tr("查看建议"))
        description.set_text(tr("仅展示固定的虚构示例，无法保存。"))
        self.editor_group.set_title(tr("草稿"))
        self.editor_group.set_description(tr("输入速记或载入虚构示例。"))
        self.fill.set_label(tr("载入示例草稿"))
        self.review_button.set_label(tr("查看示例"))
        self.hint.set_text(tr("建议均为固定示例，与草稿内容无关。"))
        self.back_button.set_label(tr("返回草稿"))
        self.status.set_title(tr("速记已锁定"))
        self.status.set_description(tr("预览草稿和建议已清空。"))
        self._translate_suggestions()

    def _translate_suggestions(self):
        for row, check, (_, suggestion, source) in zip(self.rows, self.selected, _SUGGESTIONS):
            row.set_title(tr(suggestion))
            row.set_subtitle(tr("来源：{source}", source=tr(source)))
            check.update_property([Gtk.AccessibleProperty.LABEL],
                                  [tr("选择{suggestion}", suggestion=tr(suggestion))])
        if self.selected:
            self._update_count()

    def load_sample(self):
        if not self.locked and not self.draft.get_buffer().get_char_count():
            self.draft.get_buffer().set_text(tr(_SAMPLE))
            self.draft.grab_focus()

    def _clear_suggestions(self):
        self.rows.clear()
        self.selected.clear()
        while child := self.suggestions.get_first_child():
            self.suggestions.remove(child)
        self.selection_summary.set_text("")

    def review(self):
        if self.locked:
            return
        self._clear_suggestions()
        for person, _, _ in _SUGGESTIONS:
            group = Adw.PreferencesGroup(title=person)
            row = Adw.ActionRow(use_markup=False)
            check = Gtk.CheckButton(valign=Gtk.Align.CENTER)
            check.connect("toggled", lambda *_: self._update_count())
            self.rows.append(row)
            self.selected.append(check)
            row.add_prefix(check)
            row.set_activatable_widget(check)
            group.add(row)
            self.suggestions.append(group)
        self._translate_suggestions()
        self.set_visible_child_name("review")
        self.selected[0].grab_focus()

    def _update_count(self):
        count = sum(check.get_active() for check in self.selected)
        self.selection_summary.set_text(tr("已选 {count} 项 · 仅供预览", count=count))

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
