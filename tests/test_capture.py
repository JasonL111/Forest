"""Synthetic evidence, model boundary and failure injection."""

import json
import threading
from datetime import date

import pytest

from forest.capture import Change, SECTIONS, parse, resolve
from forest.llm import capture
from forest.vault import Library, batch, body
from forest.vault.encrypted import PrivateLibrary

TODAY = date(2024, 3, 1)


@pytest.fixture
def lib(tmp_path):
    (tmp_path / "people").mkdir()
    return Library(tmp_path)


@pytest.mark.parametrize(
    "word,expected",
    [
        ("今天", "2024-03-01"),
        ("前天", "2024-02-28"),
        ("yesterday", "2024-02-29"),
        ("last Friday", "2024-02-23"),
        ("下周三", "2024-03-06"),
        ("这周五", "2024-03-01"),
        ("next Tuesday", "2024-03-05"),
        ("in two weeks", "2024-03-15"),
        ("1998年1月5日", "1998-01-05"),
    ],
)
def test_days(word, expected):
    assert resolve(word, TODAY).isoformat() == expected
    assert resolve("昨天", date(2026, 1, 1)) == date(2025, 12, 31)


@pytest.mark.parametrize("word", ["农历初一", "下个月", "明年", "2025-02-29"])
def test_no_invented_days(word):
    with pytest.raises(ValueError):
        resolve(word, TODAY)


def row(op, value, **extra):
    return dict(op=op, value=value, source=value, uncertain=False, **extra)


@pytest.mark.parametrize(
    "raw",
    [
        row("mine", "我没有答应给他发报告"),
        row("role", "听老李说他可能要离职"),
        row("write", "tea"),
        row("org", "tea", path="file"),
        row("phone", "tea"),
        row("custom", "tea", field="last_contact"),
        row("important", "tea"),
        row("interaction", "tea", date="yesterday"),
        row("org", "tea\n---"),
        dict(row("name", "invented"), source="tea"),
        dict(row("role", "tea"), uncertain=1),
    ],
)
def test_reject(raw):
    with pytest.raises(ValueError):
        parse(raw, raw["source"], TODAY, None)


def test_markdown(lib):
    path = lib.people_dir / "a.md"
    path.write_text(
        "---\nname: A\nunknown: yes # keep\nlast_contact: 2025-01-01\n---\n## 一句话\nold\n## Custom\n  preserve\n"
    )
    p = lib.load(path)
    changes = [
        parse(row(op, "挺靠谱的，就是有点磨叽"), "挺靠谱的，就是有点磨叽", TODAY, p)
        for op in SECTIONS
    ]
    changes.extend(
        [
            parse(row("interaction", "meal"), "meal", TODAY, p),
            parse(row("custom", "tea", field="drink"), "tea", TODAY, p),
            parse(row("org", "Test"), "Test", TODAY, p),
            parse(row("next_contact", "明天"), "明天", TODAY, p),
            parse(
                dict(
                    row("important", "Day", date="2026-01-01", repeat="yearly"),
                    source="Day 2026-01-01",
                ),
                "Day 2026-01-01",
                TODAY,
                p,
            ),
        ]
    )
    assert changes[5].defaulted
    batch.save(lib, [(p, "", changes)])
    saved = lib.reload(p)
    assert saved.field("drink") == "tea" and saved.field("next_contact") == "2024-03-02"
    assert saved.field("last_contact") == "2025-01-01"
    assert saved.field("org") == "Test" and "Day" in saved.field("important_dates")
    assert (
        "unknown: yes # keep" in saved.text() and "## Custom\n  preserve" in saved.body
    )
    assert (
        "## 人物印象" not in saved.body
        and saved.body.count("挺靠谱的，就是有点磨叽") == 5
    )


