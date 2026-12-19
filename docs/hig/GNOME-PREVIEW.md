# Forest on GNOME: native design preview

This is an opt-in GTK 4/libadwaita preview, not a release. Forest's supported
Qt launcher, packages, data format and security settings remain unchanged.

| Screen | What can be tried |
| --- | --- |
| Contacts | Search the fictional library, switch Notes/Profile, and edit, save or discard a synthetic note. |
| Today | Browse reminders on the fixed demo date and open a related contact. Preferences are session-only. |
| Assistant | Switch modes, select fictional references, and simulate or stop a reply. No model or network call runs. |
| Capture | Review fixed fictional suggestions. Nothing is filed or archived; no microphone or dictation. |

## Run safely from source

Use Python 3.13 with PyGObject, GTK 4, libadwaita 1.7+, and Forest's existing
core dependencies available to that interpreter. From the checkout root:

```sh
PYTHONPATH=src python3.13 -m forest.gnome
```

Do not pass a library path. The launcher rejects arguments and creates a fresh
temporary fictional library for each run; normal exit removes it. The visible
lock demonstration clears the preview, but does not establish authenticated
desktop/idle/suspend lock or private-vault support.

## Evidence and desktop checks

- On `6a21f964`, [GTK smoke run 50432975257](https://github.com/JasonL111/Forest/actions/runs/50432975257)
  passed and published [screenshot artifact 17285998858](https://github.com/JasonL111/Forest/actions/runs/50432975257/artifacts/17285998858).
  This is headless GTK evidence, **not** an installable build or GNOME Wayland sign-off.
- The earlier [x86_64 Flatpak artifact 17282275785](https://github.com/JasonL111/Forest/actions/runs/50421919451/artifacts/17282275785)
  came from packaging commit `ff3cc3d`. Install, dependencies and permissions
  were checked there; not a current screen build, native desktop check,
  aarch64 result, or Flathub release. CI artifacts expire.
- On a clean GNOME Wayland session with only synthetic data, resize wide and
  narrow, navigate by keyboard and Orca, check focus/large text/high contrast
  and light/dark, save/discard a fictional note, stop an Assistant simulation,
  review Capture without saving, then lock and confirm no data remains visible.
- The separate [Flatpak portal demo](../../flatpak/README-GNOME-PREVIEW.md)
  should test cancel, an empty disposable fixture and a differently named
  dummy folder on a real GNOME host. It discards the selection and never opens
  a vault. The preview package grants Wayland, fallback X11 with shared
  memory, DRI and network for confirmed preset downloads in the separate
  library command. It adds no filesystem, microphone or extra D-Bus grants.
  Check private libraries, desktop lock, suspend and teardown separately.

The [GNOME HIG](https://developer.gnome.org/hig/) guides visual and interaction
design. [Circle readiness](https://gitlab.gnome.org/Teams/Circle) is separate:
it also requires meeting the applicable platform, packaging, accessibility
and project criteria. The maintainer owns any application; this preview does
not claim GNOME endorsement or Circle membership.
