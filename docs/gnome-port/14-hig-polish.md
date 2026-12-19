# G14 GNOME HIG 细节打磨与自适应 / HIG polish and adaptive layout

> Audit every screen against GNOME HIG and core GNOME apps, and fix layout, spacing, controls and adaptive behaviour so Forest reads like a first-party app.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 笔记/资料切换改用 `Adw.ToggleGroup`（1.7）或 `Adw.InlineViewSwitcher`，替换 `Gtk.StackSwitcher`
- 编辑模式：评估改为自动保存（像 GNOME 文本编辑器），或保留显式保存并说明理由
- 所有空状态、错误状态、加载状态逐页检查
- 360×294 最小窗口（GNOME 手机）到宽屏的断点；侧栏宽度、内容最大宽度
- 与 GNOME 通讯录、文本编辑器、日历对照截图

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.ToggleGroup`、`Adw.Breakpoint`、`Adw.Clamp`、`Adw.MultiLayoutView`（1.6）按需
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明
- 审查清单：[14-hig-checklist.md](14-hig-checklist.md)（逐页问题、对照截图、待决定事项）

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 每页附宽/窄、浅/深、中/英截图对照
- 列出逐页对照的 HIG 章节

## 依赖 / Depends on

- 05–08 大体完成后做；可以先出审查清单 / After 05–08; the audit list can start now

## 不要碰 / Out of bounds

- 不改功能和数据
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- 对照 `docs/hig/audit.md`（Qt 版的审查结果）
