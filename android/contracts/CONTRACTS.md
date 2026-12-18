# Forest Android · A03 接口契约（CONTRACTS）

- 状态：**DRAFT · PENDING INDEPENDENT REVIEW**。本文件仅定义语言无关的领域类型、受限边界、接口行为、状态表、错误码与测试替身约束；不代表已实现或已验证。
- 任务范围：A03（P0，接口契约）。G0 未通过，不进入 P1；不创建 Kotlin、Gradle 或任何可执行文件。
- 输入版本（由监制提供，本轮未自行执行 Git 核验）：
  - A02 文档：`android/planning/threat/THREAT-MODEL.md`、`android/planning/threat/SECURITY-PARITY.md`，输入基线提交 `b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8`。补充通知称 A02 已通过 Android 内部文档验收、经 GitHub PR #64 合并且 Windows 已完成固定版本文档复核；Windows 运行时能力仍为 `UNKNOWN`，不得标为 `VERIFIED`。
  - 规划与 Linux 依据：`docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv`；Linux B0 提交 `b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437`。两者用途分开：A02 提供保障、决策、TC/GAP 编号与阻断；B0 规划与 Linux 只读源码/文档提供任务边界、格式与领域基线，不等于 Android 实现证据。
  - UI 依据：`AGENTS.md`、`docs/DEVELOPMENT.md#界面设计与验收` 及 Apple Human Interface Guidelines 的 Layout、Typography、Color、Accessibility、Privacy、Motion、Buttons、Disclosure controls 原则；保留 Android 返回手势、输入法、TalkBack、焦点与安全行为。
- 当前输入范围说明：本轮仅以已列输入文档与当前工作区可见材料为输入，未纳入其他 Worktree 成果。原稿所述当前 `android/` 下仅见 `planning/threat/` 两份 A02 文档、未发现 F01/F02/D01/A04 产物，仅表述当前输入范围内未纳入这些成果，不推断项目未开展或其他 Worktree 不存在。A03-3 的纯 Kotlin 类型、接口、假实现及测试未获授权，尚未创建。
- A03-R3 整合复核依据（仅卡内摘要，未自行读取 PR 原文）：#66 R2、#72 DAM-023/024、#63 Windows 对照意见。Windows 运行时证据仍为 `UNKNOWN`；D01 视觉 token 与 A05 设备规划产物不在当前输入范围，本文只列出公开可观察行为差异（§12.4），不把文档复核写成运行时验证。
- A03-R4 定点修订（仅依据本轮任务卡统一口径）：导出结果动作白名单收紧为仅 `NOT_SUBMITTED` 可在结果页开启 `START_NEW_EXPORT`（新流程重新确认范围/会话/授权/新目标），`FAILED` 单独不开启新导出、未来 `SUCCESS` 本页仅关闭；写前无提交、写后无法确认、已明确失败且有外部残留分列；设备门 `SAFETY_COVER_AND_REVOKE` 优先于 `WRITE_BLOCK`，单独 `WRITE_BLOCK` 首版暂停业务入口并保全密文。所有场景继续 `NOT_RUN`；未决项保留，受控恢复仍待独立批准。
- 非目标：不自行实现或设计密码原语、解析器、存储、平台 I/O、UI、联网、AI、语音或新头像能力；首版不包含新头像裁剪/重绘/去元数据（X06），不自动重绘或转换任何已有头像/附件；安全图片解码未独立验收前只显示姓名首字；未冻结的时间语义不得用于判定正式导出成功。
- 证据状态：所有 Android 契约测试与场景均为 `NOT_RUN`；Linux 文档中的测试名仅是 `TEST_PRESENT`，本轮未运行。自检是人工对照，不称为自动检查。

## 1. 依赖方向、类型所有者与边界

### 1.1 分层与依赖方向

```text
A02 安全/威胁输入 ──> A03 契约（本文件）
D01 设计基础 ──> U 契约（样式 token 由 D01 提供；A03 不重定义视觉值）
F01/F02 虚构夹具 ──> K/I/M 契约测试替身与断言（夹具不在当前输入范围，证据待补）
A04 构建逻辑 ──> 编译与发布包排除测试替身（未实现）

U（界面状态与动作）
  └─ 只依赖应用用例/契约接口与 M 的只读视图，不直接访问平台 I/O
       ├─> S 会话、隐私遮盖、回调租约、选择器往返
       ├─> M 领域规则（Markdown、人物、今天、内容、回收语义）
       ├─> I 交换（格式、归档、提供方、导入、导出）
       └─> V 密文库（打开/快照、单写提交、维护、存储适配）
             ├─> K 密码边界（口令策略、密钥包裹、认证对象/索引）
             └─> V 的平台存储适配器（仅 V 内部持有）

S/I/V/M 只通过下列受限句柄协作；任何通用领域类型、UI 状态、日志或可序列化对象不得携带
绝对路径、URI 授权细节、文件描述符、裸密钥、口令原文、原始异常或认证标签细节。
```

- 依赖只向下：U 不得直接调用 K/V 的平台实现；M 不得调用平台 I/O；K 不依赖 U/M/I；V 不依赖 U；S 不依赖具体 UI；I 通过 V 和 S 授权工作，不直接读私库文件。
- `VaultStorageAdapter`、`SingleDocumentProviderPort`、`PrivacyShieldPort`、`Clock`、`CryptoPrimitiveAdapter` 是平台适配边界；其余业务契约保持纯规则或协调逻辑，不接触平台路径、URI、FD、系统时钟或进程 API。
- 应用集成层（J01/J02）只组装用例、持有不透明句柄、路由动作；不得把平台异常或底层对象透传给 U。

### 1.2 契约所有者、实现任务、调用方与禁止跨界数据

| 线 | 契约编号 | 契约类型所有者 | 实现任务（后续） | 主要调用方 | 禁止跨界的数据 |
|---|---|---|---|---|---|
| K | `C-K01`–`C-K03` | A03 定义接口与不透明句柄 | K01、K02、K03 | V01–V03、I01、I04、I05、S01 | 裸密钥、口令原文、派生密钥、salt/nonce 内部值、原始异常；K 不接收路径/URI/FD |
| V | `C-V01`–`C-V04` | A03 定义库/快照/提交/存储边界 | V01、V02、V03（适配器由 V + S01 落地） | M04、M05、S01、I04、I05、U 的用例层 | 绝对路径、物理文件名、存储 FD、`VaultKeyHandle` 以外的密钥材料、明文暂存、底层 I/O 异常 |
| S | `C-S01`–`C-S04` | A03 定义状态、租约、隐私与选择器边界 | S02、S03（平台适配器由 S01/S02/S03 落地） | U、M、I、V、J | 笔记/人名/搜索词/正文、口令原文、原始密钥、密文内容、URI、FD、可恢复的敏感 saved state |
| I | `C-I01`–`C-I05` | A03 定义交换用例与提供方边界 | I01、I02、I03、I04、I05 | U05、S01、S02、V02/V03、M01/M04 | 真实路径、URI 授权细节、提供方 FD、明文暂存、口令原文、原始异常、跨导出比较随机密文 |
| M | `C-M01`–`C-M05` | A03 定义领域视图与变更语义 | M01、M02、M03、M04、V03/U06 协作 | U02、U03、U04、U06、I02/I04/I05、V02/V03 | 平台 I/O、路径/URI/FD、密钥、口令、未批准图片解码器、持久化搜索历史/明文草稿 |
| U | `C-U01`–`C-U05` | A03 定义屏态/动作；D01 定义视觉 token | D01、D02、U01–U06 | 用户与 J01/J02 用例路由 | 端口实现、真实路径/URI/FD、密钥、可序列化口令、`SafeError` 之外的异常、跨旋转/重建的敏感状态 |

### 1.3 业务类型、平台适配与测试替身的分界

- **业务类型**：只含值、ID、枚举、视图字段、结果与封闭错误；不持有平台对象；不打印/序列化不透明句柄。可见业务内容（人名、正文、日期等）只存在于已认证会话的瞬时内存视图，禁止进入日志、设置、备份或 saved state。
- **平台适配**：以最小能力接口出现，由后续实现任务落地；适配器内部可持有受限平台资源，但对外只暴露不透明句柄、受限读写结果与不泄露细节的失败。平台不支持所需原语时必须失败关闭或排除该设备/目标，不得降级为普通复制/覆盖。
- **测试替身**：只在测试/预览构建存在，使用固定虚构数据、固定单调时钟与可注入故障；不得调用真实密码库、真实文件/选择器、真实图片解码器或网络。测试替身不得进入发布包（A04/S01/R01 验证其缺席）。快速 KDF/降低参数仅供测试夹具边界结果设计，不是首版实现，不生成真实派生值。

## 2. 公共类型与通用约束

### 2.1 不透明句柄与敏感边界

```text
opaque VaultId                 // 稳定逻辑库 ID；不携带真实路径
opaque PersonId                // 稳定人物 ID；同一 VaultId 内唯一，不等同显示名
opaque ContentId               // 逻辑内容/附件引用；不携带路径
opaque VaultVersion            // 已提交版本的单调/不透明标识；不携带路径
opaque SessionEpoch            // 进程内单调递增代次；每次成功认证/恢复生成新值，从不复用
opaque OpId                    // 异步操作/提交/回调的关联令牌；不作为日志关联标识输出
opaque EphemeralSecretHandle   // 角色绑定、一次性/可撤销、不可序列化、不可记录的敏感输入句柄
opaque VaultKeyHandle          // 仅 K/V 适配边界持有，绑定库/会话代次，可撤销，不可打印/序列化
opaque SessionGrant            // S 颁发的能力租约；绑定 SessionEpoch + VaultId + 用途，可撤销
opaque VaultStorageHandle      // 仅 V 与 VaultStorageAdapter 内部使用的受限存储句柄
opaque DocumentHandle          // 仅 I03 提供方适配层内部解释的单文档句柄；不含 URI/FD 细节
opaque AsyncLease              // 异步任务时效/撤销租约
opaque PickerTicket            // 外部选择器单次往返票据；由协调器持有，不进入 UI/可序列化状态
opaque CommitReconcileHandle / ImportReceipt / ExportReceipt / TransferGrant
opaque VaultSessionHandle / OpaquePickerReturn / OpaqueDocIdentity / UserConfirmToken
opaque InitializationEpoch / NoVaultPresenceProof / NoVaultPickerTicket / InitializationTransferGrant
// 初始化专用句柄只绑定无库初始化的代次、用途、有效期与单文档授权；与 SessionGrant/TransferGrant
// 类型域分离，不能用于任何已有库读写/提交/导出，不作为可空 SessionGrant 的参数替代。
// ImportReceipt/ExportReceipt 仅用于当前进程/任务对未知结果做只读核实，不等于重试写入许可；
// 不进入 UI、日志、设置、saved state 或可序列化对象；锁、旋转/进程重建后失效。

// 基础标量/瞬态别名（均不携带真实路径、密钥或可序列化口令）
type Tick                  // 注入的单调时钟滴答
type ByteLimit             // 非负字节上限
type MemoryBytes / RestrictedMemoryBlob // 仅当前已认证任务/会话内存，不可序列化/打印/写日志
type ContentDigest         // 原始内容摘要（如 SHA-256）；只作比较，不暴露内容
type MessageKey            // 本地化安全文案键；只能映射固定非敏感文案
type BusinessDate          // 文档中的日历日期值；保持原格式，不由系统时钟替代
type LogicalPath           // 受控逻辑路径（仅由 V/I/M 内部校验；UI/日志永不接收物理路径）
type OpaqueHeaderRef / OpaqueObjectId / OpaqueSealedBlob / OpaqueMetaRef // 仅 K/V 边界内部使用
type CipherSourceHandle / CipherWriteSource // 仅 I/V 适配边界的受限密文流；无明文、无路径/URI/FD
enum ReadOnlyVerificationClass {
  PRESENCE_ONLY_NO_DECRYPTION,         // 登记表/存在性/原子发布证据只读核验；不解密库内容，不需口令
  CONTENT_VERIFICATION_REQUIRES_REAUTH // 解密/认证内容或清单摘要比较；须对该目标库重新认证后另做
}
```

规则：

1. 不透明句柄不能转换为字符串、日志字段、UI 参数或可序列化对象；跨边界只传递句柄本身；撤销后任何旧句柄调用均失败关闭。
2. `EphemeralSecretHandle` 一次创建只用于一个明确角色（建库/解锁/改密/导出/导入包/新库）；消费或取消后不可复用；禁止从 K 取回口令规范化文本或派生字节。
3. `VaultKeyHandle` 不进入 UI、领域模型、M 类型或日志；`VaultSnapshot` 只暴露逻辑内容引用/摘要/元数据，不暴露密钥或物理路径。
4. 所有异步/外部结果必须携带 `AsyncLease` 或等价的 `(SessionEpoch, VaultId, OpId, 截止单调时刻)`；坐标校验失败即丢弃，不产生可见更新或写入。
5. 所有时间/日期计算使用注入的 `Clock`（领域用本地日历日期或媒体时间字段值；超时用单调时钟）。禁止领域层直接读取系统墙上时钟或把导出时刻补进缺失时间语义。

### 2.2 封闭安全错误

```text
enum SafeErrorCode {
  AUTH_FAILED, PASSPHRASE_TOO_SHORT, LOCKED, STALE_SESSION, WRONG_LIBRARY,
  STALE_VERSION, CONFLICT, UNSUPPORTED_FORMAT, READ_ONLY, LIMIT,
  PERMISSION_REVOKED, CANCELLED, IO_FAILURE, RESULT_UNKNOWN,
  VERIFICATION_FAILED, TARGET_UNVERIFIABLE, TIME_SEMANTICS_UNFROZEN,
  UNRESOLVED_EDIT, NOT_FOUND, INVALID_INPUT, STATE_UNKNOWN,
  DEVICE_NOT_ADMITTED, DEVICE_POLICY_BLOCKED
}

record SafeError(code: SafeErrorCode, messageKey: MessageKey)
// 不含 cause、堆栈、原始异常文本、路径、URI、人名、正文、计数关联标识、认证细节或底层状态码。
```

- 口令错误、认证标签失败、AAD/密文篡改/截断认证体在解锁与导入中统一映射 `AUTH_FAILED`，共用同一非敏感提示与同一事件类别，不返回“口令错/标签坏/版本不匹配”等额外认证细节。
- `PASSPHRASE_TOO_SHORT` 只表示本地长度阶段拒绝，不涉及已存库/包认证结果；`UNSUPPORTED_FORMAT` 只用于外层格式/版本/KDF 参数或受限结构不支持；`LIMIT` 用于大小/内存/处理资源上限；两者均在分配/派生/解析前判定，不构成口令 oracle。`STATE_UNKNOWN` 只表示无法确认资料库登记表/存在性或凭据加密区状态（含登记表损坏、读取失败、凭据区尚未解锁不可用等），绝不可当作“确认无库”，不返回内部损坏细节。
- `DEVICE_NOT_ADMITTED` 只表示明确批准的本地设备策略将设备判为未准入/未验证/失格，禁止新建、导入、普通写入与最终发布，不表示库存在性为空、会话认证失败或操作已提交；`DEVICE_POLICY_BLOCKED` 只表示已知失陷、关键控制失败或关键条件无可信依据，已先遮盖并撤销授权，不询问口令、不解密、不导出，不表示资料库损坏或操作结果已失败。两者均不得用 `STATE_UNKNOWN` 或 `AUTH_FAILED` 混同。
- 展示层只接收 `SafeError`；底层原始异常必须在适配器边界内转为封闭错误码或固定事件码。不得把异常原文写入日志、崩溃提示、saved state 或剪贴板。

### 2.3 有效期、撤销与重试口径

- **会话级**：`SessionGrant`、`VaultKeyHandle`、不透明内容句柄、视图引用和 `AsyncLease` 在锁/切库/遮盖/轮换重建/退出时全部撤销；重新认证生成新 `SessionEpoch`，旧句柄不因重新认证而恢复。
- **异步结果**：每个异步任务在创建时确定截止单调时刻与最大消费次数；到期、重复、跨库、旧代次、撤销或状态非 `Active` 均返回失败/丢弃，不能更新 UI 或提交。
- **单次操作**：`PickerTicket`、外部单文档授权、提交操作与导出/导入回执均一次性消费；重复回调不产生第二次效果。
- **重试口径**：下文每个契约标明；总原则是：`AUTH_FAILED`/`CONFLICT`/`READ_ONLY`/`UNSUPPORTED_FORMAT` 不自动重试；`RESULT_UNKNOWN` 必须先重读核实、禁止盲重试；`STALE_*`/`LOCKED` 需重新认证/刷新并重新发起；`CANCELLED` 由用户显式重新开始；`LIMIT`/`IO_FAILURE` 需先恢复条件并确认旧状态；`DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED` 不自动重试，不由 A03 自造检测或按证据复评日期自动解除。
- **四轴与核实分级**：设备许可（`DeviceGate`）、库存在性（`VaultPresence`）、会话（`SessionEpoch`/授权/租约）、操作结果（提交/导入/导出/维护结果）分别判定与返回，不得互相推断或抵消；`PRESENCE_ONLY_NO_DECRYPTION` 只读存在性核验不解密、不需口令，不能替代 `CONTENT_VERIFICATION_REQUIRES_REAUTH` 的内容核实。任何 `SAFETY_COVER_AND_REVOKE` 先遮盖并撤销授权，不询问口令、不解密、不导出；`WRITE_BLOCK` 阻止新建、导入、普通写入与最终发布并保全密文。

## 3. 契约总表

| 编号 | 名称 | 最小职责 | 不负责 |
|---|---|---|---|
| `C-K01` | 口令策略边界 | 原始码点长度→NFC→UTF-8 的阶段判定与正式默认 KDF 参数门 | 不派生真实密钥，不保存口令，不实现 KDF |
| `C-K02` | 主密钥包裹边界 | 生成/包裹/解包/改密重包裹与受限密钥句柄 | 不读写文件，不导出裸密钥，不加密业务对象 |
| `C-K03` | 认证对象/索引边界 | AAD 上下文绑定的认证封装/打开、对象/索引绑定与失败关闭 | 不选择对象名/路径，不做存储 I/O，不实现密码库 |
| `C-V01` | 加密库打开/校验/快照 | 创建、打开、完整校验、只读不可变快照 | 不处理 UI 会话状态，不解密到明文临时文件 |
| `C-V02` | 单写提交与结果裁决 | 预期版本提交、锁与提交串行裁决、冲突、未知结果核实 | 不自动合并/覆盖，不直接解释平台路径 |
| `C-V03` | 改密、回收与维护 | 改密、回收/恢复/永久删除/保留期语义、改密确认后撤销旧会话/授权/回调/旧页面（XC-05） | 不承诺撤销旧备份，不创建明文回收目录 |
| `C-V04` | 私有存储原语适配 | 单写租约、不可变对象写入、原子元数据替换、目录同步、未引用清理 | 不向领域暴露路径/FD，不在不支持时回退普通复制 |
| `C-S01` | 会话权威 | 设备许可/库存在性/会话/操作结果四轴分离、状态表、锁定/解锁/切库/重建、先遮盖撤销再清理、提交锁裁决 | 不存业务内容/密钥，不解析库，不自造设备检测 |
| `C-S02` | 隐私遮盖与状态重建适配 | 首帧前遮盖、敏感语义清理、受控口令输入、禁止敏感 saved state | 不以系统标志单独证明安全，不保存内容 |
| `C-S03` | 异步租约与回调门 | 颁发/校验/消费/撤销异步结果租约与时序判定 | 不执行业务任务本身 |
| `C-S04` | 选择器往返边界 | 锁定后出站、票据单次绑定、返回重认证与库/版本复核 | 不持有持久目录授权，不直接写提供方 |
| `C-I01` | RMVAULT1 格式与 KDF 参数门 | 固定格式/版本/默认参数、认证先于解析、限额前置 | 不设计加密算法，不解析未认证流 |
| `C-I02` | 认证后归档清单与限定解析 | 成员白名单/路径/类型/重复/限额/摘要/清单比较 | 不把明文写入暂存，不跳过认证 |
| `C-I03` | 单文档提供方适配 | 单文档授权、读取/新建写入/重开/关闭、撤权/短写/替换/残留状态 | 不支持持久目录或外部工作库，不暴露 URI/FD |
| `C-I04` | 导入新加密库协调 | 独立口令、全成员验证、暂存加密库、最后原子发布、失败无半库、无旧库初始化核实与存在性/内容分级 | 不覆盖/修改原库或源包，不产生明文中间文件，不凭存在性核验宣称内容已验证 |
| `C-I05` | 导出协调与成功判定 | 一致源快照、排除报告、写后读回核验、时间规则门、残留披露、结果到动作白名单、协调层拒绝伪造/越态动作 | 不看“写完”即成功，不比较随机密文，不删除源库，不在未知态重试/覆盖/自动删除 |
| `C-M01` | 原始字节与可编辑投影 | 未改字节保真、受限编辑、未知结构只读/拒绝、回写校验 | 不静默重写/丢字段，不接触未认证流 |
| `C-M02` | 人物身份与内存搜索 | 稳定 PersonId、同名消歧、内存检索、锁后清引用 | 不以显示名当 ID，不持久化搜索历史/索引 |
| `C-M03` | 今天与排程 | 固定时钟、排序、完成、1/3/7/30 天推迟、焦点目标 | 不直接写库，不读取系统时钟 |
| `C-M04` | 内容展示与编辑语义 | 只读内容、既有头像/附件无损、解码门禁、提交前校验 | 不自动重绘/重编码/删元数据，不启用未批准解码 |
| `C-M05` | 回收恢复与版本化变更 | 认证索引回收语义、恢复冲突不覆盖、确认后永久删除、旧版本拒写 | 不创建明文 `.forest-trash`，不自动覆盖同名 |
| `C-U01` | 屏态、焦点与双语最小契约 | 加载/空/内容/错误/冲突/阻塞状态、逻辑焦点、zh/en、可访问性约束 | 不持有底层能力/密钥/路径，不生成不可达状态 |
| `C-U02` | 锁屏样板 | 首帧仅 Forest/口令/明确主操作、错误无认证细节、焦点与双语 | 不显示人名/搜索/背景残影 |
| `C-U03` | 今天与人物样板 | 列表/详情/搜索/同名消歧/编辑入口/焦点/空错态/双语 | 不跨库串人，不在锁后保留旧节点 |
| `C-U04` | 编辑与回收屏 | 未保存离开保存/放弃/取消、意外锁定无对话框、冲突、回收确认 | 不写明文草稿，不允许未解决编辑打开选择器 |
| `C-U05` | 导出（及导入）样板 | 顺序范围/排除/目标/口令风险/核验结果、残留与云留存提示、失败/未知/阻塞态、结果白名单动作与安全标签 | 不在未通过核验时显示成功，不隐藏跳过/残留，不显示未授权动作或原始文件名 |

## 4. K 线契约

### C-K01 口令策略边界（PassphrasePolicy）

- **所有者/实现/调用方**：A03 所有接口；K01 实现；调用方 K02、V03、I01、I04、I05、S01、U 用例层。
- **签名（语言无关）**：

```text
enum UnicodePolicyStage { RAW_CODE_POINTS, NFC, UTF8 }
enum PassphrasePolicyResult {
  LENGTH_PASSED(readyForDerivationBoundary: true)
  TOO_SHORT_SKIPPED_BEFORE_NFC
}
record FormalKdfPolicy(memoryKib: 262144, iterations: 3, lanes: 4, derivedKeyBytes: 32)
port PassphrasePolicy {
  checkLengthAndStage(raw: EphemeralSecretHandle): PassphrasePolicyResult
  acceptsFormalExchangeParams(params: UntrustedParamView): FormalKdfVerdict
}
// UntrustedParamView 只含外部头中的版本/算法标识与数值字段；不暴露或返回 salt/nonce/密钥。
// FormalKdfVerdict = ACCEPT_FORMAL_DEFAULTS | UNSUPPORTED_FORMAT | LIMIT_BEFORE_DERIVATION
```

- **前置/后置与状态变化**：`checkLengthAndStage` 只按原始 Unicode 码点数判 `<12`；原始不足 12 立即拒绝，不执行 NFC/UTF-8/派生；原始达到 12 后按 NFC→UTF-8 顺序进入后续边界（不在 NFC 后二次检查长度、不 trim/截断/补齐、不按 UTF-16 单元计数）。纯判定不改持久状态。`acceptsFormalExchangeParams` 在 Argon2id 分配/派生前判定：仅接受 `RMVAULT1` v1 正式默认 `262144 KiB / 3 / 4 / 32 字节`；其他组合（含更低或更高）一律拒绝，绝不降参/换算法。测试替身只返回阶段结论/固定参数标签，不返回规范化文本或派生值，不执行真实 KDF。
- **有效期/撤销**：输入 `EphemeralSecretHandle` 在检查完成、失败或取消后立即失效，不跨操作复用；错误不携带原始码点数/规范化结果/口令片段。
- **失败与重试**：`TOO_SHORT_SKIPPED_BEFORE_NFC` → UI `PASSPHRASE_TOO_SHORT`，用户修改后可重试；`UNSUPPORTED_FORMAT`/`LIMIT_BEFORE_DERIVATION` 不自动重试；不输出“NFC 后剩余码点数”等认证细节。低内存只返回 `LIMIT`，禁止降参。
- **证据与依赖**：SP-001、SP-005、SP-011；TC-001、TC-003、TC-005；Linux `_passphrase_bytes` 顺序与 KDF 常量仅作基线（未运行）。依赖 F01 向量（不在当前输入范围）与 A02 决策 D-001。

### C-K02 主密钥包裹边界（KeyEnvelope）

- **所有者/实现/调用方**：A03；K02 实现（依赖 K01 与仅内部使用的成熟密码库适配器）；调用方 V01、V03、I01（导出仅为交换密钥语义，不把私库主密钥交给 I）。
- **签名**：

```text
enum KeyWrapOutcome {
  WRAPPED(sealedKeyHandle: opaque, publicHeaderView: OpaqueHeaderRef)
  UNWRAPPED(key: VaultKeyHandle)
  AUTH_FAILED
  LIMIT | UNSUPPORTED_FORMAT | CANCELLED
}
port KeyEnvelope {
  createRandomMasterKey(): VaultKeyHandle                    // 仅内部生成，永不导出
  wrapNew(secret: EphemeralSecretHandle): KeyWrapOutcome    // 新随机盐/nonce；返回包装句柄
  unwrap(header: OpaqueHeaderRef, secret: EphemeralSecretHandle): KeyWrapOutcome
  rewrapSameKey(key: VaultKeyHandle, currentSecret: EphemeralSecretHandle, newSecret: EphemeralSecretHandle): KeyWrapOutcome
  revoke(key: VaultKeyHandle): Unit
}
```

- **前置/后置与状态变化**：`createRandomMasterKey` 只产生受控句柄；`wrapNew` 生成新随机包裹材料；`unwrap` 校验包裹头/标签/盐后只返回绑定会话代次的 `VaultKeyHandle`，错误口令、盐/标签/头篡改统一 `AUTH_FAILED`，无部分密钥；`rewrapSameKey` 先验证当前口令，再用同一主密钥以新口令重包裹，绝不更换主密钥或导出它。调用后输入口令句柄按 K01 失效。
- **有效期/撤销**：`VaultKeyHandle` 仅存活于当前会话代次与所属 V；锁、切库、退出、会话撤销或适配器失败时立即撤销；不序列化、不打印、不进入 UI/日志/领域记录；重新认证产生新句柄，旧句柄仍失效。
- **失败与重试**：`AUTH_FAILED` 不自动重试且不区分错口令/标签坏；`LIMIT` 不降参；`UNSUPPORTED_FORMAT` 不重试；`CANCELLED` 用户重开流程。旧备份仍可被旧口令解密的披露由 V03/U 承担。
- **证据与依赖**：SP-006、SP-008、SP-009、SP-010；TC-004、TC-005、TC-006；Linux `encrypted._wrap/_unwrap/_derive` 基线；A03 不实现密码算法、随机源或存储。

### C-K03 认证对象/索引边界（AuthenticatedData）

- **所有者/实现/调用方**：A03；K03 实现；调用方 V01、V02、V03。输入/输出中的密文/对象 ID 只在 K/V 适配边界内使用，不进入 U/日志/通用领域模型。
- **签名**：

```text
enum AuthContext {
  WRAP_KEY
  INDEX(originalHeader: OpaqueHeaderRef)
  OBJECT(objectId: OpaqueObjectId)
}
enum SealOpenOutcome { SEALED(sealed: OpaqueSealedBlob) | OPENED(plaintext: RestrictedMemoryBlob) | AUTH_FAILED | LIMIT }
port AuthenticatedData {
  seal(key: VaultKeyHandle, context: AuthContext, plain: RestrictedMemoryBlob, limit: ByteLimit): SealOpenOutcome
  open(key: VaultKeyHandle, context: AuthContext, sealed: OpaqueSealedBlob, limit: ByteLimit): SealOpenOutcome
  validateIndexShape(plain: RestrictedMemoryBlob, limit: ByteLimit): IndexShapeVerdict
}
// RestrictedMemoryBlob 仅内存、会话内、不可序列化/打印；IndexShapeVerdict 只返回合法或封闭错误，不回传内容。
```

- **前置/后置与状态变化**：每次封装使用独立随机 nonce；AAD 上下文必须逐字节绑定 `ForestPrivate01` 的 key/index+原头/对象 ID 语义，禁止跨对象/跨用途替换与旧头重放；索引上限 32 MiB；`validateIndexShape` 只接受白名单逻辑路径、合法对象 ID 与保留期。`open` 认证成功前不得向解析器/领域层交付任何字节；任何认证/形状失败失败关闭且无部分明文。
- **有效期/撤销**：`VaultKeyHandle` 撤销后 `seal/open` 一律 `LOCKED`；密文/对象 ID 只在对应库快照有效；锁后旧快照不可读取/导出。
- **失败与重试**：认证/标签/AAD/旧头/对象互换 → `AUTH_FAILED`（不区分细节、不自动重试）；超限 → `LIMIT`；形状/版本不支持 → `UNSUPPORTED_FORMAT`；内存/对象缺失由 V 层在已认证索引后映射为封闭错误且不返回部分明文。
- **证据与依赖**：SP-002、SP-007、SP-008、SP-027、SP-029；TC-002、TC-004、TC-005、TC-010、TC-033；依赖 F01 私库/包向量（不在当前输入范围）；不实现密码算法或解析器。

