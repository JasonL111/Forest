import shutil
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True

FIXTURES = Path(__file__).parent / "fixtures" / "library"


@pytest.fixture
def lib_dir(tmp_path):
    """A fresh copy of the fictional test library."""
    dst = tmp_path / "library"
    shutil.copytree(FIXTURES, dst)
    return dst


TESTS_DIR = Path(__file__).parent


@pytest.fixture(autouse=True)
def chinese_ui(monkeypatch):
    """Tests read forest's Chinese text whatever the machine's locale; a test
    that wants English sets it itself, and every test starts in Chinese."""
    from forest import i18n
    monkeypatch.setattr(i18n, "system_language", lambda environ=None: i18n.ZH)
    i18n.set_language(i18n.ZH)
    yield
    i18n.set_language(i18n.ZH)


def bwrap_works() -> bool:
    """Whether the real bwrap can make a sandbox on this machine."""
    import subprocess
    from forest.llm import sandbox
    bw = sandbox.bwrap_path()
    if not bw:
        return False
    r = subprocess.run([bw, "--unshare-all", "--unshare-user", "--ro-bind", "/usr", "/usr",
                        "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/lib", "/lib",
                        "--", "/usr/bin/true"], capture_output=True)
    return r.returncode == 0


@pytest.fixture
def stand_in_bwrap(tmp_path, monkeypatch):
    """forest never runs llama-server outside the sandbox.  Where the real
    bwrap can't make one (cloud containers), the tests that start the fake
    server run it through tests/fake_bwrap.py instead, which reads forest's
    bwrap command line and isolates nothing.  Returns a function that swaps
    in a bwrap that always fails (like a system that forbids user namespaces)
    or none at all."""
    from forest.llm import sandbox
    d = tmp_path / "bwrap-bin"
    d.mkdir()
    fake = d / "bwrap"
    fake.write_text(f'#!/bin/sh\nexec /usr/bin/python3 -I {TESTS_DIR / "fake_bwrap.py"} "$@"\n')
    fake.chmod(0o755)
    broken = d / "bwrap-broken"
    broken.write_text("#!/bin/sh\necho 'bwrap: setting up uid map: Permission denied' >&2\nexit 1\n")
    broken.chmod(0o755)
    working = sandbox.bwrap_path if bwrap_works() else (lambda: str(fake))
    monkeypatch.setattr(sandbox, "bwrap_path", working)

    def use(kind="broken"):
        """"broken", "missing", or "fake" to go back to the working one."""
        chosen = {"broken": lambda: str(broken), "missing": lambda: None, "fake": working}[kind]
        monkeypatch.setattr(sandbox, "bwrap_path", chosen)
    return use


# PySide6 can crash while the interpreter shuts down, after every test has
# passed and the results are written (Qt freeing widgets after Python's own
# objects are gone).  Once pytest is completely done, leave without that
# teardown, keeping pytest's exit status, so a clean run never ends in a
# segfault.
_exit_status = None


def pytest_sessionfinish(session, exitstatus):
    global _exit_status
    _exit_status = int(exitstatus)


@pytest.hookimpl(trylast=True)
def pytest_unconfigure(config):
    if _exit_status is not None and "PySide6.QtWidgets" in sys.modules:
        import os
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(_exit_status)
