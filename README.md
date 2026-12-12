# forest

离线、单用户的人脉笔记桌面应用（openSUSE Tumbleweed + KDE Plasma）。Markdown 文件是唯一的数据源；本地大模型（llama-server）在 bwrap 沙箱里运行，只通过 Unix socket 通信。

- 需求：[PROMPT.md](PROMPT.md)
- 设计说明：[docs/DESIGN.md](docs/DESIGN.md)（第 11 节是已定的 15 项决定）

## 当前进度

| 阶段 | 内容 | 状态 |
|---|---|---|
| 1 | 数据层和测试：frontmatter 解析与写回、正文分节操作、原子保存、外部修改检测、检索、提醒 | 完成 |
| 2 | 人物管理界面：库、人物列表、搜索和标签筛选、表单与正文编辑、快捷操作、保存冲突处理、启动脚本和菜单项 | 完成 |
| 3 | 提醒视图：该联系了、很久没联系、还没联系过、答应过的事、日期写错的字段 | 完成 |
| 4 | 推理进程和沙箱 | 未开始 |
| 5 | AI 助手 | 未开始 |
| 6 | 加密导出和导入：整库打包，Argon2id + AES-256-GCM，导入只解到新的空文件夹 | 完成（和第 4 阶段并行开发） |

## 安装依赖

都用官方源的包，不用 pip。界面需要 PySide6，数据层需要 PyYAML，跑测试需要 pytest：

```
sudo zypper install python313-pyside6 python313-PyYAML python313-pytest
```

界面测试不需要 pytest-qt。没装 PySide6 时界面测试会自动跳过，其余测试照常运行。

## 怎么测试

在仓库根目录运行：

```
python3 -B -m pytest
```

装了 PySide6 时，预期最后一行是 `225 passed`（第一到第三阶段 164 个，第六阶段 61 个）；没装 PySide6 时是 `162 passed, 2 skipped`。第六阶段的测试需要 `python313-cryptography`（你本机已装）。界面测试用 Qt 的 offscreen 模式，不会弹出窗口。`-B` 加上 pytest 配置里的 `-p no:cacheprovider`，跑完不会在仓库里留下 `__pycache__` 或 `.pytest_cache`。测试只用 `tests/fixtures/library/` 里的虚构人物，并且都在临时目录的副本上进行。

### 用你自己的库做只读检查

```
PYTHONPATH=src python3 -B -m forest.vault.check ~/你的库目录
```

它只以只读方式打开 `people/*.md`，在内存里检查：读进来再原样写出是否逐字节相同；每个可编辑字段改写后能否读回同样的值；日期是否是 `YYYY-MM-DD`。它不写任何文件，只输出数字。预期看到：

```
原样往返一致：N / N
...
结论：通过，读取和写回不会改动你没编辑的内容。
```

加 `--show-names` 会列出需要注意的文件名和字段名（比如写成多行的 `aliases`），但从不显示字段的值或正文。

## 第二阶段：试用界面

先用测试库的副本试，不要直接拿真实的库：

```
cp -r tests/fixtures/library /tmp/forest-demo
bin/forest /tmp/forest-demo
```

预期看到：左边 4 个虚构人物（Alex Morgan、Lena Fischer、王晓、陈雨），点一个人，右边是这个人的资料页，上方「资料 / 笔记」切换表单和正文。界面跟随系统的浅色或深色，强调色跟随系统设置。可以试这些：

1. 搜索框输入「小王」只剩王晓，输入「LiDAR」只剩 Lena Fischer；标签下拉选 forestry 剩 2 人。
2. 改一个字段，标题栏前面出现 `*`，右上角显示「有未保存的修改」，按 Ctrl+S 或点「保存」。用 `diff` 或 `git diff --no-index tests/fixtures/library/people /tmp/forest-demo/people` 对比，应该只有那一行变了，行尾注释还在。
3. 点「记一次联系」（日期默认今天，可以改）、「记一次送礼」，或勾选「答应过的事」，保存后正文多出对应的一行，记联系时 `last_contact` 变成你选的日期。资料页不再单独显示上次/下次联系的字段，文件里已有的 `next_contact`、`next_reason` 原样保留，头部仍会显示下次联系提示。
4. 应用开着时，用别的编辑器改同一个文件并保存：上方出现「这个文件在别处被修改了」和「重新加载」。如果你这边也有没保存的修改，按 Ctrl+S 会弹出选项：放弃我的修改、查看差异、另存为副本、取消，不会覆盖那边的修改。
5. 切换人物或关闭窗口时，如果有没保存的修改，会问你保存、不保存还是取消。
6. 左上角「+」或「人物 → 新建人物」：中文名要自己填拼音文件名，已存在的文件名会被拒绝。
7. 切到「笔记」，点「预览」看渲染后的正文。点里面的链接会先问你；网络图片一律不加载。

