# Forest GNOME Flatpak

The preview uses GNOME Platform and SDK 50 on x86_64 and aarch64. Its application
ID stays `io.github.jasonl111.Forest.Preview` so it can coexist with Qt. G16
will reuse the stable ID `io.github.jasonl111.Forest` and its existing
`~/.var/app/io.github.jasonl111.Forest` data directory. This preview neither
moves nor merges either directory. GNOME has no AppImage. The Qt AppImage
continues unchanged until the G16 decision.

## Build from the repository root

Use a native host of each architecture and the current Flathub builder. Its
`flathub-build` command builds with the sandbox enabled, composes full media
URLs and exports a screenshots ref for the repo lint. This is a local staging
repository, not a publication to Flathub.

```sh
app=io.github.jasonl111.Forest.Preview
flatpak install --user -y flathub org.flatpak.Builder
python3 -I tests/gnome_flatpak.py
desktop-file-validate "flatpak/$app.desktop"
appstreamcli validate "flatpak/$app.metainfo.xml"
flatpak run --user --command=flatpak-builder-lint org.flatpak.Builder manifest "flatpak/$app.json"
flatpak run --user --command=flathub-build org.flatpak.Builder "flatpak/$app.json"
flatpak run --user --command=flatpak-builder-lint org.flatpak.Builder repo repo
flatpak install --user -y ./repo "$app"
flatpak info --user --show-permissions "$app"
flatpak run --user --command=forest-check-sandbox "$app"
flatpak run --user "$app"
```

The desktop launcher opens disposable sample notes. To test G01 and G11,
run `flatpak run --user --command=forest-gnome-library "$app"` separately
and choose a disposable library through the portal. Both launchers reject
path arguments. The separate launcher uses the packaged application ID for
D-Bus activation. Test with fictional data only.

## Permission boundary

The manifest documents each finish argument in a JSON comment property.
Wayland is preferred. X11 and its shared memory are for fallback only.
Flatpak may also serialize the implied `x11` bit alongside `fallback-x11`.
DRI provides GTK rendering and Vulkan compute. The outer app has network
access for confirmed model downloads. Flatpak grants this at app scope,
not per click. The existing model guard verifies the offline sub-sandbox.
The PulseAudio socket grants the outer app audio access for Capture dictation.
Only an explicit recording action opens the microphone. The model sub-sandbox
has no audio socket. There is no filesystem grant or extra bus policy. Do not add overrides to make a failing test pass.

## Updating a preview

The source archive pins the tested main revision and checksum. Changes in
a local checkout do not automatically enter the package. For a new preview,
update the archive URL and SHA-256, the installed version and the bilingual
development release in metainfo together. Refresh screenshots from
`tests/gnome_smoke.py` with fictional contacts, commit the PNGs first and
pin those URLs to their commit so AppStream can check them before merge.
The two native jobs in `gnome-flatpak.yml` also check the installed Python
dependencies and the model guard without downloading weights.

## Desktop checks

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

In the separate library command, cancel the folder chooser first, then
choose a synthetic library. Check that only the selected folder is visible.
Confirm and cancel a preset download, then complete one and try a question.
Expect streamed suggestions, no automatic writes and no late output after
Ctrl+L. Repeat with Orca, light, dark and high contrast, a different system
accent, and 150% text in English and Chinese at 360×294 and desktop size.
Check that About shows the preview release in the selected language.