## 5. V 线契约

### C-V01 加密库打开、校验与不可变快照（VaultRead）

- **所有者/实现/调用方**：A03；V01 实现；调用方 S01（认证后获取库句柄）、M02–M05（只读视图/基版本）、I02/I04/I05（快照/导出源）、U 用例层（经 M）。
- **签名**：

```text
sealed CreateOutcome { CREATED(vaultId: VaultId, version: VaultVersion) | FAILED(error: SafeError) | UNKNOWN(receipt: OpId) }
sealed OpenOutcome {
  OPENED(handle: VaultSessionHandle) | FAILED(error: SafeError)
}
sealed VaultSessionHandle  // 不透明：绑定 VaultId + SessionEpoch；内部持有 VaultKeyHandle 与已认证索引
record VaultSnapshot(
  vaultId: VaultId,
  version: VaultVersion,
  entries: List<LogicalEntryMeta>,      // 逻辑 ID/类型/长度/摘要/必要业务时间；无物理路径/密钥
  snapshotDigest: OpaqueSnapshotRef
)
port VaultRead {
  createNew(vaultId: VaultId, secret: EphemeralSecretHandle, limits: VaultLimits): CreateOutcome
  openAndValidate(vaultId: VaultId, secret: EphemeralSecretHandle, session: SessionBinding): OpenOutcome
  snapshot(handle: VaultSessionHandle, expectedVersion: VaultVersion?): SnapshotOutcome
  readRaw(handle: VaultSessionHandle, contentId: ContentId, limit: ByteLimit): RawReadOutcome
  validateAll(handle: VaultSessionHandle): ValidationOutcome
  close(handle: VaultSessionHandle): Unit
}
```

- **前置/后置与状态变化**：`createNew` 仅创建新的 ForestPrivate01 加密库，首次无库新建只由 C-S01 在设备门为 `ALLOW`、确认无库且当前 `NoVaultPresenceProof`/初始化代次有效后调用，V01 不自行把未知当空库、不以可空授权绕过；全部对象/索引认证写入并原子发布后才返回 `CREATED`，失败不产生可见半库；`openAndValidate` 必须完成包裹解包、索引认证/结构/白名单校验、缺对象/损坏对象与引用快照校验，全部通过才返回句柄，否则失败关闭且无部分人物可见；打开/恢复前由 C-S01 独立核对设备门与存在性：`SAFETY_COVER_AND_REVOKE` 不询问口令、不解密、不返回库内容，`WRITE_BLOCK` 不授予写权限且不改密文；`snapshot` 返回不可变一致快照并绑定 `VaultVersion`/`snapshotDigest`；`readRaw` 只读取指定逻辑项并校验对象认证/长度；`close` 撤销句柄并释放引用。读取/校验不改数据；不写明文临时文件；设备许可、库存在性、会话与打开/校验操作结果分别返回，不互相推断。
- **有效期/撤销**：`VaultSessionHandle` 绑定单一 `SessionEpoch`，锁/切库/重建/关闭即撤销；`VaultSnapshot` 可作为会话内只读快照，锁后不得再呈现或导出；旧句柄/旧快照调用失败 `LOCKED`/`STALE_SESSION`。
- **失败与重试**：`AUTH_FAILED`（错口令/包裹或对象认证失败）、`UNSUPPORTED_FORMAT`（不支持的库格式/索引结构）、`LIMIT`（超大小/资源）、`NOT_FOUND`（已认证索引引用缺失，绝不半开）、`IO_FAILURE`（提交前读取失败）、`CANCELLED`、`LOCKED`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；均不自动重试，需用户重新发起；创建/打开结果未知时按 `C-V02` 的核实口径处理，不盲重试；设备安全门与封锁不因证据复评日期自动改变。
- **证据与依赖**：SP-008、SP-021、SP-022、SP-027、SP-029、SP-033、SP-035；TC-005、TC-010、TC-011、TC-015；依赖 C-K02、C-K03、C-V04 与 F01 向量（不在当前输入范围）。

### C-V02 单写提交与结果裁决（VaultCommit）

- **所有者/实现/调用方**：A03；V02 实现；调用方 M04、M05、V03、I04、I05、S01 的提交串行裁决。
- **签名**：

```text
record CommitRequest(
  grant: SessionGrant,
  vaultId: VaultId,
  expectedVersion: VaultVersion,
  mutation: AuthenticatedMutation,     // 领域/维护层产生；无路径、密钥、原始异常
  operationId: OpId
)
sealed CommitOutcome {
  COMMITTED(newVersion: VaultVersion, receipt: CommitReceipt)
  NOT_COMMITTED(error: SafeError, orphanCiphertextPossible: Boolean)
  OUTCOME_UNKNOWN(receiptHint: CommitReconcileHandle, orphanCiphertextPossible: Boolean)
}
sealed ReconcileOutcome {
  RECONCILED_COMMITTED(newVersion: VaultVersion)
  RECONCILED_NOT_COMMITTED(currentVersion: VaultVersion)
  RECONCILED_CONFLICT(remoteVersion: VaultVersion)
  RECONCILED_INCONCLUSIVE
  RECONCILED_LOCKED
}
port VaultCommit {
  commit(request: CommitRequest): CommitOutcome
  reconcile(handle: CommitReconcileHandle, freshGrant: SessionGrant): ReconcileOutcome // 非空已有会话授权；锁后须先重新认证，禁止可空授权绕过
}
```

- **前置/后置与状态变化（单写与校验点）**：
  1. `commit` 必须取得单写/提交串行门；在提交点**重新校验**各轴且不得互相抵消：设备门来自 S01 权威本地策略（普通提交须 `ALLOW`；`SAFETY_COVER_AND_REVOKE` 先遮盖并撤销、无口令/解密/导出；`WRITE_BLOCK` 返回 `NOT_COMMITTED(DEVICE_NOT_ADMITTED)` 且密文不变）、当前会话 `Active`、`SessionGrant` 未撤销、`SessionEpoch` 与 `VaultId` 匹配、存在性/库绑定与磁盘当前已提交版本等于 `expectedVersion`、库/索引未被并发修改。校验由 V02 与 S01 在同一串行裁决中完成；UI 的前置检查或调用方传入的设备标签不能替代。设备策略输入只接受明确批准本地状态，不由 APK 自造检测或证据复评日期推导。
  2. 先写入不可变随机密文对象并同步，再同目录原子替换/新增认证元数据并同步目录；索引绝不引用半写对象。全部持久化完成才返回 `COMMITTED`。
  3. 提交点之前任何失败返回 `NOT_COMMITTED`，旧完整版本保留；若已写入对象但未更新索引，最多留未引用密文（`orphanCiphertextPossible=true`），不得称提交成功。
  4. 元数据原子替换后同步失败、回执丢失、进程中断等无法确认持久化结果时返回 `OUTCOME_UNKNOWN`；**必须先重读/重开核实**，禁止盲重试、覆盖或删除。`reconcile` 只依据新读取的完整状态判定：已含新版本→`RECONCILED_COMMITTED`；仍为旧版本→`RECONCILED_NOT_COMMITTED`；出现其他并存版本→`RECONCILED_CONFLICT`；无法确认→`RECONCILED_INCONCLUSIVE`；锁后先要求重新认证。未知结果不解除遮盖；会话已锁/失效时保持遮盖与锁定，锁定失效的回执不可复用；已确认提交的持久事实不因后续锁定、取消、设备门变化或改密回退/删除。
  5. 改密确认提交（`COMMITTED`）后，旧 `SessionGrant`/旧会话不得再提交或读取新元数据，必须按 C-S01 以 `LockReason.PASSPHRASE_CHANGED` 撤销旧代次并由新口令重新认证；结果未知时禁止凭错误或失败回调推断未提交。
- **提交结果表**：

| 结果 | 磁盘事实（提交点前后） | 旧版本/双份 | 是否可重试 | UI/领域可见性 |
|---|---|---|---|---|
| 提交前失败 `NOT_COMMITTED` | 未替换元数据；旧版完整 | 旧版保留；最多未引用密文 | 修正冲突/重新认证/容量后显式重试；不自动 | 失败安全提示；无新版本；旧内容仍为已提交版本 |
| 提交已确认 `COMMITTED` | 元数据已原子替换且目录同步完成；新版本完整 | 新版本为当前；旧版仅可能作为历史/未引用对象 | 不重复提交；旧基版本再提交会冲突 | 若会话仍 Active 可按新版本展示确认；若已锁则锁后不呈现旧结果 |
| 提交结果未知 `OUTCOME_UNKNOWN` | 可能旧版完整，也可能新版完整；不可假设 | 原库保留；不删除无法确认的对象 | 禁止盲重试；先重读核实，再决定是否用户显式重试 | 只显示“结果待核实”；不报成功/不报已失败定论；锁后仍不显示旧结果 |

- **锁与提交相撞的两种顺序**（锁与提交共用同一串行裁决点）：

| 顺序 | 串行裁决事实 | 持久结果 | 会话/可见结果 |
|---|---|---|---|
| 锁先发生 | 先执行遮盖+撤销 `SessionEpoch`/租约；提交在提交点重新校验失败 | 元数据未替换；旧版本完整；已预写的不可变对象最多为未引用密文 | 进入 Locked/Revoking；旧提交无权发布；旧回调/结果迟到不显示；需重新认证后重新发起 |
| 提交先发生 | 提交先通过重新校验并完成元数据原子替换+同步（或进入可判定的未知边界） | 若已确认则新版本为持久事实；若同步阶段不确定则按 `OUTCOME_UNKNOWN` 重读核实 | 随后的锁立即遮盖并撤销会话，**不呈现旧会话的成功/内容**；重新认证后读到新版本，不重复提交；未知结果在重新认证后核实 |

- **有效期/撤销与幂等**：`CommitRequest.grant` 仅在对应 `SessionEpoch`/`VaultId` 的 Active 会话及单次操作内有效；锁/切库/重建立即撤销，旧 grant/旧提交回执不因重新认证恢复。`COMMITTED` 为一次性事实，不重复提交；`CommitReconcileHandle` 仅用于该次未知结果核实，不进入 UI/日志/可序列化状态；`reconcile` 必须传入非空有效 `freshGrant`，锁后须先重新认证产生新会话，**禁止用可空授权绕过**；核实只重读不重放写请求/不消费回执直到结论明确，失效后走安全重读路径而非盲重试。
- **冲突**：并发写/外部修改/旧版本提交返回 `NOT_COMMITTED(CONFLICT)`（`RECONCILED_CONFLICT` 同理），保留既有已提交版本与待人工核对内容，不自动合并或覆盖；不把会话锁后的旧写包成普通冲突成功。
- **失败与重试**：`CONFLICT`/`READ_ONLY`/`UNSUPPORTED_FORMAT`/`LIMIT`/`IO_FAILURE`/`CANCELLED`/`LOCKED`/`STALE_SESSION`/`STALE_VERSION`/`DEVICE_NOT_ADMITTED` 作为 `NOT_COMMITTED` 原因；`DEVICE_POLICY_BLOCKED` 先遮盖撤销，不询问口令/不解密/不导出；`OUTCOME_UNKNOWN` 只能 `reconcile`（非空有效会话授权；锁后先重认证；`PRESENCE_ONLY_NO_DECRYPTION` 不替代内容核实）；`COMMITTED` 不重试。未知结果与“锁后不可呈现”分离：已持久化事实由后续重新认证读取确认，不能因锁屏把已提交事实从磁盘抹去或再提交一次；回执随进程丢失后不可复用，按安全重读路径只读确认，不靠持久化口令/URI/路径，不盲重试/覆盖/删除。
- **证据与依赖**：SP-022、SP-023、SP-028、SP-035、SP-075；TC-011、TC-017、TC-018、TC-012；依赖 C-V01/C-V04、C-S01、C-K03。

### C-V03 改密、回收与维护（VaultMaintenance）

- **所有者/实现/调用方**：A03；V03 实现（与 V02 提交边界、U06 协作）；调用方 U01/U05/U06、M05、S01。
- **签名**：

```text
enum RetentionDays { D7, D30, D90, PERMANENT }
sealed MaintenanceOutcome { COMMITTED(newVersion: VaultVersion) | NOT_COMMITTED(error) | OUTCOME_UNKNOWN(receiptHint) }
sealed RecoverOutcome { RECOVERED(newVersion: VaultVersion) | CONFLICT(existingPersonId: PersonId) | NOT_COMMITTED(error) | OUTCOME_UNKNOWN(receiptHint) }
record ExplicitConfirm(token: UserConfirmToken) // 仅由明确的用户动作产生，不可默认/伪造复用
port VaultMaintenance {
  changePassphrase(grant: SessionGrant, expectedVersion: VaultVersion, current: EphemeralSecretHandle, next: EphemeralSecretHandle): MaintenanceOutcome
  trash(grant: SessionGrant, expectedVersion: VaultVersion, personId: PersonId): MaintenanceOutcome
  recover(grant: SessionGrant, expectedVersion: VaultVersion, trashItemId: TrashItemId): RecoverOutcome
  purge(grant: SessionGrant, expectedVersion: VaultVersion, trashItemId: TrashItemId, confirm: ExplicitConfirm): MaintenanceOutcome
  listTrash(snapshot: VaultSnapshot, lease: AsyncLease): TrashListView
  retentionDays(): Set<RetentionDays> // {7,30,90,0(永久)}
}
```

- **改密前置/后置**：先验证当前口令与 K01 新口令；设备门须 `ALLOW`，`SAFETY_COVER_AND_REVOKE` 先遮盖撤销且不询问口令/不解密/不导出，`WRITE_BLOCK` 返回 `DEVICE_NOT_ADMITTED` 不修改密文。用同一随机主密钥以新口令重新包裹并重认证索引；`.enc` 对象字节保持不变；元数据原子替换+同步，最终提交点复核会话/版本/设备门，结果按 `C-V02` 三态与锁裁决。中断后重开只能见完整旧版或完整新版，不能半写元数据/产生明文/改坏对象。**XC-05 改密提交后会话失效**：一旦 `changePassphrase` 确认 `COMMITTED`，立即按 C-S01 先遮盖并撤销旧 `SessionEpoch`、全部旧 `SessionGrant`/授权、异步租约/回调、旧页面与旧语义节点；旧会话不得继续读取、提交、导出或显示成功，必须重新以新口令认证取得新代次。结果 `OUTCOME_UNKNOWN` 时先只读核实，禁止凭错误/失败回调推断未提交；锁定/切库/重建后旧回执失效不可复用；确认已提交后才完成旧会话撤销与重新认证，未能确认则保持遮盖/未知并保留证据。**旧备份、旧导出、旧元数据仍可能用旧口令解密；改密不撤销旧备份**。UI 必须明确披露该事实；怀疑主密钥/旧口令泄露时仅提供另建新密钥库迁移路径，不宣称改密撤销旧副本。
- **回收/恢复/永久删除**：
  - 回收是认证索引中的逻辑映射（保持同一密文对象），磁盘不创建明文 `.forest-trash` 目录；回收后活跃视图移除、回收列表可见，导出排除。
  - 恢复前必须对源对象重新认证；若活跃路径/同名人物已存在，返回 `CONFLICT(existingPersonId)`，保留现有条目与回收条目，**不覆盖**；解决冲突需人工显式处理，不自动合并。
  - 永久删除只在 `ExplicitConfirm` 与归属校验后执行，删除对象及经确认无其他引用的头像，不宣称介质级擦除；取消/未确认不删除。
  - 保留期为 7/30/90/0（永久）；到期清理与永久删除走同一认证/提交边界，不静默删除活跃内容。
- **有效期/撤销**：所有写操作需要 Active `SessionGrant`、有效设备门 `ALLOW` 与预期版本；锁后不可调用；认证/输入口令句柄用后失效；旧会话锁后不可用旧快照读取/导出；改密确认提交后旧会话/授权/租约/回调/旧页面全部立即失效，旧口令与旧会话不因重新认证或旧页面工作而恢复；旧备份副本风险保留且不得宣称已撤销。
- **失败与重试**：错误口令/标签失败 `AUTH_FAILED`；新口令太短 `PASSPHRASE_TOO_SHORT`；恢复重名/版本变化 `CONFLICT`/`STALE_VERSION`；无权限/锁定/过期 `LOCKED`/`STALE_SESSION`；设备门 `DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED`；资源/存储 `LIMIT`/`IO_FAILURE`；提交/改密中断 `OUTCOME_UNKNOWN` 必须只读重读核实，禁止凭错误推断未提交、禁止盲重试/覆盖/删除；锁定失效回执不可复用；错误均不泄露路径/对象 ID/原始异常。
- **证据与依赖**：SP-009、SP-028、SP-029、SP-030、SP-031（仅继承不覆盖/失败关闭原则，不移植 Linux 明文回收机制）、SP-002/008；TC-006、TC-011、TC-013；依赖 C-V02、C-K02、C-K03。

### C-V04 私有存储原语适配（VaultStorageAdapter）

- **所有者/实现/调用方**：A03 定义；V01/V02/V03 与平台实现任务落地（S01 支持）；仅 V 内部调用。
- **签名**：

```text
sealed WriteSyncOutcome { SYNCED | NOT_WRITTEN | WRITTEN_SYNC_CONFIRMED | WRITTEN_SYNC_UNKNOWN }
sealed SwapSyncOutcome { NOT_SWAPPED | SWAPPED_CONFIRMED | SWAPPED_SYNC_UNKNOWN }
port VaultStorageAdapter {
  acquireSingleWriter(vaultId: VaultId): WriterLeaseOutcome
  readMeta(vaultId: VaultId, limit: ByteLimit): OpaqueMetaReadOutcome
  writeImmutableObject(vaultId: VaultId, objectId: OpaqueObjectId, source: CipherWriteSource, expectedAbsent: true): WriteSyncOutcome
  replaceMetaAtomic(vaultId: VaultId, expectedBaseline: OpaqueMetaRef, newMeta: CipherWriteSource): SwapSyncOutcome
  syncDirectory(vaultId: VaultId): SyncOutcome
  deleteVerifiedUnreferenced(vaultId: VaultId, objectId: OpaqueObjectId, proof: UnreferencedProof): DeleteOutcome
  close(lease: WriterLease): Unit
}
```

- **前置/后置与状态变化**：仅操作应用私有、凭据加密区的密文库；`vaultId` 由适配器内部解析，领域永不接收真实路径/文件名/FD。单写租约独占；不可变对象写入并同步；元数据替换必须原子且随后目录同步；只有完整确认才可映射 `SWAPPED_CONFIRMED`；同步不确定映射 `SWAPPED_SYNC_UNKNOWN`，交由 C-V02 进入 `OUTCOME_UNKNOWN`。删除仅接受经 V 认证引用计数证明为未引用的密文，不得误删已提交对象。
- **平台限制**：不能提供原子替换/不覆盖创建/目录持久化/独占锁时返回 `UNSUPPORTED_FORMAT`（或平台排除），**不得以普通复制+改名/覆盖回退**；设备/文件系统不支持时按 A02 以 `DEVICE_BLOCKER` 排除路径或设备，具体真机验证留到后续 Q/V 任务。
- **有效期/撤销**：`WriterLease` 与 `VaultStorageHandle` 仅在单次写入/会话操作期间有效；提交结束、失败、取消、锁或关闭即释放；`UnreferencedProof` 一次性且不可由领域伪造；旧租约/旧句柄调用失败 `LOCKED`/`STALE_SESSION`。
- **失败与重试**：`LIMIT`/`IO_FAILURE`/`UNSUPPORTED_FORMAT`/`LOCKED`；任何替换后同步不确定必须走 C-V02 重读核实，不盲重试；旧备份/整库回滚不在本契约防护范围，不得宣称解决。
- **证据与依赖**：SP-022、SP-028、SP-035、SP-080；TC-011、TC-020；依赖平台适配器与后续真机故障注入。

## 6. S 线契约

### C-S01 会话权威（SessionAuthority）

- **所有者/实现/调用方**：A03；S02 实现（S03/S01 协作）；调用方 U01–U06、M02–M05、I04/I05、V02/V03 的授权点、J。
- **签名**：

```text
enum LockReason { MANUAL, SCREEN_OFF, BACKGROUND, IDLE_TIMEOUT, LIBRARY_SWITCH, ROTATION_RECREATION, PROCESS_RECREATION, PICKER_OUTBOUND, CLOSE, DEVICE_POLICY, PASSPHRASE_CHANGED }
record SessionBinding(epoch: SessionEpoch, vaultId: VaultId, grant: SessionGrant)

// 设备许可轴：仅由明确批准的本地状态提供，不来自网络、硬件证明、root/模拟器/调试自造检测或日期推导。
enum DeviceGate { ALLOW, WRITE_BLOCK, SAFETY_COVER_AND_REVOKE }
enum DevicePolicySource { APPROVED_LOCAL_STATE, PENDING_DISTRIBUTION_OR_LAB, UNAVAILABLE }
record DevicePolicyInput(gate: DeviceGate, source: DevicePolicySource)
// 优先级：SAFETY_COVER_AND_REVOKE 高于 WRITE_BLOCK；任何已知失陷、关键控制失败或关键条件无可信依据必须先安全遮盖，不得降格为 WRITE_BLOCK。
// 仅存在写入限制且无已知失陷/关键控制失败/关键可信依据缺失时为单独 WRITE_BLOCK（未准入/未验证/失格）；写限制不等同已知失陷，不虚构检测。
// 单独 WRITE_BLOCK：首版正常 UI 暂停业务入口、保全密文，禁止新建、导入、普通写入、改密与发布；不凭该状态新授予解密、普通浏览、导出或迁移权限。
// source != APPROVED_LOCAL_STATE 时 gate=ALLOW 无效（待定来源不授予 ALLOW）；状态来源保持未决；无法在 APK 证明的条件交分发和实验室，不新增检测器。
// 行政到期、证据复评日期、系统/业务日期不自动触发/解除设备门或安全状态；恢复为 ALLOW 后不恢复旧授权，须重新评估库状态并重新认证。
// 受控恢复方案仍待独立批准；本契约只定义其待批边界，不将其写成已批准能力。
sealed DeviceGateTransition {
  UNCHANGED(gate: DeviceGate)
  WRITE_AUTHORITY_REVOKED(gate: DeviceGate)             // 先暂停业务入口、撤销写授权/写租约，密文保全
  SAFETY_COVERED_AND_REVOKED(gate: DeviceGate)          // 安全优先：先遮盖并撤销全部会话/授权/租约/回调
}

enum VaultPresence { CONFIRMED_NO_VAULT, LOCKED_VAULT_PRESENT, VAULT_STATE_UNKNOWN }
enum PresenceUnknownReason { REGISTRY_CORRUPT, REGISTRY_READ_FAILED, CREDENTIAL_AREA_UNAVAILABLE, DEVICE_LOCKED_CREDENTIALS, OTHER_UNCERTAIN }
sealed PresenceProbeResult {
  CONFIRMED_NO_VAULT(proof: NoVaultPresenceProof, initializationEpoch: InitializationEpoch)
  LOCKED_VAULT_PRESENT(vaultIds: Set<VaultId>)       // 仅表示存在锁定库；不读取库内内容
  UNKNOWN(error: SafeError(STATE_UNKNOWN), internalReason: PresenceUnknownReason) // 内部原因不显示给 UI
}
record LockedView(deviceGate: DeviceGate, presence: VaultPresence, note: LocalizedText, primary: LockPrimaryAction) // 仅锁屏最小字段，无业务内容；设备许可与存在性分开
port VaultPresenceProbe {
  probe(currentInitializationEpoch: InitializationEpoch): PresenceProbeResult
}
port SessionAuthority {
  coldStart(): LockedView                             // 首帧先遮盖，再按设备门/存在性分别探测；不读库内容、不在安全门阻断时询问口令
  applyDevicePolicy(input: DevicePolicyInput): DeviceGateTransition // 独立判定设备许可；安全门先于存在性/会话/操作结果
  deviceGate(): DeviceGate
  probePresence(currentInitializationEpoch: InitializationEpoch): PresenceProbeResult
  beginUnlock(vaultId: VaultId, secret: EphemeralSecretHandle): AuthAttemptOutcome // 仅设备门 ALLOW（非 SAFETY/WRITE_BLOCK 暂停）且 LOCKED_VAULT_PRESENT；重新认证须新绑定
  beginCreate(vaultId: VaultId, secret: EphemeralSecretHandle, proof: NoVaultPresenceProof): CreateAttemptOutcome // 仅设备门 ALLOW 且 CONFIRMED_NO_VAULT
  activeBinding(): SessionBinding?                     // 仅 Active 返回；其他状态 null
  issueGrant(purpose: GrantPurpose, expectedVersion: VaultVersion?): SessionGrant
  validateAtCommitPoint(grant: SessionGrant, vaultId: VaultId, version: VaultVersion): GrantVerdict // 同时核对设备门/会话/存在性绑定/版本
  lock(reason: LockReason): LockTransition
  switchVault(nextVaultIn: PickedVaultRef, reason: LIBRARY_SWITCH): LockTransition
  onIdleTick(nowMonotonic: Tick): LockTransition | Idle
  onLifecycle(event: LifecycleSignal): LockTransition
}
```

- **存在性判定与三锁态**：`probe` 只读取资料库登记表/凭据加密区可用性，不读取库内内容；只有登记表可读、凭据加密区可用、无任何已登记库且无损坏/不确定性时才能返回 `CONFIRMED_NO_VAULT` 并派生一次性 `NoVaultPresenceProof`（绑定当前 `InitializationEpoch`、短期有效、可撤销）。登记表损坏、登记表读取失败、凭据加密区不可用/未解锁（如 BFU）、其他无法确认状态一律返回 `UNKNOWN` → UI `STATE_UNKNOWN`；**不得**把未知、损坏、未解锁的凭据区或读取失败当成空库。旋转/进程重建/冷启动产生新 `InitializationEpoch`，旧 proof/ticket 全部失效。
- **设备许可轴（独立于存在性/会话/结果）**：`DevicePolicyInput` 只使用明确批准的本地状态来源（`APPROVED_LOCAL_STATE`）；禁止由 A03/APK 自造 root、模拟器、调试、硬件证明或网络检测来补足，也无法把“证不出问题”当成已验证。无法在 APK 证明的条件交由分发与实验室，来源保持 `PENDING_DISTRIBUTION_OR_LAB`/未决，**待定来源不授予 `ALLOW`**；只能以封闭状态阻断/待定呈现。**优先级**：任何已知失陷、关键控制失败或关键条件无可信依据必须先进入 `SAFETY_COVER_AND_REVOKE`（即使同时存在未准入/未验证/失格等写入限制，也不得降格为 `WRITE_BLOCK`），先执行遮盖+撤销 `SessionEpoch`/grant/租约/回调，不询问口令、不解密、不导出；未准入、未验证、失格且无上述安全遮盖证据时为单独 `WRITE_BLOCK`，**首版正常 UI 暂停业务入口**、保全全部密文并禁止新建、导入、普通写入、改密与最终发布，不凭该状态新授予解密、普通浏览、导出或迁移权限，不自动删除/覆盖/改写。区分写入限制与已知失陷，不虚构检测。`source != APPROVED_LOCAL_STATE` 不得新建、导入、普通写入、改密或发布；证据复评日期、行政到期、系统日期或业务日期不自动触发/解除设备门、安全状态或定时锁。设备门恢复为 `ALLOW` 只来自明确批准的本地状态更新，且**恢复资格后不恢复旧会话、旧授权、旧页面或旧回调**，必须重新评估库存在性/状态并以新认证建立新绑定；受控恢复方案仍待独立批准，本契约不提前授予特权恢复路径。
- **四轴分离（锁定、初始化、选择器返回、最终提交、恢复/核实共同遵守）**：①设备许可 `DeviceGate`（输入来源与安全门）；②库存在性 `VaultPresence`（空/有库/未知及 proof）；③会话 `SessionBinding`（Active、`SessionEpoch`、grant、租约、版本）；④操作结果（提交/导入/导出/维护/核实结论：已提交、未提交、未知、失效）。四轴分别判定、分别返回封闭结果，不得互相推断或抵消：`CONFIRMED_NO_VAULT` 不等于设备准入或许可新建/导入/写入；`Active` 会话不抵消 `WRITE_BLOCK`/`SAFETY`；`LOCKED`/锁屏不把已持久化提交事实改写为未提交；未知结果不因锁定变成失败或成功且保持遮盖/锁定；`PRESENCE_ONLY_NO_DECRYPTION` 存在性核验不等于须重认证的 `CONTENT_VERIFICATION_REQUIRES_REAUTH`。锁定、初始化、选择器返回、最终提交与恢复/核实入口都必须先核对设备门与来源，再分别核对存在性与会话/操作结果；`SAFETY` 不进入口令/解密/导出路径，`WRITE_BLOCK` 不签发写授权或初始化新建/导入许可。
- **会话状态表**：

