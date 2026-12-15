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
EXCHANGES = "人情往来"
PROMISES = "承诺与跟进"
LEGACY_TITLES = {
    "送礼记录": EXCHANGES,
    "礼尚往来": EXCHANGES,
    "答应过的事": PROMISES,
    "我能帮他的": "我能提供的帮助",
    "他可能帮得上的": "专长与资源",
    "关心的事": "近期关注",
    "一句话": "人物印象",
}

# 人情往来: a Markdown table, one row per exchange, kept in date order.
# The 类型 column holds one of these words; the first three are what I gave,
# the last three what I received.  金额 is a column only once some row has
# an amount, so a table without money stays without the column.
EXCHANGE_TYPES = ("送礼", "收礼", "请客", "受邀", "帮忙", "受助")
GIVEN_TYPES = ("送礼", "请客", "帮忙")
RECEIVED_TYPES = ("收礼", "受邀", "受助")
EXCHANGE_HEADER = ("日期", "类型", "内容", "场合", "备注")
AMOUNT_COLUMN = "金额"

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


# ---------------------------------------------------------- exchange table
#
# Columns are found by their header, so a table someone reordered by hand,
# or an older 送礼记录 table (日期 | 送了什么 | 场合 | 反应), still reads
# right: 送了什么 is the 内容, 反应 the 备注, and a row with no 类型 column
# is a gift given.  A row is changed by its line index and its text as it
# was read, like a promise, and LineMismatch means the notes moved on.

DATE, KIND, ITEM, OCCASION, AMOUNT, NOTE = "date", "kind", "item", "occasion", "amount", "note"
_FIELD_ORDER = (DATE, KIND, ITEM, OCCASION, AMOUNT, NOTE)
_COLUMN_FIELDS = {
    "日期": DATE, "类型": KIND, "内容": ITEM, "送了什么": ITEM, "礼物": ITEM,
    "场合": OCCASION, AMOUNT_COLUMN: AMOUNT, "备注": NOTE, "反应": NOTE,
}
_FIELD_COLUMNS = {DATE: "日期", KIND: "类型", ITEM: "内容", OCCASION: "场合",
                  AMOUNT: AMOUNT_COLUMN, NOTE: "备注"}
