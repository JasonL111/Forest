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
PROMISES = "待跟进事项"
LEGACY_TITLES = {
    "送礼记录": GIFTS,
    "答应过的事": PROMISES,
    "承诺与跟进": PROMISES,
    "我能帮他的": "我能提供的帮助",
    "他可能帮得上的": "专长与资源",
    "关心的事": "近期关注",
    "一句话": "人物印象",
}

GIFT_HEADER = ("日期", "送了什么", "场合", "反应")

_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$")
_FENCE_RE = re.compile(r"^[ \t]{0,3}(```|~~~)")
_TASK_RE = re.compile(r"^(?P<lead>[ \t]*[-*+][ \t]+\[)(?P<mark>[ xX-])(?P<rest>\].*)$")
_DATED_ENTRY_RE = re.compile(r"^(?P<bullet>[ \t]*(?:[-*+][ \t]+)?)\d{4}-\d{2}-\d{2}")
# A due date at the end of a follow-up: 「（截止 2027-03-20）」, also with ASCII
# brackets, a colon, or no brackets at all (「… 截止 2027-03-20」).  After a
# postponement the first date stays in the brackets: 「（截止 2027-03-27，原定
# 2027-03-20）」.
_DATE = r"\d{4}-\d{2}-\d{2}"
_DUE_RE = re.compile(
    rf"(?:[ \t]*[（(][ \t]*截止[ \t]*[:：]?[ \t]*(?P<a>{_DATE})"
    rf"(?:[ \t]*[，,；;][ \t]*原定[ \t]*[:：]?[ \t]*(?P<first>{_DATE}))?[ \t]*[)）]"
    rf"|[ \t]+截止[ \t]*[:：]?[ \t]*(?P<b>{_DATE}))[ \t]*$")

# Who promised: a follow-up sits under one of these headings in 待跟进事项.
# Lines right under the section heading, or under any other subheading, are
# the user's own promises, as before there were two directions.
MINE, THEIRS = "mine", "theirs"
SUBSECTIONS = {MINE: "我答应对方的", THEIRS: "对方答应我的"}
_SUBSECTION_NAMES = {
    "我答应对方的": MINE, "我答应的": MINE, "我答应他的": MINE, "我答应她的": MINE,
    "对方答应我的": THEIRS, "对方答应的": THEIRS, "他答应我的": THEIRS, "她答应我的": THEIRS,
}

# The mark between the brackets.
OPEN, DONE, CANCELLED = "open", "done", "cancelled"
_MARKS = {OPEN: " ", DONE: "x", CANCELLED: "-"}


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
    """One line of 待跟进事项: ``- [ ]`` open, ``- [x]`` done, ``- [-]`` cancelled."""

    line: int         # index into the body's lines
    state: str        # OPEN, DONE or CANCELLED
    text: str         # text after "[ ] "
    raw: str          # the full line without line ending
    direction: str = MINE
    title: str = ""   # ``text`` without the trailing 「（截止 …）」
    due: dt.date | None = None
    first_due: dt.date | None = None   # the date before it was postponed

    def __post_init__(self):
        if not self.title:
            title, due, first = parse_due(self.text)
            object.__setattr__(self, "title", title)
            object.__setattr__(self, "due", due)
            object.__setattr__(self, "first_due", first)

    @property
    def done(self) -> bool:
        return self.state == DONE

    @property
    def is_open(self) -> bool:
        return self.state == OPEN

    @property
    def cancelled(self) -> bool:
        return self.state == CANCELLED

    @property
    def postponed(self) -> bool:
        return self.first_due is not None


def _state_of(mark: str) -> str:
    return CANCELLED if mark == "-" else OPEN if mark == " " else DONE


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
# A follow-up is a task-list line in 待跟进事项: ``- [ ] text`` while open,
# ``- [x] text`` once done, ``- [-] text`` when it is off.  Who promised it
# depends on the subheading it sits under (### 我答应对方的 / ### 对方答应我的).
# An optional due date sits at the end of the text as 「（截止 YYYY-MM-DD）」,
# which still reads naturally in the notes; a postponed one keeps its first
# date as 「（截止 YYYY-MM-DD，原定 YYYY-MM-DD）」.  The functions that change a
# line take the line's index and its text as it was read, and refuse with
# LineMismatch when the line has changed since.

