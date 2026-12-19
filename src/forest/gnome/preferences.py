"""Transient preferences for the disposable GNOME UI preview."""
from gi.repository import Adw, Gtk

from ..i18n import AUTO, EN_, ZH, language_as, resolve, tr


_LANGUAGE_VALUES = (AUTO, ZH, EN_)


class PreviewPreferences(Adw.PreferencesDialog):
    def __init__(self, *, language, due_days, set_language, set_due_days, ui_language=EN_):
        with language_as(resolve(ui_language)):
            super().__init__(title=tr("预览版设置"), search_enabled=False)
            self._build(language, due_days, set_language, set_due_days)

    def _build(self, language, due_days, set_language, set_due_days):
        general = Adw.PreferencesPage(
            name="general", title=tr("常规"),
            description=tr("变更仅对本次预览有效，不会保存。"),
        )
        self.add(general)

        today = Adw.PreferencesGroup(title=tr("今天"))
        adjustment = Gtk.Adjustment(value=due_days, lower=1, upper=365, step_increment=1,
                                    page_increment=7)
        self.due = Adw.SpinRow.new(adjustment, 1.0, 0)
        self.due.set_numeric(True)
        self.due.set_snap_to_ticks(True)
        self.due.set_update_policy(Gtk.SpinButtonUpdatePolicy.IF_VALID)
        self.due.set_title(tr("提醒提前天数"))
        self.due.set_subtitle(tr("在「今日」显示未来几天的计划联系"))
        self.due.connect("notify::value", lambda row, _: set_due_days(int(row.get_value())))
        today.add(self.due)
        general.add(today)

        interface = Adw.PreferencesGroup(title=tr("界面"))
        languages = Gtk.StringList.new([tr("跟随系统"), tr("简体中文"), tr("英语")])
        sample_title = tr("语言示例：{language}")
        self.language = Adw.ComboRow(
            title=tr("界面语言"),
            subtitle=tr("仅更新下方示例，不切换应用语言。"),
            model=languages,
            selected=language,
        )
        interface.add(self.language)
        self.language_sample = Adw.ActionRow(activatable=False, selectable=False, title_lines=0)
        self.language_sample.set_use_markup(False)
        interface.add(self.language_sample)
        general.add(interface)

        def show_language(index):
            with language_as(resolve(_LANGUAGE_VALUES[index])):
                sample = " · ".join((tr("联系人"), tr("今天"), tr("设置")))
            # A full-width title shows the selected value even if ComboRow
            # must ellipsize its inline value at larger text sizes.
            self.language_sample.set_title(sample_title.format(language=languages.get_string(index)))
            self.language_sample.set_subtitle(sample)

        def on_language_changed(row, _):
            index = row.get_selected()
            if index < len(_LANGUAGE_VALUES):
                show_language(index)
                set_language(index)

        show_language(language if 0 <= language < len(_LANGUAGE_VALUES) else 0)
        self.language.connect("notify::selected", on_language_changed)
