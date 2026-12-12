"""Run with the extracted AppImage's isolated Python, in its root directory."""
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from forest.llm import sandbox
from forest.llm.syscalls import policy
from forest.llm.models import ModelStore
from forest.llm.server import LaunchOptions, LlamaServer, ServerError

root = Path.cwd()
llama = root / "llama"
server = str(llama / "llama-server")
with TemporaryDirectory() as directory:
    tmp = Path(directory)
    probe = tmp / "probe.gguf"
    probe.write_bytes(b"probe")
    run = tmp / "run"
    run.mkdir(mode=0o700)
    # Use the exact model mount, namespace, environment and capability policy.
    with policy() as sec:
        argv = sandbox.bwrap_argv(str(root / "libexec/bwrap"), server, probe, run,
                                  None, ["--version"], server_root=llama, policy_fd=sec,
                                  digest=hashlib.sha256(b"probe").hexdigest())
        subprocess.run(argv, check=True, env={}, timeout=60, pass_fds=(sec,))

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
