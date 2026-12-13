"""Extra filesystem containment, applied only inside the model's sandbox.

This standalone helper makes no network calls, and never runs in preexec_fn
or installs a ruleset on the GUI. See Linux's userspace-api/landlock.html.
"""

from __future__ import annotations

import ctypes as C
import errno
import os
import stat
import sys
from pathlib import Path

STATUS = "forest-landlock:"
FAILURE = "forest-landlock-error:"
# __NR_landlock_* in Linux's x86-64 and asm-generic syscall tables.
CREATE, ADD, RESTRICT = 444, 445, 446
UNAVAILABLE = {errno.ENOSYS, errno.EOPNOTSUPP, errno.EPERM, errno.EACCES}
EXECUTE, WRITE, READ, LIST = (1 << i for i in range(4))
REMOVE_FILE, MAKE_SOCK = 1 << 5, 1 << 9
REFER, TRUNCATE = 1 << 13, 1 << 14
READ_TREE = READ | LIST


class PathRule(C.Structure):
    _pack_ = 1
    _fields_ = [("allowed_access", C.c_uint64), ("parent_fd", C.c_int32)]


def _call(function, *args):
    n = function(*args)
    if n < 0:
        code = C.get_errno()
        raise OSError(code, os.strerror(code))
    return n


def abi_version() -> int:
    """Zero if the running Linux platform cannot provide Landlock here."""
    if (not sys.platform.startswith("linux") or C.sizeof(C.c_void_p) != 8
            or os.uname().machine not in {"x86_64", "aarch64"}):
        return 0
    libc = C.CDLL(None, use_errno=True)
    libc.syscall.restype = C.c_long
    try:
        return _call(libc.syscall, C.c_long(CREATE), C.c_void_p(), C.c_size_t(0), C.c_uint(1))
    except OSError as e:
        if e.errno in UNAVAILABLE:
            return 0
        raise


def restrict(rules: list[tuple[str, int]], abi: int) -> None:
    """Restrict this (single-threaded) launcher and everything it execs."""
    libc = C.CDLL(None, use_errno=True)
    libc.syscall.restype = C.c_long
    mask = (1 << 13) - 1
    if abi >= 2:
        mask |= REFER
    if abi >= 3:
        mask |= TRUNCATE
    handled = C.c_uint64(mask)
    fd = _call(libc.syscall, C.c_long(CREATE), C.byref(handled), C.c_size_t(C.sizeof(handled)), C.c_uint(0))
    try:
        for path, rights in rules:
            parent = os.open(path, os.O_PATH | os.O_CLOEXEC)
            try:
                mode = os.fstat(parent).st_mode
                if not stat.S_ISDIR(mode):
                    rights &= EXECUTE | WRITE | READ | TRUNCATE
                rule = PathRule(rights & mask, parent)
                _call(libc.syscall, C.c_long(ADD), C.c_int(fd), C.c_uint(1), C.byref(rule), C.c_uint(0))
            finally:
                os.close(parent)
        # PR_SET_NO_NEW_PRIVS; required when not privileged in this namespace.
        # Landlock applies at a specific point, not in a forked GUI thread.
        _call(libc.prctl, C.c_int(38), C.c_ulong(1), C.c_ulong(0), C.c_ulong(0), C.c_ulong(0))
        _call(libc.syscall, C.c_long(RESTRICT), C.c_int(fd), C.c_uint(0))
    finally:
        os.close(fd)


def install(model: str, socket_dir: str, *,
            key: str | None = None, extra: tuple[str, ...] = (),
            flatpak: bool = False) -> int:
    abi = abi_version()
    if not abi:
        print(f"{STATUS} unavailable; primary sandbox retained", file=sys.stderr, flush=True)
        return 0
    rules = [("/usr", READ_TREE | EXECUTE), (model, READ),
             (socket_dir, LIST | MAKE_SOCK | REMOVE_FILE)]
    rules.extend((p, READ_TREE | EXECUTE) for p in extra)
    if flatpak:
        rules.append(("/app", READ_TREE | EXECUTE))
    elif os.path.isdir("/opt/llama"):
        rules.append(("/opt/llama", READ_TREE | EXECUTE))
    if key is not None:
        # Flatpak passes a pipe on an existing fd. The stand-in bwrap also
        # uses a pipe here; the kernel cannot create a path rule for pipefs.
        if stat.S_ISREG(os.stat(key).st_mode):
            rules.append((key, READ))
    # Read native loader/GPU data and kernel information used by llama.cpp.
    # Do not grant an entire /etc, home, /run, /dev, or /proc.
    optional = ("/etc/ld.so.cache", "/etc/alternatives", "/etc/vulkan", "/etc/OpenCL",
                "/sys", "/proc/self", "/proc/cpuinfo", "/proc/meminfo", "/proc/mounts",
                "/proc/driver/nvidia", "/proc/sys/kernel/osrelease")
    if flatpak:
        optional += ("/.flatpak-info",)
    rules.extend((p, READ_TREE) for p in optional if os.path.exists(p))
    devices = ("/dev/null", "/dev/zero", "/dev/random", "/dev/urandom", "/dev/kfd",
               *map(str, Path("/dev/dri").glob("renderD*")),
               *map(str, Path("/dev").glob("nvidia*")))
    for p in devices:
        try:
            mode = os.stat(p).st_mode
        except FileNotFoundError:
            continue
        if stat.S_ISCHR(mode):
            rules.append((p, READ | WRITE))
    restrict(rules, abi)
    print(f"{STATUS} active (ABI {abi})", file=sys.stderr, flush=True)
    return abi


def main(argv: list[str]) -> int:
    # The caller constructs these paths and the command, after setting up
    # bubblewrap. Positional strings are never interpreted by a shell.
    try:
        marker = argv.index("--")
        model, run, key, *extra = argv[:marker]
        command = argv[marker + 1:]
        if not command or not all(os.path.isabs(p) for p in (model, run, command[0], *extra)):
            raise ValueError
        install(model, run, key=key or None, extra=tuple(extra))
        os.execve(command[0], command, os.environ)
    except OSError as e:
        print(f"{FAILURE} errno {e.errno}", file=sys.stderr, flush=True)
    except Exception as e:
        print(f"{FAILURE} {type(e).__name__}", file=sys.stderr, flush=True)
    return 121


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
