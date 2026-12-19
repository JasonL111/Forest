# Forest on GNOME: native design preview

This is a separate, opt-in design preview. The existing Qt application,
distributions and settings remain the supported Forest. No real library can
be opened in the preview; it creates and deletes a temporary fictional library
on each run. Editing and saving exercise the existing Forest library code.

## Run from a source checkout

Use Python 3.13 with PyGObject, GTK 4, libadwaita 1.5 or later, and Forest's
existing Python core dependencies available to that same interpreter:

    PYTHONPATH=src python3.13 -m forest.gnome

The preview has contact navigation, search, note editing, save/discard, and a
demonstration of clearing the visible UI on lock. It is not a replacement for
password unlock, idle/session lock, Today, Capture, Assistant, dictation,
native portal access or an installed build.

## GNOME design direction

- Start with GNOME's [HIG](https://developer.gnome.org/hig/) and use GTK 4 and
  libadwaita controls directly. Do not reuse the old Qt layout as a blueprint.
- Wide windows use a contact list and detail split. Narrow windows use native
  back navigation and preserve context. Both follow the system theme, text
  scale and contrast. Keep the Forest identity.
- The supported app must retain the current core features, library format,
  and isolation and permission policies. Any missing security equivalence
  keeps that relevant capability disabled in the preview.
- Have QA verify with the existing regression CI first. Then run one focused
  GNOME desktop pass (wide/narrow, keyboard/focus, Orca, light/dark/high
  contrast and large text). Portal and encrypted/session lock parity are
  mandatory before accepting real libraries.

## Circle readiness is separate from the design preview

The [official criteria](https://gitlab.gnome.org/Teams/Releng/AppOrganization/-/blob/main/AppCriteria.md#circle-app-criteria)
require more than a GNOME-looking client, including GNOME runtime on Flathub
for x86_64 and aarch64, validated metadata, accessibility and quality.
The existing KDE-runtime Flatpak bundle is not that submission. Track
GNOME SDK packaging, AppStream, screenshots, icon, DOAP, code of conduct and
license checks, and test the published builds on both architectures before
claiming readiness.

[Applications](https://gitlab.gnome.org/Teams/Circle) were closed when checked
on 2026-12-19 UTC. The official criteria may rule primarily LLM-developed
projects out of scope; maintainers should assess eligibility honestly and
engage directly with review feedback. This preview does not claim or imply
GNOME endorsement or Circle membership.
