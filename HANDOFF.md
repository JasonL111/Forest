# HANDOFF：forest 交接说明

写于 2026-12-12，交给下一位开发者（OpenAI Codex）。仓库：`JasonL111/Forest`（私有，默认分支 `main`）。

## 1. 先读这个：仓库是 SHA-256 对象格式

`git rev-parse --show-object-format` 输出 `sha256`，所有 commit 都是 64 位十六进制。不支持 SHA-256 仓库的工具会把这里的 commit 当成无效（Codex 云环境报 `github_resolved_commit_invalid` 很可能就是这个原因）。仓库历史没有被强推或改写过（见第 9 节）。如果工具只支持 SHA-1，需要由仓库主人决定是否把历史转换到一个新的 SHA-1 仓库（例如 `git init --object-format=sha1` 后用 `git fast-export --all | git fast-import` 导入），转换后所有 commit SHA 都会变。

## 2. 项目目标

离线、单用户的人脉笔记桌面应用，目标平台 openSUSE Tumbleweed + KDE Plasma。

- Markdown 文件（带 YAML frontmatter）是唯一的数据源，一人一个文件。
- 本地大模型（llama-server）只在沙箱里运行，只通过 Unix socket 通信，不联网。
- 完整需求：`PROMPT.md`；设计说明：`docs/DESIGN.md`（第 11 节是已定的 15 项决定）。

## 3. 技术栈

- Python 3.13，PySide6 / Qt 6，PyYAML，cryptography（Argon2id + AES-256-GCM）
- llama.cpp 的 llama-server（AppImage 内置 Vulkan 版），bubblewrap（bwrap）做沙箱
- 测试：pytest（界面测试用 Qt offscreen，不需要 pytest-qt）
- 打包：AppImage（docker/podman 里可复现构建），GitHub Actions

## 4. 目录结构

```
bin/forest              从仓库启动的脚本
src/forest/             应用代码
  vault/                数据层：frontmatter 解析与写回、分节编辑、原子保存、外部修改检测
  search/               检索
  gui/                  Qt 界面
  llm/                  模型下载、沙箱启动 llama-server、助手
tests/                  pytest 测试；tests/fixtures/library/ 是虚构的测试库
packaging/              AppImage 构建（build.sh、Dockerfile、assemble.py、runtime/、sources.txt）
scripts/install-desktop.sh  从仓库安装/卸载菜单项
.github/workflows/      ci.yml（测试）、appimage.yml（打 tag 发布）
docs/DESIGN.md          设计说明
PROMPT.md               需求
```

## 5. 当前进度（已完成并合并进 main）

| 阶段 | 内容 |
|---|---|
| 1 | 数据层和测试 |
| 2 | 人物管理界面（列表、搜索、标签筛选、编辑、保存冲突处理） |
| 3 | 提醒视图（该联系了、很久没联系、答应过的事、日期写错的字段） |
| 4 | 「本地模型」：下载预设模型、信任自选模型、在 bwrap 沙箱里启停 llama-server |
| 5 | AI 助手：问答、起草消息、下次见面聊什么；可关掉要用的笔记，流式输出，可停止 |
| 6 | 加密导出和导入（整库打包，导入只解到新的空文件夹） |
| 设置 | 设置菜单、卸载、每个模型单独删除、助手输出语言 |
| AppImage | 单文件自带 Python、Qt、llama-server（Vulkan）、bwrap、JetBrains Mono |
| CI | PR #13：推送/PR 跑测试；打 tag 构建 AppImage、记录构建来源证明、建 Release |

各阶段的使用说明在 `README.md`。

## 6. 下一步（按优先级）

1. **审阅并合并 PR #14**（分支 `claude/project-thread-ooizez`）：appimage 工作流里给 llama-server 检查提供 /proc，是 #13 的后续修正。
2. **完成 Flatpak 分支 `claude/project-thread-sppe40`**（commit `1c03c775…`，WIP，未开 PR）。已完成：manifest、desktop 文件、metainfo、图标；模型通过 `flatpak-spawn --sandbox` 运行（建不起沙箱就不启动）；已基于最新 main；444 个测试通过；Vulkan 版 llama-server 能编译。未完成：安装后实际运行测试、截图、开 PR、安全审查。测试时 runtime 卡在图标校验（缺 SVG 支持）。构建步骤在该分支的 `flatpak/README.md`。
3. **在用户真机上验证**：AMD RX 9060 XT 的 Vulkan 推理、fcitx5 中文输入、KDE 主题（深浅色）下的界面。
4. **可复现构建核对**：同一 commit 在两台机器上用 `packaging/build.sh` 打包，比较 AppImage 的 sha256。
5. **发布前**：向仓库主人索取私下保存的安全审查报告（报告在仓库之外，不放进仓库），处理后再发布。