| 状态 | 是否遮盖 | 有效授权/内容可读性 | 允许事件与迁移 | 禁止 |
|---|---|---|---|---|
| `DeviceSafetyBlocked`（叠加设备许可门，优先于写阻断，非库存在性状态） | 是，先遮盖并撤销全部会话/授权/租约/回调 | 无有效 grant/租约；不询问口令、不解密、不导出、不读库内容/旧节点；不显示旧结果/旧动作 | 保持安全遮盖；仅安全退出或等待明确批准的本地设备策略更新（无 APK 自造检测/行政到期或证据日期自动恢复）；存在性/会话/操作结果分别保留；恢复资格后重新评估并认证 | 显示口令输入/解锁/建库/导入；解密/导出/清空或改写密文；把安全门误报成空库、认证失败或操作失败；由旧回调解除遮盖；以写限制降格安全门 |
| `DeviceWriteBlocked`（单独写限制叠加门，不替代锁/存在性态） | 首版正常 UI 暂停业务入口并遮盖既有业务页面，不因写阻断解除遮盖 | 无写授权/写租约/初始化新建或导入许可；首版不凭该状态新授予解密、普通浏览、导出或迁移权限；密文保全 | 保持或重评设备策略；仅等待批准本地状态恢复；拒绝新建/导入/普通写入/改密/最终发布与发布；恢复为 `ALLOW` 后不恢复旧授权，重新评估库状态并重新认证 | 新建空库/修改库/导入发布/普通提交/维护写入/改密；把确认无库或有效 session 当写许可；借写限制授予解密/浏览/导出/迁移；删除/覆盖密文；自造检测推断准入或把写限制当已知失陷 |
| `LockedEmpty`（已确认无库） | 是，首帧前生效 | 无有效 `SessionGrant`/库内容；无已有库权限；不可读旧库内容/搜索/无障碍节点 | 仅设备门 `ALLOW` 且凭有效 `NoVaultPresenceProof` 允许 `beginCreate` → 初始化建库流程，或由 C-S04 进入 `PickerPendingInit`（无库初始化导入）；重探存在性；空闲/生命周期保持锁定 | 显示解锁；读取/写入任何库；把未知当成此态；用无库票据授予已有库权限；保留旧句柄/视图；无设备许可即新建/导入 |
| `LockedWithVault`（存在锁定库） | 是，首帧前生效 | 无有效 `SessionGrant`；不可读任何库内容/旧搜索/旧节点；不读取库内元数据 | 仅设备门 `ALLOW` 时 `beginUnlock` → `Authenticating`（`SAFETY`/单独 `WRITE_BLOCK` 均不进入业务入口且不新授予解密/浏览/导出/迁移）；生命周期保持锁定；外部选择器返回须重新认证由 C-S04 核对库/版本 | 显示无库建库/初始化导入入口；把存在库显示成 `LockedEmpty`；读库内容或不解锁读取；`SAFETY` 下询问口令或解密；`WRITE_BLOCK` 下开放业务入口 |
| `StateUnknown`（无库状态未知） | 是，首帧前生效 | 无有效 grant/库内容；内部原因不暴露给 UI | 仅用户显式重试 `probePresence`（`UA-L06`）或安全退出；探测明确后转 `LockedEmpty`/`LockedWithVault` | 当成空库；允许新建/初始化导入/解锁/读库；发起选择器或派生 proof；显示损坏/凭据区内部细节 |
| `Authenticating` | 是 | 无有效 grant；仅一次性 `EphemeralSecretHandle` 在 K/V 边界内使用；无库建库需有效初始化 proof | 成功 → `Active`（新 `SessionEpoch`）或完成初始化建库后按发布规则；失败/取消/超时 → 对应锁态（空/有库/未知）；锁事件 → `Revoking` | 渲染业务内容、并发旧回调生效、落盘口令/草稿；无 proof 的建库 |
| `Active` | 否（仅认证后按屏幕最小字段展示） | 绑定唯一 `VaultId` + `SessionEpoch`；`SessionGrant` 在有效期内可用；仅已有库认证后路径 | 任何锁触发（手动/锁屏/退后台/闲置≤10分钟/切库/旋转重建等）→ `Revoking`；写操作与已有库外部选择器须在提交点复核 | 同时绑定两库、私自延长旧 grant、把内容写入日志/设置/保存状态；用初始化票据替代已有库重认证 |
| `PickerPending`（已有库） | 是 | 无库读写授权；仅协调器持有一次性 `PickerTicket` 与绑定库/版本/用途，不持有 URI 授权细节 | 取消 → `Locked` 族；返回 → 必须经 `Authenticating` 后由 C-S04 校验库/版本；重复/过期/旧回调拒绝 | 在系统选择器期间读库/写库、持久目录授权、把 URI/FD 交给领域/UI；降级为无库初始化票据 |
| `PickerPendingInit`（无库初始化导入） | 是 | 无库读写/已有库权限；仅协调器持有 `NoVaultPickerTicket`，只绑定 `InitializationEpoch`、`IMPORT_NEW_VAULT` 用途、有效期与单文档授权；不绑定 SessionGrant/VaultId | 取消/超时/重建 → 锁态并作废票据；返回 → 先重探存在性：仍 `CONFIRMED_NO_VAULT` 且 proof/ticket 有效才转一次性初始化导入；出现库 → `CONFLICT`；未知 → `STATE_UNKNOWN`；旧票/重复拒绝 | 用票据打开/读/写已有库；把票当已有库授权；持久化 URI/path/口令；未经重探与新建发布前原子复核就发布新库 |
| `Revoking` | 是（进入瞬间先遮盖/撤销） | 所有 grant/租约/句柄立即失效；旧内容不可读 | 取消任务、清视图/语义节点、释放引用、关闭 V 句柄 → 对应锁态；切库完成后再进入新认证流程 | 等待未保存确认框、阻止遮盖、让旧提交/已落盘结果假定回滚、保留旧节点 |

- **锁定/切库/退后台/重建的强制顺序**：进入任何锁路径时先执行（且同步于下一帧前）`1 遮盖 + 2 撤销 SessionEpoch/grant/租约`；随后才 `3 取消异步任务、清视图/搜索/无障碍语义节点`；最后 `4 释放句柄/关闭 V 会话/停止敏感工作（本首版无 AI/语音）`。`lock()`/生命周期/切库/旋转/进程重建/选择器出站、设备 `SAFETY_COVER_AND_REVOKE`、设备 `WRITE_BLOCK` 撤销写授权、改密确认提交后的 `PASSPHRASE_CHANGED` 都必须走此顺序，不得等对话框、动画或网络/任务返回。`SAFETY` 先遮盖撤销后不询问口令、不解密、不导出；任何旧回调/旧页面不得解除遮盖。
- **前台主动离开编辑器 vs 意外锁定**：在 `Active` 且仍在前台时由 U04/C-U04 提供“保存/放弃/取消”，仅在用户明确选择保存后调用提交；取消则留在编辑。意外锁定（锁屏、退后台、闲置、旋转/进程重建）立即遮盖撤销并丢弃未提交输入，不弹保存对话框、不写明文/加密自动草稿；明确显示最近一次已提交状态（重新认证后）。编辑存在未保存修改时禁止打开外部选择器（`UNRESOLVED_EDIT`）。
- **已有库外部选择器**：仅设备门 `ALLOW`、`Active` 且无未解决编辑；`lock(PICKER_OUTBOUND)` 先遮盖撤销再进入 `PickerPending`；返回后先分别核对设备门与存在性，再重新认证生成新 `SessionEpoch`，由 C-S04 重新核对库与版本；旧回调绝不因重新认证恢复权限。设备门 `SAFETY` 不进入口令输入/解密/导出；`WRITE_BLOCK` 不签发写授权或转移目标写入许可。已有库的导入/导出继续执行原库重认证与版本校验，不能借用无库初始化票据。
- **无库初始化（仅确认无库）**：只有设备门 `ALLOW`、`LockedEmpty` 且当前 `NoVaultPresenceProof` 有效时，才允许独立的新建加密库或初始化导入；**确认无库也不越权**：不得以确认无库、可空 `SessionGrant`、可空 `TransferGrant` 或“无当前库”分支绕过设备许可以及存在性/会话权限；设备 `WRITE_BLOCK`/`SAFETY`/未批准来源一律禁止新建与初始化导入，密文保全且不覆盖。出站初始化导入选择器时使用单独的 `NoVaultPickerTicket` 与 `PickerPendingInit`，票据只绑定 `InitializationEpoch`、用途 `IMPORT_NEW_VAULT`、有效期及单文档授权，不授予任何已有库权限。返回时先分别重评设备门（`ALLOW` 才继续）与重新探测存在性并复核票：仍 `CONFIRMED_NO_VAULT` 且 proof/ticket 有效才产生一次性 `InitializationTransferGrant`；重放、超时、进程重建、取消或旧回调一律拒绝；期间出现库 → `CONFLICT` 且不得用无库票访问新库/发布覆盖，如需内容核实须以该已出现库重新认证；重探未知 → `STATE_UNKNOWN` 且停止初始化，继续阻断/遮盖。初始化导入须在完整包/成员验证后、最终原子发布新库前**再次原子核对**设备门 `ALLOW`、无库、初始化代次与 proof 未变；若期间出现库、设备门改变或状态未知，则失败关闭、保留既有库/源包、不发布半库/不覆盖。已有库操作继续走原库重认证/版本校验，不能通过无库票据取得权限。
- **闲置与边界**：闲置阈值至多 10 分钟（配置不得大于 10 分钟），使用注入单调时钟；达到/超过阈值即锁，活动事件仅重置活跃计时，不得延长已撤销会话。旋转/配置变更/进程重建从对应锁屏首帧开始，不从 saved state/缓存恢复旧内容。**证据复评日期、行政到期、业务日期或任何外部日期字段不自动锁库、不自动触发/解除设备门或安全状态/写阻断**；本契约不实现日期触发的自动锁/解锁。设备策略来源未决（分发/实验室未证明）时不显示为已准入/已验证，不授予 `ALLOW`，不新增自造检测；安全门与写阻断按独立输入生效；`SAFETY` 优先于单独 `WRITE_BLOCK`。
- **有效期/撤销**：`SessionBinding`/`SessionGrant` 仅在当前 `SessionEpoch` 的 Active 期间有效且受当前设备门约束；任何锁原因（含设备 `DEVICE_POLICY`/`PASSPHRASE_CHANGED`）、切库、命名/配置重建、外部选择器出站、进程重建或关闭均立即撤销；`SessionEpoch` 单调且不复用，重新认证只产生新代次，旧 grant 不恢复；改密确认提交后旧会话/授权/租约/回调/旧页面立即撤销并须用新口令重新认证；`InitializationEpoch`/`NoVaultPresenceProof`/`NoVaultPickerTicket`/`InitializationTransferGrant` 仅初始化流有效，设备门改变、锁、旋转/进程重建、取消、超时、重探失败、期间出现库或最终发布后即失效，且不持久化。锁屏 `LockedView` 不含任何库内容；设备安全覆盖先于口令输入/解密/导出。
- **失败与重试**：认证失败 → `AUTH_FAILED` 回对应锁态，不泄露认证细节、不自动重试；空库态解锁/无 proof 建库/已有库走无库初始化均拒绝且不改状态（按场景 `STATE_UNKNOWN`/`CONFLICT`/`LOCKED`/`STALE_SESSION`）；设备 `WRITE_BLOCK` 首版暂停业务入口并返回 `DEVICE_NOT_ADMITTED`，禁止新建/导入/普通写入/改密/最终发布且保全密文，不新授予解密/普通浏览/导出/迁移；设备 `SAFETY_COVER_AND_REVOKE` 优先于写阻断，先遮盖撤销并返回 `DEVICE_POLICY_BLOCKED`，不询问口令/不解密/不导出；恢复为 `ALLOW` 后不恢复旧授权，须重新评估库状态并重新认证，受控恢复仍待独立批准；`PASSPHRASE_TOO_SHORT` 仅本地长度阶段；`LIMIT`/`IO_FAILURE` 失败关闭回对应锁态；状态未知时不得自动重试建库/导入，仅用户显式重探；`lock` 幂等，重复锁定不重新显示旧内容；结果未知保持遮盖，已锁/失效会话保持锁定，旧锁定失效回执不可复用。
- **证据与依赖**：SP-045、SP-046、SP-047、SP-048、SP-049、SP-056、SP-075、SP-080、SP-082；TC-017、TC-018、TC-019、TC-020、TC-021；依赖 C-V01/C-V02、C-S02、C-S03、C-S04。

### C-S02 隐私遮盖与状态重建适配（PrivacyShield）

- **所有者/实现/调用方**：A03；S03/S01 平台落地；调用方 C-S01、C-U01–C-U05。
- **签名**：

```text
enum UiScope { LOCK, TODAY, PEOPLE, EDITOR, TRANSFER, ANY }
enum LifecycleSignal { SCREEN_OFF, BACKGROUND, ROTATION, PROCESS_RECREATION, APP_SWITCH, IDLE_DEADLINE, CLOSE }
enum SecretFieldKind { VAULT_PASSPHRASE, CURRENT_PASSPHRASE, NEW_PASSPHRASE, IMPORT_PACKAGE_PASSPHRASE, EXPORT_PASSPHRASE }
record ShieldState(covered: true, sensitiveSemanticsCleared: true, savedStateForbidden: true)
port PrivacyShield {
  applyCoverBeforeFrame(scope: UiScope): ShieldState
  clearSensitiveSemantics(scope: UiScope, reason: LockReason): Unit
  forbidSensitiveSavedState(): Unit
  configureControlledSecretInput(field: SecretFieldKind): SecretInputPolicy
  disableAutoCopyAndFill(): Unit
}
// SecretInputPolicy 仅描述端口行为约束（不触发自动填充/学习/复制/保存），不保存口令。
```

- **前置/后置与状态变化**：任何敏感窗口/对话框/切换动画在首帧前先 `applyCoverBeforeFrame`；锁定/切库/退后台/旋转重建、设备 `SAFETY_COVER_AND_REVOKE`、改密确认提交后的旧页面失效时 `clearSensitiveSemantics` 清除旧节点、焦点、LiveRegion、搜索/人物/正文/关系语义，TalkBack 旧节点不可读/不可操作；安全门与改密旧页面不得保留旧口令/旧结果/旧动作。`forbidSensitiveSavedState` 使进程/旋转重建只能从 `Locked` 首帧开始，保存状态不得包含口令、正文、人名、搜索、片段、密钥、句柄或人物 ID。`configureControlledSecretInput` 要求口令输入不自动填充、不学习、不进剪贴板/预览/敏感键盘历史；不把 `FLAG_SECURE` 当唯一证据；设备 `SAFETY` 下不渲染口令输入。
- **有效期/撤销**：`ShieldState` 绑定当前锁周期；解锁必须重新获取新状态；旧 shield 覆盖不得被旧回调解除。
- **失败与重试**：平台无法遮盖/清理/禁保存时不得以“已锁屏”掩盖，按关键控制失败处理为设备安全阻断（`DEVICE_POLICY_BLOCKED`/后续 `DEVICE_BLOCKER`/`RELEASE_BLOCKER` 由 S/Q 验证），先遮盖撤销且不询问口令/不解密/不导出；契约层错误无敏感上下文。首版不提供关闭无障碍的降级。
- **证据与依赖**：SP-041、SP-042、SP-044、SP-047、SP-048、SP-049、SP-054、SP-056、SP-080、SP-082；TC-016、TC-017、TC-019、TC-020、TC-021；仅接口设计，真机行为待 S03/Q03/Q04。

### C-S03 异步租约与回调门（AsyncLeaseGate）

- **所有者/实现/调用方**：A03；S02/S03 实现；调用方 M02/M03（搜索）、I04/I05（导入/导出）、V02（提交回执）、U 异步刷新、外部选择器回调。
- **签名**：

```text
enum TaskKind { SEARCH, TODAY_LOAD, PERSON_LOAD, COMMIT_RECEIPT, IMPORT, EXPORT, PICKER_RETURN, IMPORT_RECONCILE, EXPORT_RECONCILE }
enum InitTaskKind { PRESENCE_PROBE, INIT_PICKER_RETURN, INIT_IMPORT, INIT_RECONCILE }
record LeaseRequest(epoch: SessionEpoch, vaultId: VaultId, kind: TaskKind, operationId: OpId, deadlineMonotonic: Tick)
record InitLeaseRequest(initializationEpoch: InitializationEpoch, kind: InitTaskKind, operationId: OpId, deadlineMonotonic: Tick)
enum LeaseVerdict { VALID, REVOKED, EXPIRED, STALE_EPOCH, WRONG_LIBRARY, DUPLICATE, NOT_ACTIVE }
sealed InitializationAuthority { EmptyProof(proof: NoVaultPresenceProof); Transfer(grant: InitializationTransferGrant); Reconcile(receipt: ImportReceipt) } // 仅初始化流使用，非可空授权
port AsyncLeaseGate {
  issue(request: LeaseRequest): AsyncLease?                  // 仅 Active 且截止时刻 > now
  issueInitialization(request: InitLeaseRequest, authority: InitializationAuthority): AsyncLease? // 仅当前初始化代次+有效窄授权
  checkAndConsume(lease: AsyncLease, result: AsyncResultEnvelope, now: Tick): LeaseVerdict
  checkInitializationAndConsume(lease: AsyncLease, result: InitAsyncResultEnvelope, currentEpoch: InitializationEpoch, now: Tick): LeaseVerdict
  revokeInitialization(initializationEpoch: InitializationEpoch): Unit
  revokeAll(reason: LockReason): Unit
  nowMonotonic(): Tick
}
record AsyncResultEnvelope(operationId: OpId, epoch: SessionEpoch, vaultId: VaultId, lease: AsyncLease)
record InitAsyncResultEnvelope(operationId: OpId, initializationEpoch: InitializationEpoch, lease: AsyncLease)
```

- **前置/后置与状态变化**：任何异步结果（含失败/取消/重复回调/外部提供方回调、初始化探测/选择器返回/导入/核实）在改变 UI 或调用提交前必须对应 `checkAndConsume`/`checkInitializationAndConsume`；已有库校验当前会话 `Active`、`SessionEpoch`/`VaultId`/`OpId` 匹配、未撤销、未过期、未消费；初始化流校验当前 `InitializationEpoch`、`InitTaskKind`、窄授权（proof/初始化转移授权/核实回执）匹配、未撤销、未过期、未消费。成功消费一次后同一租约再次到达返回 `DUPLICATE`；已有库锁/切库、设备 `SAFETY_COVER_AND_REVOKE` 或改密确认提交（XC-05）后旧租约 `REVOKED`；新认证产生新 epoch，旧租约 `STALE_EPOCH`；初始化设备门改变、旋转/进程重建/取消/超时/期间出现库使初始化代次失效，旧租约 `STALE_EPOCH`/`REVOKED`。禁止以可空 `SessionGrant` 作为初始化异步任务授权。结果不得把业务内容写入日志；设备安全门与改密确认提交先遮盖撤销再取消投递，旧页面/旧回调不得在新会话呈现或作用于新任务；结果未知时保持遮盖，已锁/失效会话保持锁定。
- **有效期/撤销**：截止时刻用单调时钟；到期无论会话/初始化是否仍有效都不可应用；锁/切库/退出、设备 `SAFETY`、改密确认提交立即 `revokeAll`，初始化结束/取消/重建/出现库/核实结束/设备门改变立即 `revokeInitialization`。任务执行层收到撤销应取消/丢弃其内存结果；无法停止时仍不得发布/显示。锁定/切库/重建后失效回执不可复用，仅有效上下文可只读核实（`PRESENCE_ONLY_NO_DECRYPTION` 或 `CONTENT_VERIFICATION_REQUIRES_REAUTH` 按各自权限）。
- **失败与重试**：返回 `LeaseVerdict` 非 `VALID` 即丢弃，UI 不提示敏感内容；过期/旧代次不自动重试，由用户重新发起；锁后重新认证的新操作必须申请新租约；初始化重试必须重新确认设备门、无库与当前初始化代次；设备 `SAFETY` 后不凭旧回调/旧授权自动恢复。每个异步结果均有截止时刻，禁止无期限回调；未知结果核实使用 `IMPORT_RECONCILE`/`EXPORT_RECONCILE` 独立只读租约，不重放写入租约，不盲重试/覆盖/删除；失效回执/授权不可复用。
- **证据与依赖**：SP-047、SP-075（共享锁底座，不变量不依赖可选 AI）、SP-056、SP-026、SP-081；TC-017、TC-018、TC-019、TC-007、TC-009；依赖 C-S01、C-S02、C-S04。

### C-S04 外部选择器往返边界（PickerRoundTrip）

- **所有者/实现/调用方**：A03；S02 与 I03 协作实现；调用方 U05、I04/I05。
- **签名**：

```text
enum PickerPurpose { IMPORT_SOURCE, EXPORT_TARGET }
enum InitializationPickerPurpose { IMPORT_NEW_VAULT }
record PickerIntent(purpose: PickerPurpose, boundVaultId: VaultId, boundVersion: VaultVersion)
record InitializationIntent(purpose: InitializationPickerPurpose, initializationEpoch: InitializationEpoch)
sealed BeginPickerOutcome { PENDING(ticket: PickerTicket) | BLOCKED(error: SafeError) }
sealed CompletePickerOutcome {
  READY_FOR_TRANSFER(transferGrant: TransferGrant, freshBinding: SessionBinding)
  REJECTED(error: SafeError)
}
sealed BeginInitPickerOutcome { INIT_PENDING(ticket: NoVaultPickerTicket) | BLOCKED(error: SafeError) }
sealed CompleteInitPickerOutcome {
  READY_FOR_INITIAL_IMPORT(initializationGrant: InitializationTransferGrant, freshProof: NoVaultPresenceProof, initializationEpoch: InitializationEpoch)
  REJECTED(error: SafeError)
}
// NoVaultPickerTicket 仅绑定初始化代次、用途 IMPORT_NEW_VAULT、有效期与单文档授权；
// 不包含 SessionGrant/VaultId，不授予任何已有库权限；协调器私有，不写 UI/磁盘。
port PickerRoundTrip {
  begin(intent: PickerIntent, grant: SessionGrant, hasUnresolvedEdit: Boolean): BeginPickerOutcome // 仅设备门 ALLOW、已有库 Active；非可空授权
  beginInitialImport(intent: InitializationIntent, proof: NoVaultPresenceProof): BeginInitPickerOutcome // 仅设备门 ALLOW、LockedEmpty 确认无库；无 SessionGrant 参数
  cancel(ticket: PickerTicket): Unit
  cancelInitial(ticket: NoVaultPickerTicket): Unit
  completeAfterReauth(ticket: PickerTicket, returned: OpaquePickerReturn, freshBinding: SessionBinding): CompletePickerOutcome // 设备门/存在性/会话/操作结果分别核对
  completeInitialAfterReturn(ticket: NoVaultPickerTicket, returned: OpaquePickerReturn, currentEpoch: InitializationEpoch, freshProbe: PresenceProbeResult): CompleteInitPickerOutcome // 设备门 ALLOW + 返回后必须重新探测存在性与票据
}
```

- **前置/后置与状态变化（已有库路径）**：
  1. `begin` 仅允许设备门 `ALLOW`、`Active`，`grant: SessionGrant` 必须非空有效（禁止可空授权/空库分支绕过），且无未解决编辑（否则 `UNRESOLVED_EDIT`，不启动选择器）；设备 `SAFETY` 不询问口令/不解密/不导出，`WRITE_BLOCK` 拒绝新选择器目标写入/导入（`DEVICE_NOT_ADMITTED`）。先按 C-S01 遮盖并撤销当前会话/代次（`PICKER_OUTBOUND`），再创建仅一次的 `PickerTicket`（绑定 `boundVaultId`、`boundVersion`、`purpose` 与旧 epoch，协调器私有，不写 UI/磁盘）并进入 `PickerPending`，此后才可启动系统选择器。
  2. 返回应用后不得自动恢复；四轴分别核对：先重评设备门（`SAFETY` 先遮盖撤销，不重认证/解密/导出；`WRITE_BLOCK` 拒绝新建/导入/目标写入），再核对库存在性/绑定库仍在，再重新认证产生新 `SessionEpoch`（`freshBinding`），`completeAfterReauth` 核对票据仍为当前未消费/未过期且用途匹配、`freshBinding` Active 且 `boundVaultId` 等于当前库、当前版本等于 `boundVersion`。操作结果（授权签发/拒绝/取消）单独返回；核对成功才产生一次性 `TransferGrant`（无 URI/FD/持久目录授权）；失败则消费/作废票据并返回封闭错误，不把设备门/存在性/会话/操作结果混为同一错误。已有库导入/导出只走此路径，继续原库重认证与版本校验；`NoVaultPickerTicket`/`InitializationTransferGrant` 不得用于此路径。
  3. 错库 → `WRONG_LIBRARY`；版本变化 → `STALE_VERSION`；票据过期/已消费/重复/取消 → `STALE_SESSION`（或 `CANCELLED`）；旧 epoch 的回调即使在新认证后到达也因旧票/旧代次/已消费拒绝，**重新认证不恢复旧票据权限**；锁定/切库/重建后失效回执/授权不可复用。进程在 `PickerPending` 被杀后不保留票据或 URI 权限，重启回相应锁态；结果未知保持遮盖，已锁/失效会话保持锁定。
- **无库初始化导入路径（独立入口、无库票据窄权限）**：
  1. `beginInitialImport` 仅允许设备门 `ALLOW`、`LockedEmpty`、`CONFIRMED_NO_VAULT`、当前 `InitializationEpoch` 的 `NoVaultPresenceProof` 有效且未被消费；无已有库 `SessionGrant` 参数，不以可空授权承载绕过路径。**确认无库不产生越权**：设备 `WRITE_BLOCK`/`SAFETY`/未批准来源（含分发/实验室待定）一律拒绝，无库 proof 与票据不能授予新建/导入/已有库权限。先确认遮盖，再签发一次性 `NoVaultPickerTicket`：只绑定初始化代次、用途 `IMPORT_NEW_VAULT`、有效期与单文档只读授权，不授予已有库权限；进入 `PickerPendingInit` 后才可启动系统选择器。
  2. 返回时不得自动继续；`completeInitialAfterReturn` 必须以返回后新探测结果 `freshProbe` 与当前进程 `InitializationEpoch` 复核，并独立核对设备门 `ALLOW`：票据未消费/未取消/未过期、用途匹配、代次一致；`freshProbe` 必须由当前 `VaultPresenceProbe` 在返回后新调用产生（不接受 UI/旧回调/缓存提供的探测结果），且为当前调用后新取得的 `CONFIRMED_NO_VAULT` 与有效 proof。核对成功才消费票据并签发一次性 `InitializationTransferGrant`（只读单文档来源、无 URI/FD/持久目录授权、无已有库权限），随后由 C-I04 走“确认无库初始化导入”并在最终发布前再次原子核对设备门/无库状态/代次。无旧库路径不得要求旧 `SessionGrant`，也不得用旧会话/空授权替代。
  3. 重放/已消费/已取消/超时/旧票/旧回调/进程重建 → `STALE_SESSION` 或 `CANCELLED`，不签发授权、不发布；期间出现库 → 存在性轴返回 `CONFLICT`，作废票据，不打开/覆盖新库、不授予已有库权限，UI 转为存在锁定库路径；如需内容核实必须用**已出现的目标库**重新认证，不能用无库票据/初始化证明读取内容；确认仍无库时须重新核验初始化条件（当前代次/proof/授权未失效），未知继续阻断；重探未知/损坏/凭据区不可用/读取失败 → `STATE_UNKNOWN`，停止初始化、不得当空库，保持遮盖/锁定。设备门改变 → `DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED`，先遮盖撤销且不发布。票据与授权均不因重新探测成功、日期变化或认证而恢复。
- **有效期/撤销**：`PickerTicket` 从出站锁定起绑定当次已有库流程，返回重认证后完成一次即消费；`NoVaultPickerTicket` 仅绑定初始化代次/用途/有效期/单文档授权，取消、超时、重探失败、期间出现库、设备门改变、重复回调或进程重建均使其失效且不持久化；`TransferGrant` 仅本次已有库单文档操作有效，`InitializationTransferGrant` 仅本次确认无库初始化导入有效，关闭/失败/取消/锁/发布即撤销；任何旧票据/旧 epoch 回调不因新认证、新探测、未决日期或旧页面恢复权限。锁定/切库/重建后失效回执不可复用。
- **失败与重试**：上述拒绝均不执行导入/导出或发布；设备 `SAFETY` 先遮盖撤销且不询问口令/解密/导出（`DEVICE_POLICY_BLOCKED`），`WRITE_BLOCK` 返回 `DEVICE_NOT_ADMITTED` 且不写目标；可由用户重新发起完整流程（新票据/新 proof）；初始化重试必须先重新确认设备门、无库与初始化条件；不自动重试、不请求持久目录权限、不自造检测、不因证据复评日期自动解除；锁定失效回执/票据不可复用。
- **证据与依赖**：SP-046、SP-047、SP-081、SP-075、SP-026、SP-034；TC-009、TC-017、TC-018、TC-019、TC-007、TC-014；依赖 C-S01、C-S03、C-I03、C-I04。

## 7. I 线契约

### C-I01 RMVAULT1 v1 格式与 KDF 参数门（ExchangeFormat）

- **所有者/实现/调用方**：A03；I01 实现（依赖 K01 边界与 F01 向量）；调用方 I02、I04、I05。
- **签名**：

```text
enum ExchangeFormat { RMVAULT1_V1 }
record ExchangeLimits(
  maxHeaderBytes: 4096,
  maxFileBytes: uint64,          // 继承上限 512 MiB；Android 可更严并在操作前告知
  maxUnpackedBytes: uint64,      // 继承上限 1 GiB；Android 可更严
  maxMembers: uint64,            // 继承上限 100000；Android 可更严
  maxMemoryBytes: uint64,        // 设备有效峰值；必须提前拒绝，不得分段跳过认证
  maxProcessingTicks: Tick
)
enum HeaderVerdict { ACCEPT_DEFAULT_FORMAT | UNSUPPORTED_FORMAT | LIMIT }
port ExchangeFormat {
  inspectHeader(source: CipherSourceHandle, limits: ExchangeLimits): HeaderVerdict
  authenticate(source: CipherSourceHandle, secret: EphemeralSecretHandle, limits: ExchangeLimits): AuthPackageOutcome
}
// CipherSourceHandle 仅由 I03 提供的有界密文读句柄；AuthPackageOutcome = AUTHENTICATED(pkg) | AUTH_FAILED | UNSUPPORTED_FORMAT | LIMIT | PERMISSION_REVOKED | CANCELLED | IO_FAILURE
```

