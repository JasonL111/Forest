# G03 标签页图标 / Tab icons

> Replace the placeholder icons on the four main tabs (Today, Contacts, Assistant, Quick notes) with GNOME-style symbolic icons that fit each page.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 只换窗口里四个主标签页的图标：联系人、今日、助手、速记。它们显示在标题栏的 `Adw.ViewSwitcher` 上，窗口变窄时移到底部的 `Adw.ViewSwitcherBar`
- 优先用 GNOME 现有图标（Adwaita 图标主题、GNOME Icon Library），没有合适的再按同样风格自绘；每个图标写明来源和许可
- 图标随应用自带，放在 `src/forest/gnome/icons/` 的图标主题目录里，按图标名查找，不依赖系统主题版本
- 检查 16px 和放大尺寸、浅色和深色背景

## 不在范围 / Not in scope

- **应用图标不动**：彩色应用图标和任何单色或符号版应用图标都保持维护者现有的设计，本包不重画、不新增、不改文件，也不改桌面文件或 Flatpak 清单里的图标
- 联系人页内部的「笔记 / 资料」切换没有图标，保持不变

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.ViewStack.add_titled_with_icon`、`Adw.ViewSwitcher`、`Adw.ViewSwitcherBar`
- 图标经 `Gtk.IconTheme` 按名查找，不用内联位图
- 依据：GNOME HIG 的 [UI Icons](https://developer.gnome.org/hig/guidelines/ui-icons.html) 和 [View Switchers](https://developer.gnome.org/hig/patterns/nav/view-switchers.html)

## 验收 / Acceptance

- 满足总览里的共用完成标准中适用的部分（本包不新增文字和控件，翻译和键盘不受影响）
- 四个图标都是 16×16 符号图标，在深色和高对比下随前景色变色
- PR 附浅色、深色、多尺寸的图标预览，以及 CI 截图里的标签栏
- 许可写进 `src/forest/gnome/icons/README.md`

## 依赖 / Depends on

- 无 / None

## 不要碰 / Out of bounds

- 应用图标（`data/forest.svg` 及其任何衍生）、Qt 版图标和 AppImage 图标
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- Qt 版侧栏的四个入口：联系人、今日、助手、速记
