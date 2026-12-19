"""Launch the isolated GNOME design preview with disposable sample notes."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def main() -> int:
    if len(sys.argv) != 1:
        print("The Forest GNOME preview does not accept a library path.", file=sys.stderr)
        return 2

    from ..harden import disable_core_dumps
    disable_core_dumps()

    try:
        from .window import ForestWindow
        from gi.repository import Adw, Gio
    except (ImportError, ValueError):
        print("Forest GNOME preview requires PyGObject, GTK 4 and libadwaita 1.5+.",
              file=sys.stderr)
        return 1

    from ..vault import Library
    from .library_adapter import LibraryAdapter

    with TemporaryDirectory(prefix="forest-gnome-demo-") as directory:
        root = Path(directory)
        (root / "people").mkdir()
        library = Library(root)
        data = Path(__file__).with_name("preview_contacts.json").read_text(encoding="utf-8")
        for key, name, role, note in json.loads(data):
            person = library.create_person(key, name, [("role", role)])
            person.set_body(note + "\n")
            library.save(person)

        session = LibraryAdapter()
        session.open(root)
        app = Adw.Application(
            application_id="io.github.jasonl111.Forest.Preview",
            flags=Gio.ApplicationFlags.NON_UNIQUE,
        )

        def activate(application):
            window = application.get_active_window() or ForestWindow(application, session)
            window.present()

        app.connect("activate", activate)
        try:
            return app.run([sys.argv[0]])
        finally:
            session.close()


if __name__ == "__main__":
    raise SystemExit(main())
