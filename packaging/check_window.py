"""Window checks shared by pytest and the isolated AppImage interpreter."""
from forest import i18n


def check_window(window):
    assert [action.text() for action in window.menuBar().actions()] == [
        i18n.tr("库"), i18n.tr("设置")]
    assert not hasattr(window.editor, "summary")
    assert window.editor.btn_contact.text() == i18n.tr("记一次互动")
    assert window.editor.btn_exchange.text() == i18n.tr("记一次往来")