- **前置/后置与状态变化**：仅接受魔数 `RMVAULT1`、版本 1、UTF-8 JSON 头、正式默认 `262144 KiB/3 轮/4 路/32 字节`；先限长、限资源、验类型/参数，再允许派生/分配；参数不能在派生前拒绝或资源不足即 `LIMIT`（不降参/换算法/接受更高参数）。AAD 覆盖原始前缀/头与密码参数；必须先完成整包认证（AES-GCM 验证成功）才可把解密数据交给 `C-I02` 解析 gzip/PAX tar；认证前绝不把未认证流送入解析器。错误口令、认证标签/AAD/密文篡改或截断认证体统一 `AUTH_FAILED`；外层魔数/版本/参数不支持 `UNSUPPORTED_FORMAT`；超限 `LIMIT`；`AuthPackageHandle` 仅内存、限定大小、会话/任务内有效，不落明文。
- **有效期/撤销**：`EphemeralSecretHandle` 用后失效；`AuthPackageHandle` 随任务取消/完成/锁撤销；认证失败不产生句柄/部分输出；锁后旧导出/导入结果不能再呈现或提交。
- **失败与重试**：见上；均不自动重试；`PERMISSION_REVOKED`/`IO_FAILURE` 需重新选择/检查；`LIMIT` 不跳过认证；导入/导出目标流程再按 I04/I05 处理残留与未知。
- **证据与依赖**：SP-001、SP-002、SP-005、SP-011；TC-001、TC-002、TC-003、TC-033；依赖 K01 与 F01（不在当前输入范围）；不实现 Argon2id/AES/GCM/JSON 解析器。

### C-I02 认证后归档校验与成员清单（ArchiveInventory）

- **所有者/实现/调用方**：A03；I02 实现（依赖 I01 认证句柄）；调用方 I04、I05。
- **签名**：

```text
enum MemberKind { FILE, DIR }
enum TimeField { TAR_MTIME_AMBIGUOUS_ZERO_OR_EPOCH, TAR_MTIME_NONZERO_SECONDS(seconds: int64), GZIP_HEADER_MTIME(seconds: int64?), BUSINESS_DATE_IN_CONTENT }
record MemberManifestEntry(
  logicalPath: LogicalPath,          // 仅 _template.md 或 people/...；无绝对路径/NUL/反斜杠/..；禁止隐藏组件
  kind: MemberKind,
  byteLength: uint64,
  sha256: ContentDigest,             // 原始字节摘要；既有头像/附件不转换
  timeFields: Set<TimeField>         // 各时间层分开，不互相替代
)
record ArchiveManifest(entries: List<MemberManifestEntry>, format: RMVAULT1_V1, gzipHeaderMtime: TimeField?)
sealed ArchiveValidateOutcome { VALID(manifest: ArchiveManifest, ackedHandle: ValidatedArchive) | FAILED(error: SafeError) }
port ArchiveInventory {
  validateAuthenticated(pkg: AuthPackageHandle, limits: ExchangeLimits): ArchiveValidateOutcome
  buildFromSnapshot(snapshot: VaultSnapshot, limits: ExchangeLimits): ArchiveBuildOutcome
}
```

- **前置/后置与状态变化**：只接收 I01 已认证句柄；认证完成后才解析 gzip/PAX tar。严格校验成员类型（仅 `_template.md` 与 `people/` 树普通文件/目录）、绝对路径、`..`、反斜杠、NUL、隐藏路径分量（如 `people/.hidden.md`）、重复/规范化冲突、PAX 最终路径二次校验、符号/硬链接及设备/FIFO 等特殊项、大小/解包字节/成员数/处理时间上限；拒绝回收站、`ai/`、`tools/` 与范围外项进入导入。失败关闭、无部分结果、无明文暂存；`buildFromSnapshot` 只从一致快照生成内存受限归档输入，交给 I01/导出边界，不写明文临时文件。清单的比较遵守 XC-07：源、包内、恢复后三份清单分别比较成员集合/路径/长度/逐文件摘要/格式与必要时间语义，不比较随机密文。
- **有效期/撤销**：`AuthPackageHandle`/`ValidatedArchive` 仅任务内有效；取消/锁/超时/失败即丢弃内存；不得写入磁盘缓存。
- **失败与重试**：`AUTH_FAILED`（由 I01 完成前不进入本契约）、`UNSUPPORTED_FORMAT`、`LIMIT`、`CANCELLED`、`IO_FAILURE`；不自动重试；隐藏成员/路径/链接/特殊项/重复项/超限均不产生新库或成功回执。
- **证据与依赖**：SP-003、SP-032、SP-034、SP-050、SP-079；TC-007、TC-008、TC-014、TC-022、TC-033；依赖 C-I01、C-M01/C-M04 的字节保真语义、F01/F02（不在当前输入范围）。

### C-I03 单文档提供方适配（SingleDocumentProvider）

- **所有者/实现/调用方**：A03；I03 实现（S01/S02 协作）；调用方 I04、I05、C-S04。
- **签名**：

```text
enum TransferPurpose { IMPORT_SOURCE_READ, EXPORT_TARGET_WRITE }
record ProviderCapabilities(
  singleDocumentOnly: true, canReopenReadback: Boolean, canCreateNoOverwrite: Boolean,
  strictOfflineLocalVerifiable: Boolean, providerMayCloudSyncOrRetain: Boolean
)
enum ExternalPresence { NONE_CONFIRMED, VERIFIED_PRESENT, POSSIBLY_PARTIAL, POSSIBLY_COMPLETE_RECEIPT_LOST, UNKNOWN }
enum CleanupStatus { NOT_APPLICABLE, CONFIRMED_CLEAN, ATTEMPTED_UNCONFIRMED, FAILED }
record ExternalResidueStatus(presence: ExternalPresence, cleanup: CleanupStatus, providerMayCloudSyncOrRetain: Boolean, noticeKey: MessageKey)
sealed WriteResult { WRITTEN_AND_CLOSED | FAILED(error: SafeError, residue: ExternalResidueStatus) | UNKNOWN_RECEIPT_LOST(residue: ExternalResidueStatus) }
sealed ReadChunkResult { CHUNK(bytes: MemoryBytes, eof: Boolean) | FAILED(error: SafeError) }
sealed ReopenResult { REOPENED(handle: DocumentHandle, identity: OpaqueDocIdentity) | TARGET_CHANGED | UNVERIFIABLE | FAILED(error: SafeError) }
port SingleDocumentProvider {
  capabilities(handle: DocumentHandle): ProviderCapabilities
  openFromPicker(returned: OpaquePickerReturn, grant: TransferGrant, purpose: TransferPurpose): DocumentHandleOutcome // 仅已有库授权；grant 非空
  openInitializationSource(returned: OpaquePickerReturn, authorization: InitializationTransferGrant): DocumentHandleOutcome // 仅确认无库初始化导入；只读来源
  readBounded(handle: DocumentHandle, maxBytes: uint64): ReadChunkResult
  writeNewNoOverwrite(handle: DocumentHandle, source: CipherWriteSource): WriteResult
  close(handle: DocumentHandle): Unit
  reopenSameDocument(identity: OpaqueDocIdentity, purpose: EXPORT_TARGET_READBACK): ReopenResult
  residueStatus(handle: DocumentHandle?): ExternalResidueStatus
  releaseTemporaryGrant(handle: DocumentHandle): Unit
}
// OpaquePickerReturn/DocumentHandle/OpaqueDocIdentity 由平台适配器内部解释；不含 URI/FD 细节，不可序列化/打印。
// CipherWriteSource 只提供已由导出边界生成的密文块，不提供明文。
// openFromPicker 与 openInitializationSource 类型域分离；不得用可空 grant 合并成一条绕过路径。
```

- **前置/后置与状态变化**：已有库路径只在设备门 `ALLOW`、C-S04 成功后凭一次性非空 `TransferGrant` 打开/创建**单个**文档；无库初始化导入只能凭 C-S04 的 `InitializationTransferGrant` 在设备门 `ALLOW` 且确认无库路径打开单个只读来源，不能访问任何已有库，不能用于导出目标/写入已有库。两者均不请求持久目录/树权限，不提供目录遍历或外部工作库；完成/失败/取消/close/锁/发布/设备安全门后释放临时授权。导出目标需 `canReopenReadback=true` 且 `canCreateNoOverwrite=true`；严格离线模式还需 `strictOfflineLocalVerifiable=true`，否则失败关闭。写入检测短写/伪长度/无限流/权限撤销/目标替换/重复回调；`writeNewNoOverwrite` 失败不得改为覆盖模式。关闭后必须重新打开同一文档核验，不能以写入句柄未关闭状态当成功。任何失败/未知均返回或生成 `ExternalResidueStatus`：未完成→`POSSIBLY_PARTIAL`；已完成但回执丢失→`POSSIBLY_COMPLETE_RECEIPT_LOST`；无法重开/验证→`UNKNOWN`/`VERIFIABLE` 缺失；清理无法确认→`ATTEMPTED_UNCONFIRMED`；并始终告知提供方可能云同步/留存密文，不能保证只存在本机。只读存在性核验（无需解密）与内容核实（须有效授权/重认证并读回认证）分开；失效回执/授权不能重开旧目标，用户新选只能作只读核对或人工清理，禁止自动写回/删除。
- **有效期/撤销**：`DocumentHandle` 单次用途/任务内有效，随 close/任务取消/锁/设备门改变/改密确认提交撤销；`TransferGrant` 与 `InitializationTransferGrant` 均一次性且类型域分离；权限撤销立即失败 `PERMISSION_REVOKED`；重复回调不产生第二次打开/写入；初始化来源授权在出现库/状态未知/进程重建/设备门改变/发布后失效。
- **失败与重试**：`STATE_UNKNOWN`（初始化返回后重探未知时不得打开）、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`、`PERMISSION_REVOKED`、`CANCELLED`、`IO_FAILURE`、`LIMIT`、`TARGET_UNVERIFIABLE`、`VERIFICATION_FAILED`、`RESULT_UNKNOWN`、`CONFLICT`（目标已存在且不允许覆盖、期间出现库）；不自动重试/覆盖，未知态不重试/覆盖/自动删除，需用户处理残留/重选目标；不返回 URI 错误/绝对路径/提供方原始异常。
- **证据与依赖**：SP-004、SP-026、SP-034、SP-035、SP-079、SP-081；TC-007、TC-008、TC-009、TC-014、TC-033；依赖 C-S04、C-I01/I02/I05，平台真机证据待后续。

### C-I04 导入新加密库协调（VaultImport）

- **所有者/实现/调用方**：A03；I04 实现（整合 I01/I02/I03/K01/V01/V02）；调用方 U05（导入流程）、S01/J。
- **签名**：

```text
sealed ImportAuthorization {
  ExistingVaultSession(grant: TransferGrant)              // 已有库会话路径；transfer grant 非空，来源已按原库重认证/版本校验
  ConfirmedNoVaultInitialization(grant: InitializationTransferGrant, initializationEpoch: InitializationEpoch) // 仅确认无库初始化；无已有库权限
}
record ImportRequest(
  authorization: ImportAuthorization,     // 必须显式二选一；禁止可空 grant/无库分支绕过
  packageSecret: EphemeralSecretHandle,   // 仅用于输入包验证，角色绑定
  newVaultSecret: EphemeralSecretHandle,  // 仅用于新建库加密，角色绑定且与上者分离
  effectiveLimits: ExchangeLimits,
  targetVaultId: VaultId                  // 新库逻辑 ID；不得指向已有库/覆盖
)
record ImportReport(newVaultId: VaultId, newVersion: VaultVersion, memberCount: uint64, sourceUnchanged: true, plaintextStaging: false)
sealed ImportOutcome {
  CREATED_NEW_VAULT(report: ImportReport)
  FAILED(error: SafeError, visibleHalfVault: false)
  OUTCOME_UNKNOWN(receipt: ImportReceipt) // 仅在最后原子发布点已通过但回执/确认丢失；核实前不重复发布
}
enum ReconcileEvidence { COMPLETE_RESULT_VERIFIED, NO_PUBLISH_PROVEN, STILL_UNRESOLVED, STATE_UNREADABLE, AUTHORIZATION_LOST }
enum NewVaultVisibility { NONE_VISIBLE, COMPLETE_VISIBLE, UNKNOWN }
record ImportResidueEvidence(
  evidence: ReconcileEvidence,
  verificationClass: ReadOnlyVerificationClass, // 本核实仅做存在性/发布证据，不含解密内容核实
  visibleHalfVault: false,
  sourceArchiveUnchanged: Boolean,
  unreferencedEncryptedStagingPossible: Boolean,
  newVaultVisibility: NewVaultVisibility
)
enum SafeImportReReadPath { COLD_START_PRESENCE_PROBE_AND_REGISTRY_READ_ONLY, REAUTH_THEN_REGISTRY_READ_ONLY }
sealed ImportReconcileOutcome {
  IMPORT_PROVEN_COMMITTED(newVaultId: VaultId, version: VaultVersion, report: ImportReport, residue: ImportResidueEvidence)
  IMPORT_CONFIRMED_NOT_COMMITTED(residue: ImportResidueEvidence) // 确认未发布/无可见新库；允许仅加密暂存残留证据
  IMPORT_STILL_UNKNOWN(error: SafeError, residue: ImportResidueEvidence, continueReadOnly: true)
  IMPORT_RECONCILE_INVALIDATED(error: SafeError, residue: ImportResidueEvidence, safePath: SafeImportReReadPath)
}
sealed ImportReconcileContext {
  ExistingSession(grant: SessionGrant)         // 仅已有旧库发起路径且原会话仍 Active；锁后不再可用；无旧库路径不得要求此授权
  Initialization(currentEpoch: InitializationEpoch) // 无旧库初始化路径；只证明初始化代次/回执上下文，不授予任何已有库权限
}
port VaultImport {
  importToNewVault(request: ImportRequest): ImportOutcome
  reconcile(receipt: ImportReceipt, context: ImportReconcileContext): ImportReconcileOutcome // 只读核实，不是重试写入许可；禁止可空授权
}
```

- **前置/后置与状态变化（两种明确路径）**：
  1. **已有库导入**：设备门须 `ALLOW`，`authorization` 必须为 `ExistingVaultSession(grant)`；`grant` 只能来自 C-S04 已有库选择器返回后的原库重认证与版本核对；原库只读不改，继续执行原库重认证/版本校验；不能用无库票据或 null 授权替代。设备 `SAFETY` 先遮盖撤销且不询问口令/不解密/不导出；`WRITE_BLOCK` 返回 `FAILED(DEVICE_NOT_ADMITTED, visibleHalfVault=false)` 且不发布。
  2. **确认无库初始化导入**：仅在设备门 `ALLOW`、`C-S01` 为 `LockedEmpty` 且当前 `NoVaultPresenceProof` 有效时，由 C-S04 `completeInitialAfterReturn` 在返回后重探仍 `CONFIRMED_NO_VAULT` 产生 `InitializationTransferGrant`；`authorization` 必须为 `ConfirmedNoVaultInitialization`，不授予任何已有库权限；**确认无库也不越权**，设备 `WRITE_BLOCK`/`SAFETY`/未批准来源一律禁止新建/导入发布。先由 I01/I02 完整验证包与全部成员；通过后在加密私有暂存区构造新 ForestPrivate01 对象/索引；**最终原子发布前再次原子核对**四轴：设备门仍 `ALLOW` 且来源未变、存在性仍为 `CONFIRMED_NO_VAULT`、当前 `InitializationEpoch` 与 proof 未变、尚无已登记库且目标 ID/路径未被占用。若核对时出现库 → `FAILED(CONFLICT, visibleHalfVault=false)`，不得打开/覆盖/合并新库；若状态未知/登记表/凭据区不可读 → `FAILED(STATE_UNKNOWN, visibleHalfVault=false)`，不得当空库；设备门改变 → `FAILED(DEVICE_NOT_ADMITTED/DEVICE_POLICY_BLOCKED, visibleHalfVault=false)`，先遮盖撤销；若核对通过则原子发布新库并同步，只有完整发布后才可见/需新认证读取。
  3. **共同规则与阶段口径**：包口令与新库口令必须为独立输入句柄，不得复用/自动填充；同一句柄或可判定同值 → `INVALID_INPUT`。认证/成员/资源/取消/空间/暂存失败（发布点前）只返回 `FAILED`、无可见半库、无明文临时、不修改已有库与源包。显式区分以下阶段：`PREPARING_CANCELLABLE`（可取消准备；进入前取消先于发布生效 → `FAILED(CANCELLED, visibleHalfVault=false)`、确认已取消 `CANCELLED_CONFIRMED` 且不发布、无可打开半成品）；`IRREVERSIBLE_PUBLISH`（进入最终原子核对+发布不可逆边界；取消不再假定回滚）；**一旦发布先于取消/锁定完成**，新库为已落盘提交事实，迟到取消/锁定/设备门变化不得删除/覆盖/回滚/误报未提交，旧取消回调不得改写持久事实，只能按已确认新库或未知事实处理；发布动作已通过但确认丢失 → `OUTCOME_UNKNOWN`（结果待核实，保持遮盖；会话失效保持锁定，不盲重试/覆盖/删除）；同一确定故障点/顺序不允许同时返回 `FAILED`、`CANCELLED_CONFIRMED`、`CREATED_NEW_VAULT` 与 `OUTCOME_UNKNOWN` 中互相矛盾的结果。发布结果未知先只读核实（见下），禁止盲重试/重复发布/覆盖/删除。
- **核实（`ImportReconcileOutcome`）与回执生命周期**：
  - **核实分级**：`reconcile` 仅做 `PRESENCE_ONLY_NO_DECRYPTION`（登记表/存在性/原子发布证据/暂存残留只读检查；不解密库内容、不需口令/newVaultSecret）；`CONTENT_VERIFICATION_REQUIRES_REAUTH` 须用户对目标库正常重新认证后另行打开/校验，不由本核实输出声称已验证内容。`context` 为显式非空二选一：已有旧库发起路径用仍 Active 的原会话 grant；无旧库初始化路径用同一 `InitializationEpoch`，**不得要求旧会话或可空 SessionGrant 绕过**。`ImportReceipt` 为进程内不透明核实句柄，不进入 UI/日志/可序列化状态；有效上下文中核实调用**不消费** receipt，也不重放写入/发布；`PickerTicket` 为一次性票据，在返回完成时已消费，核实不得复用/重新打开票据。
  - **无旧库/已出现目标/确认无库/未知分界**：无旧库路径不能要求旧会话；若只读存在性核验发现目标新库已出现，只能标记完整目标可见（`COMPLETE_VISIBLE`/发布证据），内容核实必须用**该目标库**重新认证后另做，不能用无库票据/初始化证明打开或解密，也不能自动归属为本次导入成功；若确认仍无库，须重新核验初始化条件（当前代次/proof/授权未失效、无库仍成立）才可提示用户重新发起，核实本身不签发新 proof/不写入；若存在性/登记表/凭据区未知，继续阻断并返回未知，已锁/失效会话保持遮盖与锁定，不得当空库。
  - `IMPORT_PROVEN_COMMITTED`：仅证明完整新库已原子发布、登记/存在性与请求一致（存在性/发布证据核实，不解密内容）；不改回事实、不重复发布；内容核实须对该新库重新认证打开；若锁后需新认证后读取；`residue.evidence=COMPLETE_RESULT_VERIFIED`、`verificationClass=PRESENCE_ONLY_NO_DECRYPTION`。
  - `IMPORT_CONFIRMED_NOT_COMMITTED`：能证明发布未发生/无可见新库；仅可能有加密暂存未引用残留，源包/已有库完好；`residue.evidence=NO_PUBLISH_PROVEN`、`visibleHalfVault=false`；不自动重试，由用户显式重新发起（重新确认无库/初始化条件或原库重认证）。
  - `IMPORT_STILL_UNKNOWN`：当前无法证明成功或未提交（如登记表/凭据区暂不可读、证据不足），返回安全错误与 `residue.evidence=STILL_UNRESOLVED/STATE_UNREADABLE`；`continueReadOnly=true` 表示在 receipt/上下文仍有效且同进程/同初始化代次（或有效已有库会话）时，用户可**再次调用只读 `reconcile`**继续核实，禁止写入/重试发布/覆盖/删除证据；若后续仍未知保持遮盖/待核实，不假定回滚或成功，不盲重试/覆盖/删除。
  - `IMPORT_RECONCILE_INVALIDATED`：锁定/切库/旋转/进程重建/设备安全门/上下文不匹配使 receipt/授权失效，**锁定失效回执不可复用**，与有效上下文只读核实的边界严格分开；`residue.evidence=AUTHORIZATION_LOST`，不得由旧 UI 回调呈现结果、不得靠持久化口令/路径/URI 恢复核实；安全重读路径为 `safePath`：重启后先首帧遮盖并探测存在性/只读登记表（未知仍为 `STATE_UNKNOWN`），或重新认证后只读登记表/新库状态；若发现完整新库，须经用户正常认证打开核实，不能自动归属为本次导入成功；若不能证明则保留残留证据/未知并供用户显式处理；**不重试发布、不覆盖、不删除已有/新库**。结果未知阶段保持遮盖；已锁/失效会话保持锁定，不呈现旧成功/旧内容。
- **有效期/撤销**：已有库路径绑定原 `SessionGrant`/`VaultId`/版本与租约及设备门 `ALLOW`；锁后任务结果不可见、不可发布；改密确认提交同样撤销旧会话/授权/回调。初始化路径绑定当前 `InitializationEpoch`、proof、`InitializationTransferGrant`、设备门与单调截止时间；设备门改变、锁、旋转/进程重建、取消、超时、重探未知、期间出现库或最终发布后全部失效，不持久化；锁定/重建失效回执不可复用。新库发布成功后需新认证才能读取；源包/单文档授权一次性释放；已发布事实不因后续锁定/取消回滚或删除。
- **失败与重试**：`STATE_UNKNOWN`（无库判定/返回重探/发布前复核未知，绝不新建或发布）、`DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED`（设备门阻断，保全密文/先遮盖撤销）、`AUTH_FAILED`（错包口令/标签失败共用提示）、`UNSUPPORTED_FORMAT`、`LIMIT`（不降参）、`PERMISSION_REVOKED`、`CANCELLED`、`CONFLICT`（目标已存在/发布前出现库/状态变化，不覆盖）、`STALE_SESSION`（旧票/重放/超时/代次失效）、`IO_FAILURE`、`RESULT_UNKNOWN`（只读核实前禁止重复发布/重试/覆盖/删除）；`FAILED` 后无可见半库、原件不变；不自动重试，用户重新发起须重新确认设备许可、无库/初始化条件或重新认证。
- **证据与依赖**：SP-002、SP-003、SP-004、SP-005、SP-011、SP-021、SP-022、SP-026、SP-034、SP-035、SP-050、SP-081；TC-001、TC-002、TC-003、TC-007、TC-010、TC-012、TC-022、TC-033；依赖 C-I01/I02/I03、C-K01/K02、C-V01/V02/V04、C-S01/S03/S04；F01/F02 不在当前输入范围（不据此推断项目未开展）。

### C-I05 导出协调、读回核验与成功判定（VaultExport）

- **所有者/实现/调用方**：A03；I05 实现（整合 I01/I02/I03/K01/V01/V02）；调用方 U05、S01/J、Q01/Q02。
- **签名**：

```text
record ExportRequest(
  grant: SessionGrant,
  vaultId: VaultId,
  expectedVersion: VaultVersion,
  targetGrant: TransferGrant,
  exportSecret: EphemeralSecretHandle,   // 独立导出输入句柄；不复用会话密钥/库口令
  limits: ExchangeLimits,
  timePolicy: TimeSemanticsPolicy
)
enum TimeSemanticsPolicy { FROZEN_APPROVED, UNFROZEN_PROVISIONAL_XC03 }
enum CountingRule { ROOT_NOT_COUNTED_WHOLE_OUT_OF_SCOPE_DIR_COUNTS_ONE } // 根目录不计入；范围外整目录只计一次
record ScopeSummary(
  enumeratedInScopeFiles: uint64,          // 成功预览：已枚举范围内普通文件的精确数
  enumeratedInScopeDirs: uint64,           // 成功预览：已枚举范围内目录精确数；根目录不计入
  rootDirectoryCounted: false,             // 明确根目录不计入目录数
  countingRule: CountingRule,
  excludedCategories: Set<ExclusionCategory>, // 仅封闭排除类别
  skippedKnownFiles: CountValue,           // Known(n) | Unknown；实际跳过文件数，未枚举不得报 0
  skippedKnownDirs: CountValue,            // Known(n) | Unknown；实际跳过目录数，未枚举不得报 0
  hasUnenumeratedOutOfScope: Boolean       // 存在未枚举范围外内容时为 true；对应跳过数必须 Unknown
)
sealed ScopePreviewOutcome {
  SCOPE_PREVIEW_OK(summary: ScopeSummary)  // 只读预览成功：已枚举范围内文件/目录数及口径、排除类别、实际跳过数分列
  SCOPE_PREVIEW_FAILED(error: SafeError)   // 复用既有错误码（IO_FAILURE/NOT_FOUND/STATE_UNKNOWN/LIMIT/CANCELLED 等）；无正常摘要；禁止进入写入流程
}
enum SafeTargetLabel { LOCAL_VERIFIABLE_DOCUMENT, PROVIDER_DOCUMENT, TARGET_UNSPECIFIED } // 仅应用定义非敏感标签；永不回显原始文件名、运行时文件名、提供方名、URI/路径或文件名片段到标签/摘要/动作/错误/事件/无障碍文案
record VerificationSummaryView(
  sourceSnapshotConsistent: Boolean,
  targetReopenedAndAuthenticated: Boolean,
  memberSetPathsAndLengthsMatch: Boolean,
  perMemberDigestsMatch: Boolean,
  formatAndTimeSemanticsMatch: Boolean,
  exclusionsMatch: Boolean,
  sourceUnchanged: Boolean,
  plaintextStagingAbsent: Boolean
) // 仅封闭聚合布尔；禁止成员清单、逐文件路径/摘要、原始异常
enum ExportResultKind { VERIFIED_PENDING_TIME, FAILED, NOT_SUBMITTED, OUTCOME_UNKNOWN, SUCCESS } // SUCCESS 仅未来 FROZEN_APPROVED 全条件；当前不可达
enum ExportEvidenceClass {
  PRE_WRITE_NO_WRITE_PROVEN,               // 写前能力/条件失败或取消/IO/撤权，但证据证明未写入目标；映射 NOT_SUBMITTED
  POST_WRITE_UNCONFIRMED,                  // 写后回执丢失/身份无法确认/核实授权失效；映射 UNKNOWN_OUTCOME，不得判失败
  EXPLICIT_FAILURE_WITH_EXTERNAL_RESIDUE,  // 已明确失败且外部已有残留；映射 FAILED，不开启新导出
  VERIFIED_PENDING_TIME,                   // 其余验证满足但时间规则未冻结；仅 DISMISS
  VERIFIED_SUCCESS                         // 未来全条件；本结果页仅 DISMISS
}
record ExportReport(                     // 最小内部安全报告；禁止 receipt/授权/原始文件名/URI/路径/异常/成员清单/逐文件摘要
  resultKind: ExportResultKind,
  evidenceClass: ExportEvidenceClass?,   // 写阶段/结果证据分类；不得由错误码单独推断
  safeError: SafeError?,
  scopeSummary: ScopeSummary?,           // 仅正常成功范围可用；范围预览失败/无正常摘要时为 null
  verificationSummary: VerificationSummaryView?,
  timeRule: TimeSemanticsPolicy,
  targetLabel: SafeTargetLabel?,         // 仅应用定义非敏感标签
  residue: ExternalResidueStatus?,       // 封闭残留/清理/云留存提示；无目标路径
  cloudRetentionNoticeKey: MessageKey?
)
record ExportResultSummary(              // 唯一用户可见结果摘要；与 ExportReport 同源白名单投影，不得追加任何内部字段
  resultKind: ExportResultKind,
  evidenceClass: ExportEvidenceClass?,
  safeError: SafeError?,
  scopeSummary: ScopeSummary?,
  verificationSummary: VerificationSummaryView?,
  timeRule: TimeSemanticsPolicy,
  targetLabel: SafeTargetLabel?,
  residue: ExternalResidueStatus?,
  cloudRetentionNoticeKey: MessageKey?
)
enum ExternalExportStatus { NOT_WRITTEN, WRITTEN_VERIFIED, WRITTEN_UNVERIFIED, PARTIAL_POSSIBLE, RECEIPT_LOST, TARGET_UNVERIFIABLE }
sealed ExportOutcome {
  SUCCESS(report: ExportReport)                     // 仅全部判定条件 + FROZEN_APPROVED；当前不可达；本结果页仅 DISMISS
  BLOCKED(error: SafeError, report: ExportReport, residue: ExternalResidueStatus) // 当前时间规则未冻结；仅 BLOCKED_TIME_RULE/DISMISS
  FAILED(error: SafeError, report: ExportReport, residue: ExternalResidueStatus) // 仅已明确失败且有外部残留；单独 FAILED 不开启 START_NEW_EXPORT
  NOT_SUBMITTED(report: ExportReport, residue: ExternalResidueStatus) // 写前可证明无提交（含写前 TARGET_UNVERIFIABLE 能力不满足且确定无写入）；仅此结果页可 START_NEW_EXPORT
  OUTCOME_UNKNOWN(receipt: ExportReceipt, partialReport: ExportReport, residue: ExternalResidueStatus) // 写后无法确认；receipt 仅协调层持有，不进入 report/view/UI/事件
}
enum ExportReconcileEvidence { COMPLETE_TARGET_VERIFIED, TARGET_MISMATCH_PROVEN, NO_COMMITTED_TARGET_PROVEN, STILL_UNRESOLVED, TARGET_UNREADABLE, AUTHORIZATION_LOST }
record ExportResidueEvidence(
  evidence: ExportReconcileEvidence,
  evidenceClass: ExportEvidenceClass,       // 与 residue evidence 分别固定写前/写后/明确失败/时间待定/成功
  external: ExternalResidueStatus,
  sourceUnchanged: true,
  cloudRetentionDisclosed: true
)
enum SafeExportReReadPath { NEW_PICKER_ROUTE_READ_ONLY_VERIFY_OR_CLEANUP } // 新选择器仅用于只读核对；cleanup 仅为用户自行处理提示，不授予删除/覆盖权限，不持久化 URI/路径/口令
sealed ExportReconcileOutcome {
  EXPORT_PROVEN_SUCCESS(report: ExportReport, residue: ExportResidueEvidence) // 仅全条件+FROZEN_APPROVED；当前不可产生；本页仅 DISMISS
  EXPORT_VERIFIED_PENDING_TIME(report: ExportReport, residue: ExportResidueEvidence) // 除未冻结时间规则外均可证明，当前合法只读核实结果；映射 BLOCKED_TIME_RULE 仅 DISMISS
  EXPORT_CONFIRMED_NOT_COMMITTED(report: ExportReport, residue: ExportResidueEvidence) // 写前可证明无提交（含写前能力不满足确定无写入）；映射 NOT_SUBMITTED；仅此可 START_NEW_EXPORT
  EXPORT_PROVEN_FAILURE(error: SafeError, report: ExportReport, residue: ExportResidueEvidence) // 只读核实已证明失败且存在残留，非未提交
  EXPORT_STILL_UNKNOWN(error: SafeError, residue: ExportResidueEvidence, continueReadOnly: true) // 写后无法确认；不是失败
  EXPORT_RECONCILE_INVALIDATED(error: SafeError, residue: ExportResidueEvidence, safePath: SafeExportReReadPath) // 授权失效不能判失败；锁定/设备禁止期间不展示旧结果/不开放动作
}
sealed ExportReconcileContext { ExistingSession(grant: SessionGrant) } // 非空授权；锁后旧 grant 失效；存在性只读核验与内容核实分级适用
opaque ExportReceipt                      // 内部核实凭据，仅进程内导出协调层保管；不进入 UI/Report/ResultSummary/OutcomeView/事件/日志/可序列化对象；锁定/切库/重建/失效后不可复用
enum ExportUserAction { CONTINUE_READ_ONLY_VERIFY, CLEANUP_EXTERNAL, RESELECT_TARGET_READ_ONLY, START_NEW_EXPORT, DISMISS }
// CLEANUP_EXTERNAL 仅为用户自行处理外部残留的提示，不授予删除/覆盖/改写权限；只读选择器不能变成删除授权。
// CONTINUE_READ_ONLY_VERIFY 仅在当前结果仍持有效上下文/授权时只读核实，严格不是重试写入。
// START_NEW_EXPORT 仅从 NOT_SUBMITTED 结果页进入全新流程，重新确认范围、会话、授权与新目标，不覆盖/不自动重试；FAILED/UNKNOWN/BLOCKED/SUCCESS 本页均不允许。
// DISMISS 关闭本结果页；未来 SUCCESS 本页仅 DISMISS，退出后正常独立入口不受影响。
opaque DisplayBindingId                   // 非秘密展示态关联；不是回执/授权/票据，复制不构成权限；锁/失效/新任务/结果变化即更换
record ExportActionOffer(action: ExportUserAction, displayBinding: DisplayBindingId) // UI 可执行动作；仅动作与关联，不含凭证，且必须属于当前结果白名单
record ExportOutcomeView(summary: ExportResultSummary, actions: List<ExportActionOffer>) // 唯一允许进入 UI/事件的展示投影；actions 必须为当前结果白名单子集
record ExportUserActionRequest(action: ExportUserAction, displayBinding: DisplayBindingId) // UI 回传动作；不含 receipt/授权；协调层按白名单与当前绑定重校验
sealed ExportActionOutcome { ACCEPTED(view: ExportOutcomeView) | REJECTED(error: SafeError) }
port VaultExport {
  export(request: ExportRequest): ExportOutcome
  reconcile(receipt: ExportReceipt, context: ExportReconcileContext): ExportReconcileOutcome // 只读核实，不是重试写入许可；禁止可空授权
  scopePreview(snapshot: VaultSnapshot): ScopePreviewOutcome // 只读，无写副作用；封闭成功/失败；失败禁止进入写入流程
  handleUserAction(request: ExportUserActionRequest): ExportActionOutcome // 协调层再次校验当前认证身份、库、版本、会话与操作/展示绑定；旧动作不得作用于新任务
}
```

- **前置/后置与状态变化**：
  1. 导出前不得有未解决编辑（否则 `UNRESOLVED_EDIT`）；通过 C-S04 在设备门 `ALLOW`、进入选择器前锁定并返回后重新认证；`SAFETY_COVER_AND_REVOKE` 优先于写阻断，先遮盖撤销且不询问口令/不解密/不导出，不显示旧结果/不开放动作；单独 `WRITE_BLOCK` 首版暂停业务入口、拒绝进入导出/不写目标并保全密文，不授予解密/普通浏览/导出/迁移权限；提交点分别核对设备门、存在性/绑定、会话/租约、`VaultId` 与 `expectedVersion`，不一致 `STALE_VERSION`/`WRONG_LIBRARY`，不混用旧快照；锁定/取消/设备门变化晚于已确认写入时不得回滚外部提交事实，旧回调不得改写结果。
  2. 只接受一致源快照：固定 `VaultVersion`/`snapshotDigest`，成员/摘要/长度/排除/时间清单在导出前后复核；源库在导出期间变化（新提交、删除、元数据变化）即失败，不报成功，不改写/删除源库。
  3. 排除与范围报告：导出仅含 `_template.md` 与 `people/` 活跃普通文件；排除回收站、隐藏/临时项、`ai/`、`tools/`、符号/特殊/范围外目录。`scopePreview` 仅返回封闭 `ScopePreviewOutcome`：成功 `SCOPE_PREVIEW_OK(summary)` 提供已枚举范围内文件数 `enumeratedInScopeFiles`、目录数 `enumeratedInScopeDirs` 及口径 `countingRule`（根目录 `rootDirectoryCounted=false`，不计入目录数）；排除类别 `excludedCategories`、实际跳过文件数 `skippedKnownFiles` 与实际跳过目录数 `skippedKnownDirs` 分列；未枚举范围外内容 `hasUnenumeratedOutOfScope=true` 且对应计数必须 `Unknown`，不得报 0；已完整枚举且确实为零的类别/计数才可 `Known(0)`。**XC-06 三场景**：整目录范围外跳过时计 1 个目录、不推算内部文件数（文件数按未枚举报 `Unknown`，不得报 0）；范围外内容未枚举时相应跳过计数必须 `Unknown`，禁止为 0；范围内文件不可读/缺失/范围不明时返回 `SCOPE_PREVIEW_FAILED(error)`（复用既有 `IO_FAILURE`/`NOT_FOUND`/`STATE_UNKNOWN`/`LIMIT`/`CANCELLED` 等封闭码），不返回正常 `ScopeSummary`/`ExportReport`、不计为普通跳过、禁止进入目标选择/写入流程，不报成功。不得沿用 Linux `.forest-*` 静默不计数。
  4. 写前能力检查：目标必须支持单文档无覆盖新建、关闭后重开读回与身份核验；不满足/严格离线无法确认本地目标即 `TARGET_UNVERIFIABLE`，**写前能力不满足且确定未写入目标**时证据为 `PRE_WRITE_NO_WRITE_PROVEN`/`NO_COMMITTED_TARGET_PROVEN`、`residue=NOT_WRITTEN`，映射 `NOT_SUBMITTED`（可携原 `safeError`），不得与写后身份无法确认混同；禁止持久目录授权、明文暂存和自动同步。
  5. 用独立导出输入、正式默认参数与随机盐/nonce 生成 RMVAULT1 v1 密文（不实现算法），只写密文；写入检测短写/伪长度/无限流/撤权/替换；关闭写入句柄后重开同一目标文档，校验身份/版本未变，完整读回并认证解密，解析后按 `C-I02`/`C-I05` 比较：
     - 成员集合、逻辑路径、类型完全一致；
     - 每个成员字节长度与逐文件内容摘要一致（未改头像/附件逐字节一致，不自动重绘/重编码/删元数据）；
     - 必要时间与格式语义一致：tar 成员 mtime、gzip 头时间、文件系统时间、资料业务日期分开；按 `timePolicy` 判定。**XC-03/GAP-015 暂定样本规则**：tar 成员 `mtime=0` 视为“原时间不可恢复”，且无法区分真实纪元零（不补导出时刻）；非零秒值单列比较/报告；gzip 头时间与文件系统时间、业务日期互不替代。**未冻结规则不得判定正式导出通过**：当前仅允许 `UNFROZEN_PROVISIONAL_XC03`，正式 `SUCCESS` 不可达，I05/G4 继续阻断；仅当三端冻结并更新契约/批准 `FROZEN_APPROVED` 后才能通过。
     - 排除项与范围报告一致；无隐藏/回收站/`ai/`/`tools/`/链接/临时项；源库未变；无明文暂存。
  6. 写后读回任一步失败/不确定均保留源库、不显示成功，并按**写阶段+证据**分列，不得单凭 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 认定未提交或已证明失败：写前可证明未写入→`NOT_SUBMITTED` + `NOT_WRITTEN`/`PRE_WRITE_NO_WRITE_PROVEN`；写后无法确认/回执丢失/写后身份无法确认→`OUTCOME_UNKNOWN`（或核实仍未知）+ `POSSIBLY_COMPLETE_RECEIPT_LOST`/`POST_WRITE_UNCONFIRMED`，先只读核实，禁止盲重试/覆盖/删除，**不得走确定失败文案**；已明确失败且外部有残留→`FAILED` + `EXPLICIT_FAILURE_WITH_EXTERNAL_RESIDUE`，按状态披露残留/清理；无法确认外部清理→`CleanupStatus.ATTEMPTED_UNCONFIRMED` 并明确告知可能仍存在/云端留存，不宣称清理成功。`reconcile` 只能只读重读/重开核实，不能重复导出/覆盖/删除目标；只读核实与重试写入严格分开；区分无需解密的只读存在性核验（如目标存在/登记）与须有效授权/重认证的内容核实（重开、认证解密、清单/摘要比较）；核实授权失效只能映射未知/失效证据，不能据此判失败。结果未知保持遮盖；会话已锁/设备禁止期间保持锁定/遮盖且不展示旧结果、不开放动作，重新认证且有新绑定后才允许适用结果动作；锁定失效回执不可复用，不呈现旧内容/旧成功。
- **导出成功可判定条件表**（全部为真才算成功；当前除时间冻结项外可设计判定）：

| 条件编号 | 判定条件 | 失败/未知处理 |
|---|---|---|
| EX-01 | 源快照一致：`VaultVersion`/`snapshotDigest` 与源前后一致，始终为同一 `VaultId` | `STALE_VERSION`/`CONFLICT` 失败，不报成功 |
| EX-02 | 目标写入完成且关闭后重开成功，同一文档身份/版本未被替换 | `TARGET_UNVERIFIABLE`/`VERIFICATION_FAILED`，披露残留 |
| EX-03 | 完整读回并通过 RMVAULT1 v1 认证解密（仅默认参数） | `AUTH_FAILED`/`UNSUPPORTED_FORMAT`/`VERIFICATION_FAILED` |
| EX-04 | 成员集合、逻辑路径、类型完全一致且无范围外/排除项 | `VERIFICATION_FAILED`，不删源库 |
| EX-05 | 每成员字节长度与逐文件内容摘要一致（含既有头像/附件原字节） | `VERIFICATION_FAILED` |
| EX-06 | 格式语义与时间语义按冻结规则一致（三时间层分开；XC-03/GAP-015 未冻结则 `BLOCKED`） | `TIME_SEMANTICS_UNFROZEN`，当前阻断正式成功 |
| EX-07 | 排除类别/跳过报告真实（含 XC-06 `Unknown` 非零、范围内不可读即失败） | 失败，不报成功 |
| EX-08 | 源库未被删除/改写，无明文暂存；外部残留/云端留存已披露 | 记录失败原因与残留，非成功 |
| EX-09 | `timePolicy == FROZEN_APPROVED` 且 EX-01–EX-08 全真 | 当前不可达；`UNFROZEN` 只能 `BLOCKED` |

- **结果分类（按写阶段与证据，不按错误码单独归类）**：

| 类别 | `ExportOutcome`/结果证据 | 外部残留/提示 | 结果页动作/是否可重试 |
|---|---|---|---|
| 写前可证明无提交（写前能力不满足、写前拒绝、取消/IO/撤权但证明未写入；含写前 `TARGET_UNVERIFIABLE` 能力不满足且确定无写入） | `ExportOutcome.NOT_SUBMITTED` 或核实 `EXPORT_CONFIRMED_NOT_COMMITTED`；`evidence=NO_COMMITTED_TARGET_PROVEN`、`evidenceClass=PRE_WRITE_NO_WRITE_PROVEN`、`residue=NOT_WRITTEN`；可携原 `safeError` | 无外部写入残留；不宣称已写或已成功 | `NOT_SUBMITTED`；仅此结果页允许 `START_NEW_EXPORT`（全新流程，重新确认范围、会话、授权与新目标；不覆盖/不自动重试）与 `DISMISS` |
| 写后无法确认（回执丢失、写后取消/IO/撤权、写后身份无法确认、核实授权失效或仍未知） | `ExportOutcome.OUTCOME_UNKNOWN` 或 `EXPORT_STILL_UNKNOWN`/`EXPORT_RECONCILE_INVALIDATED`；`evidenceClass=POST_WRITE_UNCONFIRMED`；不得判失败/未提交 | `POSSIBLY_COMPLETE_RECEIPT_LOST`/`UNKNOWN`/`TARGET_UNVERIFIABLE`；披露残留/云端留存；授权失效仅证据 `AUTHORIZATION_LOST`，不据此判失败 | `UNKNOWN_OUTCOME`；有效上下文仅只读核实/关闭；锁定/设备禁止期间不展示旧结果/不开放动作，重新认证新绑定后仅适用白名单；不重试/覆盖/自动删除 |
| 已明确失败且有外部残留（读回成员/摘要/时间/排除不符、已确认失败且已有外部残留等） | `ExportOutcome.FAILED`；`evidenceClass=EXPLICIT_FAILURE_WITH_EXTERNAL_RESIDUE`；**单独 `FAILED` 不开启新导出** | 按状态报告残留/清理未确认/云端留存 | `FAILED`；仅关闭/只读核对/人工处理提示；`CLEANUP_EXTERNAL` 仅用户自行处理提示，不授予删除/覆盖；禁止 `START_NEW_EXPORT`，不自动重试/覆盖/删除 |
| 时间规则未冻结且其余验证满足 | `ExportOutcome.BLOCKED(TIME_SEMANTICS_UNFROZEN)` 或 `EXPORT_VERIFIED_PENDING_TIME`；`evidenceClass=VERIFIED_PENDING_TIME` | 已写密文存在但不标正式成功；披露云端留存 | `BLOCKED_TIME_RULE` 仅 `DISMISS`；即使其余验证满足也不提供只读核实/清理/重选/新导出/重试 |
| 已证明成功（未来） | `ExportOutcome.SUCCESS`/`EXPORT_PROVEN_SUCCESS`；`evidenceClass=VERIFIED_SUCCESS` | 正式成功；当前不可达 | 本结果页仅 `DISMISS`；退出后正常独立入口不受影响；本页不提供 `START_NEW_EXPORT` |

- **结果确定性分类（“无法确认”≠“已证明失败”，且错误码不能单独决定归类）**：
  - **写前可证明无提交 / 已证明未提交**：`ExportOutcome.NOT_SUBMITTED` 或 `EXPORT_CONFIRMED_NOT_COMMITTED` → `NOT_SUBMITTED`（证据 `PRE_WRITE_NO_WRITE_PROVEN`/`NO_COMMITTED_TARGET_PROVEN`、外部无写入）；**只有 `NOT_SUBMITTED` 结果页允许 `START_NEW_EXPORT`**，新流程必须重新确认范围、会话、授权与新目标，仍不覆盖/不自动重试。`CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 若发生在写前且有证明无写入证据，归此；若发生在写后或无法证明无写入，归无法确认。
  - **无法确认 / 待核实（写后）**：`OUTCOME_UNKNOWN`、`EXPORT_STILL_UNKNOWN`、`EXPORT_RECONCILE_INVALIDATED`、写后 `TARGET_UNVERIFIABLE` 身份无法确认、写后仍未知的取消/IO/撤权 → 证据 `POST_WRITE_UNCONFIRMED`/`STILL_UNRESOLVED`/`TARGET_UNREADABLE`/`AUTHORIZATION_LOST`；不得显示为“已证明未提交”“已证明失败”或成功，不得走确定失败文案；不得据此重试/覆盖/自动删除；保持遮盖/已锁锁定；授权失效不能判失败。
  - **已明确失败且有外部残留**：`FAILED`（如读回 `VERIFICATION_FAILED`、已确认失败且已有外部残留）→ `EXPLICIT_FAILURE_WITH_EXTERNAL_RESIDUE`；不得由错误码 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 单独推断，必须已有失败与残留证据；不得改写成未知/未提交/成功，不自动重试/覆盖/删除，**本结果页不开放 `START_NEW_EXPORT`**。
  - **已证明成功（未来）**：仅 `EXPORT_PROVEN_SUCCESS`/未来 `SUCCESS`，当前因时间规则未冻结不可产生；本结果页仅 `DISMISS`，退出后正常独立入口不受影响。
