import datetime as dt
from pathlib import Path

import pytest

from forest import reminders
from forest.vault import Library
from forest.vault.naming import is_valid_stem, suggest_stem

TODAY = dt.date(2027, 3, 5)


@pytest.fixture
def people(lib_dir):
    return Library(lib_dir).scan().people


def test_due_soon_includes_overdue_and_window(people):
    r = reminders.build(people, TODAY)
    due = [(d.person.stem, d.days, d.reason) for d in r.due]
    assert due == [
        ("chen-yu", -4, "春节后问候"),
        ("lena-fischer", 3, "发感谢邮件并问实习时间"),
        ("alex-morgan", 5, "期中后去 office hour"),
    ]
    assert r.due[0].overdue
    r3 = reminders.build(people, TODAY, due_days=3)
    assert [d.person.stem for d in r3.due] == ["chen-yu", "lena-fischer"]


def test_stale_and_never(people):
    r = reminders.build(people, TODAY, stale_days=60)
    assert [(s.person.stem, s.days) for s in r.stale] == [("wang-xiao", 105), ("chen-yu", 67)]
    assert [p.stem for p in r.never] == ["lena-fischer"]


def test_open_tasks_named_by_person(people):
    r = reminders.build(people, TODAY)
    got = sorted((p.stem, t.text) for p, t in r.open_tasks)
    assert got == [
        ("alex-morgan", "把样地照片按编号整理好发给他"),
        ("chen-yu", "寄一份病虫害识别的论文清单"),
        ("chen-yu", "春节后发问候"),
        ("lena-fischer", "把简历按她说的改成一页"),
        ("wang-xiao", "下周发一份影像拼接脚本"),
    ]


def test_bad_dates_are_listed_not_ignored(lib_dir):
    path = lib_dir / "people" / "wang-xiao.md"
    path.write_text(path.read_text(encoding="utf-8").replace("last_contact: 2026-11-20",
                                                             "last_contact: 11/20/2026"),
                    encoding="utf-8")
    people = Library(lib_dir).scan().people
    r = reminders.build(people, TODAY)
    assert [(p.stem, k) for p, k in r.bad_dates] == [("wang-xiao", "last_contact")]
    assert "wang-xiao" not in [p.stem for p in r.never]
    assert "wang-xiao" not in [s.person.stem for s in r.stale]


@pytest.mark.parametrize("name, stem", [
    ("Alex Morgan", "alex-morgan"),
    ("  José  Núñez ", "jose-nunez"),
    ("O'Brien, Pat", "o-brien-pat"),
    ("王晓", ""),
    ("Xiao 王", ""),
    ("!!!", ""),
])
def test_suggest_stem(name, stem):
    assert suggest_stem(name) == stem


@pytest.mark.parametrize("stem, ok", [
    ("xiao-wang", True), ("a1", True), ("Xiao", False), ("xiao--wang", False),
    ("-x", False), ("x.md", False), ("王晓", False), ("a" * 65, False), ("", False),
])
def test_is_valid_stem(stem, ok):
    assert is_valid_stem(stem) is ok


def test_no_network_code_outside_llm():
    """Security requirement 5: only llm/download.py may reach the network, and
    only llm/client.py may open a socket (an AF_UNIX one, to llama-server)."""
    src = Path(__file__).resolve().parents[1] / "src" / "forest"
    banned = ("import socket", "from socket", "urllib", "http.client", "requests", "ssl",
              "AF_INET", ".listen(", ".bind(")
    allowed = {"llm/download.py": {"urllib"},
               "llm/client.py": {"import socket", "http.client"}}
    for path in src.rglob("*.py"):
        rel = path.relative_to(src).as_posix()
        text = path.read_text(encoding="utf-8")
        for word in banned:
            if word in allowed.get(rel, ()):
                continue
            assert word not in text, f"{rel} mentions {word}"
    client = (src / "llm" / "client.py").read_text(encoding="utf-8")
    assert "AF_UNIX" in client and "create_connection" not in client
