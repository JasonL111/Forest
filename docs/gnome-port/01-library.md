# G01 资料库：通过文件门户打开、新建、解锁与锁定 / Library open, create, unlock and lock via portal

> Replace the disposable demo launcher with a real library flow: open or create a folder through the file chooser portal, unlock and change the password of a private library, and lock on request, idle and session lock.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 欢迎页：没有打开资料库时显示「打开资料库…」「新建资料库…」和最近打开
- 用 `Gtk.FileDialog.select_folder` 经文件门户选择目录，验证授权路径能真实读写、重开，失败时不回退普通路径、不加宽权限（见 `flatpak/GNOME-PORTAL-LIBRARY-ACCEPTANCE.md`）
- 加密资料库：解锁、新建密码、修改密码、转换为加密库
- 锁定：手动 Ctrl+L、空闲自动锁、系统锁屏时锁定；锁定后清空所有视图（含隐藏页、草稿、助手结果）
- 保留 `python -m forest.gnome` 的虚构示例模式，供 CI 和截图使用，与真实模式分开

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.StatusPage` 做欢迎页和锁定页，主操作用 `pill` + `suggested-action` 按钮
- `Adw.Dialog` + `Adw.PasswordEntryRow` 做解锁和设密码，错误用 `Adw.EntryRow` 的 `error` 样式加文字说明
- `Adw.AlertDialog` 做无法撤销的确认（如转换加密）
- `Gtk.Application` 的 `screensaver-active` 属性或门户检测锁屏
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 在 GNOME Wayland 实机上按门户验收文档逐项通过：取消、选择虚构目录、保存、独立重开
- 解锁失败的提示与 Qt 版一致，不泄露是否存在资料
- 锁定后用 Orca 和键盘都读不到旧内容

## 依赖 / Depends on

- 无，是其他功能包接真实数据的基础 / None; foundation for real data

## 不要碰 / Out of bounds

- 不改资料库格式和 `vaultcrypt.py` 加密实现；不改 Qt 的 `storage.py`
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/storage.py`（IdleLock、StorageActions）、`gui/vault_dialogs.py`（UnlockDialog、NewPasswordDialog）