## 7. 已知问题和注意事项

- **阿里巴巴普惠体不能打包**（授权不允许再分发）。中文用系统里装的普惠体，没有就用系统中文字体；JetBrains Mono 自带。
- **模型不随包分发**，在应用的「设置 › 本地模型」里下载。
- **AppImage 快速启动需要 fuse3**（`fusermount3`）。没有 FUSE 时会先解到 `$TMPDIR` 再运行，启动慢几秒。
- 内置 llama-server 只有 Vulkan 版；要用 ROCm 需装系统 llamacpp 并在设置里指定 `/usr/bin/llama-server`。
- Ubuntu 24.04 这类默认禁止普通用户建 user namespace 的系统上沙箱建不起来，此时模型不启动（这是预期行为）。
- 云端容器里 bwrap 常常建不起沙箱，有 4 个沙箱测试会 skipped，其余用 `tests/fake_bwrap.py` 替身跑。CI 里用真 bwrap，有测试被跳过就算失败。
- 历史上 PR #4、#5、#6 是叠着合并的，只进了中间分支，由 PR #7 统一合进 main；那些旧分支保留着，不要删。

## 8. 命令

从仓库运行（openSUSE，用系统包，不用 pip）：

```sh
sudo zypper install python313-pyside6 python313-PyYAML python313-cryptography python313-pytest
bin/forest /tmp/forest-demo          # 打开一个库文件夹
FOREST_TODAY=2027-03-05 bin/forest /tmp/forest-demo   # 固定"今天"，试提醒
```

测试：

```sh
python3 -B -m pytest                 # 仓库根目录；界面测试用 offscreen
QT_QPA_PLATFORM=offscreen python3 -B -m pytest -rs   # CI 的写法
```

CI 用的 Python 包锁在 `.github/requirements-test.txt`（`pip install --require-hashes`）。

构建 AppImage（需要 docker 或 podman）：

```sh
packaging/build.sh                   # 输出在 dist/：AppImage、.sha256、BUNDLE.json
```

发布：改好 `pyproject.toml` 的 `version` 并合进 main，然后在 main 上 `git tag vX.Y.Z && git push origin vX.Y.Z`，`appimage.yml` 会建 Release。

菜单项：`scripts/install-desktop.sh`（卸载加 `--uninstall`）。

## 9. 环境变量（只列名称）

应用不需要任何密钥或 API key。用到的环境变量：

- `FOREST_TODAY`：固定"今天"的日期（YYYY-MM-DD），用于试提醒和测试
- `XDG_DATA_HOME`、`XDG_RUNTIME_DIR`、`XDG_CONFIG_HOME`、`XDG_STATE_HOME`、`HOME`、`TMPDIR`：标准路径
- `APPIMAGE`、`APPDIR`、`APPIMAGE_EXTRACT_AND_RUN`：AppImage 运行时设置/读取
- `SOURCE_DATE_EPOCH`：可复现构建的时间戳（取最后一次提交时间）
- `QT_QPA_PLATFORM=offscreen`：无窗口跑界面测试

历史检查（2026-12-12）：GitHub 仓库活动记录里没有 force push；`main` 只有建立和 PR 合并；各 PR 分支只有普通推送。

## 10. 重要架构决定和约定

- **硬性规则：模型绝不在沙箱外运行。** bwrap（或 Flatpak 的子沙箱）建不起来时，助手和模型不启动，页面写明原因；没有"不加沙箱启动"的选项，以后也不要加。笔记、提醒、导出在这种情况下照常可用。
- 模型进程只通过 Unix socket 通信，沙箱内不给网络。
- Markdown 文件是唯一数据源；写入用原子保存，保存前检测外部修改，不覆盖用户在别处的改动。
- 加密导入只解到新的空文件夹，不覆盖现有库。
- 运行时依赖用发行版系统包（zypper），不用 pip；AppImage 里的 wheel 和源码在 `packaging/sources.txt` 里固定版本并核对 sha256。
- 测试只用虚构人物（`tests/fixtures/library/`），都在临时目录的副本上进行；不在仓库留 `__pycache__` 或 `.pytest_cache`（`-B` 加 `-p no:cacheprovider`）。
- 界面文字和 README 用中文；代码、标识符、commit 信息用英文。
- 每个功能一个分支一个 PR，合并进 main；不强推、不改写已推送的历史。
- 安全审查报告保存在仓库之外，不要把安全问题的细节写进仓库。
