"""Run with the extracted AppImage's isolated Python, in its root directory."""
import hashlib
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from forest.llm import landlock, sandbox
from forest.llm.syscalls import policy
from forest.llm.models import ModelStore
from forest.llm.server import LaunchOptions, LlamaServer, ServerError

# Replay the Wayland icon copy with this AppImage's actual Qt and SVG plugin.
from PySide6.QtGui import QGuiApplication, QIcon, QImage, QPainter
from forest.gui.app_icon import app_icon, _WaylandWindowIconEngine

qt = QGuiApplication(["forest-package-check", "-platform", "offscreen"])
ordinary = app_icon()
native = QIcon(_WaylandWindowIconEngine(ordinary)).pixmap(16, 16)
assert native.width() == native.height() == 16
wire = QImage(native.size(), QImage.Format.Format_ARGB32)
wire.fill(0)
with QPainter(wire) as painter:
    painter.drawPixmap(wire.rect(), native, native.rect())
expected = ordinary.pixmap(16, 16).toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
assert wire.constBits().tobytes() == expected.constBits().tobytes()
print("Wayland title-bar icon pixels verified with bundled Qt", flush=True)

root = Path.cwd()
llama = root / "llama"
server = str(llama / "llama-server")
with TemporaryDirectory() as directory:
    tmp = Path(directory)
    # Test the actual AppImage's data/icon/template paths without touching
    # any real desktop registration or trying to start a compositor in CI.
    from forest import bundle
    image, = root.parent.glob("*.AppImage")
    legacy = b"old forest icon for the isolated refresh check"
    with patch.dict(os.environ, {"XDG_DATA_HOME": str(tmp / "xdg"), "APPDIR": str(root),
                                 "APPIMAGE": str(image)}), \
            patch.object(bundle, "EARLIER_ICONS", {hashlib.sha256(legacy).hexdigest()}):
        bundle.add_to_menu(image.with_name("forest-previous.AppImage"))
        entry = bundle.menu_entry().read_bytes()
        bundle.menu_icon().write_bytes(legacy)
        assert bundle.refresh_menu_icon()
        assert bundle.menu_icon().read_bytes() == (root / "data" / "forest.svg").read_bytes()
        assert bundle.menu_entry().read_bytes() == entry
    probe = tmp / "probe.gguf"
    probe.write_bytes(b"probe")
    run = tmp / "run"
    run.mkdir(mode=0o700)
    # Use the exact model mount, namespace, environment and capability policy.
    with policy() as sec:
        argv = sandbox.bwrap_argv(str(root / "libexec/bwrap"), server, probe, run,
                                  None, ["--version"], server_root=llama, policy_fd=sec,
                                  digest=hashlib.sha256(b"probe").hexdigest())
        helper_source = Path(sandbox.__file__).with_name("landlock.py").resolve()
        if str(helper_source) in argv:
            raise AssertionError("the Landlock helper source must not be bind-mounted")
        result = subprocess.run(argv, check=True, capture_output=True, text=True,
                                env={}, timeout=60, pass_fds=(sec,))
        print(result.stderr, end="")
        if not any(line.startswith(landlock.STATUS) for line in result.stderr.splitlines()):
            raise AssertionError("model launch did not report the Landlock status")

    store = ModelStore(tmp / "models", tmp / "hashes.json")
    srv = LlamaServer(store, root=tmp / "runtime")
    opts = LaunchOptions(server=server, backend="Vulkan0", server_root=llama)
    model = SimpleNamespace(path=probe, name="probe")
    with patch.object(sandbox, "bwrap_path", return_value=None), \
            patch.object(subprocess, "Popen", side_effect=AssertionError("unsafe launch")) as popen:
        try:
            srv.start(model, opts, verify=False)
        except ServerError as error:
            if "bwrap" not in str(error):
                raise
        else:
            raise AssertionError("accepted a launch without bubblewrap")
        popen.assert_not_called()
