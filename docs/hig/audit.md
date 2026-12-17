# HIG audit: main window (frame, menu bar, sidebar, split, notices, lock, trash)

Reviewer area: `main-window`. Code read: `src/forest/gui/main_window.py`, `people.py`, `storage.py`, sidebar rules in `theme.py`.
Renders: `/tmp/audit/main-window/shots/` (zh/en, light/dark, 781 px minimum width, 1600 px wide, long English name, menus, notices, lock prompt, trash). Scripts: `/tmp/audit/main-window/scripts/`.
HIG quotes are from `/tmp/hig/*.txt`.

## 1. Top findings (by user impact)

### 1. Status notices are clipped at the bottom of the sidebar, mid-sentence  [fix]
- **What users see:** `win.notify()` writes into a 12 px grey label in the same row as "4 people". There is no word wrap and no elision, so longer notices are cut off at the sidebar edge. For example, `4 人 发现未清理的保存临时文件，可能含有` and `4 people Encrypted library open ·` (shots `10-long-notice-*`, `11-notice-*`). Several of these notices are about privacy or data:
  - plaintext exported, keep it safe
  - unsaved temp files may hold notes
  - trash cleanup failed
  - Ctrl+L locks now
  - settings not saved

  They vanish after 4–15 s. The scan-error count ("1 file can't be opened") also lives in this footer, and the file list is only in a tooltip, which the keyboard can't reach.
- **HIG:**
  - Sidebars (macOS): "Avoid putting critical information or actions at the bottom of a sidebar. People often relocate a window in a way that hides its bottom edge."
  - Feedback: "a warning about possible data loss needs to interrupt people so they have a chance to avoid the problem."
- **Where:** `main_window.py:258-264` (footer row), `551-554` (`notify`).
- **Fix:**
  - Move notices out of the sidebar into the content pane. Reuse the existing `#Banner` frame pattern (`ext_bar`, `main_window.py:267-281`) as a neutral "notice bar" at the top of `Content`. It should word-wrap and have a close button (`setAccessibleName(tr("关闭提示"))`).
  - Add a `level` argument to `notify`:
    - Plain status ("已保存", "已撤销") keeps the timeout.
    - Warnings ("发现未清理的保存临时文件…", "已导出明文资料…", "回收站清理未完成…", "设置没能保存") stay until dismissed and use the `warn_bg`/`warn_text` tokens.
  - Leave only the count in the footer.
  - Show scan errors as a warning notice with a "显示文件" button that opens an info dialog listing them, instead of a tooltip.

### 2. The lock screen is a bare Qt prompt with English "OK/Cancel" in the Chinese UI  [fix]
- **What users see:** On idle lock or Ctrl+L, every Forest window disappears and a 232×112 px unparented box shows "资料库已锁定。请输入密码继续。" with **OK** and **Cancel** in English (no Qt translator is loaded). Shots: `20-lock-prompt-zh-*`.
  - The box doesn't say which library or app it belongs to; the title is only in the WM frame ("forest · 已锁定", lowercase).
  - A wrong password just swaps the prompt text.
  - Cancel leads to a second dialog, "退出 forest？".
  - The same `QInputDialog` (`password()`) is used for: open encrypted library, set password (two separate modal boxes, with the 12-character rule only reported *after* submit), and verify current password.
- **HIG:**
  - Alerts: "Avoid using OK as the default button title unless the alert is purely informational… A specific button title like “Erase,” … " and "Aim for a one- or two-word title that describes the result of selecting the button."
  - Writing / localization: the UI must be in one language.
- **Where:** `storage.py:29-46` (`password`, `new_password`), `106-118` (lock loop), `147` (unlock).
- **Fix:** Build one `PasswordDialog(_Shell)` in `dialogs.py`/`vault_dialogs.py` style:
  - title "Forest 已锁定" / "Forest Is Locked"
  - text names the library folder (`lib.root.name`)
  - password `QLineEdit` with `setAccessibleName(tr("密码"))`
  - an inline `DialogError` line for "密码不对…"
  - buttons: leading "退出 Forest…" (danger) and trailing default "解锁" / "Unlock"

  For a new password, use one dialog with "新密码 / 再输入一次" fields and live validation ("至少 12 个字符"), so the OK button is disabled until the rule is met. Keep the security behaviour exactly as it is: hide native surfaces first, models stopped, `capture_page.reset()`, no exec() ended. As a cheap interim step, install a `QTranslator` for `qtbase_zh_CN` so stock dialogs stop showing English.

### 3. The menu bar hides commands and lacks the standard menus  [decide] (+ small [fix]es)
- **What users see:**
  - Only 库/Library and 设置/Settings exist.
  - 新建人物 (Ctrl+N) and 今天 (Ctrl+R) are window-only shortcuts that appear in no menu (`addAction(self.act_new)`, `self.addAction(self.act_reminders)`).
  - 速记, 助手, Move to Trash, Log interaction/exchange, Add field and Change avatar are not in the menu bar at all.
  - There is no Edit menu (Undo/Cut/Copy/Paste/Select All/Find), no View menu, no Window menu, and no Help/About. There is no way to see the version.
  - The Library menu is one 18-item list (shot `13-menu0-*`): Save/Reload (person) sit next to library creation, and lock/password/plain-export (encrypted only) are mixed into the "new library" group.
- **HIG (The menu bar):**
  - "Even when commands are available elsewhere in your app, it’s important to list them in the menu bar… makes them more accessible to people using Full Keyboard Access."
  - "Provide a View menu even if your app supports only a subset of the standard view functions."
  - "Provide a Window menu even if your app has only one window."
  - App menu: "About YourAppName | Displays the About window… copyright and version information."
- **Where:** `main_window.py:373-459`, `storage.py:131-140`.
- **Fix (proposal, Linux-adapted):**
  - **库 Library:**
    - 新建联系人… Ctrl+N
    - 新建库… / 新建加密库…
    - 打开库… Ctrl+O
    - 最近打开 ▸
    - —
    - 导入通讯录… / 导入加密备份… / 导出加密备份… / 导出明文 Markdown…
    - —
    - 锁定库 Ctrl+L / 修改密码… / 复制为加密库…
    - —
    - 回收站…
    - —
    - 退出 Forest Ctrl+Q
  - **编辑 Edit:** Qt's standard undo/redo/cut/copy/paste/select-all routed to the focus widget, plus 查找联系人 Ctrl+F.
  - **显示 View:**
    - 今天 / 速记 / 助手, with Ctrl+1/2/3 and Ctrl+R kept as an alias
    - —
    - 隐藏边栏 / 显示边栏
  - **联系人 Contact:** 保存 Ctrl+S, 还原为已存版本, 记一次互动…, 记一次往来…, 添加资料…, 更换头像…, 移到回收站.
  - **设置:** see finding 8.
  - **帮助 Help:** 关于 Forest (version, licences), plus a link to the security/privacy notes.

  Clear [fix]es that don't need the full decision: add 新建联系人… to the Library menu, add a View menu with the three pages, and add Help › 关于 Forest.

### 4. The sidebar can't be hidden, and at the window's own minimum width the content is clipped  [fix] (shortcut: [decide])
- **What users see:**
  - The sidebar is fixed at 270 px (`setMinimumWidth(240)`, `setChildrenCollapsible(False)`), and there is no command to hide it.
  - The window can shrink to 781 px. At that width the Today page's row buttons ("记录联系", "⋯") are cut off at the right edge with no scroll bar (`31-narrow-today-zh-dark.png`).
  - Window size, position and sidebar width are not remembered; each launch is 1200×800 with a 270 px sidebar.
- **HIG:**
  - Sidebars: "Consider letting people hide the sidebar… add Show Sidebar and Hide Sidebar commands to your app’s View menu", and (macOS) "Consider automatically hiding and revealing a sidebar when its container window resizes."
  - Split views: "Provide multiple ways to reveal hidden panes… a menu command — including a keyboard shortcut."
  - Windows: "The system remembers window size and placement even when an app is closed."
- **Where:** `main_window.py:236-238`, `342-351`.
- **Fix:**
  - Add View › 隐藏边栏/显示边栏. Its title should reflect the current state. Suggested shortcut Ctrl+Alt+S (macOS uses Ctrl-Cmd-S) [decide].
  - Auto-collapse the sidebar below about 900 px of window width, and restore it when the window widens.
  - Save `saveGeometry()` and `split.saveState()` to settings on close and restore them on start; this is not sensitive data.
  - Raise the effective minimum width to whatever the Today rows need while the sidebar is shown, or have the Today rows wrap. Coordinate with the Today reviewer.

### 5. The search field lacks the standard keyboard paths and an empty state  [fix]
- **What users see:**
  - There is no shortcut to reach search (Ctrl+F is unused anywhere).
  - Esc doesn't clear the text (probe: text stays "lena").
  - Down/Return don't move into the results.
  - Typing a non-matching term leaves a blank list with only "0 / 4 people" in the footer (`12-search-empty-*`).
  - There is no search icon.
  - The placeholder "搜索" doesn't say what is searched. The scope is only in a tooltip.
- **HIG:**
  - Keyboards: "Command-F | Open a Find window" / "Option-Command-F | Jump to the search field control."
  - Search fields: "A search field is an editable text field that displays a Search icon, a Clear button, and placeholder text…" and "Use placeholder text to help people know what they can search for."
  - Feedback: "Show people when a command can’t be carried out and help them understand why."
- **Where:** `main_window.py:196-201`, `680-702`.
- **Fix:**
  - Add `QAction(tr("查找联系人"), shortcut=QKeySequence.StandardKey.Find)` that calls `search.setFocus(); search.selectAll()`. List it in the Edit menu.
  - Install a key handler or `eventFilter` on `self.search`:
    - Esc clears the field when it has text; otherwise it moves focus to the list.
    - Down/Return focus the list and select the first row.
  - Add `self.search.addAction(<magnifier icon>, QLineEdit.LeadingPosition)`, drawn like `_NavIcon` so it follows the palette.
  - Set the placeholder to "搜索联系人" / "Search Contacts".
  - When the filter is empty, show a centred secondary label over the list: "没有匹配“{q}”的联系人" / "No contacts match “{q}”".