- **结果到动作白名单与协调层校验**：`ExportOutcomeView.actions` 只能取当前结果对应白名单子集；UI 只能呈现/回传已提供动作，协调层 `handleUserAction` 每次重新校验当前认证会话、设备门/存在性/会话代次/租约、`VaultId`/`expectedVersion`、当前结果、操作/回执绑定与 `DisplayBindingId`，并拒绝伪造动作或越态动作（返回 `INVALID_INPUT`，不改变状态；`LOCKED`/`STALE_SESSION` 等陈旧绑定返回对应封闭错误）。锁定或设备禁止期间不展示旧结果、不开放动作；重新认证且有新绑定后才允许适用结果动作。白名单如下（不得追加）：
  | 当前结果/展示态 | 允许动作（仅此集合） |
  |---|---|
  | `BLOCKED_TIME_RULE`（含 `BLOCKED(TIME_SEMANTICS_UNFROZEN)` 与 `EXPORT_VERIFIED_PENDING_TIME`） | 仅 `DISMISS`；不得提供只读核实、清理、重选目标、新导出或重试入口 |
  | `UNKNOWN_OUTCOME` 且上下文/授权仍有效（`OUTCOME_UNKNOWN`/`EXPORT_STILL_UNKNOWN`/写后 `TARGET_UNVERIFIABLE`） | 仅 `CONTINUE_READ_ONLY_VERIFY`、`DISMISS`；只读核实不写回/不覆盖/不删除/不重试导出 |
  | `UNKNOWN_OUTCOME` 且回执/授权已失效（`EXPORT_RECONCILE_INVALIDATED`、失效回执；仅重新认证且新绑定后） | 仅 `RESELECT_TARGET_READ_ONLY`（新选择器只做只读核对）、`CLEANUP_EXTERNAL`（仅用户自行处理提示，不授予删除/覆盖，只读选择器不得变成删除授权）、`DISMISS`；不得按旧目标重开、不得 `CONTINUE_READ_ONLY_VERIFY`/`START_NEW_EXPORT`；锁定/设备禁止期间不展示旧结果/不开放动作 |
  | `NOT_SUBMITTED`（写前已证明无提交，含写前 `TARGET_UNVERIFIABLE` 能力不满足且确定无写入） | `START_NEW_EXPORT`（全新流程，重新确认范围/会话/授权/新目标，不覆盖/不自动重试）、`DISMISS` |
  | `FAILED`（仅已明确失败且有外部残留） | 仅 `CLEANUP_EXTERNAL`（用户自行处理提示，不授予删除/覆盖）、`RESELECT_TARGET_READ_ONLY`（只读核对）、`DISMISS`；**不得 `START_NEW_EXPORT`**；单个 `FAILED` 不开启新导出 |
  | 未来 `SUCCESS`（当前不可达；本页仅关闭） | 仅 `DISMISS`；退出本结果页后正常独立入口不受影响；本页不提供 `START_NEW_EXPORT` |
  任何伪造、重复使用旧 `DisplayBindingId`、从旧结果复制到新任务、或越态请求（例如在 `FAILED`/`UNKNOWN_OUTCOME`/`BLOCKED_TIME_RULE`/`SUCCESS` 上伪造 `START_NEW_EXPORT`，或在任何状态伪造删除/覆盖动作）均被协调层拒绝且无副作用；删除/覆盖/自动重试永不在任何结果动作白名单中，也不得由 `CLEANUP_EXTERNAL` 自动执行；只读核实与重试写入严格分开。

- **范围预览失败闸门**：`SCOPE_PREVIEW_FAILED(error)` 只返回 `SafeError`，不生成正常 `ScopeSummary`/`ExportReport`/`ExportResultSummary`；C-U05 渲染 `SCOPE_FAILED(error)`，不提供 `UA-E02` 目标选择/写入动作，协调层拒绝进入写入流程，直至用户显式重试并获 `SCOPE_PREVIEW_OK`。失败不得降级为 0 跳过、静默缩小范围或部分导出。
- **ExportReport 最小字段与展示投影**：`ExportReport` 只允许 `resultKind`、`evidenceClass`、`safeError`、`scopeSummary`（仅正常范围可用）、`verificationSummary`（封闭聚合布尔）、`timeRule`、`targetLabel`（仅应用定义 `SafeTargetLabel` 枚举，永不回显原始文件名/提供方名/URI/路径）、`residue`（封闭状态/提示）、`cloudRetentionNoticeKey`；**禁止**携带或经事件间接携带 `ExportReceipt`、任何授权/票据/句柄、原始文件名、提供方名、URI、路径、原始异常、成员清单、逐文件路径/摘要或库内容。`ExportOutcomeView` 仅由 `ExportResultSummary` 白名单字段与 `List<ExportActionOffer>` 组成，是唯一允许进入 UI/事件/屏态的投影；不得透传追加字段；`actions` 必须按当前结果动作白名单生成，仅 `NOT_SUBMITTED` 结果页可含 `START_NEW_EXPORT`，不得包含未授权/越态动作。
- **回执与 UI 动作隔离**：`ExportReceipt` 仅为进程内协调层持有的内部核实凭据，**不得出现在 C-U05 状态、`ExportReport`、`ExportResultSummary`、`ExportOutcomeView`、任何事件或日志中**。UI 只收到 `ExportActionOffer(action, displayBinding)` 并发回 `ExportUserActionRequest(action, displayBinding)`（`DisplayBindingId` 非秘密、非回执、非授权；复制不构成权限）。协调层 `handleUserAction` 必须先校验当前结果动作白名单与不变量（伪造/越态动作拒绝且无副作用）、当前已认证会话身份/会话绑定、设备门/存在性、`VaultId`、`expectedVersion`、会话代次/租约及内部操作/收执与当前 `displayBinding` 绑定；校验失败返回 `INVALID_INPUT`/`LOCKED`/`STALE_SESSION` 等封闭错误，旧动作不得作用于当前或新任务。`BLOCKED_TIME_RULE` 仅允许 `DISMISS`；未知结果仅在当前结果仍有效授权时允许 `CONTINUE_READ_ONLY_VERIFY`（只读核实），失效后不得按旧目标重开，用户新选仅可只读核对或人工处理提示，禁止未知态重试/覆盖/自动删除；仅 `NOT_SUBMITTED` 结果页允许 `START_NEW_EXPORT`（全新流程重新确认范围/会话/授权/新目标），`FAILED` 本页不开放新导出，未来 `SUCCESS` 本页仅 `DISMISS`、退出后独立入口不受影响。锁定或设备禁止期间不展示旧结果、不开放动作；重新认证且有新 `DisplayBindingId` 绑定后才允许适用结果动作。锁、切库、旋转/重建、回执失效、取消、设备门改变或开启新任务时立即更换/作废旧 `DisplayBindingId` 与内部任务绑定；UI 未重新从当前结果获得新 action offer 前不得执行动作。回执失效后的新选择只走 `RESELECT_TARGET_READ_ONLY`/`CLEANUP_EXTERNAL`（只读核对/用户自行处理提示，不授予删除授权），禁止自动写回、覆盖、删除或重试导出；只读选择器不能变成删除授权。
- **导出结果 → UI 状态映射（不得混同）**：

| 内部结果 | C-U05 展示状态 | 约束 |
|---|---|---|
| `ExportOutcome.BLOCKED(TIME_SEMANTICS_UNFROZEN, ...)` 或 `ExportReconcileOutcome.EXPORT_VERIFIED_PENDING_TIME(...)` | `BLOCKED_TIME_RULE(summary: ExportResultSummary, actions)` | 当前时间规则未冻结且其余验证满足仍仅 `DISMISS`；正式成功暂不可判定；**不是** `UNKNOWN_OUTCOME`、`NOT_SUBMITTED` 或未来 `SUCCESS` |
| `ExportOutcome.OUTCOME_UNKNOWN` 或 `ExportReconcileOutcome.EXPORT_STILL_UNKNOWN(...)`（上下文有效）或写后 `TARGET_UNVERIFIABLE` | `UNKNOWN_OUTCOME(summary: ExportResultSummary, actions)` | 写后无法确认；不得走确定失败文案/判失败；仅安全展示摘要/残留提示/动作；有效授权时仅 `CONTINUE_READ_ONLY_VERIFY`/`DISMISS`；receipt 留在协调层，不在 UI/事件；保持遮盖/锁定，不报成功/失败/已证明未提交；不重试/覆盖/自动删除 |
| `ExportReconcileOutcome.EXPORT_RECONCILE_INVALIDATED`/失效上下文 | `UNKNOWN_OUTCOME`（失效安全展示，仅重新认证且新绑定后） | 授权失效不能判失败；receipt 不可复用；旧目标不得重开；仅 `RESELECT_TARGET_READ_ONLY`/`CLEANUP_EXTERNAL`（用户自行处理提示，不授予删除授权）/`DISMISS`；锁定/设备禁止期间不展示旧结果/不开放动作；新选择只读核对或人工处理提示；已锁/失效保持锁定 |
| `ExportOutcome.NOT_SUBMITTED`（写前可证明无提交，含写前 `TARGET_UNVERIFIABLE` 确定无写入）或 `ExportReconcileOutcome.EXPORT_CONFIRMED_NOT_COMMITTED(...)` | `NOT_SUBMITTED(summary: ExportResultSummary, actions)` | 已证明未提交/写前无写入证据（`PRE_WRITE_NO_WRITE_PROVEN`/`NO_COMMITTED_TARGET_PROVEN`）；**仅此结果页允许 `START_NEW_EXPORT`**（全新流程重新确认范围/会话/授权/新目标，不覆盖/不自动重试）与 `DISMISS`；区别于未知、时间阻断、失败及未来成功 |
| `ExportReconcileOutcome.EXPORT_PROVEN_SUCCESS(...)`（仅 FROZEN_APPROVED 且全条件）或 `ExportOutcome.SUCCESS` | `SUCCESS(summary: ExportResultSummary, actions)` | 当前不可产生；当前未冻结只能走 `BLOCKED_TIME_RULE`；未来本页仅 `DISMISS`，退出后正常独立入口不受影响 |
| `ExportOutcome.FAILED` 或 `ExportReconcileOutcome.EXPORT_PROVEN_FAILURE(...)`（仅已明确失败且有外部残留） | `FAILED(error, summary, actions)` | 安全错误+封闭结果摘要+残留提示；不含路径/URI/原始异常/成员清单/回执；仅 `CLEANUP_EXTERNAL`（提示不授权删除）/`RESELECT_TARGET_READ_ONLY`/`DISMISS`；**本页不开放 `START_NEW_EXPORT`**；不自动重试/覆盖/删除 |
| `TARGET_UNVERIFIABLE` 写前能力不满足且确定无写入 | `NOT_SUBMITTED(error/summary, actions)` | 证据 `PRE_WRITE_NO_WRITE_PROVEN`/`NO_COMMITTED_TARGET_PROVEN`、`residue=NOT_WRITTEN`；仅此写前无写入情形适用 `START_NEW_EXPORT`/`DISMISS`；不得走确定失败文案 |
| `TARGET_UNVERIFIABLE` 写后身份无法确认 | `UNKNOWN_OUTCOME(summary, actions)` | 证据 `POST_WRITE_UNCONFIRMED`/`STILL_UNRESOLVED`/`TARGET_UNREADABLE`；不得走确定失败文案；有效授权仅只读核实/关闭；锁定/设备禁止不展示旧结果/不开放动作，重新认证新绑定后仅适用动作 |

