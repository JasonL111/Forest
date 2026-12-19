# Forest GNOME 移植：工作包总览 / GNOME port work packages

目标：Linux 版用 GTK 4 + libadwaita 达到 GNOME Circle 水准，看起来、用起来都像 GNOME 官方应用。这是目标，不代表已达标；提交 Flathub 或 GNOME Circle 由维护者决定，不在这些工作包里。

基线：`main`（原生预览 PR #81 及交接检查点 #83、#84 已合入）。每个功能一个分支 `gnome/NN-slug`、一个草稿 PR，目标分支都是 `main`。每个 PR 起初只有本包的说明文件 `docs/gnome-port/NN-slug.md`，实现在同一分支上继续提交。

背景：[交接说明](../design/GNOME-WORK-HANDOFF.md)、[跨平台设计规范](../design/FOREST-DESIGN-SYSTEM.md)、[预览说明](../hig/GNOME-PREVIEW.md)。

## 工作包 / Packages

| 包 | PR / 分支 | 内容 | 依赖 |
| --- | --- | --- | --- |
| G01 | `gnome/01-library` | 资料库：通过文件门户打开、新建、解锁与锁定 | 无，是其他功能包接真实数据的基础 |
| G02 | `gnome/02-i18n` | 界面文字翻译：联系人、助手、速记三页走 tr() | 无；建议最先合入，因为它改动 window.py 的大部分字符串 |
| G03 | `gnome/03-icons` | 应用图标与符号图标 | 无 |
| G04 | `gnome/04-about-shortcuts` | 关于窗口、快捷键窗口与主菜单 | 软依赖 02（翻译）和 03（关于窗口里的应用图标） |
| G05 | `gnome/05-profile-editing` | 资料编辑：字段、重要日期、头像与撤销 | 01（真实保存）；开发时可先对接虚构示例库 |
| G06 | `gnome/06-contact-lifecycle` | 新建联系人、移到回收站与回收站 | 01、02 |
| G07 | `gnome/07-contact-activity` | 联系人动态：记一次互动、往来 | 01、05（共用资料页结构） |
| G08 | `gnome/08-follow-ups` | 跟进：承诺、推迟、写邮件与今日操作 | 01；与 07 可并行，最后合并时注意联系人页冲突 |
| G09 | `gnome/09-import-export` | 导入通讯录与加密副本导入导出 | 01 |
| G10 | `gnome/10-preferences` | 完整设置 | 01（设置存放位置）、02（语言） |
| G11 | `gnome/11-assistant-model` | 助手接入本地模型与模型管理 | 01；模型设置页依赖 10 |
| G12 | `gnome/12-capture-dictation` | 速记接入真实流程与听写 | 01、11（共用模型控制） |
| G13 | `gnome/13-flatpak` | Flatpak 正式清单与应用信息 | 03（图标）、04（版本说明）；可以先做 dri 和 lint |
| G14 | `gnome/14-hig-polish` | GNOME HIG 细节打磨与自适应 | 05–08 大体完成后做；可以先出审查清单 |
| G15 | `gnome/15-acceptance` | GNOME Wayland 实机与 Orca 验收 | 01–14 |
| G16 | `gnome/16-default-launcher` | 切换 Linux 默认界面为 GNOME 版 | 15，以及维护者的决定 |

## 建议顺序 / Order

1. **第一批，可同时开工**：G01 资料库、G02 翻译、G03 图标、G13 Flatpak（先做 GPU 和 lint）、G14 先出审查清单。G02 改动 `window.py` 大部分字符串，建议最先合入，其他包随后 rebase。
2. **第二批，G01/G02 合入后**：G04 关于与快捷键、G05 资料编辑、G06 新建与回收站、G09 导入导出、G10 完整设置，彼此可并行。
3. **第三批**：G07 联系人动态（在 G05 之后）、G08 跟进（与 G07 并行；今日页改动先等 PR #82 处理完）、G11 助手接模型（模型设置页在 G10 之后）、G12 速记与听写（在 G11 之后）、G14 按清单打磨。
4. **最后**：G15 实机与 Orca 验收，然后 G16 切换默认界面（需要维护者决定）。

## 共用完成标准 / Definition of done

所有功能包共用的完成标准 / Shared definition of done:

1. **翻译**：所有可见文字、无障碍名称、提示和 toast 都走 `tr()`（中文源串），`src/forest/i18n/en.py` 补英文，`tests/test_i18n.py` 通过。
2. **键盘**：Tab 顺序与视觉一致，焦点可见；Esc 取消，Enter 执行默认操作；新命令有快捷键并列进快捷键窗口。
3. **Orca**：每个控件有名称和角色；状态变化（运行中、完成、失败、锁定）有播报，但不抢焦点。
4. **自适应**：宽窗和 360px 窄窗（GNOME 手机最小 360×294）都可用；150% 大字体下中英文不截断、不错列。
5. **外观**：浅色、深色、高对比都检查；强调色跟随系统；只用 libadwaita 样式类，不写硬编码颜色的 CSS。
6. **隐私与安全**：锁库后所有视图（含隐藏页、草稿、迟到的异步结果）清空；不新增 Flatpak 权限、不联网、不放宽沙箱；未经验证的功能保留「示例」标识。
7. **范围**：不改 Qt 版（`src/forest/gui/**`）、资料库格式和加密实现；只改本包范围内的文件，别的包的问题写进 PR 留言。
8. **测试与证据**：在 `tests/gnome_*.py` 补烟测并进 GNOME preview CI；PR 里写明依据的 GNOME HIG 章节、实际验证结果、未验证项（Xvfb 截图不等于 Wayland 实机验收）。

## 规范冲突提醒 / Note on guidelines

`AGENTS.md` 和 `docs/DEVELOPMENT.md` 目前要求界面遵循 Apple HIG，那是针对 Qt 版写的。GNOME 版（`src/forest/gnome/**`）以 GNOME HIG 为准；是否在这两个文件里加入 GNOME 部分，由维护者在 G16 或单独改动中决定。

## CI

本 PR 把 `.github/workflows/gnome-preview.yml` 的触发条件从只跑 `work/gnome-native` 改为跑 `main`、`gnome/**` 分支和涉及 GNOME 代码的 PR，否则各工作包的 GTK 烟测不会运行。
