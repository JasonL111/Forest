# Forest Android 威胁模型：资产与信任边界基线

- 任务：A02-1（敏感资产及信任边界清单），并同步 A02-3/A02-4/A02-5 的边界、数据流与跨平台修订（详细验证场景/责任阻断/差异登记见 `SECURITY-PARITY.md`）
- 状态：**DRAFT · NOT VERIFIED**；**A02 整体未完成，G0 未通过，等待总指挥独立审查**
- 范围声明：资产与信任边界基线；A02-3/A02-4/A02-5 仅设计文档，不表示已完成验证或批准 Android 实现。
- 规划与证据基线：B0（`docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv`、`docs/SECURITY-MODEL.md` 及当前 Linux 工作区源码/测试的只读提取）
- 日期：2026-12-16

> 本文件区分 Linux 既有证据、Android 必须继承的目标与尚未确认事项。未来设计不表述为已实现事实；语音相关资产明确为尚未合并的未来功能（L02）。“未知”不等于“通过”。本轮未执行测试，也未批准任何 Android 技术实现。

## 1. 方法与约束

- 资产覆盖 AS-001 至 AS-017，共 17 项，含尚未合并的语音未来功能（L02）。
- 信任边界独立编号为 TB-001 至 TB-015，共 15 项，逐项区分 Linux 已存在边界与 Android 未来需研究边界。
- 证据类型：`SOURCE`、`DOCUMENTATION`、`TEST_PRESENT`、`UNCONFIRMED`。测试存在不代表测试通过。
- Linux 证据来自只读源码与文档提取；工人报告中的未确认项保留为待验证项。每条安全证据的细节、测试名称与证据类型另见 `SECURITY-PARITY.md`。
- Android 具体技术实现尚未开始；文中“必须”“目标”“待研究”均为约束或未知，不是既成实现。
- 本轮不决定 Android 具体技术实现，不建立工程、构建或运行时代码；正式决策 D-001 至 D-007、A02-3 反例矩阵、A02-4 责任阻断、A02-5 GAP 登记均见 `SECURITY-PARITY.md`，本轮只修订授权文档。
- 信任边界的“责任人”字段保留待指派角色，不虚构人员；实际复核人待总指挥登记，完整验证与独立验收尚未完成。

### 敏感程度口径

- **极高**：泄露直接破坏口令、密钥、完整私人关系、身份、语音原始内容、签名私钥等核心安全。
- **高**：泄露可关联真实人物、关系、私人记录或密文结构，需严格最小化与加密保护。
- **中**：经过严格最小化后单条价值有限，但组合或失效可升级为高敏感；绝不表示可以公开或上传。

## 2. 资产清单

### AS-001 用户口令

- **敏感程度**：极高
- **产生位置**：用户在建库、解锁、改密、加密导入/导出界面输入；Linux 已实现 `src/forest/gui/vault_dialogs.py` 的 `_password_field()` 与 `_PassphraseDialog`，`src/forest/gui/storage.py` 的 `password()` 另有口令对话框；Android 未来仅允许受控输入界面。
- **允许访问的主体**：用户本人；仅在输入控件与密钥派生/口令校验的最小密码边界内短暂可见。领域逻辑、模型、日志、设置、其他应用均不得获取。
- **允许的数据去向**：仅进程内短暂内存及 Argon2id/包裹/解包调用；不得进入磁盘、设置、日志、剪贴板、导出明文、崩溃报告、备份、网络或模型提示。
- **持久化要求**：禁止持久化；不得写入 `settings.json`、库文件、明文草稿、saved state 或系统凭据备份。Linux 设置源码字段与文档均不含口令；Android 必须禁止敏感状态保存。
- **生命周期**：仅在明确建库/解锁/改密/导入/导出动作时产生；使用后尽快释放；关闭对话框、取消、锁定、切库、退后台或退出时清除视图中的引用与输入控件内容。
- **销毁或释放要求**：对话框关闭清空控件、局部引用置空；锁定/退出丢弃会话并依赖防转储/内存隔离降低残留。**不得宣称运行时内存即时彻底擦除**；Android 必须审查输入法、自动填充、辅助服务、进程重建与系统缓存残留。
- **当前已知限制**：Python/Qt 字符串不保证即时清零；`storage.password()` 使用普通 `QInputDialog.getText`，未套用 `vault_dialogs` 的敏感输入法提示与禁右键菜单；Linux 口令规则仅强制至少 12 码点，无上限/强度强制，CLI 对单字符重复仅警告；剪贴板与输入法可能留存；Android 输入法/剪贴板/屏幕捕获边界均未验证；改密不撤销旧备份。
- **关联 Linux 依据**：`src/forest/vaultcrypt.py`（`MIN_PASSPHRASE=12`、`_passphrase_bytes`、`_derive_key`、KDF 常量）、`src/forest/gui/vault_dialogs.py`（`_password_field`、`_PassphraseDialog.done`）、`src/forest/gui/storage.py`、`src/forest/harden.py`、`docs/SECURITY-MODEL.md`；测试 `test_short_passphrase_is_refused_before_anything_is_written`、`test_twelve_chinese_characters_are_enough`、`test_composed_and_decomposed_passphrases_are_the_same_key`（仅 `TEST_PRESENT`）。

### AS-002 主密钥

- **敏感程度**：极高
- **产生位置**：Linux `src/forest/vault/encrypted.py` 的 `PrivateLibrary.create` 使用 `os.urandom(32)` 生成；随后由 `_wrap` 经口令派生密钥包装进 `vault.meta`。Android 未来仅在创建/解锁/改密的加密边界产生或解包。
- **允许访问的主体**：仅加密库实现内的最小密码边界；用户不直接读取裸密钥，界面、领域逻辑、日志、模型、其他应用、文件提供方均不得获得。
- **允许的数据去向**：仅在受保护的进程内内存用于对象/索引加解密及主密钥重新包裹；持久化时只能是口令保护下的包装密文；不得导出为明文、进入备份明文、日志、崩溃报告或模型输入。
- **持久化要求**：只允许以认证加密的包裹形式持久化在私有加密库元数据中；Android 未来仅允许密文位于凭据加密区的私有 `noBackupFilesDir`，禁止外部存储/云备份/设备迁移/明文临时文件。不得以“设备绑定密钥”替代未验证的密码语义。
- **生命周期**：建库随机生成 → 口令包裹落盘 → 解锁解包入内存 → 会话内使用 → 锁定/切库/退后台/退出丢弃引用；改密时校验旧口令后用同一主密钥重新包裹，不轮换主密钥。
- **销毁或释放要求**：锁定 `PrivateLibrary.lock()` 将 `_key` 置 `None` 并清空 `_files`，退出/切库停止相关任务并丢弃引用；需依赖核心转储关闭与系统隔离。**无法证明内存即时归零，不得承诺彻底擦除。** 旧整库备份/旧 `vault.meta` 仍可被旧口令解密，不能声称改密已销毁旧主密钥副本。
- **当前已知限制**：`PR_SET_DUMPABLE` 经 `exec` 会复位，harden 失败仅警告不退出；Python/系统内存、交换区/崩溃转储未证明无残留；锁只清引用；旧备份与旧导出风险持续；Android 硬件密钥库、内存加密、强杀后的密钥残留与备份排除均待研究；更改主密钥未在 Linux 改密流程实现，怀疑泄露需另建新密钥库迁移。
- **关联 Linux 依据**：`src/forest/vault/encrypted.py`（`MAGIC=b"ForestPrivate01"`、`HEADER`、`create`、`_wrap`、`_unwrap`、`lock`、`resume`、`change_password`）、`src/forest/harden.py`、`src/forest/__main__.py`、`docs/SECURITY-MODEL.md`；测试 `test_private_round_trip`、`test_locked_and_stale_export_refused`（`TEST_PRESENT`）。

### AS-003 派生密钥

- **敏感程度**：极高
- **产生位置**：Linux `vaultcrypt._derive_key` 用 Argon2id 从口令与随机 16 字节盐派生；`encrypted._derive` 固定以 262144 KiB、3 轮、4 路调用。另包括包裹主密钥的密钥及 AES-GCM 对象/索引用主密钥所代表的加密能力。Android 未来仅允许在受维护的密码库适配层短暂派生。
- **允许访问的主体**：仅密码学适配层与认证加解密边界；不得向界面、领域逻辑、模型、日志、外部应用暴露。
- **允许的数据去向**：仅进程内短暂内存，用于包裹/解包主密钥、认证加密索引/对象、验证口令；不得持久化派生密钥、不得缓存口令加速下次解锁、不得作为明文文件/数据库密钥直接暴露给其他子系统。
- **持久化要求**：禁止持久化派生密钥；解锁时按需重新派生或解包会话密钥。
- **生命周期**：解锁时短暂派生并用于解包主密钥 → 丢弃口令派生密钥引用 → 会话内主密钥授权对象操作 → 锁定/切库/退出丢弃；不得在多个资料库间复用同一会话密钥。
- **销毁或释放要求**：清除局部引用、结束派生调用、丢弃会话；依赖防转储/进程隔离。不得承诺 Python 或运行时内存即时清零；错误口令/失败路径也不得留下可用密钥引用。
- **当前已知限制**：Linux 测试大量使用 `fast_kdf`/`fast` 替身降低参数，仅 `test_real_default_parameters` 检查真实默认导出参数；`decrypt` 接受范围较宽的 KDF 参数（8192–524288 KiB、1–6 轮、1–8 路），与 Android 计划只接收默认参数不一致；未验证 cryptography/OpenSSL 版本、原生 ABI、随机数与常量时间；内存无显式清零；Android 具体密钥管理/派生实现尚未开始。
- **关联 Linux 依据**：`src/forest/vaultcrypt.py`（`_passphrase_bytes`、`_derive_key`、KDF 常量）、`src/forest/vault/encrypted.py`（`_derive`、`_wrap`、`_unwrap`、`_seal`、`_open`）、`tests/test_vaultcrypt.py`、`tests/test_private.py`、`docs/SECURITY-MODEL.md`；测试 `test_real_default_parameters`、`test_argon2id_is_available`、`test_composed_and_decomposed_passphrases_are_the_same_key`（`TEST_PRESENT`）。

### AS-004 解密后的笔记

- **敏感程度**：极高
- **产生位置**：加密库对象认证解密或加密导入验证后进入领域逻辑/界面/编辑器/预览；Linux 标准库则为用户目录中的明文 Markdown（已知现状，不是 Android 目标）。Android 未来只应在已认证会话内按需解密到内存/受控视图。
- **允许访问的主体**：已通过重认证的用户及其当前会话的界面、领域逻辑、搜索与预览；未来可选助手/速记仅在用户明确选择笔记或明确进入正文复核流程时，可向本地隔离模型提供最小必要文本；头像不得进入提示。模型、日志、其他应用、文件选择器、输入法（除非用户编辑的文本输入）不得获得未选择内容。
- **允许的数据去向**：加密库密文对象/认证索引；进程内受控视图与内存；未来可选 AI 仅经已验证私有 IPC 到本地无网络模型；用户明确动作的复制或外部交接需披露风险且 Android 首版禁止明文外部导出/分享/自动外链。禁止磁盘明文库/数据库/索引/草稿、日志、分析、备份、网络、系统剪贴板自动复制。
- **持久化要求**：仅允许认证加密后的对象与索引持久化于应用私有、凭据加密、无备份存储；禁止明文数据库、WAL、索引、搜索历史、头像缓存、自动草稿、任务快照与敏感 saved state。标准库明文回滚/临时文件机制不移植到 Android。
- **生命周期**：解锁后按需认证解密 → 内存视图/编辑 → 提交时重加密并原子提交 → 锁定/切库/离前台/退出取消回调并丢弃视图与引用；删除进入加密回收站，恢复不覆盖同名，永久删除需确认。
- **销毁或释放要求**：先遮盖/隐藏视图并撤销会话，再取消搜索/导入/导出/模型任务，清视图数据、剪贴板引用、历史与缓存引用，停止敏感进程；旧回调校验会话/库/版本后拒收。**不得承诺运行时内存即时彻底擦除**，编辑器未保存文本、Qt/QImage 渲染缓存、系统快照与进程重建需专门验证；Android 锁定时未提交输入按计划丢弃且不得写明文草稿。
- **当前已知限制**：Linux 标准库为明文且保存明文回滚日志（仅标准库）；普通 `Library.save` 与回收站无跨进程锁，存在 TOCTOU；锁后编辑器未保存文本可保留、Qt 缓存不清零；`resume` 使用内存快照；导出的明文恢复由用户操作；模型 CHAT 模式可结合模型知识与最近两层历史；Python/Qt 不保证内存擦除；Android 屏幕/最近任务/分屏/无障碍/输入法/备份/进程重建均无实现与真机证据；整库旧快照回滚与对象大小数量时间泄露不得宣称已解决。
- **关联 Linux 依据**：`src/forest/vault/encrypted.py`（`_seal`/`_open`/`_commit`/`_read`/`lock`/`change_password`）、`src/forest/vault/files.py`（`read_file`）、`src/forest/vault/library.py`（`atomic_replace`/`atomic_create`/`set_avatar`）、`src/forest/gui/preview.py`（`SafeBrowser`）、`src/forest/gui/storage.py`（`IdleLock.lock`）、`src/forest/gui/main_window.py`、`src/forest/vault/batch.py`、`docs/SECURITY-MODEL.md`；测试 `test_private_round_trip`、`test_tampered_file_is_rejected`、`test_concurrent_writers_and_authentication`、`test_lock_dialog_real`、`test_preview_links_ask_and_remote_images_blocked`（`TEST_PRESENT`）。

