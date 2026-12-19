# G04 关于窗口、快捷键窗口与主菜单 / About, keyboard shortcuts and primary menu

> Add Adw.AboutDialog and a keyboard shortcuts dialog, and bring the primary menu and accelerators in line with GNOME HIG and the Qt version's commands.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 主菜单按 HIG：设置、键盘快捷键、关于 Forest（低频命令如锁定资料库、回收站、导入导出放在主菜单分组里）
- `Adw.AboutDialog`：版本、开发者、许可 AGPL-3.0-or-later、网站、问题反馈、致谢、版本说明（读 metainfo releases）
- 快捷键窗口列出全部快捷键；补齐 Qt 版有的命令：Ctrl+N 新建联系人、Ctrl+F 查找、Ctrl+S 保存、Ctrl+L 锁定、Ctrl+, 设置、Ctrl+? 快捷键、Ctrl+Q 退出、Ctrl+W 关闭窗口、F10 打开主菜单
- 页面切换快捷键按 GNOME 惯例（如 Alt+1…4），在快捷键窗口里写明

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.AboutDialog`（libadwaita 1.5+）
- `Adw.ShortcutsDialog`（libadwaita 1.8，GNOME 49+ 运行时）；本地开发环境若低于 1.8，退回 `Gtk.ShortcutsWindow` 并写明
- `Gio.Menu` 分组，菜单项用 Header Capitalization
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 所有快捷键在快捷键窗口里能找到并且实际可用
- 关于窗口里的文字全部可翻译
- 键盘能打开、浏览、关闭两个窗口

## 依赖 / Depends on

- 软依赖 02（翻译）和 03（关于窗口里的应用图标）/ Soft on 02 and 03

## 不要碰 / Out of bounds

- 不实现菜单里指向的功能本身，只放入口；未实现的命令暂不显示
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/main_window.py` 菜单与快捷键（约 676–800 行）
