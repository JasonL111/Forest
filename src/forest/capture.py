"""Typed, evidence-backed Capture changes. No GUI or inference lifecycle."""

import re
from dataclasses import dataclass
from datetime import date, timedelta

from . import important_dates as dates
from .gui.labels import FIELD_LABELS, key_for_name
from .vault import body
from .vault.person import VALIDATORS

FIELDS = "name aliases tags email phone role org field met met_via introduced_by hometown birthday location language next_contact next_reason".split()
SECTIONS = dict(
    impression="人物印象",
    interests="近期关注",
    help="我能提供的帮助",
    expertise="专长与资源",
    introduction="引荐",
)
OPS = [
    *FIELDS,
    *SECTIONS,
    "interaction",
    "exchange",
    "mine",
    "theirs",
    "complete",
    "important",
    "custom",
    "remove",
]
REVIEW = re.compile(
    r"可能|听说|听.+说|据说|不确定|有机会|也许|或许|maybe|might|possibly|apparently|heard|rumou?r",
    re.I,
)
NEGATIVE = re.compile(
    r"没(?:有)?答应|未答应|不承诺|did(?:n't| not) promise|never promised", re.I
)


def resolve(text, today):
    if not text:
        return None
    if day := dates.full_date(text):
        return day
    text = text.lower()
    days = {
        "今天": 0,
        "昨天": -1,
        "前天": -2,
        "明天": 1,
        "后天": 2,
        "today": 0,
        "yesterday": -1,
        "tomorrow": 1,
        "in two weeks": 14,
        "两周后": 14,
    }
    if text in days:
        return today + timedelta(days=days[text])
    for i, en in enumerate(
        "monday tuesday wednesday thursday friday saturday sunday".split()
    ):
        zh = "一二三四五六日"[i]
        for offset, prefix in enumerate(("上周", "这周", "下周"), -1):
            if text in (
                prefix + zh,
                ("last ", "this ", "next ")[offset + 1] + en,
                "周" + zh if offset == 0 else "",
            ):
                return today + timedelta(days=i - today.weekday() + offset * 7)
    raise ValueError


def plain(s):
    if not isinstance(s, str) or not s.strip() or len(s) > 2000 or not s.isprintable():
        raise ValueError
    return s.strip()


@dataclass(frozen=True)
class Change:
    op: str
    value: str
    source: str
    uncertain: bool
    day: date | None = None
    defaulted: bool = False
    field: str = ""
    kind: str = ""
    occasion: str = ""
    note: str = ""
    amount: str = ""
    repeat: str = ""

    @property
    def key(self):
        return self.field or (self.op if self.op in FIELDS else "")

    def old(self, p):
        return p.field(self.key) if p and self.key else ""

    def validate(self, p):
        plain(self.value)
        for value in (self.amount, self.note, self.occasion):
            if value:
                plain(value)
        if self.field and self.op not in ("remove", "custom"):
            raise ValueError
        if (
            self.op not in OPS
            or self.op in VALIDATORS
            and not VALIDATORS[self.op](self.value)
        ):
            raise ValueError
        if self.op in ("met", "next_contact", "birthday") and not dates.full_date(
            self.value
        ):
            raise ValueError
        if self.op == "custom" and (
            not self.field
            or self.field
            in {*FIELD_LABELS, "age", dates.KEY, "dates_done", "dates_skipped"}
            or key_for_name(self.field) != self.field
            or p
            and p.doc.has(self.field)
        ):
            raise ValueError
        if self.op == "remove" and (
            self.field not in FIELDS[1:] or not self.old(p) or self.old(p) != self.value
        ):
            raise ValueError
        if self.op == "exchange" and self.kind not in body.EXCHANGE_TYPES:
            raise ValueError
        if self.op == "important" and self.repeat not in dates.REPEATS:
            raise ValueError
        if self.op in ("important", "interaction", "exchange") and not self.day:
            raise ValueError
        if self.op == "complete":
            self.task(p)
        if self.key and p and p.doc.has(self.key) and not p.doc.is_editable(self.key):
            raise ValueError

    def task(self, p):
        matches = (
            [t for t in p.tasks() if t.title == self.value and t.state == body.OPEN]
            if p
            else []
        )
        if len(matches) != 1:
            raise ValueError
        return matches[0]

    def apply(self, p):
        self.validate(p)
        if self.op == "remove":
            p.doc.remove(self.key)
        elif self.key:
            if self.key in ("aliases", "tags", "email", "phone"):
                existing = dates.records(p.doc.get(self.key))
                p.set(self.key, [*existing, self.value])
            else:
                p.set(self.key, self.value)
        elif self.op in SECTIONS:
            p.set_body(
                body.append_observation(
                    p.body, SECTIONS[self.op], self.value, p.doc.newline
                )
            )
        elif self.op == "interaction":
            last = p.date("last_contact")
            p.record_contact(self.day, self.occasion, self.value)
            if last and last > self.day:
                p.set("last_contact", last.isoformat())
        elif self.op == "exchange":
            p.record_exchange(
                self.day, self.kind, self.value, self.occasion, self.note, self.amount
            )
        elif self.op == "important":
            entry = dates.ImportantDate(self.value, self.day, self.repeat, 0)
            p.set(dates.KEY, dates.records(p.doc.get(dates.KEY)) + [entry.encode()])
        elif self.op == "complete":
            p.set_task(self.task(p), True)
        else:
            p.add_task(self.value, self.day, self.op)