### AS-005 联系人身份

- **敏感程度**：极高
- **产生位置**：用户输入的人物资料/别名/组织/角色/地点，Notes Markdown 的 `people/` 树；导入的数据；速记身份目录从资料库构造的临时编号目录（Linux `src/forest/llm/capture.py` 初筛只发送目录字段，正文仅匹配/选定后发送）。Android 未来全部来自加密库，不接入系统联系人。
- **允许访问的主体**：认证用户、当前会话的领域逻辑/列表/搜索/详情/预览；未来可选速记仅可在明确请求中向本地隔离模型提供最小身份目录字段，并排除头像与无关正文；模型不得读取整库、任意路径或其他人物资料。日志、设置、其他应用、系统联系人提供方、通知均不得访问。
- **允许的数据去向**：仅加密库对象及认证索引；进程内受控视图/内存；明确选择的速记身份目录可经本地私有 IPC 送到隔离模型。禁止进入系统联系人、云同步、网络、日志、设置、广告/统计、系统剪贴板自动复制；首版无分享/同步/通知。
- **持久化要求**：仅认证加密持久化；不得在明文索引、搜索历史、系统联系人数据库、头像缓存、缩略图、自动草稿或备份中出现；默认导出仅加密且不含隐藏项/回收站/`ai/`/`tools/`。
- **生命周期**：在认证会话中创建/读取/搜索/编辑 → 认证提交 → 回收站/恢复/永久删除；锁定/切库/退出清除视图、搜索查询与结果引用及临时捕获身份映射。
- **销毁或释放要求**：清身份目录缓存、搜索输入/结果、临时编号映射与模型/UI 引用；取消迟到回调，锁定后旧结果不可显示；依赖私有存储与进程保护，**不承诺即时内存清零**、不承诺介质级安全删除；外部导出密文仍由用户控制。
- **当前已知限制**：`capture` 临时身份目录仍可能在同一请求/批处理中被模型关联；模型正文自身可包含身份敏感信息；Linux CHAT 保留最近两层历史；复制回答/邮件准备可将内容交给剪贴板或外部程序；日志示例含 `notes=2` 短值；Android 无系统联系人集成但 IME/剪贴板/辅助服务/屏幕捕获边界未验证；未来模型隔离依赖同账户桌面限制，不能简单移植到 Android。
- **关联 Linux 依据**：`src/forest/vault/encrypted.py`（认证对象/索引/回收站映射）、`src/forest/vault/files.py`（路径边界）、`src/forest/gui/preview.py`、`src/forest/gui/assistant_page.py`（上下文选择）、`src/forest/llm/capture.py`（`identity`/`discover`/`detail`、临时编号 `p{i}`）、`src/forest/llm/sandbox.py`、`docs/SECURITY-MODEL.md`；测试 `test_batched_discovery`、`test_assistant_lists_notes_and_respects_switches`、`test_assistant_draft_uses_only_picked_people_and_copy`（`TEST_PRESENT`）。

### AS-006 私人关系及评价

- **敏感程度**：极高
- **产生位置**：用户撰写的笔记正文、关系/往来记录、评价与承诺；速记对用户口述句子的提取建议（仅作待确认建议）；导入的 Markdown。Android 未来全部位于加密库，速记/助手属后续可选能力。
- **允许访问的主体**：认证用户及当前会话的领域逻辑/预览/搜索；未来可选助手仅在用户逐篇选择并预览后向本地无网络模型发送最小文本；模型输出与速记解析均视为不可信，不得直接成为关系事实。日志、设置、其他应用、系统通知、联系人提供方均不得访问。
- **允许的数据去向**：加密库密文对象/认证索引；受控视图与内存；用户明确选择的本地模型上下文（未来可选，首版排除）；Linux 现有“准备邮件”需用户确认后交给外部邮件程序且不自动发送，但 Android 首版不启用外链/分享/代发，未来仅允许用户明确选择的单个加密文档交接。禁止网络同步、统计、云备份、明文导出、自动草稿、日志/错误原文、自动写回。
- **持久化要求**：仅认证加密持久化，未知字段保真；禁止明文数据库、全文索引、草稿、回滚文件、任务快照与敏感 saved state；搜索/助手上下文不得写入历史文件；速记结果仅用户逐条确认后进入加密提交。
- **生命周期**：创建/编辑/导入 → 原子认证提交 → 回收/恢复/永久删除 → 加密导出/导入（用户显式）；锁定/切库/退出取消在途模型/速记/搜索结果并清除视图引用。
- **销毁或释放要求**：遮盖视图、撤销会话、清空上下文/答案/速记草稿、取消模型请求、停止敏感进程；删除仅进入回收站/密文删除，不保证介质级擦除；**不承诺运行时内存即时彻底擦除**；外部密文导出与外部邮件副本不由应用控制。
- **当前已知限制**：Linux 存在明文标准库及明文回滚日志（不移植）；助手输出不自动写回，但“记入往来”可经二次确认保存；速记原文校验仅降低错配/错误，用户仍需核对；CHAT 使用最近两层历史且可结合模型知识，与部分文档表述有差异；剪贴板/邮件门户/外部默认程序为额外暴露面；模型同 UID 与 Landlock 回退限制；Android 首版 AI/语音/外链/分享均排除，尚无实现或附件/关系字段真机验证。
- **关联 Linux 依据**：`src/forest/vault/encrypted.py`、`src/forest/vault/library.py`、`src/forest/vault/frontmatter.py`、`src/forest/gui/preview.py`、`src/forest/gui/assistant_page.py`、`src/forest/gui/answer_view.py`、`src/forest/llm/capture.py`、`src/forest/mail.py`、`src/forest/llm/prompts.py`、`docs/SECURITY-MODEL.md`；测试 `test_assistant_not_in_notes_and_log`、`test_capture_local_pipeline`、`test_uncertain_attribution_and_deletion`、`test_links_ask_first_and_only_web_or_mail`、`test_portal_gets_plain_text_and_nothing_else`（`TEST_PRESENT`）。

### AS-007 Markdown 元数据

- **敏感程度**：高
- **产生位置**：笔记与资料 Markdown 的 frontmatter/字段/日期/自定义未知字段、注释、BOM/换行等；导入的 Markdown；速记建议经原文校验后可能修改的受控字段。Android 未来以加密 Markdown 为数据模型，不执行任意 YAML 类型构造。
- **允许访问的主体**：认证用户、受限 Markdown 解析器/领域逻辑与预览；未来可选助手仅在用户选择整篇笔记时看到该笔记文本（含必要元数据），不得获得整库索引或头像；模型输出/速记解析不得写入未确认字段。日志、设置、其他应用与网络不得访问。
- **允许的数据去向**：加密库对象；内存受限解析与受控视图；认证加密导出；明确选择时的最小笔记文本到本地隔离模型（未来可选）。禁止明文索引/缓存、日志、设置、网络、第三方解析器、HTML/可执行链接/任意 YAML 对象构造；复杂未知结构只读或整项拒绝。
- **持久化要求**：仅认证加密持久化；保留未知字段与字节换行语义，未知/畸形结构不得静默改写；不得将元数据抽取为明文数据库索引或搜索历史；Android 无备份/明文临时文件；速记仅用户确认后提交至认证索引。
- **生命周期**：解析为只读/可编辑文档 → 自校验回写 → 加密原子提交 → 回收/永久删除；解析失败只读隔离并报告，不丢弃原件；锁定/切库/退出清除文档缓存与撤销回调。
- **销毁或释放要求**：清文档对象、已解析字段、视图副本与缓存引用；失败解析原件仍为加密数据；不保证内存即时清零；损坏/不可解析项需明确失败原因而不泄露内容。
- **当前已知限制**：Linux `check.run` 首行 `path.read_bytes()` 未走 `read_file` 大小/不跟随保护，且只覆盖顶层明文 `people/*.md`、不检查加密库；`batch.recover` 无内部确认门槛；Markdown 解析器仍可能受畸形文本/超长结构/资源耗尽影响；Android 深度/别名/字节/时间限制与未知字段往返尚无实现和基准测试；标准库明文与恢复日志存在已知泄露。
- **关联 Linux 依据**：`src/forest/vault/frontmatter.py`（`Document`、`_verify`、`DecodeError`、`problem="unclosed"`）、`src/forest/vault/check.py`（`check.run`；仅捕获 `DecodeError`、首行 `path.read_bytes()` 在 try 外）、`src/forest/vault/library.py`（`scan`、`person_paths`）、`src/forest/vault/batch.py`、`src/forest/capture.py`（`parse`/`Change`/`Rejected`/`OPS`）、`docs/SECURITY-MODEL.md`；测试 `test_edit_changes_only_edited_lines`、`test_verbatim_field_survives_other_edits`、`test_bad_files_are_reported_not_fatal`、`test_unparseable_note_is_isolated`（`TEST_PRESENT`；后两项验证 `Library.scan` 而非 `check.run`）。

### AS-008 头像与附件

- **敏感程度**：高
- **产生位置**：Android 首版合法已有头像、附件及未改动字节来自加密库对象，导入/导出/显示不得变换其内容；Linux 基线中 `src/forest/gui/avatars.py` 会将新选头像重绘为 256×256 JPEG 后经 `AvatarStore` 写入，源照片不复制进库；库内读取经 `src/forest/vault/avatar.py`、`library.py`、`files.py` 校验。用户新选头像、裁剪、重绘、去元数据及编码属 P5 X06 未来能力，不进入首版构建。
- **允许访问的主体**：认证用户与加密库对象边界；首版已有图片仅在安全解码经过独立验收时可在受控显示组件中解码，未经独立验收时只允许显示姓名首字，不得使用未经批准的系统或第三方解码路径；P5 X06 未来单独组件另行审查。**本地模型不得看到头像或附件**；助手/速记上下文排除图片；日志、设置、其他应用、系统联系人、云服务、文件提供方不得得到库内头像/附件。
- **允许的数据去向**：首版既有头像/附件仅作为认证加密对象与认证加密导出原字节流转，导入/导出/显示不得自动重绘、重编码、删除元数据或改变已有内容；不得进入明文缩略图缓存、模型提示、日志、设置、外部存储或网络，不得上传/同步/系统联系人头像。P5 X06 未来新头像重绘去元数据输出仅在独立评审通过后才能进入对应能力，不提前进入首版。
- **持久化要求**：首版库内既有头像/附件只允许认证加密对象与认证索引映射，原始字节与元数据无损保留，不得因导入、导出或显示自动变换；禁止保留原图副本到明文缓存/缩略图/模型输入/自动草稿；Android 加密库位于凭据加密私有 `noBackupFilesDir`。Linux 256×256 JPEG/去元数据与未来 Android X06 目标属于 P5 新头像能力，不是首版既有文件变换规则。
- **生命周期**：首版：合法已有头像/附件随库导入/导出保持原字节 → 会话内按需认证读取 → 安全解码独立验收通过才显示，否则仅姓名首字；不得自动重绘/重编码/删元数据；替换/移除或随人物回收/删除、锁定/切库清缓存时不影响未改内容完整性。P5 X06 未来：新头像选择→格式/尺寸验证→裁剪/重绘→去元数据编码→独立验收，当前未实现且不进入首版。
- **销毁或释放要求**：锁定/切库清旧头像/附件缓存、丢弃对象/图像引用，禁止明文缩略图缓存/原图副本；取消/失败不保留临时副本；删除对象不保证介质级擦除；**不得承诺内存或 GUI/Qt 图像缓存即时清零**；Android 须清视图、Bitmap 缓存、缩略图与最近任务画面，具体行为未验证。若首版既有头像/附件发生静默损坏、丢失、转换或明文泄露必须阻断发布。
- **当前已知限制**：Linux 源文件 `read_source()` 允许用户选中的符号链接（目标须普通文件），库内读取严格 `O_NOFOLLOW`；Linux 重绘/去元数据依赖 Qt 编码器，未验证所有平台后端，且 Linux 重绘行为不是 Android 首版规则。Android 首版既有头像/附件无损保留、解码独立验收前仅姓名首字、禁止未批准解码路径/明文缩略图缓存/模型输入均尚无实现或测试；P5 X06 未实现且不得提前进入首版，不因 X06 未启用阻断首版无损保留；附件安全解码、内容提供方 URI/缩略图/原件保留均未验证。
- **关联 Linux 依据**：`src/forest/gui/avatars.py`（`sniff`、`decode`、`read_source`、`load_source`、`render`、`encode`、`SOURCE_MAX_BYTES=40MiB`、`SOURCE_MAX_PIXELS=40_000_000`、`SOURCE_MAX_SIDE=20_000`、`WORK_SIDE=2048`、`QUALITY=88`）、`src/forest/vault/avatar.py`（`MAX_AVATAR_BYTES=512*1024`、`JPEG_MAGIC`、`check_data`）、`src/forest/vault/library.py`（`set_avatar`、`read_avatar`、`remove_avatar`）、`src/forest/vault/files.py`（`read_file`、`O_NOFOLLOW`）、`src/forest/vault/encrypted.py`、`docs/SECURITY-MODEL.md`；测试 `test_photo_becomes_a_clean_small_jpeg`、`test_huge_declared_size_is_refused_before_decoding`、`test_store_falls_back_for_bad_pictures`、`test_cancel_and_bad_pictures_change_nothing`、`test_set_and_remove_from_the_person_page`、`test_links_are_never_followed`（仅库内链接，全部仅 Linux `TEST_PRESENT`，不证明 Android 首版无损保留或解码验收）。

