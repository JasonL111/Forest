# Apple HIG 改造交接

## 目标与已定的决定（JL）
- 优先级：安全 > 美学全面遵循 Apple HIG（桌面端以 macOS 章节为准）> 功能。
- 最后合成一个 PR，每个区域一个提交，由 JL 合并。
- 界面字体保留 JetBrains Mono，其余都按 HIG。
- 英文按钮、菜单和标题用 Title Case；品牌写作 "Forest"；口令统一改为"密码"。

## 分支与提交（claude/project-thread-iukdif）
- ebf7e39：共用基础，包括焦点环、列表选中、Stepper、字段标签，以及 DEVELOPMENT.md 里的「Forest 的共用规则」。测试通过。
- 61ccee1：theme.py 末尾为每个区域预留一段样式（`/* hig:<区域> */`）。
- 2995775：七个区域各改了一半的代码（WIP），未经审阅，测试跑不通。

## 测试为什么失败
model_page.py 调用了 `ModelController.errors`，但 llm_control.py 里可能还没有这个属性。settings_window.py 也只写了一部分。先跑 `QT_QPA_PLATFORM=offscreen python -m pytest -q -x` 定位问题。

## 各区域剩下的工作（逐条对照 docs/hig/audit.md）
- dialogs：密码输入框本地化并允许重试；confirm() 的默认按钮放在末尾，取消按钮不设为默认；英文按钮被截断的问题。
- main-window：标准菜单栏（编辑/显示/窗口/帮助）、删除后可撤销、720 px 宽度下的布局、「设置…」（Ctrl+,）指向 SettingsWindow。
- today：720 px 布局、层级、无障碍名称。
- person：720 px 布局、字段标签、删除流程。
- settings-model：完成统一的设置窗口 settings_window.py，并补上 ctl.errors。
- assistant-capture：未发送的文字不能静默丢失、键盘操作。速记归档建议面板归另一个线程，不要改。
- import：写入时显示进度，安全时才能取消，不能卡住界面。
- 每个区域都有新测试文件 tests/test_hig_<区域>.py，部分已经写了一半。

## 资料
- 审计结果：docs/hig/audit.md（约 95 条，每条附 HIG 引文和文件行号）。
- 实施说明：docs/hig/implement-brief.md（文件归属和工作规则）。
- 截图要求：中英文 × 浅色/深色，布局相关的再加 720 px，只用 tests/fixtures/library 里的虚构数据。
