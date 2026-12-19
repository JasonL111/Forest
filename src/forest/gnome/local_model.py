"""One sandboxed server per turn. No prompt, reply or server log is kept here."""
from dataclasses import replace
from threading import Event, Lock, Thread
from time import monotonic, sleep

from .. import bundle, flatpak
from ..i18n import tr_noop
from ..llm import client
from ..llm.models import HashMismatch, ModelStore, UnknownModel
from ..llm.presets import CPU_BACKEND, PRESETS
from ..llm.server import LaunchOptions, LlamaServer, State

# The server owns one runtime socket. A cancelled worker must finish cleanup
# before a later worker can prepare that socket, even across library changes.
_slot = Lock()


def current_name(saved):
    return saved.model or PRESETS[0].filename


class LocalTurn:
    def __init__(self, saved):
        self.saved = saved
        self.error = tr_noop("本地模型未能完成回答。请检查模型和上下文长度。")

    def __call__(self, messages, *, should_stop, **options):
        while not _slot.acquire(timeout=0.1):
            if should_stop():
                return
        try:
            if not should_stop():
                yield from self._run(messages, should_stop, options)
        finally:
            _slot.release()

    def _run(self, messages, should_stop, options):
        store = ModelStore()
        saved = self.saved
        model = store.get(current_name(saved))
        if not model.present:
            self.error = tr_noop("请在设置的模型页下载或选择本地模型。")
            return
        if not model.expected:
            self.error = tr_noop("请先在设置的隐私页核对并信任这个文件。")
            return
        choice = (bundle.ServerChoice(flatpak.SERVER, None, True) if flatpak.inside()
                  else bundle.resolve_server(saved.server_path))
        opts = LaunchOptions(server=choice.path, server_root=choice.root,
                             backend=bundle.backend_for(choice, saved.backend),
                             ctx=saved.ctx or (model.preset.ctx if model.preset else 8192),
                             kv_q8=saved.kv_q8)
        server = LlamaServer(store)
        finished = Event()
        watcher = None

        def interrupt():
            # Closing a blocked socket read cannot wait for another token.
            while not finished.wait(0.1):
                if should_stop():
                    server.stop()
                    return

        try:
            self.error = tr_noop("模型沙箱不可用。请检查 bubblewrap 或 Flatpak 子沙箱和 llama-server。")
            check = server.self_test(opts, model)
            if not check.ok and check.missing and not should_stop():
                opts = replace(opts, gpu=False, backend=CPU_BACKEND)
                check = server.self_test(opts, model)
            if not check.ok or should_stop():
                return
            self.error = tr_noop("无法在沙箱内启动模型。请检查模型文件和可用内存。")
            # This worker outlives its child, as required by bwrap --die-with-parent.
            server.start(model, opts, cancelled=should_stop)
            deadline = monotonic() + 120
            while not should_stop():
                state = server.poll()
                if state == State.READY:
                    break
                if state != State.LOADING or monotonic() >= deadline:
                    return
                sleep(0.15)
            if should_stop():
                return
            self.error = tr_noop("本地模型未能完成回答。请检查模型和上下文长度。")
            watcher = Thread(target=interrupt, daemon=True)
            watcher.start()
            sock, key = server.socket_path, server.key
            try:
                count = client.prompt_tokens(sock, key, messages, no_thinking=True)
            except client.AuthError:
                raise
            except client.ClientError:
                # Older servers enforce the context limit themselves.
                count = None
            if count is not None and count + options["max_tokens"] > opts.ctx:
                self.error = tr_noop("超出上下文长度。请减少引用或在设置中调大上下文。")
                return
            if not should_stop():
                yield from client.stream_chat(sock, key, messages, should_stop=should_stop, **options)
        except (HashMismatch, UnknownModel):
            self.error = tr_noop("模型校验失败。请重新下载或核对文件。")
            raise
        finally:
            finished.set()
            if watcher is not None:
                watcher.join()
            server.stop()
            server.clear()
