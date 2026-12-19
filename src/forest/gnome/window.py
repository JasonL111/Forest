"""Opt-in, native GNOME view for the first Forest contact slice."""
from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, Gtk


class Contact(Protocol):
    key: str
    name: str
    subtitle: str


class Session(Protocol):
    def contacts(self) -> Iterable[Contact]: ...
    def load(self, key: str) -> str: ...
    def save(self, key: str, text: str) -> None: ...
    def lock(self) -> None: ...


class ForestWindow(Adw.ApplicationWindow):
    """The window owns widgets and transient editing state, never file paths."""

    def __init__(self, app: Adw.Application, session: Session) -> None:
        super().__init__(application=app, title="Forest", default_width=960, default_height=680)
        self.session = session
        self.key: str | None = None
        self.locked = False
        self.read_failed = False
        self.saved = ""
        self.rows: list[Gtk.ListBoxRow] = []
        self.pending: dict[str, str] = {}

        self.overlay = Adw.ToastOverlay()
        self.set_content(self.overlay)
        self.split = Adw.NavigationSplitView(min_sidebar_width=240, max_sidebar_width=320)
        self.overlay.set_child(self.split)
        breakpoint = Adw.Breakpoint.new(Adw.BreakpointCondition.parse("max-width: 760sp"))
        breakpoint.add_setter(self.split, "collapsed", True)
        self.add_breakpoint(breakpoint)

        list_view = Adw.ToolbarView()
        list_header = Adw.HeaderBar(title_widget=Adw.WindowTitle(title="Contacts"))
        menu = Gio.Menu()
        menu.append("Lock Library", "win.lock")
        list_header.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu,
                                            tooltip_text="Main Menu"))
        list_view.add_top_bar(list_header)
        self.sidebar = Adw.NavigationPage.new(list_view, "Contacts")
        self.split.set_sidebar(self.sidebar)

        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        list_view.set_content(side)
        self.search = Gtk.SearchEntry(placeholder_text="Search contacts", margin_start=12,
                                      margin_end=12, margin_top=8, margin_bottom=4)
        self.search.update_property([Gtk.AccessibleProperty.LABEL], ["Search contacts"])
        self.search.connect("search-changed", lambda *_: self._filter())
        self.search.connect("stop-search", lambda *_: self.search.set_text(""))
        side.append(self.search)
        scrolling = Gtk.ScrolledWindow(vexpand=True)
        side.append(scrolling)
        self.list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.list.add_css_class("navigation-sidebar")
        self.list.connect("row-activated", self._activate)
        scrolling.set_child(self.list)

        detail = Adw.ToolbarView()
        detail_header = Adw.HeaderBar()
        self.heading = Adw.WindowTitle(title="Forest")
        detail_header.set_title_widget(self.heading)
        self.save_button = Gtk.Button(label="Save", action_name="win.save")
        self.save_button.add_css_class("suggested-action")
        self.save_button.set_visible(False)
        detail_header.pack_end(self.save_button)
        detail.add_top_bar(detail_header)
        self.detail = Adw.NavigationPage.new(detail, "Contact")
        self.split.set_content(self.detail)

        self.stack = Gtk.Stack()
        detail.set_content(self.stack)
        self.status = Adw.StatusPage(icon_name="system-users-symbolic", title="Select a Contact",
                                     description="Choose a contact to read or edit their notes.")
        self.stack.add_named(self.status, "status")
        scroll = Gtk.ScrolledWindow(vexpand=True)
        self.stack.add_named(scroll, "note")
        clamp = Adw.Clamp(maximum_size=720, tightening_threshold=540)
        scroll.set_child(clamp)
        note = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                         margin_start=24, margin_end=24, margin_top=24, margin_bottom=24)
        clamp.set_child(note)
        identity = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16,
                           margin_bottom=16)
        self.identity_avatar = Adw.Avatar(size=64, show_initials=True, valign=Gtk.Align.CENTER)
        identity.append(self.identity_avatar)
        identity_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4,
                                valign=Gtk.Align.CENTER, hexpand=True)
        self.identity_name = Gtk.Label(xalign=0, wrap=True, selectable=True)
        self.identity_name.add_css_class("title-1")
        self.identity_subtitle = Gtk.Label(xalign=0, wrap=True, selectable=True)
        self.identity_subtitle.add_css_class("dim-label")
        identity_text.append(self.identity_name)
        identity_text.append(self.identity_subtitle)
        identity.append(identity_text)
        note.append(identity)
        note.append(Gtk.Separator(margin_bottom=8))
        label = Gtk.Label(label="Notes", xalign=0)
        label.add_css_class("title-2")
        note.append(label)
        self.editor = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, top_margin=12,
                                   bottom_margin=12, left_margin=12, right_margin=12,
                                   vexpand=True, height_request=250)
        self.editor.update_property([Gtk.AccessibleProperty.LABEL], ["Notes"])
        self.editor.add_css_class("card")
        self._reset_editor("")
        note.append(self.editor)

        self.save_action = self._action(app, "save", ["<Primary>s"], self._save)
        self._action(app, "lock", ["<Primary>l"], self._ask_lock)
        self._action(app, "search", ["<Primary>f"], self._focus_search)
        self._set_save_available(False)
        try:
            for c in session.contacts():
                row = Adw.ActionRow(title=c.name, subtitle=c.subtitle, activatable=True,
                                    use_markup=False)
                row.add_prefix(Adw.Avatar(size=32, text=c.name, show_initials=True,
                                          valign=Gtk.Align.CENTER))
                row.contact = c
                self.rows.append(row)
                self.list.append(row)
        except Exception:
            self.read_failed = True
            self._toast("Could not read contacts.")
        self._filter()
        self.connect("close-request", self._close)

    def _action(self, app, name, shortcuts, callback):
        action = Gio.SimpleAction.new(name, None)
        action.connect("activate", lambda *_: callback())
        self.add_action(action)
        app.set_accels_for_action(f"win.{name}", shortcuts)
        return action

    def _toast(self, title: str) -> None:
        self.overlay.add_toast(Adw.Toast.new(title))

    def _focus_search(self) -> None:
        if not self.locked:
            self.split.set_show_content(False)
            self.search.grab_focus()

    def _filter(self) -> None:
        query = self.search.get_text().strip().casefold()
        count = 0
        for row in self.rows:
            c = row.contact
            visible = not self.locked and query in f"{c.name} {c.subtitle}".casefold()
            row.set_visible(visible)
            count += visible
        if self.read_failed and not self.rows:
            self.status.set_title("Could Not Read Contacts")
            self.status.set_description("Close and reopen the library to try again.")
        elif self.key is None and not self.locked:
            self.status.set_title("Select a Contact" if count else
                                  ("No Matching Contacts" if query else "No Contacts"))
            self.status.set_description("Choose a contact to read or edit their notes." if count else
                                        ("Try a different search." if query else
                                         "There are no contacts in this library."))

    def _reset_editor(self, text: str) -> None:
        # Replacing the buffer detaches its undo/redo history and selection from
        # the view. Clearing text in place could let Ctrl+Z reveal older notes.
        old_buffer = self.editor.get_buffer()
        handler = getattr(self, "_editor_changed_id", None)
        if handler is not None:
            old_buffer.disconnect(handler)
        old_buffer.set_enable_undo(False)
        old_buffer.set_text("")
        buffer = Gtk.TextBuffer()
        buffer.set_text(text)
        buffer.set_enable_undo(True)
        self.editor.set_buffer(buffer)
        self._editor_changed_id = buffer.connect("changed", self._changed)

    def _text(self) -> str:
        buffer = self.editor.get_buffer()
        return buffer.get_text(*buffer.get_bounds(), True)

    def _changed(self, *_args) -> None:
        if self.key is None:
            return
        text = self._text()
        if text == self.saved:
            self.pending.pop(self.key, None)
        else:
            self.pending[self.key] = text
        self._set_save_available(self.key in self.pending)

    def _activate(self, _list, row) -> None:
        if self.locked:
            return
        c = row.contact
        if c.key == self.key:
            self.split.set_show_content(True)
            return
        if self.key in self.pending:
            self._confirm("Discard unsaved changes?", "Save the current notes before switching to another contact.",
                          "Discard Changes", lambda: self._discard_and_activate(row))
            previous = next((r for r in self.rows if r.contact.key == self.key), None)
            self.list.select_row(previous)
            return
        try:
            text = self.session.load(c.key)
        except Exception:
            self._toast("Could not open this contact.")
            previous = next((r for r in self.rows if r.contact.key == self.key), None)
            self.list.select_row(previous)
            return
        self.list.select_row(row)
        self.key = c.key
        self.saved = text
        self._reset_editor(self.pending.get(c.key, text))
        self._changed()
        self.heading.set_title("Contact")
        self.detail.set_title("Contact")
        self.identity_name.set_text(c.name)
        self.identity_avatar.set_text(c.name)
        self.identity_subtitle.set_text(c.subtitle)
        self.identity_subtitle.set_visible(bool(c.subtitle))
        self.stack.set_visible_child_name("note")
        self.split.set_show_content(True)

    def _discard_and_activate(self, row) -> None:
        self.pending.pop(self.key, None)
        self._reset_editor(self.saved)
        self._set_save_available(False)
        self._activate(self.list, row)

    def _set_save_available(self, available: bool) -> None:
        self.save_action.set_enabled(available)
        self.save_button.set_visible(available)

    def _save(self) -> None:
        if self.locked or self.key is None or self.key not in self.pending:
            return
        text = self.pending[self.key]
        try:
            self.session.save(self.key, text)
        except Exception:
            self._toast("Could not save notes. Your changes are still here.")
            return
        self.saved = text
        self._changed()
        self._toast("Notes saved")

    def _ask_lock(self) -> None:
        if self.pending:
            self._confirm("Lock the library?", "Unsaved changes will be discarded.",
                          "Lock Library", self._lock)
        else:
            self._lock()

    def _lock(self) -> None:
        if self.locked:
            return
        try:
            self.session.lock()
        except Exception:
            self._toast("Could not lock the library.")
            return
        self.locked = True
        self.read_failed = False
        self.key = None
        self.saved = ""
        self.pending.clear()
        self._reset_editor("")
        for row in self.rows:
            self.list.remove(row)
        self.rows.clear()
        self.search.set_text("")
        self.search.set_sensitive(False)
        self._set_save_available(False)
        self.identity_name.set_text("")
        self.identity_avatar.set_text("")
        self.identity_subtitle.set_text("")
        self.identity_subtitle.set_visible(False)
        self.heading.set_title("Forest")
        self.detail.set_title("Forest")
        self.status.set_icon_name("system-lock-screen-symbolic")
        self.status.set_title("Library Locked")
        self.status.set_description("Close this window to leave the library.")
        self.stack.set_visible_child_name("status")
        self.split.set_show_content(True)

    def _close(self, *_args) -> bool:
        if not self.pending:
            return False
        self._confirm("Close without saving?", "Unsaved changes will be discarded.",
                      "Discard Changes", self.destroy)
        return True

    def _confirm(self, heading, body, confirm, callback) -> None:
        dialog = Adw.AlertDialog(heading=heading, body=body)
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("confirm", confirm)
        dialog.set_response_appearance("confirm", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")
        dialog.connect("response", lambda _, response: callback() if response == "confirm" else None)
        dialog.present(self)