_SEPARATOR_RE = re.compile(r"^[ \t]*\|?[ \t]*:?-+:?[ \t]*(\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass(frozen=True)
class Exchange:
    line: int         # index into the body's lines
    raw: str          # the row without line ending
    date: str         # as written
    kind: str
    item: str
    occasion: str = ""
    note: str = ""
    amount: str = ""

    @property
    def day(self) -> dt.date | None:
        return _iso_day(self.date)

    @property
    def given(self) -> bool:
        return self.kind in GIVEN_TYPES

    @property
    def received(self) -> bool:
        return self.kind in RECEIVED_TYPES


@dataclass
class _Table:
    header: int                   # line index of the header row
    end: int                      # one past the last row
    fields: list[str | None]      # what each column holds (None: unknown)

    @property
    def rows(self) -> range:
        return range(self.header + 2, self.end)


def _iso_day(text: str) -> dt.date | None:
    text = text.strip()
    if not _ISO_DATE_RE.match(text):
        return None
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def _cell(text: str) -> str:
    return _one_line(text).replace("|", "\\|")


def _pipes(row: str) -> list[int]:
    """Positions of the pipes that separate cells (not ``\\|``)."""
    out, slashes = [], 0
    for i, c in enumerate(row):
        if c == "|" and slashes % 2 == 0:
            out.append(i)
        slashes = slashes + 1 if c == "\\" else 0
    return out


def _cell_spans(row: str) -> list[tuple[int, int]]:
    """Where each cell's text sits in ``row`` (outer pipes optional)."""
    bounds = _pipes(row)
    if not bounds:
        return [(0, len(row))]
    if row[:bounds[0]].strip():
        bounds = [-1] + bounds
    if row[bounds[-1] + 1:].strip():
        bounds = bounds + [len(row)]
    return [(a + 1, b) for a, b in zip(bounds, bounds[1:])]


def _cells(row: str) -> list[str]:
    return [row[a:b].strip().replace("\\|", "|") for a, b in _cell_spans(row)]


def _is_row(text: str) -> bool:
    return text.lstrip().startswith("|")


def _tables(lines: list[str], sec: Section) -> list[_Table]:
    out = []
    i = sec.heading + 1
    while i < sec.end:
        s = strip_eol(lines[i])
        if (_is_row(s) and i + 1 < sec.end and _SEPARATOR_RE.match(strip_eol(lines[i + 1]))
                and "|" in strip_eol(lines[i + 1])):
            fields = [_COLUMN_FIELDS.get(c) for c in _cells(s)]
            end = i + 2
            while end < sec.end and _is_row(strip_eol(lines[end])):
                end += 1
            out.append(_Table(i, end, fields))
            i = end
        else:
            i += 1
    return out


def _exchange_table(lines: list[str]) -> tuple[Section | None, _Table | None]:
    sec = find_section(lines, EXCHANGES)
    if sec is None:
        return None, None
    for t in _tables(lines, sec):
        if DATE in t.fields:
            return sec, t
    return sec, None


def _read_row(table: _Table, line: int, raw: str) -> Exchange | None:
    values = {f: "" for f in _FIELD_ORDER}
    for field, text in zip(table.fields, _cells(raw)):
        if field is not None and not values[field]:
            values[field] = text
    if not any(values.values()):
        return None                     # an empty row: | | | |
    if KIND not in table.fields:
        values[KIND] = "送礼"           # an older 送礼记录 table
    return Exchange(line, raw, values[DATE], values[KIND], values[ITEM],
                    values[OCCASION], values[NOTE], values[AMOUNT])


def list_exchanges(body: str) -> list[Exchange]:
    """The rows of the 人情往来 table, in the order they are written."""
    lines = split_lines(body)
    _sec, table = _exchange_table(lines)
    if table is None:
        return []
    out = []
    for i in table.rows:
        e = _read_row(table, i, strip_eol(lines[i]))
        if e is not None:
            out.append(e)
    return out


def _check_values(date: str, kind: str, item: str) -> None:
    if _iso_day(date) is None:
        raise BodyError("an exchange needs a YYYY-MM-DD date")
    if not _one_line(kind):
        raise BodyError("an exchange needs a type")
    if not _one_line(item):
        raise BodyError("an exchange needs some text")


def _insert_cell(row: str, at: int, text: str, separator: bool = False) -> str:
    """``row`` with a new cell before cell ``at`` (or at the end)."""
    spans = _cell_spans(row)
    if at < len(spans):
        pos = spans[at][0]
        return row[:pos] + ("---|" if separator else f" {text} |") + row[pos:]
    body, tail = row.rstrip(), row[len(row.rstrip()):]
    pipes = _pipes(body)
    if pipes and pipes[-1] == len(body) - 1:
        return body + ("---|" if separator else f" {text} |") + tail
    return body + (" | ---" if separator else f" | {text}") + tail


def _ensure_columns(lines: list[str], table: _Table, needed: set[str]) -> None:
    """Add a column for each field in ``needed`` the table lacks, where it
    belongs in 日期 | 类型 | 内容 | 场合 | 金额 | 备注.  Rows keep their text."""
    for field in _FIELD_ORDER:
        if field not in needed or field in table.fields:
            continue
        rank = _FIELD_ORDER.index(field)
        at = 0
        for k, f in enumerate(table.fields):
            if f is not None and _FIELD_ORDER.index(f) < rank:
                at = k + 1
        for i in range(table.header, table.end):
            raw = lines[i]
            s = strip_eol(raw)
            if i == table.header:
                new = _insert_cell(s, at, _FIELD_COLUMNS[field])
            elif i == table.header + 1:
                new = _insert_cell(s, at, "", separator=True)
            elif at < len(_cell_spans(s)):
                # Rows of an older 送礼记录 table were all gifts given.
                fill = "送礼" if field == KIND and any(_cells(s)) else ""
                new = _insert_cell(s, at, fill)
            else:
                continue                # a short row: the missing cell is empty
            lines[i] = new + line_ending(raw)
        table.fields.insert(at, field)


def _row_text(table: _Table, values: dict[str, str], keep: list[str] | None = None) -> str:
    cells = []
    for k, field in enumerate(table.fields):
        if field is None:
            cells.append(keep[k] if keep is not None and k < len(keep) else "")
        else:
            cells.append(values.get(field, ""))
    return "| " + " | ".join(_cell(c) for c in cells) + " |"


def _sorted_position(lines: list[str], table: _Table, day: dt.date, skip: int | None = None) -> int:
    """Where a row dated ``day`` goes: after the last row on or before it."""
    after = None
    first_later = None
    for i in table.rows:
        if i == skip:
            continue
        e = _read_row(table, i, strip_eol(lines[i]))
        d = e.day if e is not None else None
        if d is None:
            continue
        if d <= day:
            after = i + 1
        elif first_later is None:
            first_later = i
    if after is not None:
        return after
    if first_later is not None:
        return first_later
    return table.end


def exchange_values(date: str, kind: str, item: str, occasion: str = "", note: str = "",
                    amount: str = "") -> dict[str, str]:
    return {DATE: date, KIND: kind, ITEM: item, OCCASION: occasion, NOTE: note, AMOUNT: amount}


def _new_table(values: dict[str, str]) -> tuple[_Table, list[str]]:
    columns = list(EXCHANGE_HEADER)
    if _one_line(values.get(AMOUNT, "")):
        columns.insert(columns.index("备注"), AMOUNT_COLUMN)
    table = _Table(0, 2, [_COLUMN_FIELDS[c] for c in columns])
    header = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    return table, header + [_row_text(table, values)]


def add_exchange(body: str, date: str, kind: str, item: str, occasion: str = "",
                 note: str = "", amount: str = "", newline: str = "\n") -> str:
    """Add a row to the 人情往来 table, in date order.

    With no table, one is made under the heading (after any text there);
    with no section, the section is added at the end of the notes."""
    _check_values(date, kind, item)
    values = exchange_values(date, kind, item, occasion, note, amount)
    lines = split_lines(body)
    sec, table = _exchange_table(lines)
    if sec is None:
        _table, content = _new_table(values)
        _append_section(lines, EXCHANGES, content, newline)
        return "".join(lines)
    if table is None:
        _table, content = _new_table(values)
        last_text = sec.heading
        for i in range(sec.heading + 1, sec.end):
            if strip_eol(lines[i]).strip():
                last_text = i
        at = last_text + 1
        if last_text == sec.heading:
            if at < len(lines) and at < sec.end and strip_eol(lines[at]).strip() == "":
                at += 1         # keep a blank line that follows the heading
        else:
            _insert(lines, at, "", newline)       # a blank line after the text
            at += 1
        for k, c in enumerate(content):
            _insert(lines, at + k, c, newline)
        after = at + len(content)
        if after < len(lines) and strip_eol(lines[after]).strip():
            lines.insert(after, newline)
        return "".join(lines)
    _ensure_columns(lines, table, {f for f, v in values.items() if _one_line(v)})
    at = _sorted_position(lines, table, _iso_day(date))
    _insert(lines, at, _row_text(table, values), newline)
    return "".join(lines)


def _row_at(lines: list[str], line: int, expected_raw: str) -> _Table:
    if not (0 <= line < len(lines)) or strip_eol(lines[line]) != expected_raw:
        raise LineMismatch("exchange row changed since it was read")
    _sec, table = _exchange_table(lines)
    if table is None or line not in table.rows:
        raise LineMismatch("line is not an exchange row")
    return table


def edit_exchange(body: str, line: int, expected_raw: str, date: str, kind: str, item: str,
                  occasion: str = "", note: str = "", amount: str = "", newline: str = "\n") -> str:
    """Rewrite the row at ``line``.  Columns the form does not know keep their
    text.  A new date moves the row to its place in date order."""
    _check_values(date, kind, item)
    lines = split_lines(body)
    table = _row_at(lines, line, expected_raw)
    values = exchange_values(date, kind, item, occasion, note, amount)
    old = _read_row(table, line, expected_raw)
    _ensure_columns(lines, table, {f for f, v in values.items() if _one_line(v)})
    new = _row_text(table, values, keep=_cells(strip_eol(lines[line])))
    if old is not None and old.date.strip() == date.strip():
        if new == expected_raw:
            return body
        lines[line] = new + line_ending(lines[line])
        return "".join(lines)
    moved = delete_exchange("".join(lines), line, strip_eol(lines[line]))
    lines = split_lines(moved)
    _sec, table = _exchange_table(lines)
    _insert(lines, _sorted_position(lines, table, _iso_day(date)), new, newline)
    return "".join(lines)


def delete_exchange(body: str, line: int, expected_raw: str) -> str:
    """Remove the row at ``line`` and nothing else."""
    lines = split_lines(body)
    _row_at(lines, line, expected_raw)
    if line == len(lines) - 1 and line > 0 and line_ending(lines[line]) == "":
        lines[line - 1] = strip_eol(lines[line - 1])
    del lines[line]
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