### AS-009 搜索索引及历史

- **敏感程度**：高
- **产生位置**：认证会话中对人物、笔记、关系的临时检索与查询/结果状态；Android 计划 M03 要求“内存检索与同名消歧，锁后结果及查询无残留引用”。本轮未在已读 Linux 源码中定位独立持久化搜索索引实现；不假设存在磁盘全文索引。
- **允许访问的主体**：当前认证会话的领域逻辑与搜索界面；仅向用户展示匹配结果与必要的同名消歧信息；不得提供给模型、其他应用、系统搜索、云同步、日志或通知。
- **允许的数据去向**：仅进程内临时内存与受控结果视图；查询词与结果不得持久化到磁盘/数据库/索引文件、最近搜索、设置、备份、剪贴板或外发；锁定后不得保留可读取或可关联的查询/结果引用。
- **持久化要求**：**禁止持久化搜索查询历史与明文索引**；不得建立外部/应用内持久明文全文库；如需加速，未来只能设计经安全审查的加密内存结构，且锁定即丢弃；不得写入 saved state、最近任务快照或崩溃报告。
- **生命周期**：解锁后按需构建/使用内存搜索状态 → 用户查询/切换/结果展示 → 编辑或关闭结果 → 锁定/切库/退后台/退出立即作废在途搜索任务与结果，重新解锁后不恢复上次查询。
- **销毁或释放要求**：清空查询文本、结果列表、消歧候选、排序/缓存引用与回调；锁定后旧搜索回调不得更新视图或提交；不保证运行时内存即时擦除，需避免日志与系统快照持久化。
- **当前已知限制**：Linux 搜索实现细节与锁后引用清空测试未在本轮源码提取中核实（`UNCONFIRMED`）；Python 字符串不保证即时归零；同名人物消歧若展示头像/其他字段可能扩大屏幕暴露；Android 无实现，需验证锁后 TalkBack/界面语义树无旧结果、无 saved state、无系统搜索/自动填充泄漏、无模型上下文偷带搜索结果。
- **关联 Linux 依据**：`src/forest/vault/library.py`（人物路径/读取边界，搜索实现未直接定位）、`src/forest/gui/storage.py`（`IdleLock.lock` 停扫描计时/锁库）、`src/forest/gui/main_window.py`（切库清预览/重置助手）、`docs/SECURITY-MODEL.md`、`docs/android/Forest-Android-Plan-v0.1.md`（M03）；测试证据未定位（`UNCONFIRMED`）。

### AS-010 加密库索引

- **敏感程度**：高
- **产生位置**：Linux `src/forest/vault/encrypted.py` 的 `PrivateLibrary.create`/`_load_index`/`_commit` 在内存解密或构造逻辑路径→对象 ID 映射、回收站映射与保留期；持久化形式为认证加密的 `vault.meta`。`vault.meta` 本身包含包裹头、认证索引密文等。Android 未来须对齐 ForestPrivate01 的密钥包裹、索引与对象 AAD 字节语义，不得自行另定不兼容格式；Android 实现尚未开始。
- **允许访问的主体**：仅加密库适配层/领域逻辑的路径映射边界；界面只接收逻辑视图与受控字段，不接收真实文件路径/裸密钥/可枚举对象路径；模型、日志、设置、其他应用不得访问索引或对象映射。
- **允许的数据去向**：认证加密后仅写私有存储的 `vault.meta` 类元数据；内存中仅在解锁会话内存在；不得写成明文 JSON/SQLite/数据库索引、不得进入备份明文、日志、剪贴板、模型上下文、外部存储或网络。
- **持久化要求**：只允许认证加密索引，绑定完整头与上下文，限制最大 32 MiB；索引结构/路径/对象 ID/保留期严格校验；Android 仅存凭据加密区私有 `noBackupFilesDir`，关闭备份/迁移/跨平台传输；禁止遗留明文索引或临时文件。
- **生命周期**：解锁认证 → 载入内存索引与对象映射 → 修改时基于预期快照原子提交 → 新对象先落盘认证密文后原子替换索引 → 锁定/切库/退出丢弃密钥与索引引用；失败提交保留旧完整版本，可能留下未被索引引用的密文对象（需后续验证清理）。
- **销毁或释放要求**：锁定 `lock()` 清空 `_key/_files`，取消依赖索引的任务并拒绝旧会话；不保证内存即时清零，旧 `vault.meta` 整库备份可回滚；未引用密文需经后续认证/清理机制处理，删除不保证介质级擦除；Android 须清 ViewModel/缓存状态并验证进程被杀后不自动解锁。
- **当前已知限制**：磁盘可见 `vault.meta` 大小/修改时间、`.enc` 数量/大小/时间及最近库路径；对象大小约等于明文加认证开销；完整旧目录备份可整体回滚，改密不使旧备份失效；Linux 无自动 GC/修复，失败/删除异常可留孤立对象；`lock` 保留密文 `_header/_snapshot`，`resume` 依赖内存快照；索引上限 32 MiB 为 Linux 常量；Android 抗回滚、元数据侧信道与备份排除均未实现/验证。
- **关联 Linux 依据**：`src/forest/vault/encrypted.py`（`META=Path("vault.meta")`、`INDEX_LIMIT=32MiB`、`HEADER`、`_wrap`/`_unwrap`、`_seal`/`_open`、`_load_index`、`_validate`、`_commit`、`_put`、`_read`、`lock`、`change_password`）、`src/forest/vault/files.py`、`docs/SECURITY-MODEL.md`；测试 `test_private_round_trip`、`test_concurrent_writers_and_authentication`、`test_commit_failure_never_loses_last_version`、`test_encrypted_failed_index`、`test_locked_and_stale_export_refused`（`TEST_PRESENT`）。

### AS-011 加密导出包

- **敏感程度**：高
- **产生位置**：Linux `src/forest/vaultcrypt.py` 的 `encrypt`、`export_library`/`export_private` 生成 RMVAULT1 v1 包；包含加密正文与仅版本/KDF 参数/盐/nonce 等头信息，不包含人名/文件名；导出使用独立口令。Android 未来仅允许加密导出流程在内存/受控暂存中构造并交付单个密文文件。
- **允许访问的主体**：发起并确认导出的用户；导出加密边界；用户通过系统选择器明确选定的单个目标位置。目标文件提供方/云服务可能读取或同步该密文包（需在 UI 明示）；模型、日志、设置、其他应用不得自动访问；源库不得删除。
- **允许的数据去向**：仅认证加密的 RMVAULT1 v1 密文（Android 首版交换协议固定 RMVAULT1 v1，不得自行选择其他替代格式；仅接受 D-001 正式默认 Argon2id 参数）写入用户明确选择的单个目标；不得写入明文、隐藏项、回收站、`ai/`、`tools/`；不得自动分享/上传/同步或隐式外发；Android 文件选择器进入前锁定，返回后重新认证并绑定原库版本，只交付经验证密文；目标提供方可能云同步必须告知。
- **持久化要求**：导出密文由用户目标持久化，应用私有区不得遗留明文导出/明文暂存；导出过程临时文件若使用须私有权限、可识别、失败/中断标记并提示清理；不得自动留在应用文档目录或云备份；源库永不删除；首版不接受明文导出。
- **生命周期**：用户选择导出 → 锁定并重新认证/确认口令（独立口令）→ 构造并写入单个密文 → 读回解密、核对成员与内容摘要后才显示完整成功 → 返回应用时重新认证/验证原库版本；取消/失败/权限撤销/短写/重复回调不视为成功，未完成外部密文需标记失败并提示清理；恢复后定位原库与版本。
- **销毁或释放要求**：取消导出任务、撤销在途回调、关闭文件描述符并清除内存缓冲/口令引用；不保证内存即时清零；已写出的外部密文/部分文件由系统与用户控制，应用无法安全擦除外部介质或提供方副本；源库不删除。
- **当前已知限制**：Linux `_finish_export` 读回只做 `decrypt` + `_check_members` 结构校验，未比对源快照/内容摘要/路径/长度/时间/格式；`export_library(verify=False)` 可跳过读回且 verify 失败可能不删目标；`_write_new` 有 `lexists`→`os.replace` 检查竞态；`vaultcrypt.pack` 的 `reader is not None` 路径将 tar 成员 `info.mtime` 置 0，标准库导出保留 `int(st_mtime)`，`gzip.compress(..., mtime=0)` 的 gzip 容器头时间另计（二者均不同于资料业务日期）；`import_library` 仅在 `m.mtime` 非零时恢复时间；导入 Linux 会生成明文库/`.forest-import-*` 暂存，Android 不得照搬；`export_plain` 仅逐文件原子、整体非原子发布；旧备份与旧导出不受改密撤销；头部虽不含姓名但暴露 KDF 参数、盐/nonce 与大致密文大小/导出时间；Android 首版交换固定 RMVAULT1 v1 与正式默认 KDF，文件提供方、云同步、URI 权限撤销/短写/目标替换均未实现未验证；Android 首版无外部存储工作库/持久目录授权；三端时间语义尚未冻结。
- **关联 Linux 依据**：`src/forest/vaultcrypt.py`（`MAGIC=b"RMVAULT1"`、`VERSION=1`、`MAX_HEADER=4096`、`MAX_FILE=512MiB`、`MAX_UNPACKED=1GiB`、`MAX_MEMBERS=100000`、`encrypt`、`decrypt`、`_finish_export`、`export_library`、`export_private`、`_allowed`、`_check_members`、`import_library`）、`src/forest/vault/encrypted.py`（`active_files`、`export_plain`）、`src/forest/vault/batch.py`、`docs/SECURITY-MODEL.md`；测试 `test_header_holds_no_names_and_every_export_differs`、`test_any_single_byte_change_is_rejected`、`test_export_does_not_overwrite_unless_asked`、`test_export_file_is_private`、`test_round_trip_restores_template_and_people`、`test_hidden_files_and_symlinks_are_skipped_and_reported`（`TEST_PRESENT`）。

### AS-012 AI 请求上下文