- **核实（`ExportReconcileOutcome`）与回执生命周期**：`ExportReceipt` 仅用于进程内对本次未知结果做只读核实，不进入 UI/日志/可序列化状态、不作为重试写入许可；`PickerTicket`/`TransferGrant` 为一次性授权，在返回/打开时已消费或随 close/失败/锁/设备门改变撤销，核实不得复用它们重新打开或写入。`reconcile` 需要显式非空 `ExportReconcileContext.ExistingSession(grant)`；锁/切库/旋转/进程重建/设备安全门/设备禁止后旧 grant 与 receipt 均失效，**禁止可空授权绕过**；**锁定/失效回执不可复用**；锁定或设备禁止期间不展示旧结果、不开放动作，重新认证且有新 `DisplayBindingId` 绑定后才允许适用动作。核实调用在上下文有效且 receipt 未失效时**不消费 receipt**，可重复只读执行，但绝不重写/覆盖/删除/重试导出；只读核实与重试写入严格分开。区分 `PRESENCE_ONLY_NO_DECRYPTION` 只读存在性核验（无需解密）与 `CONTENT_VERIFICATION_REQUIRES_REAUTH` 内容核实（重开、认证解密、清单/摘要比较须有效授权/重认证）；失效上下文不能做内容核实，不按旧目标重开；核实授权失效不能据此判失败。
  - `EXPORT_PROVEN_SUCCESS`：仅当 EX-01–EX-09 全真且 `timePolicy=FROZEN_APPROVED` 时可证明正式成功；当前 GAP-015/XC-03 未冻结，本实现不得返回该变体（正式 `SUCCESS` 仍不可达）；未来本页仅 `DISMISS`，退出后独立入口不受影响。
  - `EXPORT_VERIFIED_PENDING_TIME`：当前未冻结策略下，能重开并认证解密目标且清单/摘要/格式/排除等均一致时返回；证明目标密文完整可验证但**不是正式成功**，映射为 UI `BLOCKED_TIME_RULE`（区别于未知、未提交及未来成功），`actions` 仅 `DISMISS`，`evidenceClass=VERIFIED_PENDING_TIME`、`residue.evidence=COMPLETE_TARGET_VERIFIED`，保留时间阻断与云留存披露；UI 仅得安全摘要，不含 receipt/路径/成员清单/原始文件名。
  - `EXPORT_CONFIRMED_NOT_COMMITTED`：能证明写前未发生目标写入/无已提交导出（如写前能力不满足且确定无写入、写前失败/取消/IO/撤权且证据证明未写）；映射为 UI `NOT_SUBMITTED`（区别于未知、时间阻断、明确失败及未来成功）；`residue.evidence=NO_COMMITTED_TARGET_PROVEN`、`evidenceClass=PRE_WRITE_NO_WRITE_PROVEN`、`external.presence=NONE_CONFIRMED`（外部写入分类 `NOT_WRITTEN`）；不得由写后 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 推断，外部若有残留则不得归此；**仅此结果页允许 `START_NEW_EXPORT`**（重新确认范围/会话/授权/新目标，不覆盖/不自动重试）与 `DISMISS`，不删源库、不声称成功。
  - `EXPORT_PROVEN_FAILURE`：只读核实确认目标身份、快照绑定及读回完整性后，有明确证据证明同一目标已写出但内容不符合预期（例如成员摘要不符）。返回 `VERIFICATION_FAILED`、`residue.evidence=TARGET_MISMATCH_PROVEN` 和 `evidenceClass=EXPLICIT_FAILURE_WITH_EXTERNAL_RESIDUE`，映射 `FAILED`。终止本次核实并作废原动作绑定，按失败白名单投影。不得重新写入、覆盖、删除或从本页开启新导出。身份变化、短读、无权读取或仅有 I/O 错误均不能单独证明摘要不符，按仍未知或授权失效处理。
  - `EXPORT_STILL_UNKNOWN`：写后当前无法证明成功或未提交（如回执丢失、写后取消/IO/撤权、写后 `TARGET_UNVERIFIABLE` 身份无法确认、目标暂时不可重开/状态不确定/上下文暂不可用）；`evidenceClass=POST_WRITE_UNCONFIRMED`、`continueReadOnly=true`；允许在 receipt/context 仍有效时用户经安全展示动作再次调用只读 `reconcile` 继续核实；映射 UI `UNKNOWN_OUTCOME`，有效上下文中仅 `CONTINUE_READ_ONLY_VERIFY`/`DISMISS`，禁止盲重试/覆盖/重写/自动删除，仍未知时保留待核实与残留披露；receipt 仅协调层持有；未知阶段保持遮盖，已锁/设备禁止保持锁定/遮盖，不展示旧结果/不开放动作；不得走确定失败文案。
  - `EXPORT_RECONCILE_INVALIDATED`：锁后/进程重建/旋转/切库/设备安全门/上下文不匹配导致 receipt 与临时单文档授权失效；`residue.evidence=AUTHORIZATION_LOST`、`evidenceClass=POST_WRITE_UNCONFIRMED`，**授权失效不能据此判失败/未提交**；旧 UI 回调/旧展示动作不得显示结果或作用于新任务；失效回执不可复用，**不得按旧目标重开**，不能自动重新打开目标核实；锁定/设备禁止期间不展示旧结果/不开放动作，重新认证且有新绑定后才允许适用动作；因禁止持久化口令、URI、路径或提供方授权，安全重读路径仅为 `NEW_PICKER_ROUTE_READ_ONLY_VERIFY_OR_CLEANUP`：向用户披露目标可能仍存在/部分/未知及云端可能留存，用户可通过**新的**选择器流程仅作只读核对或人工处理提示（`RESELECT_TARGET_READ_ONLY`/`CLEANUP_EXTERNAL`；人工清理仅为用户自行处理提示，不授予删除/覆盖权限，只读选择器不能变成删除授权），**禁止自动写回/覆盖/重试导出/自动删除**；不得自动重开/删除源库，也不得假定已落盘目标回滚。
  - 回执随进程丢失时：新进程只允许从锁定首帧与安全状态/用户新选择路径开始，不恢复旧收据、口令或 URI；若无法确认目标内容，保持未知/残留证据，不报成功；无法确认、写前无提交与已明确失败分别呈现，不相互转换；`FAILED` 本页不开放新导出，`SUCCESS` 本页仅关闭，退出后正常独立入口不受影响。
- **有效期/撤销与幂等**：导出任务绑定当前设备门 `ALLOW`、`SessionGrant`/`VaultId`/`expectedVersion` 与一次性 `TransferGrant`；设备 `SAFETY` 优先于写阻断，先遮盖撤销且不询问口令/解密/导出，不显示旧结果/不开放动作；单独 `WRITE_BLOCK` 首版暂停业务入口、不写目标、不授予解密/普通浏览/导出/迁移；锁/切库/取消/超时/改密确认提交立即撤销任务及旧回调，旧导出结果/旧 `DisplayBindingId`/旧动作不得在新会话或新任务呈现/生效；锁定或设备禁止期间不展示旧结果、不开放动作，重新认证且有新绑定后才允许适用动作；`exportSecret` 用后失效；`ExportReceipt` 仅由进程内协调层保管并用于该次未知结果只读核实，不进入 UI/日志/可序列化状态，不重复用于新导出，锁定/失效后不可复用；`reconcile` 只读重开核验，不重写/覆盖/删除目标，不产生第二次成功事件；已落盘外部目标不能因锁/取消/设备门变化假定回滚；`ExportReport`/`ExportOutcomeView` 不含内部核实凭据；动作白名单与协调层校验贯穿所有状态；仅 `NOT_SUBMITTED` 本页可开启新导出，`FAILED` 不开启，未来 `SUCCESS` 本页仅关闭、退出后独立入口不受影响；恢复设备资格不恢复旧授权。
- **失败与重试汇总**：`AUTH_FAILED`、`UNSUPPORTED_FORMAT`、`LIMIT`、`PERMISSION_REVOKED`、`CANCELLED`、`IO_FAILURE`、`VERIFICATION_FAILED`、`TARGET_UNVERIFIABLE`、`RESULT_UNKNOWN`、`TIME_SEMANTICS_UNFROZEN`、`STALE_VERSION`、`WRONG_LIBRARY`、`UNRESOLVED_EDIT`、`LOCKED`、`STALE_SESSION`、`CONFLICT`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；均不泄露路径/提供方错误/原始异常/人名/内容/原始文件名；安全标签不回显原始文件名；不自动重试/覆盖/删除；未知态不重试/覆盖/删除；区分写前无提交、写后无法确认、已明确失败且有外部残留；不得单凭 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 认定未提交或已证明失败；授权失效不能判失败；只读核实与重试写入严格分开；人工清理仅提示不授权删除。
- **证据与依赖**：SP-002、SP-003、SP-004、SP-005、SP-022、SP-023、SP-026、SP-034、SP-035、SP-050、SP-079、SP-081；TC-001、TC-002、TC-007、TC-008、TC-009、TC-014、TC-022、TC-033；依赖 C-S04、C-I01/I02/I03、K01、V01/V02、F01/F02（不在当前输入范围）与三端时间/格式冻结（未决）。

## 8. M 线契约

### C-M01 原始字节与可编辑投影（DocumentProjection）

- **所有者/实现/调用方**：A03；M01 实现（字符串/字节规则不依赖平台 I/O）；调用方 M04、I02/I04/I05、U03/U04。
- **签名**：

```text
record RawDocument(bytes: MemoryBytes, digest: ContentDigest) // 会话内瞬时、非可序列化、不可日志
enum ReadOnlyReason { UNSUPPORTED_STRUCTURE, COMPLEX_YAML_OR_ALIAS, DUPLICATE_KEY, UNCLOSED_FRONTMATTER, NON_UTF8, LIMIT }
sealed Projection(state: Editable | ReadOnly(reason) | Rejected(reason: SafeErrorCode)) {
  Editable(fields: Map<FieldKey, FieldDisplayValue>, body: TextProjection, baseline: DocumentBaseline)
}
record ParseLimits(maxBytes: uint64, maxDepth: uint32, maxAliases: uint32, maxTicks: Tick)
port DocumentProjection {
  project(raw: RawDocument, limits: ParseLimits): Projection
  applyEdits(p: Projection.Editable, edits: List<Edit>): EditWriteOutcome // 仅目标字段/行变更并重新校验，未改字节原样保留
  verifyNoSilentRewrite(before: RawDocument, after: RawDocument, allowedDiff: AllowedDiff): RewriteVerdict
}
```

- **前置/后置与状态变化**：字节保真层保留 BOM、CRLF/LF、末尾换行有无、注释、未知字段及原值、行尾空白；编辑只改目标字段/正文行，其余字节不动；`applyEdits` 返回的新原始字节必须重新解析校验，失败则拒绝提交，不回退/静默修正。Linux 基线 `Document` 支持字符串/字符串列表标量字段并逐行保留，Android 不照搬其 `BaseLoader` 宽松解析为可编辑；未知/不支持结构（任意 YAML 类型构造、别名/锚点、嵌套结构、重复键、深层结构、未闭合 frontmatter、非 UTF-8 等）明确 `ReadOnly` 或 `Rejected`，**绝不静默重写**；原件字节始终保留在库中。笔记基线上限 5 MiB（Android 可更严并提前告知）。不得接触未认证流或在投影中保存明文草稿到磁盘。
- **有效期/撤销**：`RawDocument`/投影仅属于当前已认证会话/快照；锁/切库/关闭即丢弃引用；不在 UI 保存状态/日志中保存原文字节或解析字段。旧快照投影不能提交到新版本（由 C-V02 拒写）。
- **失败与重试**：`READ_ONLY`（可浏览不可改）、`UNSUPPORTED_FORMAT`（结构/格式不支持）、`LIMIT`（深度/别名/字节/时间超限）、`CONFLICT`/`STALE_VERSION`（提交基版本过期由 M04/V02 返回）、`INVALID_INPUT`；错误不携带正文/字段值；只读/拒绝不重试改写，用户可只读查看或选择支持结构。
- **证据与依赖**：SP-032、SP-033、SP-052；TC-015、TC-023、TC-033；依赖 F02 Markdown 夹具（不在当前输入范围）；不实现解析器。

### C-M02 稳定人物身份、同名消歧与内存搜索（PersonDirectory）

- **所有者/实现/调用方**：A03；M02/M03 实现（搜索为纯内存规则）；调用方 U03、M03/M04、应用搜索协调。
- **签名**：

```text
record DisambiguationHint(org: String?, role: String?, location: String?) // 最小非头像消歧字段；可空
record PersonSummary(personId: PersonId, displayName: String, hint: DisambiguationHint)
record PersonDetail(personId: PersonId, summary: PersonSummary, contentIds: List<ContentId>, readState: ReadState)
record SearchQuery(text: String, limit: uint32)      // 仅内存；不持久化、不写日志
record SearchHit(personId: PersonId, summary: PersonSummary, matchedField: FieldKey, snippet: String)
port PersonDirectory {
  list(snapshot: VaultSnapshot, lease: AsyncLease): PersonListOutcome
  detail(snapshot: VaultSnapshot, personId: PersonId, lease: AsyncLease): PersonDetailOutcome
  search(snapshot: VaultSnapshot, query: SearchQuery, lease: AsyncLease): SearchOutcome
}
```

- **前置/后置与状态变化**：`PersonId` 在 `VaultId` 内稳定且唯一，不由显示名派生；Linux 基线逻辑人物键为 `people/<stem>.md` 的 stem（小写字母数字连字符、≤64，头像按 `<stem>.jpg` 关联），随机 `.enc` 对象 ID 只是索引值而非人物 ID；Android 的 `PersonId` 由 V/M 适配层把该逻辑条目身份映射为不透明 ID，UI 不接收真实路径，不向 Markdown 写入额外字段；内容编辑/显示名修改不改 ID；若未来支持逻辑路径改名需另立映射审查并保持 ID，本首版不允许静默改路径。同名/同别名显示名的不同人物必须保持不同 `PersonId`，列表/搜索结果不得合并，按 `hint`（组织/角色/地点等最小字段）和确定性排序消歧；不依赖头像解码。搜索只读当前内存快照，不建立持久全文索引、历史、最近查询或设置；`placeholder` 空结果为空态，不报错；结果/查询携带并校验租约，锁/切库/过期后丢弃引用、不可读。Linux 搜索匹配字段、排序与同名消歧实现未在 A02 中确认（`UNCONFIRMED`），不把文档声称当 Android 规则；待 F02 冻结预期结果。
- **有效期/撤销**：列表/详情/搜索与快照/租约同生命周期；`revokeAll` 后旧结果不能呈现/提交；新认证不恢复旧查询。无头像/附件进入搜索结果缓存。
- **失败与重试**：`LOCKED`、`STALE_SESSION`、`CANCELLED`、`NOT_FOUND`、`LIMIT`（结果/文本上限）；无自动重试；同名冲突不是错误但必须可区分。
- **证据与依赖**：SP-050（不依赖未批准解码）、SP-075（锁后回调）；TC-018、TC-021、TC-022、TC-033；A02 的 AS-009 没有独立 SP 映射，已在本文件第 12 节登记缺口建议；依赖 C-V01、C-S01/C-S03、F02（不在当前输入范围）。

### C-M03 今天与排程（TodaySchedule）

- **所有者/实现/调用方**：A03；M02/M04 实现；调用方 U02、U04、M04。
- **签名**：

```text
enum DueBucket { OVERDUE, TODAY, UPCOMING }
enum TodaySection { CONTACTS, UPCOMING, TASKS, QUIET, RECENT, BAD_FIELDS } // 对齐 Linux 语义分区，不强迫页面分块样式
enum TodayActionKind { POSTPONE_CONTACT, DROP_PLAN, SKIP_CONTACT, MARK_DATE, RECORD_CONTACT }
record TodayItem(personId: PersonId, displayName: String, commitment: String, dueDate: BusinessDate?, bucket: DueBucket, section: TodaySection, completed: Boolean, actionKind: TodayActionKind?)
record TodayView(today: BusinessDate, items: List<TodayItem>, badFields: List<SafeFieldNotice>, focusTarget: FocusTarget) // 最紧迫在前；坏字段只报告不静默修
enum PostponeDays { D1, D3, D7, D30 } // 与 Linux POSTPONE_DAYS=(1,3,7,30) 对齐；首版页面只暴露这些选项
sealed ScheduleActionOutcome {
  PROPOSED(proposal: EditProposal, nextFocus: FocusTarget)
  REJECTED(error: SafeError)
}
port TodaySchedule {
  load(snapshot: VaultSnapshot, clock: Clock, lease: AsyncLease): TodayViewOutcome
  complete(snapshot: VaultSnapshot, personId: PersonId, expectedVersion: VaultVersion, clock: Clock, grant: SessionGrant): ScheduleActionOutcome
  postpone(snapshot: VaultSnapshot, personId: PersonId, days: PostponeDays, expectedVersion: VaultVersion, clock: Clock, grant: SessionGrant): ScheduleActionOutcome
  perform(snapshot: VaultSnapshot, personId: PersonId, action: TodayActionKind, expectedVersion: VaultVersion, clock: Clock, grant: SessionGrant): ScheduleActionOutcome
}
```

- **前置/后置与状态变化**：只通过注入 `Clock` 获取本地日历日期/单调时间，不读系统时钟；F02 固定业务日期 2027-03-05 作为跨工位基准样本日期（与文件时间、归档时间、gzip 头时间分开），闰日（如 2024-02-29）、跨年/月末另行按日历日期精确计算；`TodayItem` 按紧迫度（逾期→今日→未来）、再按稳定排序展示，保留原日期值/数据键格式，不静默改字段。Linux `Today.build(people, today, due_days)` 基线返回 contacts/upcoming/tasks/quiet/recent/bad_fields，动作含 postpone_contact/drop_plan/skip_contact/mark_date/record_contact；Android 契约映射为 `TodayView`/`TodayActionKind`，坏日期/字段进入 `badFields` 或只读拒绝而非自动修正；持久标记如“生日”及数据键不随界面语言翻译，界面双语只翻译标签。完成/推迟 1/3/7/30 天生成版本化 `EditProposal`（通过 M04/V02 提交，带预期版本）；成功后返回可预测的下一焦点（下一项或空态焦点），冲突/旧版本不覆盖。只读加载无写副作用。
- **有效期/撤销**：加载与动作绑定当前快照/会话/租约；锁/切库/过期丢弃结果；完成/推迟提交受提交点与租约校验。无自动写回或重试。
- **失败与重试**：`LOCKED`/`STALE_SESSION`/`STALE_VERSION`/`CONFLICT`/`READ_ONLY`/`LIMIT`/`IO_FAILURE`/`RESULT_UNKNOWN`（提交未知先核实）；加载失败可由用户显式重试；不改变原数据除非提交成功。
- **证据与依赖**：SP-023、SP-032；TC-011、TC-015、TC-033；依赖 C-V01/C-V02、C-M01/C-M04、C-S03、F02（不在当前输入范围）与固定时钟测试替身。

### C-M04 内容展示与编辑语义（ContentAndEdit）

- **所有者/实现/调用方**：A03；M01/M04 实现（U03/U04 展示）；调用方 U03/U04、I02/I05（字节保真清单）。
- **签名**：

```text
enum DecodeAdmission { NOT_APPROVED, APPROVED_FOR_DISPLAY }
sealed AvatarView { INITIALS(text: String) | DECODED_IMAGE(opaque: Unit) }
record AttachmentView(contentId: ContentId, byteLength: uint64, digest: ContentDigest, displayName: String) // 不暴露路径
record ContentView(contentId: ContentId, kind: MARKDOWN|ASSET, markdownText: String?, attachment: AttachmentView?, readOnly: ReadOnlyReason?, source: SourceLabel)
record EditProposal(personId: PersonId?, targetContentId: ContentId, baseVersion: VaultVersion, edits: List<Edit>, expectedGrant: SessionGrant)
sealed EditOutcome { SAVED(newVersion: VaultVersion) | NOT_COMMITTED(error: SafeError) | UNKNOWN(receipt: OpId) }
port ContentAndEdit {
  avatarFor(person: PersonSummary, admission: DecodeAdmission): AvatarView
  viewContent(snapshot: VaultSnapshot, contentId: ContentId, admission: DecodeAdmission, lease: AsyncLease): ContentViewOutcome
  proposeEdit(snapshot: VaultSnapshot, personId: PersonId, projection: Projection.Editable, edits: List<Edit>, grant: SessionGrant): EditProposalOutcome
  commitEdit(proposal: EditProposal): EditOutcome
}
```

- **前置/后置与状态变化**：
  - 已有头像/附件按原始字节无损处理：导入、存储、导出、显示都不自动重绘/重编码/删除 EXIF/ICC/注释/元数据或改变内容；未修改文件逐字节一致。`DecodeAdmission` 首版默认/唯一允许为 `NOT_APPROVED`（A03 未获解码验收），此时 `avatarFor` 只返回 `INITIALS`（姓名首字），不得调用系统或第三方解码路径、不得产生明文缩略图/缓存/模型输入；损坏/不可解码图片同样不调用解码器直接回退首字。后续如独立验收解码能力须另改契约并复验，不提前启用。
  - 编辑基于 `C-M01` 可编辑投影与 `C-M04` 版本化提案，只修改支持字段/行；只读/不支持结构拒绝编辑 `READ_ONLY`/`UNSUPPORTED_FORMAT`；提交经过 `C-V02` 预期版本与锁裁决，冲突返回 `CONFLICT`/`NOT_COMMITTED`，不覆盖；未保存编辑只存在于 Active 会话内存，不做自动草稿/明文落盘。
  - 只读内容/预览使用受限纯文本或原生 Markdown：不执行 HTML/脚本、不加载远程资源、不自动打开外链；不受信结构不静默呈现为可执行内容。
- **有效期/撤销**：视图/提案随会话、快照、租约撤销；锁立即丢弃未提交提案/草稿并清头像/内容引用与缓存；不宣称内存即时彻底清零。
- **失败与重试**：`AUTH_FAILED` 不适用于内容编辑；`LOCKED`/`STALE_SESSION`/`STALE_VERSION`/`CONFLICT`/`READ_ONLY`/`UNSUPPORTED_FORMAT`/`LIMIT`/`IO_FAILURE`/`RESULT_UNKNOWN`/`UNRESOLVED_EDIT`；未知提交先重读核实；不自动合并/覆盖/转换。
- **证据与依赖**：SP-032、SP-050、SP-051（X06 不进入首版）、SP-052、SP-053、SP-054；TC-015、TC-022、TC-023、TC-033；依赖 C-M01、C-V01/V02、C-S01/S03、F02/F01（不在当前输入范围）。

### C-M05 回收恢复与版本化变更（TrashAndChange）

- **所有者/实现/调用方**：A03；V03/M04/U06 协作实现；调用方 U04/U06、C-V03 的领域侧。
- **签名**：

```text
record TrashItem(trashItemId: TrashItemId, originalName: String, originalPersonId: PersonId?, deletedAtDate: BusinessDate, retention: RetentionDays)
sealed RecoverUiOutcome { RECOVERED(personId: PersonId) | CONFLICT(existing: PersonSummary) | REJECTED(error: SafeError) }
port TrashAndChange {
  listTrash(snapshot: VaultSnapshot, lease: AsyncLease): TrashListOutcome
  requestTrash(personId: PersonId, expectedVersion: VaultVersion, grant: SessionGrant): EditOutcome
  requestRecover(trashItemId: TrashItemId, expectedVersion: VaultVersion, grant: SessionGrant): RecoverUiOutcome
  requestPurge(trashItemId: TrashItemId, expectedVersion: VaultVersion, confirm: ExplicitConfirm, grant: SessionGrant): EditOutcome
}
```

- **前置/后置与状态变化**：回收/恢复/永久删除逻辑语义与 `C-V03` 一致：回收是认证索引映射，无明文回收目录；恢复不覆盖同名/同路径，冲突时返回既有 `PersonSummary` 并保留双方；永久删除必须明确确认且校验归属；保留期 7/30/90/0 由领域显示、V03 执行。编辑和就地修改生成版本化变更，携带基版本，经 C-V02 提交；旧版本拒写，冲突保留既有版本不自动合并；未解决编辑时禁止外部选择器。
- **有效期/撤销**：列表/恢复结果绑定快照/租约；锁后不可读/不可提交；未保存编辑意外锁定时丢弃且不写明文草稿。
- **失败与重试**：`CONFLICT`、`STALE_VERSION`、`LOCKED`、`STALE_SESSION`、`READ_ONLY`、`NOT_FOUND`、`LIMIT`、`IO_FAILURE`、`RESULT_UNKNOWN`；不自动覆盖/合并；恢复重名不是成功但可人工重试解决冲突；未知提交先核实。
- **证据与依赖**：SP-023、SP-030、SP-031（仅继承原则）、SP-032、SP-075；TC-011、TC-013、TC-015、TC-018；依赖 C-V02/V03、C-M01/M02、C-S01/S03。

## 9. U 线契约

### C-U01 屏态、焦点与双语最小契约（ScreenStateContract）

- **所有者/实现/调用方**：A03 定义；D01 提供语义样式/组件 token（不在当前输入范围，D01 将使用同一屏态语义）；D02/U01–U06 实现；调用方 J 用例层与用户。
- **签名**：

```text
enum Locale { ZH_CN, EN }
enum ScreenLoad { LOADING, CONTENT, EMPTY, ERROR(SafeError), CONFLICT(ConflictView), BLOCKED(BlockedView) }
record FocusTarget(screen: ScreenId, element: LogicalElementId, stableKey: String?) // 仅 Active 内存；不跨锁/重建持久化
record ScreenModel(screen: ScreenId, locale: Locale, load: ScreenLoad, focus: FocusTarget?)
port ScreenStateContract {
  validate(model: ScreenModel): ScreenValidation // 缺双语/不可达焦点/敏感字段进入保存状态即拒绝
  actions(screen: ScreenId): List<UserActionId>   // 仅当前状态可达的显式动作
}
```

- **通用状态/交互要求**：四样板（锁屏、今天、人物/编辑、导出）及所有页面均有加载、空态、错误、冲突/阻塞、内容/结果与焦点定义；锁屏空态仅对应 `CONFIRMED_NO_VAULT`，存在锁定库与 `STATE_UNKNOWN` 是不同状态，未知/损坏/凭据区不可用/登记表读取失败绝不渲染空库或初始化入口；设备安全门阻断与设备写阻断不渲染成空库/未知库，安全门阻断不渲染口令输入/导出；每个状态有文字说明，不仅靠颜色；错误只用 `SafeError` 与本地化安全文案；所有可见标签/动作/错误/无障碍描述同时提供中文与英文；支持深浅外观、200% 字体换行不截断关键信息、触控区至少 48dp、正文对比度至少 4.5:1、关键非文字标记至少 3:1、可预测键盘/TalkBack 焦点、减少动态效果；不使用 WebView、远程字体/图片、自动外链或自动复制。HIG 映射：Layout/Typography 表达人名、承诺、日期层级；Buttons/Disclosure controls 突出主操作/明确危险动作；Color/Accessibility 保留焦点与文字对比；Privacy/Motion 立即遮盖且动画不延迟锁定；错误页/空态不得用默认控件拼凑。
- **前置/后置与状态变化**：UI 只渲染当前 `ScreenModel` 并发出显式 `UserAction`；不直接调用平台 I/O、不持有密钥/路径/URI/FD/口令原文；`LOADING` 不得显示旧库/旧会话内容；`EMPTY` 有明确说明与允许动作；`ERROR` 显示安全提示并可返回/重试（仅当错误允许）；`CONFLICT` 展示双方/影响与人工核对动作；`BLOCKED` 展示等待原因（如时间规则未冻结/未解决编辑）；锁定时所有屏态被锁屏模型替换，旧焦点/节点不得保留。
- **有效期/撤销**：`ScreenModel` 为瞬时 UI 状态；不进入 saved state/设置/日志/剪贴板/备份；锁/切库/旋转/进程重建清空，重启只从 `Locked` 首帧渲染。焦点令牌仅逻辑引用，不包含密钥/路径；旋转后不恢复人物/正文焦点。
- **失败与重试**：`STALE_SESSION`/`LOCKED` 触发锁屏；缺失本地化键/不可达焦点校验失败视为构建缺陷，用安全错误态处理，不暴露原始字符串/异常；动作失败按对应安全错误码显示，不伪造成功。
- **证据与依赖**：D01、D02、D03、D04、U01–U06、Q03；SP-011、SP-044、SP-052、SP-056、SP-079、SP-082；TC-003、TC-016、TC-019、TC-021、TC-023；Apple HIG 与 `docs/DEVELOPMENT.md#界面设计与验收`；D01 token 不在当前输入范围，样式数值待 D01；D01 使用同一状态语义。

### C-U02 锁屏样板（LockScreen）

- **所有者/实现/调用方**：A03；D01/D02/U01 实现；调用方 SessionAuthority。
- **签名/状态**：

```text
sealed LockScreenState {
  DEVICE_POLICY_COVERED(noSecretInput: true, noExport: true) // 安全优先：已知失陷/关键控制失败/关键条件无可信依据；优先于写阻断，先遮盖撤销，不询问口令、不解密、不导出、不读库/旧结果
  DEVICE_WRITE_BLOCKED(primaryActions: {RETRY_APPROVED_POLICY_OR_SAFE_EXIT}) // 单独写限制（未准入/未验证/失格）：首版暂停业务入口、密文保全、禁止新建/导入/普通写入/改密/发布；不新授予解密/普通浏览/导出/迁移；存在性态独立
  LOCKED_EMPTY(primaryActions: {CREATE, IMPORT_NO_VAULT_INIT}) // 仅设备门 ALLOW 且 CONFIRMED_NO_VAULT；无 UNLOCK 动作；不显示人/搜索/最近内容
  LOCKED_WITH_VAULT(primaryAction: UNLOCK, secondaryActions: {}) // 仅存在锁定库且非 SAFETY；不显示空库建库/初始化导入；不显示人名/内容
  LOCKED_STATE_UNKNOWN(primaryAction: RETRY_PRESENCE_CHECK) // 状态未知/损坏/凭据区不可用/登记表读取失败；不显示建库/导入/解锁；不得当空库
  AUTHENTICATING                                           // 口令处理中，主操作禁用并说明
  AUTH_ERROR(error: AUTH_FAILED | PASSPHRASE_TOO_SHORT | LIMIT | IO_FAILURE | LOCKED | STATE_UNKNOWN | CONFLICT | STALE_SESSION | DEVICE_NOT_ADMITTED | DEVICE_POLICY_BLOCKED)
  PICKER_RETURN_REQUIRES_AUTH                              // 已有库选择器返回后必须重新认证；不显示旧页面
  INIT_PICKER_RETURN_RECHECK                               // 无库初始化导入返回后重探无库状态与票据；不自动继续
  CHANGE_PASSPHRASE_DISCLOSURE                            // 改密提示旧备份仍可解密；确认提交后旧页面立即失效并须新口令重新认证
}
```

