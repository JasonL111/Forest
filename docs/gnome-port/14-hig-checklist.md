# G14 审查清单：逐页对照 GNOME HIG / Page-by-page GNOME HIG review

状态：审查清单，**尚未打磨**。本文只列问题和改法，不改界面代码；打磨等 G05–G08 大体合入后在本分支继续做（见 [14-hig-polish.md](14-hig-polish.md)）。

基线：`main` 上的 GNOME 预览（`src/forest/gnome/**`，PR #81、#83、#84 合入后）。依据：[GNOME HIG](https://developer.gnome.org/hig/)。对照对象：同一台虚拟显示器上运行的 GNOME 通讯录 46、文本编辑器 46、日历 46（Ubuntu 24.04 软件源，与 CI 同为 libadwaita 1.5）。

## 怎么读这份清单

- 每条写「现状 → 对照 → 依据 → 改法」，后面的标签说明谁来处理：
  - **[改]** 本包（G14）打磨时直接改。
  - **[已定]** 维护者已确认方向，见下一节。
  - **[依赖 Gxx]** 属于别的工作包，这里只记下，打磨时核对。
- 图片在 [`14-hig-shots/`](14-hig-shots/)。每张组图第一行是宽窗（960×680，缩到 60%）英文浅色和中文深色，第二行是窄窗（360×640）英/中 × 浅/深。完整的 178 张原图（含 150% 字号和 360×294）放在项目共享文件夹 `forest/gnome-hig-audit/`，可用下文的脚本重新生成。
- 应用图标和符号图标：维护者已决定暂不改动，本清单不列图标的改法。

## 证据边界 / What these screenshots do and don't prove

- 截图在 Xvfb + cairo 渲染器下拍摄，不是 GNOME Wayland 实机，也没有跑 Orca。字体、阴影、圆角和缩放可能与真机不同。实机和 Orca 验收在 G15。
- Xvfb 没有窗口管理器，GTK 默认会画「最小化/最大化/关闭」三个按钮。为了接近 GNOME 默认，本次拍摄把 `gtk-decoration-layout` 设成 `appmenu:close`（只有关闭按钮），对照应用也一样。
- 中文截图使用中文虚构资料并设置 `LANGUAGE=zh_CN`。界面文字大多还是英文，这是 G02 翻译包要解决的，不算本包的问题。
- 窄窗在 Xvfb 下实际可用宽度比窗口少约 10 px（libadwaita 警告「requested 360 px, 350 px available」）。真机上是否同样溢出需要 G15 复核；但下文 P1 的标题栏拥挤在 430 px 和 150% 字号下同样可见，不依赖这 10 px。
- 重新生成：
  ```sh
  FOREST_GNOME_SCREENSHOT_DIR=shots FOREST_HIG_LANG=zh FOREST_HIG_SCHEME=dark LANGUAGE=zh_CN \
  PYTHONPATH=src GSK_RENDERER=cairo GDK_BACKEND=x11 GSETTINGS_BACKEND=memory \
  xvfb-run -a dbus-run-session -- /usr/bin/python3 -B tests/gnome_hig_capture.py
  ```
  可选 `FOREST_HIG_TEXT_SCALE=1.5`、`FOREST_HIG_SIZES=narrow`、`FOREST_HIG_ONLY=contacts-edit,today`。脚本只驱动预览、写 PNG，不保存资料、不联网。它没有接进 CI：工作流的触发条件要等 PR #85 合入后才覆盖 `gnome/**` 分支，加 CI 步骤留到那时。

## 维护者已定 / Decisions (settled)

维护者 2026-12-19 确认：D1 提到 1.7，D2–D5 及编辑时锁住侧栏全部按建议执行。实现另行安排，本节是打磨的依据。