- **敏感程度**：高
- **产生位置**：Linux 已实现的助手与速记请求构造：`src/forest/gui/assistant_page.py` 根据模式/用户选择生成上下文、`src/forest/llm/prompts.py` 系统提示/包裹笔记/语言名、`src/forest/llm/capture.py` 初筛身份目录与匹配后正文、`src/forest/llm/client.py` 经私有 Unix socket 发送到 `llama-server`。Android 首版不包含 AI/语音/在线下载（P5 可选能力另审）；未来若启用须从头实现并验证，当前无 Android 实现。
- **允许访问的主体**：发起请求的认证用户、所选上下文组成的请求构造边界、隔离后的本地模型进程（仅接收最小必要输入）；模型进程不得获得网络、资料库、任意文件、主目录、头像或未选择笔记。日志/分析/设置/其他应用/外部程序/网络不得获得请求上下文。
- **允许的数据去向**：仅进程内构造并经私有、认证、不可被其他应用访问的本地 IPC 发往无网络隔离模型；不得写磁盘、历史文件、日志、崩溃报告、云、系统剪贴板、通知或外部程序。Linux 助手：ASK 按问题检索可逐篇关闭，DRAFT/TOPICS 按选人/标签且不用问题正文，CHAT 显式引用并保留最近两层内存历史且允许模型自身知识；速记发送用户原文与临时编号身份目录（`p{i}`，每批 128 人），初筛不传人物笔记全文，仅明确匹配/手动选择后传所选正文，排除头像。Android 首版不包含 AI/语音/模型运行时，未来 P5 须按模式定义显式选择/逐篇移除/空上下文行为并锁定清空；不得宣称所有 Linux 模型输入均为逐条显式选择。
- **持久化要求**：请求上下文、提示、笔记摘录、临时编号目录与聊天历史禁止持久化；不得写明文/加密自动草稿、查询历史、日志或崩溃转储；不得跨库/跨会话复用；模型进程输出仅内存保留有限行且退出清理。Android 仅内存，锁后销毁。
- **生命周期**：用户显式发起 → 选择/预览上下文 → 构造请求 → 隔离模型处理 → 返回/停止/取消/锁定/切库/关闭；锁定/换库先遮盖并撤销会话，再取消请求、清上下文/视图/历史引用、等待模型停止；旧回调凭会话/任务对象身份拒收。
- **销毁或释放要求**：清 UI 选择列表、提示文本、聊天历史、速记临时目录/草稿/错误状态、客户端缓冲区并撤销会话；停止模型进程并清密钥/socket（Linux `LlamaServer.stop`）；不保证 Python/Qt/模型进程内存即时清除，须依赖进程终止与防转储。**不得承诺模型内存已擦除或已证明无残留。**
- **当前已知限制**：L02 Gemma/语音未合并；Android 首版无 AI/在线下载；Linux 模型与桌面同 UID，无法防同账户恶意程序，Yama 不改系统策略；Landlock 不可用时仅保留主沙箱；自定义模型首次信任先入为主；助手锁定在途请求专门测试在已读证据中未单独定位；Linux 标准库→加密库切换仅 `assistant.reset()` 未必停 `llama-server`；CHAT 历史与“自由知识回答”同部分文档声明有差异；日志示例 `assistant_request task=ask notes=2` 与 Android 计划“禁止计数关联标识”口径需对齐；模型下载/自动更新策略与 Android 未来方案未确认；图像/头像不进入提示。
- **关联 Linux 依据**：`src/forest/llm/sandbox.py`（`bwrap_argv`、`MODEL_IN`、`KEY_IN`）、`src/forest/llm/syscalls.py`（`_DENY`/policy）、`src/forest/llm/landlock.py`（`install`/`restrict`）、`src/forest/llm/flatpak_sandbox.py`（`spawn_argv`）、`src/forest/llm/subsandbox_guard.py`（`run_checks` 等）、`src/forest/llm/argv.py`（`ALLOWED`/`FORBIDDEN`）、`src/forest/llm/presets.py`（`PRESETS`）、`src/forest/llm/models.py`（`open_model`）、`src/forest/gui/llm_control.py`（`ModelController.start`）、`src/forest/llm/server.py`（`prepare_socket_dir`、`LlamaServer.stop`、`secrets.token_urlsafe(32)`）、`src/forest/llm/client.py`（`UnixHTTPConnection`）、`src/forest/llm/download.py`（`host_allowed`、`ProxyHandler({})`）、`src/forest/llm/capture.py`、`src/forest/gui/assistant_page.py`、`src/forest/llm/prompts.py`、`docs/SECURITY-MODEL.md`；测试 `test_bwrap_argv_contents`、`test_sandbox_blocks_network_and_notes`、`test_tampered_model_is_refused`、`test_new_key_each_start`、`test_assistant_lists_notes_and_respects_switches`、`test_assistant_draft_uses_only_picked_people_and_copy`、`test_notes_are_wrapped_and_cannot_close_their_wrapper`、`test_batched_discovery`、`test_capture_local_pipeline`、`test_assistant_forgets_on_library_switch`（`TEST_PRESENT`）。

### AS-013 AI 输出

- **敏感程度**：高
- **产生位置**：本地隔离模型 `llama-server` 生成、经私有 IPC 返回的助手回答；速记解析器返回的结构化建议；均为不可信输入。Android 首版不包含 AI/语音，未来若启用须重新实现并承受同等安全门。
- **允许访问的主体**：认证用户通过受限视图查看；未来速记逐条审核界面可把解析结果作为待确认建议；模型输出**不得**直接获得资料库写入、外部发送、执行脚本或系统调用权限；日志、其他应用、后台任务、网络不得读取或传播输出。
- **允许的数据去向**：仅在受控视图显示为不可信内容（受限纯文本/Markdown、禁 HTML/远程资源、无自动外链）；帮助编辑或速记建议必须经用户确认/原文校验后交给领域逻辑，再原子提交到加密库；Linux“准备邮件”仅在用户确认后把最小字段交给外部邮件程序且不自动发送，Android 首版无邮件/分享/外链；不得自动写库、自动复制到剪贴板、自动外发、进入日志/分析/设置或模型下一轮上下文之外的地方。
- **持久化要求**：原始模型输出、回答历史、速记解析产物与错误详情不得自动持久化或写日志；只有用户显式复核并确认的结构化变更可写入认证加密库；助手“记入往来”须再次显式确认保存；不得写明文草稿/缓存/备份；模型输出不获得文件写入权限。
- **生命周期**：模型生成 → 流式/完整显示或待审核建议 → 用户停止/取消/接受显式确认/丢弃/锁定/切库；在途流可停止并关闭连接；锁定/切库/关闭取消请求并拒收迟到结果；上下文中的回答历史仅在内存短暂保留且换库清除。
- **销毁或释放要求**：清回答视图节点、复制缓冲、速记建议列表与审核状态、错误对象；停止模型进程并清密钥/socket；锁定后旧回答/建议不得重新显示或提交；剪贴板管理器、Qt 文本缓存与模型进程内存不保证即时清除，**不得承诺彻底擦除**。
- **当前已知限制**：模型输出可能错误、幻觉或被提示注入影响；原文校验/字段校验只能降低错配，不能替代用户核对；Linux 回答通过安全 Markdown 视图呈现而非文档所说纯文本；外部链接确认后交给系统默认程序、邮件交给桌面门户/外部程序；剪贴板 hint 仅是 KDE 约定，管理器可能保留；Qt Markdown 解析器与图像解码器有自身攻击面；速记 `capture.parse` 限制操作/字段/日期/不确定标记但仍需逐条确认；Android 视图/XSS、自动化无障碍、saved state 与外部交接边界未实现未验证。
- **关联 Linux 依据**：`src/forest/gui/answer_view.py`（`SafeBrowser`、`MarkdownNoHTML`、`KLIPPER_HINT`、`createMimeDataFromSelection`）、`src/forest/gui/preview.py`（`SafeBrowser`）、`src/forest/gui/assistant.py`、`src/forest/gui/assistant_page.py`（不自动写回、二次确认、`_copy_secret`）、`src/forest/capture.py`（`parse`/`Change`/`Rejected`/`OPS`）、`src/forest/llm/capture.py`、`src/forest/gui/capture_page.py`（`Item.safe`、`confirm`、`invalidate`）、`src/forest/vault/batch.py`（`batch.save`）、`src/forest/mail.py`（`clean_address`、`mailto_url`）、`src/forest/gui/mailer.py`（`compose`）、`docs/SECURITY-MODEL.md`；测试 `test_html_is_text_and_nothing_is_loaded`、`test_links_ask_first_and_only_web_or_mail`、`test_assistant_not_in_notes_and_log`、`test_reject`、`test_common_slips_are_repaired_from_the_users_own_sentence`、`test_uncertain_attribution_and_deletion`、`test_clean_address`、`test_portal_gets_plain_text_and_nothing_else`（`TEST_PRESENT`）。

### AS-014 语音原始数据（未来功能，L02 尚未合并）

- **范围状态**：**未来功能，当前不存在已合并实现**。工人 4 在已读 `src/forest/llm/` 与相关源码/测试中未发现麦克风、音频或语音实现；L02 仍阻塞。以下仅确立未来必须满足的资产约束，不表示 Linux 或 Android 已实现语音。
- **敏感程度**：极高
- **产生位置**：未来用户明确按下听写后由麦克风采集的原始音频；具体采集端/推理端边界、是否经 IPC 传递及格式待 L02 合并后核对。当前无已确认的实现位置。
- **允许访问的主体**：用户本人；仅限为完成本次显式听写而建立的最小采集/转写边界，不得给助手、网络、其他应用、IME、系统云听写、后台任务、日志或常驻服务。若需向推理端传递，必须先证明隔离与最小数据流（L02 合并后再审），当前未知。
- **允许的数据去向**：目标仅为进程内临时内存中的显式听写流程；禁止落盘、临时音频文件、缓存、历史记录、系统录音/云听写、网络、其他应用、备份、通知、模型提示之外的任何去向。Android 未来需验证音频 HAL/系统服务/蓝牙耳机/来电中断不产生可读外部副本；无法证明时禁语音。
- **持久化要求**：**禁止持久化原始音频**；不得写临时文件、系统录音目录、媒体库、数据库、日志、崩溃转储或备份；不得后台录音；取消/崩溃/锁定/切库/超时不得留下可恢复音频。
- **生命周期**：仅在用户显式操作并授予按需麦克风权限期间采集 → 持续可见的录音指示 → 完成/松开/停止/取消/来电/权限撤销/崩溃/锁定/切库/超时立即结束 → 转写完成后立即释放；不得后台持续或自动重启采集。未来 Android X05 计划要求采集端与推理端隔离，但尚无实现证据。
- **销毁或释放要求**：停止录音、释放麦克风与音频缓冲、取消转写任务、撤销会话与回调并清引用；不得把音频残留于缓存/临时文件/历史。系统音频路由/驱动缓冲/崩溃转储可能留存，**不保证即时内存清零**，需作为未解决风险明确披露；无法证明清理路径时禁用语音。
- **当前已知限制**：L02 Gemma 与语音速记尚未合并；具体模型、校验来源、音频流向、临时文件、转写清理策略、是否纯内存、取消/来电/撤权/崩溃/锁定/切库/超时处理均未知（`UNCONFIRMED`）；文档描述“转写后清理”的截图不算实现证据；系统云听写/后台录音风险必须显式禁用；Android 麦克风权限、前台服务指示、蓝牙/有线耳机、通话/录屏/辅助服务均未验证。
- **关联 Linux 依据**：`docs/android/Forest-Android-Plan-v0.1.md`（L02、X05、后续可选功能否决项）、`docs/android/Forest-Android-Tasks-v0.1.csv`（L02/X05 外部条件为语音合并）、`docs/SECURITY-MODEL.md`（速记信任边界）；**未定位语音源码或语音测试**（`UNCONFIRMED`）。工人 4 已读 `src/forest/capture.py`、`src/forest/gui/capture_page.py` 等仅见文本速记，不构成语音实现证据。

### AS-015 语音转写文本（未来功能，L02 尚未合并）

- **范围状态**：**未来功能，当前不存在已合并实现**；L02 语音合并前不得假设任何转写文本管道、临时文件或清理路径已存在。
- **敏感程度**：极高
- **产生位置**：未来由语音转写模型对 AS-014 生成的文本及用户修正后的文本；具体模型与输出路径待 L02 核对。当前无已确认源码位置。
- **允许访问的主体**：用户本人；仅在用户可编辑文本框中查看和修正，并逐条复核后才可提交领域逻辑；模型输出按不可信输入处理，不得自动获得写库/外发权限；日志、其他应用、网络、后台任务、系统听写历史、助手上下文不得访问。
- **允许的数据去向**：仅在内存受控文本框显示 → 用户修改 → 原文/字段校验与逐条确认 → 仅确认项进入加密库认证提交；不得自动落盘原始转写、历史、草稿、剪贴板、日志、云、网络、通知或系统输入法学习；不保存音频与转写对应历史。
- **持久化要求**：禁止持久化原始转写文本/听写历史；未确认文本在锁定/取消/退出时丢弃，不得偷偷写明文草稿；只有用户显式确认并校验的笔记变更进入认证加密库；不得写敏感 saved state 或备份。
- **生命周期**：转写结果产生 → 可编辑文本显示 → 用户修正/逐条复核 → 确认提交或放弃 → 锁定/换库/退出/取消/超时立即丢弃并撤销迟到回调；旧任务结果不得写入新库或新会话；与助手对话隔离，不自动进入历史。
- **销毁或释放要求**：清文本框、转写缓冲、修正/建议列表与回调引用；取消模型请求并停止相关敏感进程；丢弃未确认草稿；不保证运行时内存即时彻底擦除，Android 须验证输入法、无障碍树、saved state、最近任务与进程重建不残留旧文本；无法验证时禁用语音。
- **当前已知限制**：未来功能且 L02 未合并；错误转写/错配/敏感内容误注入、清理不完整、模型日志/崩溃残留、系统剪贴板/输入法/辅助服务风险均未验证；X05 要求的“显式录音、仅内存转写、可改文本再复核、取消或锁定即停”目前只是规划约束；不得把文本转写路径与现有文本速记混同为已实现语音能力；Android 尚未开始实现。
- **关联 Linux 依据**：`docs/android/Forest-Android-Plan-v0.1.md`（L02、X05、安全合同“锁与并发”）、`docs/android/Forest-Android-Tasks-v0.1.csv`（L02/X05）、`docs/SECURITY-MODEL.md`（速记信任边界）；现有文本速记证据见 AS-012/AS-013 的 `capture.py`/`capture_page.py`，**不包含语音转写实现**（`UNCONFIRMED`）。

