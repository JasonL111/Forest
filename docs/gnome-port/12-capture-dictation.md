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

## 实现与验证 / Implementation and verification

- 草稿仅在同一次解锁期间恢复。返回草稿或重新进入速记页可以继续编辑，锁库、换库或关闭会清除草稿、撤销记录与审阅内容。遵循安全模型，不把草稿写入设置、临时文件或资料库。
- 「整理建议」通过 G11 的 `LocalTurn` 发送草稿、命中的姓名或别名及临时编号，不发送联系人笔记。按现有联系人、原文证据和版本筛选建议，不新增联系人或删除字段。逐条勾选并明确确认后才批量写入，部分写入保留草稿。Ctrl+Enter 整理或确认，Esc 取消或返回。
- Ctrl+D 或「准备听写」检查模型及语音组件、沙箱和本地音频能力。与 G11 共用进程时隙。就绪后 60 秒内再次按 Ctrl+D 或点「听写」才开麦，再按一次完成。录音流关闭后才转写。离页、锁库、关闭和取消会停止会话并忽略迟到的结果。没有资料库的示例模式不启用模型或麦克风。
- `tests/test_gnome_capture*.py` 检查证据、批量写入、取消、组件校验及本地 socket 协议。`tests/gnome_capture_keyboard.py` 覆盖 GTK 键盘、审阅、窄窗和替身录音生命周期。替身不验证实际模型效果或物理设备。
- #105 将录音改为可中断的 libpulse 非阻塞读取。取消、离页和锁库时，停止事件唤醒等待，录音线程先释放音频流再通知页面。已在持续供音、空闲与挂起的虚拟音源下验证关流和清零。GNOME Flatpak 仅外层应用获得 PulseAudio 访问权限，模型子沙箱保持隔离。
- 在 GNOME Flatpak 中通过 `forest-gnome-library` 进入测试资料库。听写要求本机已有受支持的预设模型和匹配的语音组件。不会自动下载模型或语音组件。
- GNOME HIG 参考 [Keyboard](https://developer.gnome.org/hig/guidelines/keyboard.html)、[Accessibility](https://developer.gnome.org/hig/guidelines/accessibility.html)、[Check Boxes](https://developer.gnome.org/hig/patterns/controls/checkboxes.html)、[Banners](https://developer.gnome.org/hig/patterns/feedback/banners.html) 和 [Toasts](https://developer.gnome.org/hig/patterns/feedback/toasts.html)。
