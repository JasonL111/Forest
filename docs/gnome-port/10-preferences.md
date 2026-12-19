# G10 完整设置 / Full preferences

> Replace the session-only preview preferences with the real settings, persisted, using Adw.PreferencesDialog.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 常规、提醒、隐私等页面，对齐 Qt 版 GeneralPane、RemindersPane 的全部设置并持久保存
- 信任设置（TrustDialog）
- 卸载：Flatpak 下隐藏（由软件中心卸载），源码运行时保留并确认
- 设置的作用写在行的副标题里

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.PreferencesDialog` + `Adw.PreferencesPage` + `Adw.PreferencesGroup`
- 开关用 `Adw.SwitchRow`，数值 `Adw.SpinRow`，选项 `Adw.ComboRow`
- 设置项多时启用 `search-enabled`
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 设置改了立刻生效，不需要「应用」按钮
- 重启后设置保留

## 依赖 / Depends on

- 01（设置存放位置）、02（语言） / 01 and 02

## 不要碰 / Out of bounds

- 不改 `settings.py` 的存储格式；模型相关设置归 11
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/settings_window.py`、`gui/dialogs.py`（TrustDialog、UninstallDialog）