试完删掉副本：`rm -r /tmp/forest-demo`。之后在「库 → 打开库」里选你自己的库目录，应用会记住它。

## 第三阶段：提醒

同样先用测试库的副本。测试库里的日期在 2027 年，按今天的日期看大多还没到期，所以这一步用环境变量把「今天」固定成 2027-03-05（只在启动脚本里生效，不写进设置）：

```
rm -rf /tmp/forest-demo && cp -r tests/fixtures/library /tmp/forest-demo
FOREST_TODAY=2027-03-05 bin/forest /tmp/forest-demo
```

预期看到：

1. 打开库后右边先显示「提醒」页，左上角「提醒」一行右侧是 3。
2. 「该联系了 3」：陈雨「过期 4 天」排第一，然后 Lena Fischer「3 天后」、Alex Morgan「5 天后」，每行下面是 `next_reason`。
3. 「答应过的事 5」：每条下面写着是谁的。「很久没联系 2」：王晓 105 天、陈雨 67 天。「还没有联系记录 1」：Lena Fischer。
4. 点任意一行，跳到那个人的资料页；点左上角「提醒」或按 Ctrl+R 回来。有没保存的修改时会先问你。
5. 点陈雨 →「记一次联系」：对话框只有日期（默认今天）、场合、内容三格。记下并保存，回到提醒页，陈雨从「该联系了」里消失，数字变成 2：她的下次联系（2027-03-01）已经到期，记联系时会自动清空 `next_contact` 和 `next_reason`。用 `diff` 看文件，只有这两行、`last_contact` 和往来记录多的一行变了。再给 Lena Fischer 记一次联系，她的下次联系在 3 天后，不会被清掉。
6. 「提醒设置…」改提前天数和久未联系的天数，列表立刻按新数字刷新；这两个数字存在 `~/.config/forest/settings.json` 里。

提醒页只读，不会自己改任何文件；它在打开库、保存、重新加载和窗口重新激活（日期变了）时刷新。

### 字体

字母和数字用 JetBrains Mono，中文用阿里巴巴普惠体，两个字体都没有的字用系统字体。字号和粗细不变。哪个没装就跳过哪个，都没装时和以前一样全用系统字体。仓库里不带字体文件。

JetBrains Mono 用官方源的包：

```
sudo zypper install jetbrains-mono-fonts
```

阿里巴巴普惠体要从阿里巴巴字体官网下载（普惠体 3.0 或更早的版本都认），把解压出来的 `.ttf` 或 `.otf` 复制到 `~/.local/share/fonts/alibaba-puhuiti/`，然后：

```
fc-cache -f ~/.local/share/fonts
fc-list : family | grep -i -E 'jetbrains mono|puhuiti|普惠体' | sort -u
```

最后一条能看到 `JetBrains Mono` 和带 `PuHuiTi`（或「普惠体」）的名字就装好了，重新打开 forest 生效。普惠体有的版本把每个粗细拆成单独的字体名，forest 会选其中的常规体（55 Regular），粗体由系统合成。卸载普惠体就删掉那个文件夹再跑一次 `fc-cache -f ~/.local/share/fonts`。

### 安装到菜单

```
scripts/install-desktop.sh
```

只写两个文件：`~/.local/share/applications/forest.desktop` 和 `~/.local/share/icons/hicolor/scalable/apps/forest.svg`。菜单项指向当前这个仓库的 `bin/forest`，所以仓库目录不要移动；路径里有空格时脚本会拒绝安装。卸载：`scripts/install-desktop.sh --uninstall`。

### 界面阶段的安全细节

- 启动时先关闭核心转储（`RLIMIT_CORE=0`）并设置 `PR_SET_DUMPABLE=0`，应用崩溃时内存里的笔记不会写进 core 文件，同一用户的其他进程也不能 ptrace 读它的内存。没能关闭时状态栏会提示。
- 设置只有 `~/.config/forest/settings.json` 一个文件（权限 0600），里面只有库路径、最近打开的库和提醒天数，没有人名、文件名或正文。
- `bin/forest` 设置了 `PYTHONDONTWRITEBYTECODE=1`，运行时不会在仓库里生成 `__pycache__`。
- 不写日志，不联网。预览用 `QTextBrowser`，不带浏览器引擎。

## 第六阶段：加密导出和导入