def test_tasks_exchanges(lib):
    p = lib.create_person("a", "A")
    changes = [
        parse(row("exchange", "tea", kind=k), "tea", TODAY, p)
        for k in body.EXCHANGE_TYPES
    ]
    changes.extend(parse(row(k, k), k, TODAY, p) for k in ("mine", "theirs"))
    batch.save(lib, [(p, "", changes)])
    p = lib.reload(p)
    assert {e.kind for e in p.exchanges()} == set(body.EXCHANGE_TYPES)
    assert not p.date("last_contact")
    assert {t.direction for t in p.tasks()} == {"mine", "theirs"}
    batch.save(lib, [(p, "", [parse(row("complete", "mine"), "mine", TODAY, p)])])
    assert {t.title: t.state for t in lib.reload(p).tasks()} == {
        "mine": "done",
        "theirs": "open",
    }


def groups(p):
    return [
        (None, "B", [Change("impression", "green tea", "green tea", False)]),
        (p, "", [Change("org", "New", "New", False)]),
    ]


@pytest.mark.parametrize("private", [False, True])
def test_mixed_save(lib, private, tmp_path):
    if private:
        lib = PrivateLibrary.create(tmp_path / "sealed", "A unique long test password")
    p = lib.create_person("a", "A")
    batch.save(lib, groups(p))
    assert {q.name for q in lib.scan().people} == {"A", "B"}
    assert lib.reload(p).field("org") == "New"
    assert not batch.pending(lib)
    if private:
        assert all(b"green tea" not in f.read_bytes() for f in lib.root.iterdir())
        lib.lock()
    with pytest.raises(ValueError):
        batch.save(lib, groups(p))


@pytest.mark.parametrize("crash", [True, False])
def test_failure_after_create(lib, monkeypatch, crash):
    p = lib.create_person("a", "A")

    def fail(*_):
        raise KeyboardInterrupt if crash else OSError

    monkeypatch.setattr(batch, "atomic_replace", fail)
    with pytest.raises(KeyboardInterrupt if crash else OSError):
        batch.save(lib, groups(p))
    if crash:
        assert batch.pending(lib)
        batch.recover(Library(lib.root))
    assert lib.person_paths() == [p.path] and not batch.pending(lib)
    assert not lib.changed_on_disk(p)


@pytest.mark.parametrize("problem", ["dirty", "external", "readonly"])
def test_preflight(lib, problem):
    p = lib.create_person("a", "A")
    if problem == "external":
        p.path.write_text("outside")
    elif problem == "dirty":
        p.dirty = True
    else:
        p.read_only_reason = "invalid"
    with pytest.raises(ValueError):
        batch.save(lib, groups(p))
    assert lib.person_paths() == [p.path]


def test_batched_discovery(lib, monkeypatch):
    p = lib.create_person("a", "Alex", [("aliases", ["老王"])])
    p.set_body("private detail")
    calls = []

    def tokens(sock, key, messages, **kw):
        data = json.loads(messages[1]["content"])
        return 4000 if len(data.get("catalog", {})) > 80 else 100

    def fake(sock, key, messages, *args, **kw):
        assert kw["json_object"]
        data = json.loads(messages[1]["content"])
        if "catalog" in data:
            assert "private detail" not in str(data)
            calls.extend(data["catalog"])
            yield json.dumps(
                {
                    "people": [
                        {"mention": "老王", "ids": []},
                        {"mention": "Jo", "ids": []},
                    ]
                }
            )
        else:
            assert "private detail" in data["existing"]
            yield json.dumps({"changes": [row("interaction", "吃饭")]})

    monkeypatch.setattr(capture.client, "prompt_tokens", tokens)
    monkeypatch.setattr(capture.client, "stream_chat", fake)
    session = capture.Session(
        "",
        "",
        4096,
        threading.Event(),
        "老王和 Jo 吃饭",
        TODAY,
        {str(i): p for i in range(140)},
        lambda k: None,
    )
    a, b = session.discover()
    assert (
        len(set(calls)) == 140 and len(a.ids) == 140 and a.target is None and not b.ids
    )
    a.target = "0"
    assert session.detail(a)[0].day == TODAY
    session.stop.set()
    with pytest.raises(InterruptedError):
        session.discover()


