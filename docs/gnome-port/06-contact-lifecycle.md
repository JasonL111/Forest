# G06 新建联系人、移到回收站与回收站 / New contact, trash and restore

> Create contacts, move them to the trash with undo, and browse, restore or permanently delete them from a trash view.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 新建联系人：姓名必填，其余可选，创建后选中并打开
- 移到回收站：直接执行 + 撤销 toast
- 回收站：列出已删除联系人，恢复，永久删除和清空回收站（不可撤销，需确认）

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 新建用 `Adw.Dialog` + `Adw.EntryRow`，主按钮 `suggested-action`
- 回收站用 `Adw.Dialog` 或 `Adw.NavigationPage`，空状态用 `Adw.StatusPage`
- 永久删除用 `Adw.AlertDialog`，按钮 `Adw.ResponseAppearance.DESTRUCTIVE`，默认焦点不在破坏性按钮上
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 新建后列表焦点落在新联系人上
- 清空回收站的确认文字写明数量和后果
- 锁库时回收站内容同样清空

## 依赖 / Depends on

- 01、02 / 01 and 02

## 不要碰 / Out of bounds

- 不改回收站在磁盘上的存放方式
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/dialogs.py`（NewPersonDialog）、`gui/storage.py`（TrashDialog）
