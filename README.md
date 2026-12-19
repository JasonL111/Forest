# forest

**English** · [简体中文](README.zh-CN.md)

[![tests](https://github.com/JasonL111/Forest/actions/workflows/ci.yml/badge.svg)](https://github.com/JasonL111/Forest/actions/workflows/ci.yml)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

**forest is an offline-first personal CRM for Linux.** Keep one Markdown file per person to remember how you met, what you last talked about, and when to follow up. No account required. AI is optional.

- **Today** shows who to contact, upcoming birthdays, and promises you still need to keep.
- **[Capture](docs/USER-GUIDE.md#速记)** lets you write one note about several people. A local model sorts it by person. You review and confirm what gets saved.
- **[Assistant](docs/USER-GUIDE.md#助手)** helps you prepare for a meeting. Select the relevant notes and ask “What did I promise last time?” You can also chat without sharing any notes.

## Try the native Linux interface

From a checkout, run `bin/forest` for GTK 4 and libadwaita. Choose a **copy of a test library** in the window. The launcher keeps your Qt settings and does not automatically open your last library. Use `bin/forest --qt` or `FOREST_UI=qt bin/forest` to switch back. Passing a library path still starts Qt. Qt needs PySide6.

The **GNOME preview smoke** workflow produces `forest-linux-gtk4-x86_64` for testing. Download and unzip the artifact, then run the following commands in the extracted folder. It needs Linux x86_64 with /usr/bin/python3.13, PyGObject for that interpreter, GTK 4 and libadwaita 1.7+. It includes the four pinned Python dependencies for library access. PySide6 and model binaries are separate.

```sh
sha256sum -c forest-linux.tar.gz.sha256 &&
tar -xzf forest-linux.tar.gz &&
cd forest-linux &&
bin/forest
```

The AppImage and stable Flatpak still use Qt. The GTK library backend cannot yet open Flatpak document portal folders safely. The separate GNOME Preview Flatpak remains a sample app.

## Installation

Download the Linux x86_64 package and its matching `.sha256` file from [Releases](https://github.com/JasonL111/Forest/releases). Replace `<version>` with the release number. Run the first command and check that it reports `OK` before continuing.

<details>
<summary>AppImage · Run directly</summary>

```sh
sha256sum -c forest-<version>-x86_64.AppImage.sha256
chmod +x forest-<version>-x86_64.AppImage
./forest-<version>-x86_64.AppImage
```

</details>

<details>
<summary>Flatpak · Requires the KDE runtime from Flathub</summary>

```sh
sha256sum -c forest-<version>-x86_64.flatpak.sha256
flatpak install --user --bundle forest-<version>-x86_64.flatpak
flatpak run io.github.jasonl111.Forest
```

The Flatpak build supports Vulkan only. Use the system file picker to grant access to your library. See the [Flatpak guide](flatpak/README.md) (in Chinese).

</details>

On first launch, create a library from the **Library** menu and click **+** to add a contact. To use AI, open **Settings › Local model**.

## Privacy and backups

**Standard libraries store notes in plain text.** For sensitive notes, use an encrypted library and make regular [encrypted backups](docs/USER-GUIDE.md#加密导出和导入). Lost passwords cannot be recovered.

Everyday use works offline. Downloading a preset model requires an internet connection. The local model runs in a sandbox with no network access or direct access to your notes folder. Assistant shows which notes it will send to the model so you can exclude any of them. The sandbox cannot protect you from other malicious programs running under your account.

## Documentation (Chinese)

[User guide](docs/USER-GUIDE.md) · [Security model](docs/SECURITY-MODEL.md) · [Run from source](docs/DEVELOPMENT.md#从源码运行) · [Development and testing](docs/DEVELOPMENT.md)

## Contributing

Issues and pull requests are welcome. Use fictional data and keep real notes out of screenshots, logs, and tests. For UI changes, see the [Apple HIG review checklist](docs/DEVELOPMENT.md#界面设计与验收) (in Chinese).

## License

[AGPL-3.0-or-later](LICENSE)

<details>
<summary>Third-party licenses</summary>

Components bundled with the AppImage and Flatpak retain their own licenses. Both packages include the license texts.

| Component | License |
|---|---|
| Python | PSF-2.0 |
| PySide6 / Qt 6 | LGPL-3.0 |
| llama.cpp | MIT |
| bubblewrap | LGPL-2.0-or-later |
| JetBrains Mono | OFL-1.1 |
| Source Han Sans | OFL-1.1 |
| PyYAML | MIT |
| cryptography | Apache-2.0 or BSD-3-Clause |
| cffi | MIT |
| pycparser | BSD-3-Clause |
| libfuse 3 (AppImage runtime) | LGPL-2.1 |
| squashfuse (AppImage runtime) | BSD-2-Clause |

</details>
