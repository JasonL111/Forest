"""Exercise the extracted native test archive in an isolated Xvfb session."""
import os
from pathlib import Path
from subprocess import Popen, run
import sys
from tempfile import TemporaryDirectory
from time import sleep

from gi.repository import Gio, GLib


def check(program):
    with TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home, XDG_DATA_HOME=home,
                   XDG_CACHE_HOME=home, GSETTINGS_BACKEND="memory")
        env.pop("FOREST_UI", None)
        with Popen([str(program)], cwd=home, env=env) as process:
            try:
                for _ in range(100):
                    assert process.poll() is None, "launcher exited before opening a window"
                    result = run(["xdotool", "search", "--onlyvisible", "--all", "--pid",
                                  str(process.pid), "--name", "^Forest$"], capture_output=True)
                    if result.returncode == 0:
                        break
                    sleep(.1)
                else:
                    raise AssertionError("No Forest window")
                window = result.stdout.splitlines()[0].decode()
                # The sample app also has a window named Forest. Require
                # the native library application on this private bus.
                bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
                owner, = bus.call_sync(
                    "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
                    "GetConnectionUnixProcessID", GLib.Variant("(s)", ("io.github.jasonl111.Forest",)),
                    GLib.VariantType.new("(u)"), Gio.DBusCallFlags.NONE, 2000, None,
                ).unpack()
                assert owner == process.pid
                run(["xdotool", "windowfocus", window], check=True)
                run(["xdotool", "key", "ctrl+q"], check=True)
                assert process.wait(timeout=10) == 0
            finally:
                if process.poll() is None:
                    process.terminate()


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(strict=True))