### AS-016 日志及诊断信息

- **敏感程度**：中（最小化后可降低单条价值；若白名单/脱敏失效可升级为高，任何情况下不得公开或上传）
- **产生位置**：Linux `src/forest/safelog.py` 的 `event()` 写本地事件日志；`src/forest/harden.py` 的 `private_diagnostics()` 处理未捕获/线程/Qt 异常消息；崩溃/系统日志、终端 stdout/stderr、设置路径与状态栏提示；Android 未来系统 logcat/崩溃报告/ANR、系统/厂商诊断、应用错误码与 UI 提示。发布签名/构建溯源信息属 AS-017。
- **允许访问的主体**：本机用户/维护者仅在最小、脱敏、固定事件码范围内查看；内部记录器只接收白名单事件名和受限短值；其他应用、模型、网络、广告/统计、远程崩溃服务均不得读取或接收；Android 系统日志/崩溃收集器也只是受控诊断边界，必须验证无敏感内容。
- **允许的数据去向**：本地私有日志文件（Linux 0600、目录 0700、最大 256 KiB 轮转）；Android 仅固定事件码、无诊断上传；崩溃/系统报告不得含笔记、人名、路径、口令、密钥、完整异常原文、请求体、可关联计数或唯一标记；不得同步云、备份、分享、模型输入或外部服务。
- **持久化要求**：日志可本地有限保留并自动轮转（Linux 256 KiB 至 `.log.1`），但字段严格限制；禁止保存敏感业务内容、查询历史、模型请求/回答、口令、密钥、路径/人名、可关联计数；Android 诊断信息不得进入备份/设备迁移/云；设置中若保存库路径/模型文件名属于需评估的元数据残留，不属于安全日志内容。
- **生命周期**：应用运行/异常/崩溃时生成最小事件/固定错误提示 → 本地有限轮转或系统诊断；用户清空/卸载/版本更新按系统规则处置；锁定/切库/退出不得新增含敏感信息的日志；事件日志不需要跨会话关联。
- **销毁或释放要求**：日志仅按容量轮转覆盖，不保证介质级擦除；不得保留含敏感信息的额外副本；异常对象、崩溃堆栈/内存转储、诊断上传缓存、复制日志到剪贴板（Linux 测试存在复制日志 UI）需显式脱敏/提示风险；Android 删除日志/卸载后系统备份残余需验证，不承诺彻底擦除。
- **当前已知限制**：Linux `safelog.event` 的 `os.open` 未设置不跟随符号链接，会跟随已有路径且不重设已有文件权限；父目录权限受 umask 影响；`private_diagnostics` 仅覆盖 Python/Qt 已挂钩入口，原生扩展/libc/C 库/Qt 直接输出、systemd-coredump 未验证；日志短值若调用方编码关联信息，字符白名单无法识别“计数关联标识”；`settings.py` 实际保存库路径/最近库/模型文件名/`server_path`，与“没有人名、文件名或正文”的文档表述存在细节差异；模型事件示例 `assistant_request task=ask notes=2` 需按 Android“禁止计数关联标识”重新审视；Android 系统 logcat/tombstone/ANR/厂商遥测与 `FLAG_SECURE` 外的截图/崩溃报告均未实现未验证。
- **关联 Linux 依据**：`src/forest/safelog.py`（`event`、`EVENTS`、`_SAFE_VALUE`、`MAX_BYTES=256*1024`、`os.open(..., 0o600)`）、`src/forest/harden.py`（`private_diagnostics`、`qInstallMessageHandler`、`disable_core_dumps`）、`src/forest/settings.py`（`Settings`、`load`、`save`、路径字段）、`src/forest/gui/storage.py`（`idle_lock` 提示）、`src/forest/gui/answer_view.py`（复制提示）、`docs/SECURITY-MODEL.md`；测试 `test_safelog`、`test_desktop_diagnostics_do_not_log_inputs`、`test_settings_store_only_paths`、`test_assistant_not_in_notes_and_log`、`test_crash_shows_reason_and_copies_log`（`TEST_PRESENT`，且 `test_crash_shows_reason_and_copies_log` 的具体脱敏断言未在本轮逐行核实）。

### AS-017 签名密钥及构建产物

- **范围状态**：**发布/构建阶段资产；Android 工程与构建尚未开始。** 本轮未读取构建供应链实现（仓库没有已建立的 Android 构建逻辑），以下主要依据 Android 计划与验收约束，不表示已有密钥保管或可重复构建能力。
- **敏感程度**：极高（签名私钥泄露可伪造更新/注入恶意包）；构建产物/授权来源材料为高，合并列为极高资产。
- **产生位置**：维护者离线生成/保管的发布签名私钥与受控恢复副本；CI 的构建输入/工具链/依赖/产物；SBOM、许可、来源证明、包名/版本号/证书指纹/最终 APK 摘要；未来 Android 发布流水线 R01/R02。当前无已实现或已审计的 Android 签名材料。
- **允许访问的主体**：仅获授权的维护者及受控离线签名环境可接触私钥；CI 不得持有发布密钥；最终签名 APK 可交付用户并通过公开证书指纹验证；依赖/构建脚本/第三方 SDK 不得获得签名密钥或未授权机密；审计/发布角色有限访问 SBOM 与来源材料。
- **允许的数据去向**：签名私钥仅离线、受控、加密/受保护的持久载体与明确授权的签名流程，不进入 CI、日志、仓库、应用 APK 资源、模型上下文、笔记库或云服务；签名产物仅经批准渠道分发（首版私下签名测试包，不自动公开发布）；构建证明/SBOM 与源码/依赖来源可受控发布，但不得含凭据、真实资料或调试密钥；用户真实数据不得交给调试包。
- **持久化要求**：签名密钥须离线持久化并受控备份恢复，版本/证书指纹/来源可追溯；构建产物与最终摘要绑定证据；依赖锁、工具链固定、SBOM/许可/来源清单可审计；禁止把签名私钥提交仓库、CI 变量、日志或构建产物；发布前应有独立洁净构建与不可变证据，但当前尚未实现。
- **生命周期**：密钥生成/保管/受控恢复与必要时轮换吊销 → 依赖与工具链固定 → 洁净构建/测试/比较未签内容 → 离线签名 → 验包/权限/证书/升级/往返 → 受控分发 → 发现问题立即停止新增分发、私下通知维护者、保留脱敏证据、禁止降级/旧库覆盖、以同签名更高版本修复并隔离恢复；签名身份不符或来源未核验即停。
- **销毁或释放要求**：泄露或异常时撤销/轮换受影响签名身份并停止分发，安全销毁不再使用的密钥材料副本（不宣称介质级完全擦除），保留必要验证证据与来源摘要；CI 临时凭据用毕撤销；调试包不得用于真实资料且需明确渠道隔离；已安装副本无法召回，需通知与修复指引。
- **当前已知限制**：Android 工程、Gradle、A04 构建逻辑、依赖锁、CI 隔离、R01 离线签名流程、R02 候选/升级演练、R03 分发均未开始；无已实现密钥保管/HSM/离线流程、SBOM 生成、可重复构建、双洁净构建比较、包名/证书/权限/原生 ABI 审计证据；供应链依赖、原生密码库/模型运行时（未来可选）来源与补丁策略未定；本轮不执行构建/签名/提交/推送；任何“离线密钥不入 CI”目前只是计划要求。
- **关联 Linux 依据**：`docs/android/Forest-Android-Plan-v0.1.md`（第 01、02、03、04、07、08 节，A04/K01/K02/S04/I01–I05、R01–R03、签名与撤回、X06 等）、`docs/android/Forest-Android-Tasks-v0.1.csv`（A04、K、R 任务及失败关闭/隔离要求）、`AGENTS.md`（安全优先）、`docs/SECURITY-MODEL.md`（安全报告与模型/加密依赖声明，仅参考非构建证据）；**未定位已实现 Android 构建/签名源码或测试**（`UNCONFIRMED`）。

## 3. 信任边界清单

> 以下 15 项逐项区分 **Linux 既有的边界与证据/局限** 和 **Android 未来需要研究的边界与目标/未知**。责任人字段统一保留为待总指挥指派，不虚构人员。A02 完整反例测试矩阵及责任人签字仍待后续完成。

