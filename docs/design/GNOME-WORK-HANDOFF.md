# Forest GNOME：给 GPT Work 的交接

交接时间：2026-12-19 02:24（美东）。原团队已暂停，本文是工作交接，不是发版说明。

## 从哪接手

- 草稿 [PR #81](https://github.com/JasonL111/Forest/pull/81)，分支 `work/gnome-native`。最后一个经验证的代码提交是 [01575369](https://github.com/JasonL111/Forest/commit/01575369e6938f873e4c0b20d12a3d87a3c6b7e53179b977282c8fcd2cba7ad8)。本交接是额外的文档提交。开工先刷新 `main` 和 PR，保留现有工作；不要默认合并或发布。
- Linux 继续使用 GTK 4/libadwaita，依照 [GNOME HIG](https://developer.gnome.org/hig/) 以 GNOME Circle 水准为目标，不代表已达标。[Forest 跨平台设计规范](FOREST-DESIGN-SYSTEM.md) 约束共同品牌、术语与交互；本轮不启动 Android/Windows 开发。
- 当前交付物是可检查的**原生预览**，不能替代现有 Linux 版。原有 Qt 版仍是对照基准。

## 已验收及证据边界

| 项目 | 已验证 | 没有证明什么 |
| --- | --- | --- |
| 最新代码的 [GTK 检查](https://github.com/JasonL111/Forest/actions/runs/50459182614) 与 [常规回归](https://github.com/JasonL111/Forest/actions/runs/50459182595) | 都通过；430px/150% 资料、阅读/编辑、速记和长助手结果；设置键盘可达，完整语言名在可滚动示例行中。 | 下拉内仍可缩写，完整名称不在首屏；Xvfb 不是实机。 |
| 临时加密库 | 使用现有后端和虚构资料跑通 GTK 读写、重开、锁库；未保存编辑不会写入。 | 没有通过真实桌面文件授权打开正式库。 |
| [独立 x86_64 Flatpak 验收](https://github.com/JasonL111/Forest/actions/runs/50454050149) | 独立预览 ID 构建安装、导出的启动器/图标/应用信息、现有 Wayland-only 权限通过。 | 该结果来自单独验收提交，不是最新 PR 构建、GNOME Shell 交互或已发布安装包。 |
| 助手/速记 | 助手的四种模式、显式引用、返回和锁库使用虚构样例；Qt-free 助手会话的模拟传输已有单测。速记仍是固定建议预览。 | 模拟边界尚未接进 GTK 主流程；未接真实模型或录音，没有自动写入。 |

[较早的 150% 中文资料页实图](https://github.com/JasonL111/Forest/actions/runs/50458281863/artifacts/17297915949)显示长机构名和底部导航完整显示。[最新 GTK 图集](https://github.com/JasonL111/Forest/actions/runs/50459182614/artifacts/17297862151)为虚拟显示器渲染。不要把 CI 或截图当作真实 Wayland、文件门户、Orca 或真实设备验收。

## 独立保存的未并入工作

以下各从 `01575369` 分出。只按需要挑选，**不要一次合入**，也不要因有提交就算已通过测试。

| 检查点 | 状态和建议 |
| --- | --- |
| [今日大字体测试](https://github.com/JasonL111/Forest/tree/work/gnome-handoff-wip-today)，`a2c8292` | 专项烟测增加 430px/150% 下长中英文、行宽和键盘路由。语法通过，真实 GTK 及焦点未验证。 |
| [助手模拟传输接线](https://github.com/JasonL111/Forest/tree/work/gnome-handoff-wip-assistant)，`947b09b` | 将现有 GTK 示例接至独立会话，只有虚构传输。语法及局部模拟通过；GTK 锁库与迟到输出待验。不要替换为正式模型前先放松权限。 |
| [速记整行单次切换测试](https://github.com/JasonL111/Forest/tree/work/gnome-handoff-wip-capture)，`9d91bd3` | 源码确认原生整行已经支持切换。只增加原生行与复选框各切换一次的测试；语法通过，GTK 未验证，产品代码没改。 |

## 建议工作顺序

1. **先盘点替换差距。** 对照当前 `main` 按联系人/资料/笔记、今日、助手、速记、设置、资料库列出已接/示例/缺失/需实机，带上源码和验收依据。分开审阅三条检查点，避免无审查合并。
2. **最先处理真实桌面与资料库。** 在独立 GNOME Wayland 测试会话，用[预览包与试跑说明](../../flatpak/README-GNOME-PREVIEW.md)及 `flatpak/gnome-preview-wayland-qa.py`，验证用虚构目录的取消、选择和锁库，复核键盘、高对比及 Orca。[文件门户到加密库验收](../../flatpak/GNOME-PORTAL-LIBRARY-ACCEPTANCE.md)记录必须实际证明的授权目录、保存和独立重开。授权返回的路径本身不能当成对后续读写的证明；失败时不回退到普通路径、不打开正式库、不加宽权限。
3. **并行恢复现有功能，不扩功能范围。** 检查原有本地模型与录音的接入和隔离；用虚构输入先验证取消、锁库和迟到结果，未验证前保留示例标识。不动稳定版、不发布，CI 尽量用现有流程。
