"""Section-level operations on the Markdown body of a person file.

All functions take the body text and return new body text.  Lines outside
the touched spot are left byte-for-byte as they were, including their own
line endings.  Messages in exceptions never contain note text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .frontmatter import line_ending, split_lines, strip_eol

CONTACTS = "往来记录"
GIFTS = "送礼记录"
PROMISES = "答应过的事"

GIFT_HEADER = ("日期", "送了什么", "场合", "反应")

_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$")
_FENCE_RE = re.compile(r"^[ \t]{0,3}(```|~~~)")
_TASK_RE = re.compile(r"^(?P<lead>[ \t]*[-*+][ \t]+\[)(?P<mark>[ xX])(?P<rest>\].*)$")
_DATED_ENTRY_RE = re.compile(r"^(?P<bullet>[ \t]*(?:[-*+][ \t]+)?)\d{4}-\d{2}-\d{2}")


class BodyError(Exception):
    pass


class LineMismatch(BodyError):
    """The line to change no longer matches what the caller saw."""


@dataclass(frozen=True)
class Section:
    title: str        # first word of the heading text, e.g. "往来记录"
    level: int
    heading: int      # index of the heading line
    end: int          # index one past the last line of the section


@dataclass(frozen=True)
class Task:
    line: int         # index into the body's lines
    done: bool
    text: str         # text after "[ ] "
    raw: str          # the full line without line ending


def heading_title(text: str) -> str:
    """Section name used for matching: text up to the first space or bracket."""
    text = text.strip().rstrip("#").strip()
    return re.split(r"[ \t　（(]", text, maxsplit=1)[0]


def sections(lines: list[str]) -> list[Section]:
    """All headings outside fenced code blocks, with the extent of each section."""
    heads: list[tuple[int, int, str]] = []
    in_fence = False
    for i, raw in enumerate(lines):
        s = strip_eol(raw)
        if _FENCE_RE.match(s):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _HEADING_RE.match(s)
        if m:
            heads.append((i, len(m.group(1)), heading_title(m.group(2))))
    out = []
    for n, (i, level, title) in enumerate(heads):
        end = len(lines)
        for j, lv, _ in heads[n + 1:]:
            if lv <= level:
                end = j
                break
        out.append(Section(title, level, i, end))
    return out


def find_section(lines: list[str], name: str) -> Section | None:
    for sec in sections(lines):
        if sec.level == 2 and sec.title == name:
            return sec
    return None


def _one_line(text: str) -> str:
    return re.sub(r"[\r\n  \x85]+", " ", text).strip()


def _insert(lines: list[str], index: int, content: str, newline: str) -> None:
    """Insert ``content`` as a new line at ``index`` keeping EOF conventions."""
    if index >= len(lines):
        if lines and line_ending(lines[-1]) == "":
            lines[-1] += newline
            lines.append(content)  # file had no final newline; keep it that way
        else:
            lines.append(content + newline)
    else:
        lines.insert(index, content + newline)


def _append_section(lines: list[str], name: str, content: list[str], newline: str) -> None:
    if lines and line_ending(lines[-1]) == "":
        lines[-1] += newline
    if lines and strip_eol(lines[-1]).strip() != "":
        lines.append(newline)
    lines.append(f"## {name}{newline}")
    lines.append(newline)
    for c in content:
        lines.append(c + newline)


def section_text(body: str, name: str) -> str | None:
    lines = split_lines(body)
    sec = find_section(lines, name)
    if sec is None:
        return None
    return "".join(lines[sec.heading:sec.end])


# ------------------------------------------------------------ contact log

def contact_line(date: str, occasion: str = "", content: str = "") -> str:
    parts = [_one_line(p) for p in (date, occasion, content)]
    return " ".join(p for p in parts if p)


def add_contact(body: str, date: str, occasion: str = "", content: str = "",
                newline: str = "\n") -> str:
    """Insert a dated line at the top of the 往来记录 section."""
    lines = split_lines(body)
    entry = contact_line(date, occasion, content)
    sec = find_section(lines, CONTACTS)
    if sec is None:
        _append_section(lines, CONTACTS, ["- " + entry], newline)
        return "".join(lines)
    first = None
    for i in range(sec.heading + 1, sec.end):
        if strip_eol(lines[i]).strip():
            first = i
            break
    bullet = "- "
    if first is not None:
        m = _DATED_ENTRY_RE.match(strip_eol(lines[first]))
        if m:
            bullet = m.group("bullet")
        _insert(lines, first, bullet + entry, newline)
    else:
        _insert(lines, sec.heading + 1, bullet + entry, newline)
    return "".join(lines)


# --------------------------------------------------------------- gift table

def _cell(text: str) -> str:
    return _one_line(text).replace("|", "\\|")


def gift_row(date: str, item: str, occasion: str = "", reaction: str = "") -> str:
    return "| " + " | ".join(_cell(c) for c in (date, item, occasion, reaction)) + " |"


def add_gift(body: str, date: str, item: str, occasion: str = "", reaction: str = "",
             newline: str = "\n") -> str:
    """Append a row to the table in 送礼记录, creating the table if needed."""
    lines = split_lines(body)
    row = gift_row(date, item, occasion, reaction)
    header = ["| " + " | ".join(GIFT_HEADER) + " |", "|" + "---|" * len(GIFT_HEADER)]
    sec = find_section(lines, GIFTS)
    if sec is None:
        _append_section(lines, GIFTS, header + [row], newline)
        return "".join(lines)
    last_table = None
    for i in range(sec.heading + 1, sec.end):
        if strip_eol(lines[i]).lstrip().startswith("|"):
            last_table = i
    if last_table is not None:
        _insert(lines, last_table + 1, row, newline)
        return "".join(lines)
    # No table yet: put it after the heading (and any blank lines right after it).
    at = sec.heading + 1
    if at < len(lines) and strip_eol(lines[at]).strip() == "":
        at += 1
    for k, content in enumerate(header + [row]):
        _insert(lines, at + k, content, newline)
    # Keep a blank line between the table and whatever follows.
    after = at + len(header) + 1
    if after < len(lines) and strip_eol(lines[after]).strip():
        lines.insert(after, newline)
    return "".join(lines)


# ------------------------------------------------------------------- tasks

def list_tasks(body: str) -> list[Task]:
    lines = split_lines(body)
    sec = find_section(lines, PROMISES)
    if sec is None:
        return []
    out = []
    for i in range(sec.heading + 1, sec.end):
        s = strip_eol(lines[i])
        m = _TASK_RE.match(s)
        if m:
            text = m.group("rest")[1:].strip()
            out.append(Task(i, m.group("mark") != " ", text, s))
    return out


def set_task(body: str, line: int, expected_raw: str, done: bool) -> str:
    """Check or uncheck the task at ``line``; the line must still read ``expected_raw``."""
    lines = split_lines(body)
    if not (0 <= line < len(lines)) or strip_eol(lines[line]) != expected_raw:
        raise LineMismatch("task line changed since it was read")
    m = _TASK_RE.match(expected_raw)
    if not m:
        raise LineMismatch("line is not a task")
    if (m.group("mark") != " ") == done:
        return body
    mark = "x" if done else " "
    lines[line] = m.group("lead") + mark + m.group("rest") + line_ending(lines[line])
    return "".join(lines)