- **状态与行为**：首帧前由 `PrivacyShield` 遮盖并应用敏感窗口保护；画面仅 Forest、明确受控输入、主操作与必要次要动作；错误就地显示且键盘不得遮挡主操作；焦点落在当前安全主操作（口令输入或状态重试），不自动聚焦危险动作；认证/探测中显示明确状态但不清除遮罩。**设备许可与三种锁态分开且安全门优先**：`SAFETY_COVER_AND_REVOKE` 高于 `WRITE_BLOCK`；只要存在已知失陷、关键控制失败或关键条件无可信依据即进入 `DEVICE_POLICY_COVERED`，不显示口令输入、解锁/建库/导入/导出/解密/旧结果；仅无上述安全遮盖证据而存在写入限制（未准入/未验证/失格）时为 `DEVICE_WRITE_BLOCKED`，首版正常 UI 暂停业务入口、保全密文，禁止新建/导入/普通写入/改密/发布，不凭该状态新授予解密、普通浏览、导出或迁移权限；不把存在性显示成空库或未知；区分写限制与已知失陷，不虚构检测；行政到期、证据复评日期及外部日期不自动触发/解除上述状态，来源待定不授予 `ALLOW`。恢复设备资格（`ALLOW`）不恢复旧会话、旧授权、旧页面或旧回调，必须重新评估库状态并重新认证；受控恢复方案仍待独立批准。`LOCKED_EMPTY` 仅在设备门 `ALLOW` 且确认无库时出现，只提供建库与初始化导入入口；`LOCKED_WITH_VAULT` 仅设备门 `ALLOW` 时提供解锁（已有库操作解锁后沿用原库重认证/版本校验）；`LOCKED_STATE_UNKNOWN` 不含空库说明、不提供建库/初始化导入/解锁，只提供用户显式重探状态与安全退出，不显示损坏/凭据区内部原因。中英文完整，长译文/200% 字体不遮挡；不显示人物名、最近搜索、上一帧背景、库内任何内容或认证细节。`AUTH_FAILED` 中口令错误与认证标签失败共用提示“验证失败，请检查口令或文档。”，不展示次数、字段、标签/盐/格式等额外信息。
- **动作**：`UA-L01 解锁`（仅设备门 `ALLOW`、`LOCKED_WITH_VAULT` 且非设备阻断）、`UA-L02 新建加密库`（仅设备门 `ALLOW`、`LOCKED_EMPTY` 有效 proof）、`UA-L03 取消认证`、`UA-L04 改密（仅设备门 `ALLOW`；含旧备份披露，确认提交后旧页面失效并须新口令重新认证）`、`UA-L05 初始化导入（仅设备门 `ALLOW` 且确认无库，单文档初始化授权）`、`UA-L06 重新检查资料库状态（仅状态未知，不视作空库）`；设备安全门阻断时无口令/新建/导入/导出/解密/浏览动作；单独写阻断时首版暂停业务入口且无新建/导入/普通写入/改密/发布/解密/浏览/导出/迁移动作；具体错误映射见第 11 节。
- **有效期/撤销**：`LockScreenState` 仅存活于当前锁周期/认证尝试；认证成功由新会话屏态替换；锁、取消、失败、旋转/重建清空输入与旧语义节点，不写 saved state；口令字段用后失效且不可序列化/记录；无库初始化返回/票据在旋转或重建后不恢复；设备门恢复 `ALLOW` 不恢复旧会话/旧授权/旧结果，须重新评估库状态并重新认证；受控恢复仍待独立批准。
- **失败与重试**：`AUTH_FAILED`/`PASSPHRASE_TOO_SHORT`/`LIMIT`/`IO_FAILURE`/`CANCELLED`/`STATE_UNKNOWN`/`CONFLICT`/`STALE_SESSION`/`DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED`；不自动重试；状态未知仅允许用户显式重探，不因重探失败显示空库或建库入口；设备安全门优先，阻断时不询问口令/不解密/不导出；单独写阻断不新授予解密/普通浏览/导出/迁移；失败后回对应锁态或设备门阻断态，不暴露错误原文/路径/用户名。
- **证据与依赖**：SP-045、SP-046、SP-048、SP-056、SP-082、SP-081、SP-044；TC-001、TC-003、TC-017、TC-019、TC-021、TC-009；D01/D02/U01；F01 夹具不在当前输入范围。

### C-U03 今天与人物样板（TodayPeopleScreens）

- **所有者/实现/调用方**：A03；D01/D02/U02/U03 实现；调用方 M02/M03/M04 用例层、S。
- **签名/状态**：

```text
sealed TodayState { LOADING; EMPTY(today); CONTENT(view: TodayView); ERROR(SafeError); CONFLICT(view) }
sealed PeopleState { LOADING; EMPTY; LIST(items: List<PersonSummary>); DETAIL(detail: PersonDetail); SEARCH_EMPTY(queryPresent: true); ERROR(SafeError); READ_ONLY(reason) }
record PeopleLayout(selectedPersonId: PersonId?, searchFocused: Boolean, locale: Locale) // 宽屏双栏保留选中；窄屏列表→详情
```

- **今天样板**：加载中有文字/占位；空态说明今天无事项且不伪造内容；错误用安全错误+可重试/返回；内容按最紧迫在前展示人名、承诺、日期三级阅读顺序；长中英文自然换行不省略到不可辨认；完成/推迟后焦点落到可预测下一项或空态焦点，并用文字/形状确认状态变化；日期与数据键遵循原格式；不靠颜色表达完成/逾期；中英文/深浅/200% 字体适配。
- **人物样板**：以手机列表→详情、宽屏列表+详情双栏布局；列表/搜索显示两个同名人物为不同条目并显示最小消歧字段（组织/角色/地点等，不用头像解码）；搜索空态、加载、错误、只读态完整；进入详情显示来源与正文区别，只读结构显示只读原因而非可编辑假象；双击/键盘焦点选中按 `PersonId`，宽屏切换/旋转不串人（旋转按 C-S01/S02 回锁屏，不跨重建恢复选中）；头像仅按 C-M04 返回姓名首字，不加载未批准图片/缓存；中英文完整。
- **动作**：`UA-T01 打开人物`、`UA-T02 完成`、`UA-T03 推迟(1/3/7/30)`、`UA-T04 重试加载`；`UA-P01 搜索`、`UA-P02 选择人物/同名条目`、`UA-P03 编辑`、`UA-P04 保存`、`UA-P05 放弃`、`UA-P06 取消离开`、`UA-P07 回收`、`UA-P08 恢复`、`UA-P09 永久删除`、`UA-P10 开始外部选择器（有未保存编辑时阻断）`；错误映射见第 11 节。
- **有效期/撤销**：`TodayState`/`PeopleState`/`PeopleLayout` 仅属于 Active 会话当前快照与租约；锁/切库/过期/旋转重建立即被锁屏替换并清空选中、搜索、片段、焦点与语义节点，不恢复旧查询或人物；无持久搜索历史。
- **失败与重试**：加载/搜索错误 `LOCKED`/`STALE_SESSION`/`CANCELLED`/`NOT_FOUND`/`LIMIT`；编辑/写入错误 `CONFLICT`/`STALE_VERSION`/`READ_ONLY`/`LIMIT`/`IO_FAILURE`/`RESULT_UNKNOWN`；不显示旧库数据；不自动重试写入；不自动复制/外链。
- **证据与依赖**：SP-011、SP-023、SP-032、SP-050、SP-052、SP-053、SP-075；TC-003、TC-011、TC-015、TC-018、TC-022、TC-023；D01/D02/U02/U03/U06、F02（不在当前输入范围）。

### C-U04 编辑与回收屏（EditorTrashScreens）

- **所有者/实现/调用方**：A03；D01/D02/U04/U06 实现；调用方 M04/M05/V03/S。
- **签名/状态**：

```text
sealed EditorState {
  LOADING; READ_ONLY(reason); EDITING(dirty: Boolean, projection);
  SAVING; CONFLICT(baseVersion, currentVersion); ERROR(SafeError)
}
sealed LeaveDecision { SAVE_THEN_LEAVE | DISCARD_AND_LEAVE | STAY }
sealed TrashState { LOADING; EMPTY; CONTENT(items: List<TrashItem>); CONFLICT(existing: PersonSummary); CONFIRM_PURGE(item: TrashItem); ERROR(SafeError) }
```

- **编辑屏**：只有可编辑投影可进入编辑；脏状态离开（前台主动返回/切页）必须显示保存/放弃/取消三选一，取消停留并保留内存编辑；保存调用 M04/V02 预期版本提交，冲突展示 `CONFLICT` 不覆盖并保留人工核对路径；放弃丢弃内存编辑不写库；`READ_ONLY` 结构不可编辑并说明原因；保存中禁用重复提交。**意外锁定**（锁屏/退后台/闲置/旋转/重建/退出）立即按 C-S01 遮盖锁定并丢弃未提交输入，**不弹保存/放弃对话框、不写明文或加密自动草稿**；重新认证后显示最近一次已提交版本，不自动恢复未提交输入。有未保存编辑时禁止发起外部选择器（C-S04 返回 `UNRESOLVED_EDIT`）。
- **回收屏**：列表空态/加载/错误明确；恢复前若同名/同路径已存在显示冲突与保留双方说明，不覆盖；永久删除为危险动作，需明确确认对话框且取消不改变数据；不暗示加密库有明文回收目录或介质级擦除；焦点回到可预测列表项/确认按钮；中英文/无障碍/200% 字体。
- **动作**：`UA-P04`–`UA-P09` 及 `UA-P10`（参见 C-U03 表）；保存/回收/恢复/永久删除错误映射第 11 节。
- **有效期/撤销**：`EditorState`/`TrashState`/未提交编辑仅存在于 Active 前台内存；任何意外锁定、旋转/重建、切库、退后台、退出、设备安全门或改密确认提交（XC-05）立即遮盖撤销并丢弃未提交输入、旧页面与旧动作，不恢复/不序列化；确认 token 一次性；离开对话框/确认框不得在锁定时阻塞遮盖。
- **失败与重试**：`LOCKED`、`STALE_SESSION`、`STALE_VERSION`、`CONFLICT`、`READ_ONLY`、`UNSUPPORTED_FORMAT`、`UNRESOLVED_EDIT`、`LIMIT`、`IO_FAILURE`、`RESULT_UNKNOWN`、`PERMISSION_REVOKED`；未知提交先核实，不重复保存；不落草稿。
- **证据与依赖**：SP-023、SP-030、SP-046、SP-047、SP-048、SP-075；TC-011、TC-013、TC-017、TC-018、TC-019、TC-021；D01/D02/U04/U06、F02（不在当前输入范围）。

### C-U05 导出（及导入）样板（ExportTransferScreens）

- **所有者/实现/调用方**：A03；D01/D02/U05 实现；调用方 I03/I04/I05/S、应用用例层。
- **签名/状态**：

```text
sealed ExportScreenState {
  IDLE
  SCOPE_REVIEW(summary: ScopeSummary)             // 仅由 SCOPE_PREVIEW_OK 进入；含已枚举文件/目录数、口径、排除类别与实际跳过数
  SCOPE_FAILED(error: SafeError)                  // 范围预览失败：无正常摘要；不提供目标选择/写入动作；禁止进入写入流程
  CHOOSING_TARGET(targetLabel: SafeTargetLabel?)  // 目标只显示应用定义非敏感标签，不显示文件名/路径/URI/提供方名
  PASSPHRASE_RISK_NOTICE; WRITING(progressText); VERIFYING
  BLOCKED_TIME_RULE(summary: ExportResultSummary, actions: List<ExportActionOffer>) // 映射 BLOCKED(TIME_SEMANTICS_UNFROZEN)/EXPORT_VERIFIED_PENDING_TIME；其余验证满足也仅 DISMISS；非未知/未提交/未来成功
  FAILED(error: SafeError, summary: ExportResultSummary, actions: List<ExportActionOffer>) // 仅已明确失败且有外部残留；FAILED 单独不开放 START_NEW_EXPORT；actions 取自白名单（仅提示/只读/关闭）
  NOT_SUBMITTED(summary: ExportResultSummary, actions: List<ExportActionOffer>) // 写前可证明无提交（含写前 TARGET_UNVERIFIABLE 确定无写入）；仅此结果页允许 START_NEW_EXPORT（重新确认范围/会话/授权/新目标）
  UNKNOWN_OUTCOME(summary: ExportResultSummary, actions: List<ExportActionOffer>) // 写后无法确认；receipt 在协调层，不在 UI/事件；有效上下文仅 CONTINUE_READ_ONLY_VERIFY/DISMISS；失效仅新选只读核对/人工处理提示/DISMISS；锁定/设备禁止不展示旧结果/不开放动作
  SUCCESS(summary: ExportResultSummary, actions: List<ExportActionOffer>) // 仅 C-I05 未来 FROZEN_APPROVED 全条件才渲染；当前不可达；本页仅 DISMISS，退出后独立入口不受影响
}
enum ImportFlowMode { EXISTING_VAULT_SESSION, CONFIRMED_NO_VAULT_INITIALIZATION }
sealed ImportScreenState {
  IDLE
  STATE_CHECKING
  STATE_UNKNOWN_BLOCKED(primaryAction: RETRY_PRESENCE_CHECK) // 不显示空库/导入/建库入口
  NO_VAULT_PICKER_RETURN_RECHECK // 重探存在性/核对初始化票据中，不显示旧页面
  SOURCE_SELECTED(mode: ImportFlowMode)
  PASSPHRASE_ENTRY(mode: ImportFlowMode) // 包口令与新库口令独立受控输入
  VERIFYING(mode: ImportFlowMode)
  CREATING(mode: ImportFlowMode)
  INITIAL_PUBLISH_RECHECK // 无库初始化：发布前原子复核无库/代次/proof
  FAILED(error: SafeError, mode: ImportFlowMode)
  UNKNOWN_OUTCOME(mode: ImportFlowMode, residueEvidenceVisible: true) // 可继续只读核实；不报成功/失败定论；不展示内部回执
  CREATED_NEW_VAULT(vaultId: VaultId, report: ImportReport)
}
record ExportStepModel(step: 1..6, visibleOrder: SCOPE -> EXCLUSIONS -> TARGET -> PASSPHRASE_RISK -> VERIFYING -> RESULT)
```

- **导出样板顺序与内容**：导出屏只能消费 `ScopePreviewOutcome`、`ExportOutcomeView` 及其 `ExportResultSummary`/`ExportActionOffer`；**不得持有或显示 `ExportReceipt`、任何授权、票据、原始文件名、URI、路径、异常或成员清单**，事件/进度/错误也不得间接携带这些字段；`SafeTargetLabel` 只显示应用定义安全标签，**永不由原始文件名/提供方名/路径/URI 生成或回显**。严格按可理解顺序展示范围、排除类别、实际跳过文件/目录数、目标（仅应用定义 `SafeTargetLabel` 非敏感标签）、独立口令风险、核验结果；成功范围展示已枚举范围内文件数/目录数及口径（明确根目录不计入），排除类别与实际跳过文件、目录分列；未枚举计数显示“未枚举/未知”，绝不显示 0；只有已完整枚举且确实为零才显示 0；范围预览失败只显示 `SCOPE_FAILED(error)` 安全错误与返回/重试，不显示正常摘要、不提供目标/写入动作。失败/未知/阻塞/未提交都显示明确非成功状态及由当前结果给出的可执行动作，且动作必须严格来自当前结果白名单（`BLOCKED_TIME_RULE` 仅 `DISMISS`；写前无提交 `NOT_SUBMITTED` 才可在本页 `START_NEW_EXPORT` 并进入重新确认范围/会话/授权/新目标的全新流程；单独 `FAILED` 不开启新导出；未来 `SUCCESS` 本页仅 `DISMISS`，退出后正常独立入口不受影响；无法确认与已明确失败分开；未知态不提供重试/覆盖/自动删除），不显示“已完成/成功”；验证中不可提前宣布成功或自动关闭结果；目标/云提供方留存提示在写入前后均明确“目标可能由云服务同步或保留副本，无法保证只在本地”，清理未确认时保留警告；`BLOCKED_TIME_RULE` 同时承接 `BLOCKED(TIME_SEMANTICS_UNFROZEN)` 与 `EXPORT_VERIFIED_PENDING_TIME`，即使其余验证满足也仅显示验证未完成/正式成功暂不可判定与 `DISMISS`，绝不与 `UNKNOWN_OUTCOME`、`NOT_SUBMITTED`、`FAILED` 或未来 `SUCCESS` 混同；提供方可能云同步提示是可访问文本，不仅图标/颜色。锁定或设备禁止期间不展示旧结果、不开放动作，重新认证且有新绑定后才允许适用动作；回执失效/锁后不显示旧结果/旧动作，`RESELECT_TARGET_READ_ONLY` 新选择仅作只读核对、`CLEANUP_EXTERNAL` 仅用户自行处理提示（不授予删除/覆盖权限，只读选择器不能变成删除授权），禁止自动写回/覆盖/重试/自动删除；只读核实与重试写入严格分开。
- **导入样板（两种显式模式）**：必须先区分已有库会话导入与确认无库初始化导入，不提供可空授权或混合入口；确认无库也不能绕过设备许可，设备安全门阻断时不显示口令输入/导入/导出，单独写阻断时首版暂停业务入口且不显示新建/导入/普通写入/改密/发布/解密/浏览/导出/迁移。已有库模式在解锁后沿用原库重认证/版本校验；确认无库模式只从设备门 `ALLOW` 且 `LOCKED_EMPTY` 初始化入口进入，显示初始化票据返回后的重探/发布前原子复核状态，期间出现库/状态未知时阻断并转对应锁态；无旧库路径不要求旧会话，已出现目标用该库重新认证，确认无库重新核验初始化条件，未知继续阻断。两模式均显示单个加密文档来源、包口令与新库口令分离独立受控输入（不自动填充/保存/复用）、验证中/创建中/结果；错误 `AUTH_FAILED`（错口令/标签失败同提示）、`UNSUPPORTED_FORMAT`、`LIMIT`、`INVALID_INPUT`、`PERMISSION_REVOKED`、`CANCELLED`、`CONFLICT`、`STATE_UNKNOWN`、`STALE_SESSION`、`IO_FAILURE`、`RESULT_UNKNOWN`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；失败无可见半库、原件不变；成功只在新库完整发布后显示；未知时展示残留证据与“继续只读核实”（仅回执/上下文有效，回执仍在协调层；只读存在性核验不解密，内容核实须对目标库重新认证）/锁后安全重新开始路径，保持遮盖/锁定，禁止假定回滚或自动重试/覆盖/删除；锁定失效回执不可复用。
- **动作与协调层复核**：`UA-E01 查看范围/排除项`（返回 `ScopePreviewOutcome`；失败进 `SCOPE_FAILED` 且阻断写入）、`UA-E02 开始导出/选择目标`（仅设备门 `ALLOW`、已有库 Active 且当前有 `SCOPE_PREVIEW_OK`；目标仅显示 `SafeTargetLabel`，不回显原始文件名；`NOT_SUBMITTED` 的 `START_NEW_EXPORT` 入口进入全新流程并重新确认范围/会话/授权/新目标）、`UA-E03 输入独立导出/新库口令`、`UA-E04 确认写入并核验`、`UA-E05 取消`、`UA-E06 查看/处理外部残留或按新选择只读核对（不回写；人工清理仅为用户自行处理提示，不授予删除/覆盖，只读选择器不能变成删除授权）`、`UA-I01 导入到新库（按显式模式确认；无库模式需设备门 `ALLOW` 与有效初始化授权）`、`UA-I02 取消导入`、`UA-R01 继续核实未知结果（仅当前结果仍有效授权时只读；协调层保管 receipt，不重试/覆盖/删除；只读核实与重试写入严格分开）`；`UA-L05/L06` 定义在锁屏动作表。UI 只从 `ExportOutcomeView.actions` 获得白名单内的 `ExportActionOffer(action, displayBinding)`，回传 `ExportUserActionRequest`；协调层每次再次校验当前结果动作白名单（拒绝伪造或越态动作，如对 `FAILED`/`UNKNOWN_OUTCOME`/`BLOCKED_TIME_RULE`/`SUCCESS` 伪造 `START_NEW_EXPORT`；`BLOCKED_TIME_RULE` 仅 `DISMISS`；`UNKNOWN_OUTCOME` 有效上下文仅只读核实，失效后不得按旧目标重开，新选仅只读核对或人工处理提示；`FAILED` 本页不开放新导出；未来 `SUCCESS` 本页仅关闭）、当前设备门/存在性、当前已认证会话身份、`VaultId`、`expectedVersion`、会话代次/租约与内部操作/回执绑定；锁定、设备禁止、回执失效、切库、旋转/重建或新任务使旧动作失效并拒绝，不得作用于新任务；锁定/设备禁止期间不展示旧结果/不开放动作，重新认证且有新绑定后才允许适用动作。有未保存编辑时 `UA-E02` 返回 `UNRESOLVED_EDIT` 且不打开选择器。
- **有效期/撤销**：`ExportScreenState`/`ImportScreenState`/口令输入与进度仅存活于当前会话/任务；设备安全门/写阻断、出站选择器、锁、切库、旋转/重建、取消、范围失败、改密确认提交或开启新任务即清空/回锁屏/更换展示绑定；不持久化口令、票据、回执、授权、目标位置细节或敏感进度；`ExportReceipt` 仅由进程内协调层保管，不进入 UI/事件/可序列化对象；锁定/失效回执不可复用；初始化票据/回执在设备门改变、锁、旋转/重建、取消、超时、重探失败/出现库后失效；重新认证后从 `IDLE`/状态探测/范围预览重新开始，不恢复旧成功/未知状态、旧页面或旧动作；恢复设备资格不恢复旧授权；受控恢复仍待独立批准。
- **失败与重试**：不自动重试/覆盖/自动删除；范围失败复用既有安全错误码（`IO_FAILURE`/`NOT_FOUND`/`STATE_UNKNOWN`/`LIMIT`/`CANCELLED` 等），不产生正常摘要且禁止进入写入流程；`RESULT_UNKNOWN` 只能先只读核实；`STATE_UNKNOWN` 阻断空库假设与初始化；`DEVICE_NOT_ADMITTED`（单独 `WRITE_BLOCK` 首版暂停业务入口、保全密文、禁止新建/导入/普通写入/改密/发布，不新授予解密/普通浏览/导出/迁移，恢复资格不恢复旧授权）与 `DEVICE_POLICY_BLOCKED`（安全优先，先遮盖撤销，不询问口令/不解密/不导出）分别处理；`TARGET_UNVERIFIABLE` 写前确定无写入归 `NOT_SUBMITTED`（证据 `PRE_WRITE_NO_WRITE_PROVEN`），写后身份无法确认归 `UNKNOWN_OUTCOME`（证据 `POST_WRITE_UNCONFIRMED`），后者不得走确定失败文案；`VERIFICATION_FAILED`/`PERMISSION_REVOKED`/`LIMIT`/`IO_FAILURE`/`CANCELLED`/`CONFLICT`/`STALE_SESSION` 均不显示成功；不得单凭 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 认定未提交或已证明失败；授权失效不能判失败；区分写前无提交（`NOT_SUBMITTED`）、写后无法确认（`UNKNOWN_OUTCOME`）、已明确失败且有外部残留（`FAILED`）、时间阻断与未来 `SUCCESS`；`FAILED` 本页仅提示/只读/关闭，不开放 `START_NEW_EXPORT`；未来 `SUCCESS` 本页仅 `DISMISS`，退出后独立入口不受影响；失败界面提示外部残留与云端可能留存，不暴露路径/URI/原始异常/认证细节/回执/原始文件名；回执丢失后走安全重读/新选择只读核对或人工处理提示路径，不靠持久化口令或 URI，不自动写回/覆盖/删除；旧动作不得作用于新任务；人工清理仅用户自行处理提示，不授权删除。
- **证据与依赖**：SP-004、SP-005、SP-011、SP-026、SP-034、SP-035、SP-050、SP-079、SP-081、SP-044；TC-001、TC-002、TC-003、TC-007、TC-008、TC-009、TC-014、TC-022、TC-033；D01/D02/U05；F01/F02 夹具不在当前输入范围。

## 10. 测试替身行为表（仅测试/预览）