日常使用时库仍然是明文 md 文件，靠 LUKS 保护。要把库拷到 U 盘随身带时，用「库 → 加密导出…」打包成一个 `.forest` 文件；在别处用「库 → 从加密文件导入…」解开。

- **导出什么**：只有 `_template.md` 和 `people/` 里的文件。`ai/`（里面有旧的 `llama.key`）和 `tools/` 不导出；隐藏文件（比如编辑器的 `.swp`）和软链接也不导出，导出完成时会告诉你跳过了几个。
- **怎么加密**：口令（至少 12 个字符，中文也算）经 Argon2id 派生密钥（256 MiB 内存、3 轮、4 线程，一次大约 0.3 秒），再用 AES-256-GCM 加密整个包。两者都来自 `cryptography`，没有自己实现的算法。文件头里只有格式版本、KDF 参数、salt 和 nonce，没有人名、文件名或人数；文件头也在认证范围内，改一个字节就解不开。
- **忘了口令就打不开**，没有找回办法。口令请另外记好，不要和导出文件放在一起。
- **导出不改库里的任何文件**。默认不覆盖已有的同名文件，要覆盖会先问你。写完会读回来解密一遍，确认能用这个口令解开。导出文件权限 0600；写法不依赖硬链接和 chmod，FAT/exFAT 格式的 U 盘也能用。
- **导入只解到一个新的空文件夹**，变成一个新的库，不会覆盖、也不会合并进任何已有的库。先在同级目录的隐藏临时文件夹里解开，全部写完才改名到位；目标文件夹在这期间被放进了东西，改名会失败，什么都不动。口令不对或文件被改动过时，什么文件都不写。包里的每一项都先检查：只允许 `_template.md` 和 `people/...`，只允许普通文件和目录，拒绝绝对路径、`..`、链接、设备文件和重复项。
- 有没保存的修改时，导出前会问你先保存、不保存直接导出（导出磁盘上的版本），还是取消。
- 口令只在对话框里，对话框关闭时清空；不写日志、不写设置，命令行版也只从终端读（不回显），不接受命令行参数或环境变量。Python 没法保证内存里的字符串被立即抹掉，这一点靠第二阶段已经关掉的核心转储和 ptrace 兜底。

### 先确认本机的 cryptography 支持 Argon2id

```
python3 -c "from cryptography.hazmat.primitives.kdf.argon2 import Argon2id as A; import os; A(salt=os.urandom(16), length=32, iterations=3, lanes=4, memory_cost=262144).derive(b'x'*12); print('Argon2id OK')"
```

预期输出 `Argon2id OK`。不用装别的包：`python313-cryptography` 50.0.1 链接系统的 OpenSSL 3，Argon2id 在 OpenSSL 3.2 以后就有。如果报 `UnsupportedAlgorithm`，先 `sudo zypper dup` 更新 `libopenssl3` 和 `python313-cryptography`，界面里也会提示「没法加密」，不会悄悄换算法。

### 在界面里试

```
rm -rf /tmp/forest-demo /tmp/forest-restored /tmp/demo.forest
cp -r tests/fixtures/library /tmp/forest-demo
bin/forest /tmp/forest-demo
```

1. 「库 → 加密导出…」：保存到改成 `/tmp/demo.forest`，口令输 11 个字符，提示「还差 1 个」，点「导出」被拒。输够 12 个、两次一致后导出，约一秒后显示「已导出 4 人」。
2. 再导出一次到同一个文件名：先问你要不要替换。
3. 「库 → 从加密文件导入…」：选 `/tmp/demo.forest`，解到 `/tmp/forest-demo`（已有的库），点导入，提示「这个文件夹已经有东西了」，不让继续。改成 `/tmp/forest-restored`，口令故意输错，提示「解不开」，`/tmp/forest-restored` 不会出现。输对口令，显示「已导入 4 人」，点「打开这个库」，左边是同样的 4 个人。
4. 对比：`diff -r /tmp/forest-demo/people /tmp/forest-restored/people && diff /tmp/forest-demo/_template.md /tmp/forest-restored/_template.md` 没有输出；`ls /tmp/forest-restored` 只有 `_template.md` 和 `people`，没有 `ai` 和 `tools`。
5. 篡改测试：`printf '\x00' | dd of=/tmp/demo.forest bs=1 seek=1000 conv=notrunc`，再导入到一个新文件夹，提示「解不开」。

### 命令行版（同一套代码，方便在没有界面的机器上用）

```
PYTHONPATH=src python3 -B -m forest.vaultcrypt export /tmp/forest-demo /tmp/demo2.forest
PYTHONPATH=src python3 -B -m forest.vaultcrypt check /tmp/demo2.forest
PYTHONPATH=src python3 -B -m forest.vaultcrypt import /tmp/demo2.forest /tmp/forest-restored2
```