### TB-001 用户与应用

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015
- **Linux 既有边界**：建库/解锁/改密/导入/导出通过口令对话框与密码派生边界（`vault_dialogs._password_field`、`_PassphraseDialog`；`storage.password` 为普通输入框）；加密库闲置最多 10 分钟自动锁、菜单/`Ctrl+L` 主动锁，锁定隐藏窗口并停止模型（`IdleLock.lock`、`PrivateLibrary.lock`）；锁定失败/取消走确认退出，解锁成功才恢复；防核心转储/进程不可转储为 best-effort 警告；`PR_SET_DUMPABLE`/systemd-coredump 真实效果未验证，`storage.password` 输入控件敏感提示不一致。
- **Android 未来待研究**：假设遗失已锁设备为威胁，不假设生物识别解锁进入首版；未来认证态/会话必须每库独立，冷启动首帧只显示锁定界面且不得读库，手动/锁屏/离前台/换库/闲置至多 10 分钟即锁，恢复必经重新认证；未提交输入随锁丢弃且不得写明文草稿。用户与系统/输入法/辅助服务的信任假设需明确并实测；设备系统版本范围未冻结。
- **典型威胁/拒收反例**：丢失设备后前一帧画面残留、错误口令泄露认证细节、键盘遮挡解锁、重启/进程重建未认证即打开旧库、锁定确认框延迟遮盖。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-002 界面与领域逻辑

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015
- **Linux 既有边界**：Linux 的 Qt 界面与领域/密码/存储逻辑位于同一 Python 进程中，主要靠 API 封装与调用约定而非进程隔离：`PrivateLibrary` 内部持有密钥与索引，`SafeBrowser`/`AnswerView` 处理不可信显示，`assistant_page`/`capture_page` 调用模型，`mail.prepare_mail`/`mailer.compose` 只交接最小邮件字段；界面可访问部分明文对象/路径引用，Python 无内存清零。Android 计划 A03 要求契约层只定义领域类型/接口/错误码/假实现，禁止平台 I/O 与裸密钥；UI 只接收当前视图所需字段，通过动作回传；VaultPort 提供快照与带预期版本的提交，SessionPort 负责撤销和最终授权，TransferPort 只接收受限密文源/目标，CryptoPort 只返回受控句柄或认证结果；封闭错误不传播原始异常。
- **Android 未来待研究**：领域逻辑保持纯 Kotlin 规则、无平台 I/O/裸密钥，界面只能经版本化接口接收最小视图字段；所有读写在校验当前库、会话代次与版本后执行；模型/速记输出仅建议无写权限；假实现编译进测试/预览且发布包检查缺席；UI 层错误、路径、密钥、模型原始异常不得泄露。具体接口与架构尚未实现。
- **典型威胁/拒收反例**：界面持有真实路径/裸密钥、切库后旧回调显示到新库、模型输出绕过用户确认直接写库、错误原文含人名/路径、测试假实现在发布 APK 中存在。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-003 内存与持久存储

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
- **Linux 既有边界**：标准库为明文目录；加密库 `vault.meta` + 随机命名 `.enc` 对象经 AES-256-GCM 认证，提交先写对象后原子替换索引，`_commit` 核对快照与根目录 `flock`；读取拒绝路径穿越/软链接并限长；批量保存有明文 `.forest-capture.rollback`、临时 `.forest-*.tmp`（标准库），导入有 `.forest-import-*` 明文暂存；私库锁定仅清密钥/文件映射引用，Python/Qt 无即时清零；文件大小/数量/时间、最近库路径可见；整库旧备份可回滚且改密不使其失效。Android 计划要求密文仅存应用私有、凭据加密区 `noBackupFilesDir`，关闭备份并配置云/迁移/跨平台传输规则；无外部工作库、明文数据库、索引、头像缓存、自动草稿；启动/进程重建前不得读库；不宣称运行时内存即时彻底擦除或整库旧快照回滚/对象大小数量时间泄露已解决。
- **Android 未来待研究**：所有持久数据只允许认证加密存储于凭据加密区私有目录且备份排除；提交采用同目录同步+原子替换/无覆盖创建+目录同步，逐写入点故障注入只见完整旧版或新版；锁定先遮盖并撤销会话，再取消任务、清视图/内存引用、停敏感进程；Android Swap/ZRAM、系统快照、SavedState、ViewModel、Compose 状态、文件缓存、缩略图、输入法/系统剪贴板、进程被杀恢复与设备换机迁移均需专门威胁分析与真机验证；内存即时擦除不列为已解决目标。
- **典型威胁/拒收反例**：强杀后留下半写对象/索引却可见、备份或换机捕获明文库/缓存、锁定/切库后旧查询结果仍可读、崩溃内存转储包含口令/笔记、孤儿密文含旧版本敏感数据、设备重启/锁屏前未认证读库。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-004 应用与操作系统

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：应用启动尝试 `RLIMIT_CORE=0` 与 `PR_SET_DUMPABLE=0` 并检查 Yama `ptrace_scope>=1`，失败提示不阻止；Yama 不修改，模型进程与桌面同 UID，不能防同账户恶意程序；文件写入私有权限 0600/目录 0700（受 umask/已有目录影响）；模型使用 bwrap/Landlock/Flatpak 子沙箱（Landlock 不可用时仅留主沙箱）与只读模型/GPU、无网络；重启用 `os.execv` 关闭 fd>2 但保留环境/stdio。已假定系统内核可信，桌面已失陷/同账户恶意程序/系统级内存读取不在保护范围。Android 计划要求 release 不可调试、无诊断上传、核查转储/调试附加/异常/原生崩溃；锁定/屏幕/文件交接有明确平台要求；设备与系统版本仅在测试范围放行。
- **Android 未来待研究**：依赖 Android 应用沙箱、系统内核、凭据加密与文件加密、签名校验、系统更新补丁级别；需验证 release 不可调试、备份/设备迁移、崩溃收集、原生/Java 转储、调试器附加、root/已失陷系统边界和最低系统/机型范围；系统截图/投屏/最近任务与 `FLAG_SECURE`、锁屏/进程死亡/用户切换/多用户/ Knox 或厂商定制行为；系统级时钟/生命周期/输入法/辅助服务策略；Android 不继承 Linux 的 `PR_SET_DUMPABLE`/Yama 实现，须以 Android 平台控制与真机证据满足等强目标；无法证明时停用相应能力或整版停止。
- **典型威胁/拒收反例**：release 可调试或带诊断上传、系统崩溃报告包含笔记/人名/口令/唯一标记、调试包可安装处理真实资料、备份/换机恢复出明文库、锁屏前应用仍可读取库、平台标志单独当证据但录屏/投屏仍泄露、模拟器/非支持机型被用于真实资料。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-005 应用与其他应用

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
- **Linux 既有边界**：同一桌面账户下其他恶意进程可尝试 ptrace/读取内存，harden 仅最佳努力且 Yama 依赖主机策略；模型与桌面同 UID 的限制明确；剪贴板复制附加 KDE `KLIPPER_HINT secret` 仅约定，其他管理器可能保留；外链/邮件经确认后交给系统默认浏览器/邮件程序或桌面门户，目标程序成为外部信任方；`mail.clean_address` 拒绝链接参数注入，门户只传地址/主题/正文；`relaunch` 无 shell 且关闭 fd>2，但环境/stdio 保留；原生/系统日志可能被同账户程序读取的范围未完全验证。
- **Android 未来待研究**：假定其他普通应用不可信但系统/受信任输入法/用户启用辅助服务按策略可信；首版无 `INTERNET`、无分享、同步、系统联系人、通知；需禁用/审查隐式 Intent、导出组件、内容提供方、广播、深链、任务栈/最近任务快照、剪贴板预览/历史/跨应用同步、覆盖层/点击劫持、辅助功能语义树、外部应用可读文件；仅用户明确选择的单个加密文档可交接，且选择器前锁定、返回重新认证、绑定库/版本、只交付已验证密文并告知云提供方同步风险；禁止持久目录授权。Android 权限/组件/依赖/运行流量需最终 APK 实测，包括 SDK 与提供方间接外发；无自动复制、无外链、无远程字体/WebView。
- **典型威胁/拒收反例**：隐式 Intent 把笔记/口令带到其他应用、外部应用通过 provider/文件 URI 读取库或头像缓存、剪贴板历史泄露口令/正文、恶意覆盖层/辅助服务读取或代操作、最近任务截图显示人物、导出目标由云提供方自动同步却未告知、SDK 统计间接联网。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-006 应用与外部存储

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-016、AS-017
- **Linux 既有边界**：标准库可为位于用户目录的明文 Markdown，安全依赖本机文件权限；加密库可为目录形态但只存认证密文对象/`vault.meta`；明文导出显式写 `0700/0600` 目录/文件并拒绝目标位于加密根内；导出/导入使用同目录临时文件、fsync、原子替换/不覆盖创建，回收站依赖 `renameat2(RENAME_NOREPLACE)` 等 Linux 原语；Linux 文件选择器/外部路径依赖本地文件系统，未建立 Android 等价的内容提供方隔离；文件大小/数量/时间、路径可见；同账户恶意程序与外部备份不在保护范围。
- **Android 未来待研究**：明文库、明文数据库/索引/头像缓存/自动草稿禁止落入外部存储；密文仅位于应用私有、凭据加密区 `noBackupFilesDir`，关闭备份/设备迁移/跨平台传输；系统选择器/共享存储中的导出密文是用户明确选择的单个文档，不保留持久目录授权，不写入外部工作库；需研究 `scoped storage`/MediaStore/SAF、SD 卡/可移动介质、应用专属外部目录、云盘/提供方同步、文件删除残余、UUID/重命名/原子写支持、设备加密状态（BFU/AFU）、多用户/工作资料、手机备份/电脑拷贝。
- **典型威胁/拒收反例**：将密文库或明文数据库放到外部存储被其他应用/云同步读取、导出时写入明文临时文件或缓存的缩略图留在外部目录、卸载/换机后备份恢复出明文、文件提供方短写/替换目标导致误报成功、掉电留下半写库。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-007 应用与文件提供方

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：Linux 通过本地文件路径与桌面文件对话框/外链打开系统默认程序；标准库导出检查目标不在 `root/people` 内、私库导出拒绝目标在 `lib.root` 内，并以同目录私有临时密文+原子替换/不覆盖；导入目标检查且拒绝已有非空目标，暂存目录 `0700`/文件 `0600` 并在最终改名；Linux 导入明文库路径不属于 Android 目标；邮件使用桌面门户/`xdg-open` 最小字段；没有 Android 内容提供方（ContentProvider/SAF）授权模型。Linux 源文件选择允许用户选中符号链接（头像最终目标须普通文件），库内读取严格不跟随链接；隐藏归档成员未被 `_allowed` 显式拒绝（Android 须补校验）。外部提供方同步、恶意文件替换、权限撤销和文件系统原子原语差异没有 Android 式隔离证据。
- **Android 未来待研究**：I03 要求单文档授权与密文读回；进入系统选择器前锁定，返回后重新认证并绑定原库与版本；导出只交付已验证密文，告知目标可能由云提供方同步；严格离线模式仅允许可验证本地目标，无法确认就拒绝；拒绝无限流、伪长度、权限撤销、目标替换、重复回调、不可验证写入；禁止持久目录授权，无法保证新建不覆盖及读回时不支持该路径；需核查 URI 权限生命周期、临时/持久授权、`findDocument`、符号链接/虚拟文件、短写/截断、重复打开、提供方元数据/缩略图/预览、云同步、回收站、设备迁移、FD 泄漏、TOCTOU 与 provider 进程隔离；导入时也不能让提供方在认证前影响解析器或把明文写入共享位置。
- **典型威胁/拒收反例**：恶意文件提供方返回超长/伪长度流、反复回调、写入中途撤权、把导出文件替换/上传云端而 UI 未告知、应用将明文暂存到提供方目录、权限被持久化、导入包在未认证前被提供方修改或诱导 gzip 解压炸弹/超限解包/PAX 长路径穿越/重名冲突、读回跳过验证就显示成功。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-008 应用与输入法

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-012、AS-013、AS-014、AS-015、AS-016
- **Linux 既有边界**：Linux 专用口令对话框 `_password_field()` 设置 Password 模式、`ImhSensitiveData|ImhNoPredictiveText|ImhHiddenText` 并禁右键菜单，`_PassphraseDialog.done()` 清空控件；但 `storage.password()` 使用普通 `QInputDialog.getText`，未套用这些提示；编辑器输入正文、搜索、速记文本可能进入系统输入法/剪贴板/无障碍服务；应用无法控制桌面输入法/剪贴板管理器的学习、历史、云同步或截屏；重启仅关闭 fd>2，不控制外部输入法状态；Linux 桌面假设本地应用与用户环境可信程度有限。
- **Android 未来待研究**：Android 输入法对密码与普通正文输入、组合文本、全屏提取、剪贴板建议、个性化学习、云同步、键盘历史、自动填充服务均可能读取内容；安全合同要求口令使用受控输入，审查输入法、浮层及辅助服务信任；禁自动填充、个性化学习、内容捕获、敏感 saved state；假定“受信任输入法”可信是策略前提，需明确支持范围/测试方式并在威胁模型中记录为假设；Android `FLAG_SECURE` 不必然阻止输入法/辅助服务读取文本，需实测不同 IME 与系统版本；普通笔记编辑必然使用输入法，必须在输入内容离开应用前明确其信任边界，不能宣称端到端保密；搜索/速记/口令/自动填充/复制粘贴均需避免历史与云同步。
- **典型威胁/拒收反例**：输入法云同步或学习记录保存口令/人物/正文、全屏提取模式截取隐藏锁定界面、键盘剪贴板/预测文本把口令带到其他应用、自动填充保存库口令、软键盘遮挡导致用户误输/截屏、系统输入法日志留存文本、假定受信任 IME 但未限定机型/版本。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-009 应用与辅助服务

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016
- **Linux 既有边界**：Linux/Qt 现有键盘与无障碍行为必须保留（`AGENTS.md` 要求保留现有 Linux 和 Qt 的无障碍、键盘与安全行为）；已读源码中无针对屏幕阅读器/辅助技术的专门隔离实现，预览/回答使用无 HTML/无远程资源的安全视图并限制外链，但辅助技术仍可读取已渲染的界面文本/控件；桌面输入法/剪贴板/屏幕捕获由外部环境控制；`IdleLock` 通过事件过滤器重置输入活动，锁定隐藏顶层窗口并重置助手/速记，但锁定后辅助技术读取旧语义节点、屏幕阅读器缓存、剪贴板/系统截屏未验证。Android 计划要求 TalkBack 锁后不可读旧节点、保留平台安全与无障碍，安全合同假定用户启用的辅助服务可信，同时要求验证真机录屏/分屏/覆盖触摸/旋转/进程重建与敏感窗口首帧前 `FLAG_SECURE`。
- **Android 未来待研究**：辅助服务（TalkBack、开关控制、语音访问、放大、屏幕朗读、悬浮/覆盖层、设备管理/企业管控）可读取语义树/屏幕内容并执行操作；应用需在锁定/切库/退后台/遮盖时清理敏感语义节点与 LiveRegion 公告，避免焦点/最近任务/通知/输入法/打印/屏幕共享泄露；`FLAG_SECURE` 对截屏/录屏/投屏/覆盖层的效果与厂商差异需真机矩阵验证；不得仅凭系统标志证明安全；无障碍键盘焦点与触控 48dp/对比/双语必须与安全遮盖同时验收；“用户启用辅助服务可信”需明确为假设，并评估恶意覆盖层与辅助服务滥用，必要时阻止窗口被覆盖/点击劫持。
- **典型威胁/拒收反例**：TalkBack 焦点移出锁定界面后朗读人物名/正文、语义树在锁后仍保留旧节点、辅助服务/天气悬浮层读取或覆盖口令输入、屏幕录制/投屏/分屏截图泄露内容、旋转或进程重建后恢复旧焦点/旧状态、开关控制代点危险删除、用系统标志声称已防所有捕获。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-010 应用与后台任务

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015
- **Linux 既有边界**：Linux 进程内存在扫描计时器/闲置锁计时器/屏幕保护 DBus 监听、模型子进程与速记/助手在途请求；`IdleLock.lock()` 停 `_rescan_timer`、清速记、锁库、隐藏窗口、重置助手并 `models.stop(wait=True)`；`activate_library` 离开旧加密库时锁旧库并停模型，但标准库之间/标准→加密切换时仅 `assistant.reset()`，`llama-server` 未必停止；`closeEvent` 清速记并停模型；锁定 `resume` 使用缓存快照；未见系统定时任务/云同步后台服务；已存在的问题包括未保存编辑器文本保留、Qt 缓存、锁定时序先锁库后隐藏窗口（可能非首帧前遮盖）、取消/失败路径的退出确认处理；后台系统截屏/会话管理不属于源码可证。
- **Android 未来待研究**：Android 有 Activity 生命周期、进程优先级/被杀、配置变更、多窗口、Doze/WorkManager/JobScheduler、前台服务、系统通知、自动备份/设备迁移、输入法/辅助服务/提供商异步回调、模型/语音进程；首版无 AI/语音在线下载同步，但核心仍需确保离开前台/锁屏/旋转/进程重建都立即遮盖并锁定，不经 Intent/任务栈/最近任务/系统快照泄露；锁定先发生则旧请求无权发布；异步任务（导入/导出/搜索/文件回调）须绑定库/会话/版本，取消后回调查验并丢弃；若未来引入后台任务必须重新安全评审，禁止后台读库、后台录音、后台同步、通知显示人名/内容；验证权限撤销、恶意重复回调、超时、进程强杀、设备重启后重认证与数据不留明文。
- **典型威胁/拒收反例**：后台同步/任务看门狗在锁定后读取解密笔记并把内容写缓存/日志、导入搜索回调锁后写入新库、退后台最近任务快照含人物/口令、旋转重建恢复敏感输入、系统杀进程后启动 skip 解锁、通知泄露联系人/内容、标准→加密切换未停模型继续持有旧上下文、未提交编辑器内容后台存活、旧回调覆盖新版本。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-011 应用与模型进程

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：`llama-server` 以子进程在 bwrap（`--unshare-all --unshare-net --unshare-user --disable-userns --cap-drop ALL --clearenv --die-with-parent`）或 Flatpak `--sandbox --no-network` 中运行；只读模型/系统/GPU、唯一可写 socket 目录，无主目录/笔记库；`syscalls` 拒绝高风险调用；x86_64/arm64 附加 Landlock（内核/架构不支持或 ABI 探测被外层拦截时仅保留主沙箱；探测成功但规则安装失败不启动；不替换主沙箱）；Flatpak 启动前 `subsandbox_guard` 检查网络/设备/主目录/隐藏配置/模型摘要；启动参数固定白名单（禁 WebUI/RPC/`--port`/`-hf`/槽保存，固定 `-np 1 --no-slots --cache-ram 0 -rea off`）；预设模型固定大小/SHA-256，每次打开/在 bwrap 内复核；自定义模型首次信任记录 0600 哈希；每次启动生成新 API 密钥经管道注入只读文件，0700 socket 私有目录拒绝软链接/杂项，客户端仅 Unix socket/Bearer、无 TCP；模型输出仅内存最近 200 行；ASK 按问题检索可逐篇关闭、DRAFT/TOPICS 按所选人物/标签且不用问题正文、CHAT 显式引用并保留最近两层历史且允许模型自身知识（不得宣称所有 Linux 模型输入均为用户逐条显式选择）；速记 `CapturePage.start()` 先发送用户原文与全库临时身份目录（`p{i}` 每批 128 人，name/aliases/org/role/location），初筛不传人物笔记全文，仅明确匹配/选中后 `detail()` 才传所选正文，排除头像；笔记包裹并防闭合标签逃逸，语言名受限，模型输出不自动写库/发信；锁定/换库/关闭部分路径撤销在途并停模型，但标准库→加密库切换未必停 `llama-server`，`closeEvent` 未显式清助手历史/答案。已知限制：模型与桌面同 UID，无法防同账户恶意程序且不改 Yama；模型/Landlock/llama-server 漏洞；自定义模型首次信任先入为主；模型输出可能幻觉/错配；`capture` 原文校验不保证正确；标准库→加密库切换模型可能未停；助手锁定在途专门测试未单独定位；L02 未来语音尚未合并；`SECURITY-MODEL` 所称“唯一联网模块”源码扫描测试未在已读测试中定位；Android 计划将 AI/语音/在线下载排除首版，X01–X05 为 P5 独立安全审查，不默认下载，模型需固定可信并在隔离内复验同一只读文件，替换失败停用，隔离服务须证明独立身份、权限、FD、可调用服务、网络、日志、终止和资源限额；无法达到沙箱目标则整个推理不交付。
- **Android 未来待研究**：首版完全不交付模型/AI/语音/在线模型下载，核心 APK 无 `INTERNET`；未来 X01–X05 必须对 Android 隔离服务逐项实测独立身份、有效权限、无网络/库/任意文件/多余 FD、可调用服务、日志、终止、资源限额；不能以独立进程名代替证明；只给已验证只读模型句柄与最少文本，不提供任意路径、URL、代理读取或写入；模型文件完整性需绑定可信来源与替换失败停用，不默认下载，未来下载能力另立安全评审；助手逐篇预览可移除、空上下文可用、输出无写权限；速记临时编号、原文校验、逐条复核、原子提交拒错人；语音采集与推理隔离、仅按下听写、仅内存转写、取消/锁定即停（依赖 L02 合并）；需验证锁定/切库/崩溃后请求撤销、旧回调拒收、模型输出不进入日志/备份/剪贴板/外部应用、设备内存压力/资源限制与模型运行时补丁更新。Gemma 语音具体模型/校验来源/音频流向/临时文件/清理均未知（`UNCONFIRMED`）。
- **典型威胁/拒收反例**：模型沙箱被绕过或 Landlock 失败仍启动、模型读到主目录/笔记/头像/任意路径、模型监听 TCP/访问网络或通过环境变量注入参数、启动未校验模型全量摘要/模型被替换、自定义模型静默信任、socket 目录权限过宽或非本用户可连接、每次启动复用密钥、模型输出自动写库/发信、助手初筛发送全部正文/头像、锁定/切库后旧模型回答仍显示或提交、恶意笔记提示注入导致高影响动作、语音在后台录音/写音频/走系统云听写、Android 隔离服务只改进程名但共享文件/网络/权限。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`（L02 语音部分 `BLOCKED`）

### TB-012 应用与网络

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：`docs/SECURITY-MODEL.md` 声称整个程序只有 `src/forest/llm/download.py` 一个联网模块且测试扫描源码确认；已读源码显示 `host_allowed` 仅允许 HTTPS 443 到 `huggingface.co`/`us.aws.cdn.hf.co`、`_Redirects` 逐跳校验、`ProxyHandler({})` 禁系统代理、`.part` 独占 0600、校验大小/SHA-256 后才 `os.replace`、下载需用户确认；模型沙箱无网络，Landlock 不负责网络但主沙箱保留；Linux 外链确认后交系统默认浏览器/邮件程序、`mailer` 交桌面门户或 `xdg-open`，目标外部程序可能联网，属应用外部信任方且已披露/需确认；本轮未在全仓定位“唯一联网模块”扫描测试（范围限制），不能以局部源码证明无其他网络调用或 SDK；`docs/SECURITY-MODEL.md` 声明 USB 等外设/外部拍摄/运行中内存读取等不在范围。Android 计划强制核心 APK 无 `INTERNET`、无统计/广告/远程崩溃/WebView/自动外链/隐式代发/远程字体，仅启动入口必要导出，忽略外来载荷；仅允许用户明确选择的单个加密文档交接；检查最终 APK 权限、组件、依赖和运行流量，并检查 Intent、提供方、SDK 间接外发；首版不进入 AI/语音/在线下载/分享/同步；未来下载能力另立安全评审。
- **Android 未来待研究**：Android 核心 APK 与所有依赖/SDK/测试构建必须证明无 `INTERNET` 权限、无隐式联网/远程内容/崩溃上报/广告/统计/字体下载；最终 APK 的 Manifest、合并权限、组件 exported/intent-filter、依赖图、原生库、运行时流量与 intent/provider 间接外发需实测；网络能力若未来启用（模型下载、外链等）必须独立安全审查、显式用户确认、来源白名单/跳转限制/完整性校验/离线模式可拒绝，且不得把“无直接联网”当作“无任何外发”；文件提供方/云同步、浏览器/邮件等外部进程的联网风险需在 UI 明确告知并遵循用户选择；首版严禁自动外链、WebView、通知/分享、系统云听写；锁定/离线切换网络状态时不得缓存或重放敏感请求。
- **典型威胁/拒收反例**：最终 APK 含第三方 SDK 统计/崩溃上传、WebView 加载远程笔记/字体、隐式 Intent 把内容交给外部应用、导出目标提供方自动云同步但未告知、模型下载跟随恶意跳转/代理/未校验哈希、用户点击外链后外部程序上传 URL/内容却误导为应用内安全、离线模式仍调用远程字体/网络、测试假实现或调试代码打包外发。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-013 应用与日志系统

- **涉及资产**：AS-001、AS-002、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：`safelog.event` 仅接受 `EVENTS` 白名单与 `_SAFE_VALUE` 正则短值（0–64 字符 `[A-Za-z0-9_.:+-]`），写 ASCII 时间/事件/排序字段，0600 文件/目录 0700、256 KiB 轮转 `.log.1`，`OSError` 吞掉；`harden.private_diagnostics` 替换 Python excepthook/unraisable/threading 钩子输出固定 `"forest: unexpected error (details omitted)"`，`qInstallMessageHandler` 吞 Qt 消息；设置实际保存库路径、最近库、模型文件名/`server_path`，文档称不存文件名/正文有细节差异；`assistant_request task=ask notes=2` 事件短值/计数与 Android“禁止计数关联标识”口径需重审；`os.open` 跟随既有路径且不重设权限，父目录受 umask/已有权限影响；Qt/原生扩展/C 库直接输出、systemd-coredump、终端/系统报告与复制日志 UI 未完全验证；Android 计划要求 release 不可调试、无诊断上传，日志仅固定事件码、禁路径/人名/计数关联标识/异常原文/请求体，故意触发解析/内存/崩溃失败检查可取系统报告和日志，唯一标记不得出现在报告。
- **Android 未来待研究**：核心 APK 禁止远程崩溃/统计/诊断上传；应用日志和系统 logcat/ANR/tombstone/原生崩溃/调试输出必须验证不含笔记、人名、库路径、计数关联标识、口令、密钥、模型请求/回答、异常原文；错误呈现只给非敏感封闭错误码，不把堆栈/文件路径/原始异常传到 UI/系统日志；崩溃报告/诊断复制/分享需脱敏并避免自动上传；`FLAG_SECURE` 不覆盖系统崩溃转储，需真机验证各厂商日志/崩溃收集；Android 系统/厂商诊断数据是否云端上传不可由应用单独保证，未通过设备/系统版本不能放行；日志权限/备份排除/轮转与用户清除需求需设计验证；任何“系统标志/生产模式”不能单独当无泄露证明。
- **典型威胁/拒收反例**：解析错误把笔记原文/人名/路径写入异常信息或 logcat、原生内存崩溃/tombstone 含解密笔记/密钥、SDK 自动上传崩溃/统计、`FLAG_SECURE` 开启但系统报告仍含唯一标记、`Settings` 保存敏感路径/模型文件名被云备份、误把短值计数当作非关联数据、缺省 debug 日志在生产构建输出请求体、崩溃对话框展示原始异常文本。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-014 应用与备份系统

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：Linux 桌面无 Android 式系统自动应用备份边界；加密库/meta 与标准库目录可被用户或外部工具复制，完整旧目录备份可整体回滚且改密不会使旧备份失效；标准库存在明文 `.forest-capture.rollback`、临时文件与回收站内容；`export_plain` 是显式明文导出；`vaultcrypt` 导入生成新明文目录/暂存，崩溃可能残留明文；数据大小/数量/时间、最近库路径可见；`docs/SECURITY-MODEL.md` 明确不保护完整旧版本回滚/系统级内存读取/外部拍摄等；无全盘备份加密或防回滚机制；`harden` 不阻止进程被同一用户复制文件。
- **Android 未来待研究**：Android 自动云备份、设备到设备迁移、跨平台传输、adb/厂商备份、应用克隆/多用户/工作资料、Google Play 备份/恢复、Keystore/凭据加密状态、锁屏 BFU/AFU、系统快照与最近任务保存、卸载重装恢复均可能带走密文、明文设置、缓存或会话状态；安全合同要求密文仅存应用私有、凭据加密区 `noBackupFilesDir`，关闭备份并配置新旧备份规则覆盖云、设备迁移、跨平台传输；无外部工作库、明文数据库/索引/头像缓存/自动草稿；锁机重启前不得读库；须用虚构唯一标记扫描应用文件、缓存、任务快照、系统备份和换机恢复；无法验证的设备/系统版本不列入支持；即使备份仅含密文，也要评估旧备份回滚与离线口令猜测风险且不宣称改密撤销旧备份；用户主动导出的加密包另受文件提供方云同步风险约束，明文导出永不默认。
- **典型威胁/拒收反例**：云备份/换机迁移带走明文数据库/搜索索引/头像缓存/自动草稿/模型请求、备份恢复出旧库绕过改密或旧密钥泄露风险未披露、adb backup/厂商云备份捕获密钥或解密状态、系统保存最近任务快照含正文却未排除、卸载重装恢复旧明文设置/路径、用户手动复制的旧库被误认为已撤销、调试构建备份可读真实资料。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

### TB-015 应用与构建供应链

- **涉及资产**：AS-001、AS-002、AS-003、AS-004、AS-005、AS-006、AS-007、AS-008、AS-009、AS-010、AS-011、AS-012、AS-013、AS-014、AS-015、AS-016、AS-017
- **Linux 既有边界**：Linux 现有 Python/Qt 源码使用成熟库（`cryptography` 等），但本轮范围不读取构建/依赖锁/CI；`docs/SECURITY-MODEL.md` 声明算法来自 `cryptography`、无自写密码原语、模型哈希固定/下载校验；这些是文档/局部源码证据，不等于供应链已审计。Android 计划 A04 要求可重复空壳构建、依赖锁和 CI 隔离，未校验依赖即失败；R01 要求离线签名流程、SBOM、许可、来源校验、密钥不入 CI；R02 要求签名候选复测、安装升级及恢复演练、签名身份不符即停；S04 要求 release 不可调试、无诊断上传、唯一标记不得出现在报告；Q04 独立核对最终候选安全矩阵与 B1 差异；`AGENTS.md` 要求安全优先、不得降低现有安全行为；最终 APK 需核验包名、单调版本号、证书指纹、构建来源、SBOM、原生库、许可及源码，两次洁净构建比较未签内容并解释全部差异，禁止把调试包交用户存真实资料；禁止未审查脚本接触凭据，发布密钥不进入 CI。
- **Android 未来待研究**：当前尚未初始化 Android 工程/Gradle/构建逻辑/依赖锁/CI/离线签名/BOM，故无已实现供应链控制或测试证据；需防止恶意/被投毒依赖、构建插件/脚本、SDK、工具链、原生密码库、模型下载、CI 凭据、供应链更新、重打包、降级、签名配置泄漏；需验证依赖哈希与来源、可重复洁净构建、构建产物最小权限/无调试/无假实现/无统计 SDK、最终 APK 权限与组件和原生 ABI 审查；维护者离线签名密钥与受控恢复副本需实际建立并演练泄露/轮换/撤回；签名后任何重打包都需复验绑定最终摘要；发现泄露/认证绕过/数据损坏/签名异常应立即停止新增分发、私下通知维护者、保留脱敏证据、禁止降级与旧库覆盖，以同签名更高版本修复并隔离恢复；无法审计的依赖/构建链阻断发布。
- **典型威胁/拒收反例**：依赖未锁定或被替换/Rug pull、CI 泄露发布密钥或脚本外传资料、调试构建/测试替身/SDK 统计进入发布包、构建工具链哈希不明、未验证原生库 ABI/许可、包名/证书指纹/版本号不一致仍升级、签名后重打包未复验、洁净构建差异无法解释、使用旧库覆盖降级修复、发布密钥进入仓库/日志/模型。
- **责任人**：待总指挥指定（本轮未指派）。
- **状态**：`UNVERIFIED`

## 4. 数据流概览（区分 Linux 现状、Android 首版目标、P5 未来能力）

> 图中三类状态严格分开：Linux 现状是只读源码/文档证据，含已知明文与模型风险；Android 首版目标是尚未实现的约束；P5 是未交付的未来可选能力（L02 未合并）。不得把未来设计写成已实现事实。

### 4.1 Linux 现状（源码证据）

```mermaid
flowchart LR
    U[用户] -->|口令/输入/选择| UI[Qt 界面与领域/密码逻辑<br/>同一 Python 进程]
    UI -->|明文 Markdown 与明文回滚/临时/回收站| STD[(标准库明文目录<br/>含明文 .forest-capture.rollback 等)]
    UI -->|认证密文对象与索引| ENC[(PrivateLibrary<br/>vault.meta 与 .enc 密文对象)]
    STD -->|export_library 加密导出<br/>排除回收站/隐藏/ai/tools| EXP[RMVAULT1 .forest<br/>读回仅结构校验]
    ENC -->|export_private 与 active_files<br/>排除回收站/虚拟 .forest-trash 映射| EXP
    ENC -->|export_plain 显式明文导出<br/>逐文件原子非整目录| PLAINOUT[Linux 明文输出目录]
    EXTIN[外部 RMVAULT1 交换包] -->|import_library 先认证再成员检查<br/>.forest-import-* 明文暂存<br/>隐藏成员未显式拒绝| PLAINLIB[Linux 新明文标准库目录]
    UI -->|ASK 按问题检索可逐篇关；DRAFT/TOPICS 按选人/标签；CHAT 显式引用并保留最近两层历史且允许模型自身知识；速记先发用户原文与全库临时 p-i 目录每批 128 人| MODEL[本地 llama-server 沙箱<br/>文档称唯一联网模块为 download.py，扫描断言未定位]
    MODEL -->|不可信建议/答案；速记仅匹配或选中后 detail 才传人物正文；排除头像| UI
    UI -->|固定事件码/最小字段/脱敏异常| LOG[本地事件日志与系统诊断<br/>设置另存库路径与模型偏好]
    UI -->|用户确认后| EXTAPP[系统浏览器/邮件程序/剪贴板管理器<br/>外部信任方]
    UI -->|锁定/切库| LOCK[IdleLock 先清速记并锁库再隐藏窗口<br/>PrivateLibrary.resume 用缓存快照<br/>标准库到加密库切换未必停模型]