def parse(raw, text, today, p):
    op = raw["op"]
    source = raw["source"]
    uncertain = raw["uncertain"]
    if (
        op not in OPS
        or type(uncertain) != bool
        or not isinstance(source, str)
        or not source.strip()
        or source not in text
    ):
        raise ValueError
    extra = {
        "exchange": ["kind", "occasion", "note", "amount"],
        "interaction": ["occasion"],
        "important": ["repeat"],
        "custom": ["field"],
        "remove": ["field"],
    }.get(op, [])
    dated = op in ("interaction", "exchange", "important", "mine", "theirs")
    if raw.keys() - {
        "op",
        "source",
        "value",
        "uncertain",
        *extra,
        *(["date"] if dated else []),
    }:
        raise ValueError
    args = {k: plain(raw[k]) for k in extra if k in raw and raw[k] != ""}
    value = plain(raw["value"])
    when = raw.get("date", "")
    if when not in source or any(
        v not in source for k, v in args.items() if k in ("amount", "occasion", "note")
    ):
        raise ValueError
    if op not in ("complete", "remove") and value not in source:
        raise ValueError
    if op in ("mine", "theirs") and NEGATIVE.search(source):
        raise ValueError
    uncertain |= bool(REVIEW.search(source))
    if uncertain and op in (*FIELDS, "custom", "remove", "mine", "theirs", "complete"):
        raise ValueError
    if op == "remove" and not re.search(
        r"不用|不再|作废|删除|移除|obsolete|no longer|remove|delete|stopped using",
        source,
        re.I,
    ):
        raise ValueError
    if op == "custom":
        args["field"] = key_for_name(args["field"]) or ""
    if op in ("met", "next_contact", "birthday"):
        value = resolve(value, today).isoformat()
    if op in (
        "interaction",
        "exchange",
        "important",
        "birthday",
        "next_contact",
        "met",
        "mine",
        "theirs",
    ) and re.search(r"农历|阴历|lunar", source, re.I):
        raise ValueError
    if uncertain and op in SECTIONS:
        value = plain(source)
    default = op in ("interaction", "exchange") and not when
    if default and re.search(
        r"下个月|明年|明天|上周|昨天|前天|yesterday|tomorrow|last week|next month|next year|[0-9]{4}[-年/]",
        source,
        re.I,
    ):
        raise ValueError
    change = Change(
        op,
        value,
        source,
        uncertain,
        today if default else resolve(when, today),
        default,
        **args,
    )
    change.validate(p)
    return change
