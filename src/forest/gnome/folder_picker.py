"""Opt-in GTK folder chooser. It does not open a library or change settings."""
from __future__ import annotations

import os
import stat
from collections.abc import Callable
from pathlib import Path


class FolderSelectionError(OSError):
    """The folder chooser or selected directory is unavailable."""


def _validated_path(path: str | None, document_mount: Path | None = None) -> Path:
    if not path or not os.path.isabs(path):
        raise FolderSelectionError("The selection is not a local folder")
    try:
        chosen = Path(path)
        if not stat.S_ISDIR(chosen.lstat().st_mode):
            raise FolderSelectionError("Choose a directory, not a file or symbolic link")
        canonical = chosen.resolve(strict=True)
        if document_mount is not None:
            mount = document_mount.resolve(strict=True)
            if canonical == mount or not canonical.is_relative_to(mount):
                raise FolderSelectionError("The selection has no document portal grant")
        if not os.access(canonical, os.R_OK | os.X_OK):
            raise FolderSelectionError("The selected folder is inaccessible")
    except FolderSelectionError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise FolderSelectionError("The selected folder is inaccessible") from None
    return canonical


def _document_mount(Gio, GLib) -> Path:
    flags = Gio.DBusCallFlags.NONE
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        # Match the existing frontend: Directory was added in FileChooser v3.
        version = bus.call_sync(
            "org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop",
            "org.freedesktop.DBus.Properties", "Get",
            GLib.Variant("(ss)", ("org.freedesktop.portal.FileChooser", "version")),
            GLib.VariantType.new("(v)"), flags, 1500, None,
        ).unpack()[0]
        if version < 3:
            raise FolderSelectionError("The desktop portal cannot select folders")
        raw = bus.call_sync(
            "org.freedesktop.portal.Documents", "/org/freedesktop/portal/documents",
            "org.freedesktop.portal.Documents", "GetMountPoint", None,
            GLib.VariantType.new("(ay)"), flags, 1500, None,
        ).unpack()[0]
        mount = Path(os.fsdecode(bytes(raw).rstrip(b"\x00")))
        if not mount.is_absolute() or not mount.is_dir() or mount == Path("/"):
            raise FolderSelectionError("The document portal mount is unavailable")
        return mount
    except (GLib.Error, ValueError, TypeError, IndexError):
        raise FolderSelectionError("The desktop folder portal is unavailable") from None


def select_folder(parent, *, title: str,
                  done: Callable[[Path | None, FolderSelectionError | None], None],
                  cancellable=None) -> None:
    """Asynchronously select a folder with GTK 4.10+ (GTK main thread).

    Call done(path, None) on selection, done(None, None) on dismissal, or
    done(None, error) on failure. No library/settings action is implicit.
    """
    import gi

    gi.require_version("Gtk", "4.0")
    from gi.repository import Gio, GLib, Gtk

    # Parse failure must not silently switch a sandbox to unrestricted mode.
    sandboxed = os.path.lexists("/.flatpak-info")
    try:
        mount = _document_mount(Gio, GLib) if sandboxed else None
        if not hasattr(Gtk, "FileDialog"):
            raise FolderSelectionError("GTK 4.10 or later is required")
        dialog = Gtk.FileDialog(title=title, modal=True)
    except FolderSelectionError as error:
        done(None, error)
        return

    def finished(source, result):
        try:
            selected = source.select_folder_finish(result)
            if not selected.is_native():
                raise FolderSelectionError("The selection is not a local folder")
            path = _validated_path(selected.get_path(), mount)
        except GLib.Error as error:
            if (error.matches(Gtk.dialog_error_quark(), Gtk.DialogError.DISMISSED)
                    or error.matches(Gtk.dialog_error_quark(), Gtk.DialogError.CANCELLED)
                    or error.matches(Gio.io_error_quark(), Gio.IOErrorEnum.CANCELLED)):
                done(None, None)
            else:
                done(None, FolderSelectionError("The folder chooser could not complete"))
        except FolderSelectionError as error:
            done(None, error)
        else:
            done(path, None)

    dialog.select_folder(parent, cancellable, finished)