| 编号 | 问题 | 决定 | 理由 |
| --- | --- | --- | --- |
| D1 | libadwaita 最低版本 | **已定：提到 1.7**，由 PR #106 落实。之后可用 `Adw.ToggleGroup`、`Adw.InlineViewSwitcher`、`Adw.Spinner` 和行的 `property` 样式 | 规格要求的 `Adw.ToggleGroup` 在 1.5 上不存在；Flatpak 运行时 GNOME 50 已满足 |
| D2 | 联系人页的标题栏结构 | **已定：改成一层。** 联系人页不用窗口级标题栏；切换器放内容侧标题栏，搜索和主菜单放侧栏标题栏；其他三页仍是单个标题栏带切换器 | 与日历、通讯录一致；HIG 要求有侧栏时主菜单放在侧栏上方 |
| D3 | 笔记是否自动保存 | **已定：保留显式「编辑 → 保存/取消」**，不做自动保存 | 通讯录也是显式编辑；写入加密资料库应是明确动作，[安全设计](../SECURITY-MODEL.md)和现有测试要求未保存编辑不写入 |
| D4 | 锁定的呈现 | **已定：整窗一个锁定页**，隐藏视图切换器和底部切换栏 | 信息不重复，不暗示还能进入其他页，锁定文案只维护一处 |
| D5 | 笔记/资料的切换 | **已定：换成 `Adw.ToggleGroup`**（依赖 D1 的 #106）。合成一页的方案以后再评估 | 改动小，与 Qt 版结构一致 |
| D6 | 编辑时侧栏是否可用 | **已定：编辑时侧栏和视图切换器不可用**，现有放弃确认保留作兜底（关闭窗口、锁库仍需要） | 与通讯录编辑模式一致，避免切换联系人时弹出打断 |

## 优先处理 / Top issues

1. **P1 窄窗编辑时标题栏放不下。** 360 px 下标题栏同时有返回、取消、标题、保存、主菜单和关闭，标题被截成「Cont…」；150% 字号时右侧的关闭按钮、底部「速记」标签和正文被裁掉。通讯录编辑时标题栏只有「取消 / Editing Alex Rivera / 完成」，返回和菜单都隐藏，侧栏变灰不可点。[改]
   ![窄窗编辑对照](14-hig-shots/cmp-edit-narrow.png)
2. **P2 联系人页叠了两层标题栏。** 宽窗顶部是全局切换器，下面侧栏和内容又各有一条标题栏，「联系人」出现两次（切换器和侧栏标题），主菜单不在侧栏上方。日历把切换器放在内容侧标题栏，通讯录把主菜单放在侧栏标题栏，都只有一层。[已定 D2：改成一层]
   ![结构对照](14-hig-shots/cmp-structure.png)
