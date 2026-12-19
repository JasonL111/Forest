"""Dispatch must not import two UI toolkits or open an implicit fallback library."""
import sys
from unittest.mock import Mock, patch

import pytest

from forest import __main__ as launcher, bundle, harden


@pytest.fixture
def routes(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delenv("FOREST_UI", raising=False)
    monkeypatch.setattr(bundle, "active", lambda: False)
    monkeypatch.setattr(launcher.os.path, "lexists", lambda _: False)
    hardening = {"not_dumpable": True, "rlimit_core": True}
    monkeypatch.setattr(harden, "disable_core_dumps", lambda: hardening)
    gtk, qt = Mock(return_value=7), Mock(return_value=8)
    monkeypatch.setattr(launcher, "_gtk_main", gtk)
    monkeypatch.setattr(launcher, "_qt_main", qt)
    return gtk, qt, hardening


def test_linux_default_never_retries_with_qt(routes):
    gtk, qt, hardening = routes
    assert launcher.main(["forest"]) == 7
    gtk.assert_called_once_with("forest", hardening)
    qt.assert_not_called()


@pytest.mark.parametrize(("args", "expected"), [
    (["--qt"], []), (["--qt", "test library"], ["test library"]),
    (["test library"], ["test library"]),
])
def test_qt_switch_and_legacy_library(routes, args, expected):
    gtk, qt, hardening = routes
    assert launcher.main(["forest", *args]) == 8
    qt.assert_called_once_with(["forest", *expected], hardening)
    gtk.assert_not_called()


@pytest.mark.parametrize("case", ["env", "appimage", "flatpak", "other-platform"])
def test_qt_compatibility(routes, monkeypatch, case):
    gtk, qt, _ = routes
    if case == "env":
        monkeypatch.setenv("FOREST_UI", "qt")
    elif case == "appimage":
        monkeypatch.setattr(bundle, "active", lambda: True)
    elif case == "flatpak":
        monkeypatch.setattr(launcher.os.path, "lexists", lambda path: path == "/.flatpak-info")
    else:
        monkeypatch.setattr(sys, "platform", "darwin")
    assert launcher.main(["forest"]) == 8
    gtk.assert_not_called()
    qt.assert_called_once()


def test_missing_gtk_explains_explicit_fallback(monkeypatch, capsys):
    monkeypatch.setattr(harden, "private_diagnostics", lambda **kwargs: None)
    monkeypatch.setattr(launcher.i18n, "use_saved_setting", lambda: None)
    with patch.dict(sys.modules, {"gi": None}):
        assert launcher._gtk_main("forest", {}) == 1
    message = capsys.readouterr().err
    assert "libadwaita 1.7" in message and "--qt" in message


def test_qt_escape_hatch_starts_without_gtk(tmp_path):
    """Run the real Qt startup up to its event loop, using disposable settings."""
    import os
    from pathlib import Path
    import subprocess

    pytest.importorskip("PySide6.QtWidgets")
    code = """
import sys
from unittest.mock import patch
from PySide6.QtWidgets import QApplication
from forest.__main__ import main
sys.modules["gi"] = None
with patch.object(QApplication, "exec", return_value=17) as loop:
    assert main(["forest", "--qt"]) == 17
    loop.assert_called_once()
assert "forest.gnome.library" not in sys.modules
"""
    env = dict(os.environ, HOME=str(tmp_path), XDG_CONFIG_HOME=str(tmp_path),
               XDG_DATA_HOME=str(tmp_path), XDG_CACHE_HOME=str(tmp_path),
               PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"),
               QT_QPA_PLATFORM="offscreen")
    subprocess.run([sys.executable, "-B", "-c", code], cwd=tmp_path,
                   env=env, timeout=25, check=True)
