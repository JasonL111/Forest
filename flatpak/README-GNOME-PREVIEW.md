# Forest GNOME preview: local test package

This proposal is **not** a release or a Flathub submission. It uses the distinct
`io.github.jasonl111.Forest.Preview` ID and the GNOME Platform/SDK 50 pair, not
the stable KDE-based Flatpak ID. The manifest only grants a Wayland socket.
Do not add host/home filesystem, network, PulseAudio, direct devices, or broad
D-Bus overrides to make the preview work.

Before building, confirm that the GNOME runtime and SDK ref are available for
your test architecture:

```sh
flatpak remote-info flathub org.gnome.Platform//50
flatpak remote-info flathub org.gnome.Sdk//50
flatpak-builder --user --install --install-deps-from=flathub \
    build-gnome-preview flatpak/io.github.jasonl111.Forest.Preview.json
flatpak info --show-permissions io.github.jasonl111.Forest.Preview
flatpak run io.github.jasonl111.Forest.Preview
```

After a local build and install, look for **Forest GNOME Preview** in the
application grid. Its launcher, Forest icon and AppStream metadata are exported
under the preview ID above, separately from the stable Forest entry. There is
no GNOME preview release or public screenshot claim in the metadata.

The contact preview uses generated notes in its own disposable directory. It
does not accept a user library. To test the independent native folder dialog on
a GNOME Wayland desktop with the GNOME/document portals running, create an empty
folder named `forest-gnome-portal-fixture` in a disposable location using Files.
Do not choose a real library or type any library path into a terminal.

```sh
flatpak run --command=forest-gnome-portal-demo io.github.jasonl111.Forest.Preview
```

Independently verify cancel, selection of the empty fixture, and selection of a
second empty dummy folder with a different name. Expect a cancellation state,
a completed test selection, and a wrong-fixture state, respectively. The
basename is a QA cue, not authentication. Even on a successful selection, the
dialog demo only validates folder metadata and discards the result; it never
lists files, shows the path, or passes it to the storage layer. A portal backend
may retain the OS grant under the preview ID: remove it after testing with
`flatpak permission-reset io.github.jasonl111.Forest.Preview`.

Build and real portal smoke are QA gates, not yet verified. Target x86_64 first;
the shared dependency manifest also pins a cryptography aarch64 wheel, but that
architecture still needs independent package and runtime confirmation. The
manifest reuses the stable pinned dependency list; an architecture lacking a
matching runtime/source should fail, not add network or sandbox permissions.
Before distribution, verify runtime Python/GI and dependency ABI, pin source to
a release commit and add real GNOME preview release and screenshot metadata. Do not change
the existing stable manifest or workflows for this experiment.
