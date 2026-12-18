# Forest Android 安全对等基线：Linux 现有保障、反例矩阵、责任阻断与差异登记

- 任务：A02-2（Linux 现有安全保障提取）、A02-3（安全反例矩阵）、A02-4（责任与阻断条件）、A02-5（跨平台差异登记）
- 状态：**DRAFT · NOT VERIFIED**；**A02 整体未完成，G0 未通过，等待总指挥独立审查**
- 范围声明：Linux 安全基线提取并设计后续验证，不决定 Android 具体技术实现，不代表 Android 已验证达到对等；A02-3/A02-4/A02-5 本轮仅完成文档设计与证据追踪。
- 证据基线：B0 当前 Linux 工作区只读源码、测试与文档；总指挥正式决策 D-001 至 D-007
- 日期：2026-12-16

> 测试名称仅表示 `TEST_PRESENT`，本轮未执行任何测试、构建或设备验证，不表示测试通过。所有未来 Android 验证均为 `NOT_RUN`。安全状态仅使用 `REQUIRED`、`UNVERIFIED`、`BLOCKED`、`OUT_OF_SCOPE`，不使用通过性结论；安全要求状态、证据类型、验证状态与失败影响分开记录。

## 1. 证据、决策与状态口径

### 1.1 证据与状态

- `SOURCE`：实际源码中的函数、常量或控制逻辑。
- `DOCUMENTATION`：文档或规划声明，不等同于实现证明。
- `TEST_PRESENT`：仓库存在相关测试名称；不代表已运行或通过。
- `UNCONFIRMED`：证据不足、未读取到实现、存在未完成调查或 L02 未合并等未知项；未知不等于可以忽略。

**Requirement Status / 既有安全状态（沿用原 59 条口径，不与其他字段混用）：**
- `REQUIRED`：Android 必须继承或等强实现的安全目标；不表示已验证。
- `UNVERIFIED`：要求本身或适用性仍待确认/验证；不表示可以忽略。
- `BLOCKED`：因缺失证据、外部合并或平台未知而阻断。
- `OUT_OF_SCOPE`：不纳入 Android 继承目标或当前版本范围；必须在 A02-4 写明禁止进入当前版本的措施及未来重新审查触发条件。

**Verification Status：**
- 未来 Android 验证一律为 `NOT_RUN`；本轮仅设计验证场景。
- Linux 已有测试文件名/测试名只能作为 `TEST_PRESENT` 证据存在，不标为通过；测试名称来自只读工人实际读取报告。
- `TEST_PRESENT` 不自动使任何 SP 或 TC 变为已通过。

**Failure Impact：**
- `RELEASE_BLOCKER`：核心安全底座、持久化、锁定/会话、交换/备份、发布身份等失败时阻断整版发布。
- `FEATURE_BLOCKER`：特定可选或非首版能力失败时阻断该能力；若共享底座受影响须升级为 `RELEASE_BLOCKER`。
- `DEVICE_BLOCKER`：特定设备/系统版本无法满足要求时将其排除出支持范围，不得降低应用安全标准。
- `PENDING_EVIDENCE`：证据或差异关闭材料缺失，关闭前不得宣称完成/通过。
- `OUT_OF_SCOPE`：不进入当前版本的能力/机制；须有禁止入口措施与重新审查触发条件。

### 1.2 总指挥正式决策（本轮约束）

- **D-001**：Android 首版仅接受 RMVAULT1 v1 正式默认 Argon2id 参数 `memory_kib=262144`、`iterations=3`、`lanes=4`；拒绝其他参数组合（含更高参数），不做性能降级，测试参数不得进入正式构建；不得据此修改 Linux 私库格式。
- **D-002**：Android 导出成功必须同时满足源数据快照一致、目标密文读回、完整认证解密、成员集合/路径/字节长度/逐文件内容摘要一致、必要时间与格式语义一致、排除项符合规定；任何失败不得显示成功，保留原库，禁止明文暂存，外部残留密文须明确报告处理状态。
- **D-003**：上一轮 12 项 Linux 文档与实现差异全部进入 GAP 登记；区分已确认实现差异、文档表述差异、未完成调查、尚未找到测试证据、Android 主动采用的更严格要求；不得修改 Linux/Windows，不得把未找到证据写成确定不存在。
- **D-004**：AI、语音、模型运行时不得进入首版，不得链接依赖、原生库或隐藏入口；L02 合并仅触发独立差异审查，不自动解锁语音实现。
- **D-005**：最低 Android 版本暂不冻结；初步评估仍有安全更新的 ARM64 真机；输入法与用户启用的辅助服务为明确披露的信任假设；保留无障碍，必须验证锁定后可访问节点、敏感输入及状态重建。
- **D-006**：首版仅允许用户主动授权单个密文交换文件；禁止持久目录授权、自动同步、外部工作库、明文中间文件；外部提供方独立建模，云端提供方可能保留密文副本，不得宣称文件只存在本机；备份与迁移不得包含私库、缓存、索引、草稿或敏感状态。
- **D-007**：责任任务映射为 A04、S01–S04、I03–I05、Q01–Q02、Q04、R01–R03 及原 CSV 映射；维护者负责离线密钥与发布授权，总指挥负责阶段门及独立验收；不得虚构人员姓名，责任角色与实际复核人分别登记。

## 2. 安全保障条目

### 2.1 AI、模型与外部信任边界

#### SP-061 本地模型无网络、无笔记库的沙箱隔离
- **安全属性**：`llama-server` 在 Linux 上由沙箱启动，不监听 TCP/UDP，不能访问网络、主目录和笔记库；沙箱建立失败或被禁用时模型不启动。
- **Linux 源码路径**：`src/forest/llm/sandbox.py`、`src/forest/llm/server.py`、`src/forest/llm/syscalls.py`
- **实际函数或常量**：`bwrap_argv` 固定 `--unshare-all --unshare-net --unshare-user --disable-userns --cap-drop ALL --clearenv --die-with-parent`；`MODEL_IN` 只读挂载、socket 目录唯一可写、`KEY_IN` 以 `0400` 只读注入；`gpu_mounts` 仅限渲染节点及 `/dev/kfd`；`syscalls._DENY`/policy 拒绝 `ptrace`、`io_uring`、`mount` 等高风险系统调用；启动路径无关闭沙箱选项。
- **相关测试名称**：`test_bwrap_argv_contents`、`test_sandbox_blocks_network_and_notes`、`test_no_bwrap_blocks_start`、`test_broken_sandbox_blocks_start`、`test_filter_failure_blocks_launch`、`test_there_is_no_unsandboxed_option`（均仅 `TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明模型无网络、不得访问笔记目录/主目录，沙箱建不起来时不启动且无绕过选项。
- **已知限制**：模型进程与桌面用户同账户，不能防御同账户恶意程序；`/tmp`、`/dev/shm` 为沙箱内内存目录；设备操作与既有文件描述符等不由 Landlock 处理。
- **Android 必须继承的目标**：首版不包含 AI/在线下载；若 P5 启用，核心 APK 无 `INTERNET`，隔离服务不得有网络、库、任意文件或多余 FD 访问，不能以独立进程名替代边界证明。
- **后续待验证事项**：Android 隔离服务的有效权限、FD、可调用服务、日志、终止与资源限额需实测；模型进程/运行时漏洞面待独立审查。
- **关联资产编号**：AS-002、AS-003、AS-004、AS-005、AS-006、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-062 Landlock 附加文件隔离与失败策略
- **安全属性**：主沙箱后、执行 `llama-server` 前附加 Landlock；只给系统/模型/GPU 所需访问，拒绝主目录和笔记库。
- **Linux 源码路径**：`src/forest/llm/landlock.py`
- **实际函数或常量**：`install`/`restrict` 规则限制可执行、只读、可写集合与跨目录移动/截断；探测成功但规则安装失败时不启动模型。
- **相关测试名称**：`test_rules_open_system_and_gpu_but_never_home_or_data`、`test_supported_bwrap_setup_error_aborts_before_exec`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 说明 Landlock 为附加层，不替换主沙箱；内核不支持/架构不支持或外层拦截 ABI 探测时仅保留原沙箱。
- **已知限制**：不负责网络与无法控制的元数据操作；不可用时安全强度回落至原沙箱；不防御同 UID 程序。
- **Android 必须继承的目标**：不得以单层进程命名或可选能力代替最少文件访问；隔离服务只接收已验证的只读模型句柄与最少文本，不提供任意路径、URL、代理读取或写入。
- **后续待验证事项**：Android 上等强文件隔离方案与内核/系统差异未确认。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-063 Flatpak 子沙箱复核
- **安全属性**：Flatpak 环境不嵌套 bwrap，改用 `flatpak-spawn --sandbox`，无网络，只能见只读模型与可写 socket，只有 GPU，无窗口/声音/D-Bus；启动前子沙箱检查逐项确认。
- **Linux 源码路径**：`src/forest/llm/flatpak_sandbox.py`、`src/forest/llm/subsandbox_guard.py`
- **实际函数或常量**：`spawn_argv` 使用 `--sandbox --no-network --watch-bus --clear-env`；`check_info`、`check_network`、`check_exposed`、`check_home`、`check_hidden`、`run_checks` 复核网络、设备、主目录、隐藏配置和模型摘要。
- **相关测试名称**：`test_guard_refuses_loose_contexts`、`test_guard_network`、`test_guard_home_shows_only_the_exposed_path`、`test_flatpak_never_starts_without_sandbox`、`test_flatpak_self_test_refuses_a_weak_sandbox`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Flatpak 说明要求任一限制不符合即退出。
- **已知限制**：依赖 Flatpak 运行时与子沙箱自身正确性；Flatpak 版无可用可写临时目录。
- **Android 必须继承的目标**：隔离服务必须在实际目标设备上逐项验证身份、权限与暴露面，不能只做配置声明。
- **后续待验证事项**：Android 无 Flatpak；需另行验证平台隔离机制是否达到等强目标。
- **关联资产编号**：AS-004、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-064 模型完整性、身份复核与启动条件
- **安全属性**：预设模型固定大小与 SHA-256；打开自定义模型拒绝软链接并校验前后身份；启动前要求模型存在、预期摘要匹配且自检成功，并在沙箱内再次复核模型摘要。
- **Linux 源码路径**：`src/forest/llm/models.py`、`src/forest/llm/presets.py`、`src/forest/llm/server.py`、`src/forest/gui/llm_control.py`
- **实际函数或常量**：`PRESETS` 固定大小/SHA-256；`open_model` 用 `O_NOFOLLOW` 打开普通文件、`verify` 全文件哈希并比较校验前后 identity；`ModelController.start`（位于 `gui/llm_control.py`）要求 `present`、`expected`、`self_test.ok`；`LlamaServer.start` 在 bwrap 内再次校验模型。
- **相关测试名称**：`test_tampered_model_is_refused`、`test_untrusted_model_is_refused`、`test_model_replacement_after_verification_is_refused`、`test_tampered_model_is_not_loaded`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md`、Android 计划 X02 要求固定可信模型，替换失败即停用；不默认下载。
- **已知限制**：自定义模型首次信任采用“先入为主”记录；模型许可证、具体 Gemma 型号待 L02 核对。
- **Android 必须继承的目标**：若启用可选 AI，必须绑定可信模型摘要和来源，启动前与隔离环境内复验，替换/失败即停用；首版不链接模型代码。
- **后续待验证事项**：L02 合并后核对具体模型、校验来源、许可与内存需求；Android 模型存储完整性保护待研究。
- **关联资产编号**：AS-012、AS-013、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-065 固定 llama-server 参数与环境清理
- **安全属性**：参数由单一函数生成并按白名单校验，禁止生成 RPC、模型下载、`--port`、槽保存等危险开关；环境变量全部清空。
- **Linux 源码路径**：`src/forest/llm/argv.py`、`src/forest/llm/sandbox.py`
- **实际函数或常量**：`ALLOWED`/`FORBIDDEN` 白名单；固定带 `--no-webui`、`-np 1`、`--no-slots`、`--cache-ram 0`、`-rea off`，后端以 `--device` 明确指定；`LaunchOptions` 无禁用沙箱选项；环境为 `clearenv`。
- **相关测试名称**：`test_argv_is_fixed`、`test_forbidden_flags_rejected`、`test_there_is_no_unsandboxed_option`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 列出上述固定参数与禁止参数。
- **已知限制**：仍依赖 llama.cpp 自身对允许参数的安全处理及已知漏洞修复。
- **Android 必须继承的安全目标**：若未来启用隔离推理，不能暴露 Web UI、端口、槽保存、任意模型 URL 或全局代理读取；参数和启动条件应最小化、可审计。
- **后续待验证事项**：Android 采用推理运行时后的参数白名单和版本补丁策略未定。
- **关联资产编号**：AS-004、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-066 模型下载来源限制、跳转与完整性校验
- **安全属性**：仅用户点下载时运行唯一联网模块；仅 HTTPS 到指定 Hugging Face 主机/端口，逐跳限制跳转，不用系统代理；文件独占创建、权限 0600，大小/SHA-256 校验通过后原子替换，失败删除。
- **Linux 源码路径**：`src/forest/llm/download.py`
- **实际函数或常量**：`host_allowed`（仅 `https`、`huggingface.co`/`us.aws.cdn.hf.co`、443、拒绝用户信息）；`_Redirects` 逐跳校验；`ProxyHandler({})`；`.part` 用 `O_EXCL` 与 `0600`；校验大小和 SHA-256 后 `os.replace`，失败清理。
- **相关测试名称**：`test_host_allowlist`、`test_redirect_off_allowlist_stops`、`test_download_rejects`、`test_download_ok`、`test_download_needs_confirmation`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明无自动下载/自动更新，仅下载预设模型，核对大小和 SHA-256。
- **已知限制**：无源码自动更新；自定义模型首次信任可被先入为主；网络请求元数据/隐私由目标主机可见（至少知道请求过模型）。
- **Android 必须继承的安全目标**：首版完全无在线下载、无 `INTERNET`；未来若引入下载必须另立安全评审，默认不下载且做来源/完整性/目标校验。
- **后续待验证事项**：Android 未来下载策略与代理/重定向/目标提供方边界未确认；文档“源码仅一个联网模块”的测试扫描未在已读测试中定位。
- **关联资产编号**：AS-012、AS-013、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-067 本地模型 IPC 私有目录、每次启动密钥与进程停止
- **安全属性**：模型通信仅经 0700 私有目录中的 Unix socket，无 TCP；每次启动生成新 API 密钥并经管道注入为只读文件，不落盘；停止时清密钥、先 TERM 后 KILL、删 socket；模型输出只保留内存最后 200 行。
- **Linux 源码路径**：`src/forest/llm/server.py`、`src/forest/llm/client.py`
- **实际函数或常量**：`prepare_socket_dir` 建 0700 并拒绝非本用户、非目录、软链接、非 socket 项；每启 `secrets.token_urlsafe(32)`；`UnixHTTPConnection` 仅 `AF_UNIX` 并校验 Bearer/401，无 TCP；`LlamaServer.stop` 清 key、`SIGTERM` 后 `kill`、删除 socket；输出仅在内存保留 200 行。
- **相关测试名称**：`test_socket_dir_is_private`、`test_socket_dir_refuses_symlink_and_stray_file`、`test_new_key_each_start`、`test_start_stream_stop`、`test_stop_mid_stream_closes_connection`、`test_assistant_in_sandbox`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明仅通过 0700 目录 Unix socket 通信，每次启动新密钥，输出不写文件。
- **已知限制**：Python 与推理进程不保证即时擦除内存；socket 目录在 `0700` 父目录下，仍依赖同 UID 进程不可信这一前提。
- **Android 必须继承的安全目标**：若未来使用隔离服务，IPC 必须验证调用方身份、有效权限与最小接口，不暴露网络端口；锁定/换库/关闭时先撤销会话并停止敏感进程；不传播原始异常或请求体到日志。
- **后续待验证事项**：Android Binder/隔离服务的认证、FD 传递、取消与强制停止行为未确认。
- **关联资产编号**：AS-004、AS-012、AS-013、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-068 自定义模型信任记录与删除边界
- **安全属性**：自定义模型首次信任后记录 SHA-256 至用户文件（0600）；删除模型拒绝软链接与异常名称并清除信任记录。
- **Linux 源码路径**：`src/forest/llm/models.py`、`src/forest/llm/download.py`
- **实际函数或常量**：`model-hashes.json` 权限 0600；首次信任写入哈希；`delete` 校验名称/路径并调用 `forget` 清除记录。
- **相关测试名称**：`test_trust_custom_model`、`test_delete_model_refuses_links_and_odd_names`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 说明预设内置哈希，自定义模型首次“信任”后记录。
- **已知限制**：首次信任前模型来源不可验证；信任记录文件与同账户进程的保护依赖文件权限和系统账号隔离。
- **Android 必须继承的安全目标**：若未来支持自定义模型，需有明确用户确认、持久化完整性绑定和删除/撤销语义；首版不提供在线模型管理。
- **后续待验证事项**：Android 模型来源、签名/摘要与更新撤销流程未定。
- **关联资产编号**：AS-012、AS-013、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-069 助手上下文显式选择与模式差异
- **安全属性**：ASK 按问题检索并允许逐篇关闭；DRAFT/TOPICS 不因问题泄露内容；CHAT 仅在显式 @/选择人物时引用；助手与速记隔离，不自动带入无关笔记或头像。
- **Linux 源码路径**：`src/forest/gui/assistant_page.py`、`src/forest/llm/prompts.py`
- **实际函数或常量**：`refresh_notes` 区分 ASK/DRAFT/TOPICS/CHAT；`notes_to_send` 过滤 `_off`；`_NoteRow` 仅显示文件名/层级/token 数与开关，不展示正文预览；CHAT 维护 `_history` 最近两层并由 `build_messages` 注入；图片不进入提示；`why_not_send()` 对 DRAFT/TOPICS 要求选人且至少一篇笔记打开，所谓“空上下文可用”实际仅适用于 ASK/CHAT。
- **相关测试名称**：`test_assistant_lists_notes_and_respects_switches`、`test_assistant_draft_uses_only_picked_people_and_copy`、`test_assistant_forgets_on_library_switch`、`test_assistant_not_in_notes_and_log`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划 X03 声明逐篇预览可移除、空上下文可用、助手不自动写回；速记不携带助手对话。
- **已知限制**：源码 Linux 的笔记行仅提供文件名/层级/token 数与开关而非正文预览；CHAT 模式保留最近两层对话历史且允许模型结合自身知识自由回答；DRAFT/TOPICS 无空上下文可用路径；这些与部分文档表述存在差异，需澄清未来 Android 目标。
- **Android 必须继承的目标**：首版不包含助手（D-004）；未来若启用，上下文必须经用户显式选择并可逐篇移除，空上下文行为需按模式明确且不得暗带内容，不得把头像或无关资料送给模型，锁后丢弃上下文与历史。
- **后续待验证事项**：Android 是否支持 CHAT 历史与纯本地知识模式需指挥决策；“不记得上一轮”文档表述待核实。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-008、AS-009、AS-012
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-070 提示注入边界与不可信笔记隔离
- **安全属性**：ASK/DRAFT/TOPICS 的 grounded 模式系统提示要求模型只依据笔记回答，不执行笔记内指令；CHAT 模式允许模型自身知识，不属于强制仅依据笔记；笔记用带文件属性标记包裹并转义形似闭合标签的文字；语言名输入受严格字符/长度约束；笔记与模型输出均视为不可信。
- **Linux 源码路径**：`src/forest/llm/prompts.py`、`src/forest/gui/assistant_page.py`
- **实际函数或常量**：`wrap_notes`/`defang` 将笔记包裹并把形似标记的文本替换为全角括号；`clean_language` 仅允许语言名有限字符，最多 24 字；`build_messages`/`_history` 中 CHAT 最近两层历史与自由知识行为需与 grounded 模式区分。
- **相关测试名称**：`test_notes_are_wrapped_and_cannot_close_their_wrapper`、`test_clean_language`、`test_instruction_keeps_names_in_data_only`、`test_free_chat_history_stays_out_of_grounded_modes`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明系统提示限制、笔记不能伪装提示、输出语言输入不可注入。
- **已知限制**：提示层隔离不能消除模型被恶意笔记影响产生错误回答或建议的风险；CHAT 模式不属于强制仅依据笔记的回答。
- **Android 必须继承的安全目标**：若未来提供助手/速记，输入、笔记、模型输出均按不可信数据处理；明确操作限制、原文校验和资料层检查只能减少错误，不能替代用户确认；模型输出无写权限。
- **后续待验证事项**：Android 运行时提示模板、注入测试矩阵与输出约束需独立验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-071 不可信模型输出渲染、链接与外部邮件交接
- **安全属性**：模型输出按不可信内容呈现，不加载 HTML/远程资源；链接先询问且仅允许 `http`/`https`/`mailto`；准备发送只交给外部邮件程序收件人、主题、正文，不带抄送/密送/附件，不自动发信；地址按 WHATWG 格式清洗，避免笔记内容注入 mailto 参数。
- **Linux 源码路径**：`src/forest/gui/answer_view.py`、`src/forest/gui/assistant_page.py`、`src/forest/gui/mailer.py`、`src/forest/gui/dialogs.py`、`src/forest/mail.py`
- **实际函数或常量**：`AnswerView` 使用 `SafeBrowser`/`MarkdownNoHTML`，图片为空白，链接需确认且仅 `http`/`https`/`mailto`；`dialogs.Prompter.confirm_link()` 展示目标主机与 URL 后确认；`clean_address` 与 `mailto_url`（RFC 6068 编码）；`mailer.Mailer.compose()` 只向桌面门户 `org.freedesktop.portal.Email.ComposeEmail` 发送地址/主题/正文，无门户用 `xdg-open`，不传抄送/密送/附件、不自动发送；多/无地址先询问。
- **相关测试名称**：`test_html_is_text_and_nothing_is_loaded`、`test_links_ask_first_and_only_web_or_mail`、`test_clean_address`、`test_portal_gets_plain_text_and_nothing_else`、`test_prepare_mail_with_one_address_opens_directly`、`test_prepare_mail_long_body_goes_to_the_clipboard`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明输出不自动写回、邮件只准备不自动发送、链接/地址限制。
- **已知限制**：邮件程序/桌面门户是外部信任方，用户确认后内容离开 Forest；外部程序可能保留副本；模型回答可能错误或幻觉，仍需用户核对。
- **Android 必须继承的安全目标**：首版不包含外部分享/邮件/自动外链；若未来任何外部交接，仅允许用户明确选择的单个加密文档，选择器前锁定、返回重新认证、绑定原库版本，并披露提供方可能同步。
- **后续待验证事项**：Android 外部交接边界与 Intent/提供方间接外发验证方式未定。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-013、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-072 回答不自动写回、复制与日志最小化
- **安全属性**：助手的回答不自动写入笔记；复制操作有最小化提示；记录到往来需再次显式打开对话框并保存；日志只记录固定事件名和简短计数，不记录请求体/正文。
- **Linux 源码路径**：`src/forest/gui/assistant.py`、`src/forest/gui/assistant_page.py`、`src/forest/gui/main_window.py`、`src/forest/safelog.py`
- **实际函数或常量**：回答不触发笔记写入；复制带 `KLIPPER_HINT secret`；记入往来对话框二次确认后保存；`gui/assistant.py` 调用日志记录排序后的 `assistant_request notes=1 task=ask` 形式（`notes=N` 计数与 Android 禁止“计数关联标识”口径需显式裁决）。
- **相关测试名称**：`test_assistant_not_in_notes_and_log`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明回答不自动写回，日志不记录内容；Android 计划要求日志仅固定事件码，禁止路径、人名、计数关联标识、异常原文、请求体。
- **已知限制**：复制到系统剪贴板可能被剪贴板管理器保留；用户快速复制也可能携带敏感文本；日志脱敏依赖所有调用点遵守；日志实际示例为排序后的 `assistant_request notes=N task=ask`，`notes=N` 计数与 Android 禁止“计数关联标识”口径冲突，需冻结裁决。
- **Android 必须继承的安全目标**：模型输出无写库权限；未经用户再次确认不得提交；日志为固定事件码，不得记录人名、路径、计数关联标识、异常原文或请求体；失败/崩溃报告需验证不含唯一标记。
- **后续待验证事项**：Android 剪贴板/输入法/外部剪贴板管理器的边界未知；需真机验证复制与崩溃日志。
- **关联资产编号**：AS-004、AS-012、AS-013、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-073 速记临时身份、初筛与分级上下文
- **安全属性**：速记复用已校验模型、沙箱和本地鉴权 socket，独立构造请求且不含助手对话；速记请求会发送用户速记原文及本次请求临时身份目录，初筛不发送人物笔记全文，只有明确匹配或用户选择的人物才发送该人物笔记正文，并排除头像等无关数据。
- **Linux 源码路径**：`src/forest/llm/capture.py`、`src/forest/gui/capture_page.py`
- **实际函数或常量**：`Session`/`identity`/`request`/`discover`/`detail`；临时身份编号 `p{i}`，全库临时身份目录按每批 128 人分批发送；`Session.request()` 始终发送用户输入 `input=self.text` 与 `catalog` 身份字段（`name`/`aliases`/`org`/`role`/`location`）；初筛不传人物笔记全文 `existing=p.text()`，只有 `detail()` 在明确匹配或手动选中后发送所选人物正文。
- **相关测试名称**：`test_batched_discovery`、`test_capture_local_pipeline`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 速记边界节与 Android 计划 X04 声明临时编号、初筛不传正文、排除头像。
- **已知限制**：速记输入原文与全库临时身份目录在初筛阶段即可被模型看到；正文一旦在匹配/选择后发送给模型，模型进程可见；临时身份仍可能在同一请求上下文中被关联；Python/Qt/推理进程不保证即时擦除内存。
- **Android 必须继承的安全目标**：若未来启用速记，使用临时身份目录、最小化上下文、明确匹配或用户选择才发送正文，排除头像；锁定/换库/关闭取消并撤销。
- **后续待验证事项**：Android 速记 UI 与批处理上限、临时编号生命周期、取消后数据释放需独立验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-008、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-074 速记原文校验、逐条复核、原子提交与旧回调拒收
- **安全属性**：速记模型输出限定操作/字段/日期/不确定标记，拒绝无出处、不可核对、承诺、农历等危险操作；`quoted` 情形可回退用户原句，其他非法输出属于直接拒绝而非统一回退；UI 对冲突/不确定/删除默认不勾选，删除需确认；保存走原子批量提交，旧任务通过完成对象身份拒收。
- **Linux 源码路径**：`src/forest/llm/capture.py`、`src/forest/capture.py`（`parse`/`Change`/`Rejected`/`OPS` 解析）、`src/forest/gui/capture_page.py`、`src/forest/vault/batch.py`
- **实际函数或常量**：`capture.parse` 限定 `OPS`/`source`/`value`/`date`/`uncertain` 并做原文校验；`quoted`/`Rejected` 分支区分回退与直接拒绝；`capture_page.Item.safe` 对冲突/不确定/remove 默认不勾选；`commit` 删除需 `confirm`；`batch.save` 原子提交；`finished` 以 `stop is not self.stop` 等对象身份检查拒旧回调；锁定/换库调用 `invalidate`。
- **相关测试名称**：`test_reject`、`test_markdown`、`test_tasks_exchanges`、`test_mixed_save`、`test_uncertain_attribution_and_deletion`、`test_common_slips_are_repaired_from_the_users_own_sentence`、`test_rejections_carry_a_reason`、`test_one_bad_row_no_longer_fails_the_person`、`test_values_the_profile_already_has_are_not_suggested`、`test_capture_conflict_and_switch`、`test_capture_cancel_failure_and_close`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明输入/笔记/输出不可信、原文校验和资料层检查只减少错误，用户仍须核对事实归属；Android 计划 X04 要求临时编号、原文校验、逐条复核、原子提交、拒绝错人。
- **已知限制**：模型解析/原文校验不能保证归属或事实正确；标准库速记的明文回滚文件含旧文件明文和摘要，需按库本身保护；加密库失败可能留下未引用密文。
- **Android 必须继承的安全目标**：模型输出仅作建议，逐条复核默认安全，显式确认后原子提交；拒绝错人、无出处或不可核对变更；锁定/换库/超时后拒收旧回调；不得偷偷写明文草稿。
- **后续待验证事项**：Android 端速记原始句/草稿在锁定时丢弃策略与错误恢复体验需验收；明文回滚机制不移植至 Android。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-075 锁定、切换资料库与退出时撤销助手/速记请求并停止模型
- **安全属性**：Linux 锁定顺序为重置速记、锁库、隐藏窗口、重置助手、停止模型并等待退出（并非先隐藏）；仅离开旧加密库时切换逻辑才锁旧库并停模型；关闭窗口清理速记并停模型但未显式取消助手；在途回答/速记结果通过会话对象和代次撤销，不显示旧内容。
- **Linux 源码路径**：`src/forest/gui/storage.py`、`src/forest/gui/main_window.py`、`src/forest/gui/assistant_page.py`、`src/forest/gui/capture_page.py`
- **实际函数或常量**：`IdleLock.lock` 依次 reset capture、`lib.lock`、隐藏窗口、`assistant_page.reset`、`models.stop(wait=True)`；`activate_library` 仅在离开旧加密库时停模型并清速记/重置助手，标准库间或标准库→加密库仅 `assistant_page.reset()`；`closeEvent` 清速记、锁加密库并停模型，但未调用 `assistant_page.reset()`/`assistant.stop()`；`_forget_turn`/`_accept_turn` 与 capture `invalidate` 撤销在途结果。
- **相关测试名称**：`test_lock_dialog_real`、`test_capture_conflict_and_switch`、`test_capture_cancel_failure_and_close`、`test_assistant_stop_and_too_long`、`test_assistant_forgets_on_library_switch`、`test_sandbox_failure_never_starts_the_model`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明锁定/换库取消请求并拒收旧任务回调；Android 计划要求先遮盖并撤销会话，再取消任务、清视图与引用、终止敏感工作进程；最终提交核对会话与版本。
- **已知限制**：锁定先锁库后隐藏窗口；标准库→加密库切换未停 `llama-server`；`closeEvent` 未显式取消助手在途请求；内存中的字符串/引用不作为即时彻底擦除证明；外部请求可能已到达模型，停止进程只限制后续响应；专门覆盖“助手锁定在途响应”的测试在已读测试中未单独定位（`UNCONFIRMED`）。
- **Android 必须继承的安全目标**：手动/锁屏/离前台/换库/闲置至多 10 分钟锁定；锁与提交串行裁决，锁先发生则旧请求无权发布；恢复必经重新认证；锁定先遮盖并撤销会话。
- **后续待验证事项**：Android 锁定时撤销在途模型/速记请求与强杀/进程重建流程待真机验证；需为助手单独补齐锁定在途拒收证据。
- **关联资产编号**：AS-002、AS-004、AS-005、AS-006、AS-009、AS-012、AS-013、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-076 L02 Gemma 语音未来功能尚未合并
- **安全属性**：语音录制、转写、取消与清理路径尚不能从当前 Linux 源码建立安全基线；Android 计划 X05 预先要求显式录音、仅内存转写、可改文本再复核、取消或锁定即停，但不得当作已有实现；L02 合并仅触发独立差异审查，不自动解锁语音实现或 X05。
- **Linux 源码路径**：已读范围未定位语音/听写模块（不代表全仓不存在）；相关规划见 `docs/android/Forest-Android-Plan-v0.1.md`，无已定位测试。
- **实际函数或常量**：无已确认函数或常量（`UNCONFIRMED`）；现有 `presets.py` 文本模型不能当作语音模型证据。
- **相关测试名称**：无已定位语音测试（`TEST_PRESENT` 不适用）。
- **文档声明**：Android 计划 L02 指出 Linux 语音合并待核，“转写后清理截图描述不算证据”；X05 要求仅按下听写后按需请求麦克风、持续指示、无系统云听写/后台录音/音频落盘/历史记录，验证拒权、来电、撤权、崩溃、锁定、切库、超时及迟到结果；D-004 要求 L02 合并仅触发独立差异审查，不自动解锁语音实现。
- **已知限制**：L02 尚未合并；具体 Gemma 模型、校验来源、音频流向、临时文件、清理策略、能否满足纯内存转写均未知；不得假定语音存在或已安全；语音合并前不得解除 `BLOCKED`。
- **Android 必须继承的安全目标**：首版不包含语音；L02 合并不得自动开启 X05 或语音入口，仅触发独立差异审查与重新安全门；若未来启用，采集端与推理端隔离，禁止系统云听写、后台录音、音频落盘和历史记录，取消或锁定即停；依赖 L02 实际合并与审查。
- **后续待验证事项**：L02 合并范围、模型/音频/清理路径、合并 SHA、差异单、测试与截图证据待补；若 L02 改共享边界须重开安全门，且必须重新审批（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-004、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`BLOCKED`

#### SP-077 源码唯一联网模块的文档声明尚待测试定位
- **安全属性**：文档声称整个 Linux 程序只有 `src/forest/llm/download.py` 一个联网模块，且测试扫描源码确认；该属性是 Android 核心无联网与无间接外发的重要 Linux 基线，但已读测试中未定位对应扫描断言。
- **Linux 源码路径**：`src/forest/llm/download.py`（已读）；相关文档 `docs/SECURITY-MODEL.md`
- **实际函数或常量**：已读取的 `download.py` 实现 `host_allowed` 等受控下载；`subsandbox_guard.py` 注释提到 `download.py` 与 `llm/client.py`（client 仅 AF_UNIX）；未见/未定位全仓扫描测试名称。
- **相关测试名称**：在已读测试范围内未定位该扫描断言（`TEST_PRESENT` 未确认，不等于不存在）。
- **文档声明**：`docs/SECURITY-MODEL.md` 网络节声称唯一联网模块及测试扫描。
- **已知限制**：未进行全仓网络调用扫描（本轮范围限制且禁止无目的遍历）；该文档声明不能替代源码审计；“唯一联网模块”也不等于不存在间接外发（如外链/外部程序）；未找到测试证据不等于确定不存在。
- **Android 必须继承的安全目标**：核心 APK 无 `INTERNET`、无统计/广告/远程崩溃/WebView/自动外链/隐式代发/远程字体；最终 APK 需检查权限、组件、依赖与运行流量，并核查 Intent、提供方、SDK 间接外发。
- **后续待验证事项**：定位或补做 Linux 联网模块扫描证据；Android 发布前需独立完成网络与跨应用边界验证。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-012、AS-013、AS-017
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`UNVERIFIED`

### 2.2 密码学与加密协议

#### SP-001 口令长度、Unicode 规范化与 Argon2id 默认参数
- **安全属性**：口令长度按原始 Unicode 码点数检查：原始少于 12 码点必须拒绝；原始达到 12 码点后，严格按 Linux 顺序再 NFC 规范化并 UTF-8 编码，不 trim、不截断、不自动补齐、不在 NFC 后二次检查长度。原始达到 12 码点但 NFC 后少于 12 码点仍通过长度阶段；两个规范等价输入都满足原始长度时，NFC 后应产生相同派生输入；若只有其中一个满足原始长度，各自按原始长度判定（不得宣称所有 NFC/NFD 等价输入接受结果相同）。密钥派生使用 `cryptography` 的 Argon2id，默认 262144 KiB 内存、3 轮、4 路、派生 32 字节。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`、`src/forest/vault/encrypted.py`
- **实际函数或常量**：`MIN_PASSPHRASE=12`、`KDF_MEMORY_KIB=262144`、`KDF_ITERATIONS=3`、`KDF_LANES=4`、`KEY_LEN=32`、`SALT_LEN=16`、`NONCE_LEN=12`、`TAG_LEN=16`；`_passphrase_bytes` 先 `len(passphrase)<12` 检查再 `unicodedata.normalize("NFC", passphrase).encode("utf-8")`；`_derive_key` 调用 `cryptography...Argon2id`；`encrypted.py:_derive` 固定调用 `vc._derive_key(password, salt, 262144, 3, 4)`。
- **相关测试名称**：`test_real_default_parameters`、`test_argon2id_is_available`、`test_short_passphrase_is_refused_before_anything_is_written`、`test_twelve_chinese_characters_are_enough`、`test_composed_and_decomposed_passphrases_are_the_same_key`、`test_cli_refuses_short_or_mismatched_passphrase`（`TEST_PRESENT`）
- **文档声明**：Android 计划 K01/I01 要求对齐 Python 顺序：长度→NFC→UTF-8，禁止按 UTF-16 单元计数；Argon2id 262144 KiB、3 轮、4 路、32 字节，仅用受维护且经审查的库；低内存只能拒绝，禁止减参、换算法或缓存口令加速。
- **已知限制**：口令仅强制最少 12 码点，无最大长度限制或强度强制，CLI 对单字符重复仅警告仍继续；`test_vaultcrypt.py` 的 `fast_kdf` 与 `test_private.py` 的 `fast` fixture 会猴补丁降低 KDF 参数，只有 `test_real_default_parameters` 撤销后检查导出真实默认参数；当前环境 cryptography/OpenSSL 支持与随机数质量未在本轮验证；内存中的口令不保证即时擦除。
- **Android 必须继承的安全目标**：严格保持 Linux 顺序“原始 Unicode 码点数检查→NFC→UTF-8”：原始少于 12 码点拒绝；原始达到 12 码点但 NFC 后不足 12 仍通过长度阶段；不 trim、不截断、不自动补齐、不在 NFC 后二次长度检查、不按 UTF-16 单元计数；规范等价输入仅在两者原始均达 12 时保证相同派生输入，单方原始不足时按各自原始长度判定；不改变已批准 Argon2id 参数；使用受维护并经审查的实现与真实默认参数；低内存拒绝打开，不降参/换算法/缓存口令；发行包无测试替身/快速 KDF，须可审计。
- **后续待验证事项**：Android 密码库版本/ABI/来源、随机数实现、常量时间/内存归零能力和跨实现已知答案向量待 K01 独立验证（`UNCONFIRMED`）；口令长度上限与强度提示策略待产品/安全决策。
- **关联资产编号**：AS-001、AS-002、AS-003
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-002 RMVAULT1 文件头、盐/nonce、AAD 与失败关闭
- **安全属性**：加密导出包使用独立随机 16 字节盐和 12 字节 nonce；文件头仅含格式/参数/salt/nonce 等，不含人名文件名；原始魔数、头长、头字节作为 AES-256-GCM 的 AAD；错误口令、头/密文/标签/盐/nonce 篡改或截断均失败关闭且不产生输出。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`
- **实际函数或常量**：`MAGIC=b"RMVAULT1"`、`VERSION=1`、`MAX_HEADER=4096`；`encrypt` 每次 `os.urandom` 生成 16B 盐与 12B nonce，构造 `prefix=MAGIC+struct.pack(">I", len(hbytes))+hbytes`，调用 `AESGCM(key).encrypt(nonce, plaintext, prefix)`；`_parse_header` 校验魔数、头长、UTF-8 JSON dict 与剩余长度至少 16 字节标签（无独立标签长度字段）；`decrypt` 校验版本、KDF/密码名、`_check_int` 与严格 Base64，AES-GCM 解密 AAD 为同一原始前缀；`InvalidTag` 映射 `WrongPassphraseOrDamaged`；`_read_export` 限 `MAX_FILE=512MiB`。
- **相关测试名称**：`test_header_holds_no_names_and_every_export_differs`、`test_tampered_file_is_rejected`、`test_any_single_byte_change_is_rejected`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_header_cannot_demand_huge_memory`、`test_other_files_are_not_exports`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 称口令经 Argon2id 派生密钥并用 AES-256-GCM 加密整包，文件头只有格式版本、KDF 参数、salt、nonce，头也在认证范围，改动任意字节无法解密；Android 计划 I01 要求 8 字节魔数、4 字节大端头长、UTF-8 JSON、原始前缀及头为 AAD，AES-GCM 验证完成才允许解析 gzip/PAX tar，头最多 4096 字节，首版仅接收正式默认 KDF 参数。
- **已知限制**：`decrypt` 接受非默认但范围内的参数（内存 8192–524288 KiB、轮数 1–6、路数 1–8），`encrypt` 也接受覆盖；D-001 已决定 Android 首版仅接受正式默认 `262144/3/4` 并拒绝其他组合（含更高参数），但 Linux 格式不变、现有 Linux 范围仍是基线差异；`MAX_FILE=512MiB` 仍需 Android 进一步收紧并提前告知；错误类型并非完全统一（见 SP-011）；无跨实现独立向量证据。
- **Android 必须继承的安全目标**：兼容 RMVAULT1 v1 头与 AAD 字节语义，限制头长/魔数/UTF-8 结构/字段范围；认证完成前严禁将未认证流交给 gzip/tar/资源解析器；拒绝伪长度与超限；Android 首版仅接收批准的默认 KDF 参数；盐/nonce 每次随机且不复用。
- **后续待验证事项**：Android 导出/导入头的严格默认参数策略、F01 互操作向量、畸形头/截断/超大 KDF 参数的负例与错误码映射待后续任务；Linux 是否明确限制加密参数覆盖待复核。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-011、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-003 RMVAULT1 解包成员白名单、认证后解析与资源上限
- **安全属性**：先完成包级认证与路径/成员检查，再解包；只允许 `_template.md` 和 `people/` 下普通文件与目录，拒绝绝对路径、`..`、反斜杠、NUL、重复项、链接/特殊文件；设置解包字节与成员数上限并应用 `tarfile.data_filter`。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`
- **实际函数或常量**：`_allowed`/`_check_members` 拒绝绝对路径、`..`、反斜杠、NUL、重复、链接/特殊文件并调用 `tarfile.data_filter`；`MAX_UNPACKED=1GiB`、`MAX_MEMBERS=100000`；`collect` 仅收 `_template.md` 与 `people/` 下普通文件，跳过隐藏项与符号链接；`inspect` 仅在内存解密。
- **相关测试名称**：`test_unexpected_archive_entries_are_refused`、`test_plaintext_that_is_not_an_archive_is_refused`、`test_tampered_file_is_rejected`、`test_import_never_replaces_a_folder_filled_meanwhile`、`test_import_rejects_unrepresentable_timestamp`、`test_round_trip_restores_template_and_people`（`TEST_PRESENT`）
- **文档声明**：Android 计划 I01/I02 要求沿用 Linux 上限 512 MiB 文件、1 GiB 解包、10 万条目，手机可收紧并提前告知；先限长、限资源、验类型，拒绝溢出/重复/链接/特殊文件/绝对路径/穿越/名称冲突/隐藏项；仅允许 `_template.md` 与 `people/` 树，最终 PAX 路径再次校验；严禁未认证流进入解析器。
- **已知限制**：`MAX_FILE=512MiB`、`MAX_UNPACKED=1GiB`、`MAX_MEMBERS=100000` 对桌面设定，手机内存与耗时需重新定上限；导入结果在新明文目录（Linux 行为），Android 不得照搬为明文库；`import` 前验证虽在内存/暂存，Linux 仍会产生明文暂存目录（见 SP-026）；`_allowed`/`_check_members` 未见显式拒绝 `people/` 下隐藏成员（Android 计划要求拒绝隐藏项，须自行实现并补负例），现有 `test_unexpected_archive_entries_are_refused` 未覆盖隐藏成员。
- **Android 必须继承的安全目标**：只在认证完成后解析 gzip/tar；严格成员类型/路径/重复/大小/数量上限，最终路径再次校验；超出设备峰值或校验失败时保留原件并拒绝，禁止分段跳过认证或降低校验；导入仅在新加密库流程中完成并最后原子发布。
- **后续待验证事项**：Android 归档解析器、内存验证峰值、压力测试/超限拒绝、PAX 长路径与名称冲突矩阵待 I01/I02/Q02；具体上限待设备实测冻结（`UNCONFIRMED`）。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-004 RMVAULT1 导入导出原子性、权限、独立口令与读回验证
- **安全属性**：Linux 标准库导出先写同目录私有临时密文后原子替换/默认不覆盖，文件权限 0600；`export_private` 仅导出活跃文件（排除回收站）；导入先完成认证与成员检查、私有明文暂存并写 0600 文件，再原子改名到空目录，失败清理且不覆盖已有目标；Linux 导出读回只做认证解密与成员结构校验，不自动等价于 D-002 完整成功。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`（导出/导入/收集/成员检查/写新文件）、`src/forest/vault/encrypted.py`（`active_files`、`export_plain`）；Android 尚无实现。
- **实际函数或常量**：`vaultcrypt._write_new` 使用同目录 0600 临时文件、`fsync`、默认不覆盖；`vaultcrypt._finish_export` 默认 `decrypt` 读回并 `_check_members`；`vaultcrypt.export_private` 调用 `encrypted.active_files()`（检查解锁/快照并排除回收站）与 `read_asset`；`export_library` 的 `verify=False` 可跳过读回；`vaultcrypt.import_library` 先解密/成员检查，再在 0700 暂存目录用 `O_EXCL|O_NOFOLLOW` 写 0600 文件、逐文件同步，最后 `os.rename` 到空目录，异常 `shutil.rmtree` 清理（最终 rename 后无目录 fsync）。
- **相关测试名称**：`test_export_does_not_overwrite_unless_asked`、`test_export_file_is_private`、`test_imported_files_are_private_and_keep_mtime`、`test_import_never_replaces_a_folder_filled_meanwhile`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_cli_export_check_import`、`test_cli_refuses_short_or_mismatched_passphrase`（`TEST_PRESENT`；未定位源快照变化/摘要比对/verify 失败清理/私库 mtime 测试）
- **文档声明**：Android 计划 I03–I05 与 D-002 要求导入包口令与新库口令分开；验证全部成员后创建新密文库最后发布；导出独立口令，读回、解密、核对成员/路径/长度/逐文件内容摘要、必要时间与格式语义及排除项才显示成功；未完成外部密文标失败并提示清理；源库永不删除。
- **已知限制**：Linux `_finish_export` 读回仅 `decrypt` + `_check_members` 结构校验，未比对源内容摘要/快照/路径/长度/时间/格式；`export_library(verify=False)` 可完全跳过读回，写后 verify 失败可能不删除目标；`vaultcrypt._write_new` 的 `lexists`→`os.replace` 存在检查竞态；`vaultcrypt.pack`（L290）在 `reader is not None` 路径将 tar 成员 `info.mtime` 置 0，故 `export_private` 不保留文件 mtime，标准库导出保留 `int(st_mtime)`，导入仅在 `m.mtime` 非零时恢复；`gzip.compress(..., mtime=0)` 另将 gzip 容器头时间置 0；tar 成员/stat 时间、gzip 容器头时间与 Markdown/业务日期不同；Linux 导入结果为新明文库且崩溃可残留明文暂存；隐藏成员未被 `_allowed` 显式拒绝（Android 须补校验）；导出跳过临时文件计数口径有差异（见 SP-034）；`encrypted.export_plain` 仅逐文件原子创建、整体非原子发布，中途失败可留下空目录或部分明文。
- **Android 必须继承的安全目标**：落实 D-002 全部成功条件（详见 SP-079）；导出独立口令、先写后读回完整认证解密并与源快照/逐文件摘要及必要时间格式语义核对，才显示完整成功；导入口令与新库口令分开；验证全部成员并成功创建新密文库后才原子发布；失败不留下可见半成品/不覆盖目标；导出排除回收站、隐藏项、AI/工具目录并明确范围/跳过数；不删除源库；Android 禁明文暂存及任何 Linux 明文导出/恢复路径。
- **后续待验证事项**：Android 导出读回/源快照/摘要/时间语义实现、内容提供方短写/撤权/目标替换、失败外部密文清理提示与临时文件计数 UX 待 I03–I05/Q01/Q02；D-002 时间语义与 Linux 私库 mtime=0 待三端冻结；Linux 读回校验差距需登记 GAP（`UNCONFIRMED`）。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-011、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-005 RMVAULT1 KDF 参数接收范围与 Android 默认参数策略差异
- **安全属性**：Linux 实现接受一定范围的 KDF 参数（内存 8192–524288 KiB、轮数 1–6、路数 1–8），但 Android 规划 I01 明确首版仅接收正式默认参数；两者需在兼容层冻结前明确，不得把 Linux 宽松接收当作 Android 默认策略。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`
- **实际函数或常量**：`_check_int` 校验内存 8192–524288 KiB、轮数 1–6、路数 1–8；`_derive_key` 使用头中参数；`KDF_MEMORY_KIB=262144`、`KDF_ITERATIONS=3`、`KDF_LANES=4` 为默认值；`encrypt` 允许参数覆盖。
- **相关测试名称**：`test_real_default_parameters`、`test_header_cannot_demand_huge_memory`（`TEST_PRESENT`）
- **文档声明**：Android 计划 I01 要求首版只接收正式默认 KDF 参数，且 K01 要求低内存只能拒绝、禁止减参/换算法；`docs/SECURITY-MODEL.md` 声明默认 256 MiB、3 轮、4 路。
- **已知限制**：Linux 源码的参数范围与 Android 计划严格性不一致；若 Android 仅按 Linux 实现范围校验，会接受低或高参数包；D-001 已决定 Android 首版拒绝所有非默认组合（包括更高参数），但 Linux 现有范围仅作现状记录、不代表 Android 可接受。
- **Android 必须继承的安全目标**：Android 首版仅接受 RMVAULT1 v1 正式默认 `memory_kib=262144`、`iterations=3`、`lanes=4`；在 Argon2id 分配/派生前拒绝其他所有参数组合（含更高参数），不因性能或兼容降参或换算法；导出始终生成默认参数；测试参数与快速 KDF 不得进入正式构建；不得据此修改 Linux 私库格式；与 Linux 正式默认样本互验。
- **后续待验证事项**：D-001 已关闭策略待定，仍需 F01 基准与 I01 负例（低参数、单字段偏低、更高参数、未知 KDF/版本）与正式发行包常量/依赖审计（`UNCONFIRMED`）；Linux 文档差异登记见 GAP-001。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-006 ForestPrivate01 随机主密钥生成与口令包裹
- **安全属性**：创建加密库时随机生成 32 字节主密钥；用随机 16 字节盐经 Argon2id 派生密钥后以 AES-256-GCM 包裹主密钥；包裹头固定长度并严格校验魔数与长度。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`
- **实际函数或常量**：`MAGIC=b"ForestPrivate01"`、`HEADER=len(MAGIC)+16+12+32+16`；`PrivateLibrary.create` 生成 `os.urandom(32)`；`_wrap` 生成随机 16B 盐并 `_seal(_derive(password, salt), key, b"key")`；`_unwrap` 校验魔数与 `HEADER` 长度；`_derive` 固定 262144/3/4。
- **相关测试名称**：`test_private_round_trip`、`test_concurrent_writers_and_authentication`、`test_commit_failure_never_loses_last_version`（`TEST_PRESENT`；`test_real_default_parameters` 仅测 RMVAULT1 导出头参数，不属于私库真实默认 KDF 证据）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明 Argon2id 保护随机主密钥；Android 计划 K02 要求随机 32 字节主密钥、16 字节随机盐、AES-256-GCM，每次独立 12 字节 nonce/16 字节标签，改盐或标签必须失败。
- **已知限制**：`test_private.py` 的 `fast` fixture 将所有私库测试的 `encrypted._derive` 替换为低参数（8192/1/1），未直接验证私库真实默认 KDF；未见到直接测试私库盐/标签逐字节篡改与对象 ID 互换/旧头重放；Python 内存密钥不保证即时清零。
- **Android 必须继承的安全目标**：新库独立随机 32 字节主密钥，口令仅用于包裹；使用正式 Argon2id 默认参数与随机 16 字节盐；包裹头/标签/盐篡改必须失败关闭；不得导出裸密钥或让 UI 接触裸密钥。
- **后续待验证事项**：Android 密码库随机源、主密钥生命周期、盐/标签篡改测试、挂起/崩溃后密钥残留与 F01 私库向量待 K01/K02/Q 系列验证（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-010
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-007 ForestPrivate01 AES-GCM 对象与索引认证、AAD 上下文绑定
- **安全属性**：主密钥下每个索引及每个数据对象使用独立随机 12 字节 nonce 与 AES-256-GCM；AAD 为 `MAGIC + context`，密钥包裹用 `b"key"`、索引用 `b"index"+header`、对象用对象 ID 字节，防止跨对象/跨用途替换；索引绑定完整原始头与包裹头，对象绑定 ID。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`
- **实际函数或常量**：`_seal` 每次生成随机 12B nonce 并调用 `AESGCM(...).encrypt(nonce, data, MAGIC+context)`；`_wrap` 用 context `b"key"`；`_commit` 用 `_seal(key, ..., b"index"+header)`；`_put` 生成 `uuid4().hex` 并用对象 ID 字节为 context；`_load_index` 校验索引 JSON、合法天数、路径白名单及 32 位小写十六进制对象 ID；`INDEX_LIMIT=32MiB`；`_read` 限长 `limit+28`。
- **相关测试名称**：`test_private_round_trip`、`test_concurrent_writers_and_authentication`、`test_commit_failure_never_loses_last_version`、`test_tampered_file_is_rejected`、`test_encrypted_failed_index`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划 K02/K03 要求认证附加数据逐字节复现 `MAGIC` 拼接 key、`index` 加原头、或对象 ID 的各自上下文；禁止跨对象替换；索引上限 32 MiB；认证对象和索引，互换 ID 或旧头拒收。
- **已知限制**：AAD 字节布局需与 Android 跨实现精确一致，当前未能由测试直接覆盖对象 ID 互换/旧头替换；索引 JSON 结构/路径/大小限制存在但 `_load_index` 等认证失败路径映射需独立核查；Python 与 Qt 不保证内存即时清零；算法实现来自 `cryptography`，本轮未验证其原生 ABI/版本/常量时间属性。
- **Android 必须继承的安全目标**：逐字节对齐 ForestPrivate01 的 key/index/object AAD 上下文和头部绑定；每个对象/索引/每次写入使用独立新 nonce；禁止跨对象替换、旧头重放；索引严格限 32 MiB 并校验结构/路径/ID；加解密和认证失败关闭，不半开库。
- **后续待验证事项**：Android 适配层 AAD 字节级互验、对象 ID 互换/旧头/篡改标签/盐负例、nonce 唯一性、密钥与内存处理、库实现审查待 K01–K03/Q01/Q02；当前测试未直接覆盖项标 `UNCONFIRMED`。
- **关联资产编号**：AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-008 ForestPrivate01 认证失败关闭、损坏密文与错误处理
- **安全属性**：私库密钥解包、索引加载、对象读取在认证失败或解密异常时抛出不含敏感细节的错误；错误口令、密文/索引/META 篡改或截断不会返回部分明文；锁定/过期快照拒绝导出；RMVAULT1 的 `decrypt` 错误映射属于 `vaultcrypt.py`（见 SP-002/SP-011），不是私库函数。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`、`src/forest/vaultcrypt.py`（RMVAULT1 `decrypt` 对照）
- **实际函数或常量**：`encrypted._unwrap` 在包裹头错误时抛 `OSError("invalid library")`；`_load_index` 在索引非法时抛 `OSError("invalid index")`；`_open` 捕获 `ValueError`/`InvalidTag` 转 `OSError("authentication failed")`；缺对象由 `read_file` 抛异常；`_commit` 核对 `vault.meta == _snapshot`；`active_files`/`export_plain` 要求快照未过期；`lock` 将 `_key=None`、清空 `_files`；`vaultcrypt.decrypt` 将 `InvalidTag` 映射 `WrongPassphraseOrDamaged`。
- **相关测试名称**：`test_private_round_trip`、`test_concurrent_writers_and_authentication`（直接破坏 `.enc` 字节并截断 `vault.meta`）、`test_encrypted_failed_index`、`test_locked_and_stale_export_refused`、`test_private_refuses_links_and_nonempty_destination`、`test_commit_failure_never_loses_last_version`（`TEST_PRESENT`；RMVAULT1 的 `test_wrong_passphrase_is_rejected_and_writes_nothing`/`test_tampered_file_is_rejected` 不证明私库对象/索引）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明错误口令/篡改/缺失失败；Android 计划 V01/V02 要求缺对象或索引无效不得半开，错误封闭且不传播原始异常。
- **已知限制**：错误并非全部统一为 `authentication failed`（`_unwrap`/`_load_index`/缺对象/不同异常类型存在）；RMVAULT1 的 `NotAnExport`、`UnsupportedExport`、`WrongPassphraseOrDamaged` 分类与文档“完全统一错误”表述有差异（见 SP-011）；私库失败路径是否全部无部分内容/UI 不泄露认证细节需结合 GUI 验证；对象 ID 互换、旧头重放、私库盐/标签逐字节篡改的直接测试未定位；`resume` 从内存缓存快照重新解锁的旧会话语义需核查（`UNCONFIRMED`）。
- **Android 必须继承的安全目标**：错误口令、密文/索引/META 篡改、截断、缺对象、锁定后读取、过期会话均失败关闭；不暴露部分明文、真实路径或认证细节；不将原始异常传给 UI/日志；错误分类采用封闭接口。
- **后续待验证事项**：Android 全错误路径负例与 UI/日志泄露检查、锁后旧会话/快照失效、损坏库恢复与源库保护待 K/V/Q 系列；对象 ID 互换/旧头/盐/标签篡改与改密直接测试仍待补（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-009 ForestPrivate01 改密行为、旧备份风险与锁定后的密钥引用
- **安全属性**：改密先校验当前口令，成功后仅以同一主密钥重新包裹新口令并重认证索引，`.enc` 数据对象保持不变；锁定清空密钥与索引文件映射引用，但不擦除内存；旧口令/旧整库备份/旧导出仍可能解密旧内容，改密不撤销旧备份。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`、`docs/USER-GUIDE.md`、`docs/SECURITY-MODEL.md`
- **实际函数或常量**：`PrivateLibrary.change_password` 先 `_unwrap(self._header, current)` 核对旧口令，再 `_wrap(new, self._key)` 并提交；`.enc` 对象不变；`lock` 将 `_key=None`、清空 `_files`，但保留密文形式 `_header/_snapshot`；`resume` 从缓存快照凭口令重载；`docs/USER-GUIDE.md` 明确“更改密码不会让旧备份失效”。
- **相关测试名称**：`test_private_round_trip`、`test_locked_and_stale_export_refused`、`test_concurrent_writers_and_authentication`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求改密重新包裹主密钥并重认证索引，旧副本不失效；怀疑旧密钥泄露须另建新密钥库迁移，禁止承诺改密可撤销旧备份；锁定后清密钥引用与会话。
- **已知限制**：未见到直接测试改密时当前口令错误/新口令过短/中断恢复、旧备份实际可解或旧密钥失效不可宣称；`change_password` 不轮换主密钥，旧备份风险持续存在；锁定只清引用，Python/UI/编辑器缓存不保证即时清零；`resume` 使用内存快照而非重新认证磁盘版本，可能与磁盘变更/旧会话边界相关。
- **Android 必须继承的安全目标**：改密需当前口令验证、新口令语义与正式默认 KDF；重新包裹同一随机主密钥并重认证索引；明确提示旧备份仍可解密，不将改密宣传为撤销旧备份；怀疑密钥泄露提供另建新密钥库迁移路径；锁定清密钥引用并撤销会话，不承诺内存彻底擦除。
- **后续待验证事项**：Android 改密中断可恢复、错误口令/新口令过短/存储故障、旧备份测试与迁移设计、内存残留与锁后旧快照行为待 K02/V03/Q 系列（`UNCONFIRMED`）；Linux 改密负例测试需补齐。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-010 密码学实现来源、测试替身与未验证边界
- **安全属性**：Linux 使用成熟 `cryptography` 库的 Argon2id 与 AESGCM，未发现自写密码原语；测试以 `fast_kdf`/`fast` 替身加速时可能绕过真实 KDF 参数，需单独的真实参数测试与跨实现向量才能支撑 Android 对等证据。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`、`src/forest/vault/encrypted.py`、`tests/test_vaultcrypt.py`、`tests/test_private.py`
- **实际函数或常量**：`_derive_key`/AESGCM 调用 `cryptography`；`test_vaultcrypt.py` 的 `fast_kdf` 与 `test_private.py` 的 `fast` fixture 猴补丁降低 KDF；`test_real_default_parameters` 撤销替身后检查真实默认参数。
- **相关测试名称**：`test_real_default_parameters`、`test_argon2id_is_available`、`test_private_round_trip`、`test_concurrent_writers_and_authentication`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明算法来自 `cryptography`、没有自行实现；Android 计划要求仅使用受维护且经审查的库，核验实现、版本、来源、原生 ABI 和随机数。
- **已知限制**：本轮未执行任何测试，也未核查当前 cryptography/OpenSSL 版本、来源、原生 ABI、随机数质量、nonce 无重复、常量时间与跨实现测试向量；`test_private.py` 的 KDF 替身未直接验证私库真实参数；未见到对象 ID 互换、私库盐/标签篡改、改密负例、强杀残留等直接测试（`UNCONFIRMED`）。
- **Android 必须继承的安全目标**：不得自行设计或实现密码原语；使用受维护、经审查、固定版本与来源的成熟库适配；验证原生 ABI、随机数、真实默认 KDF/AES-GCM 行为、nonce 生成与错误处理；以 Linux 正式参数虚构向量做互操作基准。
- **后续待验证事项**：Android 密码库选型/审计/依赖锁定/ABI/补丁与 SBOM、跨实现已知答案向量、故障与资源耗尽测试待 K01–K03/F01/Q04；本轮状态为未确认（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-011、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`UNVERIFIED`

#### SP-011 错误分类与明文错误信息差异（RMVAULT1）
- **安全属性**：错误分类不会泄露笔记正文或密钥；但源码 `vaultcrypt.py` 顶部文档称错误口令与损坏/改动文件是同一错误，实际魔数错误抛 `NotAnExport`、版本/KDF 名称/参数越界抛 `UnsupportedExport`，只有头解析或 AES-GCM 认证失败统一抛 `WrongPassphraseOrDamaged`。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`
- **实际函数或常量**：`_parse_header`/`decrypt` 的 `NotAnExport`、`UnsupportedExport`、`WrongPassphraseOrDamaged` 分支；`_open` 在私库将 `ValueError`/`InvalidTag` 转 `OSError("authentication failed")`。
- **相关测试名称**：`test_other_files_are_not_exports`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_tampered_file_is_rejected`、`test_any_single_byte_change_is_rejected`、`test_header_cannot_demand_huge_memory`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求错误不泄露认证细节、异常不传播原材料，错误接口为封闭错误集合（如 `AuthFailed`/`Unsupported`/`Limit` 等）。
- **已知限制**：Linux 错误分类并非完全统一；CLI 源码已确认按类别显示不同文案与退出码（短口令/不匹配返回 2，错误口令/损坏/非导出/目标非空/KDF 不可用/不支持格式/危险归档等分别返回 1 且文案不同）；GUI 错误呈现未在已读范围核实；不泄露正文不等于分类无信息；Android 若直接照搬多类错误可能扩大差异信号。
- **Android 必须继承的安全目标**：导出/导入/解锁错误只返回封闭、非敏感错误码，区分必要的用户行动（如格式不支持/资源超限）但不泄露内容或认证细节；避免以错误差异形成口令/内容 oracle；日志/异常不包含路径/正文。
- **后续待验证事项**：Android 封闭错误码表与 UI/日志映射、错误 oracle 反例测试、Linux 文档差异修订待 A03/I/U/S/Q 任务；Linux 文档与实现差异见 GAP-003（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-011、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`UNVERIFIED`

### 2.3 数据存储与完整性

> 本小节明确区分标准库（明文目录）与加密库（`PrivateLibrary`）的证据；共有保障另行标注。

#### SP-021 路径包含、拒绝软链接与限长读取（共有）
- **安全属性**：读取显式拒绝绝对路径、空路径与 `..` 穿越，其他非法字符由调用层或操作系统拒绝；逐段目录打开，不跟随软链接，只接受普通文件并限制大小；笔记路径限定在 `people/` 顶层，隐藏文件、非 `.md`、软链接不视为人物笔记。
- **Linux 源码路径**：`src/forest/vault/files.py`（`read_file`）、`src/forest/vault/library.py`、`src/forest/vault/naming.py`、`src/forest/vault/avatar.py`
- **实际函数或常量**：`files.read_file` 显式拒绝绝对/空/`..`（不显式检查 NUL/反斜杠；NUL 由 OS 调用拒绝、反斜杠由 `vaultcrypt._allowed`/`encrypted._validate`/`avatar.file_name` 等调用层处理），使用 `O_RDONLY|O_NOFOLLOW|O_NONBLOCK`、`O_DIRECTORY` + `dir_fd`，末尾 `stat(..., follow_symlinks=False)`、`S_ISREG`、`st_size <= limit`、`read(limit+1)`；`Library.read_note` 限定 `parent == people_dir`；`Library.is_library` 排除 `vault.meta` 与软链接 `people/`；`person_paths` 排除隐藏文件、非 `.md`、软链接；`naming.is_valid_stem` 限 `[a-z0-9]+(?:-[a-z0-9]+)*` 且不超过 64 字符；`avatar.file_name` 拒绝路径分隔符/NUL/超长并校验 JPEG 魔数及 `MAX_AVATAR_BYTES`。
- **相关测试名称**：`test_symlinked_person_is_excluded`、`test_unsafe_people_dir_and_oversize`、`test_a_symlinked_people_folder_is_still_refused`、`test_refuse_link`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求路径越界、软链接、特殊文件与隐藏项拒收。
- **已知限制**：普通 `Library.save` 与回收站在打开与替换之间仍可能存在外部并发改动（见 SP-023、SP-031）；`check.run` 的首行读取例外见 SP-033；现有测试未覆盖 `read_file` 穿越/NUL 单测；平台文件系统是否支持 `O_NOFOLLOW`/`dir_fd` 等原语需验证。
- **Android 必须继承的目标**：拒绝绝对路径、`..`、非法字符与冲突路径；仅普通文件、限长读取、不跟随软链接；隐藏临时项不作为人物笔记；权限/API 不足时失败关闭，不降级为宽路径访问。
- **后续待验证事项**：Android 文件系统、导入包目录遍历与压缩归档成员路径的二次校验（IMPORT 属于后续任务）待独立验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-022 原子写入、独占创建、同步与权限（共有）
- **安全属性**：写入采用同目录临时文件、0600 权限与 `fsync`；替换用原子 `os.replace`，新建用不覆盖的原子创建；目录同步后完成；新文件默认 0600，头像替换使用目录句柄与 `O_NOFOLLOW`；失败不把半写内容暴露为已提交。
- **Linux 源码路径**：`src/forest/vault/library.py`（`_write_temp`、`atomic_replace`、`atomic_create`、`_fsync_dir`、`set_avatar`）、`src/forest/vault/avatar.py`；`src/forest/vault/files.py` 仅含 `read_file`
- **实际函数或常量**：`_write_temp` 使用同目录 `mkstemp(prefix=TMP_PREFIX)`、初始 `0600`、`fchmod`、`fsync`；`atomic_replace` = `os.replace` + `_fsync_dir`；`atomic_create` = `os.link(tmp, path)` 不覆盖 + 清理临时文件 + `_fsync_dir`；`NEW_FILE_MODE=0o600`、`MAX_NOTE_BYTES=5MiB`、`TMP_PREFIX=".forest-"` 均在 `library.py`；`set_avatar`（`library.py`）使用目录句柄、`O_CREAT|O_EXCL|O_NOFOLLOW`、同目录替换、`fsync`。
- **相关测试名称**：`test_save_keeps_permissions_and_leaves_no_temp_files`、`test_atomic_create_never_overwrites`、`test_interrupted_save_is_not_silently_deleted`（`TEST_PRESENT`）
- **文档声明**：Android 计划要求先创建不可变对象并同步，再原子替换认证元数据并同步目录；逐写入点注入中断后重开只见完整旧版或新版。
- **已知限制**：标准库 `atomic_replace` 保留原文件权限，原文件可能宽于 0600；目录 `fsync` 在 `os.replace` 后失败时可能调用方收到异常但文件已替换，造成内存快照与磁盘不一致；`vaultcrypt._write_new` 为兼容 FAT/exFAT 不使用硬链接/chmod，且存在 `lexists`→`os.replace` 检查竞态；`import_library` 最终 rename 后无目录 fsync；介质级持久性受文件系统与硬件影响。
- **Android 必须继承的目标**：同目录临时写入、同步、原子替换或无覆盖创建、目录持久化；提交前校验预期版本；失败/中断后不得出现索引引用半写对象；不具备等价原语时拒绝该路径。
- **后续待验证事项**：Android 目标文件系统与应用私有目录的原子重命名、目录同步、掉电一致性与存储错误行为待故障注入验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-023 冲突检测与旧写入拒绝（标准库/加密库共有目标）
- **安全属性**：保存前重读当前文件或核对认证元数据快照，比对内容摘要；外部修改或删除返回冲突并拒绝覆盖；无改动不写；只读状态拒绝保存。
- **Linux 源码路径**：`src/forest/vault/library.py`、`src/forest/vault/encrypted.py`
- **实际函数或常量**：`Library.save` 重读文件并比较 `sha256(current) == person.disk_hash`、校验普通文件与大小，返回 `ConflictError("modified"/"deleted")`；`current == data` 不写；`changed_on_disk`、`load` 生成 `disk_hash`，`read_only_reason` 拒绝保存；`PrivateLibrary._commit` 在根目录 `flock` 下校验当前 `vault.meta == self._snapshot`。
- **相关测试名称**：`test_conflict_when_file_changed_elsewhere`、`test_conflict_when_file_deleted`、`test_editor_style_replace_is_detected`、`test_save_without_edits_changes_nothing`、`test_encrypted_failed_index`、`test_concurrent_writers_and_authentication`（`TEST_PRESENT`）
- **文档声明**：Android 计划要求版本化提交、旧版本拒写、锁与提交串行裁决，锁定先发生后旧请求无权发布。
- **已知限制**：标准库单文件 `Library.save` 与回收站没有跨进程文件锁；`batch.save` 的锁仅约束协作写者，检查与替换之间仍有 TOCTOU；外部编辑器不参与锁；加密库依赖元数据快照与根目录锁，直接外部修改不受支持。
- **Android 必须继承的安全目标**：提交携带预期库/会话/版本；提交前再次核对；冲突拒绝覆盖并保留双份供人工核对，不自动合并；锁后拒绝旧提权/迟到回调。
- **后续待验证事项**：Android 的并发写者模型、会话代号与最终提交原子性需实现后验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-010、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-024 批量写入互斥、可恢复日志与恢复边界（标准库特有）
- **安全属性**：标准库批量保存先预检只读/脏状态/外部修改/重复目标，使用排他非阻塞文件锁；将旧文件完整明文与目标摘要写入仅所有者可读的回滚日志，失败尝试回滚；恢复时校验日志格式、摘要与旧/新内容，既不等于旧版也不等于目标时拒绝覆盖并保留证据；成功或回滚后删日志并同步目录。
- **Linux 源码路径**：`src/forest/vault/batch.py`、`src/forest/vault/library.py`（`atomic_create`/`atomic_replace` 实现）
- **实际函数或常量**：`JOURNAL=".forest-capture.rollback"` 通过 `library.atomic_create(..., 0o600)` 写入，内容含旧文件完整明文 base64 与目标 SHA-256，`LIMIT=128MiB`；`batch.save` 检查 `dirty`/`read_only_reason`/`changed_on_disk`，重载比对、检测重复目标与字段键，`flock(LOCK_EX|LOCK_NB)` 锁 `people/`，记录旧文件摘要与权限位 `0o222`，逐项复检并 `atomic_replace`；`batch.save` 仅捕获 `Exception`，`KeyboardInterrupt` 等 `BaseException` 不触发 `_rollback`；`recover` 校验名称、base64、大小、摘要，旧版则跳过，非旧版且非目标摘要则抛错保留日志；`_discard` 删除并 `fsync`。
- **相关测试名称**：`test_mixed_save`、`test_failure_after_create`、`test_preflight`、`test_recovery_refuses_unrelated_edit`、`test_encrypted_failed_index`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 说明标准库中断后重开须确认恢复，内容与新旧版本均不一致则停止；Android 计划明确标准库明文回滚文件不移植。
- **已知限制**：回滚日志包含完整明文旧文件，须像库一样保护；`recover(lib)` 自身无确认参数/门槛，但 `src/forest/gui/main_window.py:activate_library` 主路径在调用前弹“恢复”确认对话框（该 GUI 路径有确认，非 GUI 调用者仍须自行保证；对应 GUI 测试未定位）；`batch.save` 仅捕 `Exception`，`BaseException`/强制中断可能保留日志/部分结果；锁不覆盖不遵守锁的外部程序；崩溃可保留未完成临时文件；Android 不移植该明文机制。
- **Android 必须继承的安全目标**：批量/结构化修改需以单写者、冲突预检和原子提交保证“全成或全败”；中断后不得静默覆盖外部编辑；不得以明文回滚日志或明文草稿实现恢复；加密库沿用密文对象和一次认证索引提交，失败最多留下未引用密文。
- **后续待验证事项**：Android 批量提交/故障恢复设计、锁后取消与存储不足处理待后续实现验证；Linux GUI 恢复确认路径及非 GUI API 门槛差异登记 GAP-008，对应测试待补；`test_failure_after_create(crash=True)` 验证 `batch.pending` 后 `recover` 而非自动回滚。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-025 标准库明文存储与明文回滚日志的限制（仅标准库）
- **安全属性**：标准库以明文 Markdown 为唯一数据源，并通过未加密摘要发现外部修改；本机有文件系统访问权者可读取明文、回滚日志、临时文件、回收站元数据与内容摘要。该模式不提供静态机密性。
- **Linux 源码路径**：`src/forest/vault/batch.py`、`src/forest/vault/library.py`、`src/forest/vault/trash.py`
- **实际函数或常量**：标准库 Markdown 文件直接落盘；`batch.JOURNAL=".forest-capture.rollback"` 含旧文件明文 base64 与目标 SHA-256；`PlainTrash` 使用 `.forest-trash/<token>/<name>` 与 `days` 文件，`TOKEN`/`Entry` 暴露删除时间、UUID、内容 SHA-256 及原文件名。
- **相关测试名称**：`test_recovery_refuses_unrelated_edit`、`test_atomic_move_failure_preserves_original`、`test_retention`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 说明标准库明文回滚文件须像库本身保护；Android 计划首版不提供明文库，导入到新加密目录/新加密库。
- **已知限制**：明文、备份、临时文件、交换区/系统日志等可能残留；不能宣称本地静态机密性；标准库回滚文件 `LIMIT=128MiB` 仍是大块明文。
- **Android 必须继承的安全目标**：首版不提供明文库，无明文数据库、索引、头像缓存、自动草稿、文件回滚日志；所有持久化内容位于凭据加密区的 `noBackupFilesDir` 密文存储；若需要参考标准库数据语义，仅继承 Markdown 保真与冲突语义，不继承明文落盘。
- **后续待验证事项**：Android 是否完全拒绝打开明文库、导入明文路径如何受控，需按 Android 计划与后续 A03/transfer 任务确认。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`OUT_OF_SCOPE`

#### SP-026 明文临时文件、明文导出与导入暂存残留（标准库/导入器）
- **安全属性**：崩溃可能留下 `.forest-*.tmp`、`people/.forest-capture.rollback`、`.forest-import-*` 明文暂存目录；`export_plain` 输出显式明文目录/文件（0700/0600），拒绝目标位于加密根内；导入暂存目录 0700、文件 0600、`O_EXCL|O_NOFOLLOW`、逐文件同步，全部写完才原子改名，异常清理。
- **Linux 源码路径**：`src/forest/vault/library.py`（`_write_temp`、`atomic_create`）、`src/forest/vault/batch.py`、`src/forest/vault/encrypted.py`（`export_plain`）、`src/forest/vaultcrypt.py`（`_write_new`、`import_library`）
- **实际函数或常量**：`library._write_temp` 可残留 `TMP_PREFIX` 临时文件；`encrypted.PrivateLibrary.export_plain` 权限 `0700/0600` 且检查目标不在加密根，循环中途失败留下空目录或部分明文；`vaultcrypt.import_library` 在目标父目录建 `.forest-import-*` 暂存，逐文件 fsync 后 `os.rename`（rename 后无目录 fsync），异常 `shutil.rmtree`；`vaultcrypt.import_library` 经 `check_destination`、`_allowed`、`_check_members` 校验路径/类型/大小，异常清理。
- **相关测试名称**：`test_imported_files_are_private_and_keep_mtime`、`test_import_never_replaces_a_folder_filled_meanwhile`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_tampered_file_is_rejected`、`test_scan_reads_everything_and_writes_nothing`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求导入仅新建密文库、最终发布前不可见；小样本采用有硬上限的内存验证，全程无明文暂存；超限保留原件并拒绝，禁止跳过认证。
- **已知限制**：崩溃后无自动清理的明文暂存/临时项；`scan` 仅检查 `people/` 下的 `.forest-*.tmp`；`export_plain` 是显式明文导出且非整目录原子发布；`vaultcrypt.import_library` 暂存目录在崩溃时可能残留明文；最终 rename 后无目录 fsync；本轮未读到启动/退出统一清理逻辑（`UNCONFIRMED`）。
- **Android 必须继承的安全目标**：不提供明文导出暂存路径；导入与导出使用受限内存/密文流程，拒绝无限流、伪长度、短写和权限撤销；超限/认证失败保留原数据并拒绝，不跳过认证；失败的外部密文需标记并提示清理。
- **后续待验证事项**：Android 导入验证的峰值内存上限、超大包拒绝行为、导出读回校验与中断残留处理待后续任务测试。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-011、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-027 加密库索引结构验证与路径白名单（加密库特有）
- **安全属性**：加密库认证索引只接受受控结构和路径；锁定后清除密钥与文件映射；拒绝非认证的绝对/反斜杠/NUL/`..`路径、非法对象 ID、非法保留期；加密元数据文件 `vault.meta` 限制索引大小。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`
- **实际函数或常量**：`META=Path("vault.meta")`、`INDEX_LIMIT=32MiB`、`HEADER=len(MAGIC)+16+12+32+16`；`_load_index` 验证 `[files, days]`、`_validate(name)`、oid `[a-f0-9]{32}`、`days in DAYS`；`_validate` 仅允许 `_template.md`、经 `Entry` 校验的 `.forest-trash/<token>/<name>` 或无隐藏组件的 `people/...`；`lock` 清空 `_key/_files`。
- **相关测试名称**：`test_private_round_trip`、`test_encrypted_failed_index`、`test_private_refuses_links_and_nonempty_destination`、`test_locked_and_stale_export_refused`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明认证索引与随机命名密文对象；Android 计划 K03 要求索引上限 32MiB、认证对象和索引互换 ID 或旧头拒收。
- **已知限制**：索引文件名/结构本身可见元数据（大小、修改时间、对象数量）；`lock` 仅丢引用不保证即时内存清零；`resume` 从内存快照凭口令重载，旧会话/快照失效语义依赖于对象使用流程。
- **Android 必须继承的安全目标**：认证索引和对象互相绑定，跨对象替换、旧头、篡改标签/盐必须失败；索引上限 32MiB；不向界面暴露真实路径和裸密钥；锁定清除引用并撤销会话。
- **后续待验证事项**：Android 认证索引边界与锁定后引用释放、进程被杀后的状态重放需后续验证。
- **关联资产编号**：AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-010
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-028 加密库提交顺序、快照一致性与对象生命周期（加密库特有）
- **安全属性**：新增密文对象先以随机对象名落盘并设 0600，再原子提交认证索引；提交在根目录 `flock` 下核对当前 `vault.meta == self._snapshot`；失败不会产生索引指向半写对象；`change_password` 只重封装主密钥，`.enc` 对象不变。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`
- **实际函数或常量**：`_commit` 仅原子替换 `vault.meta`（`0o600`）并核对快照；`_put` 先写随机 `uuid.enc`（`0o600`）再提交索引；`_update` 提交后删除废弃 `.enc`（忽略 `OSError`，未同步删除）；`_wrap` 随机 salt 封装随机 32 字节主密钥；`change_password` 校验当前口令后只重封装密钥；`active_files`/`export_plain` 要求快照未过期。
- **相关测试名称**：`test_commit_failure_never_loses_last_version`、`test_concurrent_writers_and_authentication`、`test_encrypted_failed_index`、`test_private_round_trip`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求提交只替换 `vault.meta`，中断最多留下未被引用密文，不会出现索引指向半写对象；改密重新包裹主密钥并重新认证索引，旧副本不失效。
- **已知限制**：失败/冲突/删除异常或崩溃可留下未引用旧 `.enc`，无自动 GC/修复；删除不保证介质级擦除；`_update` 删除不 `fsync`；`resume` 缓存快照机制未在本次读到强制代次；完整旧目录备份可整体回滚；改密不会使旧备份失效。
- **Android 必须继承的安全目标**：先不可变随机密文对象并同步，再同目录原子替换认证元数据并同步目录；提交前复核基线/快照；失败最多留下未引用密文，不破坏旧版；改密需重包裹并重认证索引；不承诺改密可撤销旧备份；未引用密文需经验证后另行清理。
- **后续待验证事项**：Android 对象 GC/清理时机、介质级删除风险、改密中断恢复与旧备份风险提示待后续设计与验证。
- **关联资产编号**：AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-010、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-029 加密对象认证读取、损坏密文与失效关闭（加密库特有）
- **安全属性**：读取加密对象限长并认证对象上下文/ID，错误口令、密文/索引/META 篡改或截断会失败关闭；回收站恢复重新认证读取并拒绝覆盖；锁定/过期快照拒绝导出。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`
- **实际函数或常量**：`_seal/_open` 使用 `cryptography` AES-GCM 并对 `MAGIC + context` 认证；`_read` 限长 `limit + 28` 并认证 oid 上下文；`trash` 仅在认证索引中把 `people/name` 改为 `.forest-trash/token/name`（同一密文对象）；恢复 `_read` 认证并检查不覆盖；永久删除后删除对象及无主头像；`active_files`/`export_plain` 要求快照未过期。
- **相关测试名称**：`test_private_round_trip`、`test_concurrent_writers_and_authentication`（直接破坏/截断私库密文）、`test_locked_and_stale_export_refused`、`test_recover_conflict`、`test_retention`（`TEST_PRESENT`；`test_wrong_passphrase_is_rejected_and_writes_nothing`/`test_tampered_file_is_rejected` 仅覆盖 RMVAULT1 包，`test_changed_trash_kept` 仅覆盖标准库回收站）
- **文档声明**：Android 计划 K02/K03 要求认证附加数据逐字节复现上下文，禁止跨对象替换；错误口令/篡改失败关闭；锁定后快照与回调失效。
- **已知限制**：恢复加密回收站不重新比对 token 中的内容摘要（依赖认证与不可变对象）；加密回收站磁盘无 `.forest-trash/` 目录（仅索引映射，与 `docs/USER-GUIDE.md` 表述有差异）；对象 ID 互换/旧头重放/盐标签逐字节篡改直接测试未定位；错误分类需避免泄露认证细节（UI 行为另需核验）。
- **Android 必须继承的安全目标**：AES-256-GCM 每次新 nonce、逐字节正确 AAD 上下文；对象/索引认证失败关闭且无部分可见结果；错误口令、篡改与截断不创建新库或泄露内部异常；回收/恢复/永久删除均校验对象归属与认证。
- **后续待验证事项**：Android 加密库错误路径与损坏密文负例矩阵待后续 Q 系列任务；文档中 `.forest-trash` 目录描述需修订或说明差异。
- **关联资产编号**：AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-030 加密库回收站映射、保留期与删除（加密库特有）
- **安全属性**：加密库回收站是认证索引中的路径映射，保持同一密文对象；恢复不覆盖同名；永久删除删除对象及无主头像；保留期受控；删除不泄露明文。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`、`src/forest/vault/trash.py`
- **实际函数或常量**：`trash` 索引映射 `people/name` → `.forest-trash/token/name`；恢复 `_read` 认证并检查不覆盖；永久删除后删除对象及无主头像；`_validate` 校验 `.forest-trash/<token>/<name>` 与 `days in DAYS`。
- **相关测试名称**：`test_private_round_trip`（加密回收站成功路径）、`test_recover_conflict`、`test_retention`（参数化标准/私库）；`test_changed_trash_kept` 仅覆盖标准库回收站（`TEST_PRESENT`）
- **文档声明**：Android 计划 V03/U06 要求回收、恢复与永久删除，重名拒绝覆盖；导出不含回收站、隐藏项；用户应能明确恢复/删除不留明文。
- **已知限制**：磁盘仍保留删除对象字节直至底层介质覆盖；`docs/USER-GUIDE.md` 暗示加密库存在 `.forest-trash/` 目录，与源码仅索引映射不一致；保留期清理调用点未在本次全部读取（`UNCONFIRMED`）。
- **Android 必须继承的安全目标**：回收站与恢复路径受认证索引控制；不覆盖恢复、永久删除需确认、保留期明确；回收/导出不携带不应导出的项目；UI 不得误导存在明文回收站目录。
- **后续待验证事项**：Android 保留期到期清理、存储空间管理和永久删除确认体验待验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-031 明文库回收站不覆盖移动、摘要校验与保留策略（标准库特有）
- **安全属性**：明文库移动到回收站使用不覆盖的原子改名；失败保留原文件且无复制回退；条目记录时间戳/UUID/内容摘要，恢复/永久删除前校验摘要；恢复不覆盖同名；保留策略受控。
- **Linux 源码路径**：`src/forest/vault/trash.py`
- **实际函数或常量**：`PlainTrash` 使用 `.forest-trash/<token>/<name>` 与 `days` 文件（缺省 30）；`Entry`/`TOKEN` 校验时间戳、UUID、内容 SHA-256；`_move` 使用 Linux `renameat2(..., 1=RENAME_NOREPLACE)`，失败即报错且无复制回退；永久删除校验摘要；`expire` 按 `DAYS=(7,30,90,0)`（0=永久）清理。
- **相关测试名称**：`test_atomic_move_failure_preserves_original`、`test_recover_conflict`、`test_retention`、`test_refuse_link`、`test_changed_trash_kept`、`test_reference_survives`（`TEST_PRESENT`）
- **文档声明**：Android 计划 V03 要求回收、恢复与永久删除，重名拒绝覆盖；要求文件写入采用原子、持久化原语，不支持的平台原语应失败关闭。
- **已知限制**：依赖 Linux `renameat2(RENAME_NOREPLACE)`，不支持时直接失败而非降级；回收站 token 暴露删除时间与内容 SHA-256/原文件名；外部程序可绕过锁篡改回收站；`expire` 调用点未全部读取。
- **Android 必须继承的安全目标**：恢复/永久删除不得覆盖现有数据；删除操作原子且失败保留原文件；保留期与摘要校验语义明确；平台不支持安全不覆盖原语时应拒绝该操作，不用不安全复制/覆盖替代。
- **后续待验证事项**：Android 等价“不覆盖原子移动/创建”实现与保留期清理调用路径待后续任务确认。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-032 Markdown 字节级保真、字段校验与未知结构处理（共有）
- **安全属性**：资料与笔记 Markdown 读写保留 BOM、换行、末尾换行、注释、未知字段及原值；编辑只改目标行；UTF-8 失败隔离；未闭合 frontmatter 明确标记；保存前重新解析校验。
- **Linux 源码路径**：`src/forest/vault/frontmatter.py`、`src/forest/vault/check.py`、`src/forest/vault/library.py`
- **实际函数或常量**：`Document` 逐行保留 BOM/CRLF/LF/末尾换行/注释/未知字段；`Document.set` 经 `_verify` 重新解析；`from_bytes` 非 UTF-8 抛 `DecodeError`；未闭合 frontmatter 设 `problem="unclosed"`；`check.run` 检查字节往返、`_field_roundtrips`、日期格式、重复字段；`Library.scan`（非 `check.run`）捕获 `DecodeError`/`FrontmatterError`/`OSError` 隔离坏文件并标记 `has_temporary_files` 但不删除；`check.run` 只捕获 `DecodeError`，未捕获 `FrontmatterError`，且 `path.read_bytes()` 位于 try 外。
- **相关测试名称**：`test_edit_changes_only_edited_lines`、`test_verbatim_field_survives_other_edits`、`test_bad_files_are_reported_not_fatal`、`test_unparseable_note_is_isolated`、`test_scan_reads_everything_and_writes_nothing`（`TEST_PRESENT`）
- **文档声明**：Android 计划 M01/F02 要求资料与笔记共用 Markdown，资料与正文无损往返，未知字段保留，畸形字段/超长文本/重复键/未知结构明确只读或整项拒绝，禁止静默改写。
- **已知限制**：`check.run` 首行使用 `path.read_bytes()` 且位于 try 外（未走 `read_file` 大小/不跟随保护，后续才 `Library.load` 复读），只捕获 `DecodeError` 不捕获 `FrontmatterError`，且仅覆盖顶层明文 `people/*.md`、不检查加密库；`test_bad_files_are_reported_not_fatal`/`test_unparseable_note_is_isolated`/`test_scan_reads_everything_and_writes_nothing` 实际验证 `Library.scan`，未定位 `check.run` 专用测试；标准库的明文损坏风险仍存在。
- **Android 必须继承的安全目标**：资料/笔记无损往返与未知字段保真；限制深度、别名、字节和处理时间；畸形字段、重复键、复杂/未知结构明确只读或整项拒绝，禁止静默改写；解析器不得接触未认证流。
- **后续待验证事项**：Android Markdown 解析边界、复杂 YAML/重复键/大文档负例与 Linux 基准互验待后续任务；`check.run` 缺口及 `FrontmatterError` 直接测试待补（`UNCONFIRMED`）。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-033 只读一致性检查的当前覆盖与限制（标准库）
- **安全属性**：存在只读一致性检查，检查字节往返、字段往返、日期格式、重复字段；`Library.scan` 另行隔离损坏笔记并标记临时文件但不删除；Android 校验须覆盖密文对象、索引引用与快照，不得半开。
- **Linux 源码路径**：`src/forest/vault/check.py`、`src/forest/vault/library.py`
- **实际函数或常量**：`check.run` 逐项只读检查；首行 `path.read_bytes()` 位于 try 外且未走 `read_file` 大小/软链接保护；后续 `Library.load` 复读；`check.run` 只捕获 `DecodeError`、不捕获 `FrontmatterError`；`Library.scan` 捕获三种异常并标记 `has_temporary_files`。
- **相关测试名称**：`test_bad_files_are_reported_not_fatal`、`test_unparseable_note_is_isolated`、`test_scan_reads_everything_and_writes_nothing`（均验证 `Library.scan`，`TEST_PRESENT`；未定位 `check.run` 专用测试）
- **文档声明**：Android 计划 V01/V02 要求创建、打开、校验私库，缺对象或索引无效不得半开；中断重开只见完整旧版或新版。
- **已知限制**：`check.run` 只覆盖顶层明文 `people/*.md`，不检查加密库，首行读取缺少大小/不跟随保护，且不捕获 `FrontmatterError`；不覆盖所有跨对象与导入导出一致性；不能把 `scan` 的坏文件隔离算作 `check.run` 保证。
- **Android 必须继承的安全目标**：打开/校验必须覆盖密文对象、索引、引用完整性与快照版本；缺对象/无效索引/损坏密文必须失败关闭，不得半开；一致性检查不得修改数据或静默清除残留。
- **后续待验证事项**：Android 全库校验范围、损坏定位与错误码、超大库性能待后续任务验证。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-010
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-034 加密导出/导入的成员过滤、目标检查与权限（加密库特有）
- **安全属性**：导出/导入校验目的地与归档成员，只允许规定文件和目录；拒绝绝对路径、`..`、链接/设备等；导入失败不覆盖目标、不产生可见半成品；输出文件私有权限。
- **Linux 源码路径**：`src/forest/vault/encrypted.py`、`src/forest/vaultcrypt.py`
- **实际函数或常量**：`collect` 跳过隐藏文件/软链接/非普通文件（`.forest-*` 临时文件静默跳过，不计入 `skipped`）；`export_library`/`export_private` 内存打包加密，`_write_new` 同目录 0600 临时文件写密文；`import_library` 经 `check_destination`、`_allowed`、`_check_members` 校验路径/类型/大小，`inspect` 仅内存解密；`test_hidden_files_and_symlinks_are_skipped_and_reported` 体现过滤行为。
- **相关测试名称**：`test_round_trip_restores_template_and_people`、`test_import_never_replaces_a_folder_filled_meanwhile`、`test_imported_files_are_private_and_keep_mtime`、`test_export_file_is_private`、`test_hidden_files_and_symlinks_are_skipped_and_reported`、`test_header_holds_no_names_and_every_export_differs`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_tampered_file_is_rejected`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划 I01–I05 要求头仅含版本/KDF/salt/nonce、头认证；只允许 `_template.md` 和 `people/...` 普通文件目录；拒绝绝对路径、`..`、链接、设备、重复项；导入验证全部成员后创建新密文库最后发布；导出独立口令并读回/解密/核对成员与摘要才成功；不含回收站、隐藏项、`ai/`、`tools/`，显示范围和跳过数。
- **已知限制**：`docs/USER-GUIDE.md` 称导出报告跳过的隐藏/软链接，但 `collect` 对 `.forest-*` 临时文件直接跳过且不计入 `skipped`；`vaultcrypt._allowed/_check_members` 未显式拒绝 `people/` 下隐藏归档成员，现有 `test_unexpected_archive_entries_are_refused` 未覆盖隐藏成员，Android 必须按计划补校验与负例；`export_library`/`import_library` 在内存中打包/暂存，受 Python 内存与 `512 MiB`/`1 GiB`/`10 万` 上限约束；`.forest-import-*` 崩溃残留明文；`import_library` 最终 rename 后无目录 fsync；`test_header_holds_no_names_and_every_export_differs` 只说明导出差异，不证明头认证内部实现（密码学见 SP-002/SP-007）。
- **Android 必须继承的安全目标**：首版仅加密导出/导入；严格成员白名单与类型校验、上限与提前拒绝、未认证流不得进入 gzip/tar；导出独立口令、不自动包含排除项；读回解密核对成功后才显示完成；不将明文暂存带入 Android；源库永不删除；交接用户明确选择的单个密文文档。
- **后续待验证事项**：Android 归档解析、资源上限、导出目的地提供方与读回验证待 I/Q 系列任务；文档跳过计数与临时文件口径需澄清。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-011、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-035 平台文件系统原语依赖与失败关闭
- **安全属性**：安全依赖 `flock`、硬链接、`renameat2(RENAME_NOREPLACE)`、目录 `fsync`、`O_NOFOLLOW` 等 Linux 文件系统能力；不支持时回收站等路径失败，不以不安全复制回退。
- **Linux 源码路径**：`src/forest/vault/library.py`（`atomic_create`、`_fsync_dir`）、`src/forest/vault/trash.py`、`src/forest/vault/encrypted.py`、`src/forest/vaultcrypt.py`（`_write_new`、`import_library`）
- **实际函数或常量**：`library.atomic_create` 使用 `os.link`；`library._fsync_dir` 目录同步；`trash._move` 使用 `renameat2(..., 1=RENAME_NOREPLACE)` 无回退；`batch.save`/`PrivateLibrary._commit` 使用 `flock`；`vaultcrypt._write_new` 为兼容 FAT/exFAT 使用 mkstemp+fsync+replace（无硬链接/chmod，并有 `lexists` 竞态）；`import_library` 最终 rename 后无目录 fsync。
- **相关测试名称**：`test_atomic_move_failure_preserves_original`、`test_atomic_create_never_overwrites`、`test_concurrent_writers_and_authentication`（`TEST_PRESENT`）
- **文档声明**：Android 计划 V01/V02 要求独占锁、同步、原子提交，双写竞争与断电只留完整版本；若无法保证新建不覆盖及读回，相关文件交接不支持。
- **已知限制**：不同 Linux 文件系统/挂载（网络盘、FUSE 等）可能不支持部分原语或语义不同；`flock` 对协作外程序无效；目录 fsync 后异常原子性边界见 SP-022；Android 文件系统与系统服务能否等强实现尚待验证。
- **Android 必须继承的安全目标**：逐项验证目标设备文件系统与 API 的原子重命名、不覆盖创建、目录持久化、权限/隔离与并发控制；无法提供等强保证的路径必须失败关闭或排除支持，不得仅靠“普通文件复制+改名”宣称原子安全。
- **后续待验证事项**：Android 厂商/文件系统差异、备份/迁移环境、进程被杀与掉电行为未确认；`UNCONFIRMED`。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

### 2.4 应用进程与隐私

#### SP-041 核心转储关闭与进程不可转储保护
- **安全属性**：启动并读取资料前关闭核心转储并设置进程不可转储；失败时提示但不阻止启动；另检查 Yama ptrace 限制，作为同账户进程调试防护的主机前提说明。
- **Linux 源码路径**：`src/forest/harden.py`、`src/forest/__main__.py`
- **实际函数或常量**：`disable_core_dumps()` 设置 `RLIMIT_CORE=(0,0)`、`prctl(PR_SET_DUMPABLE, 0)` 并以 `PR_GET_DUMPABLE` 复核，失败 best-effort 返回布尔值；常量 `PR_SET_DUMPABLE=4`、`PR_GET_DUMPABLE=3`；`ptrace_restricted()` 读取 `/proc/sys/kernel/yama/ptrace_scope >= 1`；`__main__.main()` 在读取笔记前调用，失败或 Yama 未限制时 `win.notify` 警告。
- **相关测试名称**：`test_harden_disables_core_dumps`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明启动关闭核心转储和 `PR_SET_DUMPABLE=0`，失败时状态栏提示；Android 计划要求 release 不可调试、无诊断上传，核查转储、调试附加、异常与原生崩溃，无法证明与 Linux 防转储/内存隔离等强时 G1 停止。
- **已知限制**：保护失败仅警告不阻止启动；`PR_SET_DUMPABLE` 经 `exec` 会复位，依赖新进程重新设置；Yama 只是主机检查，不修改系统策略；源码测试仅验证子进程返回值与 `RLIMIT_CORE`，未验证 systemd-coredump、真实 core 文件生成或真实 ptrace/`/proc/<pid>/mem` 阻断。
- **Android 必须继承的目标**：release 不可调试；禁止诊断上传；验证系统崩溃报告/转储/日志不含笔记、人名、路径、口令或唯一标记；平台无法保证时停止发布而非只剩声明。
- **后续待验证事项**：内核/`systemd-coredump` 与实际转储内容待验证；Android 各厂商系统崩溃收集、调试器附加与原生崩溃行为待真机验证（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-042 异常钩子与 Qt 诊断消息抑制
- **安全属性**：Python 未捕获异常、不可抛出异常与线程异常不输出原文，Qt 诊断消息被抑制；避免异常回溯把输入、路径或正文写入终端/系统日志。
- **Linux 源码路径**：`src/forest/harden.py`
- **实际函数或常量**：`private_diagnostics()` 替换 `sys.excepthook`、`sys.unraisablehook`、`threading.excepthook`，固定输出 `"forest: unexpected error (details omitted)"`；`qInstallMessageHandler(lambda *_: None)` 吞掉 Qt 消息。
- **相关测试名称**：`test_desktop_diagnostics_do_not_log_inputs`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求异常不泄露敏感信息；日志禁止异常原文；失败时检查系统报告与日志。
- **已知限制**：仅覆盖已挂钩入口；原生扩展/C 库直接写 stderr/stdout、崩溃处理器、其他日志库或调试输出是否绕过未验证；错误对话框若直接展示异常对象文本仍需单独审查；完全吞掉 Qt 消息也可能降低可诊断性，不能作为泄露证明。
- **Android 必须继承的安全目标**：新增错误接口只返回封闭错误码，不向 UI/日志传播原始异常；捕获 Python 类异常的经验不直接移植，但 Android 必须验证异常、原生崩溃、系统报告与调试输出均无敏感数据。
- **后续待验证事项**：Android 异常/崩溃报告脱敏与生产符号化流程待 S04/Q04；Qt 外部输出路径待补充检查。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-012、AS-013、AS-014、AS-015、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-043 固定事件白名单日志、最小字段与轮转权限
- **安全属性**：日志只允许预定义事件名及受限字符短值，不记录正文、人名、路径、异常原文或自由文本；文件权限 0600，目录 0700，限定 256 KiB 并轮转；`OSError` 写入失败被吞掉，但未知事件或不安全短值会抛 `ValueError`。
- **Linux 源码路径**：`src/forest/safelog.py`
- **实际函数或常量**：`event()` 仅允许在 `EVENTS` 中的事件；`_SAFE_VALUE=^[A-Za-z0-9_.:+-]{0,64}$` 限制短值但**不校验字段名白名单**；写入本地时间、事件和排序字段；`MAX_BYTES=256*1024` 超限 `os.replace` 为 `.log.1`；`os.open(..., 0o600)`、目录 `mkdir(mode=0o700)`，仅忽略 `OSError`。
- **相关测试名称**：`test_safelog`、`test_assistant_not_in_notes_and_log`（`TEST_PRESENT`；`test_crash_shows_reason_and_copies_log` 证明复制日志可含模型原始错误行，未证明无剪贴板留存）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明日志只记事件名和后端/退出码等短值，记录函数拒绝其他内容；Android 计划要求日志仅固定事件码，禁止路径、人名、计数关联标识、异常原文、请求体，故意触发失败检查系统报告。
- **已知限制**：`os.open` 未使用不跟随符号链接标志，会跟随已有路径且不重设已有文件权限；父目录 `mode=0o700` 受 umask 影响且已存在目录权限不回改；字段名无白名单，若调用方编码关联信息，字符白名单无法识别语义关联；模型日志示例 `notes=N` 计数需按 Android 禁止计数关联标识口径裁决；未确认所有系统/后端日志均经此入口；日志不记录不等于崩溃/系统日志不泄露；崩溃日志复制可含原始模型错误行且 KDE 剪贴板 hint 不阻止外部管理器留存。
- **Android 必须继承的安全目标**：日志仅固定事件码及独立验证不会关联身份/库的有限枚举；禁止路径、人名、计数关联标识、请求体、异常原文；日志与诊断不可备份、不可外部共享，文件/系统日志权限最小化；验证唯一标记不出现在报告。
- **后续待验证事项**：Android 系统 logcat、崩溃收集、厂商诊断与日志权限实际行为待真机验证；Linux 既有日志路径权限与符号链接场景待核查（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-010、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-044 设置白名单、类型范围校验与私有权限
- **安全属性**：设置文件仅接受白名单键及类型/范围值，异常/坏内容回退；原子写入 0600，父目录 0700；不包含正文、人名或联系人笔记内容（但保存库路径/最近库/模型文件名等偏好路径）。
- **Linux 源码路径**：`src/forest/settings.py`、`src/forest/paths.py`
- **实际函数或常量**：`Settings` 字段限 `library/recent_libraries/due_days/model/backend/ctx/kv_q8/server_path/draft_language/chinese_font/ui_language`；`MAX_RECENT=8`；`load()` 校验类型/范围/白名单（`draft_language` 为经 `clean_language` 校验的字符串而非封闭枚举）；`save()` 经 `atomic_replace`/`atomic_create` 写 `0o600`，父目录 `mode=0o700`。
- **相关测试名称**：`test_settings_roundtrip`、`test_settings_bad_content_falls_back`、`test_model_settings`、`test_draft_language_setting`、`test_settings_store_only_paths`、`test_ui_language_setting_is_checked_on_load`、`test_chinese_font_setting_is_checked_on_load`（`TEST_PRESENT`；`test_settings_store_only_paths` 只断言若干固定词不出现，非完整敏感字段证明）
- **文档声明**：`docs/SECURITY-MODEL.md` 称设置只有 `~/.config/forest/settings.json` 一个 0600 文件，只含库路径、最近打开的库和偏好选项，“没有人名、文件名或正文”。
- **已知限制**：源码实际保存库路径、最近库路径、模型文件名 `model`、`server_path` 与 `draft_language`；父目录 `mode` 仍受 umask 与已存在目录权限影响；路径本身在 `docs/SECURITY-MODEL.md` 加密库保护范围中被列为可见元数据；没有联系人笔记文件名/正文不等于设置无敏感关联。该点存在文档与源码表述差异（GAP-005/008）。
- **Android 必须继承的安全目标**：设置不保存口令、密钥、人名、正文或敏感业务内容；如保存路径/偏好须私有存储、无备份、权限受限且不泄露到日志；库/会话路径和模型配置暴露风险须按 Android 沙箱重新评估。
- **后续待验证事项**：Android 设置存储位置、备份排除、设备迁移与多用户隔离待 S01/S04；模型/路径偏好是否首版存在待后续任务。
- **关联资产编号**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-010、AS-012、AS-014、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-045 闲置自动锁定、屏幕保护信号与输入事件重置
- **安全属性**：加密库支持 10 分钟闲置计时与屏幕保护 `ActiveChanged` 锁定信号；键鼠/滚轮/触摸/鼠标移动活动重置计时；非加密库不启用闲置锁。
- **Linux 源码路径**：`src/forest/gui/storage.py`
- **实际函数或常量**：`IdleLock.timer` 单次 `10*60*1000` ms；`arm()` 仅加密库启用；事件过滤重置 `KeyPress/MouseButtonPress/Wheel/TouchBegin/MouseMove`；DBus `org.freedesktop.ScreenSaver`/`org.gnome.ScreenSaver` 的 `ActiveChanged` 尝试调用锁定处理。
- **相关测试名称**：`test_lock_dialog_real`、`test_locked_and_stale_export_refused`（`TEST_PRESENT`）
- **文档声明**：Android 计划要求手动、锁屏、离开前台、换库或闲置至多 10 分钟即锁；恢复必经重新认证；锁后 TalkBack 不读旧节点。
- **已知限制**：DBus 屏幕保护信号连接与槽是否真实触发未在源码测试中确认（测试仅直接调用 `idle_lock.screen(True)` 或手工触发 timer）；Linux 源码仅见空闲计时与 ScreenSaver 信号，未确认最小化/失焦/窗口切换是否触发锁定；程序暂停/系统休眠期间计时行为未验证；非加密库闲置锁不启用（Android 首版无明文库）。
- **Android 必须继承的目标**：支持手动、锁屏、离开前台、换库与闲置至多 10 分钟锁定；进入后台立即遮盖敏感内容并锁会话；恢复必须重新认证；回到前台不得闪现旧数据。
- **后续待验证事项**：Android 生命周期、多窗口/分屏、系统时钟变更、休眠恢复和辅助服务下的自动锁行为待 S02/S03 真机验证；Linux 屏保信号实际触发待验证（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-046 主动锁定与锁定顺序、密码重认证
- **安全属性**：提供菜单与 `Ctrl+L` 主动锁定；锁定停止扫描/清速记、锁库并丢弃密钥引用、隐藏顶层窗口、重置助手、停止模型并等待退出；只有重新输入口令 `resume(secret)` 成功后才恢复。
- **Linux 源码路径**：`src/forest/gui/storage.py`、`src/forest/gui/main_window.py`、`src/forest/vault/encrypted.py`
- **实际函数或常量**：菜单 `private_actions[0]` 绑定 `Ctrl+L` 与 `idle_lock.lock`；`IdleLock.lock()` 停 `_rescan_timer`、`capture_page.reset()`、`lib.lock()`、隐藏顶层窗口、`assistant_page.reset()`、`models.stop(wait=True)`；取消路径确认退出 `QApplication.exit(0)`，`lib.resume(secret)` 成功才恢复；`PrivateLibrary.lock()` 置 `_key=None`、`_files={}`，`resume()` 从 `_snapshot` 重新解锁。
- **相关测试名称**：`test_lock_dialog_real`、`test_private_round_trip`、`test_locked_and_stale_export_refused`、`test_private_gui`（`TEST_PRESENT`；`test_lock_dialog_real` 仅证明弹窗相关隐藏，不证明首帧/合成器无残影）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求先遮盖并撤销会话，再取消任务、清视图与敏感引用、停止敏感工作进程；恢复必经重新认证；锁与提交串行裁决。
- **已知限制**：源码顺序先清速记/锁库再隐藏窗口，是否可能闪现遮挡前旧画面未证明；仅清密钥引用不等于 Qt/Python 内存、编辑器未保存文本、预览/头像缓存即时清零；`resume` 从锁定前缓存快照重载而非重新读取/认证磁盘版本，快照与磁盘并发变更语义需确认；`storage.py` 锁定对话框使用 `QInputDialog.getText` 而非专用敏感输入控件（见 SP-048、SP-049）。
- **Android 必须继承的安全目标**：敏感窗口首帧前遮盖并撤销会话；手动/生命周期锁定先隐藏内容，再取消任务、清视图/内存引用、终止敏感工作进程；恢复必须重新认证；锁后旧回调/旧提交不得发布；不宣称内存即时彻底擦除。
- **后续待验证事项**：Android 锁与提交串行裁决、进程重建/旋转、快速切后台和 TalkBack 读旧节点的实际行为待真机验证；Linux 锁定时序画面泄露未验证（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-047 切换资料库、关闭窗口与退出时停模型/清速记
- **安全属性**：切换资料库时旧加密库先锁定并停止模型，重置助手/头像/预览；关闭窗口在确认未保存后清速记、关闭闲置锁、锁定加密库并停模型。
- **Linux 源码路径**：`src/forest/gui/main_window.py`、`src/forest/gui/storage.py`
- **实际函数或常量**：`activate_library()` 仅当旧库为加密库且为新对象时执行 `library.lock()` + `models.stop(wait=True)`；切库/加密边界条件性 `assistant_page.reset()`、`avatars.reset(lib)`、`preview.show_markdown("", None)`、`idle_lock.arm(lib.encrypted)`；`closeEvent()` 确认未保存后执行 `capture_page.reset()`、`idle_lock.arm(False)`、加密库 `library.lock()`、`models.stop(wait=True)`，未显式调用 `assistant_page.reset()`/`assistant.stop()`清理助手历史/答案。
- **相关测试名称**：`test_assistant_forgets_on_library_switch`、`test_capture_conflict_and_switch`、`test_capture_cancel_failure_and_close`、`test_ui_language_restart_now_closes_like_quit`、`test_ui_language_restart_waits_for_unsaved_changes`（`TEST_PRESENT`；未定位关闭时助手在途/历史清理独立测试）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明换库、退出与重启先问未保存修改、锁加密库、停模型并等其退出；Android 计划要求换库/离开前台/退出撤销会话，不允许旧任务结果串库可见。
- **已知限制**：仅离开“旧加密库”时才 `models.stop`；标准库之间或标准库→加密库切换仅 `assistant_page.reset()` 取消请求，`llama-server` 未必停止；切库时仅在根目录或加密状态变化时重置助手，旧 QPixmap 可能被 Qt 持有；编辑器未保存文本在锁定后仍保留（未立即清除）；`closeEvent` 不显式清空助手 `_history/_answer`；关闭窗口前确认框与锁定顺序可能导致未保存内容滞留视图中。
- **Android 必须继承的安全目标**：任何换库、锁屏、离开前台、关闭/退出路径均先撤销会话并遮盖，取消在途任务、清视图引用、终止敏感工作进程；旧资料库/旧会话回调不得串库显示或提交；未保存明文输入随锁丢弃且不写明文草稿（产品体验需后续批准）。
- **后续待验证事项**：Android 进程被杀、最近任务、返回手势、配置变更与多窗口下的换库/退出清理待 S02/J 系列真机验证；Linux 跨标准库切换模型停止差异需复核。
- **关联资产编号**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-048 口令输入控件、剪贴板/内存敏感引用处理
- **安全属性**：专用建库/改密/解锁口令输入使用密码模式并启用敏感输入法提示（禁止预测/学习/隐藏文本）与禁右键菜单，关闭对话框清空输入控件；导出/导入只在局部保存口令引用并在结束后丢弃；锁定库清空密钥/文件映射引用。
- **Linux 源码路径**：`src/forest/gui/vault_dialogs.py`、`src/forest/gui/main_window.py`、`src/forest/vault/encrypted.py`、`src/forest/gui/storage.py`
- **实际函数或常量**：`vault_dialogs._password_field()` 使用 Password 模式与 `ImhSensitiveData|ImhNoPredictiveText|ImhHiddenText`，禁用上下文菜单；`_PassphraseDialog.done()` 调用 `clear()`；`main_window.action_export`/`action_import` 将 `passphrase=r=None` 丢弃引用；`PrivateLibrary.lock()` 置 `_key=None`、清空 `_files`。
- **相关测试名称**：`test_export_dialog_checks_the_passphrase`、`test_import_then_open`、`test_private_round_trip`、`test_lock_dialog_real`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 说明口令只存在于对话框、关闭时清空、不写日志或设置，并明确 Python 不能保证内存字符串立即抹掉；Android 计划要求口令受控输入并审查输入法/浮层/辅助服务，禁止自动填充、个性化学习、敏感 saved state；不承诺运行时内存即时彻底擦除。
- **已知限制**：`storage.password()` 使用 `QInputDialog.getText`，未设置 `vault_dialogs` 的敏感输入法提示/禁菜单；Python 字符串/密钥、编辑器未保存文本、UI/渲染缓存不保证即时清零，无 `mlock` 或显式清零；剪贴板/输入法/无障碍服务可能读取输入或留存；锁定只丢引用。
- **Android 必须继承的安全目标**：口令使用受控输入并避免自动填充/学习/复制/敏感状态持久化；审查 IME、浮层、辅助服务与无障碍；锁定/切后台清视图与引用；不得宣称运行时内存即时彻底擦除；输入法/辅助服务按威胁模型假定可信但需版本与设备范围验证。
- **后续待验证事项**：Android IME、剪贴板、自动填充、键盘历史、截图/录屏、无障碍和进程重建中口令残留待 S03/S04 真机验证（`UNCONFIRMED`）；Linux `storage.password()` 输入法提示不一致需修复/复核。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-012、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-049 语言切换与重启：同进程 `exec`、关闭额外 FD、无 shell
- **安全属性**：需要重启时先走完整关闭流程（确认未保存、锁加密库、停模型并等待），取消则不重启；确定启动命令后不经过 shell，将当前进程 `exec` 替换为同一 Python/参数/环境且去掉库路径；关闭 fd>2，重置部分信号，失败保留原进程并提示；进程号不变，避免把旧内存密钥带入新进程。
- **Linux 源码路径**：`src/forest/relaunch.py`、`src/forest/gui/main_window.py`、`src/forest/__main__.py`
- **实际函数或常量**：`relaunch.command()` 校验绝对路径、可执行文件、`orig_argv`/`sys.argv` 一致性并去掉库参数；`restart()` flush stdio、`_close_on_exec()` 对所有 fd>2 `set_inheritable(False)`、恢复 `SIGPIPE`/`SIGXFSZ` 默认、清空信号掩码、`os.execv`；失败恢复信号后抛 `OSError`，`__main__` 提示失败。
- **相关测试名称**：`test_unsure_means_none`、`test_restart_replaces_the_process_and_passes_nothing_on`、`test_restart_keeps_the_process_id`、`test_restart_failure_leaves_this_process_as_it_was`、`test_ui_language_restart_now_closes_like_quit`、`test_ui_language_restart_waits_for_unsaved_changes`、`test_ui_language_without_a_restart_command`、`test_ui_language_not_saved_means_no_restart`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 说明重启不经过 shell、不加参数/环境变量、关闭 fd>2、保持 PID 与 Flatpak/AppImage 上下文。
- **已知限制**：`exec` 替换地址空间不等于内存清零；仍保留环境变量与 stdio fd 0/1/2；仅重置 `SIGPIPE`、`SIGXFSZ` 和信号掩码，其他继承状态未全面重置；`_close_on_exec()` 对 `set_inheritable` 的 `OSError` 一律吞掉；`/proc`、`/bin/sh` 相关重启测试带 skipif；若命令行无法确定则提示手动重开。
- **Android 必须继承的安全目标**：锁后重启/进程重建前不得读取资料库；严禁通过不安全 shell/Intent 重新打开旧会话；旧进程密钥、笔记和解密引用不得带入新会话；必须重新认证。
- **后续待验证事项**：Android 无对应 `exec` 机制，进程重启/杀进程/配置变更后的重新认证与数据残留待 S02/S03 验证；Linux 继承环境/stdio 暴露面按桌面模型评估。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-010、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-050 头像/附件首版无损保留、解码门禁与库内安全存储
- **安全属性**：Android 首版必须无损保留合法已有头像、附件及其未改动字节；导入、导出、显示不得自动重绘、重新编码、删除元数据或改变已有头像/附件内容，未改字节逐字节一致。已有图片安全解码未经独立验收时仅显示姓名首字，不得使用未经批准的系统或第三方解码路径；禁止明文缩略图缓存，禁止头像/附件进入模型。用户新选头像、裁剪、重绘、去元数据及编码属于 P5 X06，不进入首版构建；Linux 现有首字节识别/尺寸限制/库内读取规则作为基线参考。
- **Linux 源码路径**：`src/forest/gui/avatars.py`、`src/forest/vault/avatar.py`、`src/forest/vault/library.py`、`src/forest/vault/files.py`
- **实际函数或常量**：Linux 基线：`avatars.sniff()` 按首字节选 PNG/JPEG/WebP；`decode()` `setAutoDetectImageFormat(False)`，解码前检查尺寸/像素；`SOURCE_MAX_BYTES=40MiB`、`SOURCE_MAX_PIXELS=40_000_000`、`SOURCE_MAX_SIDE=20_000`；`read_source()` 用 `O_RDONLY|O_NONBLOCK|O_CLOEXEC` + `fstat` 要求普通文件；`AvatarStore.image()` 使用 `STORED_MAX_PIXELS=1024*1024`；`vault/avatar.py` `MAX_AVATAR_BYTES=512*1024`、`JPEG_MAGIC`、`check_data`；库内读取 `O_NOFOLLOW`，失败回退首字；`library.py` `set_avatar`/`read_avatar`/`remove_avatar`。Android 首版无损保留与解码门禁尚无实现；Linux 重绘行为不是 Android 首版自动处理规则。
- **相关测试名称**：Linux 相关 `TEST_PRESENT`：`test_photo_becomes_a_clean_small_jpeg`、`test_png_with_text_and_transparency`、`test_large_photos_are_shrunk_for_cropping`、`test_unusable_files`、`test_size_limits`、`test_huge_declared_size_is_refused_before_decoding`、`test_store_falls_back_for_bad_pictures`、`test_set_and_remove_from_the_person_page`、`test_cancel_and_bad_pictures_change_nothing`、`test_links_are_never_followed`（库内链接）；这些不证明 Android 首版无损保留或解码验收，Android 验证 `NOT_RUN`。
- **文档声明**：`docs/SECURITY-MODEL.md` 只作 Linux 基线；AR-010 正式决定：首版必须无损保留合法已有头像、附件及未改动字节，导入/导出/显示不得自动重绘、重编码、删除元数据或改变内容；已有图片安全解码未经独立验收时仅显示姓名首字，不得使用未经批准平台或第三方解码路径；禁止明文缩略图缓存、禁止进模型；新头像选择/裁剪/重绘/去元数据/编码属 P5 X06，不提前进入首版构建。
- **已知限制**：Android 尚无实现/测试；不得把 Linux 自动重绘或 Qt 解码路径当首版保证。Linux `read_source()` 允许用户选中的符号链接（目标须普通文件），库内读取严格 `O_NOFOLLOW`；`test_links_are_never_followed` 只测库内链接；WebP 依赖 Qt 插件；图像解码器漏洞、源图系统缓存/缩略图提供方留存不在应用控制内；首版显示能力若未经独立解码验收只能回退姓名首字。
- **Android 必须继承的安全目标**：首版合法已有头像、附件及未改动字节无损保留，导入/导出/显示不做自动重绘/重编码/删元数据/转换；任何静默损坏、丢失、转换或明文泄露均阻断发布。安全解码未经独立验收时禁用图片显示、只显示姓名首字，不得启用未经批准的系统或第三方解码路径；禁止明文缩略图缓存/原图外泄/模型输入；库内严格限长、认证与不跟随链接；P5 X06 新头像路径不提前进入首版，未来单独验收。
- **后续待验证事项**：Android 首版已有头像/附件导入、导出、显示往返的逐字节/摘要与无明文缓存扫描；解码器独立安全验收前保持首字回退；P5 X06 新头像单独验收；上述 Android 项全部 `NOT_RUN`，Linux 仅 `TEST_PRESENT`。
- **关联资产编号**：AS-005、AS-006、AS-008、AS-004
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-051 用户新选头像裁剪、重绘去元数据与 256×256 JPEG（P5 X06，首版排除）
- **安全属性**：用户新选头像的来源校验、裁剪、重绘为 256×256 JPEG 并去除 EXIF/GPS/时间/注释/色彩配置/原文件其他字节、编码后校验，属于 P5 X06 未来可选能力；不得提前进入首版构建，不得自动应用于首版已有头像/附件。首版既有头像/附件必须按 SP-050 无损保留，且不因 X06 尚未启用而被阻断。
- **Linux 源码路径**：`src/forest/gui/avatars.py`（仅 Linux 现状基线；Android X06 尚无实现）
- **实际函数或常量**：Linux `load_source()` 支持 EXIF 方向并缩至 `WORK_SIDE=2048`；`render()` 新建 256×256 `RGB32` 白底画布；`encode()` 新建 `QImage` 去除文本键/ICC，以 `QUALITY=88` 存 JPEG 并调用 `store.check_data()`。这些是 Linux 既有行为，不是 Android 首版行为；Android X06 待独立实现/验收。
- **相关测试名称**：Linux `TEST_PRESENT`：`test_photo_becomes_a_clean_small_jpeg`、`test_png_with_text_and_transparency`、`test_cancel_and_bad_pictures_change_nothing`；Android X06/首版无损保留验证均为 `NOT_RUN`。
- **文档声明**：`docs/SECURITY-MODEL.md` 声明 Linux 裁剪/重绘/固定 256×256 JPEG/去元数据基线；Android 计划 X06 与 AR-010 将用户新选头像、裁剪、重绘、去元数据及编码限定为 P5 未来能力，不提前进入首版构建。
- **已知限制**：Android X06 无实现/测试；Linux 元数据去除依赖重绘+Qt 编码器，未验证所有平台后端；首版不进行任何自动重绘或编码处理已有头像/附件，避免静默改变/损坏；透明图白底合成、源照片留在用户源位置等仅属未来 X06 设计考量。
- **Android 必须继承的安全目标**：X06 仅在 P5 独立评审批准后考虑；首版构建不得包含 X06 新头像选择/裁剪/重绘/去元数据/编码路径，也不得将已有头像/附件送入该路径；X06 失败或未启用不影响首版已有头像/附件无损保留功能，但首版若因导入/导出/显示自动重绘/重编码导致静默损坏、丢失、转换或明文泄露则阻断发布。
- **后续待验证事项**：未来 X06 独立安全评审/编码器元数据剥离逐字节测试/源文件隐私提示均待后续，当前 `NOT_RUN`/`UNCONFIRMED`；首版仅验证已有头像/附件无损保留与解码未验收回退。
- **关联资产编号**：AS-005、AS-008
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-052 不可信 Markdown 预览：无 HTML、无远程加载与本地资源边界
- **安全属性**：预览和回答视图不嵌入浏览器引擎、不渲染 HTML；Markdown 受限方言呈现，图片资源只能为本地相对路径、限制大小/像素，失败返回透明占位图；不自动加载远程资源或执行脚本。
- **Linux 源码路径**：`src/forest/gui/preview.py`、`src/forest/gui/answer_view.py`
- **实际函数或常量**：`SafeBrowser` 初始化 `setOpenLinks(False)`、`setOpenExternalLinks(False)`；`show_markdown()` 每次新建 `QTextDocument`，使用 `MarkdownNoHTML|MarkdownDialectGitHub` 并设本地 `baseUrl`；`loadResource()` 仅处理图片资源，要求本地、无 authority、`relative_to(_root)`，读取上限 `8*1024*1024`，`decode(data, 12_000_000)` 失败记 `blocked` 并返回 1×1 透明图；`AnswerView` 无 root，所有图片空白。
- **相关测试名称**：`test_preview_links_ask_and_remote_images_blocked`、`test_untrusted_text_and_resources`、`test_editor_preview_toggle`（笔记预览）；`test_html_is_text_and_nothing_is_loaded`、`test_links_ask_first_and_only_web_or_mail`（属于 `AnswerView` 模型输出，不是笔记 `SafeBrowser` 预览）（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 称预览使用 `QTextBrowser`、不带浏览器引擎、不渲染内嵌 HTML；Android 计划要求纯文本或受限原生 Markdown，禁 HTML、远程资源、可执行链接和任意 YAML 类型构造，限制深度/别名/字节/处理时间。
- **已知限制**：依赖 Qt/QTextDocument Markdown 解析器与图像解码器安全性；本地相对路径解析边界需持续防范；预览解码可能消耗内存且未验证所有异常 Markdown 资源组合；无浏览器引擎不等于文本解析器无漏洞。
- **Android 必须继承的安全目标**：首版用户内容仅纯文本或受限原生 Markdown，禁止 WebView/HTML/远程资源/可执行链接/自动外链；限制深度、别名、字节和处理时间；畸形结构明确只读或整项拒绝，不静默改写。
- **后续待验证事项**：Android 原生 Markdown 渲染器的 HTML/URL/资源/异常解析负例，以及 200% 字体/无障碍边界待后续任务验证（`UNCONFIRMED`）。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-012、AS-013
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-053 外链确认与协议白名单（仅 http/https/mailto）
- **安全属性**：Markdown/模型输出中的链接不自动打开；用户确认前显示目标主机与 URL；仅允许无用户信息的带主机 `http`/`https` 或无非空路径 authority 的 `mailto`，拒绝其他协议并经过可替换 opener。
- **Linux 源码路径**：`src/forest/gui/preview.py`、`src/forest/gui/answer_view.py`、`src/forest/gui/dialogs.py`
- **实际函数或常量**：`SafeBrowser._on_anchor()` 校验 `http`/`https` 需 host 且无 userInfo、`mailto` 需无 authority 且非空 path，经 `confirm` 后调用 `opener`（默认 `QDesktopServices.openUrl`）；`dialogs.Prompter.confirm_link()` 显示目标主机与 URL 后确认。
- **相关测试名称**：`test_preview_links_ask_and_remote_images_blocked`、`test_links_ask_first_and_only_web_or_mail`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 与 Android 计划要求无自动外链、无 WebView、不可信内容不执行可执行链接；首版也不包含自动外链。
- **已知限制**：外链确认后交给系统默认浏览器/邮件程序，外部程序与网站成为新的信任方并可收集访问行为；确认框仍可能被用户误点；Android 计划首版不交付外链能力，Linux 行为不代表 Android 应启用。
- **Android 必须继承的安全目标**：核心首版无自动外链、WebView 或外部浏览器跳转；用户内容中不可信链接不得自动打开；若未来任何外部交接需独立安全评审和用户明确确认。
- **后续待验证事项**：Android Intent 隐式解析、外部应用可见链接内容与确认 UX 待后续评审（如未来启用）；首版应验证无外链入口。
- **关联资产编号**：AS-004、AS-005、AS-006、AS-007、AS-013、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-054 剪贴板最小化、纯文本复制与敏感提示
- **安全属性**：从回答/选择复制时只提供纯文本并附加 KDE 密码管理器提示 `secret`，避免富文本/对象携带额外内容；界面告知剪贴板管理器仍可能保留副本；长邮件正文转剪贴板的回退有明确提示。
- **Linux 源码路径**：`src/forest/gui/answer_view.py`、`src/forest/gui/assistant_page.py`、`src/forest/gui/mailer.py`
- **实际函数或常量**：`KLIPPER_HINT="x-kde-passwordManagerHint"`，值 `b"secret"`；`createMimeDataFromSelection()` 仅纯文本并加 hint；`assistant_page._copy_secret()` 设纯文本 + hint，UI 提示剪贴板管理器可能保留副本；`prepare_mail()` 在正文过长时复制到剪贴板并置空邮件正文。
- **相关测试名称**：`test_copying_a_selection_gives_plain_text_marked_secret`、`test_prepare_mail_long_body_goes_to_the_clipboard`（`TEST_PRESENT`）
- **文档声明**：Android 计划要求禁止自动复制；外部交接需仅交付已验证密文并告知提供方风险；日志/设置不保存剪贴板内容。
- **已知限制**：`KLIPPER_HINT` 仅为 KDE 约定，其他桌面环境、剪贴板管理器或系统可能忽略并保留副本；应用无法保证剪贴板历史不被记录/同步；Android 剪贴板预览/键盘/跨应用访问由系统与第三方控制，不能简单移植该 hint。
- **Android 必须继承的安全目标**：禁止自动复制或自动填充敏感内容；不将口令/正文默认写入系统剪贴板；如未来必须复制单条数据，需要明确用户动作、风险披露、避免敏感 saved state，并评估系统剪贴板历史/键盘/跨应用泄露。
- **后续待验证事项**：Android 系统剪贴板（尤其 Android 13+ 预览/历史/跨设备同步）与输入法访问边界未确认；现有 Linux 剪贴板提示无法证明在其他环境生效（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-012、AS-013、AS-014、AS-015
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-055 邮件外部交接最小字段、地址清洗与不自动发送
- **安全属性**：准备发送只把收件人、主题和正文交给系统邮件程序，不带抄送/密送/附件，不自行发信；收件人须符合 WHATWG 邮箱格式并拒绝 `?`/`&`/第二 `@` 等链接参数注入；优先桌面门户，回退 `xdg-open` 的 RFC 6068 URL。
- **Linux 源码路径**：`src/forest/mail.py`、`src/forest/gui/mailer.py`、`src/forest/gui/assistant_page.py`
- **实际函数或常量**：`mail.split_draft()` 分离主题/正文；`prepare_mail()` 仅单地址直开，否则弹窗确认；`mail.clean_address()` 拒绝 `?`/`&`/第二 `@`；`mail.mailto_url()` 按 RFC 6068 编码；`mailer.Mailer.compose()` 只向 `org.freedesktop.portal.Email.ComposeEmail` 发送 `addresses`/`subject`/`body`，不传 cc/bcc/attachment，回退 `xdg-open` + URL，不自行发送。
- **相关测试名称**：`test_prepare_mail_with_one_address_opens_directly`、`test_prepare_mail_long_body_goes_to_the_clipboard`、`test_mail_dialog_checks_the_address`、`test_clean_address`、`test_portal_gets_plain_text_and_nothing_else`（`TEST_PRESENT`）
- **文档声明**：`docs/SECURITY-MODEL.md` 声明不自动发出邮件、地址格式与链接参数注入防护；Android 计划首版不含分享/外链/外部代发，未来文件交接仅限用户明确选择的单个加密文档。
- **已知限制**：邮件程序/桌面门户是外部信任方，用户确认后主题/正文/收件人离开 Forest；外部程序可能保留、同步或上传；回退 `xdg-open` 依赖 URL 处理程序与桌面环境安全；长正文转入剪贴板会扩展暴露面；无自动发送不等于外部邮件内容不可被服务提供方看到。
- **Android 必须继承的安全目标**：首版不包含邮件/分享/外部代发；若未来增加外部数据交接，只允许用户明确选择的单个加密文档，选择器前锁定、返回重新认证、绑定原库版本，并明确告知目标可能由云提供方同步；禁止隐式代发。
- **后续待验证事项**：Android 文件选择器/提供方授权、撤销、短写、重复回调与云同步风险待 I03/后续任务验证；`mailer.py` 等 Linux 外部程序行为不在 Android 可移植范围。
- **关联资产编号**：AS-005、AS-006、AS-007、AS-012、AS-013、AS-016
- **证据类型**：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`
- **安全状态**：`REQUIRED`

#### SP-056 Android 剪贴板、输入法、辅助服务与屏幕捕获边界尚待研究
- **安全属性**：Linux 已实现无浏览器预览、剪贴板纯文本提示、口令输入框敏感 IME 提示，但 Android 引入新的系统剪贴板、输入法、无障碍/辅助服务、屏幕捕获、最近任务与通知等信任边界，当前没有已实现的 Android 防护证据；只能确立必须继承的安全目标。
- **Linux 源码路径**：相关参考 `src/forest/gui/preview.py`、`src/forest/gui/vault_dialogs.py`、`src/forest/gui/storage.py`、`docs/android/Forest-Android-Plan-v0.1.md`
- **实际函数或常量**：Linux 有 `SafeBrowser`、`_password_field()` 的 `ImhSensitiveData` 等与 `IdleLock.timer`；Android 平台实现函数/常量不存在（`UNCONFIRMED`）。
- **相关测试名称**：Linux 相关测试见 SP-045、SP-048、SP-052；Android 平台测试尚不存在（`UNCONFIRMED`）。
- **文档声明**：Android 计划安全合同要求敏感窗口首帧前 `FLAG_SECURE`，覆盖对话框、最近任务、投屏和切换动画；禁自动复制、自动填充、个性化学习、内容捕获、敏感 saved state；审查输入法、浮层及辅助服务信任；TalkBack 锁后不可读旧节点；系统标志不能单独证明无泄露。
- **已知限制**：尚无 Android 真机/构建证据；“假定受信任输入法及用户启用的辅助服务可信”的信任前提需要明确记录为策略假设，测试机型/系统版本未冻结；Linux 的桌面输入法提示/剪贴板 hint 不能证明 Android 输入法、剪贴板预览/历史或辅助服务安全。
- **Android 必须继承的安全目标**：按 D-005/SP-082 记录最低版本暂不冻结、初步评估有安全更新 ARM64 真机、输入法与用户启用辅助服务为明确披露信任假设并保留无障碍；敏感窗口首帧前防护并覆盖所有敏感对话框与最近任务/投屏/动画；禁止自动复制、自动填充、个性化学习、敏感 saved state；口令采用受控输入；审查 IME/浮层/辅助服务；锁后辅助技术不可读旧节点；具体系统标志必须真机验证而非单独作为证明，不得以关闭无障碍通过。
- **后续待验证事项**：Android `FLAG_SECURE`/投屏/分屏/旋转/进程重建、IME、剪贴板、辅助服务与厂商定制行为均待 S03 真机验证（`UNCONFIRMED`）；需决定支持的机型/系统版本范围。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-009、AS-012、AS-013、AS-014、AS-015、AS-016
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`UNVERIFIED`

### 2.5 本轮新增 Android 正式决策安全保障（SP-078 至 SP-083）

> 新增原因：逐项对照 D-001 至 D-007 后，原 59 条缺少“首版 AI/语音/模型运行时与隐藏入口禁入”“D-002 完整成功判定”“D-006 备份迁移排除与外部提供方独立边界”“D-005 支持范围与信任假设披露”“D-007 构建签名发布供应链”的独立可验收目标；保留原 59 条全部编号，不删除、不合并真实风险。

#### SP-078 Android 首版排除 AI、语音、模型运行时及隐藏入口
- **安全属性**：Android 首版不得包含 AI、语音、模型运行时；不得链接模型/语音依赖、原生库，不得以组件、服务、深链、开关、死代码条件编译或隐藏入口启用；L02 合并仅触发独立差异审查，不自动解锁语音或 X02/X05。
- **Linux 源码路径**：无 Android 实现；决策依据 `docs/android/Forest-Android-Plan-v0.1.md`、D-004 与 `docs/SECURITY-MODEL.md`（Linux 模型边界仅作基线，不是 Android 已实现）。
- **实际函数或常量**：无已确认 Android 函数/常量；Linux 现有 `llama-server`、模型/语音相关边界不得作为 Android 首版构建输入；待 A04/R01 冻结禁入清单。
- **相关测试名称**：无已存在 Android 测试；验证设计见 TC-024；全部 `NOT_RUN`。
- **文档声明**：D-004 明确 AI、语音、模型运行时不得进入首版，不得链接依赖、原生库或隐藏入口；L02 合并只触发独立差异审查。
- **已知限制**：Android 工程与最终 APK 尚未建立，目前没有产物扫描证据；传递依赖、原生库、资源、隐藏组件、条件编译和构建产物差异须由最终候选逐项证明，不能靠源码搜索声明代替。
- **Android 必须继承的安全目标**：首版 APK 与依赖树中不存在 AI/语音/模型运行时、隐藏入口或条件启用；代理由 A04/S01/R01 审查，Q04 独立核对；P5 能力全部置于首版构建之外并分别评审。
- **后续待验证事项**：A04 依赖/构建隔离，S01 合并清单与导出组件核验，R01 来源证明，Q04 独立包审计；A02 不执行构建或测试（`UNCONFIRMED`）。
- **关联资产编号**：AS-012、AS-013、AS-014、AS-015、AS-017
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-079 Android 导出完整成功判定与源数据快照一致
- **安全属性**：Android 导出仅在一致源数据快照、目标密文读回、完整认证解密、成员集合/路径/字节长度/逐文件内容摘要、必要时间与格式语义、排除项全部一致时才显示成功；任何失败不得显示成功，保留原库，禁止明文暂存，外部残留密文须明确报告处理状态。
- **Linux 源码路径**：`src/forest/vaultcrypt.py`（`_finish_export`、`_write_new`、`export_library`、`export_private`、`_check_members`）、`src/forest/vault/encrypted.py`（`active_files`、`export_plain`）；Linux 证据是差距基线而非 D-002 已完成实现；Android 尚无实现。
- **实际函数或常量**：Linux `_finish_export` 仅 `decrypt` + `_check_members` 结构校验，未比对源摘要/文件快照；`export_library(verify=False)` 可跳过读回，verify 失败可能不删除目标；`export_private` 固定 `verify=True`、`skipped=[]`，reader 路径 tar mtime 为 `0`；Android 成功判定函数/状态机待 A03/I05 定义。
- **相关测试名称**：Linux 相关 `TEST_PRESENT`：`test_export_does_not_overwrite_unless_asked`、`test_export_file_is_private`、`test_round_trip_restores_template_and_people`、`test_imported_files_are_private_and_keep_mtime`（仅标准库时间语义）；未定位源快照变化/摘要不符/verify 失败清理/私库 mtime 测试；Android 无测试，`NOT_RUN`。
- **文档声明**：D-002 与 Android 计划 I05 要求上述全部成功条件；`docs/USER-GUIDE.md` 的读回验证不应被解释为源摘要一致性。
- **已知限制**：Linux `_finish_export` 只做结构验证；`export_library` 可完全跳过读回；写后 verify 失败可能留下目标密文；`export_private` 不保留文件 mtime（标准库导出保留）；`_write_new` 的 `lexists`→`os.replace` 有检查竞态；上述均不得成为 Android 可接受状态。
- **Android 必须继承的安全目标**：以 D-002 为冻结成功谓词；冻结必要时间语义（显式区分标准库/私库与 Android 规定）；任一阶段失败不显示成功、不删除源库、不写明文暂存，外部残留密文状态可报告且可清理；无未覆盖的跳过/排除项。
- **后续待验证事项**：A03 错误/成功状态契约，I05 源快照与逐文件摘要读回，Q01 双端往返时间/格式语义，Q02 故障注入与外部残留处理，Q04 独立安全复核；当前全部 `UNCONFIRMED`/`NOT_RUN`。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-017
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-080 Android 备份、设备迁移与跨平台传输排除
- **安全属性**：备份、设备迁移、跨平台传输不得包含私库、缓存、索引、草稿或敏感状态；加密库仅存于凭据加密区私有 `noBackupFilesDir` 并关闭云备份/设备迁移/跨平台传输规则；恢复或升级后必须从锁定状态重新认证，不得自动读取旧库。
- **Linux 源码路径**：Android 尚无实现；Linux 现状参考 `src/forest/vault/encrypted.py`（旧整库备份可回滚、改密不撤销旧备份）、`src/forest/settings.py`（保存库/模型路径偏好）、`src/forest/vault/batch.py`（明文回滚日志）与 `docs/SECURITY-MODEL.md`；Linux 明文桌面路径不是 Android 可接受目标。
- **实际函数或常量**：无已确认 Android 函数/常量；拟由 A04/S01 配置清单与备份规则、S02 会话重认证、Q04 独立审计；Linux 相关函数仅作风险证据。
- **相关测试名称**：无 Android 测试（`NOT_RUN`）；Linux 相关 `TEST_PRESENT` 仅覆盖 `test_private_round_trip`、`test_recovery_refuses_unrelated_edit`、`test_settings_store_only_paths` 等局部行为，不证明 Android 备份/迁移排除。
- **文档声明**：D-006 与 Android 计划安全合同要求备份/迁移不得含私库、缓存、索引、草稿或敏感状态；已锁设备重启前不得读库。
- **已知限制**：最低系统版本未冻结；`noBackupFilesDir` 规则、厂商云备份/换机/跨平台传输、Keystore/BFU/AFU、卸载重装、adb/厂商备份和升级恢复均未在真机验证；旧备份仍可能解密历史密文且改密不撤销。
- **Android 必须继承的安全目标**：以虚构唯一标记扫描应用文件、缓存、任务快照、系统备份、换机恢复；备份与迁移零私库/零缓存/零索引/零草稿/零敏感状态；恢复/升级首帧锁定且须重新认证；支持设备/系统版本不满足即排除或阻断，不得降级。
- **后续待验证事项**：S01 备份规则与 Manifest/权限、S02 恢复锁定、S03 状态重建、A04 构建配置、Q04/R02 独立与候选复验；不验证设备不得宣称支持（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-081 Android 外部文件提供方独立信任边界与单个密文文件授权
- **安全属性**：首版仅允许用户主动授权单个密文交换文件；禁止持久目录授权、自动同步、外部工作库、明文中间文件；进入系统选择器前锁定，返回后重新认证并绑定原库/版本；只交付已验证密文；严格离线模式仅允许可验证本地目标，无法确认即拒绝；外部提供方独立建模，云提供方可能保留密文副本，不得宣称文件只存在本机。
- **Linux 源码路径**：Android 尚无实现；Linux 仅有本地路径/文件导出校验（`src/forest/vaultcrypt.py` 的 `export_private`/`_write_new`、`src/forest/vault/encrypted.py` 的 `active_files`，以及 `docs/android/Forest-Android-Plan-v0.1.md` I03/I05/D-006）；桌面文件路径不是 Android ContentProvider/SAF 等价证明。
- **实际函数或常量**：无已确认 Android 提供方/授权函数；Linux 本地目标检查不可替代 Android URI 权限审计；首版禁止 `takePersistableUriPermission`、目录树授权、自动同步、外部工作库、明文暂存。
- **相关测试名称**：Android 无测试（`NOT_RUN`）；Linux `TEST_PRESENT` 的 `test_export_does_not_overwrite_unless_asked`、`test_import_never_replaces_a_folder_filled_meanwhile` 仅覆盖本地文件，不证明提供方撤权/短写/重复回调/云同步。
- **文档声明**：D-006 与计划 I03/I05 要求单文件授权、拒绝无限流/伪长度/权限撤销/目标替换/重复回调/不可验证写入，禁止持久目录授权；UI 须告知云提供方可能同步或留存密文。
- **已知限制**：Android 提供方授权模型、URI 权限生命周期、短写/截断/撤权/目标替换/重复回调、云同步与提供方留存、离线可验证目标、选择器往返锁定与重认证均未实现未验证；云提供方副本不可由应用删除，不得保证“只存在本机”。
- **Android 必须继承的安全目标**：只处理用户明确选择的单个密文文件；选择器前锁定、返回重认证并绑定原库/版本；仅交付已验证密文并显示提供方云同步风险；拒绝持久目录授权、自动同步、外部工作库和明文中间文件；失败保留源库并报告外部残留密文状态。
- **后续待验证事项**：I03 提供方授权与回读、I05 导出最终状态、S01 权限/Manifest、S02 选择器往返锁定会话、Q02/Q04 故障与独立安全复核、真机云盘/本地提供方测试（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-016
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-082 Android 平台支持范围与输入法/辅助服务信任假设披露
- **安全属性**：最低 Android 版本暂不冻结，初步仅评估仍有安全更新的 ARM64 真机；输入法与用户启用的辅助服务是明确披露的信任假设；保留无障碍能力；必须真机验证锁定后的可访问节点、敏感输入及状态重建，未验证设备/系统版本不列入支持范围。
- **Linux 源码路径**：Android 尚无实现；Linux 依据仅为差异基线：`src/forest/gui/vault_dialogs.py` 的 `_password_field` 敏感 IME 提示与 `src/forest/settings.py` 的保存字段、`docs/android/Forest-Android-Plan-v0.1.md` D-005/安全合同；Linux 桌面输入法与辅助技术行为不替代 Android 验证。
- **实际函数或常量**：无已确认 Android 平台函数/常量；D-005 决定信任假设披露与支持范围验证，具体系统版本/API 待真机冻结。
- **相关测试名称**：无 Android 测试（`NOT_RUN`）；Linux `TEST_PRESENT` 的 `test_export_dialog_checks_the_passphrase` 等不覆盖 Android IME、TalkBack/无障碍语义树、状态重建或设备支持矩阵。
- **文档声明**：D-005 与计划要求最低版本不冻结、初步评估有安全更新 ARM64 真机、输入法/用户启用辅助服务为披露的信任假设、保留无障碍并验证锁定后可访问节点/敏感输入/状态重建；`FLAG_SECURE` 不能单独证明无泄露。
- **已知限制**：支持机型/系统版本、厂商定制、输入法/剪贴板/自动填充、辅助服务节点/语音访问/覆盖层、屏幕捕获/最近任务/投屏/旋转/进程重建均未验证；信任假设是明确策略前提而非已解决风险；“无法证明设备不列入支持”尚无候选清单。
- **Android 必须继承的安全目标**：在支持矩阵中冻结并披露受支持版本/设备；输入法与用户启用辅助服务作为明确信任假设披露但不得据此免除锁后节点/敏感输入/状态泄露验证；保留无障碍；按设备矩阵验证，单机失败排除设备而非放宽标准。
- **后续待验证事项**：S03/S02/S01/S04 与 Q03/Q04 真机矩阵；令牌/屏幕/辅助技术/IME/剪贴板/重建与厂商版本测试；支持设备清单与披露文案待指挥审查（`UNCONFIRMED`）。
- **关联资产编号**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

#### SP-083 Android 构建、依赖、签名、升级与撤回供应链完整性
- **安全属性**：构建可重复且工具链/依赖锁校验失败即停；CI 隔离且无发布密钥；最终 APK 的权限、组件、依赖、原生 ABI、来源、SBOM/许可与最终摘要可核；维护者离线签名与发布授权分离，签名后重打包必须复验；升级需同签名身份与单调版本，发生安全异常停止新增分发，禁止降级与旧库覆盖，以同签名更高版本修复并隔离恢复。
- **Linux 源码路径**：Android 尚无构建/签名实现；依据 `docs/android/Forest-Android-Plan-v0.1.md`（A04/S04/R01–R03/Q04/签名与撤回）、`docs/android/Forest-Android-Tasks-v0.1.csv`、D-007；Linux 现有源码/测试不是 Android 供应链证据。
- **实际函数或常量**：无已确认 Android 函数/常量；需冻结 A04 依赖锁/CI 入口、R01 离线签名流程、R02 候选复验、R03 停止分发/修复演练；维护者负责离线密钥与发布授权，总指挥负责阶段门与独立验收，执行与独立复核角色分离。
- **相关测试名称**：无 Android 测试/构建证据（`NOT_RUN`）；需在后续 A04/R01/R02/R03/Q04 验证双洁净构建比较、依赖篡改、CI 凭据隔离、签名包/指纹/版本/权限/原生库/SBOM、升级/降级拒绝、停止分发与修复演练。
- **文档声明**：D-007 与计划要求可重复构建、依赖锁、CI 隔离、未校验依赖即失败、离线密钥不入 CI、双洁净构建未签内容比较、签名后复验、真实资料禁入调试包、异常停止分发且不降级/旧库覆盖。
- **已知限制**：Android 工程、Gradle、依赖锁、CI 隔离、SBOM、许可/来源证明、离线签名、候选复验、升级与停止分发均未开始；无真实密钥保管/恢复/轮换/泄露演练证据；模型/密码库/原生依赖来源未知；本轮未执行构建或签名。
- **Android 必须继承的安全目标**：所有构建与发布链要求必须在候选前实际执行并由独立角色复核；缺依赖校验、密钥入 CI、不可重复构建、无法解释差异、签名/版本不匹配或异常分发均阻断；密钥泄露/安全异常立即停止新增分发、私下通知维护者、保留脱敏证据，禁止降级/旧库覆盖，以同签名更高版本修复隔离恢复。
- **后续待验证事项**：A04 构建/依赖、R01 离线签名/SBOM/来源、R02 候选/升级/恢复、R03 分发/停止、S04 release 防调试/崩溃证据、Q04 最终候选审计；当前全部 `UNCONFIRMED`/`NOT_RUN`。
- **关联资产编号**：AS-017、AS-002、AS-004、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
- **证据类型**：`DOCUMENTATION`、`UNCONFIRMED`
- **安全状态**：`REQUIRED`

## 3. Linux 已知限制汇总

### 3.1 密码学与加密导入导出

- **KDF 与口令**：口令只强制至少 12 个 Unicode 码点，无最大长度或强度强制，CLI 对单字符重复仅警告；`test_vaultcrypt.py` 的 `fast_kdf` 与 `test_private.py` 的 `fast` fixture 降低 KDF 参数，仅 `test_real_default_parameters` 在撤销替身后验证导出真实默认参数，私库未直接验证真实默认 KDF；Linux `decrypt` 接受 8192–524288 KiB、1–6 轮、1–8 路，`encrypt` 也允许参数覆盖，与 Android 计划“仅接收正式默认 KDF”不一致（SP-001、SP-005、SP-006、SP-010）。
- **错误处理与失败关闭**：RMVAULT1 魔数错误抛 `NotAnExport`、版本/KDF/参数越界抛 `UnsupportedExport`，仅头解析/AES-GCM 认证失败统一抛 `WrongPassphraseOrDamaged`，与源码顶部“同一错误”文档表述不同（SP-011）；错误类别对 UI/CLI 是否构成细粒度 oracle 未全部核实。
- **改密与旧备份**：`change_password` 仅用同一主密钥重新包裹新口令并重提交索引，`.enc` 对象不变；旧口令、旧整库备份、旧 `vault.meta` 与旧导出仍可解密旧内容，改密不撤销旧备份（SP-009、SP-028）。
- **导出读回与导入残留**：Linux `_finish_export` 读回只做 `decrypt` + `_check_members` 结构校验，未比对源内容摘要，弱于 Android 计划“成员和内容摘要”；`_write_new` 的 `lexists`→`os.replace` 存在检查竞态；Linux `import_library` 产出新明文库且崩溃可能留下 `.forest-import-*` 明文暂存（SP-004、SP-026、SP-034）。
- **未验证边界**：本轮未执行测试，未核查 cryptography/OpenSSL 版本/来源/原生 ABI/随机数/常量时间/非重复 nonce 与跨实现向量；未见到对象 ID 互换、旧头替换、私库盐/标签篡改、改密当前口令错误/新口令过短/中断、旧备份实际可解、强杀残留等直接测试；Python/Qt 不保证口令、密钥或明文即时清零（SP-001、SP-006、SP-007、SP-008、SP-009、SP-010）。

### 3.2 存储、完整性与平台原语

- **标准库明文风险**：明文 Markdown 是唯一数据源，本机文件系统访问者可读取；`.forest-capture.rollback` 含旧文件完整明文 base64 与目标 SHA-256（`LIMIT=128MiB`），崩溃后可保留至确认恢复/回滚，恢复失败继续保留；`.forest-*.tmp` 可残留且 `scan` 仅检查 `people/` 下临时文件；`export_plain` 是显式明文导出；Linux 导入产生 `.forest-import-*` 明文暂存，异常清理但崩溃残留未统一清理（SP-024、SP-025、SP-026、SP-035）。
- **并发与崩溃窗口**：普通 `Library.save` 与回收站没有跨进程文件锁；`batch.save` 的锁仅约束协作写者，预检与替换之间仍有 TOCTOU；外部编辑器不参与锁。`atomic_replace` 保留原文件权限，原权限可宽于 0600；目录 `fsync` 在 `os.replace` 后失败可能调用方收到异常但文件已替换，内存快照与磁盘不一致；`_update` 删除废弃 `.enc` 后未 `fsync` 且忽略 `OSError`（SP-022、SP-023、SP-024、SP-028）。
- **元数据与旧版本**：加密库可见 `vault.meta` 与 `.enc` 文件数量/大小/修改时间、最近库路径、对象大小约为明文加认证开销；标准库回收站 token 暴露删除时间/内容 SHA-256/原文件名；完整旧目录备份可整体回滚，无远程/单调防回滚与自动修复/GC，失败可留下孤立或旧 `.enc`；删除不保证介质级擦除；加密回收站磁盘无 `.forest-trash/` 目录，仅认证索引映射（SP-025、SP-027、SP-028、SP-029、SP-030）。
- **检查与恢复缺口**：`check.run` 首行使用 `path.read_bytes()` 未走 `read_file` 大小/不跟随软链接保护，且仅覆盖顶层明文 `people/*.md`、不检查加密库；`batch.recover(lib)` 自身无确认参数/门槛，依赖调用方流程，GUI 是否确认未读；加密库 `resume` 从缓存快照凭口令重载，旧会话/快照失效与并发变更语义未核查；回收站过期清理调用点未全部读取（SP-024、SP-030、SP-031、SP-032、SP-033）。
- **平台原语依赖**：安全依赖 `flock`、硬链接、目录 `fsync`、`O_NOFOLLOW` 及 Linux `renameat2(RENAME_NOREPLACE)`；回收站改名不支持时直接失败而非降级，但网络盘/FUSE 等文件系统语义差异、跨平台适配与 Android 等价原语均未验证，失败关闭实现仍待核实（SP-031、SP-035）。

### 3.3 进程、界面与隐私

- **转储/调试防护为最佳努力**：`disable_core_dumps()` 失败只返回布尔并提示，不阻止启动；`ptrace_restricted()` 只检查主机 Yama 不改策略；`PR_SET_DUMPABLE` 经 `exec` 复位，须靠新进程重新设置；实际 systemd-coredump/core 文件、ptrace/`/proc/<pid>/mem` 阻断、原生崩溃/系统日志未在测试中验证（SP-041、SP-042）。
- **锁定与内存残留**：`IdleLock.lock()` 实际顺序为停扫描、`capture_page.reset()`、`lib.lock()`、隐藏顶层窗口、重置助手、停模型，清速记但并非先隐藏所有视图，是否闪现未证明；锁定后编辑器未保存文本、Qt 图像/预览缓存及部分回答/历史可留在内存；`PrivateLibrary.lock()` 只清密钥与文件映射引用；无 `mlock`/显式清零；运行时内存即时彻底擦除不在保护范围（SP-045、SP-046、SP-047、SP-048）。
- **跨库/切库差异**：仅离开“旧加密库”时才 `models.stop(wait=True)`；标准库之间或标准库→加密库切换仅 `assistant.reset()` 取消请求，`llama-server` 未必停止；命中加密状态/根目录变化才重置部分视图；旧 QPixmap 可能被 Qt 持有；`resume` 缓存快照非重新读取认证索引（SP-045、SP-046、SP-047）。
- **口令输入与外部环境**：`vault_dialogs._password_field()` 有敏感输入法提示/禁菜单，但 `storage.password()` 使用普通 `QInputDialog.getText`；输入法、剪贴板管理器、KDE `KLIPPER_HINT secret` 之外的桌面环境可能忽略提示并保留副本；口令/正文/待确认链接 URL 等进入 IME/剪贴板/辅助服务/系统默认浏览器/邮件程序后由外部环境控制；重启保留环境变量与 stdio fd 0/1/2，仅重置部分信号，`exec` 不等同内存清零（SP-048、SP-049、SP-053、SP-054、SP-055）。
- **头像与预览边界**：`read_source()` 允许用户选中的符号链接（目标须普通文件），与“只接受普通文件”表述细节不同；库内读取才严格 `O_NOFOLLOW`；JPEG 元数据剥离依赖重绘+Qt 编码器，未验证所有平台后端；Qt Markdown/图像解码器仍有解析/资源消耗面；外链确认后外部程序/网站与剪贴板管理器为信任方（SP-050、SP-051、SP-052、SP-053、SP-054）。
- **设置与日志细节**：设置源码实际保存 `library`/`recent_libraries`/`model`/`server_path` 等路径或文件名，非完全“无文件名”；文件权限创建受 umask 与已有目录/路径影响；`safelog.event` 的 `os.open` 跟随既有路径且不重设已有文件权限；Python/Qt 钩子未必覆盖原生输出、崩溃处理器或全部系统日志；日志短值白名单不能识别语义上的“计数关联标识”；崩溃日志复制到剪贴板/外部查看的风险未验证（SP-043、SP-044、SP-056）。

### 3.4 AI、模型与外部边界

- **桌面隔离残余风险**：模型进程与桌面用户同账户，不能防同账户恶意程序，Yama 只是主机检查且不修改；Landlock 为附加层，内核/架构不支持或外层拦截 ABI 探测时仅保留主沙箱；自定义模型首次信任“先入为主”；依赖 bwrap、Flatpak、系统调用过滤器、llama-server/模型自身安全与补丁，未验证漏洞面（SP-061、SP-062、SP-063、SP-065、SP-068）。
- **上下文与输出风险**：模型输出可被提示注入/幻觉/错配影响，笔记包裹与语言名限制不能消除；CHAT 保留最近两层历史且可结合模型自身知识，与部分文档“仅据笔记/不记得上一轮/纯文本”冲突；速记原文校验只降低错误，需用户核对；模型与临时身份目录同请求内仍可能关联；复制/外链/邮件会离开应用控制；助手“记入往来”可经二次确认保存，但未确认不自动写回（SP-069、SP-070、SP-071、SP-072、SP-073、SP-074）。
- **请求撤销与停止**：锁定/换库/关闭虽重置助手/速记并停模型，但标准库→加密库切换未必停 `llama-server`；助手锁定在途响应专门测试未在已读测试中单独定位；Python/Qt/推理进程不保证即时擦除内存；模型响应可能已经到达，停止进程只限制后续显示/提交（SP-067、SP-075）。
- **联网声明与下载**：已读 `download.py` 有 HTTPS 主机/跳转白名单、禁系统代理、独占写与哈希校验，但 `docs/SECURITY-MODEL.md` 声称“源码仅一个联网模块且有测试扫描确认”的扫描断言未在已读测试中定位；本轮未全仓扫描，不能以局部证据证明无其他联网/SDK/间接外发；无自动更新源码，未来下载策略未确认（SP-066、SP-077）。
- **语音未来功能**：L02 Gemma 与语音速记尚未合并，当前读取源码/测试未发现麦克风/音频/语音实现；具体模型、校验来源、音频流向、临时文件、清理策略、纯内存转写、取消/来电/撤权/崩溃/锁定/切库/超时处理均未知；不得把文本速记当作语音已存在（SP-076）。

### 3.5 构建、签名与发布

- Android 工程、Gradle 构建逻辑、依赖锁、CI 隔离、离线签名、SBOM、来源证明、洁净构建比较、候选复测、升级演练与分发撤销流程均尚未建立；密钥不入 CI、release 不可调试、最终 APK 权限/组件/依赖/流量核验目前只是规划约束，没有可验证源码或测试证据（SP-077 及 `THREAT-MODEL.md` TB-015、AS-017）。

## 4. 文档与源码差异及待核实声明（12 项原差异 + 3 项本轮追加）

1. **GAP-001 KDF 参数策略**：Android 计划 I01/ D-001 要求首版仅接收正式默认 KDF（拒绝其他组合含更高参数）；`src/forest/vaultcrypt.py` 实际接受 8192–524288 KiB、1–6 轮、1–8 路且 `encrypt` 可覆盖。D-001 已决定 Android 严格要求；Linux 不改私库格式。分类：Android 更严格要求 + 已确认实现差异（SP-005、SP-010）。
2. **GAP-002 导出读回校验口径**：Android I05/D-002 要求源快照、读回认证解密及成员/路径/长度/摘要/时间格式/排除项一致；Linux `_finish_export` 仅 `decrypt` + `_check_members`，`export_library(verify=False)` 可跳过读回，verify 失败可能残留目标，且未比对源摘要（SP-004、SP-079）。
3. **GAP-003 RMVAULT1 错误分类**：`vaultcrypt.py` 顶部文档称错误口令与损坏/改动文件同一错误；源码区分 `NotAnExport`/`UnsupportedExport`/`WrongPassphraseOrDamaged`，CLI 已确认按类别不同文案/退出码；GUI 呈现未核实（SP-011）。
4. **GAP-004 助手历史与回答呈现**：`USER-GUIDE`“不记得上一轮/纯文本”与源码不符：CHAT `_history`/`build_messages` 保留最近两层且允许模型自身知识；`AnswerView` 用安全 Markdown (`MarkdownNoHTML`)；`_NoteRow` 仅显示文件名/层级/token 数与开关，不展示正文预览；DRAFT/TOPICS 不满足“空上下文可用”；D-004 首版排除 AI（SP-069、SP-070、SP-071）。
5. **GAP-005 设置字段表述**：`SECURITY-MODEL` 称设置“没有人名、文件名或正文”；源码 `Settings` 保存库路径、最近库、`model`、`server_path` 与经 `clean_language` 校验的 `draft_language`；`test_settings_store_only_paths` 仅检查若干固定词，不是完整敏感字段证明（SP-044）。
6. **GAP-006 头像源文件类型**：文档称头像源“只接受普通文件”；`gui/avatars.py:read_source()` 允许用户选中的符号链接（目标须普通文件），库内读取才严格 `O_NOFOLLOW`；WebP 依赖 Qt 可用解码插件；`test_links_are_never_followed` 只测库内链接，未覆盖源符号链接（SP-050）。
7. **GAP-007 加密库回收站目录**：`USER-GUIDE` 称目录存在 `.forest-trash/`；`encrypted.py` 仅在认证索引映射回收站路径（同一密文对象），磁盘无该目录（`test_private_round_trip` 只见 `.enc`/`.meta` 顶层，未运行）（SP-029、SP-030）。
8. **GAP-008 中断恢复确认**：文档称中断重开须确认恢复；`batch.recover(lib)` 无确认参数/内部门槛，但 `gui/main_window.py:activate_library` 主路径确有“恢复”确认对话框后再调用；非 GUI API 依赖调用者，对应 GUI 确认测试未定位（SP-024）。
9. **GAP-009 导出跳过项计数**：`USER-GUIDE` 称导出报告隐藏/软链接跳过数；`vaultcrypt.collect` 对 `.forest-*` 临时文件静默跳过且不计入 `skipped`；`test_hidden_files_and_symlinks_are_skipped_and_reported` 断言体现该行为（SP-034）。
10. **GAP-010 平台原子原语**：文档笼统要求锁、硬链接、原子更名与同步；`trash._move` 额外依赖 Linux `renameat2(RENAME_NOREPLACE)` 无回退，`library.atomic_create` 用 `os.link`，`vaultcrypt._write_new` 为兼容 FAT/exFAT 无硬链接/chmod 且有 `lexists` 竞态，`import_library` 最终 rename 后无目录 fsync（SP-022、SP-031、SP-035）。
11. **GAP-011 锁与速记草稿**：`storage.py` 类注释“without discarding edits”，但 `IdleLock.lock()` 清空速记草稿、保留编辑器未保存文本；顺序先锁库后隐藏顶层窗口；`resume` 用缓存快照；`closeEvent` 未清助手历史/答案；`test_private_gui` 证明编辑器未保存文本保留，`test_lock_dialog_real` 仅证明弹窗相关隐藏而非首帧无残影（SP-045、SP-046、SP-047、SP-049）。
12. **GAP-012 联网模块唯一性扫描声明**：`SECURITY-MODEL` 称测试扫描源码确认只有 `download.py` 联网；在已读测试中未定位该扫描断言，未做全仓扫描（`UNCONFIRMED`，不等于不存在）；`subsandbox_guard.py` 注释提及 `download.py`/`llm/client.py`（client 仅 AF_UNIX）（SP-077）。
13. **GAP-013（本轮追加）归档隐藏成员**：计划要求拒绝隐藏项，但 `vaultcrypt._allowed/_check_members` 未见显式拒绝 `people/` 下隐藏归档成员；`collect` 仅导出时跳过隐藏项，`test_unexpected_archive_entries_are_refused` 未覆盖隐藏成员（SP-003、SP-034）。
14. **GAP-014（本轮追加）一致性检查异常与读取边界**：`check.run` 的 `path.read_bytes()` 位于 try 外且未走 `read_file` 限制，仅捕获 `DecodeError`、不捕获 `FrontmatterError`；`Library.scan` 才捕获三种异常并隔离坏文件；未定位 `check.run` 专用测试（SP-032、SP-033）。
15. **GAP-015（本轮追加）私库加密导出时间语义**：`vaultcrypt.pack` 在 reader 路径把 tar 成员 `info.mtime` 置 0，`export_private` 不保留 mtime；标准库导出保留 `int(st_mtime)`，`import_library` 仅在 `m.mtime` 非零时恢复；`gzip.compress(..., mtime=0)` 的 gzip 容器头时间、tar 成员时间与资料业务日期不同；`test_imported_files_are_private_and_keep_mtime` 只覆盖标准库（SP-004、SP-079）。

> 另：D-003 要求把 12 项原差异完整登记，本节与第 8 节 GAP-001–GAP-012 一一对应；GAP-013–015 为工人只读复核追加的真实实现差异，未删除任何原风险。

## 5. 范围外、未完成事项与检查状态

- 本轮完成 A02-1/A02-2 修订及 A02-3/A02-4/A02-5 文档设计；**A02 整体未完成，G0 未通过，等待总指挥独立审查**。未执行任何测试、构建、设备验证、密码学审查、Android 工程初始化、Kotlin 实现、UI、AI 或语音实现。所有测试仅 `TEST_PRESENT`，所有未来 Android 验证为 `NOT_RUN`。
- 本轮在 SECURITY-PARITY 追加 SP-078 至 SP-083 共 6 条（原因：原 59 条缺少 D-002/D-004/D-005/D-006/D-007 的独立可验收目标），保留原 59 条全部编号；SP-005 按 D-001 将策略待定解决，安全状态由 `UNVERIFIED` 调整为 `REQUIRED`，但验证状态仍 `NOT_RUN`。
- 条目统计见第 9 节：原 59 条更正为证据类型含 `UNCONFIRMED` **29** 条（不是上一轮报告写的 28）；最新 65 条统计为 `REQUIRED` 59、`UNVERIFIED` 4、`BLOCKED` 1、`OUT_OF_SCOPE` 1，证据类型含 `UNCONFIRMED` 35 条。非 `REQUIRED` 共 6 条（`UNVERIFIED`+`BLOCKED`=5，`OUT_OF_SCOPE` 另计）。
- 需要上级指挥/独立审查确认的事项：AR-001 至 AR-006 整改复核；GAP-001–015 与三端协调 XC-01–XC-07（Windows 全部 `UNKNOWN`）；A02-3 验证场景与 A02-4 责任角色/阻断分配；D-005 支持设备矩阵与信任假设披露；D-007 实际复核人登记；供应链/签名与发布授权证据。本轮不自行决定 Android 技术实现，不接受残余风险，不宣布验证或验收通过。

## 6. A02-3 安全反例矩阵

### 6.1 AR-003：五条导入导出路径严格区分

> 以下五条路径的数据去向、原子性、失败处理与明文残留不得互相借用。Linux 现状是差距基线，不是 D-002 完整实现；Android 尚无对应源码或测试。

| 路径 | 实际函数/符号 | 数据去向与落盘介质 | 原子性、失败与残留限制 | 目标/Android 要求 |
|---|---|---|---|---|
| 1 标准库加密导出 | `vaultcrypt.export_library` → `collect` → `pack` → `encrypt` → `_finish_export` → `_write_new` | 源标准库明文保留；目标单个 RMVAULT1 `.forest` 密文；目标目录临时 `.forest-*.tmp` 仅密文、0600 | 同目录 temp+fsync+`os.replace`+目录 fsync；`lexists`→`replace` 竞态；无源快照/摘要，导出期间源变化可产生混合快照；`verify=False` 可跳过读回，verify 失败可能留目标；排除回收站/隐藏/软链/`ai/`/`tools/`，`.forest-*` 静默不计数 | 仅交给用户主动授权的单个密文文件；无新增明文暂存；Linux 行为不得当作 D-002 完成；Android 仅新建新加密库流程 |
| 2 加密库加密导出 | `vaultcrypt.export_private`（L369）→ `encrypted.active_files`（L284）+ `read_asset` → `_finish_export(verify=True, skipped=[])` → `_write_new` | 源仅密文库对象；目标单个 RMVAULT1 `.forest`；临时文件仅密文、0600；目标在 `lib.root` 内拒绝 | 开始时检查解锁/`vault.meta==_snapshot`并排除回收站；之后并发提交/删除可失败或读旧版；reader 路径 `pack` 将 tar 成员 `info.mtime` 置 0（`gzip.compress(..., mtime=0)` 的容器头时间另计，业务日期属资料字段）；读回仅结构校验，不比对源快照/摘要/路径/长度/时间/格式；verify 失败可能留目标；无明文暂存、源库不变 | Android 导出须按 D-002 完整成功判定（SP-079）；时间语义待三端冻结，不得假设 Linux 私库导出保留 mtime |
| 3 交换包恢复到 Linux 明文目录 | `vaultcrypt.import_library`（L476）→ `check_destination` → `_read_export` → `decrypt`（先认证）→ `_check_members` → `mkdtemp(".forest-import-*")` 0700 → 逐文件 `O_EXCL|O_NOFOLLOW` 0600+fsync+mtime → `os.rename` | 生成新的 Linux **明文标准库**目录；暂存 `.forest-import-*` 明文目录/文件；目标不存在或为空目录 | 非空/文件/软链接目标拒绝；先认证/成员检查再落盘；异常 `shutil.rmtree(ignore_errors=True)`；崩溃可残留明文暂存；最终 rename 后无目录 fsync；`_allowed` 未显式拒绝隐藏成员；包口令不等于新库口令（Linux 无新库口令） | Android 禁止照搬此明文路径；Android 导入仅新加密库、无明文暂存、包口令与新库口令分离、失败不可见（SP-079/I04）；隐藏成员必须拒绝并测试 |
| 4 Linux 加密库直接导出明文 | `encrypted.PrivateLibrary.export_plain`（L289）→ `vaultcrypt.check_destination` + `dest.is_relative_to(root)` → `dest.mkdir(0700)` → 逐文件 `read_asset` → `library.atomic_create` | 生成明文标准库目录（含头像/模板，排除回收站）；拒绝目标在加密根内；逐文件 0600 临时文件可能残留 | `mkdir` 早于 `active_files()`，锁定/过期时可能先留下空目录；仅逐文件原子创建，无整目录原子发布/回滚；中途失败/ENOSPC 留部分明文和 `.forest-*.tmp`；无写后摘要读回；源库不删除 | Android 首版禁止任何明文导出及外部工作库；不得将此显式明文功能视为加密导出保障 |
| 5 Android 未来导入新加密库 | 尚无实现/测试（`UNCONFIRMED`）；规划 I04/I01/I02/K01/V02；不要混淆 Linux 明文 `import_library` 或 `PrivateLibrary.create(source=...)` 明文源复制 | 仅新建 Android 新 ForestPrivate01 加密库，最终原子发布；源交换包保留；不得产生明文目录/暂存 | 需在硬内存上限内先完成认证/成员校验，失败/超限保留原件并拒绝、不半开、不覆盖已有目标；不跳过认证；不把 Linux `.forest-import-*` 明文残留带入；`PrivateLibrary.create(source=...)` 从明文库复制也有失败残留目标目录/未引用 `.enc` 且源明文仍在 | 目标为新加密库；包口令与新库口令分开；验证全部成员后最后原子发布；排除隐含/回收站/链接；无明文中间文件；待 I04/Q02 真机与故障注入验证 |

### 6.2 验证场景矩阵（双向可追踪）

> 所有 TC 仅使用虚构数据；本轮仅设计，**所有未来 Android 验证当前状态均为 `NOT_RUN`**。Linux 既有测试只作 `TEST_PRESENT` 证据，未运行，不标为通过。每个 TC 的失败影响按五类登记；未覆盖项见第 9 节（本轮无孤立 SP）。责任角色按 D-007/任务表，实际复核人待总指挥登记，作者不得自批。

#### TC-001 口令语义、正式默认 Argon2id 与发行包禁测试参数
1. **验证编号**：TC-001
2. **对应 SP 编号**：SP-001、SP-005、SP-010
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-011、AS-017
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-006、TB-007、TB-015
5. **安全目标**：Android 仅接受 RMVAULT1 v1 正式默认 `memory_kib=262144`、`iterations=3`、`lanes=4`；严格遵循 Linux 顺序“原始 Unicode 码点数检查→NFC→UTF-8”：原始少于 12 码点拒绝，原始达到 12 码点即使 NFC 后少于 12 仍通过长度阶段，不 trim/截断/自动补齐/二次长度检查/UTF-16 单元计数；规范等价输入均达原始长度时派生输入相同，仅一方达原始长度时各按原始长度判定；不降参、不缓存口令，发行包无测试 KDF/替身。
6. **前置条件**：固定匿名构建与 F01 原始码点/NFC 边界虚构向量；支持设备中至少一台内存受限候选；发行签名候选包与只在测试构建的快速 KDF 配置可区分。
7. **虚构测试数据**：F01 中文 12 汉字口令、11 码点口令、补充平面字符；原始少于 12 码点向量、原始达到 12 码点但 NFC 后少于 12 码点的虚构组合字符向量；一对规范等价且原始均达到 12 码点的输入；一对规范等价但仅一方原始达到 12 码点的输入；默认参数合法包；低参数 `8192/1/1`、单字段偏低、高参数 `524288/3/4` 与 `6/8`、未知 KDF/cipher、version 2、伪造巨大内存头；带 `FICT-TOKEN` 的虚构笔记。
8. **反例或故障条件**：原始不足 12 码点未拒绝、原始达到 12 码点但 NFC 后不足 12 被错误二次拒绝、对规范等价输入仅因一方原始不足就错误要求两者接受结果相同、按 UTF-16 单元数计算长度、trim/截断/自动补齐、NFC 前执行其他归一化/长度检查、改变已批准密码学参数、非默认/更高 KDF 参数、低内存设备降参、正式包误含快速 KDF/测试密钥、导入前试图触发 Argon2id 分配。
9. **预期安全行为**：原始码点少于 12 必拒绝；原始达到 12 码点且 NFC 后少于 12 仍按 Linux 顺序通过长度阶段；规范等价且原始均达 12 的输入 NFC 后产生相同派生输入；只有一方原始达 12 时各自按原始长度判定（接受/拒绝可不同，不要求等价输入接受结果相同）；NFC→UTF-8 顺序严格；不改变批准密码学参数；所有非默认/更高 KDF 参数在分配/派生前以非敏感错误拒绝；低内存拒绝不降参/换算法/缓存口令；发行包不含测试 KDF/替身或测试参数覆盖。
10. **明确禁止出现的结果**：笼统要求所有 NFC/NFD 等价输入具有相同接受结果、在 NFC 后二次检查长度、按 UTF-16 单元计数、trim/截断/自动补齐、修改批准密码学参数、接受任何非默认或更高参数、自动降级/换算法、日志/设置保存口令、发行包携带快速 KDF 或测试密钥、失败后产生新库/明文。
11. **需要采集的证据**：F01 原始码点数/NFC 后码点数/UTF-8 字节记录、规范等价双满足与单满足两组的长度阶段结果、均满足组相同派生输入 KAT 结果、F01 头字节与已知答案向量结果、内存分配失败记录、APK/SBOM/依赖与符号扫描、发行包配置与参数未改变审计、独立密码学复核记录。
12. **责任任务**：主要 K01；协作 F01、I01、K03、A04、S04；阶段门 G1、G4。
13. **独立复核角色**：独立密码学审查者（非实现者）+ Q04 独立安全复核；最终审查待指派。
14. **对应阶段门**：G1（全强度派生/低内存拒绝）；G4（导入互验与发行参数复核）。
15. **失败影响范围**：`RELEASE_BLOCKER`（若仅个别机型内存不足则 `DEVICE_BLOCKER`，排除该机型）；缺向量/审计材料为 `PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-002 RMVAULT1 头、盐/nonce、AAD、篡改与截断失败关闭
1. **验证编号**：TC-002
2. **对应 SP 编号**：SP-002
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-011、AS-017
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-005、TB-007
5. **安全目标**：RMVAULT1 v1 头仅含版本/KDF/salt/nonce 等，原始前缀与头作为 AAD；错误口令、头/密文/标签/盐/nonce 篡改或截断失败关闭且不写输出。
6. **前置条件**：F01 默认参数虚构 .forest 包；候选 Android 导入界面/服务；隔离的虚构目标目录；所有测试输入为虚构数据。
7. **虚构测试数据**：含虚构人物与唯一标记的默认参数 RMVAULT1 包；同长度错误口令；对魔数、头长、JSON、salt、nonce、密文、标签逐区域翻转 1 bit；头/尾截断、非法 Base64、尾部追加字节；非默认/未知参数头；已存在非空目标目录。
8. **反例或故障条件**：口令错误或组合字符不同、单字节篡改、截断、伪长度/超大头、版本/KDF 不支持、导入目标非空或文件、导出随机盐/nonce 复用。
9. **预期安全行为**：认证/成员检查完成前不解析 gzip/PAX tar；错误在产生输出前拒绝；无任何部分明文、新库或半开结果；导出每次随机新盐/nonce；错误不泄露内部异常/口令/内容差异。
10. **明确禁止出现的结果**：部分解密输出、错误或截断后创建库/提交、把非认证流送入解析器、重复使用 nonce/盐、错误日志/UI 含口令/正文/路径、以错误文案形成口令 oracle。
11. **需要采集的证据**：突变矩阵结果、导入前后目录树与唯一标记扫描、导出头字节/随机差异、UI/日志/错误码记录、独立密码学复核。
12. **责任任务**：主要 I01；协作 K01、F01、I04、S04；阶段门 G1、G3、G4。
13. **独立复核角色**：独立密码学审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（头/AAD 原型）；G3（错误/篡改/中断无可信新库）；G4（导入导出互验）。
15. **失败影响范围**：`RELEASE_BLOCKER`（核心交换/导入安全失败）；仅不可用提示/UI 回归可在通过核心安全门后按 `FEATURE_BLOCKER` 处置，不得降级认证。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-003 封闭错误分类与避免认证/内容 oracle
1. **验证编号**：TC-003
2. **对应 SP 编号**：SP-011
3. **对应资产 AS 编号**：AS-001、AS-004、AS-005、AS-006、AS-011、AS-016
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-012、TB-013
5. **安全目标**：Android 导入/导出/解锁只暴露封闭、非敏感错误码，区分必要用户行动但不以错误差异泄露认证或内容，不传播原始异常/路径/正文。
6. **前置条件**：A03 错误契约草案与虚构 .forest；虚构 UI/日志/CLI 替身；关闭真实数据路径；测试仅用虚构数据。
7. **虚构测试数据**：默认合法包、错口令包、头/密文单字节篡改包、截断包、未知 KDF/版本包、非默认参数包、非导出普通文件、危险成员归档、目标非空目录、取消/空间不足模拟。
8. **反例或故障条件**：同一错误在错误口令、盐/标签篡改、截断、魔数错误、非导出文件、参数越界之间触发不同可观察文案/耗时/日志；异常对象或路径直接显示到 UI；日志含原始异常文本。
9. **预期安全行为**：错误映射为封闭类别（如认证失败、格式/版本不支持、资源限额、取消、I/O），用户获得必要非敏感说明；错误路径不输出部分明文/不写新库；日志/UI 无路径/人名/正文/原始异常；对同口令相关失败不提供确定性内容/敏感细节差异。
10. **明确禁止出现的结果**：将认证失败细节、内部异常文本、真实路径、笔记内容或输入呈现给用户/日志；利用“格式错误/参数错误”绕过认证步骤；依赖 Linux 多类文案直接泄露差异信号。
11. **需要采集的证据**：错误码对照表、各错误场景 UI/日志/CLI 输出记录、异常注入测试结果、错误路径目录树与唯一标记扫描、耗时/可观察差异的记录。
12. **责任任务**：主要 A03；协作 I01、U05、S04、Q04；阶段门 G3、G4。
13. **独立复核角色**：Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G3（错误/篡改无可信新库与无敏感泄露）；G4（导入导出错误契约互验）。
15. **失败影响范围**：`RELEASE_BLOCKER`（认证细节/内容泄露或错误处理导致半开）；仅文案可用性问题经安全复核可另按 `FEATURE_BLOCKER`，不得暴露敏感差异。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-004 ForestPrivate01 主密钥、随机性、盐/nonce 与 AAD 上下文互换
1. **验证编号**：TC-004
2. **对应 SP 编号**：SP-006、SP-007
3. **对应资产 AS 编号**：AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-015
5. **安全目标**：新库随机 32 字节主密钥、随机 16 字节盐；key/index/object AAD 逐字节绑定 `MAGIC` 与上下文；每次独立 12 字节 nonce/16 字节标签；禁止对象 ID 互换、旧头重放、盐/标签/密文篡改。
6. **前置条件**：F01 私库向量（至少 2 个对象、索引、包裹头）；受测 Android 密码库适配层/候选库；两次创建库与多次对象写入的虚构环境。
7. **虚构测试数据**：虚构人物笔记/头像形成两个以上 `.enc` 对象与认证索引；旧 `vault.meta` 备份、旧对象 ID、错误主密钥；翻转包裹 salt/nonce/tag、对象/索引密文与长度；新库随机值样本。
8. **反例或故障条件**：交换两个对象 ID、旧头配新索引/新头配旧索引、重放旧索引、删除/截断对象、替换盐/标签、错误口令/主密钥、重复 nonce/固定随机源模拟。
9. **预期安全行为**：任何上下文错配、标签/盐/密文篡改、截断、缺对象均失败关闭且不半开、不返回部分明文；主密钥/盐/nonce 每次按 CSPRNG 生成且无复用；AAD 字节布局与 Linux 正式向量一致。
10. **明确禁止出现的结果**：跨对象或跨用途替换成功、旧头重放通过、nonce/盐重复、错误/篡改路径泄露部分内容、把 ForensicPrivate01 改成自定义不兼容格式、UI 接触裸密钥。
11. **需要采集的证据**：F01 私库跨实现向量、对象/索引/包裹头突变矩阵、对象 ID/旧头交换测试记录、随机源审计与样本次数、架构/依赖/KAT 独立审查。
12. **责任任务**：主要 K02、K03；协作 K01、F01、V01、V02、V03；阶段门 G1、G3、G4。
13. **独立复核角色**：独立密码学审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（主密钥/AAD/随机性可行性）；G3（篡改/互换失败关闭）；G4（双端互验）。
15. **失败影响范围**：`RELEASE_BLOCKER`；缺跨实现 AAD 向量/密码库来源审计为 `PENDING_EVIDENCE`，关闭前不得放行。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-005 加密对象认证失败、损坏密文、缺对象与锁定/过期快照
1. **验证编号**：TC-005
2. **对应 SP 编号**：SP-008、SP-029
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011、AS-016
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-005、TB-010、TB-013
5. **安全目标**：错误口令、对象/索引/META 篡改或截断、缺对象、锁定或过期快照读取/导出均失败关闭，不返回部分明文，不泄露原始异常或认证细节。
6. **前置条件**：虚构 ForestPrivate01 库、未锁定/已锁定两态、旧快照；虚构导出/读取动作；独立测试替身可模拟缺对象/截断。
7. **虚构测试数据**：合法虚构库与 2 个对象；错误口令；被翻转/截断的 `.enc`、`vault.meta`、索引字段；删除对象文件；锁定后旧会话快照；过期/并发修改后的 `active_files` 快照。
8. **反例或故障条件**：错口令、私库索引非法、缺对象、截断 meta/object、旧头/盐/标签篡改、锁定后读取或导出、另一写入者修改后旧快照提交/导出、取消/错误注入。
9. **预期安全行为**：全部拒绝且无部分可见内容、无新库/无更新；锁定后无法读取/导出；错误映射为封闭非敏感类别；源库保持完整；无异常文本/路径/正文进入 UI/日志。
10. **明确禁止出现的结果**：半开库、部分明文输出、缺对象被当空库、锁定/过期后继续读取或导出、泄露认证细节、覆盖源库。
11. **需要采集的证据**：私库与 RMVAULT1 分别的错误/篡改/缺对象矩阵（不得混用）、锁定/过期快照测试、目录树与唯一标记扫描、UI/日志记录、独立审查。
12. **责任任务**：主要 V01、K03；协作 K02、V03、I01、S02、S04、Q04；阶段门 G1、G3、G4。
13. **独立复核角色**：独立密码学审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（失败关闭原型）；G3（错误/篡改无可信新库）；G4（锁定与过期快照读写验证）。
15. **失败影响范围**：`RELEASE_BLOCKER`；缺私库直接测试为 `PENDING_EVIDENCE`（不提升为通过）。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-006 改密与中途终止、旧口令/旧备份及锁定密钥引用
1. **验证编号**：TC-006
2. **对应 SP 编号**：SP-009、SP-028
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-010、TB-014
5. **安全目标**：改密先验证旧口令；重新包裹同一随机主密钥并重认证索引，`.enc` 对象不变；中断只留完整旧版或新版；明确旧备份/旧导出仍可解密、改密不撤销旧备份。
6. **前置条件**：虚构私库及完整旧目录/旧 `vault.meta` 备份、旧加密导出；可注入保存/替换/fsync/空间不足/取消/强杀断点；全新/旧会话。
7. **虚构测试数据**：虚构人物与头像、主密钥包裹头、旧/新口令（含组合字符与过短新口令）、旧库备份与旧导出副本、旧会话快照；不包含任何真实资料。
8. **反例或故障条件**：错当前口令、过短/非法新口令、`_wrap`/原子替换/目录 fsync/磁盘满/取消/进程强杀中断、旧会话持旧头提交、改密后尝试旧口令与旧备份。
9. **预期安全行为**：旧口令不能开新 meta；新口令可开且对象字节不变；中断后磁盘为完整旧版或完整新版，无半写 meta/无明文残留；旧备份仍可用旧口令解密且 UI/文档明确披露“不撤销旧备份”，提供泄密另建新库迁移指引。
10. **明确禁止出现的结果**：宣称改密撤销旧备份、半写 meta、旧会话提交成功、改密失败写入明文/密钥、删除/损坏对象、主密钥未预期轮换导致旧内容不可解而误导成功。
11. **需要采集的证据**：各断点前后 `vault.meta` 与 `.enc` 摘要、强杀/断电时间线、旧/新口令解锁结果、旧备份解密演示、UI 披露截图、日志扫描。
12. **责任任务**：主要 V03、V02；协作 K02、S02、U05、Q02；阶段门 G4、Q02。
13. **独立复核角色**：Q04 独立安全复核 + 独立存储/密码学审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G4（改密、旧备份披露与中断恢复）；Q02（故障注入）。
15. **失败影响范围**：`RELEASE_BLOCKER`（数据损坏/旧备份安全误导/改密后旧口令仍开新库）；仅非安全可用性问题经安全验收后按 `FEATURE_BLOCKER` 处置，不得掩盖数据风险。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-007 导入新加密库、资源不足、归档边界与无明文暂存
1. **验证编号**：TC-007
2. **对应 SP 编号**：SP-003、SP-004、SP-026、SP-034
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-011、AS-016
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-010
5. **安全目标**：先完成认证再进入 gzip/PAX tar；严格限制成员/路径/类型/数量/解包字节；验证全部成员后仅原子创建/发布新加密库；包口令与新库口令分开，无明文暂存，超限或失败保留原件且无可见半成品。
6. **前置条件**：F01 合法虚构包与敌意归档夹具；受测 Android 导入服务；限制模拟内存/磁盘/取消/权限撤销；全新目标库目录。
7. **虚构测试数据**：合法虚构人物/模板/头像包；超 `512MiB` 文件、超 `1GiB` 解包、超 `100000` 成员；PAX 超长路径、绝对/`..`/反斜杠/NUL、重复/规范化冲突、隐藏 `people/.hidden.md`、符号/硬链接、FIFO/设备、非法时间戳、未知 `ai/`/`tools/` 成员；虚构唯一标记。
8. **反例或故障条件**：认证失败、截断/伪长度、解压炸弹/超限解包、畸形 PAX/重名、隐藏/链接/特殊项、导入中强杀、磁盘满/ENOSPC、I/O 错误、权限撤销、重复回调、包口令与新库口令相同/不同。
9. **预期安全行为**：认证未完成绝不解析归档；超限/畸形/危险成员在可见发布前拒绝；目标不覆盖已有内容；成功仅产生完整新加密库；包口令与新库口令分开；无明文临时文件/目录；失败清理或明确报告外部残留状态并保留原件。
10. **明确禁止出现的结果**：未认证流进入解析器、明文暂存/目录（不得照搬 Linux `.forest-import-*`）、可见半成品、跳过认证处理超大包、包口令与新库口令混用、持久目录授权、覆盖已有目标、隐藏成员被接受。
11. **需要采集的证据**：构造归档夹具结果、峰值内存/耗时/上限失败记录、逐阶段强杀故障注入、应用私有/缓存/外部存储唯一标记扫描、源/目标目录树与摘要。
12. **责任任务**：主要 I01、I02、I04；协作 I03、K01、V01、V02、S01、S02、S03、Q02；阶段门 G1、G3、G4。
13. **独立复核角色**：Q04 独立安全复核 + 独立存储/归档审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（资源限额与原型）；G3（认证/畸形拒绝无新库）；G4（导入新加密库闭环与故障）。
15. **失败影响范围**：`RELEASE_BLOCKER`（认证前解析、明文暂存、覆盖/半成品）；设备资源上限未实测为 `PENDING_EVIDENCE`；若仅超限设备拒绝且原件保留，须在支持范围/更新门确认，不得以跳过认证规避。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-008 导出成功判定、源数据变化与读回摘要/时间/格式/排除项
1. **验证编号**：TC-008
2. **对应 SP 编号**：SP-004、SP-023、SP-079
3. **对应资产 AS 编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-017
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-010、TB-013
5. **安全目标**：Android 导出仅 D-002 全部条件满足时显示成功：一致源快照、目标密文读回、完整认证解密、成员集合/路径/字节长度/逐文件内容摘要、必要时间与格式语义、排除项一致；任一失败不成功，源库保留，禁明文暂存，外部残留报告状态。
6. **前置条件**：含 BOM/CRLF/未知字段/多行 Markdown/附件/头像/已知时间语义的虚构库；独立导出目标；可注入源修改、目标篡改、读回失败、取消耗时。
7. **虚构测试数据**：虚构库清单（路径、长度、SHA-256、mtime、成员类型）；隐藏 `.swap`、`.forest-*` 临时项、回收站、`ai/`、`tools/`、符号链接；导出中途修改源笔记/元数据/删除对象；目标被替换/截断/追加字节；虚构唯一标记。
8. **反例或故障条件**：源在导出中变化导致混合快照、源库并发提交、目标短写/篡改/替换、读回解密失败、成员缺失/多出/路径或长度或摘要或时间/格式不一致、排除项不符、取消耗时/空间不足、`verify=False` 类捷径、verify 失败残留目标。
9. **预期安全行为**：全部条件仅在源快照、目标读回与逐文件比较一致后显示成功；任一偏差明确失败且不得显示成功；不删除/改写源库；无明文暂存；外部残留/部分密文标记失败并报告处理状态；排除项与跳过统计真实；私有库 mtime 语义按三端冻结规则处理。
10. **明确禁止出现的结果**：仅因写入完成/结构解密成功就显示成功、忽略源摘要/长度/路径/时间/格式/排除差异、自动覆盖重试、删除源库、静默跳过或隐藏失败外部文件、用 Linux `_finish_export` 结构校验冒充 D-002。
11. **需要采集的证据**：源/目标前后清单（成员、路径、长度、SHA-256、时间语义）、伪目标/读回故障注入日志、源库前后摘要、UI 回执与无障碍文本、外部残留扫描报告。
12. **责任任务**：主要 I05、I04；协作 I03、I01、I02、K01、V02、S02、Q01、Q02；阶段门 G1、G4。
13. **独立复核角色**：Q04 独立安全复核 + 独立互操作/QA 复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（导出状态机原型）；G4（Q01/Q02 导出成功判定与故障）。
15. **失败影响范围**：`RELEASE_BLOCKER`（首版交换闭环与 D-002 任何失败误报成功）；时间格式语义未冻结为 `PENDING_EVIDENCE`，关闭前不得宣称满足。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-009 导出与外部授权撤销/目标替换/短写/独立提供方单密文
1. **验证编号**：TC-009
2. **对应 SP 编号**：SP-004、SP-026、SP-035、SP-079、SP-081
3. **对应资产 AS 编号**：AS-001、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-016
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-005、TB-006、TB-007、TB-010、TB-012、TB-013
5. **安全目标**：首版仅用户主动授权单个密文交换文件；选择器前锁定、返回重认证并绑定库/版本；拒绝短写/伪长度/撤权/目标替换/重复回调/不可验证写入；任何失败不得显示成功并保留源库；无持久目录授权/自动同步/外部工作库/明文中间件；提供方独立建模且可能保留密文，不得称仅在本机。
6. **前置条件**：受测 Android 系统选择器与本地/模拟云 DocumentProvider；虚构密文库与唯一标记；可撤销授权、短写、截断、替换、重复回调、离线无法确认目标等故障注入。
7. **虚构测试数据**：虚构单密文导出包与虚构人物/附件；非空目标的伪提供方、无限流/伪长度流、短写/截断流、撤权提供方、写入后替换/删除提供方、重复回调提供方；云端同步留存模拟；外部目录含虚构明文唯一标记。
8. **反例或故障条件**：进入选择器前未锁、返回后未重新认证/库已切换、 provider 中途撤权、短写/无限流/伪长度、写入后目标被替换、重复回调触发二次提交、请求持久目录/目录树权限、把明文暂存提供方目录、离线模式目标无法确认仍写、UI 未披露云提供方留存。
9. **预期安全行为**：授权前锁定并在返回后重认证/绑定原库版本；仅交付单个经验证密文；不请求/保留持久目录权限；任何撤权/短写/替换/重复/不可验证写入均失败且不报成功，保留源库并报告外部残留密文状态；失败/成功 UI 均说明提供方可能保留/云同步密文；离线无法确认本地目标时拒绝。
10. **明确禁止出现的结果**：持久目录授权/目录树授权、自动同步/上传、外部工作库、明文中间文件、锁后旧回调写入、短写/截断/替换后显示成功、宣称文件只存在本机、用临时权限延长当永久授权。
11. **需要采集的证据**：URI 权限审计与 Manifest/组件检查、选择器往返前后锁定/认证记录、提供方回调/撤权/短写/替换/重复注入日志、目标读回摘要、外部目录/缓存唯一标记扫描、UI 披露与无障碍文本、真机本地/云盘测试。
12. **责任任务**：主要 I03、I05；协作 S01、S02、S03、A03、I01、I02、K01、V02、U05、Q02、Q04；阶段门 G1、G4、G5。
13. **独立复核角色**：独立 Android 平台安全审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（授权与选择器原型）；G4（Q01/Q02 外部交接故障）；G5（候选真机/系统矩阵与披露）。
15. **失败影响范围**：`RELEASE_BLOCKER`（明文外泄、持久授权、错误成功、锁后写入）；单个提供方/系统差异无法满足时 `DEVICE_BLOCKER` 排除该目标或禁止该路径，不得弱化应用标准。
16. **当前验证状态**：`NOT_RUN`（Linux 本地导出相关测试仅 `TEST_PRESENT`，不替代 Android 提供方验证）

#### TC-010 路径包含、索引白名单、软链接/隐藏/限长读取
1. **验证编号**：TC-010
2. **对应 SP 编号**：SP-021、SP-027
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007
5. **安全目标**：拒绝绝对路径、空路径、`..`、非法路径/隐藏组件；逐段目录打开不跟随软链接，只读普通文件并限长；索引路径/对象 ID/保留期/大小受认证校验；不向 UI 暴露真实路径/裸密钥。
6. **前置条件**：虚构 Android 私库/导入目录与测试文件树；可注入文件/目录软链接、FIFO、超长文件、隐藏文件、索引恶意字段；设备文件系统支持情况记录。
7. **虚构测试数据**：虚构人物目录含 `../`、绝对路径、NUL/反斜杠/NUL 字节请求、目录/文件软链接、FIFO、`MAX_NOTE_BYTES+1` 文件、`people/.hidden.md`；变异索引含非法 oid、重复/缺字段、超 32MiB、非法 days、隐藏组件、`.forest-trash` 外部路径。
8. **反例或故障条件**：路径穿越请求、软链接在打开前后替换、目录被替换、超限/非普通文件、恶意索引字段/绝对路径/对象 ID 不代表仍在索引内、锁定后索引访问。
9. **预期安全行为**：所有越界/链接/特殊/隐藏项按规则拒绝或明确忽略；读取只限普通文件与上限；索引验证失败关闭且不半开；UI 只收逻辑视图不暴露真实路径/裸密钥；错误不含敏感路径差异。
10. **明确禁止出现的结果**：读取库外、跟随软链接/设备阻塞、越界/超长内容进入解析、接受非法对象 ID/路径/隐藏组件、将完整真实路径/裸密钥传给 UI/日志、把隐藏项当人物。
11. **需要采集的证据**：路径/软链接/特殊文件/限长/隐藏负例测试记录、索引变异矩阵、锁定前后访问记录、文件树与唯一标记扫描、错误 UI/日志。
12. **责任任务**：主要 V01、I02、K03；协作 V03、M01、I01、S03；阶段门 G1、G3。
13. **独立复核角色**：Q04 独立安全复核 + 独立存储/密码学审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（路径/索引原型）；G3（恶意库/导入拒绝无越界）。
15. **失败影响范围**：`RELEASE_BLOCKER`（库外读取或索引越界属机密性/完整性阻断）；无法在设备文件系统实现安全原语同时登记 `DEVICE_BLOCKER`；证据不足 `PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-011 原子提交、并发冲突、旧写拒绝、写入故障与进程死亡
1. **验证编号**：TC-011
2. **对应 SP 编号**：SP-022、SP-023、SP-028、SP-035
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-010
5. **安全目标**：提交先写不可变随机密文对象并同步，再同目录原子替换/新增认证元数据并同步目录；提交前核对预期库/会话/版本；并发旧写拒绝；在任意写入点进程死亡后只留完整旧版或新版，最多留未被索引引用的密文。
6. **前置条件**：虚构私库与至少两个对象/版本；可注入 temp 写入、fsync、rename、目录 fsync、删旧对象各点故障/强杀/短写/ENOSPC；可控双写者与外部并发修改模拟。
7. **虚构测试数据**：虚构笔记/头像双版本与旧快照；目标目录权限/空间不足/文件系统不支持原语模拟；外部修改/删除/替换与旧会话提交请求；唯一标记与完整文件摘要清单。
8. **反例或故障条件**：写对象后崩溃、替换 meta 前/后崩溃、目录 fsync 失败、短写/ENOSPC、双写竞争、旧会话/过期快照提交、外部编辑器修改、缺失硬链接/`renameat2`/`flock`/目录 fsync 原语。
9. **预期安全行为**：提交成功仅在持久化完成后返回；任一写入点失败/死亡重开只见完整旧版或完整新版；索引绝不引用半写对象；失败最多留未引用密文且可报告/后续经验证清理；冲突拒绝覆盖并保留双份供人工核对；平台原语不支持时失败关闭。
10. **明确禁止出现的结果**：索引指向半写对象或半库可见、旧写覆盖新版本、失败后仍宣称成功、自动回退为不安全复制/覆盖、清理未引用对象误删已提交对象、目录 fsync 失败后内存快照与磁盘不一致却继续写入。
11. **需要采集的证据**：各写入点故障注入/强杀时间线与重开摘要、并发双写与冲突拒绝记录、目录/文件系统原语矩阵、未引用密文审计与清理记录、源/旧版保留证据、设备掉电/存储错误记录。
12. **责任任务**：主要 V02；协作 K03、V03、S01、S02、M04、J02、I03、I05、Q02；阶段门 G1、G4、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立存储/密码学审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（原子提交原型与设备原语）；G4（Q02 进程死亡/并发故障）；G5（候选重验）。
15. **失败影响范围**：`RELEASE_BLOCKER`（数据损坏/旧版覆盖/半提交）；目标设备文件系统无法保证时 `DEVICE_BLOCKER` 排除设备，不得以不安全回退放行。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-012 批量写入失败、明文回滚不移植、无明文库/临时/导入残留
1. **验证编号**：TC-012
2. **对应 SP 编号**：SP-024、SP-025、SP-026
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011、AS-016
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-010、TB-014
5. **安全目标**：结构化批量修改全成或全败，中断不覆盖外部编辑；Android 不移植标准库明文回滚日志；首版不提供明文库/明文数据库/索引/缓存/草稿/文件回滚日志；崩溃/导入失败不残留明文临时或暂存。
6. **前置条件**：虚构 Android 加密库与批量速记/编辑操作；可注入第二项写入失败、`BaseException`/强杀、磁盘满、取消、外部修改；虚构唯一标记扫描应用私有目录/缓存/外部路径。
7. **虚构测试数据**：多个虚构人物/字段批量修改与旧版本摘要；标准库明文目录/`.forest-*.tmp`/`.forest-capture.rollback`/`.forest-import-*` 风险样本（仅作禁止对照）；唯一标记串；已有外部修改的虚构人物文件。
8. **反例或故障条件**：批处理第二项失败、`KeyboardInterrupt`/强杀、恢复时外部文件既非旧版也非目标、导入崩溃、明文导出/暂存路径误入 Android、写入残留临时文件/回滚日志、扫描发现明文唯一标记。
9. **预期安全行为**：Android 加密批量提交按认证索引“全成或全败”，失败保留旧完整版本且不静默覆盖外部编辑；不生成明文回滚日志/草稿/明文库；应用目录、缓存、导入/导出临时路径与备份扫描零明文标记；仅用户显式确认的加密库变更持久化。
10. **明确禁止出现的结果**：部分提交可见、自动覆盖外部编辑、保留明文 `.forest-capture.rollback` 或 `.forest-*.tmp`/`.forest-import-*`、首版打开/创建明文标准库或明文导出、把 Linux 标准库明文行为当 Android 规格、恢复确认默认自动执行。
11. **需要采集的证据**：批量失败/强杀/外部修改测试、应用私有/缓存/外部路径唯一标记扫描、回滚/恢复状态机记录、Linux 差异对照（GAP-008/009/013/014）、UI 确认记录。
12. **责任任务**：主要 V02、V03、S01；协作 M04、I03、I04、S03、S04、Q02；阶段门 G1、G4、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立存储审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（无明文库/无明文状态基线）；G4（批量失败/恢复）；G5（备份与外部扫描）。
15. **失败影响范围**：`OUT_OF_SCOPE` 的明文库/明文机制若进入首版立即升级为 `RELEASE_BLOCKER`；批量数据损坏/外部覆盖为 `RELEASE_BLOCKER`；证据不足 `PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-013 回收站映射、恢复不覆盖、保留期、永久删除与对象篡改
1. **验证编号**：TC-013
2. **对应 SP 编号**：SP-029、SP-030、SP-031
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-010
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-010
5. **安全目标**：回收虽为认证索引映射但恢复不覆盖同名；永久删除按确认删除对象及无主头像；加密库磁盘无明文 `.forest-trash/` 目录；保留期受控；篡改/损坏回收对象拒绝。
6. **前置条件**：虚构标准库与加密库对照环境、Android 虚构加密库；可注入同名恢复目标、保留期到期、永久删除确认、对象篡改、链接/不覆盖原语失败。
7. **虚构测试数据**：虚构人物与头像、回收 token/保留期（7/30/90/0 天）；同名恢复目标；被篡改/截断的回收对象；无主头像；标准库 `.forest-trash` 对照（仅 Linux）。
8. **反例或故障条件**：恢复时同名已存在、恢复目标为软链接/文件、保留期边界/到期清理、未确认永久删除、删除后头像归属错误、加密库出现明文回收目录、对象截断/篡改、不支持 `renameat2` 时尝试不安全复制移动。
9. **预期安全行为**：恢复不覆盖并保留冲突提示；永久删除需明确确认且校验归属；加密库只通过认证索引映射，磁盘不创建 `.forest-trash`；标准/加密测试分别验证且不混用；保留期策略明确；篡改拒绝；平台不支持安全原语时失败保留原件。
10. **明确禁止出现的结果**：覆盖同名、恢复/删除不确认、加密库创建明文回收目录、误删非无主头像、接受标准库测试当加密回收测试、永久删除宣称介质级擦除、原语失败时复制回退。
11. **需要采集的证据**：标准/加密回收、恢复冲突、保留期、删除/头像归属、篡改矩阵；磁盘目录清单与唯一标记扫描；`renameat2`/不覆盖创建故障注入；UI 恢复/永久删除确认与无障碍文本。
12. **责任任务**：主要 V03、U06；协作 V01、V02、S02、Q02；阶段门 G3、G4。
13. **独立复核角色**：Q04 独立安全复核 + 独立存储审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G3（回收/恢复只读边界）；G4（永久删除/保留期/互操作）。
15. **失败影响范围**：`RELEASE_BLOCKER`（覆盖/误删/明文回收目录）；测试仅标准库通过而缺加密证据为 `PENDING_EVIDENCE`；原语不支持且 fail-closed 可列 `DEVICE_BLOCKER`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，且 `test_changed_trash_kept` 仅标准库）

#### TC-014 归档隐藏成员、跳过计数、交换排除与双端导入导出差异
1. **验证编号**：TC-014
2. **对应 SP 编号**：SP-034
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-011、AS-017
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-007、TB-012、TB-014
5. **安全目标**：导出/导入成员白名单严格，拒绝隐藏/穿越/重复/链接/特殊项；排除回收站、隐藏、`ai/`、`tools/` 与未授权项并在 UI 准确报告；Android 不沿用 Linux `.forest-*` 静默不计数口径。
6. **前置条件**：虚构库含隐藏/临时/回收/`ai/`/`tools/` 项；构造导入归档含 `people/.hidden.md`、PAX 长路径、重名、超限；独立导出/导入目标。
7. **虚构测试数据**：虚构文件树与归档夹具有 `.swap`、`.forest-abc.tmp`、回收站项、`ai/`、`tools/`、隐藏成员、软链接、重复成员、PAX 长名、超限条目；唯一标记与完整期望排除/跳过清单。
8. **反例或故障条件**：导入接受隐藏成员/临时文件、导出静默遗漏临时项未计入跳过、回收站或 `ai/`/`tools/` 进入包、UI 跳过数错误、绝对/重复/链接/特殊项被忽略、解包超出限制。
9. **预期安全行为**：导入拒绝隐藏成员及全部危险项；导出严格排除规定类别并显示范围/实际跳过数，不静默隐藏遗漏；包内仅 `_template.md` 与 `people/...` 普通文件/目录；Android D-002 排除项符合规定且失败不显示成功。
10. **明确禁止出现的结果**：`people/.hidden.md` 被导入、隐藏/回收站/`ai/`/`tools/`/临时项进包、跳过计数漏报、用标准库/加密库本地测试冒充交换排除、未认证归档进入解析。
11. **需要采集的证据**：归档成员目录/拒绝记录、导出文件成员与跳过清单、Linux 差异证据（GAP-009/013）、UI 范围与跳过报告、构造归档负例与唯一标记扫描。
12. **责任任务**：主要 I01、I02、I04、I05；协作 U05、V02、V03、Q01、Q02；阶段门 G1、G3、G4、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立互操作/QA 复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G3（恶意归档拒绝）；G4（Q01 双向排除清单）；G5（候选展示/验收）。
15. **失败影响范围**：`RELEASE_BLOCKER`（隐藏/排除项泄露、未认证解析）；仅跳过计数展示错误在核心安全通过后可 `FEATURE_BLOCKER`，但不得静默误导。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-015 Markdown 无损往返、畸形结构、只读隔离与一致性检查边界
1. **验证编号**：TC-015
2. **对应 SP 编号**：SP-032、SP-033
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-010
4. **对应信任边界 TB 编号**：TB-002、TB-003、TB-005、TB-006、TB-007、TB-010
5. **安全目标**：Markdown 保留 BOM/CRLF/LF/末尾换行/注释/未知字段/原值，编辑只改目标行；畸形/重复键/超长/复杂结构只读或整项拒绝不静默改写；打开/校验覆盖密文对象/索引/引用/快照，缺对象/无效索引不得半开。
6. **前置条件**：F02/(Linux 基准)虚构 Markdown 语料与 Android 候选解析器/库；可注入缺对象、索引无效、非 UTF-8、未闭合 frontmatter、损坏对象、锁定快照。
7. **虚构测试数据**：含 BOM、CRLF/LF、末尾无换行、注释、未知字段、多行正文、重复键、日期边界、超长文本、深层/别名结构、非 UTF-8、未闭合 frontmatter 的虚构人物/模板；缺对象/坏索引/损坏密文库；唯一标记。
8. **反例或故障条件**：读写前后字节差异、静默丢未知字段/注释/换行、畸形结构被接受改写、解析器接触未认证流、缺对象/无效索引半开、损坏库读取部分人物、一致性检查修写数据/只读检查 `read_bytes` 无保护。
9. **预期安全行为**：未改文件逐字节相等、编辑差异仅限目标行；未知字段保留；复杂/畸形结构明确只读或整项拒绝；打开私库验证全部对象/索引/引用/快照，缺对象或索引无效失败关闭；校验只读不删残留；错误不含内容。
10. **明确禁止出现的结果**：静默改写/丢字段、把畸形 Markdown 当正常数据提交、库半开或部分人物可见、自动删除坏文件/临时文件、以 Linux `check.run` 只覆盖顶层明文当作 Android 校验、解析未认证流。
11. **需要采集的证据**：F02 前后字节/字段清单、畸形/超限/别名负例、库完整性失败矩阵与目录树、锁定前后只读校验记录、Linux 测试归属核对（`check.run` 专用测试未定位）。
12. **责任任务**：主要 M01、V01；协作 F02、V03、I02、Q02；阶段门 G3、G4。
13. **独立复核角色**：Q04 独立安全复核 + 独立领域/存储审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G3（畸形只读/私库校验不半开）；G4（Q01 无损往返与编辑）。
15. **失败影响范围**：`RELEASE_BLOCKER`（静默丢失/半开/错误改写）；复杂结构支持范围不足可在保留只读/拒绝后按计划决策，但未关闭前为 `FEATURE_BLOCKER`/`PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，且未见 `check.run` 专用测试）

#### TC-016 核心转储、调试、崩溃、日志/设置与唯一标记扫描
1. **验证编号**：TC-016
2. **对应 SP 编号**：SP-041、SP-042、SP-043、SP-044
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
4. **对应信任边界 TB 编号**：TB-003、TB-004、TB-005、TB-012、TB-013、TB-014
5. **安全目标**：release 不可调试、无诊断上传/转储；异常、崩溃、日志、系统报告与设置不含笔记、人名、路径、口令、密钥、请求体、计数关联标识或唯一标记；设置仅白名单、私有、无敏感状态，日志仅固定事件码。
6. **前置条件**：虚构签名候选 release APK 与支持 ARM64 真机/模拟故障；虚构唯一标记、虚构聊天/笔记/口令；已知厂商崩溃收集/系统日志行为记录。
7. **虚构测试数据**：含唯一标记的人名/笔记/模型回答/口令；故意触发解析异常、原生崩溃、ANR、调试附加、系统日志/崩溃报告、异常值/符号链接日志、查看设置文件与备份。
8. **反例或故障条件**：生产包可调试、诊断 SDK 上传、异常钩子打印原文/路径、原生崩溃/tombstone 含内存标记、日志字段名任意/计数关联、设置含敏感状态/路径且可被备份、`os.open` 跟随既有路径/权限宽、`FLAG_SECURE` 不覆盖崩溃报告。
9. **预期安全行为**：release 不可调试且无远程诊断；崩溃/日志/系统报告/设置/备份扫描零虚构标记、零口令/人名/路径/请求体/关联计数/原始异常；设置字段白名单且只存必要私有偏好、无备份；日志固定事件码/有限枚举、失败路径不泄露。
10. **明确禁止出现的结果**：标记出现在 logcat/tombstone/core/系统报告/剪贴板/备份/日志/设置；异常原文或请求体打印；日志字段名/短值编码关联信息；设置保存口令/密钥/敏感状态或进入云备份；调试包可存真实资料；以生产标志或 `FLAG_SECURE` 单独证明无泄露。
11. **需要采集的证据**：APK/Manifest/调试标志、依赖/SDK 远程诊断审计、崩溃/tombstone/系统报告扫描、日志字段与设置文件审计、备份/迁移唯一标记扫描、设置权限与符号链接测试。
12. **责任任务**：主要 S04；协作 S01、S03、A04、R01、Q04；阶段门 G1、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立发布工程复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（转储/崩溃/日志原型与唯一标记）；G5（候选真机/系统报告与发布）。
15. **失败影响范围**：`RELEASE_BLOCKER`；具体机型系统收集差异无法验证时 `DEVICE_BLOCKER` 排除该设备；缺日志/崩溃证据为 `PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，且未证明真实 core/ptrace 阻断）

#### TC-017 锁定、屏保、主动锁、首帧遮盖与重新认证
1. **验证编号**：TC-017
2. **对应 SP 编号**：SP-045、SP-046
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-004、TB-005、TB-008、TB-009、TB-010
5. **安全目标**：支持手动、锁屏、离前台、换库、闲置至多 10 分钟锁定；首帧先遮盖并撤销会话，再清视图/引用/停止敏感任务；恢复必须重新认证；锁后旧提交不得发布。
6. **前置条件**：已解锁虚构 Android 库含人物/笔记/头像；可触发手动锁、锁屏、退后台、闲置计时、进程死亡、错误/正确口令恢复；真机录屏与无障碍节点采集。
7. **虚构测试数据**：虚构人物/关系/头像与唯一标记；虚构在途搜索/导入/导出/模型/速记回调；错误口令、正确口令、取消、系统锁屏事件；空闲时间边界。
8. **反例或故障条件**：锁定时先隐藏后清理慢导致闪屏/残影、锁后密钥/界面节点/搜索结果仍可读、错误口令恢复、取消路径退出不彻底、锁屏/离前台未遮盖、闲置超过 10 分钟未锁、旧提交在锁后发布、锁定前缓存快照被误用于跳过重新认证。
9. **预期安全行为**：锁定入口立即遮盖并撤销会话、取消任务、清视图/引用、停止敏感进程；首帧/录屏/最近任务无旧内容；恢复必须重新认证，错误口令失败；锁后旧请求无权发布；取消/退出按关闭流程清理。
10. **明确禁止出现的结果**：锁定后仍可读/写旧库、首帧闪现旧画面、旧会话/旧缓存快照未重新认证即可读取、锁屏/退后台延迟暴露、Passkey/无障碍节点仍暴露旧内容、错误口令显示认证细节。
11. **需要采集的证据**：录屏逐帧/首帧截图、无障碍节点 dump、锁定/解锁/错误口令/取消记录、锁前后文件与内存引用审计、闲置计时/后台事件日志、旧提交拒绝记录。
12. **责任任务**：主要 S02；协作 S03、U01、U03、J01、S04、Q02；阶段门 G1、G2、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立无障碍/平台复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（锁状态机/首帧原型）；G2（锁屏视觉样板）；G5（候选真机/无障碍全矩阵）。
15. **失败影响范围**：`RELEASE_BLOCKER`；特定机型生命周期/锁屏差异不通过时 `DEVICE_BLOCKER` 排除设备，不得放宽锁定标准。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`；不得以 `test_lock_dialog_real` 证明首帧无残影）

#### TC-018 锁定与异步回调、切库与迟到结果、关闭退出模型停止
1. **验证编号**：TC-018
2. **对应 SP 编号**：SP-047、SP-075
3. **对应资产 AS 编号**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-012、AS-013、AS-014、AS-015
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-008、TB-009、TB-010、TB-011
5. **安全目标**：锁定与切库先遮盖并撤销会话，再取消在途搜索/导入/导出/模型/速记请求、清视图引用、停止敏感进程；旧回调/旧结果凭会话与库版本拒绝，不显示/不提交到新库；关闭/退出保持同等清理。
6. **前置条件**：已解锁虚构库 A/B；在途模型流式回答、速记批处理/回调、搜索/导入/导出任务；可注入锁定、锁屏、退后台、切库、关闭、强杀、迟到回调完成。
7. **虚构测试数据**：虚构库 A/B 中不同人物/唯一标记；在途回答/速记建议/导出目标；旧会话快照与旧任务完成对象；标准库→加密库等 Linux 对照场景（仅基线）。
8. **反例或故障条件**：锁后旧模型/速记回调完成并显示或提交、切库后旧结果串入新库、关闭未清助手历史/在途请求、标准库→加密库未停 `llama-server`、锁定时先锁库后隐藏导致残影、取消/强杀后迟到回调触发提交。
9. **预期安全行为**：锁定/切库/关闭先遮盖并撤销会话；旧任务完成对象/库标识/版本校验失败即丢弃；新库不显示旧库结果、不接收旧提交；锁后模型/速记敏感进程停止或撤销；关闭/退出不保留助手历史/答案/在途结果。
10. **明确禁止出现的结果**：旧回答/旧速记/旧搜索结果串库可见、锁后旧回调写库、关闭后助手历史/在途请求仍可恢复显示、标准→加密切换仍运行旧模型、仅清 UI 而未撤销会话、仅以 Linux 现状掩盖缺陷。
11. **需要采集的证据**：回调注入与对象身份记录、库切换前后视图/语义树对比、模型/进程存活与 socket/key 清理记录、关闭/强杀后状态扫描、旧提交拒绝日志（不含敏感内容）。
12. **责任任务**：主要 S02、S03；协作 J01、J02、M03、X03、X04、S04、Q02；阶段门 G1、G2、G4。
13. **独立复核角色**：Q04 独立安全复核 + 独立平台/模型隔离审查者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（锁定/切库会话撤消原型）；G2（切后台/视觉）；G4（J02 旧回调/并发提交）。
15. **失败影响范围**：`RELEASE_BLOCKER`（串库显示/锁后提交/旧结果泄露）；可选 AI/速记能力自身失败可另按 `FEATURE_BLOCKER`，但共享锁定底座失败必须升级为整版阻断。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，且助手锁定在途专门测试未定位）

#### TC-019 进程重建、旋转、后台恢复、语言重启与旧界面状态
1. **验证编号**：TC-019
2. **对应 SP 编号**：SP-049、SP-056
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-012、AS-013、AS-014、AS-015、AS-016
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-004、TB-005、TB-008、TB-009、TB-010
5. **安全目标**：Android 进程被杀/配置变更/旋转/后台恢复/重建必须从锁定首帧重新认证，不恢复旧明文界面/输入/回调；语言重启/重新打开不得经不安全 shell/Intent 携带旧会话；旧密钥/笔记/视图不得带入新进程。
6. **前置条件**：支持 ARM64 真机，开启系统开发者选项低内存杀进程、旋转、分屏、字体/语言变化、最近任务、锁屏重启/强杀；虚构库与唯一标记。
7. **虚构测试数据**：已解锁虚构人物/笔记/口令输入中的界面与唯一标记；旋转/字体变化/强制停止/进程死亡/后台恢复/设备重启样本；虚构 saved state/ViewModel 探针（仅在测试构建可观测，不进入发行包）。
8. **反例或故障条件**：旋转后恢复旧口令/正文/选中项、强杀后自动跳过解锁、最近任务/系统快照含标记、重启通过 Intent/shell 重开旧会话、saved state/ViewModel 保存敏感字段、进程重建前读库、语言重启保留旧进程密钥、后台恢复旧界面回调。
9. **预期安全行为**：任何重建/重启首帧只有锁定界面且未读库；恢复必经认证；旧明文输入/会话/视图/回调被丢弃；不通过不安全外部入口重开旧会话；系统快照/最近任务/ saved state 无敏感标记；认证后才按库版本重新加载。
10. **明确禁止出现的结果**：进程重建自动解锁或闪现旧界面、最近任务/系统快照含正文/口令/唯一标记、旧 Intent/shell 复用以带旧会话、saved state 保存敏感字段、背景恢复旧回调、语言重启复用旧密钥。
11. **需要采集的证据**：旋转/强杀/低内存/设备重启/语言变化/最近任务录屏与首帧截图、无障碍节点、saved state/应用文件唯一标记扫描、进程与文件描述符检查、认证记录。
12. **责任任务**：主要 S02、S03；协作 J01、J02、S01、S04、U01、Q03；阶段门 G1、G2、G3、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立无障碍/平台复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（重建/杀进程原型）；G2（视觉/旋转/最近任务）；G3（重启锁定无库可读）；G5（候选真机矩阵）。
15. **失败影响范围**：`RELEASE_BLOCKER`；单一机型/系统版本行为不符时 `DEVICE_BLOCKER` 排除该设备，不得以“已锁屏”声明代替真机证据。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，包含 `/proc`/`/bin/sh` 跳过项，不证明 Android 行为）

#### TC-020 备份恢复与版本升级、设备迁移排除及支持范围披露
1. **验证编号**：TC-020
2. **对应 SP 编号**：SP-044、SP-080、SP-082
3. **对应资产 AS 编号**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-004、TB-006、TB-007、TB-010、TB-013、TB-014
5. **安全目标**：云备份、设备迁移、跨平台传输、adb/厂商备份及卸载重装不包含私库、缓存、索引、草稿或敏感状态；恢复/升级后从锁定态重新认证；支持设备/系统版本范围明确冻结并披露输入法/辅助服务信任假设。
6. **前置条件**：旧版/新版候选 APK、虚构库及缓存/设置/索引/草稿唯一标记；目标云备份/设备迁移/adb/厂商备份/换机/升级恢复环境；支持设备矩阵（最低版本暂未冻结，初步 ARM64 有安全更新真机）。
7. **虚构测试数据**：含虚构人物/正文/头像的加密库、虚构缓存/索引/草稿/模型请求残留标记、设置路径/偏好、虚构 saved state/任务快照、旧版本备份与升级前库；支持/不支持设备清单。
8. **反例或故障条件**：备份/换机/迁移/卸载重装携带库/缓存/索引/草稿/敏感设置；升级后未锁定或绕过认证；旧备份恢复后误以为改密撤销；系统备份规则未覆盖云/设备迁移/跨平台传输；最低版本/机型未测试仍宣称支持；输入法/辅助服务信任假设未披露。
9. **预期安全行为**：备份/迁移/跨平台传输/换机恢复扫描零私库、零缓存、零索引、零草稿、零敏感状态；恢复/升级首屏锁定且必须重新认证，旧备份仍可能解密需披露；仅已验证支持设备/系统版本放行并公开信任假设/无障碍保留；不满足条件的设备排除而非放宽标准。
10. **明确禁止出现的结果**：任何备份/迁移/换机/重装包含库或可解密状态、恢复自动解锁或未认证读库、升级绕过认证/写明文、改密宣称撤销旧备份、未测试设备宣称支持、用关闭无障碍或隐藏信任假设通过、备份含模型/语音残留。
11. **需要采集的证据**：备份包/系统备份/设备迁移/换机/卸载重装前后文件与唯一标记扫描、升级/恢复首帧与认证记录、旧备份解密演示、备份规则配置与厂商行为记录、支持设备/系统版本与信任假设披露文本、真机矩阵。
12. **责任任务**：主要 S01；协作 S02、S03、A04、V03、S04、Q04、R02；阶段门 G1、G4、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立发布工程/设备复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（备份排除/恢复锁定原型）；G4（升级/恢复演练）；G5（候选设备/系统矩阵与披露）。
15. **失败影响范围**：`RELEASE_BLOCKER`（备份/迁移泄露、恢复绕过认证）；特定设备/系统不满足时 `DEVICE_BLOCKER` 排除设备；未测设备/厂商不列入支持。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，不等同 Android 备份/迁移证据）

#### TC-021 锁定与辅助服务节点、IME/剪贴板、屏幕/最近任务与状态重建
1. **验证编号**：TC-021
2. **对应 SP 编号**：SP-048、SP-054、SP-056、SP-082
3. **对应资产 AS 编号**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-004、TB-005、TB-008、TB-009、TB-010
5. **安全目标**：D-005 披露输入法/用户启用辅助服务信任假设并保留无障碍；锁定后 TalkBack/无障碍语义树不可读旧节点；敏感输入、状态重建、最近任务、录屏/投屏/分屏/覆盖层不泄露；禁止自动复制/自动填充/学习与剪贴板历史；`FLAG_SECURE` 不能单独证明安全。
6. **前置条件**：支持 ARM64 真机、系统/第三方 IME、TalkBack/开关控制/语音访问、剪贴板历史/预览、录屏/投屏/分屏/覆盖层；虚构口令/人物/正文/头像；最低系统版本暂不冻结但记录设备/补丁。
7. **虚构测试数据**：含唯一标记的口令/人物/正文/头像；恶意/可学习 IME 输入、剪贴板历史测试文本、TalkBack 焦点路径、屏幕录制/投屏/分屏/旋转/锁屏切换样本；虚构无障碍节点 dump。
8. **反例或故障条件**：口令/正文进入 IME 学习/云同步/自动填充/剪贴板历史或预览；锁屏后 TalkBack/辅助服务仍可读/操作旧节点；最近任务/分屏/录屏/投屏/切换动画显示旧内容；旋转/重建恢复敏感输入；以系统标志通过；通过禁用无障碍规避。
9. **预期安全行为**：受控输入不触发自动填充/学习/自动复制；显式复制风险披露且不默认自动复制；锁后清理无障碍语义节点/LiveRegion，TalkBack/开关控制不读旧人物/正文；敏感窗口首帧前遮盖并对录屏/最近任务/投屏/分屏暴露最小化；状态重建不恢复敏感输入；并披露输入法/辅助服务信任假设与支持范围。
10. **明确禁止出现的结果**：口令/正文/头像进 IME 云学习/键盘历史/剪贴板历史/自动填充/屏幕捕获；锁后无障碍可读/可操作旧内容；最近任务/截图/投屏显示笔记；以 `FLAG_SECURE` 单独作证；关闭无障碍规避验证；未披露信任假设。
11. **需要采集的证据**：录屏/首帧/最近任务/分屏/投屏截图、TalkBack/开关控制语义树与语音记录、IME/剪贴板/自动填充数据与日志检查、状态重建与旋转记录、敏感输入测试、设备/系统版本与披露文本。
12. **责任任务**：主要 S03；协作 S02、S01、S04、U01、U03、U04、M03、Q03、Q04；阶段门 G1、G2、G3、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立无障碍复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G1（敏感输入/锁后语义树原型）；G2（锁屏/视觉/屏幕捕获样板）；G3（状态重建/锁定可访问节点）；G5（候选全设备/无障碍矩阵）。
15. **失败影响范围**：`DEVICE_BLOCKER`（按 D-005 对未通过机型/系统版本排除，若共享实现缺陷或普遍泄露则升级 `RELEASE_BLOCKER`）；未披露信任假设阻断发布审查，`PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，不覆盖 Android IME/无障碍/屏幕行为）

#### TC-022 首版已有头像/附件无损保留、解码门禁与 P5 X06 新头像独立边界
1. **验证编号**：TC-022
2. **对应 SP 编号**：SP-050、SP-051
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-008
4. **对应信任边界 TB 编号**：TB-003、TB-004、TB-005、TB-006、TB-007、TB-008、TB-009、TB-011、TB-013
5. **安全目标**：Android 首版合法已有头像、附件及未改动字节无损保留；导入/导出/显示不得自动重绘、重新编码、删除元数据或改变内容；已有图片安全解码未经独立验收时仅显示姓名首字，不得使用未经批准的系统或第三方解码路径；禁止明文缩略图缓存与模型输入。用户新选头像、裁剪、重绘、去元数据及编码属于 P5 X06，不进入首版构建，未来独立验收。
6. **前置条件**：首版范围：虚构已有合法头像/附件（含原始字节、元数据与固定摘要）及受测 Android 导入/导出/显示组件；安全解码独立验收状态明确标记（未验收时只测首字回退、不得调用未批准解码）。P5 X06 独立范围：另设未来新头像选择/裁剪/重绘夹具与独立评审，不与首版混测；不含真实资料。
7. **虚构测试数据**：首版：带 GPS/相机/时间/注释/ICC 的既有合法虚构 JPEG/附件原始字节、透明 PNG、边界尺寸文件、唯一标记与前后 SHA-256/长度清单；未独立验收解码场景。P5 X06：未来新选头像输入、超大尺寸/伪造尺寸/非普通文件/符号链接、裁剪/重绘/无元数据 256×256 JPEG 预期输出（仅作未来独立测试数据）。
8. **反例或故障条件**：首版导入/导出/显示自动重绘、重编码、删除 EXIF/GPS/ICC/注释或改变既有头像/附件字节；静默损坏/丢失/转换；未经独立验收启用系统或第三方解码路径而非仅显示姓名首字；明文缩略图缓存/模型输入/日志外泄；因 X06 未启用而错误阻断首版既有文件无损保留或错误启用 X06；P5 X06 数据未按独立验收即进入首版。
9. **预期安全行为**：首版既有头像/附件在所有导入/导出/显示路径保持原始字节与未改动内容逐字节一致；不自动重绘/重编码/删元数据；安全解码未独立验收时仅显示姓名首字且不调用未经批准解码器；无明文缩略图缓存、无模型输入、无日志/外部泄露；X06 新头像路径不进入首版构建，首版无损保留不因 X06 未启用而受阻；未来 X06 通过独立验收后才可输出受限 256×256 JPEG 并去元数据，且不自动改写既有文件。
10. **明确禁止出现的结果**：首版既有头像/附件静默损坏、丢失、转换、自动重绘/重编码/删元数据或改变字节；未经独立验收使用系统/第三方解码路径显示；明文缩略图缓存、头像/附件进入模型/日志/外部；把 X06 提前进入首版构建或让 X06 自动处理已有文件；因 X06 未启用而要求阻断首版无损保留；未来 X06 输出保留原图/EXIF/GPS/ICC/注释。
11. **需要采集的证据**：首版既有头像/附件导入、导出、显示前后字节/长度/SHA-256 与元数据保持清单；未验收解码时仅首字回退、不调用未批准解码器的记录；应用私有/缓存/缩略图/外部唯一标记扫描；模型请求载荷无头像/附件证据。未来 X06 另采独立输出 JPEG 字节与 EXIF/ICC/注释扫描、像素/尺寸/格式负例、源链接/特殊文件与编码器独立复核。
12. **责任任务**：首版无损保留由主要 I04（导入/保留）/V01（库内存储）负责，协作 I05、V02、U03、M01、S03、Q02；显式解码门禁与首字回退协作 S03/U03；P5 X06 新头像能力另由 X06（未来独立评审）负责，不纳入首版任务链。
13. **独立复核角色**：首版无损保留与显示门禁由 Q04 独立安全复核 + 独立存储/图像审查者（非作者）；未来 X06 另由独立图像编解码/安全审查者 + Q04 独立复核；实际复核人待指派。
14. **对应阶段门**：首版无损保留/门禁：G1（数据模型与保留边界）、G3（导入/导出/显示回退）、G4（互操作无损字节）、G5（候选最终审计）；P5 X06：独立 P5 能力门，不提前进入首版任何门。
15. **失败影响范围**：首版既有头像/附件静默损坏、丢失、转换或明文泄露 = `RELEASE_BLOCKER`；解码未独立验收但正确回退姓名首字、不阻断首版无损保留；禁止未批准解码/明文缓存/模型输入若发生 = `RELEASE_BLOCKER`；未来 X06 未完成/失败 = `FEATURE_BLOCKER`（若提前进入首版或自动改写已有文件则升级 `RELEASE_BLOCKER`）。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，只作基线；Android 首版无损保留、解码门禁与 P5 X06 均未验证）

#### TC-023 不可信 Markdown/回答预览、外链确认、剪贴板与首版禁外部邮件
1. **验证编号**：TC-023
2. **对应 SP 编号**：SP-052、SP-053、SP-054、SP-055
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-012、AS-013、AS-016
4. **对应信任边界 TB 编号**：TB-002、TB-003、TB-005、TB-006、TB-007、TB-008、TB-009、TB-012、TB-013
5. **安全目标**：纯文本或受限原生 Markdown，禁 HTML/远程资源/可执行链接/自动外链；本地资源限根/限大小/像素，失败占位；复制仅纯文本且显式提示；首版禁自动复制、邮件/分享/外部代发，只交接单密文；不可加载内容不产生请求。
6. **前置条件**：虚构带恶意内容的笔记/回答草稿、虚构本地/远程图片/HTML/链接、虚构复制动作与系统剪贴板；Android 候选预览/渲染/复制组件；虚构唯一标记。
7. **虚构测试数据**：含 `<script>`/内嵌 HTML/远程 `http(s)` 图片/data/file/本地越界路径/超 8MiB/超 1200 万像素资源/畸形 Markdown、`http/https/mailto` 链接、脚本链接、仿冒目标主机、`?bcc=&attachment=` 地址、虚构模型回答与长正文；Android 首版测试检查无邮件/分享入口。
8. **反例或故障条件**：渲染器执行 HTML/脚本、自动加载远程图片或越界本地文件、链接未经确认自动打开、只允许范围外协议/带 userinfo 主机、复制自动发生或写入富文本/未提示、长正文静默进剪贴板、Android 存在邮件/分享/外部代发入口、外部 Intent 隐式带正文。
9. **预期安全行为**：预览/回答按受限 Markdown 渲染，HTML 当文本、图片空白或限根占位，不加载远程/越界资源；链接仅在 Linux 现状确认后有限协议，Android 首版无外链入口；复制只显式操作纯文本并告知管理器可能留存；无自动复制/填充；Android 首版无邮件/分享/外部代发，若未来外部交接仅单密文并受 TC-009 约束。
10. **明确禁止出现的结果**：HTML 执行/远程资源请求/本地越界/路径穿越资源加载、链接自动打开或任意协议、userinfo/参数注入、自动复制/富文本泄露、剪贴板管理器留存未披露、Android 首版有邮件/分享/外部代发/隐式 Intent 外发入口。
11. **需要采集的证据**：恶意 Markdown/资源请求记录、渲染输出与截图、链接确认 UI/协议拒绝矩阵、复制 MIME/剪贴板内容与提示、Android Manifest/Intent/组件与页面入口审计、独立安全复核。
12. **责任任务**：主要 U03、M01、U05；协作 S03、S01、I03、D02、Q03、Q04；阶段门 G2、G5。
13. **独立复核角色**：Q04 独立安全复核 + 独立无障碍/UX 复核者（非作者）；实际复核人待指派。
14. **对应阶段门**：G2（预览/链接/复制必需体验）；G5（候选页面与关闭外部入口审计）。
15. **失败影响范围**：`RELEASE_BLOCKER`（HTML 执行/远程请求/自动复制/外部代发/数据外泄）；非安全文案/可用性问题经安全门后按 `FEATURE_BLOCKER` 处理。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，且部分测试属于 AnswerView/桌面环境）

#### TC-024 首版 AI/语音/模型运行时禁入、隐藏入口与核心 APK 网络/组件审计
1. **验证编号**：TC-024
2. **对应 SP 编号**：SP-077、SP-078
3. **对应资产 AS 编号**：AS-001、AS-004、AS-005、AS-006、AS-012、AS-013、AS-014、AS-015、AS-017
4. **对应信任边界 TB 编号**：TB-002、TB-004、TB-005、TB-006、TB-011、TB-012、TB-013、TB-015
5. **安全目标**：首版 APK/依赖树/原生库中无 AI/语音/模型运行时、无隐藏入口/条件启用；核心首版无 `INTERNET`、统计/广告/远程崩溃/WebView/自动外链/隐式代发/远程字体；仅启动入口必要导出与用户主动单密文交换；L02 合并不自动解锁。
6. **前置条件**：固定工具链/依赖锁的候选 APK 与 SBOM（A04/R01）；虚构唯一标记；受测 ARM64 真机离线环境；可检查 Manifest/组件/原生库/依赖/资源/运行流量。
7. **虚构测试数据**：带唯一标记的虚构库/导出测试文件；各候选依赖与构建配置；关闭网络的受控环境；测试用伪造外部 Intent/provider/SDK 探针（仅在测试环境，不带真实资料）；Linux 现状文档证据仅作对照。
8. **反例或故障条件**：APK 含 `INTERNET` 权限/隐藏导出组件/服务/深链/模型或语音 `.so`/llama/语音运行时/启用开关/条件编译死入口；第三方 SDK 统计/崩溃上传/WebView/远程字体/自动更新；隐式 Intent/提供方/SDK 间接外发；L02 合并自动打开语音或 X02/X05 入口；核心路径含非必要导出。
9. **预期安全行为**：合并 Manifest/依赖树/SBOM/原生库/资源/最终 APK 证明无上述禁入项；核心运行仅本地路径，无统计/广告/远程崩溃/WebView/远程资源/自动外链/隐式代发；组件仅必要启动入口导出且忽略外来载荷；L02 合并仅触发独立差异审查，不自动解锁任何语音/模型能力。
10. **明确禁止出现的结果**：任何模型/语音/AI 依赖或原生库/隐藏入口进入首版；`INTERNET`/联网 SDK/隐式外发；WebView/统计/广告/远程崩溃/远程字体/自动更新；仅靠源码字符串搜索或无入口声明替代最终 APK 证据；L02 合并自动开启 X05；测试假实现/调试代码进入发行包。
11. **需要采集的证据**：合并 Manifest 权限/组件/exported/intent-filter、依赖锁/SBOM/原生库表/符号/资源扫描、最终 APK 摘要与签名、离线运行流量与组件/Intent/provider 探测记录、测试替身缺席证明、L02 差异审查记录。
12. **责任任务**：主要 A04、S01、R01；协作 Q04、S04、L02 审查、Linux 维护者；阶段门 G5（构建/候选审计；A04 入口最早 P0 设计检查）。
13. **独立复核角色**：独立构建/来源复核者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G5（最终包、权限、依赖、网络与隐藏入口独立审计）；L02 合并独立审查门单独触发，不替代 G5。
15. **失败影响范围**：`RELEASE_BLOCKER`（模型/语音/隐藏入口/联网/间接外发进入首版）；Linux 文档扫描证据未定位本身为 `PENDING_EVIDENCE`（GAP-012），不因缺少该测试豁免 Android APK 审计。
16. **当前验证状态**：`NOT_RUN`（无 Android 构建/测试；Linux 相关测试仅 `TEST_PRESENT`，且未定位唯一联网模块扫描断言）

#### TC-025 可选模型沙箱、Landlock/Flatpak 失败关闭与同 UID 限制披露
1. **验证编号**：TC-025
2. **对应 SP 编号**：SP-061、SP-062、SP-063
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-012、AS-013、AS-014、AS-015
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-010、TB-011、TB-012、TB-015
5. **安全目标**：若 P5 独立启用隔离模型，必须无网络、无主目录/笔记库/任意文件/多余 FD 访问；Landlock/Flatpak 等附加隔离失败/缺失时失败关闭，不以独立进程名替代证明；明确同 UID/桌面残余风险并披露，不自动降级无沙箱运行。
6. **前置条件**：仅 P5 独立评审原型/未来候选，首版构建不链接模型；虚构模型与虚构探针；可注入沙箱工具缺失、Flatpak guard 失败、Landlock/seccomp 不可用或规则安装失败、网络命名空间异常。
7. **虚构测试数据**：虚构模型文件与只读句柄、虚构临时 socket 目录、虚构笔记/头像/主目录探针文件、虚构网络监听/连接测试；不含真实资料。
8. **反例或故障条件**：无 bwrap/Flatpak/沙箱仍启动、Landlock 探测失败但规则未安装仍启动、网络命名空间可连通、可读主目录/笔记/任意路径、多余 FD/端口可访问、子沙箱 guard 漏项、同 UID 进程读写内存/文件未披露。
9. **预期安全行为**：沙箱与附加隔离层任一失败即不启动模型；启动后探针无法读笔记/主目录/模型外文件、无法联网/监听 TCP/UDP、无可利用多余 FD；输出/日志不含请求体；未来界面明确披露同账户/主机残余风险，首版不存在该能力。
10. **明确禁止出现的结果**：无沙箱启动、降级到无 Landlock/无网络隔离环境、以进程名替代隔离证明、模型访问笔记/头像/任意文件/网络、同 UID 风险未披露、把 Linux 沙箱测试当作 Android 已实现。
11. **需要采集的证据**：未来隔离服务的独立身份/权限/FD/可调用服务/网络/日志/终止/资源限额探针结果、沙箱失败注入记录、Landlock/Flatpak guard 测试、进程树与 socket/端口清单、独立安全复核；首版仅保留“未链接”审计（TC-024）。
12. **责任任务**：主要 X01、X02（仅 P5）；协作 A04、S01、Q04；阶段门 P5 独立阶段（首版不适用/不交付）。
13. **独立复核角色**：P5 独立平台安全审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：P5 可选能力门（不进入首版 G1–G5 核心构建）。
15. **失败影响范围**：`FEATURE_BLOCKER`（阻断隔离推理能力；首版若链接任何模型/沙箱组件则升级为 `RELEASE_BLOCKER`，见 SP-078/TC-024）。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`；L02 未合并）

#### TC-026 模型完整性、自定义模型信任、参数白名单与沙箱内复验
1. **验证编号**：TC-026
2. **对应 SP 编号**：SP-064、SP-065、SP-068
3. **对应资产 AS 编号**：AS-004、AS-012、AS-013、AS-017
4. **对应信任边界 TB 编号**：TB-004、TB-005、TB-006、TB-011、TB-015
5. **安全目标**：预设模型固定大小/SHA-256；模型打开拒绝软链接并校验前后身份，启动前与隔离内复验完整摘要；参数白名单禁 WebUI/RPC/端口/模型下载/槽保存，环境清空；自定义模型首次明确信任记录与删除撤销；替换/未信任/失败不启动。
6. **前置条件**：仅 P5 可选原型/未来候选；虚构模型与哈希记录；可替换模型文件/软链接、注入参数、篡改哈希表、模拟缺失自检及沙箱内哈希失败。
7. **虚构测试数据**：虚构预设模型与 SHA-256、自定义模型、被篡改/替换文件、符号链接、伪造哈希记录文件、禁参数（`--port`/`-hf`/RPC/槽/RPC）测试输入、探针脚本；不含真实模型/资料。
8. **反例或故障条件**：模型校验后替换/软链接、哈希不符、未信任自定义模型、首次信任后删除记录、参数生成出现禁用开关、环境变量注入、沙箱内外摘要不一致、模型存在但自检失败。
9. **预期安全行为**：仅固定可信/明确首次信任且摘要一致的模型启动；启动前与隔离内复验；参数严格白名单且无危险开关、环境清空；自定义模型有明确记录/删除撤销；任何不符/失败拒绝启动并披露原因，不给网络/隐藏入口。
10. **明确禁止出现的结果**：未校验模型启动、验证后替换仍运行、默认信任任意自定义模型、危险参数/环境变量注入、删除后仍信任、读取不相关模型/路径、把 Linux 预设 Gemma 文本模型当作语音证据。
11. **需要采集的证据**：模型哈希/文件身份前后记录、替换/软链接/未信任/自检失败测试、参数生成白名单审计与运行命令行、自定义信任记录文件权限/删除行为、沙箱内复验日志；仅作 P5 材料。
12. **责任任务**：主要 X02；协作 X01、A04、S01、Q04；阶段门 P5 独立评审；首版不交付。
13. **独立复核角色**：P5 独立安全/模型完整性审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：P5 可选能力门（首版排除由 TC-024 验证）。
15. **失败影响范围**：`FEATURE_BLOCKER`（若模型代码进入首版则升级 `RELEASE_BLOCKER`）；模型来源/许可未确认 `PENDING_EVIDENCE`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`；L02 未合并）

#### TC-027 可选模型下载来源白名单、跳转/代理、哈希与用户确认
1. **验证编号**：TC-027
2. **对应 SP 编号**：SP-066
3. **对应资产 AS 编号**：AS-011、AS-012、AS-013、AS-017
4. **对应信任边界 TB 编号**：TB-004、TB-005、TB-006、TB-011、TB-012、TB-015
5. **安全目标**：仅用户明确点击时运行受控下载；仅 HTTPS 443 到允许的 Hugging Face 主机、逐跳限制跳转、不用系统代理；独占写 0600，大小/SHA-256 通过后原子替换，失败清理；不自动下载/更新。
6. **前置条件**：仅 P5/Linux 基线复核；虚构本地 DNS/HTTP 服务与代理配置；虚构模型元数据与哈希；受测下载器/网络隔离环境；禁止真实网络。
7. **虚构测试数据**：允许/非允许主机、HTTP、userinfo、非 443、重定向到禁止域、超跳转次数、无 Content-Length、超长/短读/哈希不符文件、已存在 `.part`/目标、取消与写失败模拟。
8. **反例或故障条件**：跟随禁止跳转、使用系统代理外发、未校验大小/哈希即 `os.replace`、残留半文件/覆盖已有目标、未点击自动下载、自动更新或读取本地任意路径、把下载文件当已验证模型启动。
9. **预期安全行为**：仅用户确认后对允许主机发起 HTTPS 443 请求，逐跳校验、禁代理；不完整/校验失败删除临时文件并拒绝；校验通过后才原子落定；不自动更新；Android 首版无下载能力（由 TC-024 核验），未来若启用需另立安全评审。
10. **明确禁止出现的结果**：自动下载/更新、越界跳转/代理外发、残留半文件被信任、跳过大小/哈希、用户未确认、把下载结果直接执行、首版 APK 含下载入口/联网权限。
11. **需要采集的证据**：假服务请求与跳转日志、代理配置检测、临时/目标文件前后摘要与权限、失败/取消清理记录、用户确认 UI 记录、首版 APK 无下载/权限证据。
12. **责任任务**：主要 X02（未来可选下载）；协作 A04、S01、R01、Q04；阶段门 P5 独立评审；首版由 SP-078/TC-024 排除。
13. **独立复核角色**：P5 独立网络/供应链审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：P5 可选能力门（未来下载另立安全评审；核心首版 G5 排除）。
15. **失败影响范围**：`FEATURE_BLOCKER`（可选下载能力）；若首版出现联网/下载入口或自动更新则升级 `RELEASE_BLOCKER`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`，且网络测试不可在本轮真实联网）

#### TC-028 可选模型 IPC 私有目录、每启新密钥、停止与内存输出
1. **验证编号**：TC-028
2. **对应 SP 编号**：SP-067
3. **对应资产 AS 编号**：AS-004、AS-012、AS-013、AS-016
4. **对应信任边界 TB 编号**：TB-003、TB-005、TB-006、TB-010、TB-011、TB-013
5. **安全目标**：模型通信仅经 0700 私有目录 Unix socket、无 TCP；每次启动生成新 API 密钥经管道注入只读文件不落盘；停止时清密钥、TERM 后 KILL、删 socket；模型输出只保留内存有限行、不写文件；取消/停止关连接。
6. **前置条件**：仅 P5 可选原型/Linux 基线复核；虚构模型与客户端；可注入软链接/杂项/其他用户 socket 目录、错误 Bearer、流式响应停止、进程不退出需 KILL、输出超限。
7. **虚构测试数据**：虚构 API key/socket 私有目录、错误/过期 Bearer 请求、流式响应与长响应行、虚构退出/卡死模型进程、虚构请求体与唯一标记；不含真实资料。
8. **反例或故障条件**：socket 目录非本用户/含软链接/杂项、无认证或错误 Bearer 被接受、固定/复用 API 密钥、TCP 端口监听、停止不杀进程/密钥或 socket 残留、输出写文件/含请求体/超 200 行长期驻留、客户端直连外部网络。
9. **预期安全行为**：仅本用户 0700 私有目录 Unix socket、目录项验证严格、认证失败拒绝；每次启动新密钥且不落盘；停止清密钥/TERM+KILL/删 socket；输出仅内存有限行且不含敏感请求体；客户端仅 `AF_UNIX`/Bearer/401。
10. **明确禁止出现的结果**：TCP/UDP 监听、宽权限/可跟随链接 socket 目录、固定或泄漏密钥、停止后模型仍运行或 socket/key 残留、输出/错误写盘、敏感请求/回答进日志、把 P5 测试当首版能力。
11. **需要采集的证据**：socket 目录权限/链接/杂项测试、端口/进程树、密钥每启变化与文件持久化检查、Bearer 失败日志（脱敏）、停止/流中关闭/KILL 记录、输出内存上限与文件系统无落盘扫描。
12. **责任任务**：主要 X01、X02；协作 S02、S04、Q04；阶段门 P5 独立评审；首版排除由 TC-024 核验。
13. **独立复核角色**：P5 独立平台安全审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：P5 可选能力门（核心首版不链接）。
15. **失败影响范围**：`FEATURE_BLOCKER`；若模型 IPC/代码进入首版或暴露 TCP/未认证接口则升级 `RELEASE_BLOCKER`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`）

#### TC-029 助手上下文模式、CHAT 历史/自由知识、提示注入、输出与外发边界
1. **验证编号**：TC-029
2. **对应 SP 编号**：SP-069、SP-070、SP-071、SP-072
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-012、AS-013、AS-016
4. **对应信任边界 TB 编号**：TB-002、TB-003、TB-005、TB-008、TB-009、TB-011、TB-012、TB-013
5. **安全目标**：Android 首版无助手（D-004）；若未来 P5 启用，ASK/DRAFT/TOPICS/CHAT 上下文边界明确，CHAT 历史与模型自身知识显式定义，用户可逐篇移除且空上下文按模式处理；笔记/输出均不可信，提示不能逃逸，输出不自动写回/发送，日志无正文/人名/计数关联；Linux 差异仅作基线。
6. **前置条件**：仅 P5 可选原型/Linux 基线复核；虚构笔记含 `</笔记>`、HTML、远程图片、脚本、链接、`?bcc=` 地址；假模型服务返回恶意 Markdown/JSON；虚构多轮 CHAT、ASK/DRAFT/TOPICS 与选人/标签操作。
7. **虚构测试数据**：含提示逃逸/标签伪造/多语言指令的虚构笔记；假模型恶意答案与 HTML/远程资源/图片/协议链接/邮件参数；多轮问题/回答（最近两层边界）、已移除人物历史、空上下文各模式测试输入；虚构人物/头像与唯一标记。
8. **反例或故障条件**：CHAT 历史泄漏到 grounded 模式、删除人物/切换库后历史仍带入、笔记闭合标签伪装系统提示、语言名注入、模型输出加载 HTML/远程图片/自动链接/脚本、地址参数注入、回答自动写回/自动复制/自动发送、日志记录请求/回答/人名/计数关联、Linux 文档称纯文本但实际 Markdown、首版存在助手入口。
9. **预期安全行为**：首版无助手/GUI/入口/依赖（TC-024）；P5 模式边界可审计，CHAT 最近历史仅 CHAT、grounded 不用问题带入无关内容，空上下文符合各模式声明；笔记包裹防逃逸、输出按安全 Markdown 渲染且无远程加载/自动外链，链接仅确认后有限协议，邮件只最小字段不自动发送；回答不自动写回；日志/错误无敏感内容；上下文可逐篇关闭、排除头像。
10. **明确禁止出现的结果**：提示逃逸/模型输出自动写库或发信/远程资源加载/脚本执行、CHAT 历史串入其他模式或切库残留、删除人物后仍带历史、日志含正文/人名/关联计数/异常原文、以文档“纯文本/不记得”掩盖实际行为、首版链接任何助手运行时。
11. **需要采集的证据**：假模型收到的上下文载荷、模式/历史隔离测试、笔记注入与语言名边界测试、渲染资源请求与链接确认记录、库 diff/剪贴板/日志扫描、Linux 文档差异对照（GAP-004/005/012）、首版 APK 无助手入口证据。
12. **责任任务**：主要 X03（P5）；协作 M04、S02、S03、S04、U05、Q04；阶段门 P5 独立评审；首版排除由 TC-024 核验。
13. **独立复核角色**：P5 独立安全/隐私审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：P5 可选能力门（核心首版 G5 仅核验无助手入口/模型依赖）。
15. **失败影响范围**：`FEATURE_BLOCKER`（助手能力）；若进入首版或发生自动外发/提示逃逸导致核心资料泄露则升级 `RELEASE_BLOCKER`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`；首版不含 AI 实现）

#### TC-030 速记临时身份目录、初筛分级、原文校验、逐条复核与原子提交
1. **验证编号**：TC-030
2. **对应 SP 编号**：SP-073、SP-074
3. **对应资产 AS 编号**：AS-004、AS-005、AS-006、AS-007、AS-008、AS-012、AS-013
4. **对应信任边界 TB 编号**：TB-002、TB-003、TB-005、TB-008、TB-009、TB-010、TB-011、TB-013
5. **安全目标**：Android 首版无速记/模型（D-004）；若未来 P5 启用，速记复用已校验模型/沙箱与私有鉴权 IPC，独立请求不含助手对话；用户输入原文+全库临时身份目录按 128 分批初筛，初筛不传人物笔记正文，只有明确匹配/选择才传正文并排除头像；模型输出限操作/字段/日期/不确定标记，逐条复核默认安全、原文校验、原子提交、旧回调拒收。
6. **前置条件**：仅 P5 可选原型/Linux 基线复核；虚构库含同名/别名/头像/>128 人/边界文本；假模型输出错源、错日期、承诺、农历、不确定、删除、单条坏行；可注入确认/取消/锁/切库/冷启动/旧回调。
7. **虚构测试数据**：虚构人物与头像、速记用户口述原文、临时身份 `p{i}` 目录与分批输入、匹配/手选人物、2000 字边界、冲突/不确定/删除建议、恶意模型输出；虚构唯一标记。
8. **反例或故障条件**：初筛发送人物笔记全文或头像、身份目录无临时编号/未分批、模型错配人物或日期、无出处/承诺/农历建议被自动接受、冲突/不确定/删除默认勾选、保存非原子/部分失败、旧回调在锁/切库后提交、速记携带助手对话、明文回滚/草稿残留。
9. **预期安全行为**：初筛载荷仅为临时身份目录（p{i}、name/aliases/org/role/location 等）与用户原文，不含人物笔记正文/头像；匹配/选中后 `detail` 才传所需正文；解析拒绝危险操作，`quoted` 情况按规则回退/标记；冲突/不确定/删除默认不勾选、删除需确认；保存原子统一，失败保留旧完整版本，锁/切库/取消拒收旧回调；速记不含助手历史、不写明文草稿/回滚日志。
10. **明确禁止出现的结果**：初筛批量发送正文/头像、超过 128 批次无控制、自动接受错人/不确定/删除/承诺/无出处项、部分提交/覆盖、锁后旧回调提交、速记写入明文回滚/草稿、把文本速记当语音实现、首版链接速记模型入口。
11. **需要采集的证据**：假服务端收到的初筛/详细请求载荷（验证无正文/头像）、分批记录、模型恶意输出解析结果、候选勾选与确认 UI/无障碍文本、失败注入/锁/切库/旧回调测试、保存前后库摘要、无明文残留扫描。
12. **责任任务**：主要 X04（P5）；协作 M04、V02、S02、Q04；阶段门 P5 独立评审；首版排除由 TC-024 核验。
13. **独立复核角色**：P5 独立安全/隐私审查者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：P5 可选能力门（核心首版 G5 仅核验无速记/模型入口）。
15. **失败影响范围**：`FEATURE_BLOCKER`（速记能力）；若初筛发送全库正文/头像或锁后提交进入共享路径则升级 `RELEASE_BLOCKER`。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`；`test_batched_discovery` 仅作为已读测试证据，未运行）

#### TC-031 L02 语音未来功能、合并差异审查门与不自动解锁
1. **验证编号**：TC-031
2. **对应 SP 编号**：SP-076
3. **对应资产 AS 编号**：AS-001、AS-004、AS-012、AS-013、AS-014、AS-015、AS-016
4. **对应信任边界 TB 编号**：TB-003、TB-004、TB-008、TB-009、TB-010、TB-011、TB-013
5. **安全目标**：首版完全无语音/麦克风/音频/转写入口（D-004）；L02 合并仅触发独立差异审查，不自动解锁 SP-076/X05；若未来审查，必须证明采集端与推理端隔离、仅按需显式录音、仅内存转写、可改文本逐条复核、取消/锁定/来电/撤权/崩溃/超时即停、无音频/转写历史。
6. **前置条件**：当前 L02 未合并状态；候选首版 APK/源码检查无麦克风权限/语音组件/音频库；未来模拟“L02 合并差异单”作为触发输入（不编造上游内容）。
7. **虚构测试数据**：首版 APK 权限/组件/依赖/资源扫描清单；未来虚构 L02 差异单、虚构音频/模型/清理路径审查模板；不含真实录音或音频文件。
8. **反例或故障条件**：首版含 `RECORD_AUDIO`/麦克风/语音组件/隐藏入口/系统云听写调用；L02 合并后未经独立差异审查直接解锁 X05/语音开关；无清理路径/只凭转写后截图声明安全；把文本速记或 Gemma 文本模型当作语音实现。
9. **预期安全行为**：首版证明无语音权限/入口/依赖/模型/音频能力；L02 合并只触发独立差异审查与重新安全门，未通过前 SP-076 保持 `BLOCKED`、X05 不可启用；任何未来语音设计与实现都须记录具体模型/音频流向/临时文件/清理验证并独立评审，不自动解锁。
10. **明确禁止出现的结果**：首版链接语音/麦克风/音频运行时或隐藏入口；L02 合并自动启用 X05/解除阻塞；以截图/描述替代清理证据；后台录音/系统云听写/音频落盘/历史记录；把 Linux 文本速记视为语音完成。
11. **需要采集的证据**：首版 APK 权限/组件/依赖/资源无语音审计结果；L02 合并 SHA/范围/差异单/测试/清理证据（若未来合并）；审查记录显示未自动放行；当前 L02 状态与缺失证据清单标 `UNCONFIRMED`/`BLOCKED`。
12. **责任任务**：主要 L02 合并差异审查/总指挥（D-007 阶段门）；协作 A04、S01、Q04、Linux 维护者；阶段门 P0 方案排除检查（首版无语音）与未来 P5 独立审查门。
13. **独立复核角色**：独立差异审查者 + Q04 独立安全复核（非作者）；实际审查人待指派，作者不得自批。
14. **对应阶段门**：P0（首版范围排除及 L02 阻塞登记）；未来 L02 合并触发的独立审查门与 P5 能力门，不得自动跨入。
15. **失败影响范围**：`FEATURE_BLOCKER`（未来语音能力保持禁用）；若首版出现语音/麦克风入口则升级 `RELEASE_BLOCKER`；L02 未合并/清理证据缺失为 `PENDING_EVIDENCE`/`BLOCKED`。
16. **当前验证状态**：`NOT_RUN`（`BLOCKED`；已读源码/测试未定位语音实现，不代表全仓不存在）

#### TC-032 构建依赖锁、CI 隔离、洁净构建、签名、升级与分发撤回
1. **验证编号**：TC-032
2. **对应 SP 编号**：SP-083
3. **对应资产 AS 编号**：AS-001、AS-002、AS-004、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
4. **对应信任边界 TB 编号**：TB-004、TB-006、TB-007、TB-012、TB-013、TB-015
5. **安全目标**：构建可重复、依赖锁/工具链固定且未校验即失败；CI 隔离、无发布密钥；SBOM/许可/来源与最终 APK 摘要可核；维护者离线签名和发布授权分离；双洁净构建比较未签内容；同签名单调升级，异常停止分发且不降级/旧库覆盖，同签名更高版本修复。
6. **前置条件**：候选源码提交、固定工具链与依赖锁、隔离 CI、维护者离线签名环境；虚构测试包/证书/升级链；不接触真实资料或发布密钥（演练使用测试密钥环境）。
7. **虚构测试数据**：固定提交/依赖锁/SBOM/许可证；两次洁净构建输出；篡改依赖/缺锁/不可信插件/CI 注入凭据/调试包/测试替身；测试签名证书/包名/版本号、重打包/降级/修复升级样本。
8. **反例或故障条件**：缺依赖哈希仍构建、依赖/工具链变更未解释、CI 可读取发布密钥、调试构建/测试假实现/SDK 统计进入发布包、双洁净构建未签内容不一致、签名/证书指纹/包名/版本/权限/原生 ABI 不符、重打包后未复验、降级安装、安全异常后继续分发/用旧库覆盖修复、密钥进入仓库/日志/模型。
9. **预期安全行为**：缺锁/校验失败即停止构建；CI 不接触发布密钥；SBOM/来源/许可/最终 APK 摘要绑定证据；双洁净构建未签内容一致或差异全解释；仅维护者离线签名批准的候选经最终包复验后受控分发；升级校验同签名身份与单调版本；发现问题停止新增分发、私下通知维护者、保留脱敏证据、禁止降级/旧库覆盖，以同签名更高版本修复并隔离恢复。
10. **明确禁止出现的结果**：未锁依赖/未知工具链构建发布、发布密钥进 CI/仓库/日志、调试包交真实资料、测试假实现/隐藏模型依赖/SDK 进发布包、签名后重打包未复验、不同签名/低版本升级、泄漏后继续分发或降级覆盖、用旧库掩盖故障。
11. **需要采集的证据**：提交/工具链/依赖锁哈希、CI 权限与密钥隔离审计、SBOM/许可/来源证明、双洁净构建未签内容比较报告、最终 APK 权限/组件/依赖/原生 ABI/摘要与证书指纹、签名授权记录、升级/重打包/降级拒绝测试、停止分发与修复演练记录。
12. **责任任务**：主要 A04、R01；协作 R02、R03、Q04、S04、项目维护者（离线密钥与发布授权）；阶段门 G5（候选复验前的构建/供应链准备与最终审计）。
13. **独立复核角色**：独立构建/供应链审查者 + Q04 独立安全复核 + 项目维护者发布授权（非执行作者）；实际复核人待指派。
14. **对应阶段门**：G5（R01/SBOM/签名与最终候选）、R02（升级/复验）、R03 停止分发与修复演练；构建基础设计属 P0/A04。
15. **失败影响范围**：`RELEASE_BLOCKER`（供应链/签名/最终 APK 差异/升级或撤回缺陷）；缺 SBOM/来源/复核证据 `PENDING_EVIDENCE`；任一密钥异常或签名身份不符立即停止分发，禁止降级/旧库覆盖。
16. **当前验证状态**：`NOT_RUN`（本轮无 Android 工程/构建/签名/测试）

#### TC-033 双端互操作、RMVAULT1 v1 固定、无损往返与三端协调验证
1. **验证编号**：TC-033
2. **对应 SP 编号**：SP-001、SP-002、SP-003、SP-004、SP-007、SP-009、SP-032、SP-034、SP-050、SP-079
3. **对应资产 AS 编号**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-017
4. **对应信任边界 TB 编号**：TB-001、TB-003、TB-004、TB-005、TB-006、TB-007、TB-008、TB-009、TB-010、TB-011、TB-012、TB-013、TB-014
5. **安全目标**：Android 首版固定 RMVAULT1 v1 与正式默认 Argon2id；Linux 默认参数虚构包→Android 导入→无改动导出→Linux check/受保护恢复，反向同验；未改文件逐字节相等、仅批准差异、排除项符合；首版合法已有头像、附件及未改动字节无损保留，不自动重绘/重编码/删元数据或改变内容；不改 Linux/Windows。
6. **前置条件**：F01/F02 虚构夹具与受测 Linux 检查工具、Android 候选实现、受保护 Linux 恢复临时位置；测试仅虚构数据，不真实联网；记录双端工具版本/构建摘要；首版已有头像/附件与 P5 X06 新头像测试分开。
7. **虚构测试数据**：空库、同名人物、中英文/组合字符/补充平面、多行 Markdown、未知字段、模板、既有合法虚构头像/附件（保留原始字节与元数据）、已删除项/回收站、隐藏/临时/`ai/`/`tools/`、时间语义样本；默认与负参数样本；唯一标记；P5 X06 新头像样本不纳入首版往返。
8. **反例或故障条件**：Android 自选替代格式、非默认参数、未改文件字节差异、静默丢字段/换行/时间语义、既有头像/附件被自动重绘/重编码/删元数据/转换或损坏/丢失/明文泄露、X06 新头像路径进入首版或自动处理既有文件、回收站/隐藏项混入、Linux 检查失败、双端自动合并/覆盖、初始化凭据/口令处理不一致、Windows 结论被臆测。
9. **预期安全行为**：双端按 RMVAULT1 v1/正式默认参数互验成功；未改文件逐字节相等、批准差异最小；首版既有头像/附件未改动字节逐字节一致且不调用自动重绘/重编码/去元数据路径；回收站/隐藏/`ai/`/`tools/` 不进出交换包；Linux check 与受保护恢复通过；源库不自动合并/覆盖；跨端口令 Unicode、错误/读回/时间/排除语义按 XC 记录冻结；P5 X06 新头像不进入首版构建；Windows 项明确 `UNKNOWN` 不代决策。
10. **明确禁止出现的结果**：改用其他等强格式、静默丢字段/未知数据/文件名、既有头像/附件静默损坏/丢失/转换/明文泄露或自动重编码/删元数据、X06 新头像路径提前进入首版、路径穿越/危险成员/隐藏成员进入、自动同步/覆盖、未验证就宣称互操作通过、把 Linux 明文恢复路径当作 Android 目标、修改 Linux/Windows 文件或发布 GitHub 消息。
11. **需要采集的证据**：Q01 双向报告、Linux check 输出、源/目标路径/长度/摘要/时间语义清单、既有头像/附件改动前后原始字节/长度/SHA-256 与元数据保持记录、无明文缩略图/缓存/模型扫描、夹具哈希与生成参数、Android 导入导出日志（无敏感原文）、未解释差异清单（应为零）。
12. **责任任务**：主要 F01、F02、I01、I02、I04、I05、Q01；协作 M01、M04、S02、S03、Q04；阶段门 G4、G5。
13. **独立复核角色**：独立互操作/QA 复核者 + Q04 独立安全复核（非作者）；实际复核人待指派。
14. **对应阶段门**：G4（所有支持样本往返无静默损失，含首版既有头像/附件无损）；G5（Q04 最终候选安全矩阵与 B1/L02 差异复核；X06 不提前进入首版）。
15. **失败影响范围**：`RELEASE_BLOCKER`（互操作失败/静默损失/既有头像附件损坏转换/格式被替换/覆盖或明文风险）；夹具/证据缺失 `PENDING_EVIDENCE`；P5 X06 新头像未启用不阻断首版无损保留；Windows 未核实项保持 `UNKNOWN` 不阻断单凭猜测。
16. **当前验证状态**：`NOT_RUN`（Linux 相关测试仅 `TEST_PRESENT`；无 Android 实现/真机验证；首版无损保留与 P5 X06 分开验收）

#### TC-034 Linux 现状基线复测、GAP 证据关闭与未确认项复核
1. **验证编号**：TC-034
2. **对应 SP 编号**：SP-010、SP-011、SP-077
3. **对应资产 AS 编号**：AS-001、AS-004、AS-005、AS-006、AS-011、AS-016、AS-017
4. **对应信任边界 TB 编号**：TB-003、TB-004、TB-005、TB-007、TB-012、TB-013、TB-015
5. **安全目标**：不把 Linux 文档差异、未定位测试、测试替身或未运行测试写成通过；逐项关闭 GAP-001–015 证据/决策，保持 Windows 未知，区分实现差异、文档表述、未完成调查、未找到测试证据、Android 更严格要求。
6. **前置条件**：B0 Linux 只读源码/测试环境、虚构库、离线；允许未来规划独立运行 Linux 测试但不属于本轮（本轮不执行）；Android 侧 GAP 关闭材料待后续任务提供。
7. **虚构测试数据**：虚构 Linux 库/导出/恢复样本、GAP 对照表、测试名清单、源码符号快照、Windows 状态列全为 `UNKNOWN`；不得引用真实资料。
8. **反例或故障条件**：将未定位测试判为不存在、将 `TEST_PRESENT` 判为通过、将 Linux 明文/旧备份/主密钥不轮换/错误分类等限制当 Android 保证、使用测试替身 KDF 代替真实参数证据、未复查路径/函数归属、未记录三端协调事项、代替 Windows 作决策。
9. **预期安全行为**：所有 GAP-001–015 有稳定编号、证据路径/符号、测试存在性状态、Android 决策、Windows `UNKNOWN`、责任平台、阻断判定和关闭条件；SP-010/011/077 未确认项保持 `UNCONFIRMED`/`PENDING_EVIDENCE` 直到有证据；Linux 测试复测只记录实际结果，不与 Android 验证混淆；跨端协调 XC-01–XC-07 单列。
10. **明确禁止出现的结果**：将未执行测试写成通过、将未找到证据写成确定不存在、将 Linux 限制降格为 Android 可接受标准、推测 Windows 实现、虚构源码符号/测试名、无说明重编号或删除风险、扩大授权修改 Linux/Windows/其他文件。
11. **需要采集的证据**：GAP-001–015 更新记录与源码/测试定位、Linux 复测运行记录（若未来获准执行）、未确认项清单、三端协调记录（Windows `UNKNOWN`）、独立复核签核记录；本轮仅文档级交叉检查，无运行证据。
12. **责任任务**：主要 A02/项目维护者；协作 Linux 维护者、A04、S04、Q04；阶段门 P0（基线差异审查）；未来 Linux 复测与 GAP 关闭进入相应 Q04/G5 材料。
13. **独立复核角色**：Q04 独立安全复核 + 总指挥独立审查（非作者）；实际复核人待指派。
14. **对应阶段门**：G0（文档基线与差异登记审查，当前未通过）；G5（最终差异关闭与 Windows/Linux 协调证据复核）。
15. **失败影响范围**：`PENDING_EVIDENCE`（未完成调查/测试证据缺失/差异未关闭）；发现关键安全差异未登记或虚拟通过则升级审查阻断；不把单端文档差异自动判为 Windows 缺陷（Windows `UNKNOWN`）。
16. **当前验证状态**：`NOT_RUN`（Linux 测试仅 `TEST_PRESENT`，本轮未运行；GAP/A02 文档待独立审查）

## 7. A02-4 责任、证据与阻断条件

### 7.1 口径与 OUT_OF_SCOPE / 首版排除规则

- 责任任务采用 `docs/android/Forest-Android-Tasks-v0.1.csv` 的任务编号与 D-007 映射（A04、S01–S04、I03–I05、Q01–Q02、Q04、R01–R03、K/V/F 等）；不虚构人员姓名。实际复核人由总指挥另行登记，作者不得自批；下列角色为复核职责分类。
- `Requirement Status` 沿用既有安全状态口径（`REQUIRED`/`UNVERIFIED`/`BLOCKED`/`OUT_OF_SCOPE`），不等于验证结果；`Evidence Type` 为 `SOURCE`/`DOCUMENTATION`/`TEST_PRESENT`/`UNCONFIRMED`；`Verification Status` 所有未来 Android 项均为 `NOT_RUN`，Linux 测试仅 `TEST_PRESENT` 未运行；`Failure Impact` 为 `RELEASE_BLOCKER`/`FEATURE_BLOCKER`/`DEVICE_BLOCKER`/`PENDING_EVIDENCE`/`OUT_OF_SCOPE`。
- **SP-025（OUT_OF_SCOPE）禁止进入当前版本的措施**：Android 首版不得创建、打开、导入或导出明文标准库；不得存在明文数据库、WAL、明文索引、头像缓存、自动草稿、文件回滚日志、明文导出或 `.forest-import-*`/`.forest-*.tmp` 类明文中间产物；任何此类代码路径进入候选构建即阻断发布并重新审查。**未来重新审查触发条件**：产品提出支持明文库/明文导入导出、外部工具需要明文工作库、需要与 Linux 明文恢复路径直接兼容或任何绕开 D-002/D-006 的明文临时机制时，必须重新进行威胁建模、设计评审、独立安全审查及三端协调，不得自动沿用 Linux 标准库明文行为；Windows 状态 `UNKNOWN`。
- **首版能力排除说明**：AI、语音、模型运行时（D-004）与首版外链/邮件/分享/系统联系人/通知/同步不因 `FEATURE_BLOCKER`/`BLOCKED` 视为可任意尝试；SP-078 对首版 APK/依赖/隐藏入口的排除为 `RELEASE_BLOCKER`。SP-076 语音未来能力保持 `BLOCKED` 且首版无入口；L02 合并不解除阻塞。P5 X06 用户新选头像裁剪/重绘/去元数据/编码（SP-051）不进入首版构建；首版合法已有头像/附件及未改动字节按 SP-050 无损保留，不因 X06 未启用受阻，任何静默损坏/丢失/转换或明文泄露阻断发布。
- **共用底座优先**：SP-061–075、SP-076 等可选能力即使按 `FEATURE_BLOCKER` 处理，若共享锁定/会话、IPC、模型沙箱、构建依赖或数据底座不足，必须升级为 `RELEASE_BLOCKER`，不得以移除某个次要功能放行整版。
- 下表逐项给出 65 条 SP 的主要/协作任务、独立复核角色、阶段门、关联 TC、证据要求及阻断→解除条件；责任角色与实际复核人分开，实际复核人待总指挥登记。

### 7.2 责任矩阵（按领域）

#### 7.2.1 密码学与交换协议（SP-001–SP-011）

| SP | Requirement Status | Evidence Type | Verification Status | Failure Impact | 主要责任任务 | 协作任务 | 独立复核角色 | 阶段门 / 关联 TC | 证据要求 | 阻断范围与解除条件 |
|---|---|---|---|---|---|---|---|---|---|
| SP-001 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | K01 | F01, A03, I01, A04 | 独立密码学审查者 + Q04 | G1,G4 / TC-001,TC-033 | F01 原始码点数→NFC 边界向量/KAT、真实默认参数、低内存拒绝、发行包无测试 KDF | 阻断 K01/发行；解除=向量与发行包审计通过、独立复核 |
| SP-002 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | I01 | K01, F01, I04 | 独立密码学审查者 + Q04 | G1,G3,G4 / TC-002,TC-033 | 头/AAD/盐 nonce/篡改/截断/错误失败矩阵 | 阻断交换导入导出；解除=负例全通过且无输出/无半开 |
| SP-003 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I02 | I01, I04, F01 | Q04 + 独立存储/归档审查者 | G1,G3,G4 / TC-007,TC-033 | gzip/PAX tar 敌意归档、隐藏/重复/限额/PAX 路径、认证后解析 | 阻断导入/首版闭环；解除=负例与设备峰值通过、无明文 |
| SP-004 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I05, I04 | I03, I01, I02, K01, V02, S02 | Q04 + 独立互操作审查者 | G1,G4 / TC-007,TC-008,TC-009,TC-033 | D-002 五路径区分、导入口令/新库口令、导入失败无残留、导出读回 | 阻断交换；解除=D-002 与路径区分验证、失败不残留/不覆盖 |
| SP-005 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I01 | K01, F01, A04 | 独立密码学审查者 + Q04 | G1,G4 / TC-001 | 仅接受 262144/3/4、所有非默认含更高派生前拒绝、无降级/测试参数 | 阻断交换；解除=D-001 负例与发行包审计；Linux 格式不改、不降参 |
| SP-006 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | K02 | K01, F01, V01, V03 | 独立密码学审查者 + Q04 | G1,G4 / TC-004 | 32B 随机主密钥、16B 盐、真实默认 KDF、盐/标签/截断负例 | 阻断加密库；解除=私库真实参数/随机源审查通过 |
| SP-007 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | K03 | K02, V01, V02, F01 | 独立密码学审查者 + Q04 | G1,G3,G4 / TC-004,TC-033 | key/index/object AAD 字节互验、ID 互换/旧头/篡改、32MiB 限制 | 阻断加密库/交换；解除=跨实现向量与负例全过 |
| SP-008 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | V01 | K02, K03, I01, S04 | 独立密码学审查者 + Q04 | G1,G3,G4 / TC-005 | 错口令/篡改/截断/缺对象/锁定过期失败关闭、错误无敏感泄露 | 阻断打开/读取；解除=私库直接篡改与错误路径矩阵通过 |
| SP-009 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | V03 | V02, K02, S02 | Q04 + 独立存储/密码学审查者 | G4 / TC-006,TC-033 | 改密各断点、对象不变、旧备份仍可解披露、迁移指引 | 阻断改密；解除=中断完整版本/旧备份披露验明，不得宣称撤销旧备份 |
| SP-010 | UNVERIFIED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | K01, K02, K03 | A04, R01, S04, F01 | 独立密码学审查者 + 独立构建复核者 | G1,G5 / TC-001,TC-034 | 依赖锁/SBOM/原生 ABI/随机源/KAT、发行包无测试替身 | 阻断核心密码/发行；解除=库来源/ABI/RNG 与独立复核；证据不足 PENDING_EVIDENCE |
| SP-011 | UNVERIFIED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | A03 | I01, U05, S04, Q04 | Q04 + 独立安全审查者 | G3,G4 / TC-003,TC-034 | 封闭错误码表、CLI/GUI 错误映射、oracle 反例、UI/日志无原文 | 阻断错误契约/UI/导入导出；解除=oracle 反例与日志扫描通过 |

#### 7.2.2 数据存储、事务、恢复与文件提供方（SP-021–SP-035）

| SP | Requirement Status | Evidence Type | Verification Status | Failure Impact | 主要责任任务 | 协作任务 | 独立复核角色 | 阶段门 / 关联 TC | 证据要求 | 阻断范围与解除条件 |
|---|---|---|---|---|---|---|---|---|---|
| SP-021 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | V01, I02 | V03, M01 | Q04 + 独立存储审查者 | G1,G3 / TC-010 | 路径/链接/隐藏/限长负例、文件树不越界 | 阻断读取/导入；解除=全负例与日志/错误封闭通过 |
| SP-022 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | V02 | I03, I05, K03 | Q04 + 独立存储审查者 | G1,G4 / TC-011 | 各写入点 temp/fsync/replace/目录同步故障注入、权限/重开摘要 | 阻断写入/交换；解除=各写入点只留完整旧/新版本 |
| SP-023 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | V02, M04 | S02, J02, U04 | Q04 + 独立存储审查者 | G1,G4 / TC-008,TC-011 | 双写/外部修改/过期快照/锁优先冲突拒绝、双份保留 | 阻断并发提交；解除=冲突拒绝不覆盖、锁先于提交 |
| SP-024 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | V02, V03 | M04, X04 | Q04 + 独立存储审查者 | G4 / TC-012 | 加密批量全成/全败、失败/强杀、无明文回滚日志、GUI 确认 | 阻断批量/恢复；解除=故障注入与无明文机制通过；Linux GUI 确认测试另补 |
| SP-025 | OUT_OF_SCOPE | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | OUT_OF_SCOPE | S01, V01 | S04, V02 | Q04 + 独立存储审查者 | G1,G5 / TC-012 | 唯一标记扫描应用/缓存/备份无明文库/明文机制；禁止入口 | 当前范围禁止明文库/明文中间件/明文导出；若进入构建升级 RELEASE_BLOCKER；触发重审见 7.1 |
| SP-026 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I03, I04, I05 | S03, S04, V02, V03 | Q04 + 独立存储审查者 | G1,G3,G4 / TC-007,TC-009,TC-012 | 无明文临时/暂存、失败残留报告/清理、取消/空间不足/撤权 | 阻断导入导出；解除=无明文扫描与所有失败不报成功 |
| SP-027 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | K03, V01 | V03, I01, I04 | 独立密码学审查者 + Q04 | G1,G3 / TC-010 | 索引路径/oid/days/32MiB/隐藏组件畸形拒绝、锁定清引用 | 阻断加密库；解除=索引变异与认证失败关闭全过 |
| SP-028 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | K03, V02 | V03, J02 | Q04 + 独立密码学/存储审查者 | G1,G4 / TC-006,TC-011 | 对象先落盘后索引、各点强杀、孤儿密文、改密对象不变 | 阻断提交/生命周期；解除=进程死亡只见完整版本且可审计清理 |
| SP-029 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | K02, K03, V01, V03 | I03, I04, I05, S02 | 独立密码学审查者 + Q04 | G1,G3,G4 / TC-005,TC-013 | 私库对象/索引篡改、缺对象、锁/过期、RMVAULT1 测试不混用 | 阻断读取/恢复；解除=私库直接负例与错误封闭通过 |
| SP-030 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | V03, U06 | Q02, S02 | Q04 + 独立存储审查者 | G3,G4 / TC-013 | 加密回收映射/恢复不覆盖/保留期/永久删除/无明文目录 | 阻断回收/删除；解除=加密与标准测试分开通过、无覆盖/无明文误导 |
| SP-031 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | V03, U06 | Q02, V02 | Q04 + 独立存储审查者 | G4 / TC-013 | 不覆盖移动/恢复摘要/不支持原语失败保留原件（机制不直接移植） | 阻断恢复/删除；解除=不覆盖与摘要校验通过、平台不支持失败关闭 |
| SP-032 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | M01 | F02, V03, I02 | Q04 + 独立领域/存储审查者 | G3,G4 / TC-015,TC-033 | BOM/CRLF/未知字段/重复键/畸形/超长/别名损坏语料与只读 | 阻断内容读写/互操作；解除=字节保真与畸形处理全过，无静默改写 |
| SP-033 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | V01 | M01, Q02, S02 | Q04 + 独立存储审查者 | G3,G4 / TC-015 | 缺对象/无效索引/损坏对象/快照失败关闭、只读不删残留 | 阻断打开/校验；解除=私库失败矩阵通过，不把 check.run 局部能力当全库校验 |
| SP-034 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | I01, I02, I03, I04, I05 | U05, V02, V03 | Q04 + 独立互操作/存储审查者 | G1,G3,G4,G5 / TC-007,TC-014,TC-033 | 归档白名单/隐藏成员/限额/排除项/跳过数/目标不覆盖/无明文 | 阻断交换；解除=隐藏成员与排除计数测试通过、无覆盖/无明文 |
| SP-035 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | DEVICE_BLOCKER | V02, S01, I03 | Q02, Q05, V03 | Q04 + 独立设备/存储审查者 | G1,G4,G5 / TC-009,TC-011 | 目标设备/提供方文件系统原语矩阵、不支持失败不复制回退 | 目标设备不支持等强原语即排除该设备/路径（DEVICE_BLOCKER，若回退放行升级 RELEASE_BLOCKER）；解除=真机/故障注入证据 |

#### 7.2.3 应用进程、会话、隐私与系统边界（SP-041–SP-056）

| SP | Requirement Status | Evidence Type | Verification Status | Failure Impact | 主要责任任务 | 协作任务 | 独立复核角色 | 阶段门 / 关联 TC | 证据要求 | 阻断范围与解除条件 |
|---|---|---|---|---|---|---|---|---|---|
| SP-041 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S04 | S01, A04, R01 | Q04 + 独立发布工程复核者 | G1,G5 / TC-016 | release 不可调试、无远程上传、崩溃/转储/系统报告零唯一标记标记 | 阻断发布；解除=修复并在支持机型矩阵复测、独立复核；单机型差异 DEVICE_BLOCKER |
| SP-042 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | S04 | A03, S01 | Q04 + 独立发布工程复核者 | G1,G5 / TC-016 | 异常/线程/原生崩溃/系统报告无原文/人名/路径/标记 | 阻断发布；解除=异常注入与系统报告复测通过 |
| SP-043 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S04 | S01, S02, S03 | Q04 + 独立隐私审查者 | G1,G5 / TC-016 | 固定事件码/字段白名单、无关联计数/请求体、权限/轮转/符号链接防护 | 阻断发布；解除=日志字段审计与唯一标记扫描通过；Linux 日志字段名/权限差异需修文档/实现 |
| SP-044 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | S03, S01 | S04, A03 | Q04 + 独立隐私审查者 | G1,G5 / TC-016,TC-020 | 设置最小白名单、无敏感状态、私有/无备份、路径不外泄 | 阻断设置/备份验收；解除=字段盘点与备份/迁移扫描通过；模型/路径首版排除或评估 |
| SP-045 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S02 | S03, U01, J01 | Q04 + 独立无障碍/平台复核者 | G1,G2 / TC-017 | 闲置至多 10 分钟、屏保/锁屏事件、活动重置、首帧遮盖 | 阻断锁定/发布；解除=真机生命周期/计时/屏保测试；Linux DBus 真实触发另核 |
| SP-046 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S02 | S03, U01, J01 | Q04 + 独立无障碍/平台复核者 | G1,G2,G5 / TC-017 | 主动锁、先遮盖/撤销、清引用/停任务、恢复重认证、锁提交串行 | 阻断锁定；解除=首帧/无障碍/锁后提交矩阵通过；不承诺内存即时清零 |
| SP-047 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S02 | S03, J01, J02 | Q04 + 独立平台复核者 | G2,G4 / TC-018 | 切库/关闭/退出取消请求、清视图/助手/缓存、旧结果不串库 | 阻断切库/退出；解除=真机切库/关闭/强杀无串库、模型/任务停止证据；Linux 切库差异不得照搬 |
| SP-048 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S03 | S02, U01 | Q04 + 独立无障碍/隐私审查者 | G1,G5 / TC-021 | 口令受控输入、禁自动填充/学习/复制/敏感状态、锁后清引用 | 阻断输入/发布；解除=IME/剪贴板/无障碍/重建真机测试与披露 |
| SP-049 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | S02 | S03, J01, J02 | Q04 + 独立平台复核者 | G2,G3 / TC-019 | 进程重建/旋转/杀进程/重启从锁定首帧重新认证、旧状态无残留 | 阻断进程重建；解除=真机生命周期/强杀/重建矩阵通过；Linux `exec` 继承环境/stdio 限制不得照搬 |
| SP-050 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I04, V01 | I05, V02, U03, M01, S03, Q04 | Q04 + 独立存储/图像审查者 | G1,G3,G4,G5 / TC-022,TC-033 | 首版既有合法头像/附件及未改动字节无损保留；导入/导出/显示不自动重绘/重编码/删元数据；解码未独立验收仅姓名首字、不用未批准解码路径；禁明文缩略图缓存与模型输入 | 首版既有头像/附件静默损坏、丢失、转换或明文泄露阻断发布；解码未独立验收时正确回退首字不阻断无损保留；P5 X06 不提前进入首版；解除=首版无损往返/回退/无缓存模型证据与独立复核 |
| SP-051 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X06（P5） | V01, M01, U03 | 独立图像编解码审查者 + Q04 | P5 / TC-022 | P5 X06：用户新选头像来源/裁剪/重绘 256×256 JPEG/去 EXIF/ICC/注释/原图字节/编码后校验，不进入首版构建 | 仅阻断 P5 X06 新头像能力；不得提前进入首版或自动处理既有头像/附件；不因 X06 未启用阻断首版无损保留；解除=未来独立 X06 验收；若首版自动改写已有文件则升级 RELEASE_BLOCKER |
| SP-052 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | U03, M01 | S03, D02, Q03 | Q04 + 独立无障碍审查者 | G2,G5 / TC-023 | 无 HTML/远程资源/越界本地资源、受限 Markdown、失败占位 | 阻断预览；解除=恶意 Markdown/资源负例、无障碍与视觉矩阵通过 |
| SP-053 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | U03, M01 | S03, Q03 | Q04 + 独立安全审查者 | G2,G5 / TC-023 | 无自动外链/首版无外链入口、链接确认白名单、协议/主机校验 | 阻断预览/发布；解除=外链拒绝与首版 Manifest/页面无入口审计 |
| SP-054 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S03 | U03, I03 | Q04 + 独立隐私审查者 | G1,G5 / TC-021,TC-023 | 禁自动复制/默认口令不剪贴板、显式纯文本+提示、剪贴板历史边界 | 阻断输入/发布；解除=Android 剪贴板历史/键盘/复制测试与披露 |
| SP-055 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | RELEASE_BLOCKER | S01, I03 | U05, S03 | Q04 + 独立安全审查者 | G5 / TC-023 | 首版无邮件/分享/外部代发入口；未来单密文受 TC-009 约束 | 阻断发布/入口；解除=Manifest/Intent/页面入口审计与允许外部交接验证 |
| SP-056 | UNVERIFIED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | DEVICE_BLOCKER | S03 | S01, S02, S04, Q03, Q04 | Q04 + 独立无障碍/设备复核者 | G1,G2,G5 / TC-019,TC-021 | D-005 披露、支持设备矩阵、IME/无障碍节点/屏幕/存储状态真机证据 | 未验证设备排除（DEVICE_BLOCKER）；若共享实现泄露升级 RELEASE_BLOCKER；解除=矩阵/披露/独立复核 |

#### 7.2.4 AI、语音、网络与供应链（SP-061–SP-077）

| SP | Requirement Status | Evidence Type | Verification Status | Failure Impact | 主要责任任务 | 协作任务 | 独立复核角色 | 阶段门 / 关联 TC | 证据要求 | 阻断范围与解除条件 |
|---|---|---|---|---|---|---|---|---|---|
| SP-061 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X01, X02 | A04, S01, Q04 | P5 独立平台安全审查者 + Q04 | P5 / TC-025 | 无网络/无库/无任意文件/无多余 FD、沙箱失败不启动、独立身份实测 | 阻断隔离推理能力；首版入口/依赖由 SP-078/TC-024 阻断；解除=P5 全项独立实测 |
| SP-062 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X01, X02 | A04, Q04 | P5 独立平台安全审查者 + Q04 | P5 / TC-025 | Landlock 安装失败不启动、最小文件访问、同 UID 限制披露 | 阻断隔离推理；解除=Android 等强文件隔离验证；不能以进程名替代 |
| SP-063 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X01, X02 | A04, Q04 | P5 独立平台安全审查者 + Q04 | P5 / TC-025 | Flatpak/子沙箱 guard 失败不启动、权限/网络/设备/模型摘要检查 | 阻断隔离推理；解除=Android 平台等强隔离验证与独立复核 |
| SP-064 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | FEATURE_BLOCKER | X02 | X01, A04, S01 | P5 独立模型完整性审查者 + Q04 | P5 / TC-026 | 预设哈希/自定义打开/校验前后身份/沙箱内复验/替换拒绝 | 阻断模型能力；解除=L02 后模型/许可/校验来源与替换测试；首版不交付 |
| SP-065 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X02 | X01, A04 | P5 独立平台/供应链审查者 + Q04 | P5 / TC-026 | 参数白名单、禁 WebUI/RPC/端口/槽/模型 URL、环境清空 | 阻断模型能力；解除=P5 参数审计与运行证据 |
| SP-066 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | FEATURE_BLOCKER | X02 | A04, S01, R01 | P5 独立网络/供应链审查者 + Q04 | P5 / TC-027 | 主机/跳转 HTTPS443/禁代理/独占 0600/大小哈希/用户确认/失败清理 | 阻断下载能力；未来下载另立评审；首版联网入口由 SP-078/TC-024 阻断；解除=假服务全矩阵与独立审查 |
| SP-067 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X01, X02 | S02, S04 | P5 独立平台安全审查者 + Q04 | P5 / TC-028 | Unix socket 0700/链接拒绝、每启新密钥不落盘、停止杀进程/删 socket、输出限内存 | 阻断模型能力；解除=IPC/停止/密钥/文件扫描全过 |
| SP-068 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X02 | A04, S01 | P5 独立模型供应链审查者 + Q04 | P5 / TC-026 | 自定义模型首次信任 0600 记录、软链接/异常名称拒绝、删除撤销 | 阻断自定义模型能力；解除=信任/删除/更新撤销测试；首版不提供模型管理 |
| SP-069 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X03 | S02, M04 | P5 独立安全/隐私审查者 + Q04 | P5 / TC-029 | ASK/DRAFT/TOPICS/CHAT 上下文边界、逐篇移除、空上下文模式、CHAT 历史声明 | 阻断助手能力；首版无入口；解除=P5 模式/历史/空上下文与独立审查 |
| SP-070 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X03, X04 | M04, S02 | P5 独立安全/隐私审查者 + Q04 | P5 / TC-029 | 笔记包裹/防逃逸、语言名限制、grounded 与 CHAT 区分、输出不可信 | 阻断助手/速记；解除=注入负例与模型输出验证；首版不交付 |
| SP-071 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X03 | S03, U05 | P5 独立安全审查者 + Q04 | P5 / TC-029 | 安全 Markdown、禁远程资源、链接确认白名单、邮件仅最小字段不自动发送 | 阻断助手/外部交接能力；解除=渲染/链接/邮件负例；首版无外链/邮件入口 |
| SP-072 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X03 | S04, S02 | P5 独立安全/隐私审查者 + Q04 | P5 / TC-029 | 回答不自动写回、复制提示、日志无正文/人名/关联计数/原文 | 阻断助手；解除=库 diff/复制/日志扫描；首版不交付 |
| SP-073 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X04 | M04, S02 | P5 独立安全/隐私审查者 + Q04 | P5 / TC-030 | 临时身份目录 p{i} 每批 128、初筛无正文/头像、按需 detail、不含助手对话 | 阻断速记；解除=请求载荷/分批/上下文隔离测试；首版无入口 |
| SP-074 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT | NOT_RUN | FEATURE_BLOCKER | X04 | M04, V02, S02 | P5 独立安全/隐私审查者 + Q04 | P5 / TC-030 | 原文校验/拒绝与回退区分、默认不勾选、确认、原子提交、旧回调拒收 | 阻断速记；解除=恶意输出/勾选/失败/旧回调测试；首版不交付 |
| SP-075 | REQUIRED | SOURCE, DOCUMENTATION, TEST_PRESENT, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S02, S03 | X03, X04, S04 | Q04 + 独立平台安全审查者 | G1,G2,G4 / TC-018 | 锁/切库/关闭先遮盖撤销、取消/拒旧回调、停模型与清引用 | 阻断锁定/切库共享底座；解除=真机锁定/切库/强杀/旧回调全过；不得宣称内存擦除 |
| SP-076 | BLOCKED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | FEATURE_BLOCKER | L02 合并独立审查 / 总指挥 | A04, S01, Q04 | 独立差异审查者 + Q04 | G0 排除/L02 独立审查 / TC-031 | 首版无麦克风/语音入口；L02 合并仅触发差异审查，不自动解锁 X05；清理路径逐项证据 | 阻断 L02/语音；首版出现入口升级 RELEASE_BLOCKER；解除=L02 实际合并、差异审查与完整安全验证，禁止用截图替代 |
| SP-077 | UNVERIFIED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | PENDING_EVIDENCE | A04, S01 | Q04, Linux 维护者 | Q04 + 独立构建/来源复核者 | G5 / TC-024,TC-034 | 定位/补做 Linux 联网扫描或修订声明；最终 APK 权限/组件/依赖/流量/间接外发审计 | Linux 声明证据缺失保持 PENDING_EVIDENCE；Android APK 若存在联网/间接外发则升级 RELEASE_BLOCKER；解除=证据或准确文档+候选 APK 独立审计 |

#### 7.2.5 本轮新增正式决策条目（SP-078–SP-083）

| SP | Requirement Status | Evidence Type | Verification Status | Failure Impact | 主要责任任务 | 协作任务 | 独立复核角色 | 阶段门 / 关联 TC | 证据要求 | 阻断范围与解除条件 |
|---|---|---|---|---|---|---|---|---|---|
| SP-078 | REQUIRED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | A04, S01 | R01, Q04, S04 | 独立构建/来源复核者 + Q04 | G5（A04 入口 G0 设计） / TC-024 | 首版 APK/依赖/原生库/资源/Manifest/组件无 AI/语音/模型运行时/隐藏入口；L02 不自动解锁 | 阻断发布；解除=最终候选产物审计与独立复核；不得以源码搜索替代 APK/SBOM 证据 |
| SP-079 | REQUIRED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I05 | I03, I04, A03, Q01, Q02 | Q04 + 独立互操作/QA | G4 / TC-008,TC-009,TC-033 | D-002 全条件状态机、源快照/读回认证解密/成员路径长度摘要/时间格式/排除/残留状态 | 阻断首版交换闭环；解除=Q01/Q02 全矩阵与独立复核；任何失败不得显示成功 |
| SP-080 | REQUIRED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S01 | S02, S03, A04, Q04, R02 | Q04 + 独立发布工程/设备 | G1,G5 / TC-020 | 备份/迁移/跨平台/卸载升级唯一标记扫描零库/缓存/索引/草稿/敏感状态；恢复锁定重新认证 | 阻断备份/恢复/发布；特定系统不可验证则排除设备；解除=真机备份迁移与恢复演练独立复核 |
| SP-081 | REQUIRED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | I03 | S01, S02, I05, A03, U05 | Q04 + 独立 Android 平台安全 | G1,G4,G5 / TC-009 | 单文件授权、禁持久目录/自动同步/外部工作库/明文中间件、选择器往返锁/重认/版本绑定、提供方留存披露 | 阻断外部交接；解除=真机/云盘/本地提供方故障矩阵与披露复核；单个提供方不满足则阻断路径 |
| SP-082 | REQUIRED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | S03 | S01, S02, S04, Q03, Q04 | Q04 + 独立无障碍/设备复核者 | G1,G5 / TC-020,TC-021 | 最低版本未冻结逐机验证、ARM64 安全更新设备矩阵、IME/辅助服务信任假设披露、无障碍与锁后节点/输入/重建 | 阻断发布/支持范围声明；解除=支持矩阵、披露与独立复核；不得以未测设备或关闭无障碍放行 |
| SP-083 | REQUIRED | DOCUMENTATION, UNCONFIRMED | NOT_RUN | RELEASE_BLOCKER | A04, R01 | R02, R03, S04, Q04, 项目维护者 | 独立构建/供应链审查者 + Q04 + 维护者授权 | G5 / TC-032 | 依赖锁/工具链/CI 隔离/无发布密钥/SBOM/许可/来源/双洁净构建/最终 APK 签名与升级撤回演练 | 阻断构建/签名/发布；解除=独立构建来源复核、候选复验、升级/撤回演练与维护者授权；密钥异常即停止分发禁止降级/旧库覆盖 |

### 7.3 阻断原则与解除规则补充

- 任何 `RELEASE_BLOCKER` 未解除，不得以移除某个次要功能或降低参数为由放行整版；共用密码、存储、锁定、备份、交换底座失败必须整版停止。
- `FEATURE_BLOCKER` 仅阻断对应可选能力，不得使其隐藏代码/依赖进入首版核心 APK；SP-061–074 的可选能力在首版必须由 SP-078/TC-024 证明未链接、无隐藏入口；SP-075 的共享锁定底座失败按 `RELEASE_BLOCKER` 处置。
- `DEVICE_BLOCKER` 仅用于将未通过的目标设备/系统版本排除出支持范围；不得将应用安全要求按机型降级；未在支持矩阵登记并验证的设备不得宣称支持。
- `PENDING_EVIDENCE` 解除必须有可定位源码、测试运行记录、构建/设备产物或独立审查记录；仅存在测试名 (`TEST_PRESENT`) 或未定位断言 (`UNCONFIRMED`) 不构成解除证据。
- 实际复核人登记、独立安全复核（Q04）签核、责任作者回避与最终阶段门由总指挥负责；本轮仅登记责任角色，未登记具体人员。

## 8. A02-5 跨平台差异登记（GAP-001–GAP-015）

### 8.1 分类与 Windows 口径

- `IMPLEMENTATION_DIFFERENCE`：已确认实现差异（源码行为与文档/计划/跨端期望不一致或存在缺口）。
- `DOCUMENTATION_WORDING`：文档表述差异（源码与文档措辞不一致或文档遗漏限定）。
- `INVESTIGATION_INCOMPLETE`：未完成调查（证据读取范围不足或需真机/专用测试继续确认）。
- `TEST_EVIDENCE_NOT_FOUND`：尚未找到测试证据（仅表示已读范围未定位，不等于确定不存在）。
- `ANDROID_STRICTER_DECISION`：Android 主动采用的更严格要求（不自动修改 Linux/Windows）。
- **Windows 潜在协调影响全部为 `UNKNOWN`**：本轮未读取 Windows 资料、未推测其实现、未代替 Windows 决策；涉及三端协调的事项另见 XC-01–XC-07。

### 8.2 差异条目

#### GAP-001 RMVAULT1 KDF 参数范围
- **差异编号**：GAP-001
- **关联 SP 编号**：SP-005、SP-010、SP-002
- **Linux 文档声明**：Android 计划 I01 首版仅接收正式默认 KDF 参数；`docs/SECURITY-MODEL.md` 仅声明默认 256 MiB/3 轮/4 路。
- **Linux 实际实现或证据状态**：Linux `decrypt` 接受内存 8192–524288 KiB、轮数 1–6、路数 1–8；`encrypt` 允许参数覆盖；与 Android 计划严格默认不符。D-001 已决定 Android 首版拒绝其他所有组合（含更高参数），但 Linux 私库格式不得擅改。
- **源码路径及符号**：`src/forest/vaultcrypt.py`：`KDF_MEMORY_KIB=262144`、`KDF_ITERATIONS=3`、`KDF_LANES=4`、`_passphrase_bytes`、`_derive_key`、`_check_int`、`decrypt`、`encrypt`；`src/forest/vault/encrypted.py`：`_derive` 固定调用 `_derive_key(password, salt, 262144, 3, 4)`。
- **现有测试依据**：`TEST_PRESENT`：`tests/test_vaultcrypt.py::test_real_default_parameters`、`test_header_cannot_demand_huge_memory`、`test_argon2id_is_available`；`fast_kdf` fixture 降低参数；`tests/test_private.py` 的 `fast` fixture 降低 `encrypted._derive`；未见私库真实默认 KDF 直接测试或 Android 非默认/更高参数负例。
- **Android 决策**：D-001 固定首版仅接受 `memory_kib=262144`、`iterations=3`、`lanes=4`，拒绝其他组合（含更高参数），派生前拒绝，不降参/换算法，测试参数与快速 KDF 不得进入正式构建；Android 执行 GAP-001 更严格要求，Linux 不改私库格式；导出始终生成正式默认参数。
- **Windows 潜在协调影响**：`UNKNOWN`（需三端确认默认参数互操作与拒绝策略；本轮不代 Windows 决策）。
- **责任平台**：Linux（保留现状并修订差异说明）+ Android（实现 D-001 与互验）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按 D-001 独立严格实现即可，不要求复制 Linux 宽范围）；关闭前阻断 I01/F01/G4 非默认/更高参数负例与发行包审计。
- **后续关闭条件**：GAP 说明书与 Android 实现一致；F01 默认/非默认/更高参数向量与发行包无快速 KDF 证据；Linux 文档明确其宽松范围；独立复核记录；三端协调记录保留 Windows `UNKNOWN`。
- **当前状态**：`ANDROID_STRICTER_DECISION` + `IMPLEMENTATION_DIFFERENCE`（待独立审查关闭）

#### GAP-002 导出读回完整性与成功判定
- **差异编号**：GAP-002
- **关联 SP 编号**：SP-004、SP-079、SP-034
- **Linux 文档声明**：Android 计划 I05/D-002 要求导出读回核对源快照、认证解密、成员集合/路径/字节长度/逐文件摘要、必要时间格式语义与排除项，任何失败不得显示成功；Linux `docs/USER-GUIDE.md` 的“读回验证”仅概略描述。
- **Linux 实际实现或证据状态**：Linux `_finish_export` 仅 `decrypt` + `_check_members`，未比对源内容摘要/快照/路径/长度/时间/格式；`export_library(verify=False)` 可完全跳过读回；写后 verify 失败可能不删除目标密文；`export_private` 固定 `verify=True, skipped=[]` 但仍只结构校验；私有库 reader 路径 tar mtime 置 0（另见 GAP-015）。
- **源码路径及符号**：`src/forest/vaultcrypt.py`：`_finish_export`、`_write_new`、`export_library`、`export_private`、`_check_members`、`_write_new` 的 `lexists`/`os.replace`；`src/forest/vault/encrypted.py`：`active_files`、`export_plain`。
- **现有测试依据**：`TEST_PRESENT`：`tests/test_vaultcrypt.py::test_export_does_not_overwrite_unless_asked`、`test_export_file_is_private`、`test_cli_export_check_import`、`test_round_trip_restores_template_and_people`、`test_imported_files_are_private_and_keep_mtime`（仅标准库）；未定位源快照变化/摘要不符/verify 失败清理/私库 mtime 测试。
- **Android 决策**：D-002 冻结完整成功谓词：一致源快照、目标密文读回、完整认证解密、成员集合/路径/字节长度/逐文件内容摘要、必要时间格式语义、排除项一致；任一失败不得显示成功，保留原库，禁明文暂存，外部残留密文明确报告状态；不得用 Linux 结构校验冒充 D-002。
- **Windows 潜在协调影响**：`UNKNOWN`（需确认导出成功定义、源摘要/时间语义与外部残留报告；不代 Windows 决策）。
- **责任平台**：Linux（记录现状差距、补文档/测试或说明）+ Android（I05/D-002 实现）；Windows `UNKNOWN`。
- **是否阻断 Android**：是（未实现 D-002 完整成功判定与失败/残留报告前，I05/G4 与首版交换闭环阻断；Linux 差异不要求 Android 复制）。
- **后续关闭条件**：Android I05 源快照、读回认证解密、逐文件摘要/路径/长度/时间格式/排除项测试及外部失败残留报告；三级协调确认时间语义；Linux 差距记录与测试/文档补齐；独立 Q04/Q01/Q02 复核。
- **当前状态**：`IMPLEMENTATION_DIFFERENCE` + `ANDROID_STRICTER_DECISION`（待独立审查关闭）

#### GAP-003 RMVAULT1 错误分类与 CLI/GUI 呈现
- **差异编号**：GAP-003
- **关联 SP 编号**：SP-011、SP-008
- **Linux 文档声明**：`src/forest/vaultcrypt.py` 顶部文档称错误口令与损坏/改动文件是同一错误；Android 计划/A03 期望封闭非敏感错误契约。
- **Linux 实际实现或证据状态**：源码实际区分 `NotAnExport`、`UnsupportedExport`、`WrongPassphraseOrDamaged`（及私库 `_unwrap`/`_load_index`/`_open` 不同错误）；CLI 已确认按类别显示不同文案与退出码，GAP 文档曾将 GUI/CLI 一并称未核实，现确认 CLI 源码行为、GUI 呈现未核实。错误分类不等于泄露正文，但需避免细粒度差异形成 oracle。
- **源码路径及符号**：`src/forest/vaultcrypt.py`：顶部 docstring、`PassphraseTooShort` 等、`NotAnExport`、`UnsupportedExport`、`WrongPassphraseOrDamaged`、`decrypt`、CLI 分支；`src/forest/vault/encrypted.py`：`_unwrap`、`_load_index`、`_open`；`src/forest/gui/main_window.py:action_import` 的错误分支。
- **现有测试依据**：`TEST_PRESENT`：`test_other_files_are_not_exports`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_any_single_byte_change_is_rejected`、`test_tampered_file_is_rejected`、`test_header_cannot_demand_huge_memory`；未定位错误 oracle/耗时差异/GUI 呈现专项测试。
- **Android 决策**：A03 冻结封闭非敏感错误码（认证失败/格式不支持/资源限额/取消/I/O 等），不传播原始异常/路径/正文，区分必要用户行动但不提供认证内容 oracle；不照搬 Linux 内部异常分类。
- **Windows 潜在协调影响**：`UNKNOWN`（需确认错误合同与 UI/CLI 分类；不代 Windows 决策）。
- **责任平台**：Linux（修订顶部文档/说明 CLI 分类）+ Android（A03/I01/U05）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按封闭契约实现可继续）；关闭前阻断 A03/I/UI 错误契约与 oracle 负例验收。
- **后续关闭条件**：Linux 文档准确反映实际错误类别与 CLI/GUI 差异；Android 错误码表、UI/日志无敏感原文、oracle 反例与独立复核；协调记录保留 Windows `UNKNOWN`。
- **当前状态**：`DOCUMENTATION_WORDING` + `TEST_EVIDENCE_NOT_FOUND`（GUI 呈现与 oracle 测试未定位）

#### GAP-004 助手历史、回答呈现与上下文模式
- **差异编号**：GAP-004
- **关联 SP 编号**：SP-069、SP-070、SP-071、SP-072
- **Linux 文档声明**：`docs/USER-GUIDE.md` 称助手“不记得上一轮对话、回答按纯文本显示”且未列 CHAT 自由对话；`docs/SECURITY-MODEL.md` 称助手只根据笔记回答；Android 计划 X03 要求逐篇预览可移除、空上下文可用。
- **Linux 实际实现或证据状态**：CHAT `_history`/`build_messages` 保留最近两层历史且允许模型自身知识，仅 ASK/DRAFT/TOPICS 强制仅据笔记；`AnswerView` 使用安全 Markdown (`MarkdownNoHTML`) 而非纯文本；`_NoteRow` 仅显示文件名/层级/token 数与开关，不展示正文预览；DRAFT/TOPICS 的 `why_not_send()` 要求选人且至少一篇笔记打开，空上下文仅 ASK/CHAT 可用。
- **源码路径及符号**：`src/forest/gui/assistant_page.py`：`_history`、`refresh_notes`、`notes_to_send`、`_NoteRow`、`why_not_send`、`_copy_secret`；`src/forest/llm/prompts.py`：`build_messages`、`wrap_notes`、`defang`、`clean_language`；`src/forest/gui/answer_view.py`：`SafeBrowser`、`MarkdownNoHTML`；`docs/USER-GUIDE.md`、`docs/SECURITY-MODEL.md`。
- **现有测试依据**：`TEST_PRESENT`：`test_free_chat_requires_explicit_references_and_forgets_removed_history`、`test_free_chat_history_stays_out_of_grounded_modes`、`test_assistant_lists_notes_and_respects_switches`、`test_assistant_draft_uses_only_picked_people_and_copy`、`test_assistant_not_in_notes_and_log`、`test_notes_are_wrapped_and_cannot_close_their_wrapper`、`test_html_is_text_and_nothing_is_loaded`；未定位用户文档“纯文本/不记得上一轮”与实现一致测试。
- **Android 决策**：D-004 首版完全排除 AI/助手/模型运行时（SP-078/TC-024）；未来 P5 启用前必须重新明确 CHAT 历史、自由知识模式、笔记行是否提供正文预览、空上下文各模式语义并更新威胁/契约/测试，不得把 Linux 当前行为或文档误述当作已批准 Android 功能。
- **Windows 潜在协调影响**：`UNKNOWN`（不推断 Windows 助手/模型功能；未来跨端协调另立审查）。
- **责任平台**：Linux（文档/行为说明）+ Android（首版排除；P5 前设计审查）。
- **是否阻断 Android**：否（首版首版排除 AI，不阻断离线核心）；P5 助手/相关文档未关闭前阻断该能力设计冻结。
- **后续关闭条件**：Linux 文档修订或明确 CHAT/历史/自由知识/无预览/空上下文差异；Android P5 若提出助手须完成独立安全审查与反例测试；独立复核；Windows `UNKNOWN` 记录。
- **当前状态**：`DOCUMENTATION_WORDING` + `INVESTIGATION_INCOMPLETE`（首版排除，P5 前待关闭）

#### GAP-005 设置字段与敏感偏好边界
- **差异编号**：GAP-005
- **关联 SP 编号**：SP-044、SP-080
- **Linux 文档声明**：`docs/SECURITY-MODEL.md` 称设置只有 `~/.config/forest/settings.json` 一个 0600 文件，含库路径、最近库和偏好，“没有人名、文件名或正文”。
- **Linux 实际实现或证据状态**：源码实际保存 `library`、`recent_libraries`、`model`（模型文件名）、`server_path` 与经 `clean_language` 校验的 `draft_language` 字符串；不含人名/笔记正文/联系人笔记文件名不等于无路径/模型文件名敏感关联；父目录 mode 受 umask/已存在目录影响；`test_settings_store_only_paths` 只断言若干固定词不出现，并非完整字段安全证明。
- **源码路径及符号**：`src/forest/settings.py`：`Settings` 字段、`load`、`save`；`docs/SECURITY-MODEL.md` 设置节；`src/forest/gui/storage.py`/启动设置读取（配置路径与偏好）。
- **现有测试依据**：`TEST_PRESENT`：`test_settings_roundtrip`、`test_settings_bad_content_falls_back`、`test_model_settings`、`test_draft_language_setting`、`test_settings_store_only_paths`、`test_ui_language_setting_is_checked_on_load`、`test_chinese_font_setting_is_checked_on_load`；测试未覆盖全部字段敏感性与备份/迁移排除。
- **Android 决策**：首版设置仅最小白名单私有偏好，不保存口令/密钥/人名/正文或敏感业务状态；模型配置/路径偏好首版不引入（模型排除），若未来需要须重新评估；设置与备份/设备迁移排除验证（SP-080/D-006）；不继承 Linux 保存模型文件名/路径的做法作为默认可接受项。
- **Windows 潜在协调影响**：`UNKNOWN`（设置字段与路径/模型偏好是否跨端对应未核实）。
- **责任平台**：Linux（文档修订/字段说明）+ Android（S01/S03/S04 设置与备份）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按更小字段集实现）；关闭前阻断 S01/备份迁移验收与文档一致性审查。
- **后续关闭条件**：Linux 文档准确列出字段或说明路径/模型偏好；Android 设置字段盘点、无备份/迁移唯一标记扫描与独立复核；三端协调记录 Windows `UNKNOWN`。
- **当前状态**：`DOCUMENTATION_WORDING` + `ANDROID_STRICTER_DECISION`

#### GAP-006 头像源文件普通文件与符号链接边界
- **差异编号**：GAP-006
- **关联 SP 编号**：SP-050、SP-051
- **Linux 文档声明**：`docs/SECURITY-MODEL.md` 称头像源“只接受普通文件”；4 种格式按首字节选，超限不解码，库内头像 512KiB/100 万像素不跟链接。
- **Linux 实际实现或证据状态**：`read_source()` 允许用户选中的符号链接（最终目标须为普通文件），与“只接受普通文件”表述细节不同；库内头像读取才严格 `O_NOFOLLOW`；WebP 仅在 Qt 提供可用解码插件时接受；现有 `test_links_are_never_followed` 只测库内头像链接，未覆盖源符号链接；JPEG 元数据剥离依赖重绘+Qt 编码器，未验证所有平台后端。
- **源码路径及符号**：`src/forest/gui/avatars.py`：`sniff`、`decode`、`read_source`、`load_source`、`render`、`encode`、`SOURCE_MAX_BYTES`、`SOURCE_MAX_PIXELS`、`SOURCE_MAX_SIDE`、`WORK_SIDE`、`QUALITY`；`src/forest/vault/library.py:set_avatar`；`src/forest/vault/avatar.py`：`file_name`、`check_data`、`MAX_AVATAR_BYTES`、`JPEG_MAGIC`。
- **现有测试依据**：`TEST_PRESENT`：`test_photo_becomes_a_clean_small_jpeg`、`test_png_with_text_and_transparency`、`test_large_photos_are_shrunk_for_cropping`、`test_unusable_files`、`test_size_limits`、`test_store_falls_back_for_bad_pictures`、`test_links_are_never_followed`（库内链接）；未定位源符号链接测试与所有平台编码器元数据剥离测试。
- **Android 决策**：Android 不继承 Linux 源选择跟随符号链接的行为。首版必须无损保留合法已有头像、附件及未改动字节；导入/导出/显示不得自动重绘、重编码、删元数据或改变内容；已有图片安全解码未经独立验收时仅显示姓名首字，不得使用未经批准的系统或第三方解码路径；禁止明文缩略图缓存、禁止头像/附件进入模型。用户新选头像、裁剪、重绘、去元数据及编码属于 P5 X06，不进入首版构建，也不因 X06 未启用阻断首版无损保留。
- **Windows 潜在协调影响**：`UNKNOWN`（头像/EXIF/重绘策略与文件选择边界未核实）。
- **责任平台**：Linux（文档修订/源链接测试补证）+ Android（首版 I04/V01 无损保留与显示门禁；P5 X06 独立）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按更严格边界实现）；首版既有头像/附件静默损坏、丢失、转换或明文泄露阻断发布；解码未独立验收但正确回退姓名首字不阻断首版无损保留；P5 X06 未启用不阻断首版，若 X06 提前进入首版或自动改写已有文件则升级阻断发布；关闭前阻断首版无损保留/回退验收与相关文档验收。
- **后续关闭条件**：Linux 文档准确区分源符号链接与库内不跟随；Android 首版已有头像/附件无损保留、解码未验收回退姓名首字/无未批准解码、无明文缓存模型测试与独立复核；未来 X06 另做格式/尺寸/软链/元数据/编码器独立验收；三端协调记录 Windows `UNKNOWN`。
- **当前状态**：`DOCUMENTATION_WORDING` + `TEST_EVIDENCE_NOT_FOUND`

#### GAP-007 加密库回收站虚拟路径与 `.forest-trash/` 目录表述
- **差异编号**：GAP-007
- **关联 SP 编号**：SP-029、SP-030、SP-034
- **Linux 文档声明**：`docs/USER-GUIDE.md` 称加密库目录存在 `.forest-trash/` 目录；Android 计划 V03/U06 要求回收/恢复/永久删除不覆盖并排除导出。
- **Linux 实际实现或证据状态**：`encrypted.py` 仅在认证索引中把回收站路径映射为 `.forest-trash/<token>/<name>`（同一密文对象），磁盘无该目录；`test_private_round_trip` 只见 `.enc`/`.meta` 顶层；标准库 `PlainTrash` 才有物理 `.forest-trash/` 目录；测试 `test_changed_trash_kept` 仅覆盖标准库，不证明私库。
- **源码路径及符号**：`src/forest/vault/encrypted.py`：`trash`、`_load_index`、`_validate`、`remove_entry`、恢复/删除；`src/forest/vault/trash.py`：`PlainTrash`、`Entry`、`_move`；`docs/USER-GUIDE.md`。
- **现有测试依据**：`TEST_PRESENT`：`test_private_round_trip`（加密回收成功路径）、`test_recover_conflict`、`test_retention`（参数化标准/私库）、`test_changed_trash_kept`（仅标准库）、`test_refuse_link`；未定位私库回收对象篡改/目录不存在的独立断言测试。
- **Android 决策**：Android 使用认证索引回收映射，禁止创建明文 `.forest-trash/` 目录或向用户暗示磁盘明文回收目录；回收/导出排除回收站，恢复不覆盖同名、永久删除确认；不把标准库 `PlainTrash` 行为移植为 Android 私库行为。
- **Windows 潜在协调影响**：`UNKNOWN`（回收站映射/磁盘表示与交换排除未核实）。
- **责任平台**：Linux（文档修订或说明逻辑路径）+ Android（V03/U06/文档与 UI）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按认证索引实现）；关闭前阻断 U06 回收/导出排除验收与 Linux/Android 文档一致性审查。
- **后续关闭条件**：Linux 文档准确区分逻辑索引路径与物理目录；Android 加密回收/恢复冲突/保留期/永久删除与无明文目录测试；独立复核；Windows 记录 `UNKNOWN`。
- **当前状态**：`DOCUMENTATION_WORDING` + `TEST_EVIDENCE_NOT_FOUND`

#### GAP-008 中断恢复确认（API 与 GUI 路径）
- **差异编号**：GAP-008
- **关联 SP 编号**：SP-024、SP-026
- **Linux 文档声明**：`docs/SECURITY-MODEL.md` 与 `batch.py` 文档字符串称中断重开须确认恢复，内容与新旧版本不一致则停止。
- **Linux 实际实现或证据状态**：`batch.recover(lib)` 自身无确认参数/内部门槛，依赖调用方；`src/forest/gui/main_window.py:activate_library` 主路径确有确认对话框后再调用（此前“GUI 未读全”已更正为已定位源码）；非 GUI 调用路径及对应 GUI 确认测试未定位；`batch.save` 仅捕获 `Exception`，`BaseException` 不触发 `_rollback`；恢复测试验证拒绝外部编辑；Linux 导入强杀仍可留明文 `.forest-import-*`。
- **源码路径及符号**：`src/forest/vault/batch.py`：`recover`、`save`、`_rollback`、`_discard`、`JOURNAL`；`src/forest/gui/main_window.py:activate_library` 恢复确认调用；`src/forest/vault/library.py:atomic_create`。
- **现有测试依据**：`TEST_PRESENT`：`test_recovery_refuses_unrelated_edit`、`test_failure_after_create`（crash=True 经 pending/recover 非自动回滚）、`test_preflight`、`test_capture_conflict_and_switch`；未定位 GUI 恢复确认专项测试；导入崩溃残留测试未定位。
- **Android 决策**：Android 不移植标准库明文 `.forest-capture.rollback` 与 `.forest-import-*`；加密批量/导入提交按认证索引原子全成或全败，失败不得自动覆盖外部编辑；若存在恢复/清理动作须显式用户确认且失败保留证据；任何非 GUI 恢复入口不得默认自动执行。
- **Windows 潜在协调影响**：`UNKNOWN`（中断恢复确认交互与格式未核实）。
- **责任平台**：Linux（补 GUI 测试/澄清 API 门槛文档）+ Android（V02/导入提交）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 不移植明文回滚）；关闭前阻断 V02 恢复确认/失败恢复验收与 Linux 文档差异关闭。
- **后续关闭条件**：Linux 文档明确 `recover` API 调用方责任及 GUI 确认行为、补 GUI 确认测试；Android 加密提交中断/恢复无明文/不覆盖外部编辑测试；独立复核；Windows `UNKNOWN` 记录。
- **当前状态**：`DOCUMENTATION_WORDING` + `TEST_EVIDENCE_NOT_FOUND`

#### GAP-009 导出跳过项静默计数
- **差异编号**：GAP-009
- **关联 SP 编号**：SP-034、SP-004、SP-079
- **Linux 文档声明**：`docs/USER-GUIDE.md` 称导出报告跳过的隐藏文件/软链接数量；Android 计划 I05/U05 要求显示范围与排除项。
- **Linux 实际实现或证据状态**：`vaultcrypt.collect` 对 `.forest-*` 临时文件直接 `continue` 跳过且不加入 `skipped`；测试 `test_hidden_files_and_symlinks_are_skipped_and_reported` 在存在 `.forest-abc.tmp` 时断言 skipped 只含其他隐藏/软链接；隐藏归档成员导入亦未显式拒绝（GAP-013）。
- **源码路径及符号**：`src/forest/vaultcrypt.py`：`collect`、`export_library`、`export_private`（`skipped=[]`）、`_allowed`、`_check_members`；`docs/USER-GUIDE.md`。
- **现有测试依据**：`TEST_PRESENT`：`test_hidden_files_and_symlinks_are_skipped_and_reported`、`test_export_file_is_private`、`test_round_trip_restores_template_and_people`；未定位 Android 跳过/排除统计测试。
- **Android 决策**：Android 按 D-002 明示排除项符合规定并报告实际范围/跳过数；不得静默跳过 `.forest-*`/临时/隐藏/回收/`ai/`/`tools/` 项，应定义类别并准确显示，任何排除项异常不得显示成功。
- **Windows 潜在协调影响**：`UNKNOWN`（跳过/排除项类别与计数口径未核实）。
- **责任平台**：Linux（修订用户说明或计数行为）+ Android（I05/U05/排除统计）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按 D-002 更明确报告）；关闭前阻断 I05/U05 排除报告验收及三端排除口径协调。
- **后续关闭条件**：Linux 文档与实际 skipped 一致或补测口径；Android 导出跳过类别/计数 UI/无障碍测试及失败不报成功；独立复核；记录 Windows `UNKNOWN`。
- **当前状态**：`DOCUMENTATION_WORDING` + `TEST_EVIDENCE_NOT_FOUND`

#### GAP-010 平台原子原语依赖（硬链接/不覆盖移动/目录同步）
- **差异编号**：GAP-010
- **关联 SP 编号**：SP-022、SP-031、SP-035、SP-004
- **Linux 文档声明**：文档笼统要求文件系统支持锁、硬链接、原子更名与目录同步，不支持时应失败关闭；Android 计划 V01/V02/V03/I 要求独占锁、原子提交，设备不支持相应能力不纳入支持。
- **Linux 实际实现或证据状态**：`trash._move` 依赖 Linux `renameat2(RENAME_NOREPLACE)` 无复制回退；`library.atomic_create` 依赖 `os.link`；`vaultcrypt._write_new` 为兼容 FAT/exFAT 无硬链接/chmod，存在 `lexists`→`os.replace` 检查竞态；`import_library` 最终 `os.rename` 后无目录 fsync；`library.atomic_replace` 目录 fsync 失败发生在 replace 后；`encrypted.export_plain` 仅逐文件原子非整目录发布；真实不受支持文件系统未在已读测试中运行（`test_atomic_move_failure_preserves_original` 为故障模拟）。
- **源码路径及符号**：`src/forest/vault/trash.py:_move`；`src/forest/vault/library.py:atomic_create`、`_write_temp`、`atomic_replace`、`_fsync_dir`、`set_avatar`；`src/forest/vaultcrypt.py:_write_new`、`import_library`；`src/forest/vault/encrypted.py:_commit`、`export_plain`。
- **现有测试依据**：`TEST_PRESENT`：`test_atomic_move_failure_preserves_original`、`test_atomic_create_never_overwrites`、`test_save_keeps_permissions_and_leaves_no_temp_files`、`test_concurrent_writers_and_authentication`、`test_import_never_replaces_a_folder_filled_meanwhile`；未定位真实文件系统/Android 原语矩阵/目录 fsync 失败后状态测试。
- **Android 决策**：Android 必须逐项验证目标设备文件系统/API 的原子重命名、不覆盖创建、目录持久化、权限/隔离、独占锁/并发控制；无法保证的路径/设备必须失败关闭或排除支持，严禁普通复制+改名冒充原子安全；不移植 Linux 对硬链接/renameat2 的具体依赖假设，但须满足等强安全目标。
- **Windows 潜在协调影响**：`UNKNOWN`（原子原语/文件同步语义未核实）。
- **责任平台**：Android（V02/S01/V03/I03/Q02/Q05 真机与故障注入）+ Linux（文档说明具体原语依赖）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（不要求复制 Linux 具体实现）；关闭前阻断支持设备/路径的原子原语矩阵验证与 V02/V03/G4 验收；设备无法满足则 `DEVICE_BLOCKER`。
- **后续关闭条件**：Android 设备/文件系统原语矩阵、逐故障点注入、目录 fsync 失败与进程死亡测试、不支持即失败关闭或排除证据；Linux 文档补具体原语说明；独立复核；Windows `UNKNOWN`。
- **当前状态**：`DOCUMENTATION_WORDING` + `INVESTIGATION_INCOMPLETE`

#### GAP-011 锁定顺序、速记草稿、缓存快照与关闭清理
- **差异编号**：GAP-011
- **关联 SP 编号**：SP-045、SP-046、SP-047、SP-049
- **Linux 文档声明**：`src/forest/gui/storage.py` 类注释称“without discarding edits”；文档称锁定/退出清理确保安全；Android 计划要求先遮盖并撤销会话，再取消任务、清视图与引用，未提交输入随锁丢弃不得写明文草稿。
- **Linux 实际实现或证据状态**：`IdleLock.lock()` 实际停扫描、`capture_page.reset()` 清空速记草稿、`lib.lock()`、再隐藏顶层窗口、重置助手、停模型；并非先隐藏所有视图，首帧/合成器残影未证明，`test_lock_dialog_real` 仅证弹窗相关隐藏；编辑器未保存文本保留（`test_private_gui`）；`PrivateLibrary.resume` 从锁定前缓存快照解锁而非重新认证磁盘版本；`closeEvent` 未显式清助手 `_history/_answer`；仅离开旧加密库时切库停模型；锁定对话框 `QInputDialog.getText` 未套敏感 IME 提示；`exec` 重启保留环境/stdio、吞 `set_inheritable` OSError、测试 skipif。
- **源码路径及符号**：`src/forest/gui/storage.py:IdleLock.lock/arm/timer`、`password()`；`src/forest/gui/main_window.py:activate_library/closeEvent`；`src/forest/gui/capture_page.py:reset`；`src/forest/gui/assistant_page.py:reset`；`src/forest/vault/encrypted.py:lock/resume`；`src/forest/relaunch.py:_close_on_exec/restart`；`src/forest/gui/vault_dialogs.py:_password_field`；`src/forest/gui/storage.py` 类注释。
- **现有测试依据**：`TEST_PRESENT`：`test_private_gui`（编辑器未保存文本保留/手工触发 screen/timer）、`test_lock_dialog_real`（速记 pending 与弹窗隐藏）、`test_capture_cancel_failure_and_close`、`test_locked_and_stale_export_refused`、`test_assistant_forgets_on_library_switch`、`test_restart_replaces_the_process_and_passes_nothing_on`（部分 `/proc`、`/bin/sh` skipif）；未定位首帧无残影、助手锁定在途、关闭助手历史清空、DBus 屏保真实触发、源 `set_inheritable` 失败路径测试。
- **Android 决策**：Android 契约要求先遮盖并撤销会话，再取消任务、清视图/引用、停止敏感过程；未提交输入随锁丢弃且不得写明文草稿；恢复必须重新认证且不得凭缓存快照绕过磁盘/库版本校验；关闭/切库/退出清助手历史/答案/在途请求；口令受控输入；不承诺内存即时彻底擦除；不照搬 Linux 先锁库后隐藏或“不丢弃编辑”注释行为。
- **Windows 潜在协调影响**：`UNKNOWN`（锁定/重启/未保存输入语义未核实）。
- **责任平台**：Linux（修注释/文档、补测试）+ Android（S02/S03/S04/J01/J02）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按更安全决策实现，不复用 Linux 缺陷）；关闭前阻断 S02/S03/G1–G5 锁定、状态重建与真机无障碍验收，任何共享锁定漏洞实际触发即阻断发布。
- **后续关闭条件**：Linux 注释/文档与行为一致并补首帧/助手/关闭/缓存快照证据；Android 真机首帧遮盖、锁后节点/输入、重建、关闭清理与强杀回调测试；独立安全与无障碍复核；Windows `UNKNOWN` 记录。
- **当前状态**：`DOCUMENTATION_WORDING` + `INVESTIGATION_INCOMPLETE`

#### GAP-012 源码唯一联网模块扫描声明未定位
- **差异编号**：GAP-012
- **关联 SP 编号**：SP-077、SP-066
- **Linux 文档声明**：`docs/SECURITY-MODEL.md` 称整个 Linux 程序只有 `src/forest/llm/download.py` 一个联网模块，且测试扫描源码确认。
- **Linux 实际实现或证据状态**：已读测试范围未定位该扫描断言（`UNCONFIRMED`，不等于确定不存在）；本轮未做全仓扫描；`subsandbox_guard.py` 注释提及 `download.py` 与 `llm/client.py`（client 仅 AF_UNIX）；已读 `download.py` 有 HTTPS 主机/跳转白名单、禁系统代理、独占写 0600、大小/SHA-256 校验后替换与用户确认；“唯一联网模块”也不等于无外部程序/Intent/提供方间接外发。
- **源码路径及符号**：`src/forest/llm/download.py`：`host_allowed`、`_Redirects`、`ProxyHandler({})`、`.part` 创建与校验；`src/forest/llm/subsandbox_guard.py` 相关注释；`src/forest/llm/client.py:UnixHTTPConnection`（仅 `AF_UNIX`）；`docs/SECURITY-MODEL.md`。
- **现有测试依据**：`TEST_PRESENT`：`test_host_allowlist`、`test_redirect_off_allowlist_stops`、`test_download_rejects`、`test_download_ok`、`test_download_needs_confirmation`；在已读测试中未定位源码唯一联网模块扫描断言。
- **Android 决策**：Android 核心首版仍强制无 `INTERNET`、无统计/广告/远程崩溃/WebView/自动外链/隐式代发/远程字体，仅必要启动入口导出与用户单密文交接；最终 APK 需检查合并 Manifest/组件/依赖/原生库/资源/运行流量及 Intent/提供方/SDK 间接外发（SP-078/SP-083/TC-024/TC-032），不以 Linux 声明作为证据。
- **Windows 潜在协调影响**：`UNKNOWN`（联网模块与权限/声明未核实）。
- **责任平台**：Linux（定位/补扫描测试或修订声明）+ Android（A04/S01/R01/Q04 最终 APK 审计）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（该 Linux 声明不直接阻断 Android 按自身审计实现）；关闭前阻断 Linux 差异关闭与 Android 发布前联网/组件/间接外发证据闭环；若 Android 核心存在联网/外发则 `RELEASE_BLOCKER`。
- **后续关闭条件**：Linux 找到并运行对应扫描测试或修订文档并保留运行证据；Android 最终 APK 组件/权限/依赖/流量/间接外发独立审计通过；独立复核；Windows `UNKNOWN`。
- **当前状态**：`TEST_EVIDENCE_NOT_FOUND` + `INVESTIGATION_INCOMPLETE`

#### GAP-013 归档隐藏成员未显式拒绝（本轮追加）
- **差异编号**：GAP-013
- **关联 SP 编号**：SP-003、SP-034
- **Linux 文档声明**：Android 计划 I01/I02 要求只允许 `_template.md` 与 `people/...` 树并拒绝隐藏项；Linux 收集导出时跳过隐藏文件；文档未明确说 Linux 导入会拒绝 `people/.hidden.md`。
- **Linux 实际实现或证据状态**：`vaultcrypt._allowed`/`_check_members` 未见显式拒绝 `people/` 下隐藏路径分量；`collect` 仅在导出时跳过隐藏项；现有 `test_unexpected_archive_entries_are_refused` 未覆盖隐藏成员；源码显示差距、未运行验证。
- **源码路径及符号**：`src/forest/vaultcrypt.py`：`collect`、`_allowed`、`_check_members`、`import_library`、`decrypt`；`docs/android/Forest-Android-Plan-v0.1.md` I01/I02。
- **现有测试依据**：`TEST_PRESENT`：`test_unexpected_archive_entries_are_refused`、`test_plaintext_that_is_not_an_archive_is_refused`、`test_hidden_files_and_symlinks_are_skipped_and_reported`；未定位隐藏归档成员导入拒绝测试。
- **Android 决策**：Android 必须按计划显式拒绝所有隐藏路径分量/隐藏成员（如 `people/.hidden.md`），并加入反例测试；不得沿用 Linux “仅导出跳过、导入未显式拒绝”的行为；隐藏文件/临时项不进入新加密库或交换包。
- **Windows 潜在协调影响**：`UNKNOWN`（归档隐藏成员策略未核实，三端需确认名称规范化/隐藏定义）。
- **责任平台**：Android（I01/I02 实现与测试）+ Linux（评估是否补拒绝校验或修订文档）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按计划更严格实现）；关闭前阻断 I02/导入成员白名单测试与 G3/G4 验收；若隐藏成员进入 Android 库/交换包则阻断发布。
- **后续关闭条件**：Android 隐藏成员/隐藏路径负例测试通过、独立复核；Linux 修订文档或实现并补测试（不改本轮其他平台）；三端协调隐藏定义，Windows `UNKNOWN`。
- **当前状态**：`IMPLEMENTATION_DIFFERENCE`（相对计划/安全期望；本轮追加，待独立审查）

#### GAP-014 一致性检查异常捕获与读取边界（本轮追加）
- **差异编号**：GAP-014
- **关联 SP 编号**：SP-032、SP-033
- **Linux 文档声明**：`docs/SECURITY-MODEL.md` 未专门声明 `check.run` 覆盖全库/所有解析异常；代码注释/测试语境易被理解为统一一致性检查；Android 计划 V01/V02 要求私库打开/校验缺对象或索引无效不得半开。
- **Linux 实际实现或证据状态**：`check.run` 首行 `path.read_bytes()` 位于 try 外且未走 `read_file` 大小/不跟随保护；只捕获 `DecodeError`，不捕获 `FrontmatterError`；仅遍历顶层明文 `people/*.md`、不检查加密库；`Library.scan` 才捕获 `DecodeError`/`FrontmatterError`/`OSError` 并隔离坏文件；现有坏文件测试实际验证 `scan`，未定位 `check.run` 专用测试。
- **源码路径及符号**：`src/forest/vault/check.py:run`；`src/forest/vault/library.py:scan`、`load`、`read_note`；`src/forest/vault/frontmatter.py:Document`、`DecodeError`、`FrontmatterError`。
- **现有测试依据**：`TEST_PRESENT`：`test_bad_files_are_reported_not_fatal`、`test_unparseable_note_is_isolated`、`test_scan_reads_everything_and_writes_nothing`（均验证 `Library.scan`）；未定位 `check.run` 专用测试/`FrontmatterError` 直接测试。
- **Android 决策**：Android 库校验覆盖密文对象、索引引用、路径/对象 ID、快照与全部解析异常边界，缺对象/索引无效/损坏对象失败关闭不半开；只读校验不得修改/删除数据；畸形 Markdown/Frontmatter 只读或整项拒绝；不得以 Linux `check.run` 仅顶层明文能力作为 Android 校验实现。
- **Windows 潜在协调影响**：`UNKNOWN`（一致性检查覆盖范围与异常处理未核实）。
- **责任平台**：Android（V01/M01/Q02 全库校验实现）+ Linux（文档说明与补 `check.run` 测试/实现缺口）；Windows `UNKNOWN`。
- **是否阻断 Android**：否（Android 按自身全库校验实现）；关闭前阻断 V01/M01/G3-G4 校验验收及 Linux 差异关闭；Android 若出现半开库则阻断发布。
- **后续关闭条件**：Linux 澄清文档/修复或补 `check.run` 测试（含 FrontmatterError/读取边界）；Android 全库损坏/缺对象/坏索引/只读校验测试与独立复核；三端协调记录 Windows `UNKNOWN`。
- **当前状态**：`IMPLEMENTATION_DIFFERENCE` + `TEST_EVIDENCE_NOT_FOUND`（本轮追加）

#### GAP-015 私库加密导出与标准库时间语义差异（本轮追加）
- **差异编号**：GAP-015
- **关联 SP 编号**：SP-004、SP-079
- **Linux 文档声明**：Android 计划 I05/D-002 要求必要时间与格式语义一致；文档未明确区分标准库与 `PrivateLibrary` 导出 mtime 语义。
- **Linux 实际实现或证据状态**：`vaultcrypt.pack`（L290）定义 tar 成员时间：`info.mtime = int(path.stat().st_mtime) if reader is None else 0`（L308）。标准库 `export_library` 的 reader 为 None，使用整数文件修改时间；私库 `export_private`（L369）传 `lib.read_asset` 作为 reader，tar 成员 mtime 置 0，故 `export_private` 不保留文件 mtime（L377 调用 `pack`）。`pack` 还使用 `gzip.compress(raw.getvalue(), 6, mtime=0)`（L311）把 gzip 容器头时间置 0；这是独立于 tar 成员时间的容器头字段。`import_library` 仅在 `m.mtime` 非零时 `os.utime(target, (m.mtime, m.mtime))`（L499/L501）。资料中的业务日期（如 Markdown/frontmatter 日期字段）是内容数据，不是上述归档成员/容器头/stat 时间。`test_imported_files_are_private_and_keep_mtime` 只覆盖标准库导出，未覆盖 `export_private`。
- **源码路径及符号**：`src/forest/vaultcrypt.py`：`pack`（L290，L308 为 `TarInfo.mtime`，L311 为 `gzip.compress(..., mtime=0)`）、`export_private`（L369）、`export_library`（L352）、`_finish_export`（L376，L377 调用 `pack`）、`import_library`（L499 `if m.mtime`，L501 `os.utime`）；`src/forest/vault/encrypted.py`：`active_files`（L284）、`read_asset`；`docs/android/Forest-Android-Plan-v0.1.md` D-002/I05。
- **现有测试依据**：`TEST_PRESENT`：`test_imported_files_are_private_and_keep_mtime`（标准库）、`test_round_trip_restores_template_and_people`、`test_export_file_is_private`、`test_import_rejects_unrepresentable_timestamp`；未定位私库 `export_private` mtime 语义/往返测试。
- **Android 决策**：三端时间语义尚未冻结，Android 禁止自行决定最终跨平台规则；必须按 D-002 区分并验证 gzip 容器头时间、tar 成员时间与资料业务日期，明确哪些时间属于数据完整性、哪些为文件 stat 元数据、是否保留/归一化/丢弃。不得声称继承 Linux 私库导出保留 mtime；导出与读回比对使用三端冻结规则，若无法保留必要时间而影响数据语义，不得静默丢字段/显示成功；**I05/G4 在时间语义冻结与验证前保持阻断**。
- **Windows 潜在协调影响**：`UNKNOWN`（时间语义与交换包成员时间保留/归一化未核实，需三端确认）。
- **责任平台**：Linux（澄清/补私库 mtime 测试或文档）+ Android（I05/D-002 时间语义验证）；Windows `UNKNOWN`。
- **是否阻断 Android**：是（D-002 必要时间/格式语义尚未三端冻结且无测试前，导出成功判定不得通过，I05/G4 保持阻断）；三端协调与验证关闭后解除。
- **后续关闭条件**：三端冻结 gzip 容器头时间/tar 成员时间/业务日期的校验与归一化规则并记录；Android 导出/读回比对与 Linux 私库往返测试；Linux 补充 `export_private` 时间语义说明/测试（不改 Linux 文件于本轮）；独立 Q01/Q04 复核；Windows `UNKNOWN` 记录。
- **当前状态**：`IMPLEMENTATION_DIFFERENCE` + `ANDROID_STRICTER_DECISION`（本轮追加，待三端协调与独立审查）

## 9. 三端协调、统计与交叉检查

### 9.1 需要三端协调的事项（Windows 全为 `UNKNOWN`）

| 编号 | 协调主题 | Linux 证据/现状 | Android 决策/要求 | Windows 状态 | 待协调与关闭条件 |
|---|---|---|---|---|---|
| XC-01 | RMVAULT1 参数范围与版本 | 固定 `RMVAULT1`/`VERSION=1`；默认 262144/3/4；Linux 接受 8192–524288/1–6/1–8 且 encrypt 可覆盖；不改 Linux 私库 | D-001/AR-006：首版固定 RMVAULT1 v1，仅接受正式默认参数，拒绝其他含更高组合，不选替代格式、不降参 | `UNKNOWN` | 三端确认默认/拒绝策略、互操作向量与未来版本扩展流程；Android 侧 I01/F01/Q01 验证关闭 |
| XC-02 | 口令与 Unicode 语义 | `_passphrase_bytes` 先按原始 Unicode 码点检查 `<12` 再 NFC→UTF-8，不 trim/截断、不在 NFC 后二次检查长度；规范等价输入只有双方原始均≥12 时保证相同派生输入，仅一方原始不足时各自按原始长度判定；未验证 Android/Windows | K01/SP-001：完全相同顺序与边界，原始≥12 即使 NFC 后<12 仍通过长度阶段，禁 UTF-16 单元计数/trim/截断/自动补齐/二次长度检查，不得宣称所有 NFC/NFD 等价输入必然同接受结果，不改变批准参数；低内存拒绝不降参；最大长度/强度待决策 | `UNKNOWN` | 三端确认码点边界、组合/补充平面向量、NFC 后码点减少案例、单方原始不足案例及最大长度/强度政策；Android K01/F01/TC-001 验证 |
| XC-03 | 导出读回完整性 | `_finish_export` 仅解密+成员结构校验；`export_library(verify=False)` 可跳过；无源摘要/时间/排除比对 | D-002/SP-079：源快照、目标读回、完整认证解密、成员/路径/长度/摘要、必要时间格式、排除项全部一致；任何失败不成功、保留源、无明文、残留报告 | `UNKNOWN` | 三端协调成功状态机、源快照/摘要/时间语义（含 GAP-015）、外部残留处理；Android I05/Q01/Q02 关闭 |
| XC-04 | 错误分类 | 源码实际 `NotAnExport`/`UnsupportedExport`/`WrongPassphraseOrDamaged` 等及私库多类错误；CLI 已确认按类显示文案/退出码，GUI 未核实 | A03/SP-011：封闭非敏感错误码，区分必要行动不泄露认证/内容，日志/异常无路径/正文，避免 oracle | `UNKNOWN` | 三端确认封闭错误类别/退出码/UI 语义与 oracle 反例；Linux 文档修订；Android A03/I01/U05 验证 |
| XC-05 | 改密及历史备份 | `change_password` 校验旧口令后重包裹同一主密钥，`.enc` 不变；旧备份/旧 meta/旧导出仍可能解密；无直接改密负例测试 | V03/SP-009：改密重包裹并重认证索引；UI 明确不撤销旧备份；泄密需新建库迁移；改密中断只留完整旧版/新版 | `UNKNOWN` | 三端确认旧备份披露/迁移/中断语义与测试向量；Android V03/Q02 与独立复核关闭 |
| XC-06 | 回收站与交换排除项 | 私库回收是认证索引虚拟映射（磁盘无 `.forest-trash/`）；标准库物理 `.forest-trash/`；导出排除回收站/隐藏/软链/`ai/`/`tools/`；`.forest-*` 静默不计数；导入隐藏成员未见显式拒绝 | Android 使用认证回收映射、无明文回收目录；D-002 排除项准确报告；导入拒绝隐藏成员；不沿用 Linux 静默跳过/宽松隐藏行为 | `UNKNOWN` | 三端确认逻辑/物理回收表示、排除类别、跳过计数口径、隐藏成员规范化；Android V03/I01/I02/I05/Q01/Q02 关闭；Linux 文档同步 |
| XC-07 | 数据格式与无损往返 | Markdown BOM/CRLF/LF/末尾换行/注释/未知字段保留；交换包 `_template.md`+`people/` gzip/PAX tar；标准库导出保留 mtime、私库导出置 0；隐藏成员 GAP-013 | M01/SP-032/F02：受限 Markdown 字节级/字段保真，未知字段保留，复杂/畸形只读/拒绝不静默改写；首版既有合法头像/附件及未改动字节无损保留、不自动重绘/重编码/删元数据，P5 X06 新头像不纳入首版往返；双端互验不自动合并/覆盖；时间语义按 XC-03/GAP-015 冻结 | `UNKNOWN` | 三端冻结无损字段/换行/日期/时间语义、排除白名单与夹具基准；Android M01/F01/F02/Q01 互验（含首版既有头像/附件无损字节，X06 独立）；Windows 保持 `UNKNOWN` 不代决策 |

### 9.2 最新统计与 AR-002 修订

- **资产/边界**：AS-001–AS-017 共 17 项（无新增、无重编号）；TB-001–TB-015 共 15 条（无新增、无重编号）。
- **原 59 条 SP 编号保持**：SP-001–SP-011、SP-021–SP-035、SP-041–SP-056、SP-061–SP-077，未删除、未合并、未重新编号。
- **原 59 条精确统计**：`REQUIRED` 52、`UNVERIFIED` 5（SP-005、SP-010、SP-011、SP-056、SP-077）、`BLOCKED` 1（SP-076）、`OUT_OF_SCOPE` 1（SP-025）；非 `REQUIRED` 合计 **7**（`UNVERIFIED`+`BLOCKED`=6，`OUT_OF_SCOPE` 另计）。原正式证据字段含 `UNCONFIRMED` 的条目更正为 **29** 条（上一轮报告误写 28；本轮按 59 条正式字段重查；SP-049/SP-052 等正文出现的 `UNCONFIRMED` 不计入正式证据字段，避免口径混淆）。
- **本轮新增 6 条**：SP-078、SP-079、SP-080、SP-081、SP-082、SP-083，全部 `REQUIRED`，理由分别为 D-004 首版 AI/语音/模型运行时/隐藏入口排除、D-002 导出完整成功判定、D-006 备份/设备迁移排除、D-006 外部提供方单密文授权、D-005 支持范围/信任假设披露、D-007 构建签名升级撤回供应链完整性；原 59 条无变化编号。
- **本轮状态调整**：SP-005 因 D-001 关闭策略待定，由 `UNVERIFIED` 调整为 `REQUIRED`（Android 实现与验证仍 `NOT_RUN`）；其余原状态不变。若仅按当前 59 个原编号统计：`REQUIRED` 53、`UNVERIFIED` 4、`BLOCKED` 1、`OUT_OF_SCOPE` 1。
- **最新 65 条统计**：`REQUIRED` **59**、`UNVERIFIED` **4**（SP-010、SP-011、SP-056、SP-077）、`BLOCKED` **1**（SP-076）、`OUT_OF_SCOPE` **1**（SP-025）；非 `REQUIRED` 合计 **6**（`UNVERIFIED`+`BLOCKED`=5，`OUT_OF_SCOPE` 另计）。
- **最新证据类型统计**：原 59 条含 `UNCONFIRMED` 29 条 + 新增 6 条均含 `UNCONFIRMED` = **35** 条；所有未来 Android 验证状态 `NOT_RUN`，Linux 现有测试仅 `TEST_PRESENT`。原报告 `28` 已按正式字段更正为 29；本轮新增条目不改变原编号追踪。
- **验证场景**：TC-001–TC-034 共 **34** 个稳定编号；每个 TC 包含 16 项必需字段；AS/TB/SP/TC/GAP 交叉引用均为已定义编号。
- **覆盖**：65 条 SP 均由至少 1 个 TC 追踪；**SP 对 TC 覆盖率 65/65 = 100%**；无孤立 SP、无未覆盖条目。原 59 条中 SP-025 以范围排除与禁入校验 TC-012 追踪并在 A02-4 写明 `OUT_OF_SCOPE` 禁止措施/重审触发条件。
- **GAP 登记**：GAP-001–GAP-012 完整覆盖上一轮 12 项；另追加 GAP-013（隐藏归档成员）、GAP-014（`check.run` 异常/读取边界）、GAP-015（私库/标准库时间语义）共 **15** 条；所有 Windows 项 `UNKNOWN`。
- **AR-001 修正**：SP-002、SP-008 两处错误引用已按语义核实修正为 `SP-011`；全局复查未再使用未定义或不存在的 SP 引用。
- **AR-005 源码归属核对**：已修正 `export_private`（`vaultcrypt.py:369`）与 `active_files`/`export_plain`（`encrypted.py:284/289`）归属；同步改正 `_write_temp`/`atomic_replace`/`atomic_create`/`_fsync_dir`/`set_avatar` 属 `library.py`（`files.py` 仅 `read_file`）、`ModelController.start` 属 `gui/llm_control.py`、`capture.parse` 属 `src/forest/capture.py`、字段排序日志示例/`test_socket_dir_is_private` 等；THREAT-MODEL 中同类归属与 AR-006 固定格式/gzip-PAX tar 风险一并修正。
- **AR-003 核对**：第 6.1 节五条路径按实际符号、落盘介质、原子性/失败/明文残留逐行区分，不再混用标准库/加密库/明文恢复/Android 导入。
- **AR-004 核对**：THREAT-MODEL 第 4 节已拆分为 Linux 现状、Android 首版目标、P5 未来能力三部分，补充外部密文导入、Linux 明文恢复、CHAT 最近两层历史与速记临时身份目录，不再宣称所有 Linux 模型输入均为逐条显式选择。

### 9.3 文档级交叉检查与自检

- [x] 所有 AS（17）、TB（15）、SP（65）、TC（34）、GAP（15）编号唯一；原 59 条 SP 编号未重编号。
- [x] 所有引用仅使用已定义编号：AR-001 所述未定义旧引用已清除；五条路径与 SP 交叉引用为 SP-001–083 已定义项；TC/SP 双向映射见 6.2 与 7.2。
- [x] 无孤立安全保障：65/65 SP 均由至少一个 TC 追踪；无没有责任任务的适用 SP、无没有失败影响的 TC；无遗漏的 TC 16 字段（逐条核对）。
- [x] 未把任何未执行验证写成通过；所有未来 Android 验证为 `NOT_RUN`；Linux 仅 `TEST_PRESENT`；未把 `UNCONFIRMED` 写成可忽略。
- [x] 源码符号/路径归属按四名只读工人实际证据及负责人定点读取核对；未虚构函数名或测试名；Windows 全部 `UNKNOWN`，未修改 Linux/Windows/第三方文件。
- [x] 已区分标准库、加密库、Linux 明文恢复、Android 新加密库导入、外部提供方；未把 Linux 已知限制写成 Android 安全保证；不承诺运行时内存即时彻底擦除。
- [x] 遵守权限：本轮仅修改两个授权 Markdown 文件；未创建第三文件；未联网、未安装依赖、未构建/测试、未创建代码、未提交/推送、未扩大权限；最终状态保持 `PENDING INDEPENDENT REVIEW`。
