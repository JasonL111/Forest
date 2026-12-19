# G07 联系人动态：记一次互动、往来 / Interactions and exchanges

> Log interactions and exchanges (gifts given and received) on a contact, and show them in the contact view.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 记一次互动（日期、方式、备注），更新最后联系时间
- 往来：收礼、送礼及其他，金额、日期、备注；列表展示和编辑、删除（撤销 toast）
- 联系人页上的展示位置与笔记、资料并列或分组，按设计规范决定

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.Dialog` + `Adw.EntryRow` / `Adw.ComboRow` / `Adw.SpinRow`
- 列表用 `boxed-list`，行用 `Adw.ActionRow` 带后缀菜单按钮
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 往来类型不只靠颜色区分
- 窄窗下金额与日期不错列

## 依赖 / Depends on

- 01、05（共用资料页结构）/ 01 and 05

## 不要碰 / Out of bounds

- 不改往来数据格式
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/dialogs.py`（ContactDialog、ExchangeDialog）、`gui/exchanges.py`
