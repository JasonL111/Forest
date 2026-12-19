# G08 跟进：承诺、推迟、写邮件与今日操作 / Follow-ups: promises, postpone, mail, Today actions

> Bring the follow-up features to GNOME: promises with ticks, postponing reminders, composing mail through the email portal, and acting on Today rows.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 承诺（待办）：添加、勾选完成、删除（撤销 toast）
- 推迟提醒：选新日期
- 写邮件：经 `org.freedesktop.portal.Email` 打开系统邮件程序，不自己发信
- 今日页每行的操作：完成、推迟、打开联系人；Today 改读真实资料库

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 勾选用 `Gtk.CheckButton` 作为 `Adw.ActionRow` 前缀
- 推迟用 `Gtk.Calendar` 弹出框
- 邮件用 `Gtk.UriLauncher`（mailto）或 Email 门户
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 今日页操作后不做额外的无声修改
- 邮件门户不可用时给出清楚的替代说明

## 依赖 / Depends on

- 01；与 07 可并行，最后合并时注意联系人页冲突 / 01; parallel with 07

## 不要碰 / Out of bounds

- 不改提醒算法 `reminders.py`、`today.py`
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/promises.py`、`gui/dialogs.py`（PostponeDialog、MailDialog）、`gui/mailer.py`、`gui/today_view.py`
