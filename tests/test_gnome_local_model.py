"""Run the GNOME transport against the existing Unix-socket test server."""
import hashlib
from pathlib import Path
from threading import Event, Thread

import pytest

from forest import settings
from forest.gnome import local_model
from forest.llm import prompts
from forest.llm.models import HashMismatch, ModelStore
from forest.llm.server import LaunchOptions


@pytest.fixture
def turn(tmp_path, monkeypatch, stand_in_bwrap):
    tests = Path(__file__).resolve().parent
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    server = bin_dir / "llama-server"
    server.write_text(f'#!/bin/sh\nexec /usr/bin/python3 -I {tests / "fake_llama_server.py"} "$@"\n')
    server.chmod(0o755)
    for var in ("XDG_DATA_HOME", "XDG_RUNTIME_DIR", "XDG_STATE_HOME"):
        monkeypatch.setenv(var, str(tmp_path))
    store = ModelStore()
    store.dir.mkdir(parents=True)
    name = "local.gguf"
    (store.dir / name).write_bytes(b"fixture")
    store.record(name, hashlib.sha256(b"fixture").hexdigest())
    monkeypatch.setattr(local_model, "LaunchOptions", lambda **kw: LaunchOptions(
        **kw, extra_ro=(tests, bin_dir)))
    return local_model.LocalTurn(settings.Settings(model=name, server_path=str(server)))


def ask(turn, question="ECHO-NOTES", stop=lambda: False):
    messages = prompts.build_messages(prompts.CHAT, question, [prompts.Note("one.md", "fixture")])
    return "".join(turn(messages, should_stop=stop, max_tokens=1024,
                        temperature=0.2, no_thinking=True))


def test_gnome_local_stream_and_context(turn):
    assert "one.md" in ask(turn)
    assert not ask(turn, "HUGE-PROMPT")
    assert "上下文" in turn.error
    assert ask(turn, "hello") == "这是一个测试回答。" * 3


def test_gnome_refuses_unavailable_sandbox(turn, stand_in_bwrap):
    stand_in_bwrap("missing")
    assert not ask(turn)
    assert "沙箱" in turn.error


def test_gnome_verifies_before_every_launch(turn):
    (ModelStore().dir / turn.saved.model).write_bytes(b"changed")
    with pytest.raises(HashMismatch):
        ask(turn)
    assert "校验" in turn.error


def test_gnome_stop_during_blocking_request(turn, monkeypatch):
    started, stopped = Event(), Event()
    original = local_model.client.stream_chat

    def stream(*args, **kw):
        started.set()
        yield from original(*args, **kw)

    monkeypatch.setattr(local_model.client, "stream_chat", stream)
    thread = Thread(target=ask, args=(turn, "hello", stopped.is_set))
    thread.start()
    try:
        assert started.wait(10)
    finally:
        stopped.set()
        thread.join(10)
    assert not thread.is_alive()
