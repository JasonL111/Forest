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

## 第一阶段 / Stage one

- 已解锁窗口在页面往返及退出审阅时恢复未完成的草稿。锁库、切库或关闭会清除内存；不在设置或磁盘写入草稿。现有 Qt 版也没有跨重启草稿存储，只有清空后撤销。跨重启恢复尚未实现：当前资料库没有独立的受支持草稿存储接口。
- 审阅要求逐条选择和明确确认，使用原有证据验证与批量写入；只处理现有联系人，不默许新增联系人或删除字段。已选变更与其他未保存的修改不能重叠写入。未选项目不会写入。
- 听写界面和录音状态使用现有 `mic.Recording`，只有已注入本机转写提供者才能打开话筒。关闭录音流后才能转写；离开、锁库和取消丢弃迟到结果。取消在录音线程中处理，当前设备读取结束后关闭流并擦除缓存；还需要实机验证停麦和设备断开的行为。
- #96 尚未接入：正常 GNOME 窗口不会开启麦克风或生成整理建议。预览仍明确标注示例。
- GNOME HIG：[Feedback](https://developer.gnome.org/hig/patterns/feedback/)、[Keyboard](https://developer.gnome.org/hig/guidelines/keyboard.html)、[Accessibility](https://developer.gnome.org/hig/guidelines/accessibility.html)。测试用虚构资料和替身麦克风；实际 GNOME Wayland、Orca 输出、真实麦克风、完整 360px/150% 与主题矩阵仍待验证。

## G11 接线 / G11 integration

- 「整理建议」调用 #96 的 `LocalTurn`。只传速记原文、原文确实提到的现有姓名/别名和临时 ID，不发送人物笔记。模型输出使用 JSON，对现有联系人 ID 及原文证据再次核对；联系人版本变化、锁库、切换视图或停止会拒绝旧结果。逐条选中并确认才触发原生批量写入。
- #96 的公共调用接口只支持文本推理。现有 `LlamaTranscriber` 需要已加载并校验语音组件的本地沙箱进程；G11 的 `LocalTurn` 既不提供音频会话，也不开放进程供外部使用。GNOME 正式听写入口因此禁用，不打开麦克风。需要 G11 增加一个支持检查已校验语音组件、共享沙箱进程时隙、受取消控制的本机转写接口，再把它接入 G12 的录音生命周期。替身转写不算生产听写已完成。
- 草稿仍只在本次解锁期间恢复，不跨关闭或重启。不以设置或明文文件存储敏感速记。
- 模型接口合同用虚构资料和替身生成流验证。真机模型、持续录音、GNOME Wayland、Orca 逐控件、360px/150% 中英及主题矩阵未验收。
