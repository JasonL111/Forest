# G09 导入通讯录与加密副本导入导出 / Import contacts, import and export encrypted copies

> Port contact import and encrypted copy import/export, with progress and clear outcomes.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 导入通讯录：选文件（门户）、预览、冲突处理、写入进度、结果汇总
- 导出加密副本、导入加密副本（输入密码）
- 导出明文（如 Qt 版有）要明确提示风险
- 长任务显示进度，可取消的就允许取消

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Gtk.FileDialog` 打开和保存
- `Adw.Dialog` 内用 `Adw.PreferencesGroup` 分步；进度用 `Gtk.ProgressBar`
- 结果用 `Adw.StatusPage` 或 toast
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 文件门户取消时什么都不改
- 导入中途锁库不会留下半写的数据

## 依赖 / Depends on

- 01 / 01

## 不要碰 / Out of bounds

- 不改 `contacts_import.py` 和 `bundle.py` 的解析与格式
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/import_dialog.py`、`gui/vault_dialogs.py`（ExportDialog、ImportDialog、BusyDialog）