3. **P3 锁定状态分散在各处。** 锁定后侧栏和内容各显示一次「资料库已锁定」，四个标签仍可切换，每页各有自己的锁定页；窄窗里锁定页还带返回按钮和「Forest」标题。[已定 D4：整窗一页]
4. **P4 搜索藏在开关后面，也不支持直接打字搜索。** 通讯录的搜索框常驻侧栏顶部；Forest 要先点放大镜。`Gtk.SearchBar` 没有设置 `key_capture_widget`，在列表里直接打字不会开始搜索。[改]
5. **P5 窗口没有最小尺寸。** `ForestWindow` 没设 `width-request/height-request`，libadwaita 每次缩放都警告。应设为 360×294。[改]
6. **P6 笔记/资料用的是旧式 `Gtk.StackSwitcher`。** 外观像两个拼在一起的普通按钮，选中态是灰底，和 GNOME 应用的分段控件不一致。[已定 D5：换 `Adw.ToggleGroup`，依赖 #106]
7. **P7 「编辑」是纯文字按钮。** HIG 要求主窗口标题栏避免纯文字按钮；通讯录用铅笔图标，提示文字「Edit Contact」。[改]
8. **P8 结果页用页内「返回」按钮。** 助手的「Back to Prompt」和速记的「Back to Draft」放在内容底部，应改为 `Adw.NavigationView` 推入的子页，用标题栏返回按钮和 Alt+←。[改]

## 1. 全局框架 / Window frame

依据：[Windows](https://developer.gnome.org/hig/patterns/containers/windows.html)、[Header Bars](https://developer.gnome.org/hig/patterns/containers/header-bars.html)、[View Switchers](https://developer.gnome.org/hig/patterns/nav/view-switchers.html)、[Adaptive](https://developer.gnome.org/hig/guidelines/adaptive.html)、[Menus](https://developer.gnome.org/hig/patterns/controls/menus.html)

- [ ] **四个目的地用视图切换器是对的。** HIG 建议切换器放 3–5 个视图，窄窗移到底部；现在 760sp 以下改为底部 `Adw.ViewSwitcherBar`，符合要求。保留。
- [ ] **P2 双层标题栏**（见上）。改法（已定 D2）：联系人页不用窗口级 `Adw.HeaderBar`；侧栏标题栏放「搜索」和主菜单，内容侧标题栏放 `Adw.ViewSwitcher`（宽窗）和编辑按钮；今日、助手、速记仍用单个标题栏带切换器。侧栏标题「Contacts」与切换器重复，改为不显示标题或显示资料库名。HIG 原文：「With a sidebar, the primary menu should be placed above the sidebar list」。[改，已定 D2]
- [ ] **P5 最小尺寸**：`self.set_size_request(360, 294)`。HIG：适合手机的应用应能缩到 360×294。[改]
- [ ] **主菜单内容**：现在只有 Preferences 和 Lock Library。HIG 要求末尾一组标准项（Preferences、Keyboard Shortcuts、About Forest），不放 Quit/Close。Lock Library 是应用自己的命令，放在标准组之前单独一组。[依赖 G04]
- [ ] **F10 打不开主菜单**：`Gtk.MenuButton` 没有设 `primary=True`。HIG 键盘页把 F10 列为「Open primary or secondary menu」。[改]
- [ ] **Ctrl+W / Ctrl+Q 没有绑定**：HIG 标准快捷键表把它们列为关闭窗口和退出。有未保存编辑时沿用现有的放弃确认。[改，快捷键窗口依赖 G04]
- [ ] 窄窗每个标签页的标题栏都有主菜单。HIG 说分层导航时主菜单只在顶层出现；现在联系人详情页（第二层）也有菜单，应去掉，只保留在列表页。[改]

![菜单与设置](14-hig-shots/menu-preferences.png)

## 2. 联系人列表与搜索 / Contacts sidebar and search

依据：[Sidebars](https://developer.gnome.org/hig/patterns/nav/sidebars.html)、[Search](https://developer.gnome.org/hig/patterns/nav/search.html)、[Placeholders](https://developer.gnome.org/hig/patterns/feedback/placeholders.html)

![宽窗对照](14-hig-shots/cmp-contacts-wide.png)
![窄窗对照](14-hig-shots/cmp-contacts-narrow.png)

- [ ] **P4 搜索常驻。** HIG 允许在搜索是核心功能时让搜索框常驻；通讯录就是这样。改法：侧栏顶部常驻 `Gtk.SearchEntry`，去掉放大镜开关；Ctrl+F 聚焦它，Esc 清空并回到列表。若保留开关，至少给 `Gtk.SearchBar` 设 `key_capture_widget` 支持直接打字搜索。[改]
- [ ] **搜索无结果时提示出现两次。** 侧栏和内容区同时显示「No Matching Contacts」。HIG 说无结果时内容区给一个简单提示即可。改法：只在侧栏显示无结果页和「Clear Search」；内容区保持当前联系人或「Select a Contact」。[改]
- [ ] `navigation-sidebar` 列表、单选、头像加两行文字：与通讯录一致，保留。通讯录头像更大、只显示姓名；Forest 有职务副标题，保留两行，头像可从 28 px 放大到 32–40 px 让两行对齐，打磨时比较后定。[改，可选]
- [ ] 空库「No Contacts」：现在没有下一步操作。新建联系人上线后（G06）在占位页放「New Contact」按钮。[依赖 G06]

![列表、笔记与资料](14-hig-shots/contacts-notes-profile.png)

## 3. 联系人详情：笔记与资料 / Contact detail

依据：[Header Bars](https://developer.gnome.org/hig/patterns/containers/header-bars.html)、[Boxed Lists](https://developer.gnome.org/hig/patterns/containers/boxed-lists.html)、[Typography](https://developer.gnome.org/hig/guidelines/typography.html)

![阅读笔记与文本编辑器对照](14-hig-shots/cmp-text-editor.png)

- [ ] **P7 编辑按钮**：换成 `document-edit-symbolic` 图标按钮，提示文字和无障碍名称「Edit Notes」。[改]
- [ ] **窄窗详情标题写着「Contact」。** 这个通用词没有信息量；通讯录详情页标题栏不放标题。改法：留空，或在姓名滚出视野后显示姓名。[改]
- [ ] **P6 / D5 笔记与资料切换。** 换成 `Adw.ToggleGroup`（`flat` 或默认样式，宽度随内容），去掉 `Gtk.StackSwitcher`。[改，已定 D5，依赖 #106]
- [ ] 资料页每行是自绘的「小标题 + 值」。libadwaita 1.6 起 `Adw.ActionRow` 的 `property` 样式就是这个排版，能省掉自绘并带上正确的无障碍结构。[改，依赖 #106]
- [ ] 资料值可选择复制，不伪装成按钮：符合设计规范，保留。
- [ ] 身份区（头像 56 px + 姓名 `title-1` + 职务 `dim-label`）层次清楚，保留。通讯录把大头像和姓名居中；Forest 左对齐更适合后面紧跟的长笔记，不必照搬。
- [ ] 阅读宽度用 `Adw.Clamp` 限制在 640：符合 HIG「大窗口里限制内容宽度」，保留。

## 4. 编辑笔记 / Editing notes

依据：[Header Bars](https://developer.gnome.org/hig/patterns/containers/header-bars.html)、[Dialogs](https://developer.gnome.org/hig/patterns/feedback/dialogs.html)、[Writing Style](https://developer.gnome.org/hig/guidelines/writing-style.html)

![宽窗编辑对照](14-hig-shots/cmp-edit-wide.png)
![编辑与放弃确认](14-hig-shots/contacts-edit.png)

- [ ] **P1 编辑模式的标题栏只留「取消 / 标题 / 保存」。** 进入编辑时隐藏返回按钮和主菜单；标题改成「Editing 姓名」或「Edit Notes」。宽窗同样处理内容侧标题栏。[改]
- [ ] **编辑时侧栏仍可点击。** 点别的联系人会弹出放弃确认。通讯录编辑时侧栏变灰不可用，避免了这个打断。编辑时让侧栏和视图切换器不可用，保留现有确认作为兜底（关闭窗口、锁库仍需要）。[改，已定 D6]
- [ ] **D3 自动保存**：已定保留显式保存，理由见上表。保存后的「Notes saved」toast 符合 HIG 的 [Toasts](https://developer.gnome.org/hig/patterns/feedback/toasts.html)，保留。
- [ ] **切换联系人的确认只给「取消 / 放弃」。** 文本编辑器关闭未保存文档时弹出「Save Changes?」，按钮是「Cancel / Discard / Save」，放弃标红、保存为强调色（见文本编辑器对照图）；HIG 允许提醒对话框最多三个按钮。建议加上「Save」作为强调的默认按钮，放弃保持红色且不设为默认。[改]
- [ ] **确认标题的大小写**：标题按 HIG 用标题式大写，「Discard unsaved changes?」→「Discard Unsaved Changes?」，「Lock the library?」→「Lock Library?」。中文由 G02 统一。[改]
- [ ] 编辑器显示原始的 `##`，阅读模式显示成标题。文本编辑器同样显示原文，但对 Markdown 标题加粗并着色（见对照图）。建议编辑器里把标题行加粗（复用 `note_attributes` 的规则做 `Gtk.TextTag`），`##` 仍保留在原文里。[改，可选]
- [ ] Esc 取消、Ctrl+S 保存、放弃时撤销历史清空：保留。

## 5. 锁定 / Locked state

依据：[Placeholders](https://developer.gnome.org/hig/patterns/feedback/placeholders.html)、[设计规范 §3](../design/FOREST-DESIGN-SYSTEM.md)

![搜索无结果与锁定](14-hig-shots/contacts-search-locked.png)

- [ ] **P3 / D4 整窗锁定页。** 锁定后用一个 `Adw.StatusPage` 替换整个窗口内容，隐藏视图切换器和底部切换栏，只留关闭按钮和主菜单（菜单里没有可用的内容命令）。这样也不必在四个页面各自维护锁定文案。[改，已定 D4]
- [ ] 窄窗锁定后停在详情页，带返回箭头和「Forest」标题：改成上述整窗页后自然消失。[改]
- [ ] 锁定时清空草稿、撤销历史、引用、建议：现有测试已覆盖，打磨时不能回退。保留。

## 6. 今日 / Today

依据：[Boxed Lists](https://developer.gnome.org/hig/patterns/containers/boxed-lists.html)、[Placeholders](https://developer.gnome.org/hig/patterns/feedback/placeholders.html)、[Typography](https://developer.gnome.org/hig/guidelines/typography.html)

![今日](14-hig-shots/today.png)

- [ ] 日期大标题、分组标题、可点行带 `go-next-symbolic`、窄窗和宽窗都在 640 的列里：符合 HIG，保留。
- [ ] 待办和事件先写要做的事，再写人物和日期：符合设计规范，保留。
- [ ] 空状态「Nothing on the Agenda」+「Find Contact」：HIG 允许占位页放相关操作。按钮可加 `pill` 样式，与 GNOME 应用的占位页一致。[改，小]
- [ ] 中文界面里日期仍显示「Mar 16」「Tomorrow」。[依赖 G02]
- [ ] 每一行都能打开联系人，但没有行内操作（推迟、完成）。[依赖 G08]

## 7. 助手 / Assistant

依据：[Browsing](https://developer.gnome.org/hig/patterns/nav/browsing.html)、[Buttons](https://developer.gnome.org/hig/patterns/controls/buttons.html)、[Spinners](https://developer.gnome.org/hig/patterns/feedback/spinners.html)、[Boxed Lists](https://developer.gnome.org/hig/patterns/containers/boxed-lists.html)

![助手](14-hig-shots/assistant.png)

- [ ] **P8 结果页导航**：改为 `Adw.NavigationView`，结果作为子页推入，标题栏有返回按钮；Esc 和 Alt+← 返回。去掉内容底部的「Back to Prompt」。[改]
- [ ] **页标题样式与其他页不一致。** 助手用分组标题「Assistant Preview」开头，速记和今日用 `title-1` 大标题。四页统一成一种：建议都用页内 `title-1` 标题加一句 `dim-label` 说明。[改]
- [ ] **人物问答缺少引用时，先让人点「运行」再报错**，而且同时出现红色错误和下方「Sample reference required」两处提示。建议没有引用时「Run Simulation」不可用，旁边一句说明需要先添加引用；去掉事后报错。[改]
- [ ] 引用行的移除按钮有灰底。在 boxed list 行尾的按钮应加 `flat`；通讯录编辑页每行的铅笔按钮就是扁平的。[改]
- [ ] 运行中把「运行」换成「停止」，状态文字配转圈：保留。换成 `Adw.Spinner`。[改，依赖 #106]
- [ ] 每页只有一个强调按钮（Run Simulation）：符合 HIG。保留。

## 8. 速记 / Capture

依据：[Browsing](https://developer.gnome.org/hig/patterns/nav/browsing.html)、[Checkboxes](https://developer.gnome.org/hig/patterns/controls/checkboxes.html)、[Buttons](https://developer.gnome.org/hig/patterns/controls/buttons.html)

![速记](14-hig-shots/capture.png)

- [ ] **P8 审阅页导航**：同助手，用 `Adw.NavigationView` 推入「Review Suggestions」，去掉底部「Back to Draft」。[改]
- [ ] 「Load Sample Draft」在草稿非空时变灰，看起来像一行说明文字。草稿非空时隐藏它，或改为常规按钮放在输入框下方。[改]
- [ ] 建议按人物分组、整行可勾选、显示来源句子：与设计规范一致，保留。
- [ ] 「0 selected · Preview only」写在列表下方。真实流程（G12）有确认按钮后，计数应放在确认按钮旁。[依赖 G12]

## 9. 设置 / Preferences

依据：[Spin Buttons](https://developer.gnome.org/hig/patterns/controls/spin-buttons.html)、[Drop-Downs](https://developer.gnome.org/hig/patterns/controls/drop-downs.html)、[Writing Style](https://developer.gnome.org/hig/guidelines/writing-style.html)

- [ ] `Adw.PreferencesDialog` 在窄窗以底部面板出现：原生行为，保留。
- [ ] 360 px 时「Language」行的当前值被缩成「…」，只能靠下面的示例行看出选了什么；libadwaita 同时警告底部面板最小宽度 360 > 可用 350。缩短副标题，或把说明移到分组描述里，给值留出空间。[改，与 G10 协调]
- [ ] 「Reminder Look-Ahead」在 150% 字号下折成三行。可以改短为「Look Ahead」，副标题保留说明。[依赖 G10]

## 10. 最小窗口与大字体 / Smallest window and large text

依据：[Adaptive](https://developer.gnome.org/hig/guidelines/adaptive.html)、[Accessibility](https://developer.gnome.org/hig/guidelines/accessibility.html)

![最小窗口与 150% 字号](14-hig-shots/min-size-large-text.png)

- [ ] 360×294：列表可用；详情页只剩标题栏、头像和分段按钮，正文要滚动才看到。可接受，但 P1 修完后要在这个尺寸重拍编辑状态。
- [ ] 150% 字号：阅读、资料、今日、助手都能换行不截断；编辑状态被裁（P1）。
- [ ] 高对比主题和强调色没有拍：Xvfb 下没有 GNOME 设置后台。[依赖 G15]

## 已经符合 HIG，打磨时保留 / Keep

- 宽窄自适应的 `Adw.NavigationSplitView` 和底部 `Adw.ViewSwitcherBar`；窄窗返回后焦点回到原来的行。
- 只用 libadwaita 样式类（`title-1`、`dim-label`、`card`、`boxed-list`、`navigation-sidebar`、`suggested-action`），没有硬编码颜色；深色模式下各页都正常。
- 破坏性确认：取消是默认按钮，放弃标红，Esc 等于取消。
- 保存成功用 toast，失败也用 toast 且保留草稿。
- 每个图标按钮都有提示文字和无障碍名称。
- 预览、示例的标识清楚（「Fixed examples only」「Nothing can be saved」）。

## 顺带发现，交给对应工作包 / For other packages

- 今日页的行在构造时同时传 `title`/`subtitle` 和 `use_markup=False`，名字含 `<` 或 `&` 时日志出现「Failed to set text … from markup」。应先设 `use_markup=False` 再设文字。[依赖 G08]
- 界面文字（联系人页、助手、速记、对话框）尚未走 `tr()`，中文环境下仍是英文。[依赖 G02]
- 主菜单缺少「键盘快捷键」和「关于 Forest」。[依赖 G04]

## 未验证 / Not verified

- GNOME Wayland 实机、真实窗口按钮布局、分数缩放、Orca 朗读、高对比主题、系统强调色。
- 360 px 下约 10 px 的宽度差是否只出现在 Xvfb。
- 对照应用的截图来自 Ubuntu 24.04 的 GNOME 46 版本；GNOME 47 以后的通讯录、文本编辑器可能有新样式（例如 libadwaita 1.6+ 的控件）。
