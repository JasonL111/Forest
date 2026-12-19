"""Evidence-only Capture inference through G11's cancellable local API."""
import json

from ..capture import OPS
from ..i18n import tr_noop
from ..llm.capture import RULES


PROMPT = RULES + """
Return {"suggestions":[{"contact":"listed id","change":{"op":"location",
"value":"literal input text","source":"exact source sentence"}}]}.
Only report statements explicitly about a listed contact. Omit ambiguity.
Copy the exact whole sentence as source and an exact single-line span as value.
Preserve negations, hearsay and uncertainty. Do not turn plans or speculation
into promises. For dated changes include an exact date phrase from the source.
Use complete only for an explicitly fulfilled task named verbatim. No removal.
Allowed operations: """ + ", ".join(op for op in OPS if op != "remove") + """
Optional keys: uncertain (a JSON boolean), date, occasion, kind, note, amount,
repeat, field, where applicable. Never invent facts. Return an empty list if
no changes are supported. Use only the supplied id; never create contacts.
"""


def mentioned_contacts(draft, people):
    """Only send matched names from the draft; never profile notes."""
    text = draft.casefold()
    for person in people:
        if not person.read_only_reason:
            mentions = tuple(dict.fromkeys(n for n in [person.name, *person.aliases]
                                           if n.strip() and n.strip().casefold() in text))
            if mentions:
                yield person.stem, person.disk_hash, mentions


def suggest(turn, draft, matches, stop):
    lookup = {f"contact{i}": stem for i, (stem, _, _) in enumerate(matches)}
    catalogue = [{"id": key, "mentions": names}
                 for key, (_, _, names) in zip(lookup, matches, strict=True)]
    prompt = [{"role": "system", "content": PROMPT},
              {"role": "user", "content": json.dumps({"draft": draft, "contacts": catalogue},
                                                    ensure_ascii=False)}]
    pieces, size = [], 0
    try:
        for piece in turn(prompt, should_stop=stop, max_tokens=1600, temperature=0.1,
                          json_object=True, no_thinking=True):
            if stop():
                return (), None
            size += len(piece)
            if size > 32_768:
                raise ValueError
            pieces.append(piece)
        if stop():
            return (), None
        if not pieces:
            return (), turn.error
        raw = json.loads("".join(pieces))
        rows = raw.get("suggestions") if isinstance(raw, dict) else None
        if not isinstance(rows, list) or len(rows) > 100:
            raise ValueError
        return tuple((lookup[row["contact"]], row["change"]) for row in rows
                     if isinstance(row, dict) and isinstance(row.get("contact"), str)
                     and row["contact"] in lookup and isinstance(row.get("change"), dict)), None
    except Exception:
        return (), turn.error if not pieces else tr_noop("模型返回的内容无法核对，请重试或简化原文。")
