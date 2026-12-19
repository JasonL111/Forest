# G14 界面对照与逐页自评

本轮接续 [#99](https://github.com/JasonL111/Forest/pull/99)，以 [main 的 bb10540](https://github.com/JasonL111/Forest/commit/bb10540) 和[维护者已定的 D1–D6](14-hig-checklist.md) 为准。下表的每个页面名都能打开一张大图。建议先看[笔记编辑](14-hig-review/contacts-edit.webp)、[关闭确认](14-hig-review/contacts-close-alert.webp)、[搜索无结果](14-hig-review/contacts-search-empty.webp)与[助手运行中](14-hig-review/assistant-running.webp)。

**全部画面均来自 Xvfb。** 每张组图从左到右是 960×680、360×640、360×294，每组左侧为修改前，右侧为修改后。每行右下角附同语言、配色、字号下的参照应用。前四行英文，后四行中文，各按浅色 100%、浅色 150%、深色 100%、深色 150% 排列。请在原图上放大看文字和按钮。宽窗取景等比缩小，弹出菜单包含独立窗口，边缘黑色区域是 X11 桌面。快捷键窗口按实际尺寸收录。

同一环境的完整对照包括 [GNOME 通讯录 48.0](14-hig-review/contacts.webp)、[GNOME 文本编辑器 48.3](14-hig-review/text-editor.webp)、[GNOME 日历 48.1](14-hig-review/calendar.webp)。三张图各含 24 个组合。通讯录使用空地址簿，编辑器输入虚构短文，日历未接入个人账户。参照的是窗口结构、字号、内容密度和控件层次。没有等价业务页面时，图中也没有模拟参照应用的操作。另附 [Forest 高对比和绿色强调色](14-hig-review/high-contrast.webp)（360×640、英文、150%）。

## 联系人

依据 [Header Bars](https://developer.gnome.org/hig/patterns/containers/header-bars.html)、[Sidebars](https://developer.gnome.org/hig/patterns/nav/sidebars.html)、[Search](https://developer.gnome.org/hig/patterns/nav/search.html)、[Boxed Lists](https://developer.gnome.org/hig/patterns/containers/boxed-lists.html) 和 [Dialogs](https://developer.gnome.org/hig/patterns/feedback/dialogs.html)。

| 页面与对照 | 与通讯录、文本编辑器相比 |
| --- | --- |
| [列表与未选择状态](14-hig-review/contacts-start.webp) | 原来全局栏挤占一行，现在搜索常驻、菜单在侧栏，36 像素头像与姓名和职务两行对齐。 |
| [空库](14-hig-review/contacts-empty.webp) | 通讯录有添加入口，Forest 也在可写资料库中提供新建按钮，图中的只读示例不提供写入操作。 |
| [读取失败](14-hig-review/contacts-error.webp) | 空库和故障原本容易混淆，现在故障页明确说明重新打开资料库，短窗仍保留恢复步骤。 |
| [搜索无结果](14-hig-review/contacts-search-empty.webp) | 避免两栏都报无结果，保留当前详情，最矮窗口也能直接按「清除搜索」。 |
| [笔记](14-hig-review/contacts-notes.webp) | 正文比文本编辑器多一段身份信息，姓名、分段控件和正文沿同一左边线，长文限制行宽。 |
| [资料](14-hig-review/contacts-profile.webp) | 自绘标签换成 property 行后更接近通讯录的分组节奏，值仍可选择复制，窄窗长值自然换行。 |
| [编辑](14-hig-review/contacts-edit.webp) | 原先返回、菜单和分区抢占编辑空间，现在只留取消、标题和保存，侧栏不可操作，保留明确写入资料库的步骤。 |
| [关闭前保存](14-hig-review/contacts-close-alert.webp) | 按文本编辑器的保存优先顺序提供三种选择，在短窗把放弃独立成行，避免英文操作名被省略。 |
| [取消编辑](14-hig-review/contacts-discard-alert.webp) | 与关闭前的保存选择分开，主动取消编辑只问是否放弃，取消为默认项，Esc 保留草稿。 |
| [锁定](14-hig-review/contacts-locked.webp) | 通讯录没有对应的加密锁页，Forest 延用原生占位页的单一焦点，隐藏联系人、导航和底栏，真实库回到解锁入口。 |

## 今日

依据 [Placeholders](https://developer.gnome.org/hig/patterns/feedback/placeholders.html)、[Typography](https://developer.gnome.org/hig/guidelines/typography.html) 和 [Boxed Lists](https://developer.gnome.org/hig/patterns/containers/boxed-lists.html)。

| 页面与对照 | 与日历相比 |
| --- | --- |
| [日程](14-hig-review/today.webp) | 保留按行动分组的议程，日期、标题和人物的层次清晰，长事项换行，中文相对日期不混用英文。 |
| [暂无安排](14-hig-review/today-empty.webp) | 比日历的空日程多一个查找联系人的入口，短窗收起重复说明后按钮可完整显示。 |
| [无法读取](14-hig-review/today-error.webp) | 日期列表不再承载错误说明，原生状态页保留恢复方法，避免把故障误读为今天无事。 |

## 助手与速记

依据 [Browsing](https://developer.gnome.org/hig/patterns/nav/browsing.html)、[Buttons](https://developer.gnome.org/hig/patterns/controls/buttons.html)、[Spinners](https://developer.gnome.org/hig/patterns/feedback/spinners.html) 和 [Checkboxes](https://developer.gnome.org/hig/patterns/controls/checkboxes.html)。

| 页面与对照 | 与文本编辑器相比 |
| --- | --- |
| [助手输入](14-hig-review/assistant.webp) | 比纯文本编辑多模式和引用，统一页标题与辅助说明，移除引用用扁平按钮，运行是唯一强调操作。 |
| [人物问答缺引用](14-hig-review/assistant-missing-reference.webp) | 在操作前说明需要选人并禁用运行，去掉尝试提交后才出现的重复错误。 |
| [运行中](14-hig-review/assistant-running.webp) | 滚动输入区曾会带走进度提示，现在转圈、状态与停止固定在一起，低窗也能中断。 |
| [回复](14-hig-review/assistant-result.webp) | 结果有自己的标题栏和返回入口，长回复无须翻到底，返回后焦点回到输入框。 |
| [空草稿](14-hig-review/capture-empty.webp) | 比编辑器多示例入口，置于输入区旁并保留用途说明，避免暗示已录音或写入。 |
| [已有草稿](14-hig-review/capture.webp) | 有内容后隐藏载入示例，消除看起来像说明的灰色操作，保留查看建议。 |
| [审阅建议](14-hig-review/capture-review.webp) | 审阅是独立子页，人物、建议与原文分层排列，整行可勾选，返回后草稿仍在。 |

## 系统操作与设置

依据 [Menus](https://developer.gnome.org/hig/patterns/controls/menus.html)、[Keyboard](https://developer.gnome.org/hig/guidelines/keyboard.html)、[Writing Style](https://developer.gnome.org/hig/guidelines/writing-style.html)、[Adaptive](https://developer.gnome.org/hig/guidelines/adaptive.html) 和 [Accessibility](https://developer.gnome.org/hig/guidelines/accessibility.html)。

| 页面与对照 | 与三款应用相比 |
| --- | --- |
| [主菜单](14-hig-review/menu.webp) | 按通讯录的位置保留唯一顶层菜单，资料库动作与标准设置、快捷键和关于分组，次级页不重复。 |
| [常规设置](14-hig-review/preferences.webp) | 沿用与日历相同的原生设置布局，检查了当前语言值在窄窗单独占行，未用固定宽度挤压选择器。 |
| [提醒设置](14-hig-review/preferences-reminders.webp) | 提前天数与日历的时间设置一样用数字控件，说明放在组内，短窗通过滚动到达后续内容。 |
| [隐私设置](14-hig-review/preferences-privacy.webp) | 比日历多本地文件信任和卸载说明，原生分组区分两种操作，窄窗说明自然换行。 |
| [快捷键](14-hig-review/shortcuts.webp) | 按文本编辑器的使用场景分组，补齐编辑和返回等按键，真实资料库才列出对应的写入与管理命令。 |
| [关于](14-hig-review/about.webp) | 与通讯录一样交给原生关于对话框处理长内容和下钻页，未修改应用图标。 |

## 复验与边界

- Debian 13，GTK 4.18.6，libadwaita 1.7.6，Cantarell 11，X11、cairo、仅关闭按钮。宽度断点采用 850sp，150% 时 960 像素窗口也会折叠。最小高度下长正文、设置和关于页通过纵向滚动阅读。
- 使用同一版 [gnome_hig_capture.py](../../tests/gnome_hig_capture.py) 和虚构数据驱动前后版本，每侧 26 × 3 × 2 × 2 × 2 共 624 张 PNG。组图使用 WebP，保留每个窗口的完整取景。示例矩阵没有覆盖其他工作包的全部导入、解锁和模型对话框。真实资料库操作另用一次性测试库跑烟测。
- [键盘测试](../../tests/gnome_hig_keyboard.py) 在 Xvfb 输入真实按键，覆盖直接搜索、返回焦点、编辑保护、保存失败重试、F10、结果页返回和锁定。未保存的笔记不会自动写入。
- 另通过 AT-SPI 抽查中英文联系人、资料、锁定、今日空状态、助手与速记审阅。修正原生行关系覆盖说明的问题后，可读到姓名与职务、资料值、模式提示及每条建议的人名和来源，锁定后的树中不再出现示例姓名。仍需听 Orca 的实际输出。
- **请在真机复核** GNOME Wayland 下的窗口按钮与圆角、125% 或 150% 分数缩放、触控返回与输入法候选窗，以及 Orca 在切页、取消、保存失败和锁库时的焦点与朗读。Xvfb 在 360 像素窗报告底部面板请求 360、可用 350，部分大字号测量也有 GtkLabel 警告。优先核对设置底部面板、菜单边缘和快捷键页。高对比与绿色强调色通过 libadwaita 调试环境模拟，仍需检查真实系统切换。

在装有相应语言包、GI、GTK、libadwaita、Xvfb、D-Bus、ImageMagick 和项目依赖的环境中，从仓库根目录重拍当前版本。比较基线时，将相同的截图脚本放入基线工作树并改用另一输出目录。

```sh
export PYTHONPATH=src GSK_RENDERER=cairo GDK_BACKEND=x11 GSETTINGS_BACKEND=memory
export FOREST_GNOME_SCREENSHOT_DIR=shots
for lang in zh en; do
  for scheme in light dark; do
    for scale in 1 1.5; do
      FOREST_HIG_LANG=$lang FOREST_HIG_SCHEME=$scheme FOREST_HIG_TEXT_SCALE=$scale \
        xvfb-run -a dbus-run-session -- python3 -B tests/gnome_hig_capture.py
    done
  done
done
```