def parse_due(text: str) -> tuple[str, dt.date | None, dt.date | None]:
    """``("寄书给他", due, first_due)`` for 「寄书给他（截止 …，原定 …）」.

    A date that does not exist (2027-02-30) is not a due date; the text is
    then returned whole, so nothing the person wrote is hidden."""
    m = _DUE_RE.search(text)
    if m:
        try:
            due = dt.date.fromisoformat(m.group("a") or m.group("b"))
            first = dt.date.fromisoformat(m.group("first")) if m.group("first") else None
        except ValueError:
            return text, None, None
        title = text[:m.start()].rstrip()
        if title:
            return title, due, (first if first != due else None)
    return text, None, None


def split_due(text: str) -> tuple[str, dt.date | None]:
    """``("寄书给他", date)`` for 「寄书给他（截止 2027-03-20）」."""
    title, due, _first = parse_due(text)
    return title, due


def task_text(title: str, due: dt.date | None = None, first_due: dt.date | None = None) -> str:
    """The text after ``[ ] `` for a follow-up, its due date and, once
    postponed, the date it was first due."""
    title = _one_line(title)
    if not title:
        raise BodyError("a follow-up needs some text")
    if due is None:
        return title
    if first_due is not None and first_due != due:
        return f"{title}（截止 {due.isoformat()}，原定 {first_due.isoformat()}）"
    return f"{title}（截止 {due.isoformat()}）"


def _subsections(lines: list[str], sec: Section) -> list[tuple[Section, str | None]]:
    """The subheadings of 待跟进事项, each with the direction it names (or None)."""
    out = []
    for s in sections(lines):
        if sec.heading < s.heading < sec.end and s.level == sec.level + 1:
            out.append((s, _SUBSECTION_NAMES.get(s.title)))
    return out


def list_tasks(body: str) -> list[Task]:
    lines = split_lines(body)
    sec = find_section(lines, PROMISES)
    if sec is None:
        return []
    direction_at = {}
    for sub, direction in _subsections(lines, sec):
        for i in range(sub.heading, sub.end):
            direction_at[i] = direction or MINE
    out = []
    for i in range(sec.heading + 1, sec.end):
        s = strip_eol(lines[i])
        m = _TASK_RE.match(s)
        if m:
            text = m.group("rest")[1:].strip()
            out.append(Task(i, _state_of(m.group("mark")), text, s, direction_at.get(i, MINE)))
    return out


def _task_at(lines: list[str], line: int, expected_raw: str) -> re.Match:
    if not (0 <= line < len(lines)) or strip_eol(lines[line]) != expected_raw:
        raise LineMismatch("task line changed since it was read")
    m = _TASK_RE.match(expected_raw)
    if not m:
        raise LineMismatch("line is not a task")
    return m


def set_state(body: str, line: int, expected_raw: str, state: str) -> str:
    """Mark the follow-up at ``line`` open, done or cancelled; the line must
    still read ``expected_raw``.  A done one stays ``x`` or ``X`` as written."""
    if state not in _MARKS:
        raise BodyError("unknown state")
    lines = split_lines(body)
    m = _task_at(lines, line, expected_raw)
    if _state_of(m.group("mark")) == state:
        return body
    lines[line] = m.group("lead") + _MARKS[state] + m.group("rest") + line_ending(lines[line])
    return "".join(lines)


def set_task(body: str, line: int, expected_raw: str, done: bool) -> str:
    """Check or uncheck the task at ``line``; the line must still read ``expected_raw``."""
    return set_state(body, line, expected_raw, DONE if done else OPEN)


def edit_task(body: str, line: int, expected_raw: str, title: str,
              due: dt.date | None = None) -> str:
    """Give the task at ``line`` new text and due date; its bullet and tick stay.

    The date it was first due is kept while it still has a later due date,
    so correcting the wording does not lose that it was postponed."""
    lines = split_lines(body)
    m = _task_at(lines, line, expected_raw)
    _old_title, _old_due, first = parse_due(m.group("rest")[1:].strip())
    new = m.group("lead") + m.group("mark") + "] " + task_text(title, due, first)
    if new == expected_raw:
        return body
    lines[line] = new + line_ending(lines[line])
    return "".join(lines)


