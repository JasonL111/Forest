"""Section-level operations on the Markdown body of a person file.

All functions take the body text and return new body text.  Lines outside
the touched spot are left byte-for-byte as they were, including their own
line endings.  Messages in exceptions never contain note text.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass

from .frontmatter import line_ending, split_lines, strip_eol

CONTACTS = "往来记录"
GIFTS = "礼尚往来"
PROMISES = "承诺与跟进"
LEGACY_TITLES = {
    "送礼记录": GIFTS,
    "答应过的事": PROMISES,
    "我能帮他的": "我能提供的帮助",
    "他可能帮得上的": "专长与资源",
    "关心的事": "近期关注",
    "一句话": "人物印象",
}

GIFT_HEADER = ("日期", "送了什么", "场合", "反应")

_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$")
_FENCE_RE = re.compile(r"^[ \t]{0,3}(```|~~~)")
_TASK_RE = re.compile(r"^(?P<lead>[ \t]*[-*+][ \t]+\[)(?P<mark>[ xX])(?P<rest>\].*)$")
_DATED_ENTRY_RE = re.compile(r"^(?P<bullet>[ \t]*(?:[-*+][ \t]+)?)\d{4}-\d{2}-\d{2}")
# A due date at the end of a promise: 「（截止 2027-03-20）」, also with ASCII
# brackets, a colon, or no brackets at all (「… 截止 2027-03-20」).
_DUE_RE = re.compile(
    r"(?:[ \t]*[（(][ \t]*截止[ \t]*[:：]?[ \t]*(?P<a>\d{4}-\d{2}-\d{2})[ \t]*[)）]"
    r"|[ \t]+截止[ \t]*[:：]?[ \t]*(?P<b>\d{4}-\d{2}-\d{2}))[ \t]*$")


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
    title: str = ""   # ``text`` without a trailing 「（截止 YYYY-MM-DD）」
    due: dt.date | None = None

    def __post_init__(self):
        if not self.title:
            title, due = split_due(self.text)
            object.__setattr__(self, "title", title)
            object.__setattr__(self, "due", due)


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
    target = LEGACY_TITLES.get(name, name)
    for sec in sections(lines):
        if sec.level == 2 and LEGACY_TITLES.get(sec.title, sec.title) == target:
            return sec
    return None


def current_section_headings(body: str) -> str:
    """Modernize known H2 labels for preview or new notes, not existing files."""
    lines = split_lines(body)
    for sec in sections(lines):
        new = LEGACY_TITLES.get(sec.title)
        if sec.level == 2 and new is not None:
            index = sec.heading
            raw = lines[index]
            start = len(raw) - len(raw[2:].lstrip(" \t"))
            lines[index] = raw[:start] + new + raw[start + len(sec.title):]
    return "".join(lines)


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
#
# A promise is a task-list line in 答应过的事: ``- [ ] text`` while open,
# ``- [x] text`` once kept.  An optional due date sits at the end of the text
# as 「（截止 YYYY-MM-DD）」, which still reads naturally in the notes.  The
# functions that change a line take the line's index and its text as it was
# read, and refuse with LineMismatch when the line has changed since.

def split_due(text: str) -> tuple[str, dt.date | None]:
    """``("寄书给他", date)`` for 「寄书给他（截止 2027-03-20）」.

    A date that does not exist (2027-02-30) is not a due date; the text is
    then returned whole, so nothing the person wrote is hidden."""
    m = _DUE_RE.search(text)
    if m:
        try:
            due = dt.date.fromisoformat(m.group("a") or m.group("b"))
        except ValueError:
            return text, None
        title = text[:m.start()].rstrip()
        if title:
            return title, due
    return text, None


def task_text(title: str, due: dt.date | None = None) -> str:
    """The text after ``[ ] `` for a promise and its optional due date."""
    title = _one_line(title)
    if not title:
        raise BodyError("a promise needs some text")
    return f"{title}（截止 {due.isoformat()}）" if due else title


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


def _task_at(lines: list[str], line: int, expected_raw: str) -> re.Match:
    if not (0 <= line < len(lines)) or strip_eol(lines[line]) != expected_raw:
        raise LineMismatch("task line changed since it was read")
    m = _TASK_RE.match(expected_raw)
    if not m:
        raise LineMismatch("line is not a task")
    return m


def set_task(body: str, line: int, expected_raw: str, done: bool) -> str:
    """Check or uncheck the task at ``line``; the line must still read ``expected_raw``."""
    lines = split_lines(body)
    m = _task_at(lines, line, expected_raw)
    if (m.group("mark") != " ") == done:
        return body
    mark = "x" if done else " "
    lines[line] = m.group("lead") + mark + m.group("rest") + line_ending(lines[line])
    return "".join(lines)


def edit_task(body: str, line: int, expected_raw: str, title: str,
              due: dt.date | None = None) -> str:
    """Give the task at ``line`` new text and due date; its bullet and tick stay."""
    lines = split_lines(body)
    m = _task_at(lines, line, expected_raw)
    new = m.group("lead") + m.group("mark") + "] " + task_text(title, due)
    if new == expected_raw:
        return body
    lines[line] = new + line_ending(lines[line])
    return "".join(lines)


def delete_task(body: str, line: int, expected_raw: str) -> str:
    """Remove the task line at ``line`` and nothing else."""
    lines = split_lines(body)
    _task_at(lines, line, expected_raw)
    if line == len(lines) - 1 and line > 0 and line_ending(lines[line]) == "":
        # The last line had no newline; the one before it becomes the last.
        lines[line - 1] = strip_eol(lines[line - 1])
    del lines[line]
    return "".join(lines)


def add_task(body: str, title: str, due: dt.date | None = None, newline: str = "\n") -> str:
    """Add an open promise after the last one in 答应过的事.

    With no promises yet it goes after the section's last line of text (its
    heading, when the section is empty), keeping a blank line before
    whatever follows.  With no section, the section is added at the end."""
    lines = split_lines(body)
    text = task_text(title, due)
    sec = find_section(lines, PROMISES)
    if sec is None:
        _append_section(lines, PROMISES, ["- [ ] " + text], newline)
        return "".join(lines)
    last_task = None
    last_text = sec.heading
    for i in range(sec.heading + 1, sec.end):
        s = strip_eol(lines[i])
        if _TASK_RE.match(s):
            last_task = i
        if s.strip():
            last_text = i
    if last_task is not None:
        m = _TASK_RE.match(strip_eol(lines[last_task]))
        _insert(lines, last_task + 1, m.group("lead") + " ] " + text, newline)
        return "".join(lines)
    at = last_text + 1
    if last_text == sec.heading and at < sec.end and strip_eol(lines[at]).strip() == "":
        at += 1          # keep a blank line that follows the heading
    elif last_text != sec.heading:
        _insert(lines, at, "", newline)      # a blank line after the section's text
        at += 1
    _insert(lines, at, "- [ ] " + text, newline)
    after = at + 1
    if after < len(lines) and strip_eol(lines[after]).strip():
        lines.insert(after, newline)
    return "".join(lines)