```

### 4.2 Android 首版目标（尚未实现，全部为约束）

```mermaid
flowchart LR
    U[用户] -->|口令/受控输入/明确选择| UI[Android 首版界面<br/>锁定首帧/输入法受控/保留无障碍]
    UI -->|认证会话与最小逻辑视图字段| DOM[每库独立会话与领域逻辑<br/>提交校验会话/库/版本]
    DOM -->|认证密文对象与索引| STORE[(凭据加密区私有 noBackupFilesDir<br/>备份/设备迁移/跨平台传输排除)]
    STORE -->|按需认证解密| DOM
    DOM -->|纯文本或受限原生 Markdown；既有头像/附件无损保留原字节，导入/导出/显示不自动重绘或删元数据；安全解码未独立验收仅显示姓名首字且不用未批准解码，无明文缩略图缓存/模型输入| VIEW[安全预览<br/>无 HTML/远程资源/WebView/自动外链]
    VIEW --> UI
    DOM -->|仅用户主动授权单个密文交换文件| PICKER[系统文件选择器/外部提供方<br/>禁持久目录授权/自动同步/外部工作库<br/>云提供方可能保留密文副本]
    PICKER -.->|外部密文导入方向<br/>认证与成员验证后仅新建新加密库<br/>无明文暂存| DOM
    EXT[外部 RMVAULT1 v1 包<br/>仅正式默认 Argon2id] -.->|仅用户选择单文件| PICKER
    UI -->|固定事件码/无敏感状态| LOG[本地日志与系统诊断<br/>禁止唯一标记/路径/人名/计数关联/请求体]
    UI -.->|锁/切库/退后台/旋转/重建/退出| GUARD[先遮盖并撤销会话再取消任务/清引用/停进程<br/>恢复必重新认证；未提交输入丢弃不写明文草稿]
    GUARD -.->|旧回调与旧提交拒收| DOM
    EXCL[首版禁止进入：AI/语音/模型运行时/隐藏入口<br/>INTERNET/统计/广告/远程崩溃/WebView/自动外链<br/>邮件/分享/同步/系统联系人/通知/明文库/外部工作库/持久目录授权]
