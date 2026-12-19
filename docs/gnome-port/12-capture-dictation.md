# G12 速记接入真实流程与听写 / Capture with real suggestions and dictation

> Make Capture file real suggestions after explicit confirmation, recover unfinished drafts, and support dictation with the microphone only while dictating.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 草稿 → 模型整理建议 → 用户逐条选择 → 确认写入；未确认不写
- 恢复上次未完成的速记
- 听写：只在听写期间打开麦克风，完成或取消即关闭
- 模型或麦克风不可用时不伪装可用

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 建议用 `boxed-list` 分组，行带 `Gtk.CheckButton`
- 听写状态用 `Adw.Banner` 或头部栏按钮的状态与文字，不只靠图标
- 确认写入后用 toast 报告结果
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 麦克风权限只在 Flatpak 清单里已有的范围内（见 13），不新增
- 听写过程中锁库会立刻停止录音并清空

## 依赖 / Depends on

- 01、11（共用模型控制）/ 01 and 11

## 不要碰 / Out of bounds

- 不改 `capture.py`、`mic.py` 的处理逻辑
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/capture_page.py`、`mic.py`
