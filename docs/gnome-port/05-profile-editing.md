# G05 资料编辑：字段、重要日期、头像与撤销 / Profile editing with undo

> Make the contact profile editable with Adw.EntryRow-based rows, add fields and important dates, change or remove the avatar, and offer undo toasts instead of confirmations for reversible removals.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 资料页从只读改为可编辑：每个字段一行，点进去直接改，保存与笔记一致
- 添加资料（字段类型选择）、删除字段
- 重要日期：添加、修改、重复规则、提前提醒天数
- 更换头像（裁剪）、移除头像
- 可撤销的删除（字段、日期、头像）直接执行并显示带「撤销」的 toast，不弹确认框
- 还原为已存版本

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.PreferencesGroup` + `Adw.EntryRow` / `Adw.ActionRow`，组用 `boxed-list`
- 日期用 `Gtk.Calendar` 放在 `Gtk.Popover` 里，或 `Adw.Dialog`；重复规则用 `Adw.ComboRow`
- `Adw.Toast` 带 `button-label` 做撤销
- 头像裁剪用 `Adw.Dialog`，选图走 `Gtk.FileDialog`（门户）
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 每个字段的标签就是控件的无障碍名称
- 撤销在 toast 消失前用键盘也能触发
- 窄窗下字段值能换行，不被截断

## 依赖 / Depends on

- 01（真实保存）；开发时可先对接虚构示例库 / 01 for real saves

## 不要碰 / Out of bounds

- 不改 `vault/frontmatter.py` 的字段格式
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/dialogs.py`（AddFieldDialog、CropDialog）、`gui/important_dates.py`、`gui/avatars.py`
