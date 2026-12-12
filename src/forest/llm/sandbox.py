"""bubblewrap command line for llama-server (spec 4.2, design notes section 3).

The sandbox sees /usr read-only, the GPU devices, four read-only parts of
/sys, one model file read-only, the socket directory, and the API key as a
read-only in-memory file.  It never sees the home directory, the notes, or
the network.  Paths inside the sandbox are fixed.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

MODEL_IN = "/models/model.gguf"
SOCKET_DIR_IN = "/run/app"
SOCKET_IN = f"{SOCKET_DIR_IN}/llama.sock"
KEY_IN = "/run/secrets/api-key"


class SandboxError(RuntimeError):
    pass


def bwrap_path() -> str | None:
    return shutil.which("bwrap", path="/usr/bin:/bin")


def bwrap_argv(bwrap: str, server: str, model: Path, socket_dir: Path, key_fd: int | None,
               inner_args: list[str], *, gpu: bool = True,
               extra_ro: tuple[Path, ...] = ()) -> list[str]:
    """Full argv: bwrap options, then ``--``, the server and its arguments.

    ``server`` must be under /usr (it is reached through the read-only /usr
    bind).  ``extra_ro`` exists for tests that run a server from elsewhere;
    the application never passes it.
    """
    server_path = Path(server)
    if not server_path.is_absolute():
        raise SandboxError("llama-server 的路径必须是绝对路径")
    if not extra_ro and not str(server_path).startswith("/usr/"):
        raise SandboxError("llama-server 不在 /usr 下，沙箱里看不到它")
    a = [
        bwrap,
        "--unshare-all", "--unshare-net", "--unshare-user", "--disable-userns",
        "--die-with-parent", "--new-session", "--cap-drop", "ALL",
        "--clearenv", "--setenv", "PATH", "/usr/bin", "--setenv", "HOME", "/tmp/home",
        "--setenv", "LANG", "C.UTF-8",
        "--hostname", "sandbox",
        "--ro-bind", "/usr", "/usr",
        "--symlink", "usr/bin", "/bin", "--symlink", "usr/sbin", "/sbin",
        "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--ro-bind-try", "/etc/ld.so.cache", "/etc/ld.so.cache",
        "--ro-bind-try", "/etc/alternatives", "/etc/alternatives",
        "--proc", "/proc", "--dev", "/dev",
    ]
    if gpu:
        a += [
            "--dev-bind-try", "/dev/dri", "/dev/dri",
            "--dev-bind-try", "/dev/kfd", "/dev/kfd",
            "--ro-bind-try", "/sys/devices", "/sys/devices",
            "--ro-bind-try", "/sys/class", "/sys/class",
            "--ro-bind-try", "/sys/dev", "/sys/dev",
            "--ro-bind-try", "/sys/bus", "/sys/bus",
        ]
    a += ["--tmpfs", "/tmp", "--dir", "/tmp/home", "--tmpfs", "/run"]
    for p in extra_ro:
        a += ["--ro-bind", str(p), str(p)]
    a += ["--ro-bind", str(model), MODEL_IN]
    a += ["--bind", str(socket_dir), SOCKET_DIR_IN]
    if key_fd is not None:
        a += ["--perms", "0400", "--ro-bind-data", str(key_fd), KEY_IN]
    a += ["--chdir", "/tmp", "--", str(server_path), *inner_args]
    return a


def clean_env() -> dict[str, str]:
    """Environment for llama-server built from nothing, so that no LLAMA_ARG_*
    variable (or anything else) leaks in.  Used for the unsandboxed path; the
    sandbox uses --clearenv."""
    return {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp"), "LANG": "C.UTF-8"}
