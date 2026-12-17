# WP04.1　原生 Windows 运行时来源与许可

工作稿 · 授权实施基点 `0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd` · 历史 W0 `f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b` · 2026-12-17 · **尚未批准引入任何依赖**。全部安装、下载、构建、签名和发布留待后续授权；当前实际 Windows 制品尚未取得。唯一拟提交路径为本文件，状态：待独立复核。

## 1　范围、授权与证据口径

- **任务边界【规划】**：CSV 第 5 行 WP04 的交付为“比较依赖来源和许可证及工具链”，拒收条件为“未批准依赖不得接入”；本卡小步 WP04.1 的唯一输出为本文件，要求“对照两栈依赖来源及许可，未核来源明确阻塞，禁止安装”（`docs/windows/Forest-Windows-Dispatch-v0.1.md:57`）。本次授权仅限 WP04.1，不代表 WP04 整卡或 G0 已通过。
- **前置与状态【实证/规划】**：WP04 前置为 WP01，外部条件为“规划后另行启动”，CSV 当前记录 WP04“未开始”（`docs/windows/Forest-Windows-Tasks-v0.1.csv:5`）。`docs/windows/baseline/W0-delta.md:5` 记录的 WP01 实施点为 `70d81d2d...`，而本次授权与起始稿使用基点 `0f5b35e1...`；两者不一致，且 `W0-delta.md:7` 仍记“待提交与合入、未登记已验收、G0 未通过”。本稿按授权基点记录，**证据绑定基点差异与前置验收状态待监制核清**；因禁止 Git/联网，本卡不能独立核验提交关系或当前工作树对应关系。
- **技术路线【规划】**：用户选定 Windows 原生 Python 3.13 + PySide6（Qt 6）+ cryptography，目标独立分发、用户无需另装 Python；WSL2/WSLg 不进入产品依赖。保留 C#/.NET + WPF 仅作纸面对照，不并行实现、不自行转向；若 WJ01 无法通过安全门，停止受影响路线并提交决策（起始稿第 7 行；`docs/windows/Forest-Windows-Plan-v0.1.md:23-29,54`）。
- **证据口径**：本稿“实证”仅指授权只读文件中的静态事实，不等于上游真实性、外部 CI 结果或独立审查结论；“规划”指已批准文件中的决定/要求；“待核”指未取得、未联网核验或需后续制品证明者。所有外部链接均只是调查入口，未联网核验。

## 2　现有文件事实与边界

|性质|来源|已确认事实与限制|
|---|---|---|
|实证|`pyproject.toml:6-11`、`LICENSE:1-2`|项目要求 `requires-python >= 3.13`，许可声明 `AGPL-3.0-or-later` 并附 AGPLv3 全文；`dependencies = []` 的注释明确 Linux 运行依赖来自 openSUSE 官方包而非 pip，**不等于没有运行时依赖**，也不是 Windows 依赖锁。|
|实证|`.github/requirements-test.txt:1-25`|CI/AppImage 测试安装的固定版本+单一 SHA-256 wheel：`pyside6-essentials==6.12.1`、`shiboken6==6.12.1`、`pyyaml==6.0.4`、`cryptography==51.0.1`、`cffi==2.1.1`、`pycparser==3.12`，另有 `pytest==9.2.0` 及测试依赖。文件未写 wheel 文件名、平台或 ABI 标签；其 Linux/AppImage 属性来自第 1-3 行说明和 Ubuntu CI 上下文，**不能作为 Windows 版本/哈希证据**；与 `packaging/sources.txt` 一致的自述未独立复核。|
|实证|`.github/workflows/ci.yml:19-63`|仅在 `ubuntu-24.04`、Python 3.13（未固定补丁版）运行：在线 apt 安装 Linux 库/bwrap，pip 按哈希安装，检查 Qt/Argon2id 导入与 bwrap，再跑 pytest 且禁止 skipped。无 Windows runner、Windows 命令、SBOM、离线构建、签名或安装验证。|
|实证|`docs/DEVELOPMENT.md:5-12,71-75,82-122,191`|Linux 开发依赖 openSUSE 包且约定不引入需 pip 安装的运行时依赖；加密测试要求 cryptography 支持 Argon2id，文档称需 OpenSSL 3.2 及以上并给出导入表达式；AppImage 使用固定摘要 Ubuntu 24.04/`python:3.13` 镜像、固定版本与 SHA-256 缓存、`BUNDLE.json`、包内 `licenses/` 及 GitHub 构建证明。**均为 Linux 既有先例或要求，不能外推 Windows**；本轮未读 `packaging/` 实际文件。|
|实证|`docs/SECURITY-MODEL.md:7,23,79-88`|Linux 侧以关闭核心转储/ptrace、bwrap/Landlock、Yama 和源码级“唯一联网模块”约束风险；加密库/导出依赖 Argon2id（256 MiB、3 轮、4 路）与 AES-256-GCM。Windows 必须重查最终依赖、安装器与系统控制，Linux 控制与扫描结论不是 Windows 证据。|
|实证|`src/forest/vault/encrypted.py:8,29-46,81,148,154`|顶层 `import fcntl`，提交使用 `fcntl.flock`，出现 `0o700/0o600` 权限位，使用 `AESGCM` 并以 `262144, 3, 4` 调用 `vc._derive_key`。Windows 原生 CPython 无 POSIX `fcntl`，当前模块不能直接导入复用；`vaultcrypt.py` 系统 I/O 细节未在授权清单内读取，待核。计划禁止简单换路径、跳过锁、模拟 POSIX 权限或直接打包入口（`Plan:23-27`）。|
|实证|`docs/windows/baseline/W0-delta.md:35,53-60,105-112`|所记录区间只增规划/威胁文档；两次历史提交的 Linux CI 运行（tests 219/222）成功、步骤列表未见跳过但未逐条核查日志；未执行 Windows 构建或设备验证；任务表已验收 0、最早未过门 G0。上述 CI 不覆盖本卡基点或 Windows。|
|规划|`docs/windows/Forest-Windows-Plan-v0.1.md:15-17,23-27,65,75-79,85,94,98-101`|首版候选为受维护的 Windows 11 x64、普通用户、已验证本地 NTFS、纯离线、仅加密工作库；不得整体导入 Linux 运行时；核心禁止主动/间接联网、遥测、远程字体、WebView、HTML、自动 URL；正式密码参数与无损语义固定；须 Windows 真机检验 Qt 无障碍/输入/字体/DPI；WB01 固定工具链/来源/哈希/离线缓存，WR01 优先验证 MSIX 并提供双洁净构建、SBOM、许可与来源证明，WR02 受控签名且 Agent 不接触密钥。|
|实证|`docs/windows/supply/runtime.md:9-17`（整合前原稿）|原稿只有对象、调查网址与待核项，明确实际制品尚未取得、网址仅为调查入口。本稿在不引入任何新制品证据的前提下补全证据要求、正反例和阻断条件；**所有 Windows 制品/哈希/许可文本/SBOM/测试仍待取得**。|