```

### 4.3 P5 未来可选能力（未交付、独立审查，不进入首版构建）

```mermaid
flowchart LR
    U[用户] -->|显式请求/选人/逐篇选择/速记原文| CTX[ASK/DRAFT/TOPICS/CHAT 模式边界<br/>CHAT 最近两层历史与模型自身知识<br/>速记临时 p-i 目录每批 128 人<br/>仅匹配或选中后传所选人物正文；排除头像]
    CTX -->|最小必要文本与只读模型句柄| SANDBOX[Android P5 隔离模型服务<br/>首版不链接依赖/原生库/隐藏入口<br/>验证独立身份/无网络/无库/无任意文件/无多余 FD]
    SANDBOX -->|不可信建议/答案/解析| REVIEW[受限视图或逐条复核<br/>原文校验/危险项默认不勾选/用户显式确认]
    REVIEW -->|仅确认后原子提交| DOM5[新加密库认证提交]
    DOM5 -->|锁/切库/取消| STOP5[撤销会话再取消请求/停模型/拒旧回调]
    L02[L02 合并仅触发独立差异审查<br/>不得自动解锁语音或 X02/X05] -.->|不自动进入| VOICE[语音未来能力：当前无实现证据/首版无入口<br/>未来独立审查才可讨论显式按下、仅内存转写、可改文本复核、取消或锁定即停]
    U -.->|P5 用户新选头像/裁剪/重绘/去元数据/编码| X06[P5 X06 新头像：未来独立验收<br/>不进入首版构建，不自动处理首版既有头像/附件]
    DOWNLOAD[联网下载能力未来另立安全评审<br/>首版无 INTERNET 与下载入口] -.->|不进入首版| SANDBOX
```

### 4.4 数据流关键结论

- **Linux 与 Android 的存储边界不同**：Linux 标准库是明文目录（含明文回滚日志、临时文件、明文回收站与明文导入暂存），`PrivateLibrary` 才是认证密文对象/索引；Linux 导入交换包生成新的明文标准库目录，`export_plain` 是显式明文导出。Android 首版禁止照搬任何明文库、明文导出、明文暂存或明文恢复路径，仅允许凭据加密区私有 `noBackupFilesDir` 的认证密文库与备份/迁移排除。
- **模型输入并非全部由用户逐条显式选择**：Linux ASK 按问题检索并允许逐篇关闭，DRAFT/TOPICS 按选人/标签，CHAT 保留最近两层历史且允许模型自身知识；速记先发送用户原文与全库临时身份目录（`p{i}` 每批 128 人），初筛不传人物笔记全文，匹配/选中后才传正文，排除头像。Android 首版无 AI/语音/模型运行时与隐藏入口；P5 需独立隔离、逐篇控制、明确模式历史语义与独立审查。
- **首版头像与附件边界**：Android 首版合法已有头像、附件及未改动字节必须无损保留；导入/导出/显示不得自动重绘、重编码、删除元数据或改变内容；已有图片安全解码未经独立验收时仅显示姓名首字，不得使用未经批准的系统或第三方解码路径；禁止明文缩略图缓存与模型输入。用户新选头像、裁剪、重绘、去元数据及编码属于 P5 X06，不进入首版构建，也不因 X06 未启用而阻断首版既有文件无损保留；首版既有附件发生静默损坏、丢失、转换或明文泄露必须阻断发布。
- **文件交接双方向仅限单密文**：Linux 本地路径/明文恢复不能代表 Android；Android 展示器返回选择器前锁定、返回重新认证并绑定库/版本，仅交付/接收单密文文件，禁止持久目录授权、自动同步、外部工作库与明文中间件；外部提供方独立建模且可能保留/同步密文，不得宣称文件只在本机。
- **锁定、屏幕、输入法、辅助服务、日志、崩溃、备份、后台任务与供应链都是旁路边界**：Android 必须以真机证据证明先遮盖/撤销、旧回调拒收、重认证、无障碍节点/敏感输入/状态重建无泄露、日志/崩溃无唯一标记、备份迁移不含库/缓存/索引/草稿、最终 APK 无模型/语音/隐藏入口与间接外发；无法证明则阻断相应能力或整版发布。D-005 的输入法与用户启用辅助服务为明确披露的信任假设，不因假定可信而豁免验证。

## 5. 范围外、未完成事项与检查状态

- A02 整体包括完整反例测试矩阵、实施责任角色/实际复核人登记与独立审查，本轮**未完成**；本文件完成 A02-1 基线及 AR-004/AR-005/AR-006 修订，A02-3/A02-4/A02-5 及全部 GAP 详见 `SECURITY-PARITY.md`。**G0 未通过**，状态为 `DRAFT · NOT VERIFIED`，等待总指挥独立审查。
- 本轮未执行任何测试、构建、真机验证、密码学审查或 Android 工程初始化；未开始 Android 机密性/完整性实现、UI、测试矩阵、AI、语音或任何 Gradle/Kotlin/原生代码。
- 语音资产 AS-014/AS-015 明确为尚未合并的未来功能（L02），不得当作 Linux 或 Android 既有能力；L02 合并仅触发独立差异审查，不自动解锁语音实现。Android 计划将 AI、语音、在线下载、分享、同步、系统联系人、通知、明文库、生物识别解锁排除首版，后续分别审查。
- 本轮不决定 Android 具体技术方案；既定目标均为待实现后验证的约束，未知项保留 `UNCONFIRMED`，不自行接受残余风险。AR-005 函数归属、AR-006 固定 RMVAULT1 v1/gzip PAX tar 风险及 AR-004 数据流已同步修订；Windows 相关状态保持 `UNKNOWN`。
- 覆盖检查：资产 AS-001 至 AS-017 共 17 项；信任边界 TB-001 至 TB-015 共 15 项；编号独立且交叉引用见 `SECURITY-PARITY.md`（当前 SP 65 条、TC 34 个、GAP 15 条）；测试名称仅来自工人实际读取报告，未运行测试，不代表通过。
