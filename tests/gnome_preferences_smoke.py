"""Exercise the actual preview preferences dialog without a library or settings file."""
from time import monotonic, sleep
from unittest.mock import patch

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from forest import i18n
from forest.gnome.preferences import PreviewPreferences
from gnome_smoke import capture, settle_frames, widget_descendants
from gnome_assistant_preview import assert_430, tab_to


def wait_for_layout(*widgets):
    context = GLib.MainContext.default()
    until = monotonic() + 2
    while monotonic() < until:
        context.iteration(False)
        if all(w.get_mapped() and w.get_width() > 0 for w in widgets):
            return
        sleep(0.01)
    raise AssertionError("Preferences controls did not map in the narrow window")


def main():
    Adw.init()
    window = Adw.Window(default_width=430, default_height=680)
    language_changes, horizon_changes = [], []
    before = i18n.language()
    with patch.dict("os.environ", {"LC_ALL": "C"}):
        dialog = PreviewPreferences(language=0, due_days=7,
                                    set_language=language_changes.append,
                                    set_due_days=horizon_changes.append)
        chinese_dialog = PreviewPreferences(
            language=1, due_days=7, set_language=language_changes.append,
            set_due_days=horizon_changes.append, ui_language=i18n.ZH,
        )
        assert chinese_dialog.language.get_subtitle() == "仅更新下方示例，不切换应用语言。"
        assert chinese_dialog.language_sample.get_title() == "语言示例：简体中文"
        settings = window.get_settings()
        font_dpi = settings.get_property("gtk-xft-dpi")
        settings.set_property("gtk-xft-dpi", round((font_dpi if font_dpi > 0 else 96 * 1024) * 1.5))
        window.present()
        dialog.present(window)
        try:
            wait_for_layout(dialog.language, dialog.due, dialog.language_sample)
            assert "not saved" in dialog.get_visible_page().get_description()
            assert dialog.language.get_subtitle() == "Updates the sample below, not the app language."
            assert dialog.language_sample.get_title().endswith(dialog.language.get_model().get_string(0))
            assert_430(window, language=dialog.language, reminder_days=dialog.due,
                       language_sample=dialog.language_sample)
            tab_to(dialog, window, dialog.due, "Settings reminder days")
            tab_to(dialog, window, dialog.language, "Settings language selector")
            assert dialog.language_sample.get_subtitle() == "Contacts · Today · Settings"
            assert not dialog.language_sample.get_activatable()
            assert language_changes == horizon_changes == []
            dialog.language.set_selected(1)
            assert dialog.language_sample.get_subtitle() == "联系人 · 今天 · 设置"
            expected = "Language Sample: Simplified Chinese"
            assert dialog.language_sample.get_title() == expected
            settle_frames()
            labels = [label for label in widget_descendants(dialog.language_sample)
                      if isinstance(label, Gtk.Label) and label.get_mapped()
                      and label.get_text() == expected]
            assert len(labels) == 1 and not labels[0].get_layout().is_ellipsized(), (
                "Full selected language must remain readable at 430px and 150% text size"
            )
            capture(dialog.get_root(), "forest-gnome-settings-narrow.png")
            assert dialog.get_title() == "Preview Preferences"
            assert i18n.language() == before
            dialog.language.set_selected(2)
            assert dialog.language_sample.get_title() == "Language Sample: English"
            assert dialog.language_sample.get_subtitle() == "Contacts · Today · Settings"
            dialog.due.set_value(14)
            assert language_changes == [1, 2] and horizon_changes == [14]
            assert dialog.due.get_numeric()
            assert dialog.due.get_update_policy() == Gtk.SpinButtonUpdatePolicy.IF_VALID
        finally:
            dialog.close()
            settings.set_property("gtk-xft-dpi", font_dpi)
            window.destroy()
    assert i18n.language() == before
    print("GTK preview preferences scope and language sample passed")


if __name__ == "__main__":
    main()