**来源入口（待核，未联网）**：CPython [Windows 嵌入式发行说明](https://docs.python.org/3.13/using/windows.html#the-embeddable-package)；PySide6/Shiboken/Qt [Qt for Python 许可](https://doc.qt.io/qtforpython-6/licenses.html)；cryptography [官方安装说明](https://cryptography.io/en/latest/installation/)。内部起点为 `pyproject.toml`、`.github/requirements-test.txt`、`.github/workflows/ci.yml`、`docs/DEVELOPMENT.md` 与 `docs/SECURITY-MODEL.md`。链接内容不等于版本绑定或许可证据。

## 3　对象、来源、平台/ABI 与证据缺口

统一目标平台为 Windows 11 x64 原生、CPython 3.13 x64、纯离线、独立分发；所有原生组件须为匹配的 Windows x64 制品与 CPython 3.13 ABI（wheel 标签、DLL/PE、Qt 插件与 CRT 以实际文件核对），不得依赖系统 Python、系统 Qt、Linux `.so`、WSL 或 offscreen 替代。下列 Linux 版本号只是对照起点，不是 Windows 锁定版本。

### 3.1 CPython 3.13 x64

- **已知线索**：`requires-python = ">=3.13"`（`pyproject.toml:6`）；Linux CI 仅写 `"3.13"`（`.github/workflows/ci.yml:30`）；Linux 镜像 `python:3.13`（`DEVELOPMENT.md:92-96`）；起始稿调查入口为 Windows 嵌入式发行说明。均为 Linux 对照或调查线索。
- **证据缺口【待核】**：精确补丁版（3.13.x）、官方来源与获取链、SHA-256、Authenticode 签名/签名者验证、许可与第三方声明、完整文件与标准库/DLL 清单、`._pth`/路径/隔离配置、VC++/UCRT 运行库依赖、嵌入版与完整安装/裁剪独立分发形态的选择依据、离线重建与安全更新策略；未验证嵌入式包裁剪是否覆盖全部导入闭包。
- **依赖属性**：随产品分发的解释器是**运行依赖**；构建机 Python/pip 与测试解释器是**构建/测试依赖**，须分开记录。
- **验收/拒收**：须有固定来源、补丁版、哈希、签名验证、许可文本、完整清单及洁净离线 Windows 11 x64（无系统 Python/WSL）启动和导入闭包证据。依赖预装 Python/商店别名、PATH/site-packages、未固定版本或来源不明者拒收；只有 Linux Python 3.13 证据不足以通过。

### 3.2 PySide6、Shiboken6、Qt 6 模块与插件

- **已知线索**：Linux 锁为 `pyside6-essentials==6.12.1`、`shiboken6==6.12.1`（`.github/requirements-test.txt:4-7`）；Linux CI 导入 `PySide6.QtWidgets` 并用 offscreen（`ci.yml:45-49`、`DEVELOPMENT.md:70`）；Linux AppImage 含 PySide6/Qt 6（`DEVELOPMENT.md:96`）。Windows 制品无版本、哈希、来源或清单证据。
- **证据缺口【待核】**：Windows 发行包组合（完整元包/Essentials/Addons/裁剪）、wheel 文件名与 ABI 标签、SHA-256、签名/来源证明、Shiboken6 与 PySide6/Qt6 版本配套、许可证及第三方声明；实际导入的 Qt 模块、Qt6 DLL、插件、资源与翻译文件清单；插件类别至少核对 `platforms`（Windows/qwindows，非 offscreen）、`platformthemes`/样式、`platforminputcontexts`（输入法）、Windows UI Automation/无障碍桥（Narrator）、字体数据库与高 DPI/高对比、`imageformats`/`iconengines`（按应用图标资源实际需要），以及是否误带入 TLS/网络、WebView/WebEngine、打印、SQL、多媒体、QML/OpenGL 等模块；`Qt.conf`/插件加载路径、release/debug/架构/CRT 匹配、是否回退系统 Qt。
- **字体线索**：Linux AppImage/Flatpak 随附三款 SIL OFL 字体（`USER-GUIDE.md:246-252`、`DEVELOPMENT.md:96`）；Windows 是否随包字体未定，计划仅要求先以系统中文/西文字体验证（`Plan:94`）。若随包，须记录字体文件、版本、来源、哈希、OFL 文本与安装方式；若使用系统字体，须由制品清单与发行说明证明。
- **平台/ABI**：Windows 11 x64；Qt6 DLL/插件须同 Qt 版本、构建配置、x64 架构、MSVC 运行库与插件 ABI/IID 配套；PySide6/Shiboken6 原生扩展须匹配 CPython 3.13 x64；不得混入 Linux `.so` 或系统 Qt/QPA 回退。
- **依赖属性**：实际使用的 PySide6、Shiboken6、Qt 模块/插件及随包字体为**运行依赖/资源**；打包工具为构建依赖。
- **验收/拒收**：须有批准来源、精确版本、Windows x64 哈希、签名/来源证明、许可/第三方声明、完整模块/DLL/插件/资源清单，并在洁净 Windows 11 x64 离线环境验证启动、平台插件、UIA/Narrator、键盘、IME、字体、高对比、DPI、中英双语与深浅外观，确认无网络/WebEngine/远程字体。缺少 qwindows/无障碍组件、版本或 ABI 错配、系统 Qt 回退、带入 Linux 插件或未审网络组件者拒收。Linux offscreen 通过不能替代 Windows 结果。

### 3.3 PyYAML

- **已知线索**：Linux 锁为 `pyyaml==6.0.4`（`.github/requirements-test.txt:8-9`）；Linux 依赖包名 `python313-PyYAML`（`DEVELOPMENT.md:8`、`pyproject.toml:10`）。无 Windows 证据。
- **证据缺口【待核】**：Windows wheel 文件名、版本、ABI/平台标签、哈希、签名/来源、许可证/版权及传递声明；是否含本地编译扩展/LibYAML 绑定及 DLL/CRT 依赖，或为纯 Python；包内容与运行期依赖闭包。
- **平台/ABI**：若含原生扩展须匹配 CPython 3.13 x64/Windows x64/MSVC CRT；纯 Python 仍须核对包内容与哈希。须在 Windows 验证 frontmatter 无损语义、字符串保留、禁用任意 YAML 构造、深度/别名/时间/体积限制（`Plan:79`、`USER-GUIDE.md:179,216-218`）。
- **依赖属性**：**运行依赖**。
- **验收/拒收**：来源、Windows 哈希/签名/许可/文件清单齐全并通过相关无损与安全加载测试；仅 Linux SHA、仅包名、未验证原生扩展 ABI 或安全限制者拒收。

### 3.4 cryptography 与其原生依赖；cffi / pycparser 传递项

- **已知线索**：Linux 锁为 `cryptography==51.0.1`、`cffi==2.1.1`、`pycparser==3.12`（`.github/requirements-test.txt:10-15`）；Linux 包名 `python313-cryptography`（`DEVELOPMENT.md:8`）；契约要求 Argon2id 262144 KiB、3 轮、4 路、32 字节输出，16 字节随机盐，AES-256-GCM、12 字节 nonce、16 字节标签，低内存/缺算法/认证失败即停止（`Plan:75-77`、`SECURITY-MODEL.md:79,86`）；`encrypted.py:30-41,44-46` 实证调用 `AESGCM` 与固定 KDF 参数；Linux 说明称 Argon2id 需 OpenSSL 3.2+（`DEVELOPMENT.md:71-75`）。
- **证据缺口【待核】**：Windows wheel 文件名/ABI 标签/版本、SHA-256、签名/来源、许可证与第三方声明、SBOM；实际加载的加密原生扩展与共享库清单；OpenSSL 精确版本、构建配置、链接方式（随 wheel/静态/系统回退）、providers 与 Argon2id 能力；是否存在 Rust 编译产物及其版本/许可（不猜具体名称）；`cffi`/`pycparser` 与 cryptography 的实际依赖边及运行/构建/测试角色；MSVC CRT/UCRT 依赖；Windows 下全强度 Argon2id、AES-GCM 拒绝/篡改/错口令/低内存/缺算法行为及与 W0/ Linux 固定向量兼容性。
- **平台/ABI**：Windows 11 x64 / CPython 3.13 x64；原生扩展、OpenSSL、Rust 产物和 CRT 须同架构同 ABI，可离线加载，不依赖系统 OpenSSL；Argon2id 须经实际 Windows 制品运行验证，不能由 import 成功或 Linux 测试推定。
- **依赖属性**：`cryptography` 及实际加载原生库为**运行依赖**；`cffi`/`pycparser` **待归类**（依赖边须由 Windows wheel 元数据/RECORD/SBOM 确认，不得静默删除或默认纳入）；`pytest`、`iniconfig`、`packaging`、`pluggy`、`pygments` 按测试上下文为**仅测试依赖**，不得默认进入运行包。
- **验收/拒收**：来源、Windows x64 哈希/签名/许可、原生库清单与 SBOM 齐全，洁净离线 Windows 11 x64 实际通过全强度 Argon2id 派生、AES-256-GCM 认证/拒绝、错口令/篡改/低内存/缺算法失败及固定向量、互测。仅 Linux 哈希、仅 import、未证实 OpenSSL/原生依赖或许可、系统库回退、依赖边不明者拒收。另 `encrypted.py` 的 `fcntl`/POSIX 权限问题与密码库独立，但直接阻断 Windows 复用（`Plan:27`）。

### 3.5 打包器、启动器、安装格式、工具链与资源

- **已知线索【规划】**：起始稿把“PyYAML、打包器与工具链”列为待核；`Plan:98,100-101` 要求 WB01 固定工具链/来源/哈希/离线缓存，WR01 比较每用户签名 MSIX 与签名安装程序（**优先验证 MSIX，尚未选定**），WR02 在受控环境签名并验证离线安装/升级/卸载。Linux AppImage/Flatpak 仅先例。PyInstaller、Nuitka、NSIS 等未在授权文件出现，仅属待选核查项，不得假定已选。
- **证据缺口【待核】**：选定打包器/启动器/安装格式、版本/来源/哈希/签名/许可与是否复制引导代码；Windows 构建机系统补丁/架构/隔离方式；构建解释器、pip/构建后端、编译器/链接器/SDK/CRT、安装/MSIX 工具、签名/时间戳工具（记录版本与用途，密钥仅维护者在 WR02 掌握）、SBOM/来源证明工具；启动器如何固定解释器/Qt 插件/DLL 搜索路径、阻止系统 Python/Qt 回退与运行时联网；测试依赖排除证明；MSIX 包身份/能力/每用户安装/缓存隔离或安装程序升级中断恢复与卸载保留库；最终启动器/运行库（如 MSVC/UCRT）的许可与文件哈希。
- **平台/ABI**：构建与目标均为 Windows 11 x64 原生；内含二进制须匹配 CPython 3.13 x64、Qt6 插件 ABI、MSVC CRT。不得复用 Linux wheel/`.so`/启动脚本、WSL 工具链或 Ubuntu 镜像。
- **依赖属性**：打包/构建/安装/签名/SBOM 工具为**构建/发布依赖**（工具代码若被复制进制品则另按随制品组件审查）；最终启动器与随附运行库是交付制品；pytest 等测试依赖不得入包。
- **验收/拒收**：唯一构建/发布路径及工具链固定可追溯；两张洁净 Windows 构建机复现并比对未签内容；提供 SBOM/许可/对应源码/哈希/来源证明/签名链；普通用户在无 Python、无 WSL 的断网 Windows 11 x64 完成洁净安装/启动/升级中断恢复/卸载保留库。未固定工具链、依赖 Linux 绿灯、运行时联网、需用户装 Python/WSL、测试依赖入包、缺 SBOM/许可/签名或启动器回退系统组件者拒收。

### 3.6 C#/.NET + WPF 纸面对照（不并行实现）

- **定位【规划】**：仅作规划对照，不启动实现、不安装/下载；只有 WJ01 证明优先路线存在无法解决的安全门且用户提交新版决策记录后，才可重新评估（起始稿第 7、15 行；`Plan:24,29`）。若转向，须重验 Argon2id 供应链、Unicode、YAML 行保真、归档与两套实现漂移。
- **证据要求【待核】**：拟定 .NET SDK/运行时精确版本、自包含或框架依赖部署模式、WPF/WindowsDesktop 程序集、Windows SDK/MSIX 工具、VC 运行库（如适用）及全部 NuGet 传递依赖（Argon2id、YAML、归档、原生加密/压缩库）的官方许可文本、再分发条款、版权/third-party NOTICE 与哈希；确认随包复制的运行时文件、原生库静态/动态链接与替换要求；明确安装/“关于”/发行说明中的离线许可归属与 SBOM 字段。`.NET`/WPF 的 MIT 等名称只是待核线索，不是已核实条款。
- **验收/拒收**：纸面对照至少绑定 .NET 主/补丁版本、Windows SDK/WPF 版本、NuGet 精确版本与部署模式，列明微软运行时/Windows SDK 再分发条款、传递依赖许可和证据缺口；不得以“微软组件免通知”或“系统自带”省略随包文件义务。若未经用户批准直接转向或并行实现，或未核许可/再分发条款即放行，拒收。

### 3.7 传递闭包待确认类别（不编造包名/版本）

除授权文件已有清单外，以下类别均须由最终 Windows 制品清单/SBOM、wheel METADATA/RECORD、PE 导入表和实际加载日志确认：CPython 随附 DLL/标准库扩展/VC 运行库与安装残留；PySide6/Shiboken/Qt 全部 DLL/插件/辅助程序/资源/第三方组件/字体的实际组合；Qt 插件类别是否完整且无未审网络/WebView/远程字体组件；cryptography 的 OpenSSL/原生/Rust 组件与 `cffi` 依赖边；PyYAML 是否含本地扩展/底层库；测试依赖是否被排除；构建/发布工具链与离线缓存闭包；Windows 字体策略与所有许可/NOTICE/对应源码方案；任何新出现依赖均须重新过来源与许可审查。

## 4　许可与再分发证据要求（非合规结论）

**本稿不作出任何合规放行结论**：不判定 AGPL 义务已满足、任一第三方许可与 AGPL 兼容、LGPL/GPL/commercial 路径可行、动态/静态链接满足替换/重链接要求，或 CPython、Qt/PySide6、cryptography、PyYAML、打包器、.NET/WPF 任一组件的再分发已合规；以上须取得精确制品与官方文本后交合格独立审查/法务按触发项判断。

- **项目自身许可【实证】**：`pyproject.toml:7-8` 声明 `AGPL-3.0-or-later`，`LICENSE:1-661` 为 AGPLv3 全文。须核对适当法律声明（`LICENSE:91-98`）、对应源码/系统库定义（`LICENSE:111-133`）、逐字/修改版源码与通知（`:183-221`）、非源码分发及源码/书面要约方式（`:233-283`）、远程交互条款（`:540-551`）等在 Windows 最终制品中的落实方式；不能仅凭 LICENSE 文件存在判合规。
- **每组件证据清单**：精确版本、来源/获取链、哈希/签名、Windows 平台/ABI 绑定、许可证全文与版权/NOTICE/第三方归属、是否修改及补丁、静态/动态链接与替换/重链接证据、源码/书面要约方案、随制品离线可查阅位置（安装目录、关于/法律声明或发行说明）、SBOM/组件-文件映射、独立审查记录。
- **组件要求要点**：
  - **CPython 3.13**：实际补丁版/发行形态的许可、版权、随附第三方组件（如加密/压缩/数据库/原生库/VC 运行库以实际清单为准）、修改或裁剪记录、源码/要约义务与可替换性；PSF License 等仅待官方文本核对。
  - **PySide6/Shiboken6/Qt6/插件/字体**：确定实际许可路径（LGPL/GPL/commercial 等仅为待核线索，商业路径须有可审查授权证据），逐项取得 Qt 模块、插件、第三方组件和字体（如随包）的许可/版权/第三方声明；以 DLL/PE 导入表、构建配置、插件目录证明动态/静态链接及替换/重链接能力，记录单文件自解压或打包器是否影响替换；随制品提供完整归属与可离线查阅的许可；字体须核对 OFL、版权、保留名称/子集化义务（如适用）。
  - **cryptography/OpenSSL/Rust 等**：取得 cryptography、OpenSSL、Rust crate/原生产物及随附库的许可/版权/NOTICE（按精确文本要求）与链接方式证据；记录是否自建或修改，保留源码/构建参数/依赖锁（如适用）；确认 Argon2id 后端及加密算法行为；不得凭历史印象假定静态/动态或遗漏 Rust/原生声明。
  - **PyYAML**：取得许可/版权/NOTICE；若含 libyaml 或原生扩展，另取精确组件许可、声明及链接方式；区分是否纯 Python、是否修改与是否随包原生 DLL。
  - **打包器/安装器/工具链/微软运行库**：区分仅构建工具许可与随制品复制的引导器/运行时/第三方代码许可（不得凭工具名推定例外条款），列出工具链版本/来源/哈希/许可、微软 SDK/UCRT/VC 再分发条款、测试依赖排除证明与离线安装/卸载数据生命周期证据。
  - **.NET/WPF 纸面对照**：微软官方对应版本许可与再分发条款、Windows SDK/运行时/WPF/NuGet 传递依赖/原生库的版权/NOTICE 与 SBOM 输入；不预判兼容或放行。
- **法务/专家审查触发项**：许可文本缺失或版本不符、许可路径不明、静态链接/修改/替换能力不明、第三方归属或 NOTICE 遗漏、字体/商标/商业授权/出口管制问题、AGPL 与组合组件兼容性、源码/书面要约方案不足、从非官方来源取得或自建组件、升级/增删插件/改变打包后沿用旧证据。
- **拒收证据示例**：只有网址、包名或 SPDX 标签；照搬 Linux `BUNDLE.json`/`licenses/`/CI 哈希/绿灯当 Windows 许可证据；漏 Qt 插件/第三方声明/字体/OpenSSL/Rust/libyaml/打包器引导/微软运行库；未区分运行/构建/测试依赖或测试包混入运行包；无链接替换证据或商业授权证据即宣称可分发；在未取官方文本与独审前声称“兼容/已合规”或由作者自批。

## 5　构建来源、工具链、SBOM 与离线洁净重建

必须区分以下五层，禁止跨层代替：

1. **Linux 对照与 Linux 哈希层**：`.github/requirements-test.txt` 只是 Ubuntu/AppImage CI 的版本+哈希线索，缺少 wheel 文件名/平台/ABI 标签；`ci.yml` 为在线 apt/pip、无 Windows 作业；`DEVELOPMENT.md:82-122` 的固定镜像/缓存/`BUNDLE.json`/`licenses/`/GitHub 证明均为 Linux 先例。验收仅可用于 Linux 行为与设计对照，引用 CI 须绑定具体提交 SHA、命令、退出码与 skipped；拒收将其作为 Windows 哈希、SBOM 或构建证明，或把 `dependencies=[]` 解释为无依赖。
2. **Windows 原生制品层**：覆盖 CPython、Windows wheels、Qt DLL/插件/资源/字体（如随包）、应用打包输出、最终安装器/MSIX 及其内层载荷。每项记录组件名/版本、官方来源与获取方式、平台/ABI（Windows x64、cp313-win_amd64、PE x64、Qt 插件 ABI）、精确文件名、SHA-256、签名/签名者验证（WR02 归口）、许可/NOTICE、最终包内路径；安装器与内层载荷分别哈希并一一对应，最终递归文件清单与实际制品一致。拒收缺哈希、哈希无版本/平台、仅文件名/大小、来源不明/重打包缓存、Linux 制品替代、漏原生 DLL/插件/资源、签名后未重验摘要。
3. **构建工具链层**：固定隔离 Windows 构建机的系统版本/补丁/架构/隔离方式，以及构建解释器、pip/构建后端、packaging 工具、打包器、编译器/链接器/SDK/CRT、原生构建工具、安装/MSIX 工具、签名/时间戳工具（密钥由维护者控制，不得进 Agent/日志）、SBOM/来源证明工具。每项记录精确版本、平台、来源、SHA-256、许可、调用方式、命令/退出码/环境变量与离线缓存逐文件哈希。现有 Windows 命令尚未建立，须由 WB01 实测登记，不得编造成功；Ubuntu/setup-python、openSUSE 包或 WSL 工具链不是 Windows 证据。拒收“最新版”、隐藏环境依赖、隐式在线安装、工具链漂移未重验。
4. **SBOM 与组件清单层**：覆盖最终分发内容与实际运行的传递闭包（Forest 提交、CPython/标准库、PySide6/Shiboken/Qt 模块与插件/资源、cryptography 与原生依赖、PyYAML、随附 CRT/DLL、字体/数据如有、构建/测试依赖单列），每组件含版本、来源、平台/ABI、SHA-256、许可、依赖关系、最终包内路径/文件映射。SBOM 格式（如 SPDX/CycloneDX）由后续决定，但须由对应构建生成、与实际未签载荷/安装器逐项一致并经独立复核。拒收只列顶层包、漏传递/原生库/Qt 插件、版本哈希与制品不一致、照抄 Linux `BUNDLE.json`、用空 `dependencies` 代替清单。
5. **离线洁净重建层**：WB01 在隔离 Windows 构建机定义可复跑入口，封存已验证的源代码/wheel/本地源/离线缓存及全部输入哈希，构建期间无网络取包，干净状态两次独立未签构建并比对全部未签内容（逐字节一致或事先定义、可解释并获批的规范化差异）；缺哈希或不匹配必须失败（`CSV:9`）。WR01 在 P4 执行洁净双构建对比、SBOM/许可/来源证明，比较 MSIX 与签名安装程序；WR02 在受控签名环境签名并重新核验最终摘要、离线安装、升级、恢复与卸载。拒不支持离线重建、构建/安装联网、缓存来源不明/可重打包、只做一次或复用旧输出、只比文件名/大小、哈希不符仍继续、以 Linux/WSL 替代、签名后摘要变化不重验。

## 6　正反例、验收与拒收判据

### 6.1 WP04.1 文档卡自身

- **正例**：本稿覆盖两栈来源与许可线索、平台/ABI、工具链、SBOM、离线洁净重建、传递依赖缺口、未测项、风险与下游；明确未核来源阻塞、未批准依赖不得接入、禁止安装；保留 WPF 纸面对照；给出正反例与验收/拒收判据；不宣称验收/合规/构建成功。
- **反例（退回）**：将调查网址当已核证据；照搬 Linux 哈希/CI/许可先例充当 Windows 证据；遗漏 WPF 纸面对照或意图并行实现；未列出许可与再分发证据要求；将未知标为通过或代签审查；安装、下载、构建、改写登记表或越出唯一文件路径。

### 6.2 运行时来源与 ABI

- **正例（后续候选形态，非当前实证）**：每个 Windows 组件有批准来源、精确版本、`cp313-win_amd64`/PE x64/Qt 插件 ABI 记录、SHA-256、签名验证、文件清单与许可；Win11 x64 断网、无 Python、无 WSL 环境通过启动、导入闭包、Qt 平台/无障碍/IME/字体/DPI、全强度 Argon2id/AES-GCM 与互测；`encrypted.py` 的 `fcntl`/ACL 问题由受审 Windows 适配而不是模拟 POSIX 解决。
- **反例（拒收）**：仅 Linux SHA/仅 `pip install`/仅 `import` 成功；仅模块名或假定 Windows 有同版本轮子；缺哈希或哈希无版本/平台；来源未明/重打包缓存；只凭文件名/大小；WSL/WSLg 或 Linux offscreen 替代原生 Windows；跳过锁/模拟 POSIX 权限/直接打包 Linux 入口；假定已选 MSIX/PyInstaller/Nuitka/NSIS 或假定 Qt 模块子集；测试依赖入运行包；运行后联网或回退系统 Python/Qt。

### 6.3 许可与再分发（仍不作合规结论）

- **正例**：每组件许可全文、版权/NOTICE/第三方归属与最终 Windows 制品版本/哈希一致；动态/静态链接与替换/重链接证据由 PE/插件/构建配置实证；源码/书面要约方案、离线可查法律声明、SBOM 映射与独审记录齐全；测试/构建/运行依赖分层；变更后重新审查。
- **反例（拒收）**：仅有网址/包名/SPDX 标签；用 Linux 清单代替 Windows；漏 Qt 插件/第三方声明/字体/OpenSSL/Rust/libyaml/打包器运行代码/微软运行库；未核 LGPL/GPL/commercial 路径或商业授权证据不足即宣称可分发；删除归属/NOTICE；漏源码/要约义务；将测试包混入运行包；在无精确官方文本与独立审查前给出“兼容/合规”结论；由作者或模型自签审查。

### 6.4 构建来源与洁净重建

- **正例**：全部输入与工具链固定并留有哈希/来源/许可；隔离 Windows 主机断网构建成功；两次洁净未签输出一致或仅获批规范化差异；SBOM/许可/文件清单与最终载荷逐项一致；离线安装/升级/卸载保留用户数据；后续 WR02 签名并绑定重测摘要。
- **反例（拒收）**：仅 Linux CI 绿灯或历史 tests 219/222 当 Windows 证据；缺哈希；哈希无版本/平台；来源不明/缓存未封存可重打包；构建或安装时联网取包；依赖解析漂移；工具链写“最新版”或两次漂移；只做一次构建/复用旧输出；只比文件名/大小；哈希不符继续；SBOM 不全或版本/哈希与制品不一致；借用另一摘要的构建证明/签名；重包或换发布者后不重新验收；Agent 接触签名密钥或伪造尚未建立的 Windows 命令/退出码。

## 7　未测项、风险与待监制裁决

### 未测项（当前全部为未验证/未取得）

- 未联网核验任何官方页面、许可证文本（除项目自身 `LICENSE`）、wheel 内容、哈希、签名或上游声明；未取得任何 Windows 制品/安装器/SBOM。
- 未执行 Windows 构建、双洁净构建、离线安装/升级/卸载、签名验证、SBOM 生成或 ABI/PE 检查；未验证 Windows 11 x64 无 Python/无 WSL 运行。
- 未运行 Windows 或 Linux 测试：未验证 cryptography Argon2id/AES-GCM 正式参数与失败行为/固定向量/互测，未验证 Qt 平台/无障碍/IME/字体/DPI/高对比/锁后节点，未验证 YAML 无损与安全限制，未验证离线流量。
- 未读取 `packaging/sources.txt`/构建脚本/发布工作流、`vaultcrypt.py` 与其他源码/测试；未逐条核查历史 CI 日志；未做 Git 提交关系或基点验证。
- 未完成许可法律审查、威胁模型复核、独立安全审查或任何设备验收；WJ01/WQ06/WR03 等下游证据均未产生。

### 主要风险

- 授权基点 `0f5b35e1...` 与 `W0-delta.md` 记录的实施点 `70d81d2d...` 不一致，且 WP01/G0 状态边界需核清；混用会造成证据绑定错误。
- 依赖政策冲突：仓库 Linux 约定运行依赖来自 openSUSE 包且无需 pip（`DEVELOPMENT.md:191`、`pyproject.toml:9-11`），Windows 独立分发需内置二进制并建立新的批准/锁定流程；`dependencies=[]` 不能静默解释为无依赖。
- 直接复用 Linux 代码受阻：`encrypted.py` 的 `fcntl`、POSIX 权限位及 `vaultcrypt.py` 系统 I/O/锁/ACL 语义与 Windows 不同，可能还有其他未检索平台耦合。
- 密码与供应链：Windows cryptography/OpenSSL/Rust 原生闭包未钉住，Argon2id 未实测即阻断解锁/加密库；Qt/AGPL/第三方/字体/微软运行库许可未审查，可能触发法务。
- Qt 运行时与隐私：插件缺失/ABI 错配导致启动失败；误带 WebEngine/网络/TLS/远程字体或系统回退触及纯离线边界；Linux offscreen 不能证明 Narrator/IME/字体/高 DPI。
- 打包与签名：打包器未选、工具链未固定、缓存可被重打包、单文件自解压可能削弱可替换性；签名密钥不能由 Agent 接触，任何重包须重新验收。

### 待监制/用户裁决或指定的后续举证

1. **基点绑定与前置**：确认 WP04.1 使用 `0f5b35e1...` 还是 `W0-delta.md` 的 `70d81d2d...`，核清与 W0 的提交关系及 WP01 状态；本卡不自行改登记表或历史记录。
2. **依赖引入与分类口径**：明确是否/何时批准 Windows 独立分发引入 CPython/PySide6/Shiboken6/Qt6/PyYAML/cryptography 及原生库，如何处理 openSUSE-only 约定；裁定 `cffi`/`pycparser` 依赖分类、Windows 版本/哈希审批流程，禁止沿用 Linux 哈希。
3. **解释器与打包路线**：取得制品证据后裁定 Python 嵌入式包/完整安装裁剪或其他独立分发形态；由 WB01/WR01 比较 MSIX 与签名安装程序后选型，不预设 PyInstaller/Nuitka/NSIS/MSIX。
4. **Qt 最小集与字体**：冻结所需 Qt 模块/插件白名单及排除网络/WebEngine/远程字体；决定系统字体或随包字体（随包须补来源/哈希/OFL 证据）。
5. **Windows 适配边界**：`encrypted.py`/`vaultcrypt.py` 的 `fcntl`、锁、ACL、共享核心抽取、新增依赖或接口/翻译变更按 `Plan:27` 提交用户裁决，不在本卡修改公共模块。
6. **审查与路线决策**：确认安全、密码、存储、平台、许可与发布的合格独立复核人员；若 WJ01 无法通过安全/视觉门，按既定决定停止受影响路线并提交新版决策记录，不自行转向 .NET/WPF。

## 8　下游继承与交付状态

- **WB01**：建立隔离 Windows 构建入口与依赖锁，固定工具链/来源/哈希/离线缓存；哈希不匹配必须失败；实测登记 Windows 命令/退出码，不编造成功、不依赖 Linux 绿灯、不改根 CI；输出可比较的候选包与导入闭包/插件/路径白名单证据。
- **WJ01/WS04/WQ04**：据实际最终依赖与 Qt 模块/插件清单核验无网络、无远程字体/WebView/遥测、安全门与真机行为；WSL/Linux 结果不替代；栈变更走新决策记录。
- **WR01**：双洁净构建对比未签内容；完整组件清单/SBOM/许可/对应源码/哈希/来源证明；组件与安装器/载荷逐项一致；来源不明退回；比较 MSIX 与签名安装程序；不自行打标签/改工作流。
- **WR02/WR03**：受控签名、Agent 不接触密钥；核验签名链/发布者/时间戳/版本/SHA-256 与断网安装升级恢复卸载；最终签名摘要绑定全部复测，重包重验；WR03 仅用户书面授权后发布，许可/归属/来源异常即停发。
- **其他下游与变更**：任何新增模型/音频/可选依赖重新取得来源与许可证据；共享依赖、打包或发布链变化暂停受影响下游、撤回旧证据并重验（`Handoff:27`）。本稿仅为 WP04.1 待独审工作稿，不表示依赖获批、WP04 验收或 G0 通过；交付后停止写入，等待独立复核。
