# forest

[English](README.md) · **简体中文**

[![tests](https://github.com/JasonL111/Forest/actions/workflows/ci.yml/badge.svg)](https://github.com/JasonL111/Forest/actions/workflows/ci.yml)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

**forest 是一款离线优先的 Linux 个人 CRM。** 每人一份 Markdown 笔记，记录你们怎么认识、上次聊了什么、下次要跟进什么。无需注册，也可以完全不用 AI。

- **今天**　查看该联系的人、临近的生日和还没兑现的约定。
- **[速记](docs/USER-GUIDE.md#速记)**　一次写下几个人的近况，由本地模型分人整理。你逐条核对，确认后再归档。
- **[助手](docs/USER-GUIDE.md#助手)**　会面前，选好要引用的笔记，问一句「上次见面我答应了什么？」也可以不带笔记自由交谈。

## 试用 Linux 原生界面

在源码目录运行 `bin/forest` 默认打开 GTK 4 版。请在窗口中选择**测试资料库的副本**。启动时保留原有 Qt 设置，不会自动打开上次的资料库。运行 `bin/forest --qt` 或 `FOREST_UI=qt bin/forest` 即可切回 Qt。沿用旧命令传入库路径也会启动 Qt。Qt 需要 PySide6。

从 **GNOME preview smoke** 工作流下载 `forest-linux-gtk4-x86_64`，解开外层 ZIP 后在解压目录执行以下命令。系统需提供 Linux x86_64、/usr/bin/python3.13、对应的 PyGObject、GTK 4 和 libadwaita 1.7 或更新版本。包内附带资料库使用的四项 Python 依赖，PySide6 和本地模型程序需另装。

```sh
sha256sum -c forest-linux.tar.gz.sha256 &&
tar -xzf forest-linux.tar.gz &&
cd forest-linux &&
bin/forest
```

正式 AppImage 和 Flatpak 仍使用 Qt。GTK 资料库后端暂时无法安全打开 Flatpak 文档门户授权的文件夹。独立的 GNOME Preview Flatpak 仍供体验示例数据。

## 安装

从 [Releases](https://github.com/JasonL111/Forest/releases) 下载 Linux x86_64 安装包和对应的 `.sha256` 文件。将命令中的 `<版本>` 替换为实际版本号，校验通过后再继续。

<details>
<summary>AppImage · 下载后直接运行</summary>

```sh
sha256sum -c forest-<版本>-x86_64.AppImage.sha256
chmod +x forest-<版本>-x86_64.AppImage
./forest-<版本>-x86_64.AppImage
```

</details>

<details>
<summary>Flatpak · 需要 Flathub 的 KDE 运行时</summary>

```sh
sha256sum -c forest-<版本>-x86_64.flatpak.sha256
flatpak install --user --bundle forest-<版本>-x86_64.flatpak
flatpak run io.github.jasonl111.Forest
```

Flatpak 版只有 Vulkan 后端，笔记库通过系统的文件选择门户授权访问。详见 [Flatpak 说明](flatpak/README.md)。

</details>

首次打开时，在「库」中新建资料库，点「+」添加联系人。需要 AI 时，再到「设置 › 本地模型」配置模型。

## 隐私与备份

**标准库以明文保存。** 敏感笔记建议使用加密库，并定期[加密导出](docs/USER-GUIDE.md#加密导出和导入)。忘记密码无法找回。

日常使用无需联网，主动下载预设模型时会联网。本地模型在断网沙箱中运行，不能直接读取笔记目录。助手会列出准备发送给模型的笔记，供你检查和取消选择。沙箱无法防范同一账户下的其他恶意程序。

[使用说明](docs/USER-GUIDE.md) · [安全设计](docs/SECURITY-MODEL.md) · [从源码运行](docs/DEVELOPMENT.md#从源码运行) · [开发与测试](docs/DEVELOPMENT.md)

## 参与贡献

欢迎提交 Issue 和 Pull Request。请使用虚构资料，避免在截图、日志或测试中暴露真实笔记。界面改动请参阅 [Apple HIG 与验收要求](docs/DEVELOPMENT.md#界面设计与验收)。

## 许可证

[AGPL-3.0-or-later](LICENSE)

<details>
<summary>第三方组件许可证</summary>

随 AppImage 和 Flatpak 分发的第三方组件保留各自的许可证，许可证文本随包附带：

| 组件 | 许可证 |
|---|---|
| Python | PSF-2.0 |
| PySide6 / Qt 6 | LGPL-3.0 |
| llama.cpp | MIT |
| bubblewrap | LGPL-2.0-or-later |
| JetBrains Mono | OFL-1.1 |
| 思源黑体（Source Han Sans） | OFL-1.1 |
| PyYAML | MIT |
| cryptography | Apache-2.0 或 BSD-3-Clause |
| cffi | MIT |
| pycparser | BSD-3-Clause |
| libfuse 3（AppImage 运行时） | LGPL-2.1 |
| squashfuse（AppImage 运行时） | BSD-2-Clause |

</details>
