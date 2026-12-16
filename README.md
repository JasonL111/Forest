# forest

[![tests](https://github.com/JasonL111/Forest/actions/workflows/ci.yml/badge.svg)](https://github.com/JasonL111/Forest/actions/workflows/ci.yml)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

forest 是一个离线、单用户的人脉笔记桌面应用，面向 Linux（主要在 openSUSE Tumbleweed 和 KDE Plasma 上开发和测试）。它把你认识的人记成普通的 Markdown 文件：怎么认识的、聊过什么、上次联系是什么时候、你答应过对方什么、对方答应过你什么，并提醒你该联系谁、哪些事还要跟进。可选的本地大模型可以根据笔记回答问题、起草消息，模型只在断网的沙箱里运行。

## 特点

- **完全离线**：不需要账户，不上传任何内容。唯一的联网操作是你主动点击下载预设模型。
- **数据就是文件**：每人一个 Markdown 文件，frontmatter 加固定章节，是唯一的数据来源。可以用任何编辑器、Git 或同步工具管理；forest 只改你动过的那一行，注释和未知字段原样保留。
- **可选加密库**：笔记以 Argon2id + AES-256-GCM 加密保存，支持手动和闲置自动锁定。
- **今天**：今天该联系的人、未来几天的生日和重要日期、没做完的待办、好久不见的人和最近的互动，每一项都能就地记录联系、推迟、忽略或标记完成，还能随手记一笔。
- **[速记](docs/USER-GUIDE.md#速记)** 支持一段话记多人。让本地模型整理互动、约定和人物资料，再逐人核对、修改和确认归档。
- **本地模型助手**：自由对话、人物问答、起草消息和会面准备。发送前列出要用到的笔记，可以逐篇关掉；笔记里没有的信息会明确标出。
- **模型关在沙箱里**：llama-server 运行在没有网络、看不到笔记目录和主目录的沙箱里，只通过 Unix socket 通信。沙箱建不起来时模型不启动。
- **加密导出和导入**：整库打包成一个加密文件，便于备份和搬运。

## 安装

### AppImage

从 [Releases](https://github.com/JasonL111/Forest/releases) 下载 `forest-<版本>-x86_64.AppImage` 和对应的 `.sha256` 文件：

```sh
sha256sum -c forest-<版本>-x86_64.AppImage.sha256
chmod +x forest-<版本>-x86_64.AppImage
./forest-<版本>-x86_64.AppImage
```

AppImage 自带 Python、Qt、llama-server（Vulkan）、bubblewrap、JetBrains Mono、霞鹜文楷和思源黑体，不需要额外安装软件包。有 FUSE 3 时启动更快（Tumbleweed 默认已安装）。「设置 › 添加到应用菜单」可以把它加到系统菜单。

### Flatpak

从 [Releases](https://github.com/JasonL111/Forest/releases) 下载 `.flatpak` 文件并核对校验和，安装需要 Flathub 上的 KDE 运行时：

```sh
sha256sum -c forest-<版本>-x86_64.flatpak.sha256
flatpak install --user --bundle forest-<版本>-x86_64.flatpak
flatpak run io.github.jasonl111.Forest
```

Flatpak 版只有 Vulkan 后端，笔记库通过系统的文件选择门户授权访问。详见 [Flatpak 说明](flatpak/README.md)。

### 从源码运行

```sh
sudo zypper install python313-pyside6 python313-PyYAML python313-cryptography
git clone https://github.com/JasonL111/Forest.git
cd Forest
bin/forest
```

使用本地模型还需要 `bubblewrap` 和提供 llama-server 的 `llamacpp` 包。`scripts/install-desktop.sh` 可以添加菜单项。

### 界面语言

界面有中文和英文，默认跟随系统语言，可以在「设置 › 界面语言（Language）」里固定，见[使用说明](docs/USER-GUIDE.md#界面语言)。

### 字体

界面英文使用 JetBrains Mono，中文默认使用思源黑体，「设置 › 中文字体」可切换到大一号的霞鹜文楷。AppImage 和 Flatpak 都自带这三款字体，见[使用说明](docs/USER-GUIDE.md#字体)。

## 使用

1. **打开资料库**：在「库」菜单新建一个标准库或加密库，或打开已有的库目录。
2. **管理人物**：左上角「+」新建人物；在资料页编辑字段，在笔记页编辑正文，用「记一次互动」「记一次往来」快速记录。Ctrl+S 保存。资料页底部「删除…」把当前人物移入回收站，可以恢复。
3. **查看今天**：打开库后首先显示「今天」页，点左侧「今天」或按 Ctrl+R 可随时返回，每一行都能直接处理。联系人资料页的「重要日期」支持单次、每周、每月和每年重复，并可分别设置提前几天提醒（0 为当天）。填入完整生日（如 `1998-05-20`）就会自动计算周岁，并每年提前 7 天在应用内提醒；仅有年份或年月不会推算。月末没有对应日期时按当月最后一天，2 月 29 日的年度提醒在非闰年按 2 月 28 日。提醒只在打开 Forest 和资料库时显示，不会在后台推送。
4. **本地模型**：「设置 › 本地模型…」下载预设模型（Gemma 4、Qwen3.5）或信任自己的 GGUF 文件，然后启动。
5. **助手**：左边栏「助手」默认开启自由对话，不读取人物笔记。需要时可输入 @ 搜索引用，也可手动添加或删除多个联系人。更改参考资料或切换模式后会清空对话上下文；人物问答只依据笔记。
6. **备份**：「库 → 加密导出…」生成 `.forest` 文件，「库 → 从加密文件导入…」把它解到一个新的空目录。

每项功能的细节见[使用说明](docs/USER-GUIDE.md)。

## 数据格式

```
你的库/
├── _template.md     新建人物时使用的模板
└── people/
    ├── alex-morgan.md
    └── avatars/
        └── alex-morgan.jpg   头像（可选）
```

```markdown
---
name: Alex Morgan
aliases: []
tags: [forestry]
org:
last_contact: 2027-01-12
next_contact: 2027-03-10
next_reason: 问样地调查的结果
---

## 人物印象
## 近期关注
## 往来记录          （新的在最上面，每行：日期 + 场合 + 内容）
## 人情往来          （Markdown 表格：日期 | 类型 | 内容 | 场合 | 备注）
## 待跟进事项        （下分「### 我答应对方的」和「### 对方答应我的」）
```

完整的字段、章节和读写规则见[使用说明 › 数据格式](docs/USER-GUIDE.md#数据格式)。已有的库可以先用只读检查工具确认 forest 的读写不会改动内容。

## 隐私和安全

- forest 不联网、不写含笔记内容的日志，设置文件里没有人名或正文。
- 应用启动时关闭核心转储，并禁止同一用户的其他进程读取它的内存。
- 本地模型运行在独立的沙箱里：没有网络，只能看到模型文件和通信用的 socket，看不到笔记目录和主目录。笔记只在你确认后、针对当次提问发给模型。
- 加密库和加密导出使用 Argon2id 和 AES-256-GCM，算法来自 `cryptography` 库。忘记密码无法找回。
- 标准库是明文文件，建议配合磁盘加密使用。沙箱无法防住同一账户下的其他恶意程序。

技术细节和保护范围见[安全设计](docs/SECURITY-MODEL.md)。

## 构建

- AppImage：`packaging/build.sh`（需要 docker 或 podman），输出在 `dist/`。
- Flatpak：见 [flatpak/README.md](flatpak/README.md)。
- 推送 `v<版本>` 标签后，GitHub Actions 会测试、构建两种包并创建 Release。

详见[开发说明](docs/DEVELOPMENT.md#打包)。

## 测试

```sh
sudo zypper install python313-pytest
python3 -B -m pytest
```

测试只使用 `tests/fixtures/library/` 里的虚构人物。界面测试在 Qt offscreen 模式下运行，未安装 PySide6 时自动跳过。详见[开发说明](docs/DEVELOPMENT.md#测试)。

## 文档

- [使用说明](docs/USER-GUIDE.md)
- [安全设计](docs/SECURITY-MODEL.md)
- [开发说明](docs/DEVELOPMENT.md)
- [Flatpak 说明](flatpak/README.md)

## 参与贡献

欢迎提交 Issue 和 Pull Request：

1. 从最新的 `main` 新建分支，改动尽量小而集中。
2. 提交前运行测试，新功能请附带测试。
3. 向 `main` 提交 Pull Request，CI 通过后合并。请不要强制推送已经公开的分支。

界面设计直接采用 [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)，请参阅[界面设计与验收](docs/DEVELOPMENT.md#界面设计与验收)。

界面文字和文档使用中文，代码、注释和提交信息使用英文。请不要在 Issue、测试或截图中使用真实的人物笔记。

## 许可证

forest 以 [GNU Affero 通用公共许可证 v3.0 或更高版本](LICENSE)（AGPL-3.0-or-later）发布。

随 AppImage 和 Flatpak 分发的第三方组件保留各自的许可证，许可证文本随包附带：

| 组件 | 许可证 |
|---|---|
| Python | PSF-2.0 |
| PySide6 / Qt 6 | LGPL-3.0 |
| llama.cpp | MIT |
| bubblewrap | LGPL-2.0-or-later |
| JetBrains Mono | OFL-1.1 |
| 霞鹜文楷（LXGW WenKai） | OFL-1.1 |
| 思源黑体（Source Han Sans） | OFL-1.1 |
| PyYAML | MIT |
| cryptography | Apache-2.0 或 BSD-3-Clause |
| cffi | MIT |
| pycparser | BSD-3-Clause |
| libfuse 3（AppImage 运行时） | LGPL-2.1 |
| squashfuse（AppImage 运行时） | BSD-2-Clause |
