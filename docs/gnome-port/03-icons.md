# G03 应用图标与符号图标 / App icon and symbolic icons

> Make a GNOME-style full-color app icon and a symbolic icon from the existing layered canopy logo, and replace the placeholder tab icons.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 按 GNOME App Icon 规范（俯视角、简单几何、GNOME 调色板）重做应用图标 `io.github.jasonl111.Forest.svg`，保留层叠树冠的形状和绿色识别
- 做 `-symbolic.svg` 单色图标（16px 网格）
- 联系人、今日、助手、速记四个标签页图标：优先用 Adwaita / Icon Library 现有图标，没有合适的再自绘，并写明来源和许可
- 用 Icon Preview 检查各尺寸、浅色和深色背景

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 图标经 `Gtk.IconTheme` 资源路径加载，不用内联位图
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- PR 附 Icon Preview 截图（浅色、深色、多尺寸）
- 符号图标在高对比和深色模式下随前景色变色
- 许可写进 `src/forest/gnome/icons/README.md`

## 依赖 / Depends on

- 无 / None

## 不要碰 / Out of bounds

- 不改 Qt 版图标和 AppImage 图标
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `data/forest.svg`