### 6. The selected contact is hard to see, and focus is shown as a grey ring instead of a highlight  [shared]
- **What users see:**
  - The selected row is a 15 % accent tint: 1.24:1 against the light sidebar (1.70:1 dark). It looks the same whether or not the list has keyboard focus. When focused, a 1.5 px grey outline is added (`14-…` vs `15-sidebar-list-*`).
  - Hover uses `chip` (#eeeef2 on #ececf0, 1.02:1), so it is invisible in light mode.
  - Nav rows mark selection with accent text and a semibold weight; contact rows have no such cue.
  - Sidebar icons are drawn in the text colour, not the accent.
- **HIG:**
  - Focus and selection: "the system draws focused list items using white text and a background highlight that matches the app’s accent color, drawing unfocused items using the standard text color and a gray background highlight" and "use a focus ring for a text or search field, but use a highlight in a list."
  - Sidebars: "By default, sidebar icons use your app’s accent color."
  - DEVELOPMENT.md: 选中状态同时提供文字或形状提示.
- **Where:** `people.py:31-40` and 65-73; `theme.py:54-57` (`selection`), 341-349; `main_window.py:99` (`_NavIcon` pen).
- **Fix:**
  - In `PersonDelegate.paint`:
    - Selected and the view has focus (`option.state & State_HasFocus` on the view / `State_Active`): fill `t.accent`, draw name and detail in `t.accent_text`, and drop the outline.
    - Selected without focus: fill a neutral grey, e.g. `_mix(t.sidebar, t.text, 0.12)`.
    - Hover: use `_mix(t.sidebar, t.text, 0.06)`, the same as `NavRow:hover`.
  - Apply the same rule to `QPushButton#NavRow:checked` when focused.
  - Paint `_NavIcon` in `t.accent`.
  - Accent tokens already pass 4.5:1 for accent_text on accent.

### 7. Sidebar controls are missing accessible names, and the badge and notices are not announced  [fix]
- **What users see (screen reader, probe via `QAccessible`):**
  - Search field: Name is empty (only a description).
  - People list: Name is empty.
  - Tag filter: Name = its current value ("All tags"), so a screen reader never hears what the control does.
  - Nav rows: role is **CheckBox** ("Today, check box, checked"), and the "1" badge is not part of the name.
  - The notice label is static text that is never announced when it changes.
- **HIG:** Accessibility: "Make sure all feedback is accessible." Focus and selection: content elements such as lists and search fields must be reachable and identifiable.
- **Where:** `main_window.py:138`, 196-214, 551-554.
- **Fix:**
  - `search.setAccessibleName(tr("搜索联系人"))`
  - `list.setAccessibleName(tr("联系人"))`
  - `tag_filter.setAccessibleName(tr("按标签筛选"))`
  - In `NavRow.set_count`, update `setAccessibleName(f"{text}，{n} 项")` when n > 0. Use a trn string, e.g. "{name}，{n} 项待处理" / "{name}, {n} to do".
  - When a notice is posted, send `QAccessible.updateAccessibility(QAccessibleEvent(label, QAccessible.Event.Alert))` (or NameChanged on the new notice bar). Verify with Orca; not verified here.
  - Keep the checkable buttons (arrow keys already move between nav rows).

### 8. Settings are spread across a menu, a dialog and a content page; Ctrl+, opens "Local model"  [decide]
- **What users see:**
  - Settings menu → 本地模型… opens a *page in the main content area* (eyebrow "Settings", no sidebar row highlighted: `17-model-nav-state-*`, where only a stray focus ring is on 速记).
  - 提醒设置… opens a dialog.
  - Font and language are submenus.
  - Ctrl+, goes to the model page, not to "settings".
- **HIG:**
  - The menu bar: "Settings… | Opens your settings window… Use only for app-level settings."
  - Keyboards: "Command-Comma | Open the app’s settings window."
  - Split views: "persistently highlight the current selection in each pane that leads to the detail view."
- **Where:** `main_window.py:416-457`, `524-527`.
- **Fix:**
  - Make one 设置 / Settings window (Ctrl+, , title "设置") with panes:
    - 通用: interface language, Chinese font
    - 提醒: the current reminder settings
    - 本地模型: the current ModelPage
    - 安装: add to app menu, uninstall…
  - Keep "设置…" as the only item of the Settings menu (or put it under Edit as 偏好设置… if the owner prefers the KDE/GNOME layout).
  - The content area would then only show sidebar destinations.
  - Interim [fix]: rename the menu item "本地模型设置…" and highlight nothing in a way that reads as intended. Or add a "本地模型" row under the nav rows so the page has a home.

### 9. Confirmations: Cancel is the default and filled button; deliberate or undoable actions get red warnings  [decide] (coordinate with the dialogs reviewer)
- **What users see:**
  - `confirm()` always makes **Cancel** the filled primary default and the action an outlined red button. This applies to "移入回收站？" (`24-trash-confirm-*`), "永久删除所选笔记？", "复制到新的加密库？", "导出未加密的资料？" and the lock "退出 forest？" (`21-lock-quit-confirm-*`).
  - Pressing Return therefore always cancels, even right after the user chose the command deliberately.
  - Moving to the trash is undoable, yet it always asks.
- **HIG (Alerts):**
  - "Note that you don’t want to make a Cancel button the default button. If you want to encourage people to read an alert… avoid making any button the default button."
  - "Use the destructive style to identify a button that performs a destructive action people didn’t deliberately choose."
  - "Avoid displaying alerts for common, undoable actions, even when they’re destructive."
- **Where:** `storage.py:23-26`, 157, 200, 209, 282, 110.
- **Fix:**
  - Change `confirm()` to: Cancel = plain button (Esc), action = trailing default, no destructive style for deliberately chosen commands (copy, export plaintext, permanent delete chosen from the Trash window).
  - Keep `danger` and *no* default only where the user didn't ask for the loss: the lock-screen quit that discards unsaved edits.
  - Drop the alert for 移入回收站. It is recoverable, and the notice should say "已移到回收站" with a 撤销 action.
  - Security-first owners may want to keep the plaintext-export confirmation non-default: [decide].

### 10. The Trash window shows file names, acts with nothing selected, and puts the default button on the leading side  [fix]
- **What users see (`22-trash-*`, `23-trash-selected-*`):**
  - Rows read `2026-12-16 07:47    lena-fischer.md` (stem, not the person's name).
  - The 7/30/90-day pop-up sits unlabeled above the list.
  - Restore / Delete for good… / Close are stretched to equal thirds. **Restore is the auto-default on the leading edge**, and all three stay enabled with no selection.
  - An empty trash is just an empty box.
  - The window uses plain Qt layout, not the app's `_Shell` title/text style.
  - "永久删除所选笔记？" is plural for a single row.
- **HIG:**
  - Alerts/buttons: "Always place the default button on the trailing side of a row."
  - Pop-up buttons: "Give people a way to predict a pop-up button’s options without opening it… an introductory label."
  - Lists and tables: "Keep item text succinct…"
- **Where:** `storage.py:239-290`.
- **Fix:**
  - Build it on `_Shell` with title "回收站" and the expiry sentence as text.
  - Put the label "保留时间" before the combo.
  - Rows: the person's display name (read from the trashed front matter, or the stem as fallback) and a localized date ("12月16日 07:47"), with the filename in the tooltip.
  - Buttons: right-aligned, not stretched. "关闭" leading. "永久删除…" (enabled only with a selection). "恢复" trailing, default only when a row is selected.
  - Empty state: "回收站是空的".
  - Confirmation: "永久删除“{name}”？".

### 11. Recent libraries shows full temp-style paths and has no Clear Menu  [fix]
- **What users see:** The submenu lists absolute paths (e.g. `/home/…/library`). There is no way to clear it, and the full paths of private (encrypted) libraries are kept and shown.
- **HIG (The menu bar, Open Recent):** "List document and filenames that people recognize in the submenu; don’t display file paths… typically includes a Clear Menu item."
- **Where:** `main_window.py:461-467`.
- **Fix:**
  - Label each item with `Path(path).name`. Add the parent folder only when two names collide, e.g. "Notes — ~/Documents". Put the full path in `setToolTip`/`setStatusTip`.
  - Add a separator plus "清除菜单" / "Clear Menu" that empties `settings.recent_libraries` and saves.
  - Rename the submenu "最近打开" / "Open Recent".

### 12. The tag filter reads as a section label, not a control  [fix]
- **What users see:** "All tags" is borderless semibold grey text. Its caret sits about 230 px away at the far edge (`01-today-*`, `14-…`). It looks like a heading for the list, and nothing tells the user that the list below is filtered. It also takes wheel focus (`Qt.WheelFocus`), so scrolling near it changes the filter.
- **HIG (Pop-up buttons):** "Give people a way to predict a pop-up button’s options without opening it. For example, you can use an introductory label…"
- **Where:** `main_window.py:202-205`; `theme.py:329-334`.
- **Fix:**
  - `tag_filter.setSizeAdjustPolicy(AdjustToContents)` with the caret next to the text.
  - Show a subtle field background on hover and focus, like `#SearchField`.
  - Prefix the selection when filtered ("标签：faculty" / "Tag: faculty").
  - `setFocusPolicy(Qt.StrongFocus)` so the wheel doesn't change it.
  - When a tag is active, add a "×" clear action or make the footer read "显示 2 / 4 人 · 标签 faculty".

### 13. A truncated name in the list shows the filename, not the name, on hover  [fix]
- **What users see:** "Maximiliana Konstan…" elides (`30-narrow-longname-en-dark.png`), and its tooltip is `long-name.md`. The full name is never available in the sidebar, and the detail line elides the same way.
- **HIG:**
  - Text fields: "Consider using an expansion tooltip to show the full version of clipped or truncated text."
  - Lists and tables: "Consider ways to preserve readability of text that might otherwise get clipped or truncated."
- **Where:** `main_window.py:689`; `people.py:67-73`.
- **Fix:** Set the item tooltip to `name` + newline + `detail` (escaped). Keep the filename as a third, secondary line if the owner wants it.

### 14. No quick way to move between the sidebar and the content  [fix]
- **What users see:** Tab walks 7 sidebar stops (3 nav rows, +, search, tag filter, list) before reaching content. In the other direction, reaching the list from an open profile means tabbing through every field. Return on a selected contact does nothing, so it never moves into the profile. Arrow keys between nav rows already work, and list arrows open contacts with the unsaved-changes guard; keep both.
- **HIG:**
  - Focus and selection: "Pressing the Tab key moves focus among focus groups, letting people navigate to sidebars, grids, and other app areas."
  - Keyboards (Full Keyboard Access is expected to reach every area).
- **Where:** `main_window.py:342-350`, `712-737`.
- **Fix:**
  - Add F6 / Shift+F6 (the GTK/KDE/Windows pane-cycling convention) to move focus between the sidebar (current nav row or current list row) and the content pane's first focusable widget.
  - Make Return/Enter on a list row focus the content page (`editor.setFocus()` / first field).
  - Do not remove any existing tab stops (AGENTS.md: keep existing keyboard behaviour).

## 2. Strings

English uses title-style capitalization for menu items, menu titles and buttons (HIG Menus: "use title-style capitalization"). An ellipsis only appears where more input follows.

| en.py key (zh) | Current en | Proposed en | Proposed zh |
| --- | --- | --- | --- |
| 打开库… | Open library… | Open Library… | 打开库… |
| 新建标准库… | New standard library… | New Library… | 新建库… |
| 新建加密库… | New encrypted library… | New Encrypted Library… | 新建加密库… |
| 复制当前库为加密库… | Copy this library to an encrypted one… | Make Encrypted Copy… | 复制为加密库… |
| 锁定加密库 | Lock encrypted library | Lock Library | 锁定库 |
| 修改加密库密码… | Change encrypted library password… | Change Password… | 修改密码… |
| 导出明文 Markdown… | Export unencrypted Markdown… | Export Unencrypted Markdown… | 导出明文 Markdown… |
| 最近的库 | Recent libraries | Open Recent | 最近打开 |
| (new) | | Clear Menu | 清除菜单 |
| 加密导出… | Encrypted export… | Export Encrypted Backup… | 导出加密备份… |
| 从加密文件导入… | Import from encrypted file… | Import Encrypted Backup… | 导入加密备份… |
| 新建人物… / 新建联系人 | New person… / New contact (+ tooltip) | New Contact… (one noun everywhere) | 新建联系人… |
| 从磁盘重新加载 | Reload from disk | Revert to Saved | 还原为已存版本 |
| 退出 | Quit | Quit Forest | 退出 Forest |
| 本地模型… | Local model… | Local Model… (or Settings… after finding 8) | 本地模型… |
| 提醒设置… | Reminder settings… | Reminder Settings… | 提醒设置… |
| 中文字体 | Chinese font | Chinese Font | 中文字体 |
| 跟随系统 | System default | System Default | 跟随系统 |
| 添加到应用菜单 | Add to application menu | Add to Application Menu | 添加到应用菜单 |
| 已在应用菜单里 | In the application menu | Added to Application Menu | 已添加到应用菜单 |
| 卸载 forest… | Uninstall forest… | Uninstall Forest… | 卸载 Forest… |
| 全部标签 | All tags | All Tags | 全部标签 |
| 搜索 | Search | Search Contacts | 搜索联系人 |
| {shown} / {n} 人 | {shown} / {n} people | {shown} of {n} people | 显示 {shown} / {n} 人 |
| 点左上角的 + 新建第一位联系人。 | Click + at the top left to add your first contact. | Click + next to Contacts, or press Ctrl+N, to add your first contact. | 点「联系人」旁的 +，或按 Ctrl+N，新建第一位联系人。 |
| forest · 已锁定 | forest · locked | Forest Is Locked | Forest 已锁定 |
| (lock button, Qt "OK") | OK | Unlock | 解锁 |
| 退出 forest？ | Quit forest? | Quit Forest? | 退出 Forest？ |
| 欢迎使用 forest | Welcome to forest | Welcome to Forest | 欢迎使用 Forest |
| 永久删除所选笔记？ | Delete the selected notes for good? | Permanently Delete “{name}”? | 永久删除“{name}”？ |
| 永久删除… / 永久删除 | Delete for good… / Delete for good | Delete Permanently… / Delete Permanently | 永久删除… / 永久删除 |
| 恢复 / 关闭 (trash) | Restore / Close | Restore / Close (ok) | — |
| 保留 7 天 … | Keep for 7 days | Keep for 7 Days (etc.) | — |
| 移入回收站？ | Move to the trash? | (drop the alert, finding 9) or Move “{name}” to the Trash? | 将“{name}”移到回收站？ |
| 删除… (editor button, other area) | Delete… | Move to Trash | 移到回收站 |

Brand case [decide]: the window title and `applicationDisplayName` say "Forest", but about 30 strings say "forest". Pick one (HIG Writing: "Choose a style… and use it consistently").

## 3. Already follows HIG — keep these

- Persistent split view with a 1 px divider (Qt's tiny mode still gives a 5 px grab area), a tinted sidebar, and non-collapsible panes so the divider never disappears.
- Commands that don't apply are **disabled, not hidden**: Save, Reload, Lock, Change Password, Export Plain, and Recent when it is empty. This matches "disable the action instead of hiding it." The only hidden item is the AppImage-only menu entry, which is reasonable.
- Standard shortcuts: Ctrl+O, Ctrl+N, Ctrl+S, Quit as `StandardKey`, and Ctrl+L to lock.
- Arrow keys move between the nav rows. Selecting a contact by keyboard keeps focus in the list and runs the unsaved-changes guard, as Mail does.
- Search filters live as you type and has a clear button. Its tooltip explains the scope.
- The nav rows have accessible names and tooltips. The + button has an accessible name.
- Text contrast is above 4.5:1 for every sidebar text token in both appearances and with system accents: blue, orange and green were checked (NavText on selection is 4.7–5.1:1).
- Lock privacy behaviour:
  - Native surfaces are hidden immediately without ending pending dialogs.
  - The model is stopped and the capture page and assistant are reset.
  - The title is changed.
  - Quitting from the lock asks before discarding edits.
- Destructive confirmations always offer a "取消" / "Cancel" titled button. The permanent-delete copy says it can't be undone.
- Dirty state is shown in the window title ("* Name — Forest").
- Language names appear in their own language in the Language menu.

## Not verified
- Behaviour on a real desktop (focus after window activation, the WM placement of the unparented lock prompt, the StandardKey.Quit binding: empty on the offscreen platform, expected Ctrl+Q under GNOME/KDE themes). Offscreen tests could not observe focus.
- Orca announcements.
- Font scaling above 100 %.
# HIG audit: 今天 (Today) page

Area: the Today page header and subtitle, 提醒设置…, the sections (今天, 即将到来, 待办事项, 好久不见, 最近互动, 随手记录, 资料写法不对), the rows (avatar, title, detail, pill, main action, ⋯ menu), the undo bar, the empty state, ReminderSettingsDialog and PostponeDialog.
Renders: `/tmp/audit/today/shots/` (zh/en × light/dark, 720 px narrow, long name and long text, empty library, menus, focus, dialogs). Scripts: `/tmp/audit/today/scripts/`. TODAY is pinned to 2027-03-05.

## 1. Top findings (ordered by user impact)

### 1. In a narrow window, a long contact name pushes the row actions off screen [fix]
- **What the user sees:** if one contact has a long name (tested with "Maximiliane Alexandra von Hohenstein-Waldenburg"), the whole Today column becomes 740 px wide at minimum. In a 720 px window the pills, the Log contact / Mark done buttons, the ⋯ menus and 提醒设置… all fall past the right edge. The horizontal scroll bar is turned off, so the mouse cannot reach them (shot `51-long-narrow-*`).
- **Cause:** the 随手记录 person combo box keeps Qt's default size policy `AdjustToContentsOnFirstShow`. Its minimum width therefore grows to fit the longest name (439 px). The probe output was: Quick note card min 740, rows min 210–365.
- **HIG:**
  - Layout: "Design a layout that adapts gracefully and consistently. People expect your experience to remain familiar when they … resize a window".
  - Layout: "test … to check for clipping and other layout issues."
- **Where:**
  - `src/forest/gui/today_view.py:205-213` (`self.person` QComboBox)
  - `today_view.py:349` (`ScrollBarAlwaysOff`)
- **Fix:**
  - `self.person.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)` plus `self.person.setMinimumContentsLength(10)`.
  - Optionally `view().setTextElideMode(Qt.ElideRight)` for the popup.
  - Add a layout test: the column's `minimumSizeHint().width()` must not depend on name length.

### 2. Row titles and details are cut mid-character, with no ellipsis and no way to read the rest [fix]
- **What the user sees:**
  - Long task titles and plan reasons stop abruptly at the button: "…桉树种植园里的监测方", "Send a thank-you email and ask about the summer".
  - At 720 px, even short details are clipped ("Planned contac").
  - The tooltip only says "Open {name}", so the full text cannot be read without opening the profile.
  - The sidebar list elides with "…" correctly, so the two lists are inconsistent (shots `50-long-*`, `12-today-narrow-en-*`).
- **HIG:** Lists and tables: "Consider ways to preserve readability of text that might otherwise get clipped or truncated. When a table is narrow … you want content to remain recognizable and easy to read."
- **Where:** `today_view.py:117-122`. The labels use `QSizePolicy.Ignored` with no elision.
- **Fix:**
  - Elide the title and detail with `QFontMetrics.elidedText(..., Qt.ElideRight, width)` in a `resizeEvent` on `_Row`, keeping the full strings.
  - When text is elided, set the row tooltip to the full title and detail.
  - Alternative: let the title wrap to at most two lines.

### 3. After acting on a row with the keyboard, focus disappears [fix]
- **What the user sees:** the user tabs to Mark done and presses Space. The file is written and the page rebuilds, but `QApplication.focusWidget()` becomes `None`. The next Tab starts again from the top of the window. The Undo button that just appeared is not focused, and its message is not announced.
- **HIG:**
  - Accessibility: "Let people use the keyboard alone to navigate and interact with your app."
  - Focus and selection: "People rely on the focus system to help them know where they are in your app."
- **Where:**
  - `today_view.py:376-385` (`_clear` deletes every row, including the focused one)
  - `src/forest/gui/main_window.py:1182-1185` (`_change_person` → `refresh_reminders` → `show_undo`)
- **Fix:**
  - In `show_undo`, when the previous focus was inside the page (record it before `_clear`), call `self.undo_button.setFocus()`. Return then undoes and Tab continues down the list.
  - Give the undo bar `setAccessibleName(text)` so screen readers announce the result.
  - When `can_undo` is false, put focus on the row now at the same index instead.

### 4. Repeated row buttons and ⋯ buttons have no accessible context [fix]
- **What the user sees (screen reader):** tabbing through the page reads "Mark done, More actions, Mark done, More actions…" five times, with nothing about which task or person each belongs to.
- **Probe:**
  - The row frame has `accessibleName ''` and `NoFocus`.
  - The `RowAction` buttons have accessible name `''`.
  - The pill (the only place that says "4 days overdue") has no accessible name and is never reached.
- **HIG:** Accessibility: "verify that your app … supports these technologies, and that your interface elements are appropriately labeled".
- **Where:** `today_view.py:101-106`, `126-147`.
- **Fix:**
  - `self.button.setAccessibleName(f"{tr(LABELS[main])}: {title}")`.
  - `self.button.setAccessibleDescription(", ".join(filter(None, [detail, pill])))`.
  - ⋯ button: `setAccessibleName(tr("{title} 的更多操作", title=title))`. Add the en.py key "More Actions for {title}".
  - Row frame: `setAccessibleName(title)`.

### 5. Every row's main action is an accent-tinted button, so nothing stands out [decide]
- **What the user sees:** up to 8 identical tinted buttons per screen ("记录联系" ×3, "标记完成" ×5). The overdue item gets no more weight than a task due next month, and the page's one primary button (记下) competes with them.
- **HIG:** Buttons: "Keep the number of prominent buttons to one or two per view."
- **Where:**
  - `theme.py:470-473` (`QPushButton#RowAction` uses `accent_soft` / `accent`)
  - `today_view.py:137-141`
- **Fix (choose one):**
  - (a) Restyle `#RowAction` as a quiet bordered or borderless secondary button (`t.text` on `t.chip`), and keep accent tinting only for rows in the 今天 section or rows whose tone is `overdue`.
  - (b) Show the main action only on the hovered or focused row. This costs discoverability, so prefer (a).
- **Also:** in dark mode the current tinted label is #97bef0 on #475261, a contrast of **4.13:1**, below the HIG's 4.5:1 for text up to 17 pt (Accessibility contrast table). Either fix should also correct this.

### 6. The page title, the first section and a pill are all called 今天, and section counts look like part of the heading [fix]
- **What the user sees:**
  - The page title "今天", then a section heading "今天  1", and on some rows a pill "今天".
  - In English: "Today / Today 1".
  - The counts are drawn in the same 17 px semibold text colour as the heading ("待办事项  5", "好久不见  0"), so they read as part of the name.
- **HIG:**
  - Typography: "Adjust font weight, size, and color as needed to emphasize important information and help people visualize hierarchy."
  - Writing: "Check each word to be sure it needs to be there."
- **Where:** `today_view.py:39`, `294`, `387-391`.
- **Fix:**
  - Rename `SECTION_TODAY` to 「今天要联系」 / "Get in Touch Today" (or 「待联系」 / "Due").
  - In `_title`, draw the count as a separate `QLabel` with `#Hint`/secondary colour (or `t.tertiary`), and hide it when it is 0.

### 7. When nothing is due, the empty state is five "0" headings instead of one clear message [fix]
- **What the user sees:**
  - With a library that has no plans, tasks or contact history (shot `40-empty-*`), the page shows "今天 0 / 即将到来 0 / 待办事项 0 / 好久不见 0 / 最近互动 0", each with its own small grey sentence.
  - There is no "you're all caught up" message and no direct way to set a 联系频率 or 下次联系. The hint only says to set it "in the profile".
  - The 资料写法不对 hint likewise sends the user to "a text editor" with no button.
- **HIG:**
  - Writing: "Provide clear next steps on any blank screens."
  - Writing: "If you need to direct someone to a setting, provide a direct link or button, rather than trying to describe its location."
- **Where:** `today_view.py:393-416`, `418-435`, `508`.
- **Fix:**
  - When every list is empty, collapse the sections into one empty block: an `#EmptyTitle` line 「今天没有要处理的事」 / "All Caught Up", one `#EmptyText` sentence explaining what makes people appear here, and 随手记录 below it.
  - Otherwise hide empty sections, or keep only their heading with no "0".
  - Keep the per-section hint only for 好久不见, and turn "联系频率" into a link or button that opens the person list.

### 8. Rows look clickable but give no hover feedback and no right-click menu [fix]
- **What the user sees:**
  - The pointer turns into a hand over the whole row, but nothing highlights; there is no `#ReminderRow:hover` rule.
  - Right-click does nothing, although the same commands sit behind ⋯.
  - The row itself cannot get keyboard focus. It is still reachable through ⋯ › 查看资料, so this part is acceptable.
- **HIG:**
  - Lists and tables: "Provide appropriate feedback when people select a list item."
  - Context menus: "Support context menus consistently throughout your app." The sidebar list has none either, so add both together.
- **Where:** `today_view.py:89-106`, `187-190`; `theme.py` (no `#ReminderRow` rule).
- **Fix:**
  - Add `#ReminderRow:hover { background: {t.field}; border-radius: 10px; }`. This needs `setAttribute(Qt.WA_StyledBackground)` on the frame.
  - Set `setContextMenuPolicy(Qt.CustomContextMenu)` and show `self.menu` at the cursor. Context menus show no shortcuts, so nothing else needs to change.

### 9. 推迟提醒 on a task row actually moves the task's due date [fix]
- **What the user sees:**
  - On a 待办事项 row, ⋯ › 推迟提醒 / "Remind me later" › 选日期… opens a dialog titled 推迟这件事 / "Postpone this" with the button 推迟 / "Postpone".
  - It writes a new **due date** into the task, not a reminder.
  - On contact rows, the same menu title leads to a dialog titled "Remind me later" with a "Postpone" button.
- **HIG:**
  - Menus: "write a label that clearly and succinctly describes it … using a verb or verb phrase that describes the action."
  - Writing: "Build language patterns. Consistency builds familiarity".
- **Where:**
  - `today_view.py:47-49`, `153-154`
  - `main_window.py:1081-1082`, `1093-1094`
- **Fix:** give task rows their own label, `POSTPONE_TASK`: 「改截止日期」 / "Change Due Date", or 「推迟到」 / "Postpone To". Keep 推迟提醒 for contacts, and make the contact dialog's button 「推迟提醒」 / "Remind Me Later" to match its title.

### 10. Rows with nothing to do still show a ⋯ menu, and read-only rows do not say why [fix]
- **What the user sees:**
  - Rows for a read-only person, and every 资料写法不对 row, lose their button. The ⋯ then opens a menu with a single item, 查看资料, and nothing says the file is read-only.
  - The same row elsewhere has a button, so the missing one looks like a bug.
- **HIG:**
  - Pull-down buttons: "listing a minimum of three items can help the interaction feel worthwhile. If you need to list only one or two items, consider using alternative components".
  - Feedback: "Show people when a command can't be carried out and help them understand why."
- **Where:** `today_view.py:131-133`, `172-177`, `493-498`.
- **Fix:**
  - When `actions_shown == [OPEN]`, hide the ⋯ button. The row click and a 查看资料 RowAction already open the profile.
  - For read-only people, put 「只读」 / "Read-Only" in the pill (tone `neutral`) and add the reason to the tooltip.

### 11. The Today undo works only through the bar's button: no Ctrl+Z and no Edit menu [fix]
- **What the user sees:** after Mark done, the only way back is the small flat "Undo" in the bar. Ctrl+Z does nothing on this page, and the bar stays until the next action.
- **HIG:** Undo and redo: "People generally expect to initiate undo and redo in system-supported ways, such as choosing the items in a macOS app's Edit menu, using keyboard shortcuts".
- **Where:**
  - `main_window.py:374-425` (menu bar has 库 and 设置 only)
  - `today_view.py:312-324`
- **Fix:**
  - Add a window action 「撤销 {what}」 / "Undo {What}" bound to `QKeySequence.StandardKey.Undo`, enabled only while `_today_undo` is set and the Today view is showing. Text fields keep their own Ctrl+Z through ShortcutOverride.
  - Coordinate with the menu-bar reviewer on where the Edit menu goes.

### 12. The Reminder Settings dialog names a page that no longer exists, and its only field does not look editable [fix] + [shared]
- **What the user sees:**
  - The text reads "Only changes what 'Reminders' lists". The page is called 今天 / Today everywhere else.
  - The setting also changes when 待办 due dates turn "soon" (`reminders.promise_due` uses `due_days`), but the hint mentions only 下次联系.
  - "7 days" looks like static text: the spin box has a transparent background and the stepper arrows do not show (shot `30-reminder-settings-*`).
  - The hint is indented 18 px while the dialog text is not.
  - The spin box has no accessible name, because the 提前提醒 label is a separate QLabel, not its buddy.
- **HIG:**
  - Writing: "Keep settings labels clear and simple … If the setting label isn't enough, add an explanation."
  - Accessibility: elements must be "appropriately labeled".
- **Where:**
  - `src/forest/gui/dialogs.py:199-209`
  - `theme.py:396-398` (`#Card QSpinBox`)
  - `src/forest/gui/editor.py:171-175` (`_Card.add_row` label without `setBuddy`)
- **Fix:**
  - Rewrite the strings (see section 2).
  - Drop the hint's `setContentsMargins(18,…)`.
  - Give `#Card QSpinBox` the field background (`t.field`), as `LanguageEdit` has, so it reads as editable. **[shared]**
  - In `_Card.add_row`, call `lab.setBuddy(widget)` and, if the widget's accessible name is empty, `widget.setAccessibleName(label)`. This fixes every form dialog, PostponeDialog's 日期 included. **[shared]**

### 13. The keyboard focus ring is a thin grey line, not the accent highlight [shared]
- **What the user sees:** a focused ⋯ or Log contact button gets a 1 px `secondary` grey border (`21-row-focus-menu-*`, `20-row-focus-button-*`). On the tinted button in dark mode it is barely distinguishable (3.84:1 against `accent_soft`). Text fields, by contrast, get a 2 px accent ring.
- **HIG:** Focus and selection: "Indicate focus using visual appearances that are consistent with the platform." macOS draws focus with the accent colour.
- **Where:** `theme.py:474-476`.
- **Fix:** change the shared focus rule to `border: 2px solid {t.accent}` (adjust padding by -1 px) for `QPushButton`, `QToolButton`, `#RowAction` and `#RowMenu`, matching `#Card QLineEdit:focus`.

### 14. The subtitle shows a machine-style date and a setting [fix]
- **What the user sees:** "2027-03-05 · planned contacts listed 7 days ahead". This is an ISO date, followed by a configuration value that matters only to the 即将到来 section.
- **HIG:** Writing: "put the most important information first … Check each word to be sure it needs to be there."
- **Where:** `today_view.py:422-423`.
- **Fix:**
  - Subtitle: `QLocale().toString(today, QLocale.LongFormat)` (zh 「2027年3月5日 星期五」, en "Friday, March 5, 2027").
  - Move "提前 7 天" into a `#Hint` note under 即将到来, next to the 提醒设置… entry.
  - Align the 提醒设置… button to the subtitle's baseline (`AlignVCenter` of the subtitle row) rather than floating 8 px above it.

### 15. A PostponeDialog error does not mark the field [fix]
- **What the user sees:** "Pick 2027-03-06 or a later day" appears in red below the card, but the date field keeps its normal border. The theme already has a `QLineEdit[invalid="true"]` style that is not used here.
- **HIG:** Writing: "display it as close to the problem as possible".
- **Where:**
  - `dialogs.py:152-157`
  - `_FormDialog._try_accept` (`dialogs.py:105-111`)
- **Fix:** in `PostponeDialog.validate` / `ContactDialog.validate`, set `self.date.line.setProperty("invalid", True)` and repolish; clear it on `textChanged`.

## 2. Strings (en.py key → proposed English / Chinese)

| Key | Now (en) | Proposed en | Proposed zh |
|---|---|---|---|
| 记录联系 (row button) | Log contact | Log Contact | 记一次联系 |
| 标记完成 | Mark done | Mark as Done | 标记完成 |
| 推迟提醒 | Remind me later | Remind Me Later | 推迟提醒 |
| 忽略本次 | Skip this time | Skip This Time | 忽略本次 |
| 查看资料 | View profile | View Profile | 查看资料 |
| 标为已取消 | Mark as cancelled | Mark as Canceled | 标为已取消 |
| 记一次往来 | Log an exchange | Log Gift or Favor… | 记一次往来… |
| 提醒设置… | Reminder settings… | Reminder Settings… | 提醒设置… |
| 更多操作 | More actions | More Actions | 更多操作 |
| 选日期… | Pick a date… | Choose Date… | 选日期… |
| 撤销 (undo bar) | Undo | Undo | 撤销 |
| 推迟 (contact dialog button) | Postpone | Remind Me Later | 推迟提醒 |
| 推迟这件事 / task menu label | Postpone this | Change Due Date | 改截止日期 |
| 完成 (Reminder settings OK) | Done | Save | 保存 |
| 记下 (quick note) | Log | Add Note | 记下 |
| 记一次联系 / 记一次互动 / 记录联系 | Log a contact / Log an interaction / Log contact | Use one term: "Log Contact"; dialog title "Log Contact with {name}" | 统一为「记一次联系」；对话框「记一次和 {name} 的联系」 |
| 超出 {n} 天 | {n} days over | {n} days overdue (same as 过期) | 过期 {n} 天 |
| 只影响「提醒」里怎么列，不改任何文件。 | Only changes what "Reminders" lists; no file is changed. | Changes only what Today lists. Your files stay the same. | 只影响「今天」里怎么列，不改任何文件。 |
| 下次联系在几天之内就列出来。… | (long) | Planned contacts and to-do due dates within this many days are listed as coming up. Set how often to keep in touch in each profile. | 下次联系和待办截止日期在这么多天之内，就列在「即将到来」。联系频率在每个人的资料里设置。 |
| 今天 (section) | Today | Get in Touch Today | 今天要联系 |
| 提前提醒 | Remind ahead | Show Ahead | 提前列出 |
| 哪天再提醒你联系 {name}？ | When should forest remind you to get in touch with {name}? | When should Forest remind you to contact {name}? | 哪天再提醒你联系 {name}？ |

Notes on the table:
- **Ellipses.** 记一次往来 opens a dialog that needs more input, so it takes an ellipsis. Menus: "Append an ellipsis … when the action requires more information." The same applies to 记录联系 in the ⋯ menu of 最近互动 rows, which opens ContactDialog: "Log Contact…". On the row button itself, HIG buttons allow the ellipsis too.
- **Title-style capitalization.** Menus: "use title-style capitalization". This applies to every menu and button label in the table.
- **"Canceled" spelling.** Use it only if en.py is otherwise US English. "Forest" capitalisation is a brand decision; it currently appears lowercase in strings. [decide]

## 3. What already follows HIG (keep)

- **Status is never colour alone.** Every pill carries text ("4 days overdue", "In 3 days", "今天截止"), and overdue contrast is 4.77:1 (light) and 5.0:1 (dark). This satisfies Accessibility: "Avoid using only color".
- **Secondary actions are grouped well.** The ⋯ menu groups 推迟 / 忽略 above a separator and 查看资料 below it. Postpone choices sit in a single-level submenu with concrete dates ("明天（3/6）"), "选日期…" carries its ellipsis, and dates not later than the current one are hidden (context menus: "hide unavailable menu items").
- **Edits are reversible.** Every action writes immediately and offers Undo with a result sentence. Destructive-feeling actions (忽略本次, 标为已取消) need no confirmation because they can be undone, as Feedback says: "don't warn people when data loss is the expected result".
- **Dialogs behave like macOS dialogs.** The primary button is last, `setDefault(True)` for Return, Esc cancels, and the date field gets initial focus with its text selected in PostponeDialog. Validation messages say what to do ("要选 2027-03-06 或更晚的日子").
- **Accessible keyboard reach.** The ⋯ button has an accessible name and a tooltip. Row buttons and ⋯ are in a sensible tab order (header → rows top to bottom → quick note), and every row action is reachable by keyboard.
- **Layout and appearance.** The column has a limited reading width (`_centered`). Grouped cards use inset hairlines aligned to the text, not the avatar. Hint and detail contrast is ≥ 6:1 in both appearances, and dark mode keeps the same hierarchy.
- **Privacy.** The page never writes on its own (`act` → MainWindow → `_change_person` re-reads the file fresh and refuses read-only files).
# Person page — HIG audit

Area: the person page (header, the Profile/Notes switch, the save state, the profile cards, Important dates, Follow-ups, Exchanges, the Notes view, the avatar menu and crop dialog, and the unsaved-changes flow).

How I checked it: I rendered alex-morgan, chen-yu, wang-xiao and lena-fischer in zh/en and light/dark, at 1180 px and at "720" px, with a long English name and with extra exchanges and follow-ups added, including overdue ones, "They promised me" ones and a long item. I also rendered the inline edit and postpone rows, the Notes view and its preview, the dialogs (unsaved changes, crop, exchange, important date, add field, contact), the menus, and close-ups of keyboard focus on 10 controls. Then I walked the Tab chain and read the accessible names in a script.

Shots are in `/tmp/audit/person/shots/`. Scripts are in `/tmp/audit/person/scripts/s1–s6.py`. The focus close-ups are `focus-sheet-{light,dark}.png`.

## 1. Top findings (by user impact)

**1. The Exchanges table collapses at narrow widths, and the window can't get narrow [fix]**
- What the user sees:
  - At about 720 px in zh, the Content, Occasion and Notes cells wrap one character per line: 一 / 盒 / 枫 / 糖.
  - Long items are cut off ("Rec a ver lon tit…", "off hou").
  - A horizontal scrollbar appears under the page (`win-narrow-exchanges-zh-light.png`).
  - In en the window will not go below 859 px, so it is never 720 px. Two things set this minimum: the follow-up add row (text box, a due-date box fixed at 158 px or more, Calendar, Add) and the exchanges grid.
  - A long name raises the minimum width to 937 px (see finding 7).
- Rules it breaks:
  - Layout: "Design a layout that adapts gracefully and consistently."
  - Lists and tables: "When a table is narrow … you want content to remain recognizable and easy to read."
- Code: `exchanges.py:181-210` (all cells wrap, with only stretch factors), `promises.py:138` (due-date box fixed at 158 px or more), `editor.py:407-416`.
- Fix:
  - In `ExchangePanel._rebuild`, switch to a two-line row when `self.width()` is under about 520 px. Line 1: date · type pill · item. Line 2: occasion · amount · notes in `ExchangeMeta` style. Also set a minimum width on wrapping cells of about `fm.horizontalAdvance("M"*6)`, so a cell never wraps per character.
  - In `_Entry`, move the due date, Calendar and Add to a second line when the row is narrow (`QBoxLayout.setDirection`, as the header already does). Drop the fixed width to a minimum width.

**2. Profile fields have no accessible names; screen readers hear only "Not filled in" [fix]**
- What the user sees: none of the profile text boxes has an accessible name. That covers Name, Hometown, Email, Phone, Keep in touch, Met on and every custom field. The label beside each box is a separate `QLabel` with no buddy. Orca reads the placeholder, or nothing. Only Age has a name (`editor.py:511`).
- Tag chips announce as "osu  ×" (`widgets.py:152`). The crop view and the zoom slider have no names either.
- Rules it breaks:
  - Accessibility: "…verify that your interface elements are appropriately labeled."
  - Text fields: "…include a separate label describing the field to remind people of its purpose."
- Code: `editor.py:160-178` (`_Card.add_row`), `widgets.py:148-157`, `avatars.py:282`.
- Fix:
  - In `add_row`, when there is a label, call `lab.setBuddy(widget)`. Then set `setAccessibleName(label)` on the widget's input: `widget.line` for DateEdit/DaysEdit, `widget.input` for TagEdit, otherwise the widget itself.
  - Chips: `setAccessibleName(tr("删除{label}「{v}」", …))` → "Remove tag osu". Show the "×" only visually.
  - Slider: `setAccessibleName(tr("缩放"))`.

**3. Tab order skips the follow-up and exchange rows, then reaches them last [fix]**
- What the user sees: Tab goes from the Keep in touch field to the direction picker, the add row, + Log an exchange, all of Work, all of Other and + Add field. Only then does it reach the ticks and ⋯ menus of the follow-ups and exchanges, which sit far above. After that comes Delete…
- Cause: the panels' rows are rebuilt after the form, so Qt appends them to the end of the focus chain.
- Rule it breaks: Keyboards, "Let people use the keyboard alone to navigate and interact with your app."
- Code: `editor.py:437-438` (`refresh()` calls `_refresh_tasks` / `_refresh_exchanges` after `_build_form`), `promises.py:431-447`, `exchanges.py:166-204`.
- Fix: at the end of `refresh()`, and after `_reload_body()`, rebuild the chain in visual order. Walk `self.column`'s focusable descendants sorted by `mapTo(self.column, QPoint()).y()` and then `x()`, and call `QWidget.setTabOrder` on each pair. Add a test that the first `PromiseCheck` comes before the Work fields.

**4. Keyboard focus is invisible on some controls and a hair-thin change on others [fix + shared]**
- What the user sees (`focus-sheet-light.png`):
  - **Calendar** (`#CalendarButton`) and the custom field's **×** (`#RemoveField`) show no focus at all. Their ID rules (`theme.py:400, 420`) outrank the generic `QToolButton:focus` rule at `theme.py:474`.
  - The avatar's focus ring draws as a **square** box around the round avatar (`theme.py:444-446`: radius 38px on a 76 px button with a 2 px border).
  - On ordinary and pill buttons, focus only turns the 1 px border from #d6d6dc to #59595e.
  - The round tick looks the same focused as hovered (`promises.py:83`).
- Rules it breaks:
  - Focus and selection: "use a focus ring for a text or search field". The halo "displays a customizable outline around the component".
  - Accessibility: "evaluate your app to ensure it works well with Full Keyboard Access."
- Fix:
  - [fix] Add `#RemoveField:focus, QToolButton#CalendarButton:focus { border: 1px solid {t.secondary}; }`.
  - [fix] Avatar: use `border-radius: 36px`, or paint the ring in `_AvatarButton.paintEvent`.
  - [fix] Tick: when focused, draw a second 2 px accent ring outside the circle.
  - [shared] Make focus on buttons, chips and segments a 2 px accent ring, as text fields already have (`#Card QLineEdit:focus`).

**5. Deletes on the page can't be undone, and Esc wipes typed text [fix + decide]**
- What the user sees:
  - "删除" in a follow-up's ⋯ menu, in an exchange's ⋯ menu, on an important date, and a click anywhere on a tag chip each remove the item at once, with no confirmation and no undo. The change is only in the unsaved document.
  - The only way back is "不保存", which also throws away every other edit.
  - Ctrl+Z does nothing: `_reload_body` calls `setPlainText`, which resets the notes' undo stack.
  - There is no Edit menu with Undo.
  - Esc in the follow-up add row clears the typed text (`promises.py:172-176`), with no way back.
- Rules it breaks:
  - Undo and redo: "People generally expect to undo every action they've performed since taking a logical step like opening a document or saving their work."
  - Alerts: "Avoid displaying alerts for common, undoable actions". This means undo is the expected answer here, not a confirmation dialog.
- Code: `editor.py:357, 743-750, 974-1055`, `promises.py:443`, `widgets.py:157`.
- Fix:
  - [fix] Reuse Today's `#UndoBar` pattern (`today_view.py:312`). After a delete, show "已删除「{item}」 [撤销]" under the card for about 8 s. Undo restores the previous body/frontmatter snapshot that `_change_promises` / `_change_exchanges` / `_save_important_dates` already have before calling `change`.
  - [fix] A chip should remove only when its × is clicked, not when its text is clicked. When the input is empty, Backspace removes the last chip.
  - [fix] Esc in the add row should clear the text only when it is already empty; otherwise just blur.
  - [decide] Add an Edit menu (Undo/Redo, Cut/Copy/Paste) to the menu bar. This crosses areas.

**6. Important dates show content as small grey hint text, and the actions outweigh it [fix]**
- What the user sees (`card-dates-en-light.png`): each saved date ("Work anniversary · 2025-06-01 · Yearly · 7 days ahead") is set in `Hint` style: 12 px, secondary grey, the same as the explanatory line above it. Its Edit and Delete buttons are larger, full-colour text. The eye goes to the buttons, not the dates.
- Rule it breaks: Typography, "Adjust font weight, size, and color as needed to emphasize important information and help people visualize hierarchy."
- Code: `editor.py:705-717`.
- Fix:
  - Use `ReminderTitle`/`ExchangeText`, size 14 and text colour, for the title.
  - Put "date · repeat · lead" in `ReminderDetail`.
  - Replace the two text buttons with the same `⋯` `RowMenu` (Edit…, Delete) that follow-ups and exchanges use, so all three lists behave alike.

**7. A long name pushes the header buttons into a squeezed column [fix]**
- What the user sees (`header-longname-en-light.png`): "Alexandra Catherine Montgomery-Fairweather the Third" wraps to 5 lines at 1180 px while the buttons stay on the same row. At 720 px the window can't shrink below 937 px.
- Cause: the layout decision uses a fixed `"M"*16` guess for the name.
- Rule it breaks: Layout, "Design a layout that adapts gracefully…"
- Code: `editor.py:407-416`.
- Fix: replace the `"M"*16` guess with `min(self.title.fontMetrics().horizontalAdvance(self.title.text()), available*0.6)`, so a long name drops the actions to their own row under the name. Also give `self.title` `QSizePolicy.Ignored` horizontally so it never raises the window minimum.

**8. The important-date dialog doesn't match any other dialog, and its button order is reversed [fix]**
- What the user sees (`dlg-date-zh-light.png`):
  - A bare `QFormLayout` with no title or explanation, in a cramped window.
  - The placeholder is cut ("如：生日、纪念日、…").
  - The date is a plain text box with no Calendar button.
  - The buttons read "确定 | 取消": the default button comes first, the opposite of every other dialog (Cancel, then a primary verb).
  - The error text is not red.
- Rules it breaks:
  - Alerts: "Avoid using OK as the default button title… A specific button title… helps people understand the action."
  - Buttons: primary-role guidance and consistent placement.
- Code: `important_dates.py:19-49`.
- Fix:
  - Rebuild it as a `_FormDialog` subclass in `dialogs.py` (title 添加重要日期 / 编辑重要日期, the card, `DateEdit`, `ChevronCombo`).
  - Action button "添加" / "保存" (en "Add" / "Save"), Cancel on the left.
  - Open it through `Prompter` like `exchange()`, so the editor no longer calls `exec()` itself and tests can answer it.

**9. Notes preview has no margin, so the text touches the card edge [fix]**
- What the user sees (`win-notes-preview-zh-dark.png`): in Preview, the text starts at the card's left border. The editor has a 20 px margin; the preview's measured `documentMargin()` is 4.0.
- Cause: `SafeBrowser.show_markdown` replaces the document, which drops the margin set in `editor.py:370-374`.
- Rule it breaks: Layout, "Group related items… using negative space…"; content should keep its margins.
- Code: `preview.py:28-33`.
- Fix: in `show_markdown`, add `doc.setDocumentMargin(self.document().documentMargin())` before `self.setDocument(doc)`, or keep the margin in `SafeBrowser.__init__`.

**10. Exchange type labels look different for "given" and "received" [fix]**
- What the user sees: received types (收礼, 受邀, 受助) are green filled pills. Given types (送礼, 请客, 帮忙) use tone "soon", which has a transparent background, so they read as plain grey text in the pill's column (`col-alex-data-en-dark.png`). Rows look inconsistent, and green reads as a status ("good", "done") rather than a direction.
- Rule it breaks: Color, "Avoid relying solely on color to differentiate between objects…". The wording also differs, so this is mostly a consistency problem.
- Code: `exchanges.py:41-47, 178`, `theme.py:383`.
- Fix: draw every type as the same neutral pill (`tone="neutral"`), or as plain secondary text. If direction should be visible at a glance, add a ↗/↙ glyph before the label instead of a colour.

**11. Two different "Save"s, and two primary buttons on screen [fix]**
- What the user sees: editing a follow-up inline shows a blue primary "保存" (Save) next to its text, while the page's own primary "保存" is visible at the top (`promises-edit-zh-light.png`). The inline one only puts the text back into the unsaved notes; it writes nothing to disk.
- Rule it breaks:
  - Buttons: "Assign the primary role to the button people are most likely to choose."
  - Writing: "Prioritize clarity…"
- Code: `promises.py:502`.
- Fix: label the inline button "完成" / "Done" and drop its primary style (`setProperty("primary", False)`; Return still submits).
  - The same applies to "Postpone" (`promises.py:214`) and the add row's "Add" (`promises.py:140`): keep them as plain buttons, since Return already submits.

**12. Age looks like an empty field you can fill in, but you can't [fix]**
- What the user sees: Age shows "未填写 / Not filled in" exactly like Hometown above it, but it is read-only and worked out from the birthday. Clicking it does nothing, and the user isn't told why.
- Rule it breaks: Entering data, "Be clear about the data you need."
- Code: `editor.py:510`.
- Fix: use the placeholder "填写完整生日后自动计算" / "Calculated from a full birthday" and keep the tooltip.

**13. The crop dialog can't be used without a mouse [fix]**
- What the user sees: `CropView` has `NoFocus`, so the photo can only be moved by dragging. Only zoom works from the keyboard, through the slider.
- Rule it breaks: Accessibility, "Let people use the keyboard alone to navigate and interact with your app."
- Code: `avatars.py:192-280`.
- Fix:
  - `setFocusPolicy(StrongFocus)`.
  - Arrow keys call `move_by(±8, …)` (±32 with Shift); +/- zoom.
  - Draw the round window's ring in the accent colour when focused.
  - Add `setAccessibleName(tr("头像取景"))`.
  - Add "或用方向键" to the dialog's explanation.

**14. Card order splits the profile with the activity lists [decide]**
- What the user sees: the cards run 身份 → 基本信息 → 重要日期 → 联系方式 → 待跟进事项 → 人情往来 → 工作 → 其他. Work (role and organisation, which feed the subtitle) sits below two long, growing lists. As exchanges and follow-ups pile up, Work drifts out of reach.
- Rule it breaks:
  - Layout: "Order content by relative importance" and "Group related items".
- Code: `editor.py:66-74` (`PROMISES_AFTER`).
- Options:
  - (a) Put all the field cards first, then Follow-ups and Exchanges.
  - (b) Put the two activity cards straight after Identity, as "what's going on with this person", then the fields.
  - Either way, the field cards stay together.

## 2. Strings (en.py key → proposed English / Chinese)

| zh key (en.py line) | Now | Proposed en | Proposed zh | Why |
|---|---|---|---|---|
| 记一次互动 (177) | Log an interaction | Log an Interaction… | 记一次互动… | Opens a dialog; title-style English buttons |
| 记一次往来 (194) | Log an exchange | Log an Exchange… | 记一次往来… | Same |
| ＋ 记一次往来 (226) | + Log an exchange | + Log an Exchange… | ＋ 记一次往来… | Opens a dialog |
| ＋ 添加重要日期 (328) | + Add important date | + Add Important Date… | ＋ 添加重要日期… | Opens a dialog |
| ＋ 添加资料 (1194) | + Add field | + Add Field… | ＋ 添加资料… | Opens a dialog |
| 选择图片… (467) | Choose a picture… | Choose Picture… | (keep) | Title-style menu item |
| 移除头像… (481) | Remove photo… | Remove Photo… | (keep) | Title-style |
| 标为已取消 (1157) | Mark as cancelled | Mark as Cancelled | (keep) | Title-style menu item |
| 用作头像 (259) | Use as photo | Use as Photo | (keep) | Title-style button |
| 不保存 (294) | Don't save | Don't Save | (keep) | macOS standard wording |
| 显示全部 {n} 条 / 收起 (227-228) | Show all {n} / Show fewer | Show All {n} / Show Fewer | (keep) | Title-style |
| 确定 (331), in DateDialog | OK | Add / Save | 添加 / 保存 | Vague "OK" (alerts chapter) |
| 保存 in the inline follow-up edit (promises.py:502) | Save | Done | 完成 | Clashes with the page's Save |
| 日历 (864), a button | Calendar | Choose Date… (or a calendar icon with this name) | 选择日期… | Buttons should be verbs; it opens a dialog |
| 编辑 in the exchange ⋯ menu and on important dates | Edit | Edit… | 编辑… | Opens a dialog (the follow-up 编辑 is inline: no ellipsis) |
| 点击删除 (868), chip tooltip | Click to remove | Remove "{tag}" | 删除「{tag}」 | Name the item; avoid "Click" |
| 未填写 for Age (372 reused) | Not filled in | Calculated from a full birthday | 填写完整生日后自动计算 | Finding 12 |
| 编辑或删除 (229) | Edit or delete | More Actions | 更多操作 | Match the follow-up ⋯ menu; the menu is the action |

All other strings in the area are fine. Notably, the dialog titles are already questions with a verb button ("Save your changes to …?"), and "Delete…" carries the right ellipsis.

## 3. Already follows HIG — keep it

- The unsaved-changes dialog reads "Don't Save | Cancel | Save". Save is the default for Return, Esc cancels, and Don't Save is the only destructive (red) button. This is the macOS pattern. The window title is also marked with "* " when there are changes.
- The save state is always visible: "Saved", "Unsaved changes" in the accent colour, or "Read-only", next to a Save button that is enabled only when there is something to save, with Ctrl+S in its tooltip.
- One readable column with a capped width (720 px). Right-aligned secondary labels beside left-aligned values that line up across cards (`VALUE_INSET`). Hairlines are inset under the value column. Card titles are in sentence case with no punctuation (Boxes).
- Overdue and due states use text plus colour ("4 days overdue", "Due Mar 20"), and cancelled follow-ups also get a dash and strikethrough, so the state never depends on colour alone.
- Inline validation: date and day fields turn red as you type, with a tooltip explaining the format. Add, Postpone and dialog OK buttons stay disabled until the input is valid (Entering data: "Dynamically validate field values").
- Removing an avatar asks first and says the original photo is untouched. Avatars are re-encoded without metadata. Preview links need confirmation, and remote images are blocked. Keep all of this; it is privacy-first.
- Read-only files get a banner that says why, and every control that would write is disabled.
- The ⋯ row menus, the follow-up ticks and the avatar have accessible names. Esc cancels inline edit and postpone rows, and Return submits them.
- Amount stays hidden behind "+ Amount" until it is needed (Disclosure: "hide details until they're relevant").
# HIG audit: dialogs and alerts

Area: `src/forest/gui/dialogs.py` (`_Shell`, `_FormDialog`, all dialogs, `Prompter`), `vault_dialogs.py`, `storage.py` (`confirm`, `password`, `new_password`, `TrashDialog`), `important_dates.py` `DateDialog`.
Evidence: renders in `/tmp/audit/dialogs/shots/` (zh/en x light/dark), key/focus probes in `/tmp/audit/dialogs/probe-*.txt`, scripts in `/tmp/audit/dialogs/scripts/`. HIG text from `/tmp/hig/*.txt`.

## 1. Findings (by user impact)

### 1. Password prompts are bare Qt input boxes: English "OK/Cancel" in the Chinese UI, and one typo throws the whole flow away [fix]
- What users see: unlocking, locking, creating and re-keying an encrypted library all use `QInputDialog.getText`. No translator is installed, so the zh UI shows English **OK / Cancel** (`qinput-password-zh-*.png`). The box is 200 px wide, shows no title in the body, and does not say which library it unlocks. Button order follows the desktop's Qt platform theme (the render shows OK | Cancel, the opposite of every other dialog here). `new_password` asks twice in two separate boxes. If the password is too short or the two entries differ, an alert appears and the flow ends (`return None`). In `new_library` the folder was already picked, so the user starts over. A wrong password in `unlock_private` also ends in an alert and the library does not open.
- HIG: Alerts › Buttons: "Avoid using OK as the default button title unless the alert is purely informational." Writing: "Show errors right next to the field, and instruct people how to enter the information correctly." Entering data: "Dynamically validate field values."
- Where: `storage.py:29-46`, `:108`, `:147-152`, `:167`, `:185-194`.
- Fix: replace `password()` and `new_password()` with a `_PassphraseDialog` subclass in `vault_dialogs.py`. It already has the secure field (`_password_field`), the show toggle, the live hint (`ExportDialog._update_hint`) and clearing on close.
  - Unlock: title 打开加密库 / "Open Encrypted Library". The text names the library folder. Action button 解锁 / "Unlock". A wrong password keeps the dialog open, shows 密码不对 in `self.error` and selects the field. Do this on the lock screen too (`IdleLock.lock` already loops, so keep the loop and change only the widget).
  - New: 密码 + 再输一次 in one dialog. Action 创建 (create) or 更改密码 (change). For change, add a 当前密码 row to the same dialog.
  - Errors go inline; no follow-up alerts.

### 2. `storage.confirm()` makes Cancel the accent default on the leading side and paints every action red, "Copy" included [fix]
- What users see: in 移入回收站？, 退出 forest？ (lock screen), 复制到新的加密库？, 导出未加密的资料？, 永久删除所选笔记？ and the 速记 recovery alert, the highlighted Return button is **Cancel**, on the left. The action is a red outline button on the right (`confirm-trash-*.png`, `confirm-lockquit-*.png`). Non-destructive 复制 is red too. `UninstallDialog` has the same Cancel-default layout (`uninstall-*.png`).
- HIG: Alerts: "Always place the default button on the trailing side of a row." "Note that you don't want to make a Cancel button the default button. If you want to encourage people to read an alert and not just automatically press Return to dismiss it, avoid making any button the default button." "Use the destructive style to identify a button that performs a destructive action…" Buttons: "Don't assign the primary role to a button that performs a destructive action."
- Where: `storage.py:23-26`; callers `:110, :157, :200, :209, :282`, `main_window.py:592`, `capture_page.py:638`; `dialogs.py:429-430`.
- Fix: `confirm(parent, title, message, button, destructive=False)` returns choices `[("cancel", tr("取消"), ""), ("ok", button, "danger" if destructive else "primary")]`.
  - Pass `destructive=True` for 永久删除, 退出 (lock), 卸载 and 删除 (capture). These end with no default button, the same as `delete_model`.
  - 复制 becomes the primary default.
  - `UninstallDialog`: `add_button(tr("取消"), self.reject)` as a plain button, then 卸载 as danger.
  - 导出明文: see [decide] in finding 10.

### 3. English alert buttons are cut off ("scard my chang", "ve as a co") [fix]
- What users see: in English, the four-button conflict alert truncates every label (`conflict-en-light.png`). Any alert whose labels add up to more than its width will do the same.
- Cause: `add_button` calls `b.setMinimumWidth(84)`. That replaces the button's minimum size hint, so the layout may shrink buttons to 84 px whatever their text (probe: hint 182 px, laid out at 143 px).
- HIG: Buttons: "Ensure that each button clearly communicates its purpose."
- Where: `dialogs.py:74`.
- Fix: after setting properties, call `b.ensurePolished()` and then `b.setMinimumWidth(max(84, b.sizeHint().width()))`. Better still, drop the call and put `min-width` in the QSS for dialog buttons. See also finding 9 (four buttons).

### 4. Tab order and first focus are wrong in five forms; Trust takes Return on open [fix]
- What users see:
  - 记一次互动: focus starts in 场合. Tab goes 内容 → 取消 → 记下 → **日期** (the date comes after the buttons).
  - 记一次往来: 日期 and 类型 come after 记下.
  - 加密导出: 保存到 and 显示口令 come after 导出.
  - 从加密文件导入: opens with focus on **导入**, with the empty file field reached only after the show toggle.
  - 信任模型: opens with focus on **信任**, so Return immediately trusts an unknown model file before the SHA-256 field is reached.
- HIG: Text fields: "Ensure that tabbing between multiple fields flows as people expect." Accessibility: "Let people use the keyboard alone to navigate and interact with your app."
- Where: `dialogs.py:96-100` (`_FormDialog.add_row`), `:120-129`, `:223-280`, `:376-378`; `vault_dialogs.py:122-136`, `:179-189`.
- Fix:
  - In `_FormDialog`, record each row's focus widgets (for `DateEdit` the line, then the calendar button; for `_PathRow` the edit, then 选择…). After building, chain them with `QWidget.setTabOrder`: fields in row order → leading extras (＋ 金额) → 取消 → primary.
  - `ImportDialog`: `self.source.edit.setFocus()`.
  - `TrustDialog`: `self.official.setFocus()`.

### 5. No dialog field has an accessible name [shared]
- What users see (screen reader / Voice Control): every `QLineEdit` in these dialogs reports `QAccessible.Name == ""` (probed). The visible label (姓名, 口令, 收件人…) is a separate `QLabel` that is not a buddy. The crop zoom slider is unnamed. The validation error label is not tied to its field.
- HIG: Accessibility: "label interface elements appropriately", "verify … that your interface elements are appropriately labeled".
- Where: `editor.py:171-176` (`_Card.add_row`, used app-wide); `avatars.py:282-287`.
- Fix:
  - In `_Card.add_row`: `lab.setBuddy(focus_target)`. If the widget's own `accessibleName()` is empty, also call `setAccessibleName(label)` on the inner editable child (for `DateEdit` that is `.line`, for `_PathRow` it is `.edit`).
  - `zoom_slider`: `s.setAccessibleName(tr("缩放"))`.
  - On a validation error: `field.setAccessibleDescription(msg)`.

### 6. Validation errors appear under the card, away from the field, and the field is not marked [fix]
- What users see: 创建 or 记下 with a bad value prints red text below the card (`newperson-error-*.png`, `exchange-error-*.png`). Nothing shows which field is wrong, and focus does not move there. The theme already has an invalid-field style that these dialogs do not use.
- HIG: Writing: "display it as close to the problem as possible … Show errors right next to the field." Entering data: "Dynamically validate field values."
- Where: `dialogs.py:102-111`; every `validate()`; `vault_dialogs.py:159-169, 213-227`; theme rule `theme.py:410`.
- Fix: let `validate()` return `(message, widget)`. `_try_accept` then sets `widget.setProperty("invalid", True)`, re-polishes, focuses the widget and calls `selectAll()`. It clears the mark on the widget's `textEdited`. Keep the message line but put it right under the card row.

### 7. 重要日期 dialog does not match the other dialogs: "确定/OK", platform button order, no date picker [fix]
- What users see (`date-*.png`):
  - No bold title or explanation.
  - A 268 px `QFormLayout`.
  - `QDialogButtonBox` with **确定 | 取消**: vague "OK", no accent, and the order flips with the desktop theme.
  - The date is a plain `QLineEdit` where every other dialog uses `DateEdit` with a calendar.
  - One generic error for both fields, which in English overlaps the spin box and is clipped (`date-error-en-light.png`).
- HIG: Alerts › Buttons: "Avoid using OK as the default button title…". Sheets: the Done button "dismisses a sheet after completing a task", always paired with Cancel. Writing: "Build language patterns."
- Where: `important_dates.py:19-60`.
- Fix: rebuild on `_FormDialog`.
  - Title 添加重要日期 / 编辑重要日期; action 添加 / 保存.
  - `DateEdit` for the date.
  - 提前提醒 as a `QSpinBox` with suffix `tr(" 天")`, like `ReminderSettingsDialog`.
  - Per-field errors through finding 6.

### 8. Error alerts have vague titles and checklist-style messages [fix]
- What users see:
  - 无法解锁 / "Can't unlock" — "Please check the password, the library's integrity and Argon2id support."
  - 修改失败 / "Could not change", 未完成 / "Not finished", 设置失败 / "Could not change the setting".
  - Each lists every possible cause, with jargon, and does not say what to do. The common case (wrong password) is not singled out, although `vc.WrongPassphraseOrDamaged` and `vc.KdfUnavailable` exist.
- HIG: Alerts: "Write a title that clearly and succinctly describes the situation… describe what happened, the context in which it happened, and why. Avoid writing a title that doesn't convey useful information." Writing: "avoiding jargon", "be clear about what someone can do to fix it".
- Where: `storage.py:152, 178, 194, 205, 221, 235, 275, 288, 290`.
- Fix: catch the specific exceptions and use one sentence per cause. Wrong password goes inline (finding 1). Wording is in section 2.

### 9. The conflict alert has four buttons [decide]
- What users see: 放弃我的修改 · 查看差异 · 取消 · 另存为副本. That is four choices, and "查看差异" opens a second modal on top of the alert (`conflict-*.png`).
- HIG: Alerts: "alerts display a title, optional informative text, and up to three buttons." For macOS, alerts can "Append a custom view if it's necessary to provide additional information." Sheets: "Display only one sheet at a time."
- Where: `dialogs.py:474-482`, `:484-493`.
- Fix options:
  - (a) Keep 放弃修改 (leading, red) · 取消 · 另存为副本 (default). Show the diff in a collapsed 显示差异 disclosure inside the alert, as an accessory view.
  - (b) Keep the button but title it 查看差异… and place it apart on the leading side, as is done for ＋ 金额.

### 10. Alerts used for routine, undoable or purely informational events [decide]
- What users see:
  - A confirmation before 移入回收站. It is undoable from 回收站, and the app already shows a notify toast after it.
  - Modal "OK" alerts for 已另存为副本, 已添加到应用菜单, and 已导出 N 人 (that last one repeats the passphrase warning the export dialog already showed).
  - 导出未加密的资料？ is a real privacy decision but is red and Cancel-default like a delete.
- HIG: Alerts: "Avoid using an alert merely to provide information." "Avoid displaying alerts for common, undoable actions, even when they're destructive."
- Where: `storage.py:209-211`; `main_window.py:817, 1368`; `vault_dialogs.py:299-304`; `storage.py:200`.
- Fix:
  - Drop the trash confirmation and keep `notify(...)`. Add an 撤销 (undo) action if the notify bar supports one.
  - Turn the success alerts into `notify()`. For export, keep the path in the toast.
  - 导出明文: action 导出明文 as primary with no default (Cancel plain, leading).

### 11. Unfinished-capture recovery alert at library open is titled just "速记" [decide]
- What users see: when a library opens with a pending capture archive, an alert appears.
  - Its title is the feature name, 速记.
  - Its text is 发现未完成的归档。仅在信任此库时恢复原文件并移除该次新增的人物。, which is jargon and an instruction rather than a situation.
  - Cancel is the default and 恢复 is red. Cancelling means the library does not open at all, which the alert never says.
  - A failure shows another alert titled 速记.
- HIG: Alerts: "Write a title that clearly and succinctly describes the situation." "Avoid showing an alert when your app starts."
- Where: `main_window.py:592`, `:597`.
- Fix: title 上次速记归档没有完成 ("Last Capture Filing Didn't Finish"). Text 可以把这次归档改过的笔记恢复原样，并移除它新建的人物。不恢复就不会打开这个库。 Buttons 取消 · 恢复并打开 (primary, unless the owner considers the revert destructive).

### 12. 回收站 dialog: stretched buttons, 恢复 is the silent default, buttons enabled with nothing selected [fix]
- What users see (`trashdlg-*.png`):
  - A plain `QDialog` with no title or explanation in the body.
  - An unlabeled retention combo box.
  - Three full-width buttons, 恢复 | 永久删除… | 关闭. 恢复 is the default because of autoDefault.
  - 恢复 and 永久删除… stay enabled with no selection and then do nothing.
- HIG: Entering data: "make the button available only after people enter the data you require." Alerts/Buttons: default on the trailing side; "use a button that has a prominent visual style for the most likely action."
- Where: `storage.py:239-290`.
- Fix:
  - Build on `_Shell`: title 回收站; text 到期的笔记会在下次打开库时永久删除。; retention as a labeled `_Card` row 保留时间.
  - Buttons: 永久删除… (danger) and 恢复 on the leading side, enabled only while a row is selected. 完成 is the trailing primary.
  - Return in the list should not restore.

### 13. Avatar crop cannot be positioned from the keyboard [fix]
- What users see: `CropView` has `NoFocus` and no key handling. Moving the photo needs a mouse drag; zoom works only through the unnamed slider (`crop-*.png`).
- HIG: Accessibility: "Let people use the keyboard alone to navigate and interact with your app."
- Where: `avatars.py:192` (`CropView`), `dialogs.py:450-460`.
- Fix:
  - `setFocusPolicy(Qt.StrongFocus)`.
  - Arrow keys pan 4 px, Shift+arrow 20 px; `+` and `-` zoom.
  - Draw a focus ring on the circle; put the view first in the tab order.
  - Text: 拖动或用方向键调整位置，用滚轮、＋/－或滑块缩放。

### 14. The focus indicator on dialog buttons is a 1 px color change, invisible on the default button [shared]
- What users see: every alert opens with focus on its accent default button. The focus style is `border: 1px solid secondary`, which barely shows on an accent fill. On plain buttons it is a gray-to-darker-gray 1 px border (`unsaved-tab1-*.png`).
- HIG: Focus and selection: "Indicate focus using visual appearances that are consistent with the platform." macOS draws an accent-colored ring around the control.
- Where: `theme.py:474-476`.
- Fix: in the shared QSS, use `border: 2px solid <accent ring>` with padding reduced by 1 px so the button does not jump. For `[primary="true"]:focus` use a contrasting ring (`t.text` mixed with the accent).

## 2. Strings

English buttons should use title-style capitalization; commands that open another window or app take "…" (HIG Buttons/Alerts).

| key (zh) | en.py now | proposed en | proposed zh |
| --- | --- | --- | --- |
| 不保存 | Don't save | Don't Save | 不保存 |
| 放弃我的修改 | Discard my changes | Discard Changes | 放弃修改 |
| 查看差异 | Show differences | Show Differences… | 查看差异… |
| 另存为副本 | Save as a copy | Save as Copy | 另存为副本 |
| 不保存，直接导出 | Export without saving | Export Without Saving | 不保存并导出 |
| 保存后导出 | Save, then export | Save and Export | 保存并导出 |
| 移入回收站 | Move to trash | Move to Trash | 移入回收站 |
| 导出明文 | Export unencrypted | Export Unencrypted | 导出明文 |
| 永久删除 / 永久删除… | Delete for good(…) | Delete Permanently(…) | 永久删除(…) |
| 打开邮件程序 | Open mail program | Open Mail App… | 打开邮件程序… |
| 用作头像 | Use as photo | Use as Photo | 用作头像 |
| 现在重启 | Restart now | Restart Now | 现在重启 |
| 打开这个库 | Open this library | Open Library | 打开库 |
| 确定 (DateDialog) | OK | Add / Save | 添加 / 保存 |
| Qt "OK"/"Cancel" (QInputDialog) | OK / Cancel | Unlock / Cancel; Create / Cancel | 解锁 / 取消; 创建 / 取消 |

Titles that are fragments need title case in English: 加密导出 "Encrypted Export", 从加密文件导入 "Import from Encrypted File", 新建联系人 "New Contact", 记一次互动 "Log an Interaction", 记一次往来 "Log an Exchange", 添加资料 "Add Field", 调整头像 "Adjust Photo", 提醒设置 "Reminder Settings", 准备发送 "Prepare Email", 添加重要日期 "Add Important Date".

Alert wording:
- 未保存的修改将丢失。取消可返回解锁。: this explains a button (HIG: "Avoid explaining alert buttons"). Use 未保存的修改会丢失。 / "Unsaved changes will be lost."
- 卸载 text 点「卸载」会把它们一起删掉: use 下面这些会一起删除。删掉的模型要重新下载才能再用，删完 forest 会退出。 / "These items will be deleted. Deleted models must be downloaded again. forest quits afterwards."
- delete_model 以后要用，再点「下载」就行 / just click “Download”: refer to the button without quotes, "…choose Download in Models." Optional.
- 无法解锁 + Argon2id text: 无法打开这个加密库 / "Couldn't Open the Encrypted Library", 文件可能损坏，或这台电脑缺少需要的加密支持。 (wrong password goes inline: 密码不对，请重试。 / "The password is incorrect. Try again.").
- 修改失败: 密码没有更改 / "Password Not Changed" + 当前密码不对。 when that is the cause.
- 未完成 (trash): 没能恢复这条笔记 / 没能删除这条笔记 ("Couldn't Restore the Note" / "Couldn't Delete the Note").
- 设置失败: 保留时间没有更改 / "Retention Period Not Changed".
- 速记 (`main_window.py:592/597`): see finding 11.
- `storage.py:35, 39` hard-code "12 个字符": use `{min}` = `vc.MIN_PASSPHRASE`, as `vault_dialogs.py` does.
- [decide] Terminology: the encrypted library says 密码 / password, while encrypted export says 口令 / passphrase, for the same kind of secret with the same minimum. Pick one (HIG Writing: "Create a list of common terms… keep your language consistent").

## 3. Already follows HIG (keep)
- Unsaved-changes alert: 不保存 on the leading side (red), 取消, and 保存 as the trailing default, the macOS layout.
- Return always fires the default button, even when another button has focus; Space fires the focused button; Esc cancels every `_Shell` dialog and maps to "cancel" (probed).
- Delete-type alerts (删除模型, 替换已有的文件, 移除头像) have no default button, Cancel on the leading side and a red verb on the trailing side, as HIG recommends for reading before confirming.
- Button titles are mostly specific verbs (删除, 替换, 下载, 信任, 创建, 记下, 导出, 导入); the one-button informational alerts use 好 / OK.
- The language-restart alert is worded in the newly chosen language, and the safe choice 稍后 is the default.
- Passphrase fields:
  - Secure echo, sensitive-data input method hints, no context menu.
  - Never prefilled; cleared on close.
  - A show toggle, live length and match hints, and a calm warning banner.
- `confirm_link` shows the target host before opening. `MailDialog` says forest won't send anything itself (privacy).
- Placeholders give examples (`name@example.com`, `xiao-wang`); `_Shell` grows its height for wrapped text; labels use PlainText.
- Dark mode renders correctly in all `_Shell` dialogs.
- `BusyDialog` uses an indeterminate bar for the roughly one-second key derivation and cannot be dismissed mid-write.

## For the Capture review panel (notes only, no code proposal)
- `capture_page.py:638` asks one `confirm()` per removed field inside a loop, which can mean several alerts in a row. The title 删除资料 has a bare "name · field · value" fragment as its message, and the alert inherits the Cancel-default/red layout of finding 2. HIG: "Use alerts sparingly" and "Display only one sheet at a time". Consider one summary confirmation, or none, since the review panel already shows the removal.

## Not verified
- Button order of `QDialogButtonBox` under real GNOME/KDE platform themes: the offscreen render shows OK | Cancel; GNOME would show Cancel | OK.
- A live screen reader (only the `QAccessible` names were probed); large system fonts and HiDPI.
- Window-manager title bars: `_Shell` also puts the alert title in the title bar, which is not visible in the grabs.
- The clipping in finding 3 was reproduced in the harness; it follows from `setMinimumWidth(84)` overriding the minimum size hint, so it should reproduce on a real display too.
# HIG audit: Settings menu and Local model page ("settings-model")

Scope: the 设置/Settings menu and everything it opens (本地模型 page, 提醒设置 dialog, 中文字体 and 界面语言 submenus,
添加到应用菜单, 卸载 forest… dialog), plus the model dialogs (download, trust, delete, info). Storage and encryption
commands live in the 库/Library menu, not Settings. That is the right place under HIG ("If you also offer
document-specific settings, put them in the File menu"), so I only cover their wording here.

Renders: `/tmp/audit/settings-model/shots/` (zh/en x light/dark). Scripts are in `/tmp/audit/settings-model/scripts/`
(render.py for page states, menus and dialogs; probe.py for keyboard and focus; refresh.py for the folder bug).
States rendered by calling `ModelController._set(Status(...))`, `_downloads`, `_on_download_progress`, and by writing
fictional .gguf files into `store.dir`. They include default, no model, sandbox failure, verifying 42 %,
loading, ready, ready on CPU, exited, download in progress, untrusted and trusted custom files, the options card
and a 720 px window.
Not verified: a real llama-server run, a real download, the Flatpak variant, the true bundled
(AppImage) program row. My fake bundle rendered an inconsistent state, so I used
`/mnt/project-files/forest/screenshots/aio/4b-*` for that row instead. Screen reader output was checked by probing
accessibleName() only, not with Orca.

## 1. Top findings (by user impact)

### 1. Settings are spread across a menu, a content page and modal dialogs; Ctrl+, opens only the model page [decide]
What the user sees: 设置 is a menu bar menu. Each item opens something different. 本地模型… replaces the main
content area: it deselects the open person, asks about unsaved edits, and the user loses their place.
提醒设置… is a one-field modal. Font and language are radio submenus. Ctrl+, (the settings shortcut people
know) opens only the model page. The page's "设置" eyebrow suggests a settings pane, but it is not one.
- HIG settings (macOS): "When people choose the Settings item in your app's … App menu, your custom settings window
  opens. Typically, a custom settings window contains a toolbar that includes buttons for switching between views — called panes".
  Also: "people often use the standard Command-Comma (,) keyboard shortcut to open an app's settings". Also: "If your
  settings window doesn't have multiple panes, use the title App Name Settings." Also: "Restore the most recently viewed pane."
- Files: main_window.py:416-457 (menu), main_window.py:1294-1305 (`show_model` leaves the person),
  model_page.py:122 (eyebrow).
- Fix: add one non-modal "Forest Settings" window with a fixed pane bar and these panes:
  **General** (界面语言, 中文字体, 添加到应用菜单), **Reminders** (提前提醒, today's dialog body),
  **Local Model** (reuse `ModelPage` as is, minus the eyebrow).
  Open it with "设置…/Settings…" Ctrl+, and restore the last pane. On Linux there is no App menu, so put
  "设置…" as the first item of the 设置 menu, or under 库 above 退出.
  Keep 卸载 forest… as its own command. `assistant_page.open_model_page` opens the window on the
  Local Model pane. Its window's minimize/maximize are dimmed. The sidebar and the open person are no longer touched.

### 2. Dropped .gguf files never show up, despite the page promising they will [fix]
What the user sees: "Put your own .gguf files there and they show up here." They copy a file in, come back to the
page, and nothing has changed. I verified this with refresh.py: the rows stay the 3 presets after leaving and returning.
`refresh_models` only runs on `models_changed`. Nothing watches `store.dir`, and `show_model` does not refresh.
The user also has to find the folder from a long selectable path.
- HIG feedback: feedback communicates "The current status of something". Also feedback: "Show people when a command
  can't be carried out and help them understand why."
- Files: model_page.py:291, 413; main_window.py:1294.
- Fix: put a `QFileSystemWatcher` on `ctl.store.dir`, with `directoryChanged` triggering `models_changed`.
  Also call `refresh_models()` in `show_model()`. Add a flat "显示文件夹/Show Folder" button next to the folder line.
  It runs `QDesktopServices.openUrl(QUrl.fromLocalFile(dir))` and only opens the local file manager.

### 3. The 上下文 stepper has no visible arrows; its value can't be changed by mouse [shared] + [fix]
What the user sees: "按模型默认 / Model default" looks like plain text. The line edit is read-only. The
spin arrows are not drawn at rest, and when focused they show as two broken dashes (p-ctx-focus). The
提前提醒 spin box in 提醒设置 has the same broken arrows (p-reminder-spin-focus).
- HIG pop-up buttons: "Use a pop-up button to present a flat list of mutually exclusive options or states."
  Also: "Give people a way to predict a pop-up button's options without opening it."
- Files: model_page.py:37-70, 210-212; theme.py:395-398 (`#Card QSpinBox` has a border and padding set, but no
  `::up-button`/`::down-button`/arrow rules, so Qt draws broken subcontrols).
- Fix: replace `_CtxSpin` with `widgets.ChevronCombo`, one item per `CTX_STEPS`: "按模型默认", "2,048 token",
  and so on (userData = value). [shared] Style `#Card QSpinBox::up-button/::down-button` and their arrows in
  theme.py, so 提前提醒 shows a real stepper. Alternatively, set `NoButtons` app-wide and use combos.

### 4. Disabled flat buttons look enabled ("试一句/Try it", "复制日志") [shared]
What the user sees: in every state except Ready, "Try it" is drawn in full text colour. It looks clickable,
but it does nothing. I probed the pixels: the text is `#1d1d1f` = `t.text` while `isEnabled()` is False.
- HIG menus: "An unavailable menu item often appears dimmed and doesn't respond to interactions". The same
  convention applies to buttons. Also feedback: "Show people when a command can't be carried out".
- File: theme.py:430 vs 438-440. `QPushButton[flat="true"]` has the same specificity as `QPushButton:disabled`
  and comes later, so it wins.
- Fix: after line 440 add `QPushButton[flat="true"]:disabled, QPushButton[flat="true"][danger="true"]:disabled
  { color: {t.tertiary}; }`. This affects every flat button in the app.

### 5. Start is the primary action even when it can only fail; the test card is an empty block [fix]
What the user sees: on first open, the selected model is "Not downloaded", yet blue **Start** is the main button.
Clicking it gives "No model file yet". A ~90 px card with only "Q: Introduce yourself…" and a dead "Try it"
sits between the status and the model list in every state but Ready.
The model radios go grey while running, with no explanation.
- HIG feedback: "Show people when a command can't be carried out and help them understand why". It is better to say
  this before the click than after. Also settings: "Aim to provide default settings that give the best experience".
- Files: model_page.py:302-332 (`show_status`), 180-196 (test card); llm_control.py:185-193.
- Fix: in `show_status`, compute `m = ctl.current_model()`. If `not m.present` or `m.expected is None`, disable
  `btn_start` and put the reason in `hint` while idle: "先下载 Gemma 4 12B QAT，或在下面选一个已下载的模型。" /
  "Download Gemma 4 12B QAT first, or choose a downloaded model below.". Use "先信任…" for an untrusted file.
  Set `test_card.setVisible(st.phase == "ready")`, and clear `test_a` when the phase leaves ready, because a
  stale answer currently shows in Exited (m09). When running, give the radios the tooltip "停止模型后才能换 / Stop the
  model to switch".

### 6. Loading and checking show no activity; the status pill repeats the title [fix]
What the user sees: "Loading the model…" for a big model takes tens of seconds, with nothing moving (m06).
Other states have a pill that repeats the title: "No model file yet [Not started]",
"Ready (on CPU) [Ready]", "Loading the model… Loading". The title says "Checking the model file…" while the pill says
"Verifying 42%": two words for one step.
- HIG progress indicators: "Keep progress indicators moving so people know something is continuing to happen."
  Also: "Avoid vague terms like loading or authenticating because they seldom add value." Also: "Display a
  progress indicator in a consistent location."
- Files: model_page.py:302-318; llm_control.py:199, 224, 246, 267, 297.
- Fix: show `verify_bar` for checking/loading/stopping as indeterminate (`setRange(0,0)`), and as determinate
  (0-100) only in verifying. Drop the pill text for all phases, and put the percentage into the title:
  "正在核对模型文件… 42%" / "Checking the model file… 42%". If a colour cue is wanted for failure, keep the pill
  only for `failed`/`exited`, with the text "出错 / Error". Rename `"核对 {percent}%"` to match "Checking".

### 7. Cancelling a download throws away gigabytes with one click; the English row text duplicates [fix]
What the user sees: while downloading, the row's **Cancel** sits exactly where **Download** was. One click
deletes the partial file, because download.py unlinks `.part` on every start. In English the row reads
"4.2 GB · Downloading · downloading 1.8 GB / 4.2 GB" (m03/m05 en). The progress bar has no accessible name or value text.
- HIG progress indicators: "When canceling a process results in lost progress, it's helpful to provide an
  alert that includes an option to confirm the cancellation or resume the process."
- Files: model_page.py:396-398 (cancel), 480-482 (`split(tr(" · 正在下载"))`. In English this splits on " · downloading",
  but refresh_models wrote "Downloading", so the split finds nothing), 100-104 (bar).
- Fix: ask before cancelling with `ChoiceDialog`:
  "停止下载 {label}？" / "Stop Downloading {label}?",
  "已下载的 {done} 会删掉。" / "The {done} downloaded so far will be deleted.",
  buttons [继续下载/Continue Download (primary)] [停止下载/Stop Download (danger)].
  Store the static detail on the row (`row.base_detail`) instead of splitting translated text.
  Set `row.bar.setAccessibleName(tr("下载进度"))`, and add `setAccessibleDescription` with the done/total text.

### 8. Model radios are unlabeled for assistive tech, have no focus ring, and Tab order skips past them [fix] + [shared]
What the user sees (keyboard): Tab goes Start → ROCm → Vulkan → Context → Save VRAM → path → back up to the
model radios and Download buttons. This is the reverse of the visual order, because rows are rebuilt after the
options are created. A focused radio shows no ring (p-radio-focus), and arrow keys silently change the chosen model.
VoiceOver/Orca would announce "radio button" with no name: `accessibleName()` and `text()` are both empty.
`server_path`, `verify_bar` and row bars also have no names.
- HIG accessibility: "Let people use the keyboard alone to navigate and interact with your app". Also accessibility:
  "verify … that your interface elements are appropriately labeled". Also focus-and-selection: "Indicate focus using
  visual appearances that are consistent with the platform."
- Files: model_page.py:91-92, 366-414, 224; theme.py:390-394 (no `QRadioButton::indicator:focus`).
- Fix: `row.radio.setAccessibleName(m.label)` and `setAccessibleDescription(detail)`. At the end of `refresh_models`,
  chain `setTabOrder(btn_test, first radio)` → each row's radio/action/delete → `backend.buttons[0]`.
  Name `server_path` with `tr("llama-server 路径")` and `verify_bar` with `tr("核对进度")`.
  [shared] Add `QRadioButton::indicator:focus { border: 2px solid {t.accent}; }`.

### 9. The 程序 path field silently reverts what you typed [fix]
What the user sees: typing `/opt/llama/bin/server` (or a path with a trailing space) and pressing Tab silently
restores the old value. There is no message, and no way to browse.
- HIG writing: "Show errors right next to the field, and instruct people how to enter the information correctly …
  Avoid robotic error messages with no helpful information".
- File: model_page.py:445-455.
- Fix: keep the text and set the existing `invalid` property (theme.py:410). Show a DialogError-style label under the
  field: "填 llama-server 的完整路径，例如 /usr/bin/llama-server。" / "Enter the full path to llama-server, for example
  /usr/bin/llama-server.". Also check `os.access(p, X_OK)` and say "这个文件不存在或不能运行。" / "That file doesn't
  exist or can't be run.". Add a "选择…/Choose…" button using `pickers.open_file`.

### 10. Model errors arrive as modal "OK" alerts with vague titles, away from the row [fix]
What the user sees: a failed download pops "The download did not finish" with a raw error string and OK. A
failed trust pops "Not recorded". Once the alert is dismissed, the row shows "Not downloaded" again with no trace of why.
- HIG feedback: "When status feedback is available near the items it describes, people get important information
  without having to take action or leave their current context." Also alerts: "Use alerts to deliver critical — and
  ideally actionable — information."
- Files: model_page.py:484-490; llm_control.py:364-365, 428-431.
- Fix: keep the last error per filename in the controller. Show it in the row's detail line in danger colour
  ("下载失败：{reason}。可以再试一次。" / "Download failed: {reason}. You can try again."). Label the action "重试/Retry".
  For trust: "SHA-256 和你贴的不一致，没有信任。" / "The SHA-256 doesn't match the one you pasted, so the file isn't
  trusted.". If an alert is kept, give it a specific title: "没能下载 {label}" / "Couldn't Download {label}".

### 11. 提醒设置 talks about a page that no longer exists, and focus starts on Done [fix]
What the user sees: "Only changes what “Reminders” lists". The sidebar item is 今天/Today. The dialog opens with focus
on **Done**, not on the only field.
- HIG writing: "Create a list of common terms, and reference that list to keep your language consistent."
- Files: dialogs.py:199-212; en.py:188, 191.
- Fix: change to "只影响「今天」里列出哪些人，不改任何文件。" / "Only changes who appears in Today; no files are
  changed.". Call `self.due.setFocus()` and `selectAll()` in `__init__`. Do the same for TrustDialog's SHA-256 field
  (dialogs.py:373-378, where focus currently lands on **Trust**).

### 12. The page reads like a developer console; advanced options are always open [decide]
What the user sees: for a contacts app, the first line is "llama-server runs only on this computer: locked in a sandbox,
offline, talking to forest only through a local socket." Other strings include "The inference process has exited",
"Uses q8_0 for the KV cache", "No hash recorded yet", and backends "ROCm/Vulkan". The full "How it runs" card
(backend, context, KV, program) is always expanded, under a heading that reads as part of the main task.
- HIG writing: "Choose simple, plain language … avoiding jargon". Also disclosure controls: "Use a disclosure control
  to hide details until they're relevant … with more advanced functionality hidden by default." Also settings:
  "Minimize the number of settings you offer."
- Files: model_page.py:124-125, 221, 271; llm_control.py:282; en.py:384-616.
- Fix: put "运行方式" behind a disclosure triangle labelled "高级选项 / Advanced Options", collapsed by default
  (CPU fallback is already automatic). Use plain-language strings; see the table below. Keep the exact technical
  detail in tooltips and in 复制日志. Do not drop the privacy facts: keep "no network" and "only on this computer".

## 2. Strings

| Key (zh, en.py) | Now (en) | Proposed en | Proposed zh |
|---|---|---|---|
| 本地模型… | Local model… | Local Model… | (unchanged) |
| 提醒设置… | Reminder settings… | Reminder Settings… (or a pane in Settings…) | (unchanged) |
| 中文字体 | Chinese font | Chinese Font | (unchanged) |
| 添加到应用菜单 | Add to application menu | Add to Application Menu | (unchanged) |
| 已在应用菜单里 (disabled item) | In the application menu | make it a checked item "Show in Application Menu" | 显示在应用菜单里（勾选项） |
| 卸载 forest… / 卸载 forest？ | Uninstall forest… / Uninstall forest? | Uninstall Forest… / Uninstall Forest? (window title is "Forest"; 23 en strings say lowercase "forest": pick one, [decide]) | 卸载 Forest… |
| 试一句 | Try it | Ask Test Question | 试问一句 |
| 复制日志 | Copy log | Copy Log | (unchanged) |
| 重新启动 | Restart | Restart Model | 重新启动模型 |
| 现在重启 / 稍后 | Restart now / Later | Restart Now / Later | (unchanged) |
| 好 (info alerts) | OK | OK is allowed for purely informational alerts; use specific titles instead (see #10) | |
| 没有记录 (alert title) | Not recorded | Couldn't Trust Model | 没能信任这个模型 |
| 下载没有完成 (title) | The download did not finish | Couldn't Download {label} | 没能下载 {label} |
| 没有删掉 / 等一下再删 | Not deleted / Wait before deleting | Couldn't Delete {label} / Can't Delete While Starting | 没能删除 {label} / 启动中，暂时不能删除 |
| 未启动 / 没启动 (pill) | Not running / Not started | drop the pill (#6); if kept, "Error" | 出错 |
| 核对 {percent}% | Verifying {percent}% | Checking… {percent}% (match the title) | 核对中 {percent}% |
| 推理进程已退出 | The inference process has exited | The model stopped unexpectedly | 模型意外停止了 |
| 还没记录哈希 | No hash recorded yet | Not trusted yet | 尚未信任 |
| 省显存 + KV 缓存用 q8_0… | Save VRAM / Uses q8_0 for the KV cache… | Save Graphics Memory / Uses less graphics memory; answers may be slightly worse (q8_0 in tooltip) | 省显存 / 少占显存，回答质量略降（q8_0 放 tooltip） |
| 运行方式 | How it runs | Advanced Options (disclosure) | 高级选项 |
| 模型文件夹：{dir}　自己的 .gguf… | Models folder: {dir}  Put your own… | Models folder: {dir}. Add your own .gguf files here. (+ Show Folder button) | 模型文件夹：{dir}。自己的 .gguf 文件放进去即可。 |
| subtitle 124-125 | llama-server runs only on this computer: … local socket. | The model runs only on this computer, in a sandbox with no network access. | 模型只在这台电脑上运行，关在不联网的沙箱里。 |
| 只影响「提醒」里怎么列… | Only changes what “Reminders” lists… | Only changes who appears in Today; no files are changed. | 只影响「今天」里列出哪些人，不改任何文件。 |
| 设置 (page eyebrow) | Settings | remove once the page is a Settings pane (#1) | |
| Library menu (storage, for the menu-bar reviewer) | "Open library…", "New encrypted library…", "Lock encrypted library", "Encrypted export…" are sentence case, but "Import Contacts (vCard / CSV)…" is title case | Title-case all items: Open Library…, New Encrypted Library…, Lock Encrypted Library, Change Encrypted Library Password…, Export Unencrypted Markdown…, Recent Libraries, Encrypted Export…, Import from Encrypted File…, Reload from Disk | |

Ellipses are correct throughout: 本地模型…, 提醒设置…, 信任…, 卸载 forest… open further UI, and items that act at
once (添加到应用菜单, 锁定加密库) have no ellipsis.

## 3. Already follows HIG (keep)
- Language submenu: each language is named in itself; "跟随系统/System default" is the default.
  After a change, a restart prompt appears in the new language, with **Later** as default and **Restart Now**
  never defaulted. A restart goes through the normal quit path (unsaved changes, lock, stop model).
- Destructive dialogs: Delete model has a Cancel button and no default button. Uninstall makes **Cancel** primary
  and **Uninstall** danger, and lists exactly what is removed and what is kept. Both match alerts guidance.
- Download confirm names the size, the source repo and the SHA-256 check before anything is fetched.
  This is transparent, per the HIG privacy chapter.
- Privacy: 复制日志 copies only from memory, sets the KDE password-manager hint, and says so in its tooltip. The test
  question is fixed and never includes notes. A sandbox failure says the model won't run, and says notes, reminders and
  export still work.
- The verifying phase uses a determinate bar with a Cancel; the download shows done/total bytes in text.
- Font and language use exclusive checkable menu items (QActionGroup). Menu items that are unavailable are dimmed.
- Page layout: the column has a capped width and stays centred, rows reflow at 720 px without clipping (m10), and
  colours come from theme tokens in both light and dark.
# HIG audit: Assistant (助手) page and the Capture (速记) composer

Area: `assistant-capture`. Files: `src/forest/gui/assistant_page.py`, `assistant.py`, `answer_view.py`, `capture_page.py` (composer, header and states only), shared bits in `editor.py` and `theme.py`.
Renders: `/tmp/audit/assistant-capture/shots/` (zh and en, light and dark, 1180 px, 720 px and a 1.35x font). Scripts: `/tmp/audit/assistant-capture/scripts/`. States were driven with fake responses: a patched `ctl.send`, plus `_on_piece`, `_on_finished` and `CapturePage.finished`. No real model was run.

## 1. Top findings (ordered by user impact)

### 1. One keystroke in the Capture composer throws away the whole review, and typing while it runs cancels the analysis [fix]
- **What the user sees:** after Analyze, the user fixes a typo in the original text, or adds a word. The archive suggestions vanish at once, along with any edits the user made in them. The status line is also cleared, so nothing says why. The same happens if the user types while "Analyzing…" is showing: the run stops with no message. Verified in `scripts/c2.py`: review visible True, then one `insertPlainText("!")` gives review visible False, 0 cards, status `''`.
- **HIG:**
  - Feedback: "Warn people when they initiate a task that can cause data loss that's unexpected and irreversible."
  - Feedback: "Show people when a command can't be carried out and help them understand why."
- **Where:** `capture_page.py:379` (`textChanged -> input_changed`) and `:394-407` (`input_changed` always calls `invalidate()`). `invalidate()` at `:414-437` stops the run and deletes the review.
- **Fix:**
  - While busy, call `self.input.setReadOnly(True)` in `busy(True)` and set it back in `busy(False)`. Cancel stays the only way to stop a run.
  - When a review exists, do not call `invalidate()` on an edit. Keep the review and show a status line: "原文已修改。重新整理后建议才会更新。" / "The text changed. Analyze again to update the suggestions."
  - Re-enable Analyze for the new text.

### 2. Switching the Assistant task silently deletes the typed question, the chosen people and the answer [fix]
- **What the user sees:** the user writes a long question in 自由对话 (Free chat), then clicks 人物问答 (People Q&A). The question box, the 关于谁 chips, the tag and the answer are all emptied. Undo cannot bring the question back: `isUndoAvailable()` is False, because `QPlainTextEdit.clear()` drops the undo stack. Verified in `scripts/z.py`.
- **HIG:**
  - Feedback (quoted in finding 1): "Warn people when they initiate a task that can cause data loss that's unexpected and irreversible."
  - Undo and redo: "People generally expect to undo every action they've performed since taking a logical step…"
- **Where:** `assistant_page.py:512-519` (`_task_changed`: `question.clear()`, `who.set_stems([])`, `tag.setCurrentIndex(0)`).
- **Fix:**
  - Keep the question text and the people when the task changes. Only `_forget_turn()` (chat history and answer) and the tag need resetting.
  - If clearing must stay, keep the text per task in a `dict[task, str]` and restore it when the user switches back.

### 3. The "Write in … as [Email|LinkedIn|WeChat]" row clips at narrow widths and with larger text [fix]
- **What the user sees:**
  - At a 720 px window (en, draft task), the language field shows "ish" and the channel segments read ":mail", "nked", "eCha". See `a10-narrow-en-*.png`.
  - With a 1.35x font at 900 px, that row forces the column wider than the window. Send is pushed off-screen behind a horizontal scroll bar (`z-largefont-900-en-light.png`).
  - The compact variant only covers the task picker.
- **HIG:**
  - Layout: "Design a layout that adapts gracefully and consistently."
  - Layout: "test … the largest and the smallest layouts … check for clipping."
- **Where:** `assistant_page.py:279-287` (`lang_row`), `:501` (the compact test only measures `self.task`), `:252` (`channel.setMinimumWidth(160)`).
- **Fix:**
  - Include `self.lang_row.sizeHint().width()` in the compact test.
  - In compact mode, either wrap the row (language field on one line, channel on the next), or swap the channel `_Segmented` for a `ChevronCombo` as already done for the task.
  - Give `self.language` a minimum width that fits "English" plus padding instead of letting it shrink.

### 4. Disabled text-style buttons look exactly like enabled ones [shared]
- **What the user sees:**
  - On the Assistant, "复制 / Copy" while answering and after an error, and "记入往来记录" before an answer, are disabled but drawn in full-strength text.
  - Clicking does nothing and nothing explains why.
  - Proof: `shots/flat-enabled-vs-disabled-en-light.png` shows a disabled flat "Copy" identical to an enabled one, while plain buttons grey out.
- **HIG:** Buttons describes distinct states. Accessibility: "Make sure all feedback is accessible." The disabled state is feedback that is lost here.
- **Where:** `theme.py:438`. `QPushButton[flat="true"] { … color: {t.text}; }` has the same specificity as `QPushButton:disabled` (`:430`) and comes later, so it wins. `#CapturePage QPushButton[flat="true"]` at `:514` has the same problem, which affects the review panel's 全选 / 取消全选.
- **Fix:** add after line 440:
  `QPushButton[flat="true"]:disabled, #CapturePage QPushButton[flat="true"]:disabled {{ color: {t.tertiary}; background: transparent; }}`
- **Also consider:** hiding Copy and Prepare email until an answer exists, instead of showing them disabled during streaming.

### 5. Long waits have no moving indicator; Assistant shows "Answering…" twice [fix]
- **What the user sees:**
  - On the Assistant, before the first token there is an empty answer card. "正在回答… / Answering…" appears both under the question (`send_hint`) and in the answer card (`answer_state`), as static text (`a03-streaming-*.png`).
  - On Capture, a run (discover, then one detail call per person) can take tens of seconds. It shows only static "正在整理… / Analyzing…" (`c02-busy-*.png`).
- **HIG:**
  - Progress indicators: "Keep progress indicators moving so people know something is continuing to happen. People tend to associate a stationary indicator with a stalled process or a frozen app."
  - Progress indicators: "Avoid vague terms like loading…"
- **Where:**
  - Assistant: `assistant_page.py:676` (`send_hint` text) and `:723` (`answer_state`).
  - Capture: `capture_page.py:445-446`.
- **Fix:**
  - Add a small indeterminate `QProgressBar` (`setRange(0, 0)`, styled like `vault_dialogs.BusyDialog:240-246`) or a spinner beside the status text.
  - Hide it on finish.
  - On the Assistant, show the busy text in only one place (the answer card), and keep the hint line for "Ctrl+Enter to send" or the reason Send is disabled.
  - On Capture, the work is already in steps, so the status can count them, for example "正在核对 2 / 3 人" / "Checking 2 of 3 people".
  - Making a shared spinner widget in `widgets.py` would make this [shared].

### 6. Error states look like ordinary status text [fix]
- **What the user sees:**
  - On the Assistant, a failed request shows a card with "Notes used this time: …", an empty gap, the error in the same small grey `Hint` style used for "Ctrl+Enter to send", and a Copy button that looks enabled (`a06-error-card-en-light.png`).
  - On Capture, "模型连接异常…" sits in the same grey `CaptureStatus` style as "已就绪" / "Ready", directly under "Ready" (`c03-error-*.png`), so the two lines contradict each other.
- **HIG:**
  - Feedback: "Show people when a command can't be carried out and help them understand why."
  - Feedback: "Make sure all feedback is accessible."
- **Where:** `assistant_page.py:332` and `:731-732`; `capture_page.py:347` and `:387-389`; `theme.py:373` and `:524`.
- **Fix:**
  - Give the status labels a `tone` property (`"error"`) and add `QLabel[tone="error"] { color: {t.danger}; }`, or reuse `warn_text`.
  - On the Assistant, hide `self.answer` and the footer buttons when the turn ended in an error, and add a "重试 / Try Again" flat button that calls `send()` with the last question.
  - Errors from the worker should name the next step. For example, map Capture's generic "整理失败" from `model_changed` to "模型已停止，整理未完成。请重新启动模型后再试。".

### 7. The 标签 / Tags row breaks the form's label column and leaves a double divider in Free chat [fix]
- **What the user sees:**
  - "任务" and "关于谁" are right-aligned in a label column. "标签 / Tags" instead sits flush at the card's left edge with its combo beside it, so the label column breaks (`a02-ask-notes-*.png`, `a04-answer-en-light.png`).
  - In Free chat the tag row is hidden but its separator stays. Two hairlines 15 px apart appear between 关于谁 and the question box (pixel check at y=249/264 in `a01` and y=338/353 in base `03-assistant`).
- **HIG:** Layout: "Align elements to make them easier to scan … People assume that aligned items are related to each other".
- **Where:** `assistant_page.py:304-310`, and `editor.py:160-167` (the separator is added unconditionally).
- **Fix:**
  - Use `self.ask_card.add_row(tr("标签"), self.tag)`, with `self.tag` wrapped by `_left()` so it does not stretch.
  - For the double line, have `_Card.add_row` return the separator, and hide it together with `tag_row` in `_task_changed`. Alternatively, move the tag row into a container that owns its own top hairline.

### 8. The answer, the question box and the chips are hard to use from the keyboard or a screen reader [fix]
- **What the user sees:**
  - **Answer view:** Tab never reaches the answer view (`ClickFocus`), and its links are mouse-only (`LinksAccessibleByMouse`). A keyboard user cannot select part of an answer or follow a link in it.
  - **Unlabelled fields:** the question box, the language field and the Capture reference list have empty accessible names (probe output in `scripts/acc.py`), so Orca reads them as just "edit". The 关于谁 field only has its placeholder as a description.
  - **Person chips:** a person chip is announced as "Alex Morgan ×", with "Click to remove" as its description.
  - **No Esc:** Esc does not stop an answer or cancel a Capture run.
  - **Tab trapped in Capture:** Tab inside the Capture text box types a tab character instead of moving on, so a keyboard user is trapped there (`tabChangesFocus()` is False; the Assistant question box has it True).
- **HIG:**
  - Accessibility: "Let people use the keyboard alone to navigate and interact with your app."
  - Accessibility: "Describe your app's interface and content for VoiceOver."
  - Keyboards: "Esc — Cancel the current action or process."
- **Where:**
  - `answer_view.py:144-146`.
  - `assistant_page.py:253-256`, `:241`, `:130-134`, `:260-261`.
  - `capture_page.py:334-336`, `:349`, `:363`.
- **Fix:**
  - Answer view: `self.answer.setFocusPolicy(Qt.FocusPolicy.TabFocus)`; add `TextSelectableByKeyboard | LinksAccessibleByKeyboard` to its interaction flags; `setAccessibleName(tr("回答"))`.
  - Unlabelled fields: `question.setAccessibleName(tr("问题"))`, `language.setAccessibleName(tr("语言"))`, `who.input.setAccessibleName(tr("关于谁"))`, `refs.setAccessibleName(tr("引用资料"))`.
  - Chips: `b.setAccessibleName(tr("去掉 {name}", name=…))`.
  - Esc: `QShortcut(QKeySequence.StandardKey.Cancel, self, activated=…)`, which runs `ctl.stop` when `ctl.busy()`, and `self.cancel.click()` when Cancel is visible on Capture.
  - Capture text box: `self.input.setTabChangesFocus(True)`.

### 9. "People Q&A" shows as "People QA" with an underlined A, and Alt+A switches the task [fix]
- **What the user sees:** in English, the second task segment reads "People QA" with a mnemonic underline (`a08-draft-en-light.png`). The `&` in the translation is taken as an accelerator. The compact pop-up shows "People Q&A" correctly, so the two variants disagree.
- **HIG:**
  - Writing: "Adopt capitalization rules … then apply them consistently."
  - Segmented controls: "Use nouns or noun phrases for segment labels."
- **Where:** `editor.py:192` (`QPushButton(text)`), where `en.py:942` supplies the value.
- **Fix:** in `_Segmented.__init__`, use `QPushButton(text.replace("&", "&&"))`, as `capture_page.py:125`/`:207` already do. Wording changes are in section 2.

### 10. Clear on Capture wipes the text and any review with no undo, and is always enabled [decide]
- **What the user sees:**
  - "清空 / Clear" sits next to the page title as a quiet secondary-text button.
  - One click empties the note and deliberately clears its undo history (`clearUndoRedoStacks()`), so Ctrl+Z does nothing.
  - It also discards the whole review panel and its edits.
  - It is enabled even when the box is empty.
- **HIG:**
  - Undo and redo: "People expect undo and redo to let them reverse their recent actions".
  - Alerts: "when people take an uncommon destructive action that they can't undo, it's important to display an alert".
- **Where:** `capture_page.py:333` and `:409-412`.
- **Decide:** clearing the undo stack may be a deliberate privacy choice, so that text does not stay in memory. The options are:
  - (a) keep one undo step for an explicit Clear, and clear the stack only after a successful archive (`:654`);
  - (b) keep the privacy wipe, and confirm with `storage.confirm(self, tr("清空速记"), …, tr("清空"))` only when a review exists or the text is long.
  - Either way, disable Clear when the box is empty and no review is shown.

### 11. Pasting over 2,000 characters silently throws the paste away [fix]
- **What the user sees:** a long paste does nothing to the box. The text reverts to what was there before, and the message says "Over 2,000 characters. Shorten the text to analyze it." There is no text left to shorten (`c05-over-*.png`).
- **HIG:**
  - Text fields: "Validate fields when it makes sense."
  - Entering data: an invalid entry should be correctable, not discarded.
  - Feedback: "help them understand why."
- **Where:** `capture_page.py:394-405`.
- **Fix:**
  - Accept the text. When `len(text) > 2000`, set the counter label's `tone="error"`, disable Analyze (already done at `:444`) and show the existing message.
  - Do not call `setPlainText(self.accepted_text)`.

### 12. The privacy disclosure moves out of view once an answer exists; Capture says nothing about where text goes [decide]
- **What the user sees:**
  - **Assistant:** before the first send, "会一起发给模型的笔记 / Notes sent to the model" with its switches sits right under the question. After an answer it is pushed below the answer card, often below the fold (`a04-answer-*.png`). A follow-up question is then sent without the list in view.
  - **Capture:** the composer has no line about where the text goes. The note "确认前不会修改任何资料" appears only after a review exists. The "引用资料 / References" toggle shows up only after Analyze, and opens its list above the button that controls it (`c04-refs-*.png`).
- **HIG:**
  - Privacy: "Be transparent about how your app collects and uses people's data."
  - Disclosure controls: "A disclosure triangle points inward … when its content is hidden and down when its content is visible."
- **Where:** `assistant_page.py:365-377` (column order); `capture_page.py:330-363`.
- **Fix / decide:**
  - Assistant: put the notes card (or a one-line summary such as "将发送 2 篇笔记 ▸" that expands) between the question card and the answer.
  - Capture: add a `Subtitle` under the heading: "由本机模型整理，原文不保存，确认前不会修改资料。" / "Analyzed by the on-device model. Your text isn't saved, and nothing changes until you confirm."
  - Capture: make 引用资料 a disclosure (chevron) placed above its list.

### 13. Capture and Assistant titles differ in size, position and status presentation [shared]
- **What the user sees:**
  - The two sidebar destinations sit side by side but look like different apps. 助手 has a 26 px `Display` title pinned top-left with a subtitle and a model card. 速记 has a 23 px `CaptureHeading`, vertically centred mid-window, with no subtitle.
  - The model state on Capture is a bare "未启动 / Not running" or "已就绪 / Ready" with no subject.
- **HIG:** Typography: "Adjust font weight, size, and color as needed to emphasize important information and help people visualize hierarchy." Layout: "Design a layout that adapts gracefully and consistently." The same level of title should look the same everywhere.
- **Where:** `theme.py:359` vs `:513`; `capture_page.py:328-331` and `:343`.
- **Fix:**
  - Use `#Display` (or one shared page-title token) for both headings.
  - On Capture, label the state: "模型：{status}" / "Model: {status}", or reuse the Assistant's model card component when not ready.
  - Keeping the composer centred is fine (DEVELOPMENT.md asks for it). Only the title token and status wording need to match.

### 14. Citations show as raw file names [decide]
- **What the user sees:** answers cite notes as "[alex-morgan.md]" in plain text (`a04-answer-*.png`). The user has to map the file name to a person, and cannot click through.
- **HIG:** Writing: "Prioritize clarity". Design principles favour showing people's own terms rather than implementation details.
- **Where:** `answer_view.py:190-199` (render), with the prompt rules in `llm/prompts.py`.
- **Decide:** after rendering, replace `[stem.md]` tokens that match `_used` with the person's name. Optionally make it an internal link that opens the person. It must stay non-HTML and pass through the existing link-confirm path for anything external.

## 2. Strings

| Key (zh, en.py) | Now (en) | Proposed en | Proposed zh | Why |
|---|---|---|---|---|
| 自由对话 | Free chat | Free Chat | (keep) | Title-style capitalization for control labels (menus/writing) |
| 人物问答 | People Q&A (renders "People QA") | People Q&A (escape `&`, finding 9) | (keep) | |
| 起草消息 | Draft a message | Message Draft | (keep) | Segment labels are nouns |
| 会面准备 | Meeting prep | Meeting Prep | (keep) | Title case |
| 记入往来记录 | Log as contact | Log Interaction… | 记入往来记录… | Vague; opens a dialog, so needs an ellipsis (buttons) |
| 准备发送 | Prepare email | Open in Mail… | 在邮件程序中打开… | Says what happens; opens another app, so needs an ellipsis |
| 本地模型 (button) | Local model | Manage Models | 模型管理 | Noun as button; Capture already uses 模型管理 for the same action |
| 启动模型 | Start model | Start Model | (keep) | Title case |
| 重新启动 | Restart | Restart Model | 重新启动模型 | Name the object |
| 模型管理 | Manage models | Manage Models | (keep) | Title case |
| 引用资料 | References | Profiles Used | 用于匹配的资料 | Says what is disclosed |
| 标签 | Tags | Tag | (keep) | One choice only |
| 关于谁 | About | People | (keep) | "About" reads like the About command |
| 要选的人的笔记一篇也没有打开 | None of the chosen people's notes could be opened | Turn on at least one note for the people you chose. | 所选人物的笔记都已关掉，至少打开一篇。 | Current en wrongly suggests a read error |
| 还没有要发的笔记。输入问题，或者在「关于谁」里选人、选一个标签。 | …pick people or a tag under "About". | …pick people under "People", or choose a tag. | …或者在「关于谁」里选人，或选一个标签。 | The tag is not under About |
| 点击去掉 | Click to remove | Remove {name} (as accessible name) | 去掉 {name} | Screen reader label (finding 8) |
| 未启动 (shown on Capture) | Not running | Model: Not running (via a 模型：{status} prefix) | 模型：未启动 | No subject |
| 整理失败 (from model_changed) | Analysis failed | The model stopped before the analysis finished. Start it and try again. | 模型已停止，整理未完成。请重新启动模型后再试。 | Vague; no next step |
| 正在整理… | Analyzing… | Analyzing… (keep; add a step count when known) | (keep) | Progress indicators |

## 3. What already follows HIG (keep these)

- **Task picker at narrow widths:** it switches to a pop-up (`ChevronCombo`) and keeps focus on the swap (`assistant_page.py:498-507`). This matches pop-up-buttons and layout adaptability.
- **Privacy transparency:**
  - "Notes sent to the model" with a switch per note, accessible names, token sizes, the "doesn't fit" and "only the first sections" pills, and the budget line.
  - The subtitle saying nothing is logged.
  - Free chat's warning that it uses the model's own knowledge.
  - The Copy tooltip about clipboard managers, plus the Klipper hint on every copy path.
- **Send and Stop:** Send is disabled with the reason shown inline and as a tooltip (feedback: "help them understand why"). Stop appears only while answering. Capture's Cancel takes Analyze's place.
- **Streaming answer:** redraws are batched and the box only grows, so there is no flicker or jumping (motion and loading). Untrusted Markdown is shown with no HTML, blank images, and confirmation before opening links.
- **"笔记里没有 / Not in the notes" marker:** uses text plus colour plus a tooltip, not colour alone, and is placed at the head of the answer.
- **Language field:** validated inline with a red border. The free-text language is cleaned before it reaches the prompt.
- **Capture composer:** a centred, width-limited composer with a live counter. The review only expands once results exist, as DEVELOPMENT.md asks.
- **Keyboard:** Ctrl+Enter shortcuts on both pages. The Assistant question box passes Tab on. The segmented buttons form an exclusive group, so Tab stops once and the arrow keys move between segments.
- **Dark mode:** all states render legibly in dark (checked: ready, streaming, answer, error, busy, review).

## For the Capture review panel (notes only, no code proposed here)

- **Disabled 全选 / 取消全选 looks enabled:** the toggle inherits finding 4. The fix belongs in theme.py and would also cover it.
- **Header "归档建议 / Review" is vague:** "Suggested Changes" / 「归档建议」 would name the content. Keep the line "Nothing is saved until you confirm."
- **Status and validation text use the same grey `Hint` style:** this covers "请检查所选内容和日期。" and "请先处理未通过校验的人物". This is the same issue as finding 6, so a shared error tone would help.
- **Composer edits currently destroy the review (finding 1):** whoever owns the review should agree on the behaviour. Keep the review and mark it stale, rather than deleting it.
- **"确认归档 / Confirm and save" is a clear verb label.** The per-person conflict and "to confirm" captions use text, not colour alone. Keep both.
# HIG audit: welcome, library picker, contacts import, export/import flow, app icon

Reviewer area: **welcome-import**. Repo read only. Renders (zh/en x light/dark, 720 px, long names/paths) in
`/tmp/audit/welcome-import/shots/`, made by `/tmp/audit/welcome-import/scripts/shots.py` with the fictional
files in `/tmp/audit/welcome-import/data/` (sample.vcf, sample.csv). HIG quotes come from `/tmp/hig/*.txt`.

## 1. Top findings (by user impact)

### 1. The welcome screen is a dead end for a new user [fix]
- **What users see** (`10-welcome-*`, `13-welcome-narrow-*`): "欢迎使用 forest", one sentence, and one button,
  打开库…. The button only works for a folder that already has `people/` in it. Someone on a first run has no
  library yet. 新建标准库…, 新建加密库… and 从加密文件导入… exist only in the 库 menu. Recent libraries are not
  shown either. The title is grey (`#EmptyTitle` uses `t.secondary`) and the app icon appears nowhere in the UI.
- **HIG** writing: "Provide clear next steps on any blank screens … guide people on actions they can take, and
  give them a button or link to do so if possible." Onboarding: "Teach through interactivity."
- **Where**: `main_window.py:296-311` (the empty widget), `:538-541`.
- **Fix**:
  - Primary button 新建库… calls `new_library(False)`, or the new-library sheet from finding 5.
  - Secondary button 打开库….
  - A flat link-style button 从加密文件导入… calls `action_import`.
  - Under the buttons, up to 5 recent libraries as flat rows. Each row shows the folder name, with the parent
    path in `#Hint` style; clicking a row calls `open_library`.
  - Text: "新建一个库开始记录，或打开已有的库。" / "Create a library to get started, or open one you already
    have."
  - Put keyboard focus on the primary button when this page shows.
  - [decide] Show `app_icon()` at 64 px above the title and set the title in `t.text`. The icon renders cleanly
    in both appearances (`icon-128.png`).

### 2. A new or empty library opens on a dashboard of zeros, with no way to add the first person [fix]
- **What users see** (`18-empty-library-*`): after 新建标准库…, the window shows 今天 with five "0" sections and a
  随手记录 form whose contact picker is empty. Nothing points to 新建联系人 or 导入通讯录. The "这个库里还没有人"
  state at `:542-545` exists but can't be reached: `activate_library` sets `view="reminders"` (`:620`), and
  `_update_content` then shows the reminders page. Its text, "点左上角的 + …", describes a location in words
  instead of offering a button. The + is also not at the top left.
- **HIG** writing (blank screens), as quoted in finding 1. Writing: "If you need to direct someone to a setting,
  provide a direct link or button, rather than trying to describe its location."
- **Fix**: when `self.library` is set and `not self.people`, show the empty page on 今天, ahead of the
  reminders page.
  - Title: 这个库里还没有人.
  - Text: "新建第一位联系人，或从手机、邮箱导出的通讯录导入。"
  - Primary button 新建联系人… calls `action_new_person`.
  - Secondary button 导入通讯录… calls `action_import_contacts`.
  - Remove the "左上角" sentence.

### 3. Controls that can't be used look usable, and first focus lands on one of them [shared] + [fix]
- **What users see** (`10-welcome-*`, `13-welcome-narrow-zh-dark`): with no library, 今天/速记/助手 are disabled
  (`_update_actions`, `:469`) but draw at full contrast. `#NavText` forces `t.text` (`theme.py:346`), and
  `_NavIcon` always paints `theme.current().text` (`main_window.py:99`). Clicking them does nothing. The + button,
  the search field and the tag filter stay enabled, but nothing happens when you use them. The keyboard probe
  showed that initial focus goes to the + button (`AddButton`) and not to 打开库….
- **HIG** focus-and-selection: "An unavailable item appears inactive." Menus: "An unavailable menu item often
  appears dimmed and doesn't respond to interactions."
- **Fix**:
  - `theme.py`: add `#NavText:disabled {{ color: {t.tertiary}; }}`.
  - `_NavIcon.paintEvent`: use `t.tertiary` when `not self.isEnabled()`, and call `update()` on `changeEvent`
    for `EnabledChange`.
  - `_update_actions`: also `setEnabled(has_lib)` on `btn_add`, `search`, `tag_filter` and `list`.
  - `_update_content`: when the welcome page shows, call `self.empty_button.setFocus()`.

### 4. A remembered library that has gone away greets every launch with a bare alert [fix]
- **What users see**: if the last library is missing (USB stick not mounted, folder moved), `__main__.py:61`
  calls `open_library` before `win.show()`. The 不是库目录 alert ("找不到这个文件夹…", `15-missing-library-*`)
  then appears on its own, before any window, with only 好. Nothing is removed: `Settings.forget_library`
  (`settings.py:49`) is never called. The same alert therefore returns on every launch, and the dead path stays
  in 最近的库 for good.
- **HIG** launching: "Restore the previous state when your app restarts so people can continue where they left
  off." Feedback: "Show people when a command can't be carried out and help them understand why."
- **Fix**:
  - At launch, when the remembered path no longer exists, show no alert. Open the welcome page with an inline
    note, "找不到上次的库「{name}」，可能是 U 盘没有插上或文件夹已移动。"
  - When a recent item is missing, show a ChoiceDialog with 从列表中移除 (calls `forget_library` and
    `_rebuild_recent`), 选择其他库…, and 取消.
  - Keep the existing symlink and not-a-folder messages as they are.

### 5. Creating and unlocking an encrypted library uses bare system prompts that are half untranslated [fix] + [shared]
- **What users see** (`16-new-password-*`):
  - The password prompts are plain `QInputDialog`s (`storage.py:29-47`). No Qt translator is installed (no
    `QTranslator` in `src/`), so the buttons read **OK / Cancel** in the Chinese UI.
  - In the English UI, the unlock prompt reads **请输入资料库密码**. The default argument
    `prompt=tr("请输入资料库密码")` is evaluated when `storage.py` is imported, and `__main__.py` imports it
    before `i18n.set_language`. `_FormDialog(action=tr("完成"))` (`dialogs.py:89`) has the same problem.
  - 新建加密库… asks for the folder first. It then shows two password prompts one after the other. A short
    password or a mismatch ends the whole flow, and the user has to pick the folder again.
  - There is no show-password option and no live hint. The 加密导出 dialog in the same menu has both.
  - 无法解锁 ends the attempt without a retry and doesn't say which library it means.
- **HIG** text-fields: "when creating a user name or password, validation needs to happen before people switch to
  another field." Entering-data: "Dynamically validate field values." Writing: "use consistent language
  throughout processes with multiple steps."
- **Fix**:
  - (a) Now: change the default to `prompt=None` with `prompt = prompt or tr("请输入资料库密码")`, and the same
    for `action` in `_FormDialog`. Install `QTranslator` for `qtbase_zh_CN`, or call
    `setOkButtonText`/`setCancelButtonText` with `tr()` text.
  - (b) Add `NewLibraryDialog(_PassphraseDialog)` in `vault_dialogs.py`. It holds: a location `_PathRow` (folder
    picker; the app creates the named subfolder, like the 解到 field in ImportDialog), the password twice with the
    live hint, the existing `_Warning`, and the primary button 创建.
  - (c) Add `UnlockDialog(_PassphraseDialog)`, titled 打开「{name}」. A wrong password shows an inline error and
    the dialog stays open. The idle lock reuses it.
  - Keep `ImhSensitiveData`, keep the context menu off, and keep clearing the fields on close.

### 6. Importing contacts freezes the window, with no progress and no way to stop [fix]
- **What users see**: after 导入 N 人, `import_dialog.write` runs on the UI thread (`main_window.py:1529-1533`).
  It handles up to 10 000 contacts and decodes and re-encodes each embedded photo. The only feedback is a busy
  cursor.
- **HIG** progress-indicators: "When possible, use a determinate progress indicator." Also: "When it's feasible,
  let people halt processing."
- **Fix**:
  - Show a small modal in the `BusyDialog` style with a **determinate** bar, "正在写入第 {i} / {n} 人…", and a
    取消 button.
  - Drive it by writing one entry per `QTimer` tick, or by calling `processEvents` between entries, so that
    library writes stay on the GUI thread.
  - Cancel stops after the current note; each note is already written atomically. Report what was written in the
    usual result alert ("已停止：新建 {created} 人…").
  - Skip the modal under about 50 entries.

### 7. The import preview cuts off the conflict explanation, the column that matters most [fix]
- **What users see** (`20-import-sample.vcf-*`, `21-import-narrow-*`):
  - Each row's 方式 combo is as wide as its longest item, "合并到「Lena Fischer」". `COL_ACTION` is
    `ResizeToContents` (`import_dialog.py:92`, `:140`), so the column takes about 270 px.
  - 说明 ("可能是「Lena Fischer」（姓名相同）") is cut off at 980 px. At 720 px it scrolls out of view entirely.
  - Long names are cut at the end ("Maximiliana W…").
- **HIG** lists-and-tables: "Consider ways to preserve readability of text that might otherwise get clipped or
  truncated." Also: "Let people resize columns."
- **Fix**:
  - Merge item label: 合并 / "Merge". The 说明 column already names the person.
  - Size combos to the longest *short* label plus padding, and make `COL_ACTION` `Interactive` (about 130 px).
  - Give the spare width to `COL_NOTE`, which already stretches, and to `COL_NAME` (about 180 px).
  - Call `t.setTextElideMode(Qt.ElideMiddle)` so that file names and e-mail addresses keep both ends.
  - Keep the tooltips.

### 8. The import rows can't be identified by assistive tech, and file-name editing is hidden [fix]
- **What users see**:
  - The probe found that all 7 row combos, the bulk combo and the table have empty `accessibleName()`. A screen
    reader announces "跳过, combo box" with no person attached.
  - `SelectionMode.NoSelection` (`:87`) means Tab moves through the combos with no row highlight.
  - The file name can only be changed by double-clicking a cell. Nothing shows that it can be edited.
- **HIG** accessibility: "verify … that your interface elements are appropriately labeled."
- **Fix**:
  - `combo.setAccessibleName(tr("{name} 的导入方式", name=c.name))`.
  - `table.setAccessibleName(tr("要导入的联系人"))`.
  - Give the bulk combo the accessible name 库里已有的人.
  - Use `SingleSelection` with row behaviour, and select a row when its combo gets focus.
  - Add a tooltip, "双击修改文件名", to editable 文件名 cells.

### 9. The file-name error appears far from the row it is about [fix]
- **What users see** (`22-import-error-*`): a red line under the table says which name is wrong. The row is not
  selected or scrolled to, and the cell is not marked. The example is always "xiao-wang", even for an English
  name.
- **HIG** writing: "display it as close to the problem as possible … be clear about what someone can do to fix
  it."
- **Fix**:
  - Make `check_stems` (`:201`) return the row index as well.
  - In `_try_accept` (`:192`), call `table.scrollToItem`, `setCurrentCell(row, COL_STEM)` and `editItem`.
  - Use the suggested stem `ci.stem_for(...)` as the example ("比如 {suggestion}").

### 10. 最近的库 shows raw full paths, has no 清除, and is mis-ordered in the 库 menu [fix]
- **What users see** (`11-library-menu-nolib-*`, `12-recent-menu-*`, `19-library-menu-*`):
  - The items are absolute paths such as `/home/someone/Documents/forest-notes`. That puts the account name on
    screen and makes items hard to scan.
  - Dead entries can't be cleared.
  - 最近的库 sits six items below 打开库….
  - The export and import commands are split across groups: 导出明文 Markdown… is with the storage items, while
    加密导出…, 从加密文件导入… and 导入通讯录… form another group.
- **HIG** the-menu-bar, Open Recent: "List document and filenames that people recognize in the submenu; don't
  display file paths … typically includes a Clear Menu item." The File menu order is New, Open, Open Recent.
  Menus: "Prefer keeping all logically related commands in the same group."
- **Fix**:
  - Label each item with the folder name. Add " — {parent folder name}" only when two names collide. Put the full
    path in the tooltip and `statusTip`.
  - End the submenu with a separator and 清除菜单 / "Clear Menu".
  - Order the menu as follows:

    | Group | Items |
    | --- | --- |
    | New | 新建库…, 新建加密库… |
    | Open | 打开库…, 最近的库 ▸ |
    | Import and export | 导入通讯录…, 从加密文件导入…, 加密导出…, 导出明文 Markdown… |
    | Encryption | 复制当前库为加密库…, 锁定加密库, 修改加密库密码… |
    | (rest) | 保存 / 从磁盘重新加载 / 回收站… / 退出, as now |

### 11. The not-a-library alert explains the problem but offers no next step [fix]
- **What users see** (`14-not-a-library-*`): choosing an empty folder, which is a natural first-run mistake,
  shows "请选择里面有 people 文件夹的那个目录" with only 好. To recover, the user has to find 新建标准库… and pick the
  same folder again.
- **HIG** feedback: "Show people when a command can't be carried out and help them understand why." Alerts:
  "Aim for a one- or two-word title that describes the result of selecting the button."
- **Fix** (`main_window.py:586`):
  - Show a ChoiceDialog with 取消, 选择其他文件夹… (primary, reopens the chooser) and, only when the folder exists
    and is empty, 在这里新建库. The last one runs the standard-library branch of `new_library` with this path.
  - Keep the symlink and not-a-folder texts unchanged, for safety.

### 12. 复制到新的加密库？ styles a safe, deliberate action as destructive and makes Cancel the default [fix]
- **What users see**: the shared `confirm()` makes 取消 primary (Return) and 复制 red (`storage.py:157`). Copying
  changes nothing in the source library, and the user just chose this menu item.
- **HIG** alerts: "Use the destructive style to identify a button that performs a destructive action people didn't
  deliberately choose." Also: "you don't want to make a Cancel button the default button."
- **Fix**: for this call only, use
  `ChoiceDialog(..., [("cancel", tr("取消"), ""), ("ok", tr("复制"), "primary")])`. Leave `confirm()` itself to
  the dialogs reviewer.

### 13. One secret, two words; one app, two names [decide]
- **What users see**: the encrypted library asks for a **密码** (password). The encrypted export and import ask for
  a **口令** (passphrase), and both appear in the same 库 menu. "标准库 / standard library" is jargon for "not
  encrypted". The app is "Forest" in the window title and display name, but "forest" on the welcome page, in
  menus and alerts, and in "forest · 已锁定".
- **HIG** writing: "Create a list of common terms, and reference that list to keep your language consistent."
- **Proposal**:
  - Use one term for both: 密码 / "password", with the live hint explaining length.
  - Use 新建库… and 新建加密库… (drop 标准).
  - Choose one capitalization of the product name and use it in every string.

## 2. Strings

The English menu items and buttons use sentence case, except "Import Contacts (vCard / CSV)…". HIG menus says
"use title-style capitalization", and buttons call for "title-style capitalization and no ending punctuation".
Converting the whole app is [shared]; the keys in this area are below.

| en.py key | Now (en) | Proposed en | Proposed zh |
| --- | --- | --- | --- |
| 打开库… | Open library… | Open Library… | 打开库… |
| 最近的库 | Recent libraries | Open Recent | 最近打开 |
| 新建标准库… | New standard library… | New Library… | 新建库… |
| 新建加密库… | New encrypted library… | New Encrypted Library… | (keep) |
| 复制当前库为加密库… | Copy this library to an encrypted one… | Copy to Encrypted Library… | 复制为加密库… |
| 锁定加密库 | Lock encrypted library | Lock Library | 锁定库 |
| 修改加密库密码… | Change encrypted library password… | Change Password… | 修改密码… |
| 导出明文 Markdown… | Export unencrypted Markdown… | Export as Markdown (Unencrypted)… | (keep) |
| 加密导出… | Encrypted export… | Export Encrypted Copy… | 导出加密副本… |
| 从加密文件导入… | Import from encrypted file… | Import Encrypted Copy… | 导入加密副本… |
| 导入通讯录（vCard / CSV）… | Import Contacts (vCard / CSV)… | Import Contacts… (format belongs in the file chooser filter, already there) | 导入通讯录… |
| 欢迎使用 forest | Welcome to forest | Welcome to Forest | 欢迎使用 Forest |
| 打开你的笔记库，就能看到里面的每一个人。 | Open your notes library to see everyone in it. | Create a library to get started, or open one you already have. | 新建一个库开始记录，或打开已有的库。 |
| 点左上角的 + 新建第一位联系人。 | Click + at the top left to add your first contact. | Add your first contact, or import contacts exported from your phone or email. (with buttons) | 新建第一位联系人，或导入从手机、邮箱导出的通讯录。 |
| 好 (in 不是库目录 / 无法创建库 / 导入完成) | OK | OK for the informational alerts (allowed). For 不是库目录, use verbs: Choose Another Folder… / Create Library Here | 选择其他文件夹… / 在这里新建库 |
| 导入 {n} 人 | Import {n} people | Import {n} People | (keep) |
| 合并到「{name}」 | Merge into “{name}” | Merge | 合并 |
| 新建 (row action) | Add | Add | (keep) |
| 仍然新建 | Add anyway | Add Anyway | (keep) |
| 全部跳过 / 全部合并 | Skip all / Merge all | Skip All / Merge All | (keep) |
| 以后再说 | Later | Not Now | 暂不打开 |
| 打开这个库 | Open this library | Open Library | 打开新库 |
| 无法解锁 + 请检查密码、资料库完整性及 Argon2id 支持。 | Can't unlock / Please check the password, the library's integrity and Argon2id support. | Inline in the unlock dialog: “The password is incorrect. Try again.” Keep the integrity and Argon2id text for those specific errors only. | 密码不对，请重试。 |
| 无法创建库 + 请使用独立空目录，检查权限… | Can't create the library / … | Split by cause: not empty → “This folder isn't empty. Choose an empty folder.”; permission or space → as now | 这个文件夹不是空的，请选一个空文件夹。 |
| 「{name}」的文件名只能用小写字母…比如 xiao-wang | … e.g. xiao-wang | …such as {suggestion} | …比如 {suggestion} |
| 请输入资料库密码 (default argument) | shows Chinese in the English UI | fix per finding 5a | — |
| Qt standard buttons | OK / Cancel in zh | translated via QTranslator or explicit tr() | 好 / 取消 |

## 3. Already follows HIG well (keep)

- The import preview writes nothing until the user clicks 导入. Duplicates default to 跳过, merging only fills
  empty fields, and the primary button counts the result ("导入 4 人") and is disabled at 0. This is clear
  feedback, and the defaults don't destroy data.
- Photo URLs in contacts are never fetched ("没有下载"). Embedded photos are re-encoded without metadata. Both
  follow the privacy-first rule.
- The encrypted export dialog has a live passphrase hint, a show/hide toggle, a warning that the passphrase can't
  be recovered, and verifies the export by reading it back. Fields are cleared on close and IME prediction is off.
  This is the model for finding 5.
- Encrypted import only unpacks into a new, empty folder, and every error says "no file was written". The success
  alert asks before switching libraries.
- The not-a-library texts explain *why* (missing folder, symlinked `people`, file instead of folder) and show the
  chosen path with break points, so long paths wrap cleanly.
- The Flatpak "no file chooser" case gets an explanation and a remedy instead of a silent failure
  (`pickers.py`).
- The app/window icon is set once on the application and supplied as bitmaps at 16–256 px, with a Wayland alpha
  workaround, so the title bar and task switcher show the right icon.
- Dialog buttons sit at the trailing edge with the primary button last. Return triggers the primary button and Esc
  cancels. The busy modal can't be dismissed mid-encryption, which avoids a half-written export.