def postpone_task(body: str, line: int, expected_raw: str, due: dt.date) -> str:
    """Move the follow-up at ``line`` to ``due``, keeping the date it was
    first due as 「原定」.  Moving it back to that date drops the record."""
    lines = split_lines(body)
    m = _task_at(lines, line, expected_raw)
    title, old_due, first = parse_due(m.group("rest")[1:].strip())
    first = first or old_due
    new = m.group("lead") + m.group("mark") + "] " + task_text(title, due, first)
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


def _add_in(lines: list[str], heading: int, end: int, text: str, newline: str) -> None:
    """Add an open task to the part from ``heading`` up to ``end``.

    It goes after the last task there, keeping that task's bullet; with no
    task yet, after the part's last line of text (its heading when empty),
    keeping a blank line before whatever follows."""
    last_task = None
    last_text = heading
    for i in range(heading + 1, end):
        s = strip_eol(lines[i])
        if _TASK_RE.match(s):
            last_task = i
        if s.strip():
            last_text = i
    if last_task is not None:
        m = _TASK_RE.match(strip_eol(lines[last_task]))
        _insert(lines, last_task + 1, m.group("lead") + " ] " + text, newline)
        return
    at = last_text + 1
    if last_text == heading and at < end and strip_eol(lines[at]).strip() == "":
        at += 1          # keep a blank line that follows the heading
    elif last_text != heading:
        _insert(lines, at, "", newline)      # a blank line after the section's text
        at += 1
    _insert(lines, at, "- [ ] " + text, newline)
    after = at + 1
    if after < len(lines) and strip_eol(lines[after]).strip():
        lines.insert(after, newline)


def _add_subsection(lines: list[str], sec: Section, before: int, name: str,
                    text: str, newline: str) -> None:
    """Start ``### name`` with one task, before line ``before`` of ``sec``."""
    last_text = sec.heading
    for i in range(sec.heading + 1, before):
        if strip_eol(lines[i]).strip():
            last_text = i
    block = ["#" * (sec.level + 1) + " " + name, "- [ ] " + text]
    at = last_text + 1
    if at < len(lines) and strip_eol(lines[at]).strip() == "" and at < before:
        at += 1          # reuse a blank line that is already there
    else:
        block.insert(0, "")
    for k, content in enumerate(block):
        _insert(lines, at + k, content, newline)
    after = at + len(block)
    if after < len(lines) and strip_eol(lines[after]).strip():
        lines.insert(after, newline)


def add_task(body: str, title: str, due: dt.date | None = None, direction: str = MINE,
             newline: str = "\n") -> str:
    """Add an open follow-up to 待跟进事项, under the heading for ``direction``.

    It goes after the last one already under that heading.  The user's own
    promises may also be a plain list right under 待跟进事项, as before there
    were two directions; a new one then joins that list.  A missing heading
    is added (我答应对方的 before 对方答应我的), and a missing section at
    the end of the notes."""
    if direction not in SUBSECTIONS:
        raise BodyError("unknown direction")
    lines = split_lines(body)
    text = task_text(title, due)
    name = SUBSECTIONS[direction]
    sec = find_section(lines, PROMISES)
    if sec is None:
        _append_section(lines, PROMISES, [f"### {name}", "- [ ] " + text], newline)
        return "".join(lines)
    subs = _subsections(lines, sec)
    own = [s for s, d in subs if d == direction]
    if own:
        _add_in(lines, own[0].heading, own[0].end, text, newline)
        return "".join(lines)
    first_sub = subs[0][0].heading if subs else sec.end
    loose = any(_TASK_RE.match(strip_eol(lines[i])) for i in range(sec.heading + 1, first_sub))
    if direction == MINE and loose:
        _add_in(lines, sec.heading, first_sub, text, newline)
        return "".join(lines)
    before = sec.end
    if direction == MINE:
        theirs = [s for s, d in subs if d == THEIRS]
        before = theirs[0].heading if theirs else sec.end
    _add_subsection(lines, sec, before, name, text, newline)
    return "".join(lines)
