"""GNOME Capture filing, using existing evidence validation and batch writes."""
from dataclasses import dataclass

from ..capture import Rejected, parse
from ..vault import batch
from .capture_suggestions import mentions


@dataclass(frozen=True)
class Proposal:
    person: object
    change: object

    @property
    def name(self):
        return self.person.name


class Filing:
    def __init__(self, active, clock):
        self.active = active
        self.clock = clock
        self.library = None
        self.rows = ()

    def snapshots(self):
        return self.active().scan().people

    def prepare(self, draft, suggestions, revisions=None):
        """Propose changes to existing contacts only, keyed by stable stem."""
        self.clear()
        library = self.active()
        people = {person.stem: person for person in library.scan().people}
        proposals = []
        for stem, raw in suggestions:
            person = people.get(stem)
            if (person is None or person.read_only_reason or
                    (revisions is not None and revisions.get(stem) != person.disk_hash)):
                continue
            try:
                change = parse(raw, draft, self.clock(), person)
            except Rejected:
                continue
            # Destructive field removal needs its own confirmation; it is
            # not part of the first filing pass.
            if change.op == "remove":
                continue
            # A valid quotation about a different contact is not evidence
            # for this one. Completion also needs the task title in the quote.
            if not any(mentions(change.source, person)):
                continue
            if change.op == "complete" and change.value not in change.source:
                continue
            proposals.append(Proposal(person, change))
        self.library, self.rows = library, tuple(proposals)
        return self.rows

    def commit(self, chosen):
        if self.library is None or self.active() is not self.library:
            raise ValueError("stale capture review")
        allowed = {id(row) for row in self.rows}
        groups = {}
        for row in chosen:
            if id(row) not in allowed:
                raise ValueError("unreviewed capture item")
            allowed.remove(id(row))
            groups.setdefault(row.person.stem, (row.person, "", []))[2].append(row.change)
        batch.save(self.library, list(groups.values()))
        self.clear()

    def clear(self):
        self.library = None
        self.rows = ()