| 替身 | 可编程假返回/记录 | 必须证明 | 禁止 |
|---|---|---|---|
| `FakePassphrasePolicy` | 返回长度阶段结论与 K01 阶段日志（不返回口令/派生值）；按固定向量记录原始码点/NFC/UTF-8 是否调用 | 顺序、边界、非默认参数派生前拒绝 | 真实 KDF、保存/打印口令、NFC 后二次长度检查 |
| `FakeKeyEnvelope`/`FakeAuthenticatedData` | 颁发可撤销句柄；注入 `AUTH_FAILED`/`LIMIT`/旧头/对象互换/错误 AAD 标签 | 句柄范围、锁后失效、认证失败无部分输出 | 真实密码算法、裸密钥、可序列化句柄 |
| `FakeVaultStorage` | 固定单写租约、故障点注入（写对象后/替换元数据后/目录同步/回执丢失）、未引用对象表 | 只留完整旧/新版、结果未知、无盲重试 | 真实文件路径/FD、明文暂存、静默覆盖 |
| `FakeSessionAuthority`/`FakeShield`/`FakeLeaseGate` | 单调假时钟、活动事件、锁/切库/重建、租约过期/重复、遮盖顺序日志、假无障碍节点表；存在性探测可返回 `CONFIRMED_NO_VAULT`/`LOCKED_VAULT_PRESENT`/`UNKNOWN`（登记表损坏、读取失败、凭据区不可用/未解锁）；设备策略输入可注入 `APPROVED_LOCAL_STATE`/`PENDING_DISTRIBUTION_OR_LAB`/`UNAVAILABLE` 与 `ALLOW`/`WRITE_BLOCK`/`SAFETY_COVER_AND_REVOKE`（含同时写限制与安全失败）、证据复评/行政到期日期推进、伪造自造检测探针（必须不被调用）；恢复 `ALLOW` 场景；初始化代次/proof/租约过期与重建；禁止可空授权接口 | 先遮盖+撤销再清理、三锁态严格区分、设备许可与存在性/会话/操作结果四轴分离、SAFETY 优先于 WRITE_BLOCK、未知/未批准来源绝不视为准入或空库、待定来源不授予 ALLOW、安全门不询问口令/不解密/不导出、单独写阻断首版暂停业务入口且禁止新建/导入/普通写入/改密/发布并保全密文、不借写阻断授予解密/浏览/导出/迁移、写限制不误作已知失陷、确认无库不越权、证据复评/行政到期不自动触发或解除/不自造检测、恢复 ALLOW 不恢复旧会话/旧授权/旧页面、须重新评估库状态并重新认证、无库凭据/票据不授予已有库权限、受控恢复仍待独立批准、初始化异步结果有时效、旧代次/旧节点/重复回调拒绝、改密确认提交撤销旧会话/授权/回调/旧页面、无敏感 saved state | 真实生命周期/屏幕/输入法、真实登记表/凭据区、保存内容/口令、自造设备检测、未批准受控恢复 |
| `FakePickerProvider`/`FakeDocumentProvider` | 已有库 `TransferGrant` 与初始化 `InitializationTransferGrant` 类型域分离；无库 `NoVaultPickerTicket` 仅绑定初始化代次/用途/有效期/单文档；返回重探出现库/未知/重放/超时/进程重建/设备门改变；错库/版本变化、撤权、短写、伪长度、无限流、目标替换、重复回调、目标不可重开、残留/清理状态、云提示；只读存在性核验与内容核实分级 | 无持久目录授权、无库票据无已有库权限、返回四轴分开核对、无旧库不要求旧会话/已出现目标用该库重认证/确认无库重新核验初始化条件/未知阻断、不自动继续、不改用可空授权、读回核验、残留披露、不自动覆盖/删除、失效回执/授权不复用、新选择只读核对或人工清理 | 真实 URI/FD、目录树授权、外部上传、把无库票据用于已有库、按旧目标重开或自动删除 |
| `FakeExchangeFormat`/`FakeArchive` | 固定默认参数/非默认/超限/篡改/隐藏成员/重复/PAX 路径/链接/特殊项；注入解析器调用记录；初始化导入在发布前原子复核设备门/无库/代次出现库或未知的确定故障点 | 认证先于解析、成员白名单、限额、无明文暂存、错误统一、发布前原子核对、确定故障点不返回矛盾结果、取消先无可打开半成品、发布先完成事实不回退 | 真实解密/解压算法、未认证流进解析器、用空库假设跳过核对、设备门变化仍发布 |
| `FakeVaultImportExport` | 可注入初始化/已有库授权、暂存成员/发布前失败、发布后回执丢失、取消先于发布/发布先于取消、锁与替换顺序、设备门变化/确认无库不越权；同一错误 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED`/`TARGET_UNVERIFIABLE` 在写前/写后回执丢失/已明确失败且有外部残留的对照故障点；`ExportEvidenceClass`/`ExportResidueEvidence` 全部分类、`ImportReconcileOutcome`/`ExportReconcileOutcome` 全部变体、仍未知可继续只读核实、失效与残留证据、存在性只读与内容重认证分级、无旧库不需旧会话/已出现目标重认证/未知阻断；`scopePreview` 封闭成功/失败、范围内不可读/缺失/未知、排除类别与实际跳过文件/目录分列、未枚举与已知零区分、根目录不计入口径；`ExportReport` 最小字段（含 `evidenceClass`）与 `ExportOutcomeView` 投影、时间待判定映射 `BLOCKED_TIME_RULE`、`NOT_SUBMITTED`/`UNKNOWN_OUTCOME`/`FAILED`/`SUCCESS` 区分、receipt 仅协调层持有、结果到动作白名单与协调层拒绝伪造/越态动作、`FAILED` 伪造 `START_NEW_EXPORT` 被拒、仅 `NOT_SUBMITTED` 可 `START_NEW_EXPORT`（新流程重新确认范围/会话/授权/新目标）、`FAILED` 本页不开放新导出、未来 `SUCCESS` 本页仅 `DISMISS`、旧 `DisplayBindingId` 动作校验失败、`BLOCKED_TIME_RULE` 仅 `DISMISS`、授权失效不判失败、人工清理仅提示不授权删除、安全标签不回显原始文件名；不持久化 receipt/URI/路径/口令 | 确定故障点单结果、已落盘不假定回滚、未知先只读核实且不盲重试/覆盖/删除、保持遮盖/锁定、锁定/设备禁止期间不展示旧结果/不开放动作、重新认证新绑定后才允许适用动作、一次性票据不因核实/重认证恢复、锁定失效回执不可复用、锁后旧回调/旧动作不显示/不作用新任务、时间未冻结且其余验证满足仍仅 `DISMISS`、写前无提交/写后无法确认/已明确失败且有残留分开、不得单凭错误码判未提交或失败、报告/事件/UI无回执/授权/原始文件名/URI/路径/异常/成员清单、范围预览失败不进入写入、新选择只读核对/人工处理提示不回写、只读核实与重试写入严格分开 | 真实文件/提供方/发布、可空授权、落盘回执/URI/口令、自动重试/覆盖/自动删除、UI暴露回执/原始文件名/成员清单、伪造动作生效、把 `CLEANUP_EXTERNAL` 当删除授权 |
| `FakeDocumentProjection`/`FakePersonDirectory`/`FakeToday`/`FakeContent` | 固定虚构 Markdown/同名人物/闰日与 `2027-03-05` 固定日期/只读结构/坏图片字节；记录解码器调用次数；业务日期与文件时间分开 | 字节保真、未知字段保留、只读不重写、同名按稳定 ID 不合并、坏图片不解码、锁后无残留 | 真实解析器/图片解码/系统时钟、真实资料 |
| `FakeScreenModel` | 四样板全状态矩阵、zh/en 文案、逻辑焦点、可访问性节点表；设备安全门/写阻断与三锁态（空/有库/未知）区分、安全门优先/写阻断暂停业务入口与恢复资格不恢复旧授权、无库初始化导入返回重探/发布前复核、范围预览成功/失败、`BLOCKED_TIME_RULE`（仅 `DISMISS`）/`UNKNOWN_OUTCOME`/`NOT_SUBMITTED`（仅此可 `START_NEW_EXPORT`）/`FAILED`（本页不开放新导出）/未来 `SUCCESS`（本页仅 `DISMISS`）区分、写前无提交/写后无法确认/已明确失败且有残留区分、安全标签无原始文件名、仅展示 `ExportOutcomeView` 无回执/授权/原始文件名/URI/路径/异常/成员清单；旧动作串任务与伪造/越态动作拒绝；检查敏感字段 | 加载/空/错/冲突/焦点/双语、未知不渲染为空库、设备门不渲染为空库且安全门不询问口令/不导出、单独写阻断暂停业务入口、范围失败无正常摘要不进入写入、无路径/密钥/口令/回执、错误无原文、无空授权入口、旧展示绑定动作不作用新任务、未知态无重试/覆盖/删除动作、`FAILED` 上伪造 `START_NEW_EXPORT` 被拒、`NOT_SUBMITTED` 新流程获准并重新确认、锁定/设备禁止不展示旧结果/不开放动作且重认证新绑定后才允许适用动作、人工清理仅提示不授权删除、旧页面在改密确认后失效 | 真实 UI 渲染/平台无障碍服务、关闭无障碍、把未知当空态、UI/事件经 report 间接携带回执或成员清单、显示伪造或越态动作、`FAILED`/`SUCCESS` 本页开启新导出 |

所有假实现与上述场景当前均为 `NOT_RUN`；A03-3 才另行授权编写纯 Kotlin 类型/接口/假实现与测试。发布构建必须验证这些替身缺席。

## 11. 用户可见动作与安全错误码

### 11.1 封闭安全错误码与非敏感提示

| 错误码 | 中文安全提示（可本地化） | 英文安全提示（可本地化） | 重试/恢复口径 | 禁止暴露 |
|---|---|---|---|---|
| `AUTH_FAILED` | 验证失败，请检查口令或文档。 | Verification failed. Check the passphrase or document. | 用户可重新输入/重选；不自动重试 | 口令错 vs 标签/AAD/密文坏、字段/次数/耗时差异、原始异常 |
| `PASSPHRASE_TOO_SHORT` | 口令太短，请使用至少 12 个字符。 | Passphrase is too short. Use at least 12 characters. | 用户修改后重试 | 原始码点数、NFC 后长度、UTF-8 字节 |
| `LOCKED` | 已锁定，请重新认证。 | Locked. Authenticate again. | 重新认证后新流程 | 旧会话内容/库标识细节 |
| `STALE_SESSION` | 此操作已过期，请重试。 | This operation has expired. Try again. | 用户显式重新发起（新租约） | 旧代次/租约内部值 |
| `WRONG_LIBRARY` | 资料库已切换，请重新开始此操作。 | The vault changed. Start again. | 在当前库重新发起 | 原/新库路径或名称 |
| `STALE_VERSION` | 内容已更新，请重新确认后再试。 | Content changed. Review and try again. | 刷新快照后用户确认 | 其他版本内容/操作 ID |
| `CONFLICT` | 内容已有变化，未覆盖；请人工核对。 | Content changed and was not overwritten. Review both versions. | 人工处理冲突后重新提交 | 自动合并/覆盖、另一版本全文到日志 |
| `UNSUPPORTED_FORMAT` | 不支持此格式、版本或结构；原件未改写。 | Unsupported format, version, or structure. The original was not changed. | 换受支持输入/只读查看；不自动重试 | 解析器异常/路径/内部结构 |
| `READ_ONLY` | 此内容为只读，无法修改。 | This content is read-only and cannot be changed. | 不重试；可只读查看 | 隐藏原因之上的正文/字段细节 |
| `LIMIT` | 大小或资源超出限制，操作已停止，原件已保留。 | Size or resource limit exceeded. The operation stopped and the original is preserved. | 释放资源/换支持设备后显式重试；不降参 | 绝对路径/内存地址/设备文件 |
| `PERMISSION_REVOKED` | 文件访问权限已撤销，操作未完成。 | File access was revoked. The operation did not complete. | 不得单凭此错误判未提交或失败：写前证明无写入→NOT_SUBMITTED；写后无法确认→只读核实/UNKNOWN；本结果页仅 NOT_SUBMITTED 可开启新流程（重新确认范围/会话/授权/新目标） | URI/授权令牌/提供方异常 |
| `CANCELLED` | 已取消。 | Cancelled. | 不得单凭此错误判未提交或失败：写前证明无写入→NOT_SUBMITTED；写后无法确认→UNKNOWN；本结果页仅 NOT_SUBMITTED 可开启新流程 | 部分内容/内部取消原因 |
| `IO_FAILURE` | 读取或写入未完成，原件已保留。 | Read or write did not complete. The original is preserved. | 不得单凭此错误判未提交或失败：写前证明无写入→NOT_SUBMITTED；写后无法确认→只读核实/UNKNOWN；本结果页仅 NOT_SUBMITTED 可开启新流程 | 绝对路径/底层 errno/异常原文 |
| `RESULT_UNKNOWN` | 结果未知，正在核实；请勿重复提交。 | Outcome unknown. Verification is required; do not resubmit. | 写后无法确认；先只读核实，不判失败/未提交；授权失效不判失败；本结果页仅 NOT_SUBMITTED 可开启新流程，未知态禁止重试/覆盖/自动删除 | 未核实成功/失败定论、路径/库内容 |
| `VERIFICATION_FAILED` | 读回核对未通过，未报告成功。 | Read-back verification failed. Success was not reported. | 已明确失败且有外部残留；本结果页不开放 START_NEW_EXPORT；人工清理仅用户自行处理提示，不授权删除；失败不自动重试/覆盖 | 具体缺失成员/摘要内容/提供方细节 |
| `TARGET_UNVERIFIABLE` | 无法验证目标文件，未报告成功；目标位置可能有残留副本。 | The target file could not be verified. Success was not reported; a residual copy may exist. | 写前能力不满足且确定无写入→NOT_SUBMITTED（写前无写入证据，可开启新流程）；写后身份无法确认→UNKNOWN_OUTCOME（不得走确定失败文案，只读核实，不自动重试/覆盖/删除） | 路径/URI/云服务商原文 |
| `TIME_SEMANTICS_UNFROZEN` | 导出时间语义尚未确认，正式成功暂不可判定。 | Export time semantics are not finalized, so formal success cannot be determined. | 等待三端冻结/契约更新；I05/G4 阻断；即使其余验证满足也仅 BLOCKED_TIME_RULE/DISMISS，不开启新导出/重试 | 内部时间字段细节/未决归责 |
| `UNRESOLVED_EDIT` | 请先保存、放弃或取消未保存的修改。 | Save, discard, or cancel the unsaved edit first. | 处理编辑后重试 | 编辑正文/草稿内容 |
| `NOT_FOUND` | 未找到该内容。 | Content not found. | 刷新后用户重试 | 具体路径/索引/对象 ID |
| `INVALID_INPUT` | 输入无效，请检查。 | Invalid input. Check and try again. | 用户修改输入后重试 | 口令值/具体字段隐私/原始异常 |
| `STATE_UNKNOWN` | 无法确认资料库状态，未创建或打开任何资料库。 | The vault state could not be determined. No vault was created or opened. | 仅用户显式重新检查状态；重启/解锁凭据区后重试；不自动重试、不当空库 | 登记表损坏/读取失败/凭据区未解锁等内部原因、路径、库内容 |
| `DEVICE_NOT_ADMITTED` | 此设备当前未获准执行新建、导入或写入；资料库密文已保留。 | This device is not approved for creating, importing, or writing data. Vault ciphertext is preserved. | 单独 WRITE_BLOCK：首版暂停业务入口、保全密文，禁止新建/导入/普通写入/改密/发布，不新授予解密/普通浏览/导出/迁移；待明确批准本地策略更新；恢复后不恢复旧授权，须重新评估库状态并重新认证；受控恢复仍待独立批准；不自动重试，不以确认无库或有效会话绕过 | 设备标识、内部策略原因、自造检测细节、库内容/路径、把写限制当已知失陷 |
| `DEVICE_POLICY_BLOCKED` | 设备安全条件未满足，已遮盖并锁定；未读取或导出资料库。 | Device safety conditions are not satisfied. Content is covered and locked; vault content was not read or exported. | SAFETY 优先于 WRITE_BLOCK：先遮盖撤销，不询问口令/不解密/不导出/不显示旧结果/不开放动作；仅按明确批准本地策略处理，行政到期/证据日期不自动触发或解除；恢复后重新评估并认证，受控恢复仍待独立批准 | 安全门内部原因、设备标识、证据复评日期/策略来源细节、库内容/路径 |

公共约束：所有用户可见错误只来自 `SafeError`；不显示底层异常对象/堆栈/路径/URI/人名/正文/口令片段/计数关联标识；日志只记录固定事件码与有限非关联枚举，不记录上述内容。口令错误与认证标签失败共用 `AUTH_FAILED` 提示，界面不得增加“口令错但标签正常/包损坏原因”等认证细节。导出/设备错误码本身不决定写阶段或结果分类：必须结合写前/写后证据区分无提交、无法确认与已明确失败且有外部残留；不得单凭 `CANCELLED`/`IO_FAILURE`/`PERMISSION_REVOKED` 判未提交或失败；核实授权失效不能判失败；`FAILED` 本页不开启 `START_NEW_EXPORT`，仅 `NOT_SUBMITTED` 本页允许（新流程重新确认范围/会话/授权/目标），未来 `SUCCESS` 本页仅关闭；锁定/设备禁止期间不展示旧结果/不开放动作，重新认证新绑定后才允许适用动作；人工清理仅提示不授权删除。UI/日志/崩溃报告边界不在 A03 实现，由 S04/Q04 验证。

### 11.2 四样板动作与失败映射

| 样板 | 用户可见动作 ID 与动作 | 主要契约 | 允许的失败错误码（按动作） |
|---|---|---|---|
| 锁屏 | `UA-L01` 解锁（仅设备门 `ALLOW`、存在锁定库且非设备安全门/写阻断）；`UA-L02` 新建加密库（仅设备门 `ALLOW`+确认无库+有效 proof）；`UA-L03` 取消认证；`UA-L04` 改密（仅设备门 `ALLOW`；含旧备份披露，确认提交后撤销旧会话/页面并以新口令重认证）；`UA-L05` 初始化导入（仅设备门 `ALLOW`+确认无库，单文档初始化授权）；`UA-L06` 重新检查资料库状态（仅状态未知，不视作空库）；设备安全门阻断无口令/新建/导入/导出/解密/浏览动作；单独写阻断首版暂停业务入口，无新建/导入/普通写入/改密/发布/解密/浏览/导出/迁移动作 | `C-U02`, `C-S01/S04`, `C-K01`, `C-K02`, `C-V01/V03`, `C-I03/I04` | 解锁：`AUTH_FAILED`、`PASSPHRASE_TOO_SHORT`、`LIMIT`、`IO_FAILURE`、`LOCKED`、`CANCELLED`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；建库/初始化导入：`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`、`PASSPHRASE_TOO_SHORT`、`LIMIT`、`IO_FAILURE`、`RESULT_UNKNOWN`、`CANCELLED`、`STATE_UNKNOWN`、`CONFLICT`、`STALE_SESSION`、`AUTH_FAILED`、`UNSUPPORTED_FORMAT`、`INVALID_INPUT`、`PERMISSION_REVOKED`；改密：`AUTH_FAILED`、`PASSPHRASE_TOO_SHORT`、`STALE_VERSION`、`CONFLICT`、`LIMIT`、`IO_FAILURE`、`RESULT_UNKNOWN`、`CANCELLED`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；`UA-L06`：`STATE_UNKNOWN`、`IO_FAILURE`、`CANCELLED` |
| 今天 | `UA-T01` 打开人物；`UA-T02` 完成事项；`UA-T03` 推迟 1/3/7/30 天；`UA-T04` 重试加载 | `C-U03`, `C-M02/M03/M04`, `C-S01/S03`, `C-V02` | 加载/打开：`LOCKED`、`STALE_SESSION`、`NOT_FOUND`、`LIMIT`、`CANCELLED`；完成/推迟：`LOCKED`、`STALE_SESSION`、`STALE_VERSION`、`CONFLICT`、`READ_ONLY`、`LIMIT`、`IO_FAILURE`、`RESULT_UNKNOWN`、`CANCELLED` |
| 人物 | `UA-P01` 搜索；`UA-P02` 选择人物/同名条目；`UA-P03` 进入编辑；`UA-P04` 保存；`UA-P05` 放弃；`UA-P06` 取消离开；`UA-P07` 回收；`UA-P08` 恢复；`UA-P09` 永久删除；`UA-P10` 开始外部选择器 | `C-U03/U04`, `C-M01/M02/M04/M05`, `C-V02/V03`, `C-S01/S04` | 搜索/选择：`LOCKED`、`STALE_SESSION`、`NOT_FOUND`、`LIMIT`、`CANCELLED`；进入编辑：`READ_ONLY`、`UNSUPPORTED_FORMAT`、`LOCKED`；保存/回收/恢复/永久删除：`LOCKED`、`STALE_SESSION`、`STALE_VERSION`、`CONFLICT`、`READ_ONLY`、`UNSUPPORTED_FORMAT`、`LIMIT`、`IO_FAILURE`、`RESULT_UNKNOWN`、`CANCELLED`；`UA-P10`：`UNRESOLVED_EDIT`、`LOCKED`、`WRONG_LIBRARY`、`STALE_VERSION`、`CANCELLED` |
| 导出（含导入） | `UA-E01` 查看范围/排除项（`ScopePreviewOutcome`；失败无正常摘要且不进入写入）；`UA-E02` 开始导出/选择目标（仅设备门 `ALLOW`、已有库 Active 且范围预览成功；目标仅安全标签，不回显原始文件名；`NOT_SUBMITTED` 的 `START_NEW_EXPORT` 进入全新流程并重新确认范围/会话/授权/新目标）；`UA-E03` 输入独立口令；`UA-E04` 确认写入并核验；`UA-E05` 取消；`UA-E06` 查看/处理外部残留或按新选择只读核对（不回写；人工清理仅用户自行处理提示，不授予删除/覆盖，只读选择器不能变成删除授权）；`UA-I01` 导入到新库（已有库/确认无库初始化两种显式模式，非可空授权）；`UA-I02` 取消导入；`UA-R01` 继续核实未知结果（仅有效授权只读，协调层保管回执，不重试/覆盖/删除；只读核实与重试写入严格分开；`BLOCKED_TIME_RULE` 仅 `DISMISS`；仅 `NOT_SUBMITTED` 本页可 `START_NEW_EXPORT`，`FAILED` 不开放，未来 `SUCCESS` 仅 `DISMISS`） | `C-U05`, `C-I01`–`C-I05`, `C-S01/S04`, `C-K01`, `C-V01/V02` | 导出范围预览：`IO_FAILURE`、`NOT_FOUND`、`STATE_UNKNOWN`、`LIMIT`、`CANCELLED`、`LOCKED`、`STALE_SESSION`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；导出：`UNRESOLVED_EDIT`、`LOCKED`、`STALE_SESSION`、`WRONG_LIBRARY`、`STALE_VERSION`、`PASSPHRASE_TOO_SHORT`、`AUTH_FAILED`、`UNSUPPORTED_FORMAT`、`LIMIT`、`PERMISSION_REVOKED`、`CANCELLED`、`IO_FAILURE`、`RESULT_UNKNOWN`、`VERIFICATION_FAILED`、`TARGET_UNVERIFIABLE`、`TIME_SEMANTICS_UNFROZEN`、`CONFLICT`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；导入（已有库）：`AUTH_FAILED`、`UNSUPPORTED_FORMAT`、`LIMIT`、`INVALID_INPUT`、`PERMISSION_REVOKED`、`CANCELLED`、`CONFLICT`、`IO_FAILURE`、`RESULT_UNKNOWN`、`LOCKED`、`STALE_SESSION`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；导入（确认无库初始化）：`STATE_UNKNOWN`、`CONFLICT`、`STALE_SESSION`、`AUTH_FAILED`、`UNSUPPORTED_FORMAT`、`LIMIT`、`INVALID_INPUT`、`PERMISSION_REVOKED`、`CANCELLED`、`IO_FAILURE`、`RESULT_UNKNOWN`、`DEVICE_NOT_ADMITTED`、`DEVICE_POLICY_BLOCKED`；`UA-R01`：`LOCKED`、`STALE_SESSION`、`STATE_UNKNOWN`、`IO_FAILURE`、`CANCELLED`、`INVALID_INPUT`（伪造/越态动作）；错误码不单独决定写前/写后归类 |

## 12. 跨端待定项、争议与 A02 观察

### 12.1 未决项（仅登记，不擅改 A02；Windows 状态保持 `UNKNOWN`）

| 编号 | 事项与当前约束 | 受影响契约 | 等待决策/关闭角色 | 本轮处理 |
|---|---|---|---|---|
| XC-03 / GAP-015 | 导出读回完整性与时间语义未冻结；tar 成员 `mtime=0` 样本按“原时间不可恢复、无法区分真实纪元零、不补导出时刻”处理，非零秒值单列；gzip 头时间、文件系统时间、业务日期分开；未冻结规则不得判定正式导出通过，I05/G4 继续阻断 | `C-I05`、`C-I01`、`C-I02`、`C-M01`、`C-U05` | 三端协调决策人（Android 总指挥、Windows 监制、Linux 维护者角色共同冻结）；后续 Q01/Q04 复核；不虚构人员姓名 | 定义 `TimeSemanticsPolicy` 与 `BLOCKED`；当前仅样本设计，不宣称 Windows 已验证或协议冻结 |
| XC-06 | 排除/跳过计数与隐藏成员口径需三端确认；本轮补充三个 Android 样本验证场景：整目录范围外跳过计 1 个目录不推算子项；范围外未枚举计数为 `UNKNOWN` 禁止报 0；范围内不可读取/缺失/范围不明整体失败不得计跳过或报成功 | `C-I05`、`C-I02`、`C-I03`、`C-V03`、`C-M05`、`C-U05` | 三端协调决策人；Android I/V/U/Q 后续关闭；Windows `UNKNOWN` | 三场景作为强制样本规则写入契约与案例；未擅改 A02 |
| XC-07 | 源、包内、恢复后三份清单分别比较，不比较随机密文；无损字段/换行/日期/时间语义/排除白名单/既有头像附件逐字节保真需冻结；P5 X06 新头像不纳入首版 | `C-M01`、`C-M02`、`C-I02`、`C-I04`、`C-I05`、`C-U03`、`C-U05` | 三端冻结无损字段与时间/格式规则；Q01/Q04 后续验证；Windows `UNKNOWN` | 定义三清单分工与逐字节规则；不比较随机盐/nonce/密文；X06 留 P5 |
| XC-05 | 改密确认提交后撤销旧会话、授权、回调与旧页面，必须以新口令重新认证；结果未知先只读核实，禁止凭错误/失败回调推断未提交；旧备份/旧导出/旧元数据副本风险保留，不宣称改密撤销旧副本 | `C-V03`、`C-K02`、`C-V02`、`C-S01`、`C-S03`、`C-U01`、`C-U04` | 三端协调决策人（Android 总指挥、Windows 监制、Linux 维护者角色）；Windows `UNKNOWN`；后续 Q04/Q02 复核 | 写入 C-V03/FC-041/FC-042 及会话案例 FC-110/FC-111；不擅改其他端，不把文档复核写成运行时验证 |
| DAM-023/024 | 设备许可与库存在性、会话、操作结果分开；设备策略仅取明确批准的本地状态；`SAFETY_COVER_AND_REVOKE` 优先于 `WRITE_BLOCK`，已知失陷/关键控制失败/关键条件无可信依据先遮盖撤销，不询问口令、不解密、不导出；单独 `WRITE_BLOCK` 首版暂停业务入口、保全密文，禁止新建/导入/普通写入/改密/发布，不新授予解密/普通浏览/导出/迁移；区分写限制与已知失陷，不虚构检测；待定来源不授予 `ALLOW`；行政到期/证据日期不自动触发或解除；恢复资格不恢复旧授权，须重新评估库状态并重新认证；受控恢复仍待独立批准；无法在 APK 证明的条件交分发和实验室，状态来源保持未决 | `C-S01`、`C-S02`、`C-S03`、`C-S04`、`C-V01`、`C-V02`、`C-V03`、`C-I04`、`C-I05`、`C-U02`、`C-U05` | 分发/实验室与三端协调角色；受控恢复独立批准；Windows `UNKNOWN`；后续 Q04/R03 复核 | 作为 A03 封闭四轴/设备门契约写入；仅登记，不自造平台检测，不批准受控恢复，不读取其他 Worktree 原文 |
| GAP/A02 状态说明 | A02 两份文档正文仍自述 DRAFT/等待独立审查，而补充通知称 A02 已通过 Android 内部文档验收并合并；这不改变 G0 未通过/不进入 P1 的执行约束，也不代表 Windows 运行时已验证 | 全部 A03 文档追踪元数据 | 总指挥/文档维护角色更新状态元数据（非 A03 修改权限） | 仅登记，未改 A02；按通知与文档事实分开表述 |
| A02 覆盖观察 | A02 `THREAT-MODEL` 有 AS-009（搜索索引及历史），但 `SECURITY-PARITY` 65 条 SP 中未发现以内存搜索/查询不持久化为独立主目标的 SP（相关约束分散在锁/回调/隐私条目中）；本契约以 C-M02/C-S03 明确，仍建议后续版本补登记以便追踪 | `C-M02`、`C-S03`、`C-U03` | A02 负责人/后续契约版本复核 | 仅登记影响与建议，不修改 A02，不阻断本轮接口设计 |
| A02 计划文字解释 | 计划第 72 行同时出现“前台返回时提供保存、放弃、取消”与“意外离开立即锁、未提交输入随锁丢弃”；本契约按 C-S01/C-U04 解释为：前台主动离开编辑器（应用内返回/切页）提供保存/放弃/取消，锁屏、退后台、闲置、旋转/重建等意外锁定立即锁并丢弃，不等待对话框 | `C-S01`、`C-U04`、`C-M04` | 总指挥/后续设计审查确认该解释 | 已按不冲突的安全优先解释写入契约；仅登记，不改 A02 |
| A02 错误边界待冻结 | A02 SP-011/TC-003 要求避免认证/内容 oracle，同时要求区分格式不支持与资源限额；GAP-003/XC-04 尚未冻结错误枚举。本契约明确：外层格式/版本/参数不支持为 `UNSUPPORTED_FORMAT`、超限为 `LIMIT`，认证体失败/错口令/标签损毁统一 `AUTH_FAILED`，并由 K/V/I 边界在派生前判定 | `C-K01`、`C-I01`、`C-I04`、`C-I05`、`C-U05` | A02/三端 XC-04 协调决策人 | 作为 A03 封闭错误契约；不擅改 A02，等待 XC-04 复核 |
| A02 时间/格式表述 | A02 SP-004/SP-079 已明确指出 Linux 私库导出 tar mtime=0 与正式成功规则待冻结；本契约不将 Linux 现状当 Android 成功证据，正式导出继续阻断 | `C-I05`、`C-I01` | 三端协调决策人；Q04 | 仅登记，不擅改 A02 |

### 12.2 未覆盖/去向说明

- P5 可选能力（X01–X06）、AI/语音/模型运行时、新头像 X06、首版外链/邮件/分享/系统联系人/通知/同步：不进入本契约接口实现；由 SP-061–078、SP-051、TC-024–032、SP-076（L02 阻塞）及后续独立评审处理。首版仅保留“不链接、无入口、无导出/模型输入、未批准解码仅首字”的禁止性边界。
- 备份/设备迁移/卸载重装/系统报告/构建签名/供应链：相关平台规则与最终 APK 证据由 A04、S01、S03、S04、Q04、R01–R03、TC-016、TC-020、TC-024、TC-032 处理；A03 仅规定敏感状态/句柄不得进入可序列化对象、日志或 saved state。
- 真机性能/帧时间/峰值内存/图片解码器/无障碍/IME/剪贴板/屏幕捕获：由后续 P1/P4 任务（Q03/Q04/Q05、S03、D04）验证；A03 不宣称这些能力已通过。
- 未实现/未验证项：本文件所有契约与假实现行为仅为设计；F01/F02/D01/A04/A03-3 产物不在当前输入范围（不推断项目未开展）；所有场景 `NOT_RUN`；独立复核前状态保持 `PENDING INDEPENDENT REVIEW`。

### 12.3 跨工位公开口径

- **D01**：使用与 `C-U01`/`C-U02`/`C-U03`/`C-U04`/`C-U05` 相同的状态语义（含三锁态 `LOCKED_EMPTY`/`LOCKED_WITH_VAULT`/`LOCKED_STATE_UNKNOWN`、独立设备安全/写阻断门且安全门优先、单独写阻断首版暂停业务入口、加载/空/错/冲突/阻塞、焦点与中英文双语、未知不渲染为空库、结果动作白名单仅 `NOT_SUBMITTED` 本页允许 `START_NEW_EXPORT`、`FAILED` 不开放、未来 `SUCCESS` 本页仅关闭、安全标签不回显原始文件名）；本契约不重定义 D01 的视觉 token 数值。
- **F02**：公开设计需求为业务日期与文件时间分开、保留未知字段和原字节、固定日期 **2027-03-05**、同名人物按稳定 ID 区分、整目录跳过计一、未枚举写未知、范围内不可读即失败；本契约的 M/I/U 契约与夹具约定按此对齐，`GAP-015` 仍未冻结，不据此判定正式导出成功。
- **A05**：A05 仅做设备规划；本契约不加入对设备虚拟化、联网认证或硬件密钥的强制依赖，也不将这些作为契约前提；设备/系统支持范围仍由后续 D-005/Q04 真机证据决定，不把规划或文档复核表述为运行时已验证；受控恢复仍待独立批准。
- **当前输入范围**：本文件未纳入其他 Worktree 成果，仅表述当前输入范围；不推断项目未开展、不推断其他 Worktree 不存在，也不将未纳入材料写成通过。

### 12.4 与 D01、A05 的可观察行为差异（仅据卡内摘要，不推断未纳入产物）

| 对照 | A03 可观察行为（本契约强制） | 差异/影响 |
|---|---|---|
| D01 | 在原有三锁态之外，新增独立设备门可观察状态/阻断：`DEVICE_POLICY_COVERED`（安全门优先；不显示口令输入/解锁/新建/导入/解密/导出/旧结果）与单独 `DEVICE_WRITE_BLOCKED`（首版暂停业务入口、禁止新建/导入/普通写入/改密/发布并保全密文，不新授予解密/普通浏览/导出/迁移）；导出结果页仅 `NOT_SUBMITTED` 允许 `START_NEW_EXPORT`（新流程重新确认范围/会话/授权/新目标），`FAILED` 单独不开启新导出，未来 `SUCCESS` 本页仅 `DISMISS`、退出后正常独立入口不受影响；`BLOCKED_TIME_RULE` 仅 `DISMISS`；`UNKNOWN_OUTCOME` 不显示重试/覆盖/自动删除；写前无提交、写后无法确认、已明确失败且有外部残留分开；锁定/设备禁止不展示旧结果/不开放动作，重新认证新绑定后才允许适用动作；人工清理仅用户自行处理提示，不授权删除；安全标签不回显原始文件名；改密确认提交后旧页面立即失效并须新口令重新认证；行政到期/证据复评日期不产生自动锁屏或状态变化 | D01 只提供视觉 token 与样式；若 D01 的既有状态/动作矩阵或预览仍允许“已证明失败”直接新导出、未来成功新导出或在锁/设备禁止时展示旧结果，以 A03 封闭语义补齐；A03 不重定义 D01 视觉数值。D01 产物不在当前输入范围，差异为公开行为口径 |
| A05 | A03 只消费明确批准的本地 `DevicePolicyInput`：APK 不自造 attestation/root/模拟器/调试/网络检测，无法在 APK 证明的条件保持 `PENDING_DISTRIBUTION_OR_LAB`/未决并交分发与实验室，待定来源不授予 `ALLOW`；`SAFETY_COVER_AND_REVOKE` 优先于 `WRITE_BLOCK`，安全门先遮盖撤销且不询问口令/不解密/不导出；单独 `WRITE_BLOCK` 首版暂停业务入口、保全密文并禁止新建/导入/普通写入/改密/发布，不新授予解密/普通浏览/导出/迁移；区分写限制与已知失陷；设备许可不是库存在性/会话/操作结果，确认无库不越权、已出现目标须用该库重新认证、未知继续阻断；行政到期/证据复评日期不自动锁库或触发/解除状态；恢复资格不恢复旧授权，须重新评估库状态并重新认证；受控恢复仍待独立批准；不引入设备虚拟化/联网认证/硬件密钥强制依赖 | A05 仅设备规划；若其规划期望 APK 自行证明/检测设备条件、按日期自动重锁或从确认无库推导写入许可或借写限制授予解密/浏览/导出/迁移，A03 不采用该可观察行为；条件未由分发/实验室证明时显示未决/阻断而非“已验证”；受控恢复未获独立批准前不视为可用。A05 产物不在当前输入范围，运行时状态仍 `UNKNOWN` |