def test_uncertain_attribution_and_deletion(lib):
    text = "听老李说陈总可能要离职了。"
    change = parse(dict(row("impression", "离职"), source=text), text, TODAY, None)
    assert change.uncertain and change.value == text
    p = lib.create_person("a", "A", [("phone", "12345")])
    raw = dict(row("remove", "12345", field="phone"), source="A 不再用这个号")
    with pytest.raises(ValueError):
        parse(dict(raw, source="A"), "A", TODAY, p)
    removal = parse(raw, raw["source"], TODAY, p)
    assert removal.old(p) == "12345"
    batch.save(lib, [(p, "", [removal])])
    assert not lib.reload(p).phones


def test_retry_and_capacity(monkeypatch):
    requests = []

    def fake(*args, **kwargs):
        requests.append(args)
        yield "broken" if len(requests) == 1 else '{"people":[]}'

    monkeypatch.setattr(capture.client, "stream_chat", fake)
    monkeypatch.setattr(capture.client, "prompt_tokens", lambda *a, **kw: 100)
    session = capture.Session(
        "", "", 2048, threading.Event(), "a friend", TODAY, {}, None
    )
    assert session.discover() == [] and len(requests) == 2
    session.ctx = 120
    with pytest.raises(capture.Capacity):
        session.discover()
    assert len(requests) == 2


def test_recovery_refuses_unrelated_edit(lib, monkeypatch):
    p = lib.create_person("one", "One")
    q = lib.create_person("two", "Two")
    replace = batch.atomic_replace

    def fail_second(path, *args):
        if path == q.path:
            raise KeyboardInterrupt
        replace(path, *args)

    monkeypatch.setattr(batch, "atomic_replace", fail_second)
    with pytest.raises(KeyboardInterrupt):
        batch.save(lib, [groups(p)[1], groups(q)[1]])
    assert lib.reload(p).field("org") == "New"
    p.path.write_text("external edit")
    with pytest.raises(OSError):
        batch.recover(lib)
    assert p.path.read_text() == "external edit" and batch.pending(lib)


def test_encrypted_failed_index(lib, tmp_path, monkeypatch):
    private = PrivateLibrary.create(tmp_path / "sealed", "A unique long test password")
    p = private.create_person("a", "A")

    def fail(*args):
        raise OSError

    monkeypatch.setattr(private, "_commit", fail)
    with pytest.raises(OSError):
        batch.save(private, groups(p))
    assert private.person_paths() == [p.path] and not private.changed_on_disk(p)
    assert not any(b"green tea" in path.read_bytes() for path in private.root.iterdir())


def test_multiple_named_new_people(monkeypatch):
    monkeypatch.setattr(capture.client, "prompt_tokens", lambda *a, **kw: 20)
    result = {
        "people": [
            {"mention": name, "ids": [], "named": True} for name in ("Alice", "Bob")
        ]
    }
    monkeypatch.setattr(
        capture.client, "stream_chat", lambda *a, **kw: iter([json.dumps(result)])
    )
    session = capture.Session(
        "", "", 2048, threading.Event(), "Alice and Bob", TODAY, {}, None
    )
    assert [m.target for m in session.discover()] == ["new", "new"]


def test_latin_alias_fallback_is_bounded_and_ambiguous(lib, monkeypatch):
    people = {k: lib.create_person(k, k, [("aliases", ["George"])])
              for k in ("one", "two")}
    monkeypatch.setattr(capture.client, "prompt_tokens", lambda *a, **kw: 50)
    monkeypatch.setattr(capture.client, "stream_chat", lambda *a, **kw: ['{"people":[]}'])
    session = capture.Session("", "", 4096, threading.Event(),
                              "今天和GEORGE见面", TODAY, people, None)
    match, = session.discover()
    assert match.ids == ["one", "two"] and match.target is None
    session.text = "去Georgetown和George2及my_George吃饭"
    assert not session.discover()
