# Forest GNOME preview: local test package

This proposal is **not** a release or a Flathub submission. It uses the distinct
`io.github.jasonl111.Forest.Preview` ID and the GNOME Platform/SDK 50 pair, not
the stable KDE-based Flatpak ID. The manifest grants only the window and the
GPU: the Wayland socket, X11 with its shared memory (`fallback-x11`, `ipc`) for
desktops without Wayland, and `--device=dri` so GTK draws on the GPU instead of
in software. These match the Qt manifest. Do not add host/home filesystem,
network, PulseAudio, other devices, or broad D-Bus overrides to make the preview
work. The manifest is JSON with `/* */` comments, which flatpak-builder accepts;
keep `/` out of the comment text, because flatpak-builder then fails to parse it.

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

The contact preview only uses generated notes in its own disposable directory.
After installing the preview **for your user** in a clean GNOME Wayland test
session, run the guided host-side check from the repository root:

```sh
python3 flatpak/gnome-preview-wayland-qa.py
```

The helper refuses non-GNOME/Wayland sessions and unexpected or overridden
sandbox grants. It creates two private empty folders and lists their exact
paths for the separate folder-picker demo. It then guides keyboard-only search
and lock checks in the sample contact preview. No app accepts library paths;
the QA helper also accepts no arguments. The folder demo only compares
the selected basename (a QA cue, not authentication) and discards the result.
Never select a real library. The helper deletes its fixtures, but it doesn't
reset the preview's existing portal grants. If using a dedicated test account,
you can reset those grants after all tests with
`flatpak permission-reset io.github.jasonl111.Forest.Preview`.

The manual checkpoints don't cover screen-reader output, a real library, or
model execution. Keep those separate from this smoke result.

Build and real portal smoke are QA gates, not yet verified. Target x86_64 first;
the shared dependency manifest also pins a cryptography aarch64 wheel, but that
architecture still needs independent package and runtime confirmation. The
manifest reuses the stable pinned dependency list; an architecture lacking a
matching runtime/source should fail, not add network or sandbox permissions.
Before distribution, verify runtime Python/GI and dependency ABI, pin source to
a release commit and add real GNOME preview release and screenshot metadata. Do not change
the existing stable manifest or workflows for this experiment.
