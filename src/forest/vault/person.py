"""A person file: a parsed Document plus convenient typed accessors."""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import body as bodyops
from .frontmatter import Document

DATE_FIELDS = ("met", "last_contact", "next_contact")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class BadDate(ValueError):
    def __init__(self, key: str):
        super().__init__(f"field {key!r} is not a YYYY-MM-DD date")
        self.key = key


def parse_date(text: str) -> dt.date | None:
    """``""`` → None; ``YYYY-MM-DD`` → date; anything else raises ValueError."""
    text = text.strip()
    if not text:
        return None
    if not _DATE_RE.match(text):
        raise ValueError("not YYYY-MM-DD")
    return dt.date.fromisoformat(text)


def _as_list(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, list):
        return [s for s in v if s.strip()]
    return [v] if v.strip() else []


@dataclass
class Person:
    path: Path
    doc: Document
    disk_hash: str = ""          # sha256 of the bytes last read or written
    read_only_reason: str | None = None
    dirty: bool = field(default=False)

    # ------------------------------------------------------------ identity
    @property
    def stem(self) -> str:
        return self.path.stem

    @property
    def name(self) -> str:
        n = self.doc.get("name", "")
        return n.strip() if isinstance(n, str) and n.strip() else self.stem

    @property
    def aliases(self) -> list[str]:
        return _as_list(self.doc.get("aliases"))

    @property
    def tags(self) -> list[str]:
        return _as_list(self.doc.get("tags"))

    def field(self, key: str) -> str:
        v = self.doc.get(key, "")
        return v if isinstance(v, str) else ", ".join(v)

    def date(self, key: str) -> dt.date | None:
        """Parsed date field; None when empty or absent; BadDate when malformed."""
        v = self.doc.get(key, "")
        if not isinstance(v, str):
            raise BadDate(key)
        try:
            return parse_date(v)
        except ValueError:
            raise BadDate(key) from None

    @property
    def body(self) -> str:
        return self.doc.body

    def text(self) -> str:
        return self.doc.render()

    # ------------------------------------------------------------- editing
    def set(self, key: str, value) -> bool:
        changed = self.doc.set(key, value)
        self.dirty = self.dirty or changed
        return changed

    def set_body(self, new_body: str) -> bool:
        if new_body == self.doc.body:
            return False
        self.doc.set_body(new_body)
        self.dirty = True
        return True

    def record_contact(self, day: dt.date, occasion: str = "", content: str = "") -> None:
        """Insert a line at the top of 往来记录 and set last_contact to ``day``."""
        iso = day.isoformat()
        self.set_body(bodyops.add_contact(self.doc.body, iso, occasion, content, self.doc.newline))
        self.set("last_contact", iso)

    def clear_due_next_contact(self, day: dt.date) -> bool | None:
        """After a contact on ``day``: empty next_contact and next_reason when
        next_contact is on or before ``day``.  A later date is left alone.
        Returns True if cleared, False if nothing to do, None if the fields
        are written in a form the line editor won't touch (or the date is
        malformed)."""
        try:
            nxt = self.date("next_contact")
        except BadDate:
            return None
        if nxt is None or nxt > day:
            return False
        keys = [k for k in ("next_contact", "next_reason") if self.doc.has(k) and self.field(k)]
        if any(not self.doc.is_editable(k) for k in keys):
            return None
        for k in keys:
            self.set(k, "")
        return True

    def record_gift(self, day: dt.date, item: str, occasion: str = "", reaction: str = "") -> None:
        self.set_body(bodyops.add_gift(self.doc.body, day.isoformat(), item, occasion,
                                       reaction, self.doc.newline))

    def tasks(self) -> list[bodyops.Task]:
        return bodyops.list_tasks(self.doc.body)

    def set_task(self, task: bodyops.Task, done: bool) -> None:
        self.set_body(bodyops.set_task(self.doc.body, task.line, task.raw, done))
