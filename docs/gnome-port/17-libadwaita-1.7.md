# G17 最低版本提到 libadwaita 1.7 / Raise the minimum to libadwaita 1.7

> Move the GNOME CI off Ubuntu 24.04 (libadwaita 1.5) onto an image that ships libadwaita 1.7 or newer, align it with Python 3.13, and drop the code paths that only exist for libadwaita 1.5.

所属：GNOME 移植工作包，总览见 [docs/gnome-port/README.md](README.md)。基线：`main`。维护者已决定把 GNOME 版的最低版本定为 libadwaita 1.7。

## 背景 / Why

1.5 不是产品选择，而是 CI 的限制：`gnome-preview.yml` 跑在 `ubuntu-24.04` 上，系统自带的 `gir1.2-adw-1` 是 1.5，代码只好按 1.5 写。正式发布走 Flatpak 的 GNOME 50 运行时，里面的 libadwaita 比 1.7 新，用户用不到 1.5。

## 范围 / Scope

- **先查运行机**：GitHub Actions 如果已经提供 Ubuntu 26.04 运行机（自带 libadwaita 1.7 以上），优先直接换 `runs-on`，改动最小。
- **否则换系统容器**：在 `gnome-preview.yml` 里用 `container:` 跑在自带 libadwaita 1.7+ 的系统上，例如 Debian 13 或 Fedora 42，写明选择理由。安装命令（GTK、libadwaita、Xvfb、dbus、Cantarell 字体、imagemagick、图标主题）跟着换。
- **Python 对齐 3.13**：`pyproject.toml` 要求 Python 3.13 以上，CI 现在用 3.12。改用 3.13，并按 3.13 重新生成 `.github/requirements-gnome-private.txt` 的固定版本和哈希；同步修改工作流里断言 Python 3.12 的那一行。
- **删掉只为 1.5 写的兼容代码**：
  - `src/forest/gnome/__main__.py` 的提示改为 libadwaita 1.7+，并在启动时检查版本，低于 1.7 给出清楚的错误。
  - `src/forest/gnome/assistant_preview.py`：退回 `Gtk.Spinner` 的分支删掉，只用 `Adw.Spinner`。
  - `src/forest/gnome/transfers.py`：`Adw.get_minor_version() == 5` 的关窗补丁删掉。
  - `src/forest/gnome/window.py`：注释里提到 1.5 底部面板的说明更新；语言选择后立即生效的行为保留。
  - 测试里为 1.5 加的等待和说明（`tests/gnome_smoke.py`、`tests/gnome_preferences_smoke.py`、`tests/gnome_assistant_preview.py`、`tests/gnome_today_settings_smoke.py`）能简化的简化，不能简化的说明原因。
- **文档**：`docs/hig/GNOME-PREVIEW.md` 里的「libadwaita 1.5+」改为 1.7+。
- **可选**：在 #98 已有的 `gnome-flatpak.yml` 打包流程里，打完包后在 GNOME 50 运行时里顺带跑一两个冒烟测试；不要放到每个 PR 都跑的流程里，因为每次要下载约 1GB 的 SDK。

## 不在本包 / Not in this package

- **界面改动留给 #99（G14）**：笔记/资料切换从 `Gtk.StackSwitcher` 换成 `Adw.ToggleGroup`（1.7），以及 `Adw.InlineViewSwitcher` 等新控件。本包只保证 CI 能跑 1.7，让 #99 可以用。
- **保留**：`src/forest/gnome/help.py` 里快捷键窗口的写法不动——`Adw.ShortcutsDialog` 要 1.8，现在有就用、没有就退回 `Gtk.ShortcutsWindow`；GNOME 50 运行时里有新控件。

## 风险 / Risks

- 字体渲染和对话框动画时序会变，截图断言、大字体布局断言和等待时间可能要调一两轮。
- 容器里没有 systemd 和桌面会话，Xvfb、dbus、无障碍总线要自己起；`gnome/accessibility.py` 只在有无障碍总线时播报，测试环境照旧。
- 重新生成固定依赖时，只用官方 PyPI 的 wheel 并保留 `--require-hashes`。

## 验收 / Acceptance

- `gnome-preview.yml` 的全部 GTK 冒烟测试在新环境里通过，日志里能看到 libadwaita 版本 ≥ 1.7、Python 3.13。
- `tests/test_i18n.py` 和 `tests/test_gnome_*.py` 通过；常规 `ci.yml` 不受影响。
- 代码里不再有只为 libadwaita 1.5 存在的分支（`grep` 不到 `get_minor_version() == 5`、`Gtk.Spinner` 回退等）。
- PR 里写明选了哪个运行机或容器、为什么，以及实际验证结果和未验证项。

## 依赖与顺序 / Depends on, merge order

- 在 #97（G12 速记与听写）和麦克风权限 / `mic.py` 的小修复合入之后再合，减少测试和 `help.py`、`window.py` 附近的冲突。
- 在 #99（G14）之前合，#99 才能用 1.7 的新控件。

## 不要碰 / Out of bounds

- Qt 版 `src/forest/gui/**`、Qt 的 `ci.yml`、`flatpak.yml` 和 `appimage.yml`。
- 资料库格式、加密实现、模型沙箱参数。
- Flatpak 清单的权限（按共用标准与 Qt 版一致，本包不改）。