口令都从终端读，不回显。预期依次看到 `已导出：4 人，共 5 个文件 …`、`口令正确，文件完好：4 人，共 5 个文件。`、`已导入：4 人，共 5 个文件 …`。口令不对时退出码 1，口令太短或两次不一致时退出码 2。`check` 只在内存里解密，不写任何文件。

试完删掉：`rm -rf /tmp/forest-demo /tmp/forest-restored /tmp/forest-restored2 /tmp/demo.forest /tmp/demo2.forest`。

## 数据层的行为

- **只改你动过的那一行。** frontmatter 按行保存原文；改一个字段只重新生成那一行，行尾注释、字段顺序、未知字段、空行和注释行都原样保留。新字段加在 frontmatter 末尾。
- **值一律当字符串读。** 用 PyYAML 的 `BaseLoader`，所以 `no` 不会变成 false，日期不会被改写格式。可编辑的只有单行字符串和单行列表 `[a, b]`；多行写法（例如分行的 `- 雨哥` 列表）、嵌套结构、锚点等能读就读，但在界面里只读、原样保留。
- **编码细节不变。** UTF-8 BOM、CRLF 或 LF、文件末尾有没有换行，都按原文件保留。不是 UTF-8 的文件会被列为无法打开，不会被改动。
- **原子保存。** 先写同目录的临时文件，fsync，再 rename 覆盖，并 fsync 目录；保留原文件权限。新建的人物文件权限是 0600。
- **不覆盖别处的修改。** 保存前重新读取文件并和加载时的 SHA-256 比对，不一致（包括被删除）就拒绝保存，交给界面让你选择。软链接的人物文件只读。
- **新建人物** 用 `_template.md` 生成，文件名由你填（小写字母、数字和连字符），已存在就拒绝，不会覆盖。英文名会给出建议文件名，中文名不猜拼音。
- **记一次联系** 在「往来记录」最上面插入 `- 日期 场合 内容`（沿用该节已有的列表符号），同时把 `last_contact` 改为这次联系的日期。**记一次送礼** 在「送礼记录」表格末尾加一行，没有表格就建一个。**答应过的事** 勾选时同时核对行号和原文，对不上就拒绝。
- **检索** 按优先级挑笔记：手动指定的人 > 指定的 tag > 问题里提到的姓名、别名或文件名 > 关键词打分（中文两字一组，英文按词，去掉停用词）。超出字数上限时先截短（保留 frontmatter、一句话、关心的事和最近 10 条往来记录），还放不下就跳过，并且返回被跳过的名单。
- **提醒** 列出 7 天内到期（含已过期）的 `next_contact`、超过 60 天没联系的人、从没联系过的人、所有未完成的「答应过的事」，以及日期写法不对的字段（单独列出，不悄悄忽略）。

数据层不写日志，异常信息里只有文件名和字段名，不含正文。测试里有一条会扫描源码，确保除了以后的 `llm/download.py`，代码里没有任何联网模块。

## 目录

```
bin/forest        启动脚本
scripts/          install-desktop.sh
data/             菜单项模板和图标
src/forest/
├── __main__.py   入口（先关闭核心转储，再启动界面）
├── gui/          main_window.py  editor.py  dialogs.py  vault_dialogs.py  widgets.py  preview.py
├── vault/        frontmatter.py  body.py  person.py  library.py  naming.py  check.py
├── search/       tokenize.py  retrieve.py  filter.py  stopwords_*.txt
├── vaultcrypt.py 加密导出和导入（gui/vault_dialogs.py 是它的对话框）
├── settings.py   paths.py  harden.py
└── reminders.py
tests/            pytest 测试和虚构的测试库
docs/DESIGN.md    设计说明
```

## 已知限制

- 还没有 AI 助手（第 4、5 阶段）。
- 加密导出是整库一次性加密，没有增量备份，也不能只导出部分人物；导入不会和已有的库合并，要合并请自己用文件管理器挪文件。
- 多行写法的字段只读；如果想在界面里编辑，需要先手动改成单行 `[a, b]`。
- 保存前的比对和 rename 之间有极短的时间窗，期间若有别的程序写入同一文件，可能被覆盖。界面会监视文件并在窗口切回来时再检查一次，能发现的外部修改都会提示。
- 文件名不能在界面里改；要改名请在文件管理器里改，应用会自动刷新列表。
- 界面测试在云端用 PySide6 6.12.1 跑过；你本机的 6.12.0 请以本机结果为准。
