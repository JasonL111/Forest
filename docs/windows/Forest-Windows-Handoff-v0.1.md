# Windows 交接记录 01 · Linux 基线与待决项

2026-12-16，Windows 指挥审阅。仅记录 Windows 判断，无权更新 Android 的 L01/L02 状态。未执行 Linux 或 Windows 构建。以下时间均为 UTC。

**W0** = [f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b](https://github.com/JasonL111/Forest/tree/f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)，取自 main。Android 计划 B0 等于 #61 的合并提交。[B0 到 W0](https://github.com/JasonL111/Forest/compare/b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b) 仅增加 Android 两份规划文件并改动 .gitignore，未改运行代码。两份 Android 文档用于比较任务治理、质量证据和互操作目标。不能用其任务状态推断主线进度。

## 合并判定

逐个读取 PR 的 merged、base 和 merge_commit_sha，再将合并提交与 W0 比较，六项均 merged=true、目标 main、behind_by=0。下表链接可复核祖先关系。编号按内容匹配，未收到另一个指定 SHA。

|关联|PR|合入时间|合并提交与 W0 的差异|结论|
|---|---|---|---|---|
|L01|[#57](https://github.com/JasonL111/Forest/pull/57)|2026-12-16T02:55:31Z|[bd21515cb0da](https://github.com/JasonL111/Forest/compare/bd21515cb0dad316ff475ee69667fb7bbf81e98ca54e90314f8dca3dfcd79807...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|HIG 全产品规则|
|L01|[#58](https://github.com/JasonL111/Forest/pull/58)|2026-12-16T02:55:14Z|[28a77dfc5167](https://github.com/JasonL111/Forest/compare/28a77dfc516759c1415fe86189bbb4e2a9811641c297fa32c15f69cdb6b29ca5...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|导航、排版、焦点和交互状态|
|L01|[#60](https://github.com/JasonL111/Forest/pull/60)|2026-12-16T05:56:27Z|[8be908614413](https://github.com/JasonL111/Forest/compare/8be90861441310e8ee297a133945194912844d3d0e57e699a6ba2c7fe7580bb7...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|窄窗、任务和联系人层级|
|L02 相关|[#55](https://github.com/JasonL111/Forest/pull/55)|2026-12-15T22:06:00Z|[3dbda710583b](https://github.com/JasonL111/Forest/compare/3dbda710583bdd3c5e59d5de4bcc7920680d1dae6706e865f6c9fa58928cd5e7...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|文本速记初版|
|L02 相关|[#56](https://github.com/JasonL111/Forest/pull/56)|2026-12-16T02:55:16Z|[8fd1f07816d6](https://github.com/JasonL111/Forest/compare/8fd1f07816d6e26bd2f3919082739fdac1f3362185fb9f48fb070eb3e3336169...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|混写和多人物核对|
|L02 相关|[#61](https://github.com/JasonL111/Forest/pull/61)|2026-12-16T07:50:23Z|[b7a1e533c102](https://github.com/JasonL111/Forest/compare/b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437...f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|逐条拒绝、逐卡写入说明|

**L01 已合入，Windows 视觉验收仍待执行。** 依照 [AGENTS.md](../../AGENTS.md)、[开发说明](../DEVELOPMENT.md)、[主题](../../src/forest/gui/theme.py) 和实际页面核对。#58 作者报告 offscreen 检查，#60 作者报告部分 GUI 和模型测试未完成，#61 仍改动速记与主题。未独立复跑、未取得 W0 对应的工作流运行证明，亦未逐张复核截图。WD01、WD03、WQ03 需在实际 Windows 检查字体、选中与焦点、窄窗和读屏。若另有未列出的 L01 批次，按新 SHA 单独比对。

**L02 未确认整组合入，语音阻塞。** [模型预设](../../src/forest/llm/presets.py) 有 Gemma 4 12B QAT、E4B QAT。[使用说明](../USER-GUIDE.md) 和 [页面](../../src/forest/gui/capture_page.py) 支持文本输入。[开发说明的速记章节](../DEVELOPMENT.md#速记) 明确当前无音频采集或音频依赖。检索主线提交和 PR 未取得对应语音合并记录。不能据此断言其他分支没有工作。#61 的逐项校验取代早期整人拒绝语义。WX04 按 #61 验证，WX05 等待麦克风到转写、模型来源与许可、授权、取消、缓存清理和真机证据。禁止把模型名称当作语音完成证明。

## 下次交接

1. WP01 在开工前、每次集成前和 RC 前记录 main 新 SHA，比较 W0、上次接收点和新提交。查直接提交、合并、squash、回退和实际代码。对 L02 查音频依赖、入口、推理参数、日志、临时文件、锁屏、崩溃与测试。仅有截图或 PR 标题不解除阻塞。
2. 仅 UI 变化重开 WD、受影响 WU、WQ03。仅音频变化重开 WX 与权限检查。涉及 vault、归档、业务、权限、共用依赖或发布链则暂停对应下游，撤回旧证据，重跑 WF、WQ 和签名候选测试。未能界定影响时停止发布。L02 未合入且证实核心完全不包含该能力时可单独审查核心。
3. Windows 交接单存 docs/windows/handoff/，列来源 SHA、目标 SHA、PR、原值和新值、受影响任务、虚构样本摘要、预期与实测、未测项、复验责任人、裁决及日期。提交共享规范提案只写本目录。由用户决定公共变动，Android 指挥独立接收。禁止代改其登记表。
4. 建议跨端共同确认正式参数样本集、名称冲突拒绝语义、交换包排除项、首版互测版本及共享标签发布方式。Android 未有可测构建时仅记录规格对照，三端互通声明保持阻塞。不得以 Windows 自测替代 Android 回读。

依据还包括 [安全设计](../SECURITY-MODEL.md)、[Android 计划](../android/Forest-Android-Plan-v0.1.md) 和 [Android 登记表](../android/Forest-Android-Tasks-v0.1.csv)。相对链接随所在分支更新，审计时以 W0 树为准。
