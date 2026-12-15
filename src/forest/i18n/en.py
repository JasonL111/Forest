"""English for every string forest shows (the source strings are Chinese).

Keys are the exact Chinese text passed to ``tr()``, ``trn()`` or
``tr_noop()``; tests/test_i18n.py checks that each one has an entry here with
the same ``{placeholders}``.  A (singular, plural) pair is for ``trn()``.
"""

EN: dict[str, str | tuple[str, str]] = {
    # ---- start-up
    "没能完全关闭核心转储": "Could not fully turn off core dumps",
    "无法确认系统限制了进程调试，同一账号下的程序可能读取模型内存。":
        "Could not confirm that the system restricts process debugging; other programs "
        "running under your account might be able to read the model's memory.",
    "「今天」固定为 {date}": "“Today” is pinned to {date}",
    "AppImage 文件的路径里有控制字符，没法写进菜单项":
        "The AppImage's path contains control characters, so it can't go into a menu entry",
    "{path} 是一个链接，没有改它": "{path} is a link; left it unchanged",

    # ---- assistant
    "上一个回答还没结束": "The previous answer hasn't finished yet",
    "模型还没就绪": "The model isn't ready yet",
    "这次的笔记和问题有 {n} 个 token，再留出回答的 {max_tokens} 个，超过了上下文长度 {ctx}。去掉几篇笔记再试。":
        "The notes and question come to {n} tokens; with {max_tokens} more for the answer, that is over "
        "the context length of {ctx}. Remove a few notes and try again.",
    "上下文长度": "Context length",
    "不限": "Any",
    "你选的": "chosen by you",
    "带这个标签": "has this tag",
    "问题里提到了": "named in the question",
    "关键词相关": "matches keywords",
    "问点什么，比如：Lena 在哪家公司？我答应过王晓什么？":
        "Ask something, e.g. Where does Lena work? What did I promise Wang Xiao?",
    "想说什么，比如：谢谢他上次的建议，问问暑期实习的时间。可以不写。":
        "What to say, e.g. thank them for the advice last time, ask about the summer internship dates. Optional.",
    "有什么想补充的，比如：这次是去 office hour。可以不写。":
        "Anything to add, e.g. this time it's office hours. Optional.",
    "{n} 篇，约 {used} token，这次最多能放约 {budget} token。":
        ("{n} note, about {used} tokens; this time there is room for about {budget} tokens.",
         "{n} notes, about {used} tokens; this time there is room for about {budget} tokens."),
    "输入姓名添加": "Type a name to add",
    "关掉就不发给模型": "Turn off to leave it out of what the model sees",
    "助手": "Assistant",
    "自由对话": "Free chat",
    "聊聊你的问题。输入 @ 可搜索并添加联系人参考资料。": "Ask anything. Type @ to find and attach a contact reference.",
    "@ 搜索或添加联系人": "@ Search or add contacts",
    "自由对话默认不读取人物笔记。可以用 @ 或手动选择联系人。": "Free chat uses no people notes unless you select contacts with @ or add them by name.",
    "自由对话可使用模型自身知识。请核实重要信息。": "Free chat can use the model’s own knowledge. Verify important information.",
    "在本地讨论问题或使用人物笔记。问题和回答不写日志，也不会写回笔记。":
        "Discuss a question locally or work with your people notes. "
        "Nothing is logged or written back into the notes.",
    "本地模型": "Local model",
    "启动模型": "Start model",
    "想用什么语言写都可以，比如 English、中文、日本語、Deutsch":
        "Any language you like, e.g. English, 中文, 日本語, Deutsch",
    "Ctrl+Enter 发送": "Ctrl+Enter to send",
    "停止": "Stop",
    "发送": "Send",
    "任务": "Task",
    "关于谁": "About",
    "标签": "Tags",
    "会一起发给模型的笔记": "Notes sent to the model",
    "笔记里没有": "Not in the notes",
    "模型说笔记里找不到问到的信息": "The model says the notes don't contain what you asked",
    "复制": "Copy",
    "只复制模型写的这段文字。已请求 Klipper 忽略，其他工具可能保留副本。":
        "Copies only the model's text. Klipper is asked to ignore it; other tools may keep a copy.",
    "记入往来记录": "Log as contact",
    "打开「记一次互动」，记下你发了这条消息。草稿本身不会写进笔记。":
        "Opens “Log an interaction” to note that you sent this message. The draft itself is not written into the notes.",
    "回答": "Answer",
    " 放不下的笔记没有发；想换着发，可以关掉上面几篇，或者在「关于谁」里只选要问的人。":
        " Notes that didn't fit were not sent. To send others, turn off some of the notes above, "
        "or pick only the people you're asking about under “About”.",
    "正在回答": "Answering",
    "模型就绪后才能发送": "You can send once the model is ready",
    "先写下问题": "Write a question first",
    "先在「关于谁」里选一个人": "Pick someone under “About” first",
    "写上用什么语言，比如 English": "Type a language, e.g. English",
    "语言只写名字就好，比如 English、日本語，最多 {max} 个字":
        "Just the language's name, e.g. English or 日本語, at most {max} characters",
    "要选的人的笔记一篇也没有打开": "None of the chosen people's notes could be opened",
    "没有": "none",
    "本次用到的笔记：{used}": "Notes used this time: {used}",
    "已复制。剪贴板管理器可能保留副本。": "Copied. A clipboard manager may keep a copy.",
    "点击去掉": "Click to remove",
    "只放了前面几节": "Only the first sections",
    "笔记太长，只放了资料、人物印象、近期关注和最近 10 条往来记录":
        "The note is too long: only the profile, the profile impression, current interests "
        "and the 10 latest contacts are sent",
    "约 {tokens} token": "about {tokens} tokens",
    "放不下": "doesn't fit",
    "用": "Write in",
    "写成": "as",
    "还没有要发的笔记。输入问题，或者在「关于谁」里选人、选一个标签。":
        "No notes to send yet. Type a question, or pick people or a tag under “About”.",
    "在「关于谁」里选要写给谁、要见谁。": "Under “About”, pick who you are writing to or meeting.",
    "模型还没启动": "The model isn't running",
    "启动后才能提问。第一次启动要核对模型文件，大模型要等十几秒。":
        "Start it to ask questions. The first start checks the model file; a large model takes "
        "ten seconds or more.",
    "重新启动": "Restart",
    "正在回答…": "Answering…",
    "没找到相关的笔记。可以在「关于谁」里直接选人。":
        "No matching notes found. You can pick people directly under “About”.",
    "就绪后就可以发送。": "You can send once it's ready.",
    "、": ", ",
    "已停止，回答不完整。": "Stopped; the answer is incomplete.",
    "可以去「本地模型」看看。": "Have a look at “Local model”.",
    "模型没有给出回答。": "The model gave no answer.",
    "回答只根据上面列出的笔记。请自己再核对一遍。":
        "The answer is based only on the notes listed above. Please check it yourself.",

    # ---- avatars
    "缩放": "Zoom",
    "这不是一个普通文件。": "This is not a regular file.",
    "图片文件太大了（最多 40 MB）。": "The image file is too large (40 MB at most).",
    "只能用 {formats} 图片。": "Only {formats} images can be used.",
    "读不了这张图片：文件可能已损坏，或者尺寸太大（最多 4000 万像素）。":
        "Can't read this image: the file may be damaged, or it is too large (40 megapixels at most).",
    "拖动调整位置，滚轮缩放": "Drag to move, scroll to zoom",
    "打不开这个文件，请检查权限。": "Can't open this file; please check its permissions.",

    # ---- dialogs
    "{n} 字节": ("{n} byte", "{n} bytes"),
    "完成": "Done",
    "约 {size}，从 Hugging Face 的 {repo} 下载到本机的模型文件夹。下载完会核对 SHA-256，不对就删掉。":
        "About {size}, downloaded from {repo} on Hugging Face into the models folder on this computer. "
        "The SHA-256 is checked afterwards and the file deleted if it doesn't match.",
    "取消": "Cancel",
    "记一次互动": "Log an interaction",
    "会写在「往来记录」最上面，并把上次联系改成这一天。":
        "Goes at the top of “往来记录” (contacts) and sets the last contact to this day.",
    "记下": "Log",
    "微信、office hour、校友聚餐…": "WeChat, office hours, alumni dinner…",
    "聊了什么": "What you talked about",
    "日期": "Date",
    "场合": "Occasion",
    "内容": "Details",
    "日期要写成 YYYY-MM-DD": "Write the date as YYYY-MM-DD",
    "提醒设置": "Reminder settings",
    "只影响「提醒」里怎么列，不改任何文件。": "Only changes what “Reminders” lists; no file is changed.",
    " 天": " days",
    "提前提醒": "Remind ahead",
    "下次联系在几天之内就列出来。多久没联系要提醒，在每个人资料里的「联系频率」设置。":
        "A next contact this many days away is listed. How long without contact before a reminder "
        "is set per person, with “Keep in touch” in their profile.",
    "记一次往来": "Log an exchange",
    "会加到「礼尚往来」表格的最后一行。": "Goes in a new last row of the “Gift exchanges” table.",
    "送了什么": "Gift",
    "生日、拜访、节日…": "Birthday, visit, holiday…",
    "对方的反应，可以留空": "How they reacted; optional",
    "礼物": "A gift",
    "反应": "Reaction",
    "请填写送了什么": "Please fill in the gift",
    "新建联系人": "New contact",
    "保存为 people/<文件名>.md，中文名请填拼音。":
        "Saved as people/<file name>.md; for a Chinese name, use pinyin.",
    "创建": "Create",
    "姓名": "Name",
    "文件名": "File name",
    "请填写姓名": "Please fill in the name",
    "文件名只能用小写字母、数字和连字符，比如 xiao-wang":
        "The file name can only use lowercase letters, digits and hyphens, e.g. xiao-wang",
    "这个文件名已经有人用了": "This file name is already taken",
    "信任「{name}」？": "Trust “{name}”?",
    "这个文件（{size}）不是预设模型。forest 会算出它的 SHA-256 记下来，以后每次启动都核对，文件变了就拒绝加载。下载页面上有官方的 SHA-256 的话，贴在下面比对。模型可以读取选中的笔记，请检查草稿再发送。":
        "This file ({size}) is not one of the preset models. forest will compute its SHA-256 and "
        "record it, check it on every start, and refuse to load the file if it changes. If the download "
        "page lists an official SHA-256, paste it below to compare. The model can read the notes you "
        "choose; check its drafts before you send them.",
    "信任": "Trust",
    "可以留空": "Optional",
    "SHA-256 是 64 位十六进制，或者留空": "A SHA-256 is 64 hexadecimal digits; or leave it empty",
    "卸载 forest？": "Uninstall forest?",
    "下面是 forest 在这台电脑上放的东西。点「卸载」会把它们一起删掉，删掉的模型要重新下载才能再用。删完 forest 会退出。":
        "These are the things forest has put on this computer. “Uninstall” deletes all of them; a deleted "
        "model has to be downloaded again before you can use it. forest quits afterwards.",
    "卸载": "Uninstall",
    "调整头像": "Adjust photo",
    "拖动照片调整位置，用滚轮或滑块缩放，圆圈里就是头像。":
        "Drag the photo to move it, zoom with the scroll wheel or the slider. What is inside the circle becomes the photo.",
    "用作头像": "Use as photo",
    "这个文件已经被删除或改名。为了安全，没有保存。你可以把这里的版本另存为一个新文件。":
        "This file has been deleted or renamed, so to be safe nothing was saved. You can save the "
        "version here as a new file.",
    "这个文件在别处被修改过。为了不覆盖那边的修改，没有保存。":
        "This file was changed elsewhere. Nothing was saved, so those changes are not overwritten.",
    "以 - 开头的行是磁盘上的版本，以 + 开头的是你这里的版本。":
        "Lines starting with - are the version on disk; lines starting with + are your version here.",
    "关闭": "Close",
    "目标主机：{host}\n": "Host: {host}\n",
    "选择库目录（里面有 people 文件夹的那个）": "Choose the library folder (the one with the people folder in it)",
    "会从模型文件夹里删掉 {name}，腾出 {size}。以后要用，再点「下载」就行。":
        "Deletes {name} from the models folder, freeing {size}. To use it again later, just click “Download”.",
    "会从模型文件夹里删掉你放进去的这个文件，腾出 {size}，记录的哈希也一起去掉。文件直接删除，不进回收站。":
        "Deletes this file you put in the models folder, freeing {size}, and forgets its recorded hash. "
        "The file is deleted outright, not moved to the trash.",
    "\n\n这个模型正在运行，会先把它停掉。": "\n\nThis model is running; it will be stopped first.",
    "选择头像图片": "Choose a photo",
    "图片 ({pattern})": "Images ({pattern})",
    "不会动": "Left alone",
    "（没有差异）": "(no differences)",
    "保存对「{name}」的修改吗？": "Save your changes to “{name}”?",
    "不保存的话，这些修改会丢失。": "If you don't save, these changes will be lost.",
    "另存为副本": "Save as a copy",
    "放弃我的修改": "Discard my changes",
    "查看差异": "Show differences",
    "「{name}」在别处被改过": "“{name}” was changed elsewhere",
    "打开这个链接？": "Open this link?",
    "{target}会用系统默认程序打开：\n{url}": "{target}It will open in your default program:\n{url}",
    "下载 {label}？": "Download {label}?",
    "删除 {label}？": "Delete {label}?",
    "移除「{name}」的头像？": "Remove the photo of “{name}”?",
    "会删掉库里存的这张头像，改回显示名字的首字。你原来的照片文件不受影响。":
        "Deletes the photo stored in the library and shows the name's initial again. Your original "
        "picture file is not affected.",
    "不保存": "Don't save",
    "保存": "Save",
    "好": "OK",
    "打开": "Open",
    "下载": "Download",
    "删除": "Delete",
    "移除": "Remove",

    # ---- person page (field labels: keys in the file stay as they are)
    "联系方式": "Contact",
    "添加邮箱…": "Add email…",
    "添加号码…": "Add number…",
    "要像 name@example.com": "should look like name@example.com",
    "至少要有 3 位数字": "needs at least 3 digits",
    "别名": "Aliases",
    "邮箱": "Email",
    "手机": "Phone",
    "联系频率": "Keep in touch",
    "职位": "Role",
    "单位": "Organization",
    "领域": "Field",
    "认识日期": "Met on",
    "经过": "Story",
    "介绍人": "Introduced by",
    "家乡": "Hometown",
    "时区": "Time zone",
    "语言": "Language",
    "上次联系": "Last contact",
    "下次联系": "Next contact",
    "理由": "Reason",
    "身份": "Identity",
    "工作": "Work",
    "基本信息": "Personal information",
    "重要日期": "Important dates",
    "＋ 添加重要日期": "+ Add important date",
    "添加重要日期": "Add important date",
    "编辑重要日期": "Edit important date",
    "确定": "OK",
    "请在资料页管理年龄和重要日期。": "Manage age and important dates in the profile.",
    "根据完整生日计算周岁": "Age in completed years, calculated from the full birth date",
    "生日 · 每年 {month}/{day} · 提前 7 天提醒": "Birthday · Annually on {month}/{day} · Remind 7 days ahead",
    "填写完整生日后，自动添加每年生日提醒。": "Enter a full birth date to add an annual reminder automatically.",
    "部分重要日期无法在界面中读取，原始内容已保留。": "Some important dates could not be read. Their original data was kept.",
    "如：生日、纪念日、忌日": "e.g. Birthday, anniversary, remembrance day",
    "重复频率": "Repeat",
    "不重复": "Never",
    "每周": "Weekly",
    "每月": "Monthly",
    "每年": "Yearly",
    "提前提醒（天）": "Remind this many days ahead",
    "提前 {n} 天": ("{n} day ahead", "{n} days ahead"),
    "当天提醒": "Remind on the day",
    "请填写名称和有效的完整日期（YYYY-MM-DD）。": "Enter a name and a valid full date (YYYY-MM-DD).",
    "其他": "Other",
    "资料": "Profile",
    "头像": "Photo",
    "删除…": "Delete…",
    "移入回收站，可恢复": "Moves it to the trash; it can be restored",
    "预览": "Preview",
    "承诺与跟进": "Commitments and follow-ups",
    "。": ".",
    "点击更换头像": "Click to change the photo",
    "笔记": "Notes",
    "多行或特殊写法，原样保留；请在文本编辑器里修改":
        "Multi-line or special syntax, kept as it is; edit it in a text editor",
    "这个字段的写法在界面里只读，原样保留": "This field's syntax is read-only here and kept as it is",
    "下次联系 {date}": "Next contact {date}",
    "上次联系 {date}": "Last contact {date}",
    "还没有联系记录": "No contact logged yet",
    "只读": "Read-only",
    "下次联系的写法特殊，没有自动清掉，请在文本编辑器里改。":
        "The next contact uses special syntax and was not cleared automatically; change it in a text editor.",
    "编辑": "Edit",
    "这是一个软链接文件": "it is a symbolic link",
    "frontmatter 没有闭合的 ---": "its frontmatter has no closing ---",
    "只读：{reason}，应用不会修改它。": "Read-only: {reason}; forest won't change it.",
    "这个文件没有 frontmatter，只能在「笔记」里编辑正文。":
        "This file has no frontmatter; you can only edit its text under “Notes”.",
    "未填写": "Not filled in",
    "，{why}": ", {why}",
    "有未保存的修改": "Unsaved changes",
    "已保存": "Saved",
    "{label}「{values}」{hint}": "{label} “{values}” {hint}",
    "{label}要写成 YYYY-MM-DD 或留空": "{label} must be YYYY-MM-DD or empty",
    "{label}要写成 1 到 {max} 之间的天数，或者留空": "{label} must be a number of days from 1 to {max}, or empty",
    "；": "; ",
    "添加…": "Add…",

    # ---- model controller
    "用一句话介绍你自己。": "Introduce yourself in one sentence.",
    "未启动": "Not running",
    "正在检查沙箱…": "Checking the sandbox…",
    "沙箱建不起来，模型没有启动": "The sandbox could not be set up, so the model was not started",
    "正在核对模型文件…": "Checking the model file…",
    "正在停止…": "Stopping…",
    "等一下再删": "Wait before deleting",
    "模型正在检查、启动或停止，等它停下来再删。":
        "The model is being checked, started or stopped; wait until it is idle to delete it.",
    "还没有模型文件": "No model file yet",
    "这个模型文件还没有记录哈希": "This model file has no recorded hash yet",
    "模型的隔离环境建不起来，模型没有启动": "The model's isolated environment could not be set up, so the model was not started",
    "{reason}\nforest 只在沙箱里运行模型；笔记、提醒和导出照常能用。":
        "{reason}\nforest only runs the model in a sandbox; notes, reminders and export work as usual.",
    "模型文件和记录的不一致，没有加载": "The model file doesn't match its record, so it was not loaded",
    "就绪": "Ready",
    "没有删掉": "Not deleted",
    "{name}：{reason}": "{name}: {reason}",
    "算出来的 SHA-256 和你贴的不一致，没有记录": "The computed SHA-256 doesn't match the one you pasted; nothing was recorded",
    "先在下面下载一个模型，或者把 .gguf 文件放进模型文件夹。":
        "Download a model below first, or put a .gguf file in the models folder.",
    "先点它旁边的「信任…」。": "Click “Trust…” next to it first.",
    "{reason}\nforest 只在隔离环境里运行模型；笔记、提醒和导出照常能用。":
        "{reason}\nforest only runs the model in an isolated environment; notes, reminders and export work as usual.",
    "文件可能下载不完整或被改过。删掉它重新下载，或者重新信任。":
        "The file may be incompletely downloaded or modified. Delete it and download it again, or trust it again.",
    "推理进程已退出": "The inference process has exited",
    "读不了这个文件（{error}）": "Can't read this file ({error})",
    "没能启动": "Could not start",
    "正在加载模型…": "Loading the model…",

    # ---- main window
    "全部标签": "All tags",
    "你选的是：{root}": "You chose: {root}",
    "请选择里面有 people 文件夹的那个目录。\n\n{where}": "Please choose the folder that has a people folder in it.\n\n{where}",
    "找不到这个文件夹，可能已经被移走或删掉了。\n\n{where}":
        "This folder can't be found; it may have been moved or deleted.\n\n{where}",
    "这里的 people 是软链接。为了不读到库以外的文件，forest 只打开真实的 people 文件夹。请把它换成真正的文件夹再打开。\n\n{where}":
        "The people folder here is a symbolic link. So as never to read files outside the library, forest "
        "only opens a real people folder. Please replace it with a real folder and open it again.\n\n{where}",
    "这里的 people 不是文件夹。\n\n{where}": "The people here is not a folder.\n\n{where}",
    "搜索": "Search",
    "匹配姓名、别名、文件名和正文": "Matches names, aliases, file names and note text",
    "联系人": "Contacts",
    "提醒": "Reminders",
    "该联系的人和承诺与跟进": "People to get in touch with, and promises",
    "根据笔记问答、起草消息、想想下次聊什么": "Ask about your notes, draft messages, plan what to talk about next",
    "这个文件在别处被修改了。": "This file was changed elsewhere.",
    "重新加载": "Reload",
    "打开库…": "Open library…",
    "库": "Library",
    "最近的库": "Recent libraries",
    "加密导出…": "Encrypted export…",
    "从加密文件导入…": "Import from encrypted file…",
    "退出": "Quit",
    "新建人物…": "New person…",
    "从磁盘重新加载": "Reload from disk",
    "回收站…": "Trash…",
    "设置": "Settings",
    "本地模型…": "Local model…",
    "提醒设置…": "Reminder settings…",
    "界面语言（Language）": "Language",
    "跟随系统": "System default",
    "界面语言已经是这个了。": "forest is already in this language.",
    "下次启动 forest 时换成新的界面语言。": "The new language takes effect the next time forest starts.",
    "现在重启 forest 吗？": "Restart forest now?",
    "新的界面语言要在 forest 重新打开后生效。重启和平常退出一样：没保存的修改会先问你，正在运行的模型会停下，加密的库会锁上。":
        "The new language takes effect when forest opens again. Restarting works like quitting: "
        "you'll be asked about unsaved changes first, a running model stops, and an encrypted library is locked.",
    "现在重启": "Restart now",
    "稍后": "Later",
    "重新打开 forest 后换语言": "The new language starts when you reopen forest",
    "这次没法自动重启。保存好修改，退出 forest 再打开，就是新的界面语言了。":
        "forest can't restart itself this time. Save your changes, quit forest and open it again "
        "to see the new language.",
    "没能重新打开 forest": "Couldn't reopen forest",
    "forest 已经退出，新的界面语言也保存好了。请再手动打开一次。":
        "forest has quit and the new language is saved. Please open forest again yourself.",
    "中文字体": "Chinese font",
    "添加到应用菜单": "Add to application menu",
    "卸载 forest…": "Uninstall forest…",
    "{shown} / {n} 人": ("{shown} / {n} person", "{shown} / {n} people"),
    "{n} 人": ("{n} person", "{n} people"),
    "，{n} 个文件无法打开": (", {n} file can't be opened", ", {n} files can't be opened"),
    "已另存为副本": "Saved as a copy",
    "你的版本保存在 {name}，原文件没有改动。": "Your version is saved in {name}; the original file is unchanged.",
    "选择图片…": "Choose a picture…",
    "头像已更新": "Photo updated",
    "已添加到应用菜单": "Added to the application menu",
    "在应用菜单的「办公」里能找到 forest，它启动的是 {image}。以后把这个文件挪了位置或换了新版本，再点一次「添加到应用菜单」就行。「卸载 forest…」会把菜单项一起删掉。":
        "forest is now under “Office” in the application menu and starts {image}. If you move that file "
        "or get a new version, just click “Add to application menu” again. “Uninstall forest…” removes "
        "the menu entry too.",
    "欢迎使用 forest": "Welcome to forest",
    "打开你的笔记库，就能看到里面的每一个人。": "Open your notes library to see everyone in it.",
    "不是库目录": "Not a library folder",
    "发现未清理的保存临时文件，可能含有未保存的笔记。请检查 people/.forest-*.tmp。":
        "Found leftover temporary files from saving that may contain unsaved notes. Please check people/.forest-*.tmp.",
    "有字段格式不对": "Some fields are not in the right format",
    "没有需要保存的修改": "No changes to save",
    "移除头像…": "Remove photo…",
    "头像已移除": "Photo removed",
    "没有可移除的头像": "No photo to remove",
    "已记在往来记录里，检查后保存。": "Logged under 往来记录 (contacts); check it, then save.",
    "已在应用菜单里": "In the application menu",
    "没有要删的": "Nothing to delete",
    "没有找到 forest 在这台电脑上放的东西。": "Found nothing that forest has put on this computer.",
    "笔记库": "Notes library",
    "有几项没删掉": "Some items were not deleted",
    "下面这些没能删除，可以退出后自己删：\n{lines}": "These could not be deleted; you can delete them yourself after quitting:\n{lines}",
    "没法加密": "Can't encrypt",
    "这台机器上的 cryptography 没有 Argon2id，请更新 python313-cryptography 后再试。":
        "The cryptography library on this computer has no Argon2id. Please update python313-cryptography and try again.",
    "正在加密…": "Encrypting…",
    "正在打包、加密并读回核对，大约一两秒。": "Packing, encrypting and reading back to check; this takes a second or two.",
    "没法解密": "Can't decrypt",
    "正在解密…": "Decrypting…",
    "正在核对口令并解开文件，大约一秒。": "Checking the passphrase and unpacking the file; this takes about a second.",
    " · 加密库": " · encrypted library",
    "这个库里还没有人": "No one in this library yet",
    "点左上角的 + 新建第一位联系人。": "Click + at the top left to add your first contact.",
    "选择一位联系人": "Choose a contact",
    "库里共有 {n} 人。": ("There is {n} person in the library.", "There are {n} people in the library."),
    "设置没能保存": "Could not save the settings",
    "回收站清理未完成，请检查权限或重新打开库。": "Cleaning up the trash did not finish; check permissions or open the library again.",
    "磁盘上的版本": "version on disk",
    "我这里的版本": "my version",
    "没能另存": "Could not save a copy",
    "副本文件名已存在，请稍后再试。": "The copy's file name already exists; please try again shortly.",
    "请检查资料库状态。": "Please check the state of the library.",
    "无法打开": "Can't open",
    "这个文件现在读不了。": "This file can't be read right now.",
    "这个文件在别处被删除或改名了。": "This file was deleted or renamed elsewhere.",
    "这个文件在别处被修改了。重新加载会放弃这里未保存的修改。":
        "This file was changed elsewhere. Reloading discards your unsaved changes here.",
    "不能用这张图片": "Can't use this picture",
    "头像没有保存": "Photo not saved",
    "请检查库的状态、空间和权限。": "Please check the library's state, free space and permissions.",
    "头像没有移除": "Photo not removed",
    "请检查库的状态和权限。": "Please check the library's state and permissions.",
    "文件已存在": "File already exists",
    "这个文件名已经有人用了。": "This file name is already taken.",
    "没能新建": "Could not create",
    "请检查文件名，以及库目录能否写入。": "Please check the file name and that the library folder is writable.",
    "没能添加到应用菜单": "Could not add to the application menu",
    "（还没打开过）": "(none opened yet)",
    "程序文件": "Program file",
    "{appimage}\n这是 forest 的 AppImage，退出后自己删掉它，forest 就完全没了":
        "{appimage}\nThis is forest's AppImage. Delete it yourself after quitting and forest is completely gone",
    "{path}（{error}）": "{path} ({error})",
    "已卸载": "Uninstalled",
    "forest 放的东西都删掉了，笔记库没有动。最后一步：退出后删掉 AppImage 文件 {appimage}。":
        "Everything forest put here is deleted; your notes library was not touched. Last step: after "
        "quitting, delete the AppImage file {appimage}.",
    "没有导出": "Not exported",
    "目标文件已经存在，没有替换。请换一个文件名。": "The target file already exists and was not replaced. Please pick another name.",
    "加密导出失败，库里的文件没有变化。": "The encrypted export failed; the library's files are unchanged.",
    "写不进保存位置。请检查 U 盘是否已挂载、有没有空间。":
        "Can't write to that location. Please check that the USB drive is mounted and has free space.",
    "解不开": "Can't decrypt",
    "口令不对，或者文件被改动过、损坏了。没有写任何文件。":
        "Wrong passphrase, or the file was modified or damaged. No files were written.",
    "不是加密导出文件": "Not an encrypted export",
    "这个文件不是 forest 导出的加密文件。": "This file is not an encrypted export made by forest.",
    "没有导入": "Not imported",
    "目标文件夹已经有东西了。导入只会解到新的空文件夹，已有的文件一个都没动。":
        "The target folder is not empty. Import only unpacks into a new, empty folder; none of the existing files were touched.",
    "这个文件的格式版本或参数不受支持，可能来自更新版本的 forest。":
        "This file's format version or parameters are not supported; it may come from a newer forest.",
    "文件里有导出时不会出现的内容，已拒绝，没有写任何文件。":
        "The file contains things an export never has, so it was refused; no files were written.",
    "导入失败，没有留下任何文件。": "The import failed and left no files behind.",
    "保存失败": "Save failed",
    "请检查空间和权限。若库已被其他窗口修改，请先保留编辑内容再重新打开。":
        "Please check free space and permissions. If another window changed the library, keep your edits "
        "somewhere first, then open it again.",
    "只读文件": "Read-only file",
    "文件只读、已不可安全访问，或保存后会超过 5 MiB。":
        "The file is read-only, can no longer be accessed safely, or would be over 5 MiB once saved.",
    "forest 放的东西都删掉了。笔记库没有动。": "Everything forest put here is deleted. Your notes library was not touched.",
    "和磁盘上的版本对比": "Compare with the version on disk",
    "{name}（{kind}）": "{name} ({kind})",

    # ---- model page
    "llama-server 只在这台电脑上运行：关在沙箱里，不联网，只通过一个本机的 socket 和 forest 说话。":
        "llama-server runs only on this computer: locked in a sandbox, offline, talking to forest only "
        "through a local socket.",
    "启动": "Start",
    "试一句": "Try it",
    "问：{prompt}": "Q: {prompt}",
    "按模型默认": "Model default",
    "后端": "Backend",
    "上下文": "Context",
    "省显存": "Save VRAM",
    "检查中": "Checking",
    "核对 {percent}%": "Verifying {percent}%",
    "加载中": "Loading",
    "停止中": "Stopping",
    "已退出": "Exited",
    "没启动": "Not started",
    " · {backend} · 沙箱里": " · {backend} · sandboxed",
    "模型文件夹：{dir}　自己的 .gguf 文件放进去就会出现在这里。":
        "Models folder: {dir}  Put your own .gguf files there and they show up here.",
    "{status} · 正在下载 {done}{of}": "{status} · downloading {done}{of}",
    "KV 缓存用 q8_0，省显存，回答质量略有下降": "Uses q8_0 for the KV cache: less VRAM, slightly lower answer quality",
    "内置": "Built-in",
    "指定路径": "Custom path",
    "程序": "Program",
    "改动在下次启动时生效。模型只在隔离环境里运行，隔离环境建不起来就不启动。":
        "Changes take effect at the next start. The model only runs in an isolated environment and does not "
        "start if one can't be set up.",
    "模型": "Model",
    "运行方式": "How it runs",
    "用 Flatpak 自带的 llama-server，只有 Vulkan。它在 Flatpak 另开的隔离环境里运行：不能联网，看不到你的文件，只能读模型文件。":
        "Uses the llama-server that comes with the Flatpak, Vulkan only. It runs in a separate isolated "
        "environment that Flatpak sets up: no network, none of your files, only the model file.",
    " · 正在下载": " · downloading",
    "已取消": "Cancelled",
    "下载没有完成": "The download did not finish",
    "没有记录": "Not recorded",
    "改动在下次启动时生效。模型只在沙箱里运行，沙箱建不起来就不启动。":
        "Changes take effect at the next start. The model only runs in a sandbox and does not start if "
        "one can't be set up.",
    "{server_path} 不存在，先用内置的。内置的 llama-server 只有 Vulkan；要用 ROCm，装上系统的 llamacpp 后选「指定路径」。":
        "{server_path} does not exist, so the built-in one is used for now. The built-in llama-server is "
        "Vulkan only; for ROCm, install the system's llamacpp and choose “Custom path”.",
    "正在下载": "Downloading",
    "用 forest 自带的 llama-server，只有 Vulkan。要用 ROCm，装上系统的 llamacpp （sudo zypper install llamacpp）后选「指定路径」，填 /usr/bin/llama-server。":
        "Uses the llama-server that comes with forest, Vulkan only. For ROCm, install the system's llamacpp "
        "(sudo zypper install llamacpp), choose “Custom path” and enter /usr/bin/llama-server.",
    "用这个路径上的 llama-server，后端 ROCm 和 Vulkan 都能选（看它支持哪个）。":
        "Uses the llama-server at this path; either backend, ROCm or Vulkan, can be chosen (whichever it supports).",
    "未下载": "Not downloaded",
    "还没记录哈希": "No hash recorded yet",
    "已下载": "Downloaded",
    "信任…": "Trust…",
    "从模型文件夹删掉 {name}，腾出 {size}": "Delete {name} from the models folder, freeing {size}",
    "打不开文件选择窗口": "Can't open a file chooser",
    "Flatpak 版的 forest 只能看到你在系统文件选择窗口里选中的文件夹，但这台电脑的桌面门户没有提供文件选择窗口，所以这里选不了。\n\n可以改用 AppImage 版，它不需要门户。想继续用 Flatpak 版，需要装上和桌面配套的门户（KDE 是 xdg-desktop-portal-kde，GNOME 是 xdg-desktop-portal-gnome），重新登录后再试。":
        "The Flatpak version of forest can only see folders you choose in the system's file chooser, but "
        "this computer's desktop portal offers no file chooser, so nothing can be chosen here.\n\n"
        "You can use the AppImage version instead, which needs no portal. To keep using the Flatpak, "
        "install the portal that goes with your desktop (xdg-desktop-portal-kde for KDE, "
        "xdg-desktop-portal-gnome for GNOME), log in again and retry.",

    # ---- reminders
    "{n} 天后": ("in {n} day", "in {n} days"),
    "过期 {n} 天": ("{n} day overdue", "{n} days overdue"),
    "今天": "today",
    "明天": "tomorrow",
    "今天 {today} · 联系提前 {due_days} 天提醒": "Today {today} · reminders {due_days} days ahead",
    "上次联系 {date} · {every}": "Last contact {date} · {every}",
    "每 {n} 天联系一次": ("in touch every {n} day", "in touch every {n} days"),
    "资料写法不对": "Profile fields in the wrong format",
    "{field}要写成 1 到 {max} 之间的天数": "{field} must be a number of days from 1 to {max}",
    "都处理好了": "All caught up",
    "没有到期的联系，也没有没做完的事。": "No contacts due and no open promises.",
    "该联系了": "Time to get in touch",
    "很久没联系": "Out of touch",
    "点开一个人，用「记一次互动」记下第一次联系。": "Open a person and use “Log an interaction” to log the first one.",
    "日期写法不对": "Dates in the wrong format",
    "这些字段在提醒里被跳过了，请在文本编辑器里改正。":
        "These fields are skipped in the reminders; please correct them in a text editor.",
    "约在 {date}": "planned for {date}",
    "{n} 天": ("{n} day", "{n} days"),
    "{field}的日期要写成 YYYY-MM-DD": "{field} must be a date written YYYY-MM-DD",
    "打开 {name}": "Open {name}",

    # ---- encrypted libraries and the trash
    "请输入资料库密码": "Enter the library password",
    "设置密码": "Set a password",
    "至少 12 个字符，建议使用密码管理器。忘记密码无法恢复。":
        "At least 12 characters; a password manager is recommended. A forgotten password cannot be recovered.",
    "确认密码": "Confirm password",
    "请再输入一次新密码": "Enter the new password again",
    "资料库已锁定。请输入密码继续。": "The library is locked. Enter the password to continue.",
    "密码太短": "Password too short",
    "请使用至少 12 个字符，不能全为空白。": "Please use at least 12 characters, not all of them spaces.",
    "密码不一致": "The passwords don't match",
    "没有保存。": "Nothing was saved.",
    "forest · 已锁定": "forest · locked",
    "新建标准库…": "New standard library…",
    "新建加密库…": "New encrypted library…",
    "复制当前库为加密库…": "Copy this library to an encrypted one…",
    "打开加密库": "Open encrypted library",
    "选择独立的空目录": "Choose a separate, empty folder",
    "验证当前密码": "Verify the current password",
    "选择空目录保存明文": "Choose an empty folder for the unencrypted copy",
    "已移入回收站，可从「库 → 回收站」恢复。": "Moved to the trash; restore it from “Library → Trash”.",
    "回收站": "Trash",
    "锁定加密库": "Lock encrypted library",
    "修改加密库密码…": "Change encrypted library password…",
    "导出明文 Markdown…": "Export unencrypted Markdown…",
    "加密库已打开 · 闲置 10 分钟自动锁定 · Ctrl+L 立即锁定":
        "Encrypted library open · locks after 10 idle minutes · Ctrl+L locks now",
    "导出未加密的资料？": "Export unencrypted data?",
    "将写出明文笔记、模板和附件，不含回收站。": "Writes out unencrypted notes, the template and attachments, but not the trash.",
    "导出明文": "Export unencrypted",
    "到期的笔记将在下次打开库时永久删除。附件保留在原处。":
        "Notes past their time are deleted for good the next time the library is opened. Attachments stay where they are.",
    "保留 7 天": "Keep for 7 days",
    "保留 30 天": "Keep for 30 days",
    "保留 90 天": "Keep for 90 days",
    "永久保留": "Keep forever",
    "恢复": "Restore",
    "永久删除…": "Delete for good…",
    "退出 forest？": "Quit forest?",
    "未保存的修改将丢失。取消可返回解锁。": "Unsaved changes will be lost. Cancel to go back and unlock.",
    "密码有误或资料库已改变，请重试。": "Wrong password, or the library has changed. Please try again.",
    "复制到新的加密库？": "Copy to a new encrypted library?",
    "仅复制已保存的 people/ 和模板。回收站不复制，原库仍是明文。":
        "Only the saved people/ and the template are copied. The trash is not copied, and the original library stays unencrypted.",
    "创建加密库": "Creating encrypted library",
    "正在加密并核对文件…": "Encrypting and checking the files…",
    "无法创建库": "Can't create the library",
    "请使用独立空目录，检查权限、空间、隐藏文件、链接和加密支持。原库未删除。":
        "Please use a separate empty folder, and check permissions, free space, hidden files, links and "
        "encryption support. The original library was not deleted.",
    "已更新密码。此前的备份仍使用原密码。": "Password changed. Earlier backups still use the old password.",
    "已导出明文资料，请妥善保管。": "Unencrypted data exported; keep it somewhere safe.",
    "移入回收站？": "Move to the trash?",
    "将移动当前笔记，保留附件和其他笔记中的引用。未保存的修改会先保存。":
        "Moves this note, keeping its attachments and the links from other notes. Unsaved changes are saved first.",
    "移入回收站": "Move to trash",
    "移动失败": "Could not move",
    "请检查文件是否变化、目录权限和回收站。不会改用永久删除。":
        "Please check whether the file changed, the folder's permissions and the trash. It will not be deleted for good instead.",
    "无法读取回收站": "Can't read the trash",
    "请检查目录和保留设置。": "Please check the folder and the retention setting.",
    "设置失败": "Could not change the setting",
    "请检查权限或重新打开库。": "Please check permissions or open the library again.",
    "永久删除所选笔记？": "Delete the selected notes for good?",
    "此操作无法撤销。": "This cannot be undone.",
    "永久删除": "Delete for good",
    "未恢复": "Not restored",
    "已有同名笔记。请先处理冲突，回收站中的版本仍保留。":
        "A note with the same name exists. Resolve that first; the version in the trash is kept.",
    "未完成": "Not finished",
    "请重新打开库，检查文件完整性和目录权限。": "Please open the library again and check the files and folder permissions.",
    "无法解锁": "Can't unlock",
    "请检查密码、资料库完整性及 Argon2id 支持。": "Please check the password, the library's integrity and Argon2id support.",
    "修改失败": "Could not change",
    "请检查原密码和资料库状态。": "Please check the old password and the library's state.",
    "未完成导出": "Export not finished",
    "请检查目标目录，可能已有部分明文写入。": "Please check the target folder; part of the unencrypted data may already be written.",

    # ---- fonts
    "思源黑体": "Source Han Sans",
    "霞鹜文楷": "LXGW WenKai",

    # ---- encrypted export and import
    "保存在 {path}（{size}）。已经读回核对过，用这个口令能解开。\n\n口令请另外记好，忘了就打不开。":
        "Saved in {path} ({size}). It was read back and opens with this passphrase.\n\n"
        "Keep the passphrase somewhere else; without it the file can't be opened.",
    "选择…": "Choose…",
    "显示口令": "Show passphrase",
    "加密导出": "Encrypted export",
    "把 _template.md 和 people/ 打包成一个加密文件，方便拷到 U 盘随身带。回收站、ai/ 和 tools/ 不会导出，库里的文件不会被改动。":
        "Packs _template.md and people/ into one encrypted file you can carry on a USB drive. The trash, "
        "ai/ and tools/ are not exported, and nothing in the library is changed.",
    "导出": "Export",
    "至少 {min} 个字符": "At least {min} characters",
    "再输一次": "Repeat",
    "保存到": "Save to",
    "口令": "Passphrase",
    "保存加密文件": "Save encrypted file",
    "forest 加密文件 (*.forest)": "forest encrypted files (*.forest)",
    "请选择保存位置": "Please choose where to save it",
    "保存位置所在的文件夹不存在": "The folder of that location does not exist",
    "口令至少 {min} 个字符": "The passphrase needs at least {min} characters",
    "两次输入的口令不一样": "The two passphrases are different",
    "从加密文件导入": "Import from encrypted file",
    "解到一个新的空文件夹，成为一个新的明文库。不会覆盖或合并任何已有的库。":
        "Unpacks into a new, empty folder as a new unencrypted library. No existing library is overwritten or merged.",
    "导入": "Import",
    "选择 .forest 文件": "Choose a .forest file",
    "新文件夹的位置": "Where the new folder goes",
    "导出时设的口令": "The passphrase set at export",
    "加密文件": "Encrypted file",
    "解到": "Unpack to",
    "口令不对或文件被改动过时会拒绝导入，不会写任何文件。":
        "With a wrong passphrase or a modified file the import is refused and nothing is written.",
    "选择加密文件": "Choose encrypted file",
    "forest 加密文件 (*.forest);;所有文件 (*)": "forest encrypted files (*.forest);;All files (*)",
    "选择放新库的位置": "Choose where the new library goes",
    "请选择要导入的加密文件": "Please choose the encrypted file to import",
    "请填写解到哪个文件夹": "Please fill in the folder to unpack to",
    "\n\n有 {n} 个隐藏文件或链接没有导出。": ("\n\n{n} hidden file or link was not exported.",
                                         "\n\n{n} hidden files or links were not exported."),
    "忘了口令就打不开，没有找回办法。请把口令另外记好，比如记在密码管理器里，不要和导出文件放在一起。":
        "Without the passphrase the file can't be opened, and there is no way to recover it. Keep the "
        "passphrase somewhere else, e.g. in a password manager, not next to the exported file.",
    "口令至少 {min} 个字符，中文、英文、数字和空格都可以。":
        "At least {min} characters; any letters, Chinese characters, digits and spaces are fine.",
    "这个文件夹已经有东西了。导入只会解到新的空文件夹，请换一个名字。":
        "This folder is not empty. Import only unpacks into a new, empty folder; please choose another name.",
    "新文件夹的上一级文件夹不存在": "The parent of the new folder does not exist",
    "已输入 {n} 个字符，还差 {missing} 个。": ("{n} character so far, {missing} more to go.",
                                          "{n} characters so far, {missing} more to go."),
    "「{name}」有没保存的修改": "“{name}” has unsaved changes",
    "导出的是磁盘上的文件，没保存的修改不会导出。": "The export takes the files on disk; unsaved changes are not exported.",
    "已导出 {n} 人": ("Exported {n} person", "Exported {n} people"),
    "口令只有一种字符，容易被猜到。建议使用多个无关的词。":
        "The passphrase uses only one character, so it is easy to guess. Several unrelated words work well.",
    "替换已有的文件？": "Replace the existing file?",
    "{name} 已经存在，导出会替换它。": "{name} already exists; the export will replace it.",
    "已导入 {n} 人": ("Imported {n} person", "Imported {n} people"),
    "新库在 {root}。现在打开它吗？": "The new library is in {root}. Open it now?",
    "两次输入的口令不一样。": "The two passphrases are different.",
    "不保存，直接导出": "Export without saving",
    "保存后导出": "Save, then export",
    "口令 {n} 个字符，两次一致。": ("Passphrase of {n} character; both match.", "Passphrase of {n} characters; both match."),
    "口令 {n} 个字符。请在下面再输一次。": ("Passphrase of {n} character. Please type it again below.",
                                     "Passphrase of {n} characters. Please type it again below."),
    "替换": "Replace",
    "以后再说": "Later",
    "打开这个库": "Open this library",

    # ---- widgets
    "输入后回车添加": "Type and press Enter to add",
    "日历": "Calendar",
    "选择日期": "Choose a date",
    "选定": "Choose",
    "清空": "Clear",
    "点击删除": "Click to remove",
    "日期要写成 YYYY-MM-DD，或者留空": "Write the date as YYYY-MM-DD, or leave it empty",
    "不提醒": "No reminder",
    "天没联系就提醒": "days without contact, then remind me",
    "填天数就开启提醒，比如 30": "Enter days to turn it on, e.g. 30",
    "要写成 1 到 {max} 之间的天数，或者留空": "Must be a number of days from 1 to {max}, or empty",

    # ---- running the model (llm/)
    "参数不在白名单里：{flag}": "Argument not on the allow list: {flag}",
    "参数重复：{flag}": "Argument given twice: {flag}",
    "参数缺少取值：{flag}": "Argument has no value: {flag}",
    "参数取值不允许：{flag}": "Value not allowed for argument: {flag}",
    "缺少必需的参数：{required}": "Required argument missing: {required}",
    "推理进程没有给出套好模板的提示词": "The inference process returned no templated prompt",
    "推理进程没有给出分词结果": "The inference process returned no tokens",
    "推理进程拒绝了密钥": "The inference process refused the key",
    "和推理进程的连接断了（{error}）": "The connection to the inference process broke ({error})",
    "推理进程返回 {status}": "The inference process returned {status}",
    "推理进程的回复看不懂": "The inference process's reply could not be understood",
    "推理进程中途断开了，回答不完整": "The inference process stopped midway; the answer is incomplete",
    "：{msg}": ": {msg}",
    "推理出错": "Inference error",
    "下载地址不在白名单里": "The download address is not on the allow list",
    "下载被转到了不在白名单里的地址（{host}），已停止":
        "The download was redirected to an address not on the allow list ({host}) and was stopped",
    "下载的文件大小不对，已删除": "The downloaded file has the wrong size and was deleted",
    "下载的文件 SHA-256 不对，已删除": "The downloaded file has the wrong SHA-256 and was deleted",
    "下载失败（{error}）": "Download failed ({error})",
    "服务器给出的文件大小和记录的不一致，已停止": "The server's file size differs from the recorded one; stopped",
    "下载的内容比记录的大，已停止": "The download is larger than recorded; stopped",
    "不在 Flatpak 里，这个检查只给 Flatpak 版用。": "Not inside Flatpak; this check is only for the Flatpak version.",
    "✗ 没有 flatpak-spawn": "✗ no flatpak-spawn",
    "结果：通过": "Result: passed",
    "结果：没通过": "Result: failed",
    "✗ 正常的隔离环境没通过：{why}": "✗ the normal isolated environment failed: {why}",
    "✓ 正常的隔离环境通过检查，里面的 llama-server 看到的设备：{devices}":
        "✓ the normal isolated environment passed; devices llama-server sees inside: {devices}",
    "✗ 没有拒绝哈希不匹配的模型": "✗ a model with a mismatched hash was not refused",
    "✓ 拒绝了哈希不匹配的模型": "✓ a model with a mismatched hash was refused",
    "✓ 故意给网络的隔离环境被拒绝：{why}": "✓ an isolated environment given network on purpose was refused: {why}",
    "✗ 故意给网络的隔离环境没有被拒绝（退出码 {code}）":
        "✗ an isolated environment given network on purpose was not refused (exit code {code})",
    "✓ 故意多给设置文件夹的隔离环境被拒绝：{why}":
        "✓ an isolated environment given the settings folder on purpose was refused: {why}",
    "✗ 故意多给设置文件夹的隔离环境没有被拒绝（退出码 {code}）":
        "✗ an isolated environment given the settings folder on purpose was not refused (exit code {code})",
    "退出码 {code}，请核对 Landlock 状态": "exit code {code}; please check the Landlock status",
    "无": "none",
    "{reason}（{detail}）": "{reason} ({detail})",
    "llama-server 不在 Flatpak 应用里": "llama-server is not inside the Flatpak app",
    "内部错误：路径不是绝对路径": "Internal error: the path is not absolute",
    "没有找到 flatpak-spawn，建不起模型的隔离环境": "flatpak-spawn not found, so the model's isolated environment can't be set up",
    "模型的隔离环境不合格：{why}": "The model's isolated environment failed the check: {why}",
    "隔离环境里的 llama-server 没能列出设备（退出码 {code}）":
        "llama-server in the isolated environment could not list devices (exit code {code})",
    "隔离环境里没找到 {backend}。可能是显卡驱动没有进到 Flatpak 里，也可能这台机器本来就没有可用的 Vulkan 显卡。":
        "{backend} was not found in the isolated environment. The graphics driver may not be available "
        "inside Flatpak, or this computer may have no usable Vulkan GPU.",
    "模型的隔离环境没能建起来（{error}）": "The model's isolated environment could not be set up ({error})",
    "Flatpak 没能建起模型的隔离环境（门户服务拒绝了或者不可用）":
        "Flatpak could not set up the model's isolated environment (the portal refused or is unavailable)",
    "自检没通过": "its self-check failed",
    "模型文件的 SHA-256 和记录的不一致，拒绝加载": "The model file's SHA-256 doesn't match the record; refused to load it",
    "模型不是普通文件": "The model is not a regular file",
    "预设模型的哈希写在程序里，不能改": "A preset model's hash is built into the program and can't be changed",
    "哈希要是 64 位十六进制": "A hash must be 64 hexadecimal digits",
    "只能删模型文件夹里的 .gguf 文件": "Only .gguf files in the models folder can be deleted",
    "这不是一个普通文件，不删": "This is not a regular file; not deleting it",
    "这个文件不在模型文件夹里，不删": "This file is not in the models folder; not deleting it",
    "模型文件不存在": "The model file does not exist",
    "大小不对：{size} 字节": "Wrong size: {size} bytes",
    "默认。回答质量最好，8 GB 显存比较紧": "Default. Best answers; tight with 8 GB of VRAM",
    "快速模式，上下文更长": "Fast, with a longer context",
    "中文备用": "Alternative for Chinese",
    "人物问答": "People Q&A",
    "起草消息": "Draft a message",
    "会面准备": "Meeting prep",
    "邮件": "Email",
    "微信": "WeChat",
    "llama-server 的路径必须是绝对路径": "The path to llama-server must be absolute",
    "显卡设备路径无效": "Invalid GPU device path",
    "显卡渲染节点路径无效": "Invalid GPU render node path",
    "llama-server 所在文件夹的路径必须是绝对路径": "The path to llama-server's folder must be absolute",
    "llama-server 不在它的文件夹里": "llama-server is not in its folder",
    "llama-server 不在 /usr 下，沙箱里看不到它": "llama-server is not under /usr, so the sandbox can't see it",
    "无法读取 Landlock 启动程序，没有启动": "Can't read the Landlock launcher; not started",
    "沙箱没能建起来（bwrap 说：{msg}）。": "The sandbox could not be set up (bwrap says: {msg}).",
    "沙箱没能建起来。": "The sandbox could not be set up.",
    "这台电脑不让普通用户建沙箱（user namespace 被系统关掉或被 AppArmor 限制）。比如 Ubuntu 24.04 起默认这样，要在系统里给 bwrap 放行才行。":
        "This computer doesn't let normal users create sandboxes (user namespaces are turned off or "
        "restricted by AppArmor). Ubuntu 24.04 and later do this by default; bwrap has to be allowed in the system settings.",
    "没有 XDG_RUNTIME_DIR，无法建立私有的 socket 目录": "No XDG_RUNTIME_DIR, so a private socket folder can't be created",
    "Landlock 附加隔离失败，没有启动。": "The extra Landlock isolation failed; not started.",
    "模型的隔离环境不合格，没有启动：{why}": "The model's isolated environment failed the check; not started: {why}",
    "显存或内存不够。可以把上下文长度调小，或者打开「省显存」再试。":
        "Not enough VRAM or memory. Lower the context length, or turn on “Save VRAM”, and try again.",
    "推理进程崩溃了（信号 {name}）": "The inference process crashed (signal {name})",
    "推理进程退出了（退出码 {code}）": "The inference process exited (exit code {code})",
    "推理进程崩溃了（信号 {name}，在{stage}）": "The inference process crashed (signal {name}, {stage})",
    "推理进程退出了（退出码 {code}，在{stage}）": "The inference process exited (exit code {code}, {stage})",
    "启动时": "while starting",
    "加载模型时": "while loading the model",
    "加载完以后": "after loading",
    "{head}，llama-server 没有留下输出。": "{head}. llama-server left no output.",
    "{head}。llama-server 最后说：{why}": "{head}. llama-server's last words: {why}",
    "可以先换成 Vulkan 试试。「复制日志」能把完整输出交给别人看。":
        "You can try Vulkan first. “Copy log” copies the full output to show someone.",
    "「复制日志」能把完整输出交给别人看。": "“Copy log” copies the full output to show someone.",
    "沙箱里的启动检查没通过（模型文件核对或附加隔离），没有启动。":
        "The sandbox's startup check failed (model file check or extra isolation), so it didn't start.",
    "信号 {name}": "signal {name}",
    "退出码 {code}": "exit code {code}",
    "退出：{code}": "Exit: {code}",
    "{path} 不是本用户的目录，拒绝使用": "{path} is not this user's folder; refusing to use it",
    "{path} 不是 socket，拒绝覆盖": "{path} is not a socket; refusing to overwrite it",
    "没有找到 bwrap（bubblewrap），建不了沙箱。": "bwrap (bubblewrap) not found, so no sandbox can be set up.",
    "Landlock 附加隔离失败，没有启动": "The extra Landlock isolation failed; not started",
    "沙箱里的 llama-server 没能列出设备（{code}）": "llama-server in the sandbox could not list devices ({code})",
    "。它最后说：{why}": ". Its last words: {why}",
    "沙箱里的附加隔离（Landlock）挡住了 {backend}，去掉它就能看到。":
        "The sandbox's extra isolation (Landlock) hides {backend}; without it, {backend} shows up.",
    "沙箱里没找到 {backend}。可能是沙箱挡住了显卡，也可能这台机器本来就没有这个后端。":
        "{backend} was not found in the sandbox. The sandbox may be blocking the GPU, or this computer "
        "may not have that backend.",
    "推理进程已经在运行": "The inference process is already running",
    "推理进程还在运行": "The inference process is still running",
    "沙箱没能启动（{error}）": "The sandbox could not start ({error})",
    "没有找到 flatpak-spawn，建不起模型的隔离环境，所以没有启动":
        "flatpak-spawn not found, so the model's isolated environment can't be set up; not started",
    "模型文件尚未校验": "The model file has not been verified",
    "没有找到 bwrap（bubblewrap），建不了沙箱，所以没有启动": "bwrap (bubblewrap) not found, so no sandbox can be set up; not started",
    "校验后模型文件发生变化，拒绝启动": "The model file changed after it was verified; refused to start",
    "无法建立系统调用过滤器，请检查 libseccomp.so.2": "Can't set up the system call filter; please check libseccomp.so.2",

    # ---- the guard inside the Flatpak sub-sandbox (subsandbox_guard.py)
    "内部错误：不认识的参数": "Internal error: unknown argument",
    "内部错误：没有要启动的程序": "Internal error: no program to start",
    "内部错误：要启动的程序不在应用里": "Internal error: the program to start is not inside the app",
    "不在 Flatpak 沙箱里": "Not inside the Flatpak sandbox",
    "读不懂 Flatpak 的沙箱说明": "Can't read Flatpak's sandbox description",
    "隔离环境里还有网络": "The isolated environment still has network access",
    "隔离环境里还能连到桌面、声音或其他服务": "The isolated environment can still reach the desktop, sound or other services",
    "隔离环境里能看到多余的设备": "The isolated environment can see extra devices",
    "隔离环境里能看到多余的文件夹": "The isolated environment can see extra folders",
    "隔离环境里还能用 D-Bus": "The isolated environment can still use D-Bus",
    "查不了隔离环境里的网络": "Can't check the network inside the isolated environment",
    "隔离环境里看不到模型文件": "The model file is not visible in the isolated environment",
    "隔离环境里的模型文件不是只读的": "The model file in the isolated environment is not read-only",
    "隔离环境里用不了 socket 文件夹": "The socket folder can't be used in the isolated environment",
    "隔离环境里看不到需要的文件": "Needed files are not visible in the isolated environment",
    "查不了隔离环境里的主目录": "Can't check the home folder inside the isolated environment",
    "隔离环境里能看到主目录里的其他文件": "The isolated environment can see other files in the home folder",
    "隔离环境里能看到设置或笔记": "The isolated environment can see the settings or the notes",
    "隔离环境里能看到文档门户里的文件": "The isolated environment can see files in the document portal",
    "隔离环境中的模型与记录不一致": "The model in the isolated environment doesn't match the record",
    "Landlock 附加隔离失败": "The extra Landlock isolation failed",
    "检查隔离环境时出错": "Error while checking the isolated environment",
    "启动不了 llama-server": "Can't start llama-server",

    # ---- uninstall
    "forest 放的东西都删掉了。笔记库没有动。程序文件夹 {folder} 还在，不需要的话自己删掉。":
        "Everything forest put here is deleted. Your notes library was not touched. The program folder "
        "{folder} is still there; delete it yourself if you don't need it.",
    "forest 放的东西都删掉了。笔记库没有动。应用本身还在，可以在软件中心里卸载，或运行 flatpak uninstall --delete-data {app}。":
        "Everything forest put here is deleted. Your notes library was not touched. The app itself is "
        "still installed; remove it in your software center, or run flatpak uninstall --delete-data {app}.",
    "模型和记录": "Models and their records",
    "日志": "Logs",
    "不是 forest 装的，不删": "not installed by forest; not deleting it",
    "位置不对，不删": "in an unexpected place; not deleting it",
    "可能包含笔记库或未能检查全部内容，不删": "may contain a notes library, or could not be fully checked; not deleting it",
    "模型的 socket 放在这里": "the model's socket lives here",
    "{folder}\n不需要的话，退出后自己删掉这个文件夹": "{folder}\nDelete this folder yourself after quitting if you don't need it",
    "软件包": "Packages",
    "用 zypper 装的 PySide6、llama.cpp 等，要卸的话用 zypper 自己卸":
        "PySide6, llama.cpp etc. installed with zypper; remove them with zypper if you want to",
    "forest 程序所在的文件夹": "the folder forest runs from",
    "缓存": "Cache",
    "菜单项": "Menu entry",
    "图标": "Icon",
    "其中模型 {models}": "models: {models}",
    "运行时": "Runtime",
    "Flatpak 应用 {app}。退出后在软件中心里卸载，或在终端运行 flatpak uninstall --delete-data {app}":
        "The Flatpak app {app}. After quitting, remove it in your software center, or run "
        "flatpak uninstall --delete-data {app} in a terminal",
    "访问授权": "Access grants",
    "你给过的笔记库访问授权由 Flatpak 保存，要清掉的话运行 flatpak permission-reset {app}":
        "Flatpak keeps the access you granted to notes libraries; to clear it, run flatpak permission-reset {app}",
    "是一个链接，只删链接本身": "is a link; only the link itself is deleted",
    "和{why}重叠，不删": "overlaps with {why}; not deleting it",
    "确认后路径已改变，未删除": "the path changed after confirming; not deleted",
    "可能包含笔记库，未删除": "may contain a notes library; not deleted",

    # ---- python3 -m forest.vault.check
    "人物文件：{files}": "Person files: {files}",
    "原样往返一致：{same} / {files}": "Unchanged after a round trip: {same} / {files}",
    "字段总数：{fields}，其中只读保留：{verbatim_fields}，改写读回不一致：{field_rewrite_fail}":
        "Fields: {fields}, kept read-only: {verbatim_fields}, different after rewriting: {field_rewrite_fail}",
    "注释行：{comment_lines}，其他保留行：{other_lines}": "Comment lines: {comment_lines}, other kept lines: {other_lines}",
    "非 UTF-8：{not_utf8}，没有 frontmatter：{no_frontmatter}，日期格式不对：{bad_dates}，重复字段：{duplicate_keys}":
        "Not UTF-8: {not_utf8}, no frontmatter: {no_frontmatter}, bad dates: {bad_dates}, duplicate fields: {duplicate_keys}",
    "没有找到 people/ 目录，这不像一个库。": "No people/ folder found; this doesn't look like a library.",
    "结论：": "Result: ",
    "只读检查一个库能否被无损读写。": "Checks, read-only, that a library can be read and written back without loss.",
    "列出有问题的文件名和字段名（不显示值和正文）": "List the files and field names with issues (values and text are not shown)",
    "有 {issues} 条需要注意的地方；加 --show-names 可以看到是哪些文件（只显示文件名和字段名，不显示内容）。":
        "{issues} issues to look at; add --show-names to see which files (only file and field names are shown, not contents).",
    "通过，读取和写回不会改动你没编辑的内容。": "Passed: reading and writing back won't change anything you didn't edit.",
    "有问题，请把上面的数字发给我。": "There are problems; please send me the numbers above.",
    "读后原样写回会改变内容（请把这条结果告诉我，不要发文件）":
        "Writing it back unchanged would change its content (please send me this result, not the file)",
    "字段 {key} 出现了不止一次，界面只用第一个": "Field {key} appears more than once; the app uses the first",
    "不是 UTF-8，应用会把它列为无法打开": "Not UTF-8; the app will list it as unreadable",
    "没有 frontmatter": "No frontmatter",
    "（未闭合）": " (not closed)",
    "字段 {key} 是多行或特殊写法，界面里只读、原样保留": "Field {key} is multi-line or uses special syntax; read-only in the app and kept as it is",
    "字段 {key} 不是 YYYY-MM-DD": "Field {key} is not YYYY-MM-DD",
    "字段 {key} 改写后读回不一致": "Field {key} reads back differently after rewriting",
    "frontmatter 里有一行既不是字段也不是注释，原样保留": "A frontmatter line is neither a field nor a comment; kept as it is",

    # ---- python3 -m forest.vaultcrypt
    "forest 加密导出和导入": "forest encrypted export and import",
    "把库加密导出成一个文件": "Export a library as one encrypted file",
    "把加密文件解到一个新的空目录": "Unpack an encrypted file into a new, empty folder",
    "只在内存里解密，列出文件数，不写任何东西": "Decrypt in memory only and count the files; nothing is written",
    "口令（至少 12 个字符）：": "Passphrase (at least 12 characters): ",
    "已导出：{people} 人，共 {files} 个文件，{size} 字节 → {path}": "Exported: {people} people, {files} files, {size} bytes → {path}",
    "已读回核对：能用这个口令解开。": "Read back and checked: it opens with this passphrase.",
    "口令太短，至少 12 个字符。": "The passphrase is too short; at least 12 characters.",
    "解不开：口令不对，或者文件被改动过、损坏了。": "Can't decrypt: wrong passphrase, or the file was modified or damaged.",
    "这不是 forest 的加密导出文件。": "This is not an encrypted export made by forest.",
    "目标目录已存在且不是空的。导入只会解到一个新的空目录，不会覆盖已有的库。":
        "The target folder exists and is not empty. Import only unpacks into a new, empty folder and never overwrites a library.",
    "目标文件已存在，没有覆盖。请换一个文件名。": "The target file exists and was not overwritten. Please choose another file name.",
    "这台机器上的 cryptography 没有 Argon2id，无法加密或解密。":
        "The cryptography library on this computer has no Argon2id, so nothing can be encrypted or decrypted.",
    "这个文件的格式版本或参数不受支持。": "This file's format version or parameters are not supported.",
    "文件里有不该出现的内容，已拒绝导入，没有写任何文件。":
        "The file contains things it shouldn't; the import was refused and no files were written.",
    "失败：{error}": "Failed: {error}",
    "再输一次：": "Again: ",
    "没有导出的隐藏文件或链接：{n} 个": "Hidden files or links not exported: {n}",
    "已导入：{people} 人，共 {files} 个文件 → {root}": "Imported: {people} people, {files} files → {root}",
    "口令正确，文件完好：{people} 人，共 {files} 个文件。": "Passphrase correct, file intact: {people} people, {files} files.",
    "口令：": "Passphrase: ",

    # ---- email drafts (助手 › 准备发送)
    "准备发送": "Prepare email",
    "用系统的邮件程序打开这封邮件，收件人、主题和正文都填好。forest 不会自己发出去。":
        "Opens this email in your mail program with the recipient, subject and text filled in. forest never sends it itself.",
    "正在打开邮件程序…": "Opening your mail program…",
    "已在邮件程序里打开，检查后在那边发送。": "Opened in your mail program. Check it and send it from there.",
    "没能打开邮件程序：{how}。可以用「复制」手动粘贴。": "Couldn't open a mail program: {how}. You can use Copy and paste it yourself.",
    "正文太长，没有放进邮件，已复制到剪贴板，在邮件程序里粘贴。":
        "The text is too long to hand over, so it was copied to the clipboard: paste it in your mail program.",
    "在邮件程序里填上收件人。": "Fill in the recipient in your mail program.",
    "草稿没有主题，在邮件程序里补上。": "The draft has no subject; add one in your mail program.",
    "草稿里还有 {blanks} 要换掉。": "The draft still has {blanks} to replace.",
    "{name} 的资料里": "{name}'s profile",
    "资料里": "The profile",
    "{who}没有邮箱。可以在这里填，也可以留空，到邮件程序里再填。":
        "{who} has no email address. Enter one here, or leave it empty and fill it in in your mail program.",
    "{who}有 {n} 个邮箱，选一个或者改写。": ("{who} has {n} email address. Use it or change it.",
                                     "{who} has {n} email addresses. Pick one or change it."),
    "{lead}forest 不会自己发出去，在邮件程序里检查后再发。":
        "{lead} forest never sends it itself: check it in your mail program and send it from there.",
    "打开邮件程序": "Open mail program",
    "可以不填": "Optional",
    "收件人": "To",
    "主题": "Subject",
    "这个地址看起来不对：{address}": "This address doesn't look right: {address}",
    "没有找到能打开邮件的程序（xdg-open）": "No program found that can open email (xdg-open)",

    # ---- promises panel (答应过的事)
    "还没有。在下面写下答应对方的事，按回车就记上了。": "None yet. Write down what you promised below and press Enter.",
    "答应了什么？写好按回车": "Add a promise…",
    "截止日期（可不填）": "Due (optional)",
    "答应的事": "Promise",
    "截止日期": "Due date",
    "编辑或删除": "Edit or delete",
    "添加": "Add",
    "答应了什么？": "What did you promise?",
    "标记为没做完": "Mark as not done",
    "标记为做到了": "Mark as done",
    "截止 {date}": "Due {date}",
    "还没有。": "None yet.",
    "笔记已改动，承诺与跟进已刷新，请再试一次。": "The notes changed, so the promises were reloaded. Please try again.",
    "今天截止": "Due today",
    "明天截止": "Due tomorrow",
    "{n} 天后截止": ("Due in {n} day", "Due in {n} days"),
    "{month}{day}日截止": "Due {month} {day}",
    "{date} 截止": "Due {date}",
    "1月": "Jan", "2月": "Feb", "3月": "Mar", "4月": "Apr", "5月": "May", "6月": "Jun",
    "7月": "Jul", "8月": "Aug", "9月": "Sep", "10月": "Oct", "11月": "Nov", "12月": "Dec",

    # ---- labels for keys people add by hand
    "生日": "Birthday",
    "昵称": "Nickname", "性别": "Gender", "代词": "Pronouns", "年龄": "Age",
    "出生地": "Birthplace", "城市": "City", "常驻地": "Location", "国家": "Country",
    "地址": "Address", "家庭住址": "Home address", "国籍": "Nationality",
    "学校": "School", "大学": "University", "学院": "College", "专业": "Major",
    "学位": "Degree", "教育背景": "Education", "毕业年份": "Graduation year",
    "班级": "Class", "公司": "Company", "部门": "Department", "职称": "Title",
    "岗位": "Position", "行业": "Industry", "网站": "Website", "主页": "Homepage",
    "博客": "Blog", "微博": "Weibo", "电话": "Telephone",
    "工作电话": "Work phone", "家庭电话": "Home phone", "传真": "Fax",
    "工作邮箱": "Work email", "私人邮箱": "Personal email", "配偶": "Spouse", "伴侣": "Partner",
    "子女": "Children", "家人": "Family", "爱好": "Hobbies", "兴趣": "Interests",
    "饮食": "Diet", "过敏": "Allergies", "宗教": "Religion", "纪念日": "Anniversary",
    "备注": "Notes", "来源": "Source", "状态": "Status", "关系": "Relationship",

    # ---- 添加资料
    "＋ 添加资料": "+ Add field",
    "添加资料": "Add field",
    "新的一项会加在「其他」最下面。名称可以写中文，比如「微信」或「爱吃的菜」。":
        "The new field goes at the bottom of “Other”. Name it in any language, e.g. “WeChat” or “Favourite food”.",
    "名称": "Name",
    "删除这一项（保存后生效）": "Remove this field (takes effect when you save)",
    "{tip}：{label}": "{tip}: {label}",
    "请填写名称": "Please enter a name",
    "名称只能用文字、数字、- 和 _，并且不能以数字开头": "A name can use letters, digits, - and _, and can't start with a digit",
    "「{label}」已经有了，已经填进去": "“{label}” is already there; the value went into it",
    "「{label}」由「记一次互动」自动填写": "“{label}” is filled in by Log an interaction",
    "「{label}」是多行写法，请在文本编辑器里修改": "“{label}” spans several lines; change it in a text editor",
    "这个文件不能添加资料": "Fields can't be added to this file",
    "「{label}」在界面里只读": "“{label}” is read-only here",
    "内容里有没法写进文件的字符": "The value has characters that can't be written to the file",
    "没能添加": "Couldn't add the field",
    # model crash help (PR #36)
    "显卡没能用上，现在用 CPU 运行，回答会慢很多。原因：{reason}\n「复制日志」里有显卡那次的完整输出。":
        "The GPU couldn't be used, so the model now runs on the CPU and answers much more slowly. "
        "Why: {reason}\n“Copy log” has the full output of the GPU attempt.",
    "Flatpak 隔离环境": "Flatpak sub-sandbox",
    "bwrap 沙箱": "bwrap sandbox",
    "llama-server：{program} · 后端 {backend}": "llama-server: {program} · backend {backend}",
    "模型：{model} · 上下文 {ctx} · 省显存 {kv}": "Model: {model} · context {ctx} · save VRAM {kv}",
    "状态：{status}": "Status: {status}",
    "开": "on",
    "关": "off",
    "显卡没能启动，改用 CPU…": "The GPU didn't start, switching to the CPU…",
    "—— 显卡没能启动，改用 CPU ——": "--- The GPU didn't start, switched to the CPU ---",
    "就绪（用 CPU）": "Ready (on CPU)",
    "正在用 CPU 加载模型…": "Loading the model on the CPU…",
    "复制日志": "Copy log",
    "复制 llama-server 最后的输出，方便交给别人看。只在内存里，不写文件；已请求 Klipper 不记录。":
        "Copy llama-server's last output to show someone. It stays in memory, no file is written, "
        "and Klipper is asked not to keep it.",
    "已复制": "Copied",
    "只有列出设备可以不加 Landlock": "Only listing devices may run without Landlock",
    # contacts import (.vcf / CSV)
    "导入通讯录（vCard / CSV）…": "Import Contacts (vCard / CSV)…",
    "选择通讯录文件": "Choose a contacts file",
    "通讯录 (*.vcf *.vcard *.csv *.VCF *.CSV)": "Contacts (*.vcf *.vcard *.csv *.VCF *.CSV)",
    "导入联系人": "Import contacts",
    "从「{file}」读到 {n} 人。点「导入」之前不会写入任何文件。": (
        "Found {n} person in “{file}”. Nothing is written until you click Import.",
        "Found {n} people in “{file}”. Nothing is written until you click Import."),
    "{n} 人可能已经在库里或在文件里重复，默认跳过；也可以合并，合并只补上空着的资料，不改已有的。": (
        "{n} person may already be in the library or appear twice in the file and will be skipped. "
        "You can merge instead: merging only fills in empty fields and never changes what's there.",
        "{n} people may already be in the library or appear twice in the file and will be skipped. "
        "You can merge instead: merging only fills in empty fields and never changes what's there."),
    "认不出的列存为自定义资料：{keys}。": "Columns forest doesn't recognize are kept as custom fields: {keys}.",
    "{n} 张照片是网络链接，没有下载。": (
        "{n} photo is a web link and wasn't downloaded.",
        "{n} photos are web links and weren't downloaded."),
    "{n} 条没有姓名、邮箱或电话，已略过。": (
        "{n} entry has no name, email or phone and was left out.",
        "{n} entries have no name, email or phone and were left out."),
    "文件里超过 {n} 人，只读了前 {n} 人。": "The file has more than {n} people; only the first {n} were read.",
    "等": " and more",
    "姓名相同": "same name",
    "手机号相同": "same phone",
    "邮箱相同": "same email",
    "库里已有的人：": "People already in the library:",
    "全部跳过": "Skip all",
    "全部合并": "Merge all",
    "方式": "Action",
    "说明": "Note",
    "新建": "Add",
    "跳过": "Skip",
    "合并到「{name}」": "Merge into “{name}”",
    "仍然新建": "Add anyway",
    "可能是「{name}」（{why}）": "May be “{name}” ({why})",
    "和前面的「{name}」重复（{why}）": "Repeats “{name}” above ({why})",
    "有头像": "has a photo",
    "另有 {n} 项资料": ("{n} more field", "{n} more fields"),
    "导入 {n} 人": ("Import {n} person", "Import {n} people"),
    "「{name}」的文件名只能用小写字母、数字和连字符，比如 xiao-wang":
        "The file name for “{name}” can only use lowercase letters, digits and hyphens, like xiao-wang",
    "文件名「{stem}」已经有人用了": "The file name “{stem}” is already taken",
    "文件太大了（最多 64 MB）。": "The file is too large (64 MB at most).",
    "读不出文件的文字编码。请另存为 UTF-8 再试。": "Couldn't tell the file's text encoding. Save it as UTF-8 and try again.",
    "这不像是通讯录导出的 vCard 或 CSV 文件，或者文件已损坏（比如引号没有配对）。":
        "This doesn't look like a vCard or CSV contacts export, or the file is damaged (for example, a quote is never closed).",
    "文件里没有可导入的联系人。": "The file has no contacts to import.",
    "文件里没有带姓名、邮箱或电话的联系人。": "The file has no contacts with a name, email or phone.",
    "新建 {created} 人，合并 {merged} 人，跳过 {skipped} 人。": "Added {created}, merged {merged}, skipped {skipped}.",
    "\n合并时有 {n} 项和库里不一样，保留了库里的。": (
        "\nWhile merging, {n} field differed from the library; the library's value was kept.",
        "\nWhile merging, {n} fields differed from the library; the library's values were kept."),
    "\n{n} 人没有写入：{names}。请检查库的状态、空间和权限。": (
        "\n{n} person wasn't written: {names}. Check the library's state, space and permissions.",
        "\n{n} people weren't written: {names}. Check the library's state, space and permissions."),
    "导入完成": "Import finished",
    "部分没有导入": "Some contacts weren't imported",
}
