# Forest preview tab icons

Original 16×16 symbolic artwork created for Forest and distributed under the
repository’s AGPL-3.0-or-later license. The tab pages use these unique names
to keep their meaning consistent across themes; GTK still applies the active
symbolic foreground color. Other controls use stock Adwaita icons.

The window registers this directory on the display icon theme before creating
either view stack. The checkout uses this directory directly; the local
Flatpak manifest copies it, with the surrounding Python package, to
`/app/lib/forest/gnome/icons`. The native SVG loader must be available in the
runtime. CI checks the lookup’s selected file and its SVG decode, not just the
name’s presence in the theme index.
