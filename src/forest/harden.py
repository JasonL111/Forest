"""Process hardening applied at start-up (decision 12 in the design notes).

* RLIMIT_CORE = 0: no core file is written by the kernel or kept by
  systemd-coredump, which honours the limit it receives with %c.
* PR_SET_DUMPABLE = 0: the kernel will not dump this process, and other
  processes of the same user cannot ptrace it or read /proc/<pid>/mem.

Both are best effort: a failure is reported to the caller, never fatal.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import resource

PR_SET_DUMPABLE = 4
PR_GET_DUMPABLE = 3


def disable_core_dumps() -> dict[str, bool]:
    result = {"rlimit_core": False, "not_dumpable": False}
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        result["rlimit_core"] = True
    except (ValueError, OSError):
        pass
    try:
        libc = ctypes.CDLL(ctypes.util.find_library("c") or "libc.so.6", use_errno=True)
        if libc.prctl(PR_SET_DUMPABLE, 0, 0, 0, 0) == 0:
            result["not_dumpable"] = libc.prctl(PR_GET_DUMPABLE, 0, 0, 0, 0) == 0
    except (OSError, AttributeError):
        pass
    return result
