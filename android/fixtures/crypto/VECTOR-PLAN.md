# F01-1 正式互操作样本准备计划

- 任务：F01-1（F01 的向量准备文档；本卡不生成样本文件、不运行密码学代码）
- 状态：**DRAFT · NOT VERIFIED · PENDING INDEPENDENT REVIEW**；样本集**未冻结**；不给出安全结论
- 日期：2026-12-17
- 规划与证据基线：B0（`docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv`、A02 `android/planning/threat/` 两文档、当前工作区 Linux 只读源码与测试）
- 持续阻断：**GAP-015 保持阻断**。私库加密导出的时间语义未冻结，任何涉及 `export_private`/私库交换包时间语义的样本不得解阻断、不得宣称通过或冻结。
- 唯一可写文件：本文件与同目录 `VECTOR-CASES.md`。本卡未修改 Linux 源码、测试、随机源、参数、协议或 Android 实现，未生成密钥、未运行加密/解密、未执行测试或构建。

> 本文件定义“以后由合格执行者在授权下生成什么、如何记录来源与摘要、什么条件下才允许冻结”。其中所有生成项、摘要项、审查项和实测项均为待办；随机密文不要求每次重建逐字节相同。独立合格审查与实际实测完成前不得视为冻结，不得把本文件当作安全证明。

## 1. 范围与原子的区分

### 1.1 本卡交付与不做事项

本卡交付：

1. 公开虚构向量的清单、版本标识、来源、生成前提、固定样本与摘要待填字段；
2. RMVAULT1 v1 交换包与 ForestPrivate01 私库对象的独立定义；
3. 口令原始码点长度、NFC 后码点与 NFC 后 UTF-8 字节的明确区分；
4. 与 `VECTOR-CASES.md` 对应的正常互读、错口令、截断、篡改、资源拒绝、改密新旧副本与中断用例，以及可观察预期和按最终发布事实判定的“发布前失败不得产生可信新库 / 发布同步完成保留完整新库 / 结果未知先核实”约束。

本卡不做：不修改或替换 `os.urandom`/`uuid.uuid4` 等随机源；不降低、覆盖或优化 Argon2id 参数；不采用测试替身生成正式样本；不自创格式、头、AAD 或归档规则；不生成密钥/盐/nonce/密文；不运行测试、构建、设备验证、加密或解密；不冻结向量；不签发“安全通过”结论；不改 GAP-015、GAP-001、GAP-013 等登记。

### 1.2 术语与核验口径

- **正式默认样本**：以后由 Linux 正式入口、未猴补丁的真实模块常量、原样随机源和正式默认 KDF 参数生成的公开虚构样本。
- **固定保存样本**：生成后按清单登记并保存的某一组确定字节（`.forest` 包，或私库的 `vault.meta`/`.enc` 文件树）。互读与固定摘要核验针对该保存样本逐字节/逐文件进行；固定输入样本始终不改。
- **重新生成样本**：以后用相同虚构输入再次走正式入口生成的新产物。由于随机盐、nonce、主密钥、对象 ID 变化，**不要求**与固定保存样本的密文字节相同；只核对结构、参数、成员内容语义与互读行为。
- **按最终发布事实判定**：认证失败、截断、篡改、非默认参数拒绝、资源拒绝、成员策略拒绝等发布前拒绝，以及已确定在最终发布前生效的取消，不得留下可见、可解锁、可被 UI 当作成功结果的新库/新版本或部分明文。最终发布/同步先完成时保留完整新库，随后锁定、取消、回执丢失、授权撤回、迟到回调或错误回执不得删除、回滚、覆盖或改判失败；结果未知时先锁定遮盖并只读核实，不盲重试、覆盖、清理或宣称失败。无库初始化不要求旧会话，发现实际目标后须按该库重新认证。详细对照断言见 `VECTOR-CASES.md` §1.2。

## 2. 只读核对结果与出处

### 2.1 任务、计划与 A02 依据

| 依据 | 核对到的要求 |
|---|---|
| `AGENTS.md` | 安全与隐私优先；保留现有 Linux/Qt 安全、无障碍与键盘行为；提交说明依据、实际验证与未验证项。 |
| `docs/android/Forest-Android-Plan-v0.1.md` §04、§06 F01/K01–K03/V01–V03/I01–I05、§08 | F01 交付“Linux 生成正式参数虚构包及私库向量，含组合字符、篡改、错口令”；口令按原始 Unicode 码点数检查→NFC→UTF-8；Argon2id 262144 KiB、3 轮、4 路、32 字节；RMVAULT1 v1 仅接收正式默认参数；分离包口令与新库口令；失败不产生可见结果；随机密文不得要求相同。 |
| `docs/android/Forest-Android-Tasks-v0.1.csv` F01 行及 K01/K02/K03/I01–I05/Q01/Q02 | F01 为 P0 前置样本准备；后续 K/I/V/Q 任务消费这些样本；不得跨目录写实现或其他任务文件。 |
| `android/planning/threat/THREAT-MODEL.md` AS-001/AS-002/AS-003/AS-010/AS-011、TB-001/TB-003/TB-006/TB-007/TB-014 | 口令、主密钥、派生密钥、私库索引与交换包均属高/极高敏感资产；交换包口令独立；`PrivateLibrary` 仅存认证密文；旧备份与导出不因改密失效；Android 禁止明文暂存与外部工作库。 |
| `android/planning/threat/SECURITY-PARITY.md` SP-001–SP-011、SP-021–SP-023、SP-026–SP-029、SP-034、SP-079、GAP-001/GAP-003/GAP-013/GAP-015、TC-001–TC-008/TC-011/TC-014 | D-001：Android 首版只接受 `memory_kib=262144`、`iterations=3`、`lanes=4`，拒绝其他组合含更高参数；SP-001 明确“原始不足 12 拒绝；原始达到 12 但 NFC 后不足 12 仍通过长度阶段；规范等价仅在双方原始均达 12 时保证相同派生输入”；SP-007 明确 ForestPrivate01 AAD 上下文；GAP-015 阻断私库加密导出时间语义；所有测试仅 `TEST_PRESENT`，Android 均 `NOT_RUN`。 |

### 2.2 Linux 正式入口（只读源码）

| 文件与位置 | 核对到的事实 |
|---|---|
| `src/forest/vaultcrypt.py:53-78` | `MAGIC=b"RMVAULT1"`、`VERSION=1`、`MIN_PASSPHRASE=12`、默认 `KDF_MEMORY_KIB=262144`、`KDF_ITERATIONS=3`、`KDF_LANES=4`、`SALT_LEN=16`、`NONCE_LEN=12`、`KEY_LEN=32`、`TAG_LEN=16`；`MAX_KDF_MEMORY_KIB=524288`、`MAX_KDF_ITERATIONS=6`、`MAX_KDF_LANES=8`、`MAX_HEADER=4096`、`MAX_FILE=512 MiB`、`MAX_UNPACKED=1 GiB`、`MAX_MEMBERS=100000`。 |
| `src/forest/vaultcrypt.py:142-162` | `_passphrase_bytes` 先 `len(passphrase) < 12` 检查，再 `unicodedata.normalize("NFC", passphrase).encode("utf-8")`；`_derive_key` 调用 `cryptography` 的 Argon2id。长度阶段与 NFC/UTF-8 编码阶段顺序明确。 |
| `src/forest/vaultcrypt.py:181-244` | `encrypt` 生成头 `version/kdf/cipher`，每次 `os.urandom` 取盐和 nonce，AAD 为原始 `MAGIC+4字节大端头长+头JSON`；`decrypt` 校验魔数/头长/版本/KDF/cipher、严格 Base64 和范围后派生密钥并 AES-GCM 解密；`_check_int` 接受 Linux 范围但 Android 首版按 D-001 只接受默认值。错误分为 `NotAnExport`、`UnsupportedExport`、`WrongPassphraseOrDamaged`。 |
| `src/forest/vaultcrypt.py:248-311` | `collect` 只收集 `_template.md` 和 `people/` 下普通文件/目录，跳过隐藏项、临时 `.forest-*`（不列入 `skipped`）、链接及非普通文件，不导出 `ai/`、`tools/`；`pack` 使用 PAX tar 后 `gzip.compress(..., mtime=0)`；`reader is not None` 路径把 tar 成员 `mtime` 置 0（GAP-015 根因）。 |
| `src/forest/vaultcrypt.py:352-385,389-460,476-518` | `export_library`/`export_private`/`_finish_export` 写出同目录临时密文再替换、默认不覆盖、可选读回且只做 `decrypt`+`_check_members` 结构校验；`_allowed`/`_check_members` 检查路径/类型/重复/解包总量/成员数，但**未显式拒绝 `people/` 下隐藏成员**（GAP-013）；`import_library` 先认证/成员检查，再在目标父目录建明文 `.forest-import-*` 暂存并最终改名。Android 不得照搬该明文暂存。 |
| `src/forest/vault/encrypted.py:23-72` | `META=Path("vault.meta")`、`MAGIC=b"ForestPrivate01"`（15 字节）、`INDEX_LIMIT=32 MiB`、`HEADER=len(MAGIC)+16+12+32+16=91`；`_seal` 每次随机 12 字节 nonce 并用 `AESGCM(key).encrypt(nonce, data, MAGIC+context)`；`_open` 验证失败转 `OSError("authentication failed")`；`_derive` 固定调用 `vc._derive_key(password, salt, 262144, 3, 4)`；`_wrap` 用 16 字节随机盐和上下文 `b"key"`；`_validate` 限制 `_template.md`、`people/` 非隐藏路径和回收站映射。 |
| `src/forest/vault/encrypted.py:78-174,284-299` | `PrivateLibrary.create` 随机生成 32 字节主密钥并写认证 `vault.meta`；`_load_index` 用原头绑定 `b"index"+header`，验证 JSON、对象 ID `[a-f0-9]{32}`、路径和保留期；`lock` 只丢密钥/映射引用；`change_password` 验证当前口令后用同一主密钥重新包裹并重提交索引；`_commit` 在目录锁下核对 `vault.meta==_snapshot` 后 `atomic_replace`；`_put` 先 `atomic_create` 随机 `uuid4().hex.enc`，对象 AAD 为 `oid.encode()`；`active_files` 排除回收站。 |
| `src/forest/vault/library.py:57-104`、`src/forest/vault/files.py:7-30` | 临时文件+fsync+原子替换/硬链接不覆盖、目录 fsync；有界读取拒绝绝对路径、`..`、软链接与特殊文件。用于理解失败原子性与路径边界，不替代 Android 实现验证。 |

### 2.3 Linux 测试替身与测试证据（仅 `TEST_PRESENT`，未运行）

| 测试文件 | 替身/证据 | 对生成样本的约束 |
|---|---|---|
| `tests/test_vaultcrypt.py:27-33` | autouse `fast_kdf` monkeypatch：`vc.KDF_MEMORY_KIB=8192`、`KDF_ITERATIONS=1`、`KDF_LANES=1`。 | 该文件多数导出/篡改/往返测试使用低参数替身，**不得**把这些测试产物当作正式默认包来源。 |
| `tests/test_vaultcrypt.py:101-110` | `test_real_default_parameters` 先 `monkeypatch.undo()`，检查导出头 `(argon2id,262144,3,4)` 并可 `inspect`。 | 仅证明存在真实默认导出检查；本轮未运行，不证明当前环境可生成或私库真实参数通过。 |
| `tests/test_vaultcrypt.py:142-219,231-243,245-290,400-407` | 存在“每次导出不同/头不含姓名”、错口令不写、篡改 salt/nonce/密文/标签/截断、巨大内存头、敌意归档、逐字节改动拒绝等测试名称/代码。 | 仅作为反例设计线索；测试名称不等于通过；未覆盖的隐藏成员/对象 ID 交换/私库盐标签等不得假称已测。 |
| `tests/test_private.py:12-15` | autouse `fast` monkeypatch：替换 `encrypted._derive` 为 `vc._derive_key(p,s,8192,1,1)`，并设 `vc.KDF_MEMORY_KIB=8192`。 | 所有私库测试（含往返、并发、提交失败、改密）都被低参数替身加速；**没有任何已定位测试直接验证私库真实默认 KDF**。正式私库向量必须由未启用该替身的正式入口生成。 |
| `tests/test_private.py:80-145,176-187` | 存在私库往返、`.enc` 字节改密前后不变、锁定/旧快照拒绝、并发/损坏密文/截断 meta、原子替换失败保留旧版等 `TEST_PRESENT` 代码。 | 作为私库用例反例依据；未运行；未直接定位改密中断各写入点、旧备份实际解密、错误当前口令/短新口令等完整矩阵，故本计划将它们列为待生成/待实测。 |

### 2.4 只读权限限制与未读取项

- 尝试只读 `tests/conftest.py` 与 `tests/fixtures/library/*` 时被环境配置策略拒绝；因此没有依据这些文件内容作判断，也没有复制其中任何数据。
- 未运行 Git，未核对当前工作区实际提交 SHA 或与 B0 的差异；生成时必须在本计划 §7 中补充实际源码提交与文件摘要，不能仅引用 `b7a1e533...` 文档基线。
- 本卡读取的测试仅 `TEST_PRESENT`；任何“已通过”“已复现”均不成立。

## 3. RMVAULT1 v1 交换包与 ForestPrivate01 私库对象的严格分离

### 3.1 RMVAULT1 v1 交换包（一次性加密导出/导入文件）

| 项目 | 定义与约束 |
|---|---|
| 角色 | 跨设备/跨实现搬运的**单个密文交换文件**，不是私库目录，也不是私库索引/对象格式。 |
| 字节布局 | 8 字节 `RMVAULT1`；4 字节大端 JSON 头长 `N`；`N` 字节 UTF-8 JSON 头；其后 AES-256-GCM 密文和 16 字节标签。AAD = 原始前 `12+N` 字节（魔数+长度+头）；头最多 4096 字节，`N=0` 或过短/超长拒绝。 |
| 头字段 | 仅 `version=1`、`kdf={name:"argon2id", memory_kib, iterations, lanes, salt(base64)}`、`cipher={name:"aes-256-gcm", nonce(base64)}`；不含姓名、文件名、人数。盐固定 16 字节、nonce 固定 12 字节；每次导出随机新值。 |
| 正式默认参数 | `memory_kib=262144`、`iterations=3`、`lanes=4`、Argon2id 派生 32 字节；**F01 正式正向样本只用此默认参数**。 |
| Android 接收策略 | D-001：首版只接受 `262144/3/4`，其他组合（含更高 `524288`、`6` 轮、`8` 路）在 Argon2id 分配/派生前拒绝；不因性能或兼容降参、不改算法。Linux `decrypt` 当前接受 8192–524288 KiB/1–6 轮/1–8 路且 `encrypt` 可覆盖，这是 GAP-001 的现状，不得作为 Android 默认。 |
| 口令语义 | 包口令仅用于该交换包加密；与 Android 导入后新加密库的库口令分开。历史交换包始终使用**制作时独立包口令**（本样本 `F01-RV1-FROMPRIV-01` 使用 `PV-RV1-EXPORT-01`），不因源私库后来改密而改变；新旧库口令均不得替代包口令，包口令也不得替代库口令。长度检查先于 NFC；NFC 后 UTF-8 作为 Argon2id 输入。详见 §4。 |
| 明文内容 | 经认证后才可进入 gzip/PAX tar 解析；源数据只允许 `_template.md` 与 `people/` 普通文件/目录。导出排除隐藏项、软链接、回收站、`ai/`、`tools/`；Android 导入还必须拒绝隐藏成员、重复/穿越/绝对路径/反斜杠/NUL/链接/特殊项/名称冲突（GAP-013 必须由 Android 补齐）。 |
| 资源上限 | Linux 常量：单包 `512 MiB`、解包总量 `1 GiB`、条目数 `100000`、头 `4096` 字节；Android 可进一步收紧但须提前告知，超限保留原件并拒绝，禁止跳过认证或降参。 |
| 失败与导入 | 错口令/截断/篡改/未认证一律失败关闭；Linux `import_library` 产出新明文标准库并将明文暂存在 `.forest-import-*`，这是 Linux 现状；Android 仅允许验证全部成员后创建**新加密库**并最终原子发布，禁止明文暂存。发布前失败/取消已生效不得出现可信新库；发布/同步先完成后保留完整新库，随后锁定/取消/回执丢失不得删除或回滚；结果未知先遮盖只读核实（见 `VECTOR-CASES.md` §1.2）。 |
| 已知差异/阻断 | GAP-001（KDF 接收范围）、GAP-003（错误分类）、GAP-009（`.forest-*` 跳过计数）、GAP-013（隐藏成员）、GAP-015（私库导出 tar mtime=0 且与 gzip 头/业务日期不同）。 |

### 3.2 ForestPrivate01 私库对象（目录形态认证加密库）

| 项目 | 定义与约束 |
|---|---|
| 角色 | Android/桌面的**私库持久化格式**。由 `vault.meta` 认证元数据与随机命名 `.enc` 数据对象组成；不是 RMVAULT1 交换包，也不通过 tar/gzip 交换。 |
| 包裹头 | `vault.meta` 开头 `MAGIC=b"ForestPrivate01"`（15 字节）+ 16 字节随机盐 + 12 字节 nonce + 32 字节主密钥密文 + 16 字节标签，共 91 字节；主密钥 32 字节随机生成，口令只用于包裹。派生固定用 `262144/3/4` 默认参数（源码 `_derive`，不从头读取参数）。 |
| AAD 上下文 | 逐字节为 `MAGIC + context`：包裹 `context=b"key"`；索引 `context=b"index"+原始包裹头`；对象 `context=对象 ID 的 ASCII 字节`（32 位小写十六进制）。每个索引/对象/包裹写入使用独立随机 12 字节 nonce 和 16 字节标签；禁止对象 ID 互换、旧头重放、盐/标签/密文替换。 |
| 索引 | 认证加密的 JSON `[files, days]`；`files` 为受控逻辑路径→32 位小写十六进制对象 ID；`days in DAYS`；路径白名单含 `_template.md`、`people/` 非隐藏路径、回收站 `.forest-trash/<token>/<name>` 映射；索引上限 32 MiB；非法结构失败关闭。 |
| 数据对象 | 随机 `uuid4().hex.enc`，内容为 12 字节 nonce + AES-256-GCM 密文/标签；读取限长并绑定对象 ID AAD；提交先写不可变随机对象并同步，再原子替换 `vault.meta`，失败最多留未引用密文，不得半开或索引指向半写对象。 |
| 改密语义 | `change_password(current,new)` 先验证当前口令，成功后用**同一主密钥**以新口令重新包裹，并重认证索引；`.enc` 对象字节不变。旧 `vault.meta`/旧整库/旧私库副本仍使用**旧库口令**解开旧内容；历史交换包不是旧私库副本，始终使用制作时独立包口令（本样本 `PV-RV1-EXPORT-01`），新旧库口令均不得替代它。**改密不撤销旧备份**，不宣称泄露后可撤销；怀疑密钥泄露须另建新密钥库迁移。Android 改密在最终发布/同步并确认后，撤销旧会话、旧授权与迟到回调并以新库口令重新认证；结果未知先锁定核实。这些属于 Android 目标而非 Linux 静态事实的替代。 |
| 失败与锁定 | 错口令、meta/索引/对象截断或篡改、缺对象、旧头/对象 ID 互换均失败关闭且不半开；锁定清密钥/索引引用，不承诺内存即时清零。 |
| 已知阻断 | **GAP-015**：`export_private` 经 `pack(reader=...)` 将 tar 成员 `mtime` 置 0，标准库导出保留 `int(st_mtime)`，`gzip.compress(...,mtime=0)` 与业务日期又是不同时间维度；三端时间语义未冻结，私库导出向量的时间预期保持阻断。 |

### 3.3 不得混淆的边界

- RMVAULT1 的头/KDF/AAD/盐/nonce 与 ForestPrivate01 的魔数/包裹头/索引 AAD/对象 AAD 是两套独立协议字节语义；任何测试、摘要或错误结论不得跨格式借用。
- 一个 RMVAULT1 文件不能作为私库直接打开；私库目录也不能直接当交换包导入。
- Linux `import_library` 生成明文标准库，不是 Android 私库；`export_private` 的 `reader` 路径时间语义是 GAP-015，不是标准库 `export_library` 的 mtime 行为。
- 正式默认参数适用于两套格式的正向向量；测试替身 `fast_kdf`/`fast` 的低参数产物不属于任何正式默认样本。
- **口令作用域严格分离**：旧私库副本/旧整库副本使用旧库口令 `PV-PRIV-OLD-01`；改密后的新私库副本使用新库口令 `PV-PRIV-NEW-01`；历史交换包使用其制作时独立包口令（`F01-RV1-FROMPRIV-01` → `PV-RV1-EXPORT-01`；其他交换包 → 各自登记的公开虚构包口令）。新旧库口令均不得替代该样本的包口令，包口令也不得替代旧/新私库口令。旧私库副本可被旧库口令解开不等于该口令能开历史交换包。

## 4. 口令语义与公开虚构口令向量

### 4.1 必须保持的顺序

1. 对**原始输入**按 Unicode 码点计数；码点少于 12 立即拒绝（在 Argon2id/写入前拒绝）。
2. 原始长度通过后，再按 `unicodedata.normalize("NFC", passphrase).encode("utf-8")` 生成 Argon2id 输入；**不在 NFC 后重新检查码点长度**，不 trim、不截断、不补齐、不按 UTF-16 代码单元计数。
3. 因此必须分别记录：`原始码点数`、`NFC 后码点数`、`NFC 后 UTF-8 字节数`；UTF-16 单元数仅作诊断反例，不参与判定。
4. 两个 NFC/NFD 等价输入只有在**原始码点均 >=12**时保证 NFC 后派生输入相同；若仅一方原始长度达标，各自按原始长度判定，不得声称等价输入接受结果一致。

### 4.2 公开纯虚构口令/输入表（不得用于真实库）

所有字符串为公开测试常量；下表计数为人工按 Unicode 规则核算，尚未由测试工具执行核验。

| ID | 原始输入（表示方式） | 原始码点数 | NFC 后码点数 | NFC 后 UTF-8 字节 | 备注/预期 |
|---|---|---:|---:|---:|---|
| `PV-CH-12` | `松风竹影清泉明月石桥小雨` | 12 | 12 | 36 | 中文 12 码点，通过长度阶段；UTF-16 单元同为 12。 |
| `PV-CH-11` | `松风竹影清泉明月石桥小` | 11 | 11 | 33 | 中文 11 码点，原始不足 12，拒绝；不得用 NFC 后字节数替代。 |
| `PV-EM-12` | `松风竹影清泉明月石桥🧭🧭`（末两项为 U+1F9ED ×2） | 12 | 12 | 38 | 补充平面 2 个码点；UTF-16 单元 14；通过长度阶段。 |
| `PV-EM-11` | `松风竹影清泉明月石桥🧭`（U+1F9ED ×1） | 11 | 11 | 34 | 原始 11 码点但 UTF-16 单元为 12；若按 UTF-16 会误接收，正确行为是**拒绝**。 |
| `PV-NFC-BOTH-NFC` | `Café Léna 2027!`（é 为 U+00E9，共 2 个） | 15 | 15 | 17 | 与 NFD 版本规范等价且双方原始均 >=12；通过，NFC 后 UTF-8 17 字节。 |
| `PV-NFC-BOTH-NFD` | `C a f e U+0301` + 空格 + `L e U+0301 n a` + 空格 + `2027!`（即 `Café Léna 2027!` 的 NFD） | 17 | 15 | 17 | 通过；NFC 后与 `PV-NFC-BOTH-NFC` 输入字节相同；不得因原始 17 与 15 不同而派生不同输入。 |
| `PV-NFC-ONE-NFC` | `Café Léna 7`（é 为 U+00E9，共 2 个） | 11 | 11 | 13 | 原始不足 12，**拒绝**；虽然 NFC 后字节 13 ≥ 12 也不能通过。 |
| `PV-NFC-ONE-NFD` | `Café Léna 7` 的 NFD（`C a f e U+0301` + 空格 + `L e U+0301 n a` + 空格 + `7`） | 13 | 11 | 13 | 原始 13 达标，**通过长度阶段**；NFC 后仅 11 码点，不二次检查；NFC 后字节与 `PV-NFC-ONE-NFC` 相同，但两者接受结果不同是 Linux 顺序的明确结果，不是等价性 bug。 |

补充公开虚构口令（供用例引用，不属于“覆盖边界”四组）：`PV-RV1-WRONG-01 = Café Léna 2028!`（原始 15、NFC 15、UTF-8 17 字节，与 `PV-NFC-BOTH-NFC` 同长度但不同值）；`PV-PRIV-OLD-01` 复用 `PV-CH-12`；`PV-PRIV-NEW-01` 复用 `PV-EM-12`；`PV-PRIV-NEW-SHORT-01` 复用 `PV-CH-11`；`PV-PRIV-WRONG-01 = 松风竹影清泉明月石桥小雨!`（原始 13、NFC 13、UTF-8 37 字节）；`PV-RV1-EXPORT-01 = 松风竹影清泉明月石桥小舟`（原始 12、NFC 12、UTF-8 36 字节，用于私库导出样本 `F01-RV1-FROMPRIV-01` 的制作时独立包口令；不得被旧库口令 `PV-PRIV-OLD-01` 或新库口令 `PV-PRIV-NEW-01` 替代，它也不得替代旧/新私库口令）。

**说明**：`PV-NFC-ONE-NFD` 表明“原始达到 12 但 NFC 后可能少于 12”是允许通过长度阶段的既有 Linux 语义；Android 必须按此顺序实现，不得在 NFC 后补一次长度检查，也不得宣称所有 NFC/NFD 等价输入接受结果一致。

### 4.3 口令表登记：八个描述符、六个用例

- 描述符共 **8** 个（`F01-PV-01`–`F01-PV-08`），分别对应 §4.2 八组公开虚构输入；用例共 **6** 个（`PV-C01`–`PV-C06`），具体见 `VECTOR-CASES.md` §2。
- 登记绑定不得重复/遗漏：

| 描述符 ID | 对应 §4.2 输入 ID | 原始码点 / NFC 码点 / NFC UTF-8 字节 | 对应 `VECTOR-CASES.md` 用例 | 状态 |
|---|---|---|---|---|
| `F01-PV-01` | `PV-CH-12` | 12 / 12 / 36 | `PV-C01` | `NOT_RUN` |
| `F01-PV-02` | `PV-CH-11` | 11 / 11 / 33 | `PV-C02` | `NOT_RUN` |
| `F01-PV-03` | `PV-EM-12` | 12 / 12 / 38 | `PV-C03` | `NOT_RUN` |
| `F01-PV-04` | `PV-EM-11` | 11 / 11 / 34 | `PV-C04` | `NOT_RUN` |
| `F01-PV-05` | `PV-NFC-BOTH-NFC` | 15 / 15 / 17 | `PV-C05` | `NOT_RUN` |
| `F01-PV-06` | `PV-NFC-BOTH-NFD` | 17 / 15 / 17 | `PV-C05` | `NOT_RUN` |
| `F01-PV-07` | `PV-NFC-ONE-NFC` | 11 / 11 / 13 | `PV-C06` | `NOT_RUN` |
| `F01-PV-08` | `PV-NFC-ONE-NFD` | 13 / 11 / 13 | `PV-C06` | `NOT_RUN` |

## 5. 固定样本格式字段、随机生成与核验规则

### 5.1 固定公开包本身含有的格式字段与固定样本观测字段（两者分开）

- **协议静态格式字段（所有同格式样本固定）**：`RMVAULT1 v1` 的 8 字节魔数、版本、4 字节大端头长、头 JSON 字段结构与类型、默认 `argon2id/262144/3/4`、16 字节盐/12 字节 nonce/16 字节标签长度、AAD 为原始前缀、头/文件/解包/成员限额；`ForestPrivate01` 的 `ForestPrivate01` 魔数、91 字节包裹头布局、`key`/`index+原头`/对象 ID 的 AAD 上下文、默认 KDF、索引结构/32 MiB 上限/路径白名单。上述字段是协议契约，不因固定保存样本改变。
- **固定保存样本自身观测字段（只属于该样本）**：该固定 `.forest` 或私库样本实际生成后具有的头长/头字节摘要、盐/nonce、密文/标签摘要、`artifact_bytes`/`artifact_sha256`、`vault.meta` 摘要、对象 ID/文件名/摘要、成员清单与时间字段等。生成后按实填写并随固定样本保持只读；它们是该样本的观测元数据，**不是**要求后续随机生成复现的协议输入，不得额外固定、注入或重用。
- **固定保存样本**：以后生成的 `.forest`、`vault.meta` 与 `.enc` 按清单保存为固定样本，填写字节长度和 SHA-256；互读/负例测试优先复制固定样本再操作，防止测试改动原始固定样本；固定输入样本始终不改。

### 5.2 不得固定、注入或重用随机源

1. **随机源原样**：生成只能使用正式入口原有的 `os.urandom`/`uuid.uuid4` 随机来源；不得 monkeypatch、固定种子、替换为伪随机、注入固定样本中的盐/nonce/对象 ID，或跨样本重用 nonce/盐/主密钥/对象 ID。随机字节不进入文档作为真实秘密；公开样本中的盐/nonce 只是已生成样本的公开元数据，后续由授权生成步骤填写。
2. **不要求重加密字节相同**：同一虚构输入再次生成时，盐、nonce、主密钥、对象 ID 均随机，故包/私库字节和摘要可以不同。不得用“重新生成必须与固定样本 SHA-256 相同”作为验收条件；应核验：
   - 固定保存样本：自身摘要、头字段、长度、成员/对象清单与期望一致；其观测随机字段仅用于核对本固定样本；
   - 重新生成样本：仍符合相同协议静态格式/正式默认参数/逻辑成员内容语义且能与另一实现互读；每次密文不同不是失败；
   - 随机性反例：固定保存样本中盐/nonce/对象 ID 不得跨样本无变化，不能用修改随机源或注入观测字段制造确定性。
3. **不做参数替换**：所有正向正式样本只在正式默认 `262144/3/4` 下生成；不得使用 `fast_kdf`、`fast` 或任何覆盖参数来取得快速产物。负向非默认参数用例在 `VECTOR-CASES.md` 中仅定义拒绝策略与未来授权夹具需求，本卡不生成有效非默认样本。
4. **摘要待填**：本文件不填写任何伪造摘要、盐、nonce、密文或时间戳；所有摘要/长度/元数据字段在生成后由执行者如实填写，独立审查前保持 `待填`。

## 6. 公开虚构向量清单、版本与 Manifest 字段

### 6.1 向量集版本（草稿，未冻结）

- 向量集 ID：`F01-VEC-SET`
- 清单模式版本：`manifest_schema_version = 1`
- 清单内容版本：`vector_set_version = 0.1-draft`（**未冻结**；独立审查与实测完成后才可讨论升级/冻结版本号）
- 冻结状态：`NOT_FROZEN`（独立合格审查与实测前禁止改为冻结）
- 默认参数标记：`kdf_defaults = {name: argon2id, memory_kib: 262144, iterations: 3, lanes: 4, key_len: 32}`
- 来源基线：`B0`（文档引用）；实际生成时必填 `generator_commit`、工作树差异说明和 `source_file_sha256` 列表（均待填）。

### 6.2 未来 Manifest 必填字段（待填项明确）

| 字段 | 说明 | 初始值 |
|---|---|---|
| `vector_id` | 全局唯一 ID（如 `F01-RV1-POS-01`、`F01-FP1-POS-OLD-01`）。 | 本表列出 |
| `vector_set_version` | 生成时引用的清单版本；草稿不得标冻结。 | `0.1-draft` |
| `category` | `exchange-package`、`private-library`、`passphrase-descriptor`、`derived-negative`、`fault-snapshot`。 | 本表列出 |
| `format_profile` | 仅 `RMVAULT1-v1-default`、`ForestPrivate01-v1` 或 `descriptor-only`；不得自创。 | 待填/本表列出 |
| `format_contract_ref` | 固定协议静态格式字段引用（如 `RMVAULT1-v1-default` 魔数/版本/默认 KDF/头结构/AAD/限额，或 `ForestPrivate01-v1` 魔数/头布局/AAD 上下文/索引规范）；这部分是格式契约，不是随机字段。 | 待填 |
| `artifact_path` | 未来保存路径（相对 `android/fixtures/crypto/`）；本卡不创建二进制文件。 | 待填（尚不存在） |
| `artifact_bytes` / `artifact_sha256` | 固定保存产物或派生夹具的字节长度与 SHA-256（该固定样本的观测字段）；描述符向量可为 `n/a`，有归档时填归档摘要。 | **待填** |
| `header_sha256` / `meta_sha256` / `object_files[]` | 交换包头摘要；私库 `vault.meta` 摘要；对象数组含 `oid`、相对文件名、字节数、SHA-256、对应逻辑路径（均是该固定样本观测字段）。 | **待填** |
| `sample_observed_fields` | 该固定样本实际观测到的盐/nonce/密文/标签/头长/头字节/对象 ID/摘要/时间字段；生成后如实记录且随固定样本只读，不得另行固定、注入新生成或跨样本重用。 | **待填** |
| `randomness_policy` | 记录生成使用未修改 `os.urandom`/`uuid.uuid4`、每次新鲜随机、无固定种子/注入/重用随机字段；重新生成不要求密文字节相同。 | `REQUIRED`（证据待填） |
| `member_manifest[]` | 归档或逻辑库成员：路径、类型、字节数、SHA-256；私库另列索引映射目标；固定向量绑定唯一语料版本与精确字节清单。 | **待填** |
| `passphrase_ref` | 公开虚构口令 ID（引用本文件 §4.2/§4.3）及作用域（旧库口令/新库口令/独立包口令），禁止真实口令；注明使用 NFC/NFD 输入形态。 | 本表列出 |
| `plaintext_corpus_ref` | 纯虚构输入语料 ID/版本、四个必需文件各自的编码/换行/最终换行与逐文件摘要、输入来源；可选头像单独登记且不得混入不含头像的同一固定向量；不得引用真实数据或 `tests/fixtures` 未读取内容。 | 待填 |
| `generation_entry` | 使用的正式 Linux 入口函数/模块（例如 `vaultcrypt.export_library`、`PrivateLibrary.create`、`PrivateLibrary.change_password`）及参数未覆盖的事实。 | 待填 |
| `source_baseline` / `generator_commit` / `source_file_sha256[]` | 规划基线、实际源码提交、相关 Linux 文件 SHA-256（`vaultcrypt.py`、`encrypted.py`、`library.py`、`files.py` 等）。 | B0 引用；提交/文件摘要**待填** |
| `toolchain` | Python 版本、OS/架构、`cryptography` 版本与来源/摘要、OpenSSL 版本与 Argon2id 可用性记录；不得只写“可用”。 | **待填** |
| `derived_from` / `mutation_recipe` | 负例由哪个固定样本按确定性字节/文件操作派生；配方不得生成新密钥或改随机源。 | 本表/待填 |
| `expected_observation_ref` | 指向 `VECTOR-CASES.md` 用例与可观察预期，不预填“通过”。 | 本表列出 |
| `time_semantics` | 标准库导出 mtime、私库导出 tar mtime=0、gzip 头 mtime=0、业务日期分别记录；私库交换时间结论填 `BLOCKED_BY_GAP-015`。 | **待填/阻断** |
| `digest_filled_by` / `digest_filled_at` / `independent_reviewer` / `review_status` | 摘要填写执行者角色、填写时间、独立审查人（不得虚构姓名）与审查状态。 | **待填**；状态 `NOT_RUN` |

### 6.3 公开纯虚构语料（供未来生成使用，本卡不落盘、不生成向量）

- 语料 ID：`FICT-CORPUS-01`（草稿版本 `0.1-draft`），只含明确虚构标记（`FICT-F01-...`），不得混入任何真实姓名、真实联系方式或真实库。**本轮不生成任何语料文件或向量**。
- 四个必需语料统一输入规范：文本均使用 **UTF-8 无 BOM**；换行只允许 **LF（U+000A）**，禁止 CR/CRLF；每个文本文件末尾**恰好一个 LF**；不得含 NUL。固定向量的 `member_manifest` 必须登记每个文件精确字节数与 SHA-256；未登记前保持 `待填`。
- 输入来源：四个必需语料只允许来自同一版本的 `FICT-CORPUS-01` 冻结输入快照（由 F02/授权语料所有者提供并经独立审查登记；当前 `0.1-draft` 仅登记身份、标记与约束，不抄袭未读取的 `tests/fixtures`，也不临时编造替代文本）。若来源尚未冻结，相关生成保持 `PENDING_SOURCE`。

| 成员 | 必需性 | 编码 | 换行/结尾 | 输入来源（未来） | 标记/用途 |
|---|---|---|---|---|---|
| `_template.md` | 必需（四个之一） | UTF-8 无 BOM | 仅 LF，末尾恰好 1 个 LF | `FICT-CORPUS-01` 同一冻结快照中的纯虚构模板精确字节；来源未登记则 `PENDING_SOURCE` | `FICT-F01-TEMPLATE-01`；作为新人物模板成员 |
| `people/fict-lin.md` | 必需（四个之一） | UTF-8 无 BOM | 仅 LF，末尾恰好 1 个 LF | 同一 `FICT-CORPUS-01` 冻结快照中的 `虚构林澄` 人物精确字节；禁止从其他语料拼接 | `FICT-F01-PERSON-01`；含中文正文与补充平面符号 `🧭` |
| `people/fict-zhou.md` | 必需（四个之一） | UTF-8 无 BOM | 仅 LF，末尾恰好 1 个 LF | 同一 `FICT-CORPUS-01` 冻结快照中的 `虚构周岚` 人物精确字节；禁止从其他语料拼接 | `FICT-F01-PERSON-02`；用于第二人物/同名边界数据 |
| `people/attachments/fict-note.txt` | 必需（四个之一） | UTF-8 无 BOM | 仅 LF，末尾恰好 1 个 LF | 同一 `FICT-CORPUS-01` 冻结快照中的纯虚构附件精确字节；禁止以真实文件替代 | `FICT-F01-ATTACHMENT-01`；用于附件原字节无损核对 |
| `people/avatars/fict-lin.jpg` | **可选，独立另列（不属于四个必需）** | JPEG 二进制（非文本，不套用文本换行规则） | 不适用 | 仅在未来按 F02/隐私规则单独生成的非真实 256×256 JPEG；登记为独立语料变体 `FICT-CORPUS-01-OPT-AVATAR` 与自己的摘要/尺寸 | `FICT-F01-AVATAR-OPT-01`（规划占位）；未生成前为待填，不得用真实照片或未登记字节 |

- **禁止混成同一固定向量**：`F01-RV1-POS-01`、`F01-RV1-POS-CN-01`、`F01-RV1-POS-EM-01`、`F01-FP1-POS-OLD-01`、`F01-FP1-POS-NEW-01` 均绑定同一个 `FICT-CORPUS-01` 精确四文件快照（不含可选头像）；可选头像若启用，必须使用新的语料变体与新向量 ID（例如后缀 `-AVATAR-01`），不得改写/替换上述固定向量的成员或摘要。
- 任一成员的文本、编码、换行/末尾 LF、输入来源或头像有无发生变化，都必须建立新的语料版本与新固定向量 ID，禁止把不同内容的文件混入同一固定向量或复用旧摘要。
- 私库固定样本由上述语料经正式入口生成，必须只包含 `vault.meta` 与随机 `.enc`（以及后续若同格式支持的受控对象路径）；不得包含明文语料副本或真实数据。

### 6.4 计划向量清单（全部待生成/待填，非冻结）

| 向量 ID | 类别/格式 | 来源与生成入口（未来） | 口令/输入 | 固定摘要字段 | 当前状态/阻断 |
|---|---|---|---|---|---|
| `F01-RV1-POS-01` | RMVAULT1 v1 固定 `.forest` 包 | Linux `vaultcrypt.export_library` 正式默认参数、§6.3 `FICT-CORPUS-01` 四个必需文件精确快照（不含可选头像）、无参数覆盖 | `PV-NFC-BOTH-NFC`；同时用 `PV-NFC-BOTH-NFD` 规范化互验 | `artifact_bytes`/`artifact_sha256`/`header_sha256`/`member_manifest` **待填** | `PENDING_GENERATION`/`PENDING_SOURCE`；不阻断 |
| `F01-RV1-POS-CN-01` | RMVAULT1 v1 固定 `.forest` 包 | 同上，中文 12 码点口令；同一 `FICT-CORPUS-01` 精确快照 | `PV-CH-12` | 同上 **待填** | `PENDING_GENERATION`/`PENDING_SOURCE`；不阻断 |
| `F01-RV1-POS-EM-01` | RMVAULT1 v1 固定 `.forest` 包 | 同上，补充平面口令；同一 `FICT-CORPUS-01` 精确快照 | `PV-EM-12` | 同上 **待填** | `PENDING_GENERATION`/`PENDING_SOURCE`；不阻断 |
| `F01-RV1-A2L-01` | 未来 Android 无改动导出的 RMVAULT1 v1 固定/动态产物 | 从 `RV-C01` 导入的新库由 Android 候选正式默认参数导出；待 Android 实现 | 独立 Android 导出公开虚构口令（待登记） | 固定保存时 `artifact_bytes`/`artifact_sha256`/`header_sha256`/`member_manifest` **待填** | `PENDING_IMPLEMENTATION`；不阻断文档准备；Linux 读回/内容对照可独立记录，正式导出 SUCCESS 判定 `BLOCKED_BY_GAP-015` |
| `F01-RV1-FROMPRIV-01` | 私库导出到 RMVAULT1 v1 的固定包 | Linux `vaultcrypt.export_private` 正式默认参数，来源为 `F01-FP1-POS-OLD-01` | 制作时独立包口令 `PV-RV1-EXPORT-01`；旧/新库口令均不得替代，包口令也不得替代旧/新库口令 | 包/头/成员/时间语义 **待填** | `BLOCKED_BY_GAP-015`（时间语义）；内容互读可记录但不得判正式导出 SUCCESS/冻结 |
| `F01-FP1-POS-OLD-01` | ForestPrivate01 固定旧副本目录 | Linux `PrivateLibrary.create` 正式默认参数、§6.3 `FICT-CORPUS-01` 四个必需文件精确快照（不含可选头像）；未猴补丁 `_derive` | 旧库口令 `PV-PRIV-OLD-01`（`PV-CH-12`） | `meta_sha256`、`object_files[]`、`member_manifest` **待填** | `PENDING_GENERATION`/`PENDING_SOURCE`；不阻断（不涉及交换时间语义） |
| `F01-FP1-POS-NEW-01` | ForestPrivate01 改密后固定新副本目录 | 从旧副本经 Linux `change_password` 用 `PV-PRIV-NEW-01` 生成；`.enc` 应保持同字节 | 旧库 `PV-PRIV-OLD-01` → 新库 `PV-PRIV-NEW-01` | 同上 **待填**；另记录与旧副本 `.enc` 摘要相等关系 | `PENDING_GENERATION`；旧备份不撤销；不阻断 |
| `F01-PV-01`…`F01-PV-08` | 口令语义描述符（8 个，无二进制必需；见 §4.3 与 CASES 6 个用例） | 本文件 §4.3 登记，来源为 §4.2 各 `PV-*` 行/Linux `_passphrase_bytes`/K01 规范 | §4.2 八组 | 仅记录原始/NFC 码点、NFC UTF-8 字节；若补规范 UTF-8 SHA-256 则 **待填** | `PENDING_EXECUTION`；不阻断 |
| `F01-OPT-AVATAR-01` | 可选头像独立语料变体（不属于四个必需；非二进制向量本身） | §6.3 可选 `people/avatars/fict-lin.jpg`，仅 F02/隐私规则批准后单独生成，绑定新向量 ID | 不适用 | 独立摘要/尺寸 **待填** | `PENDING_SOURCE`；不得混入现有固定向量 |
| `F01-PRIV-EXPORT-TIME-01` | GAP-015 时间语义描述符/派生记录 | 由 `F01-RV1-FROMPRIV-01` 记录 tar 成员 mtime、gzip 头时间与业务日期 | 同导出样本 | 时间字段/摘要 **待填** | **阻断（GAP-015）** |
| `F01-NEG-*` | 派生负例描述符（错口令、截断、篡改、资源、隐藏成员等） | 从上述固定样本按 `VECTOR-CASES.md` 复制后确定性变异；不生成新密钥/不改随机源 | 见 `VECTOR-CASES.md` | 变异后 `artifact_sha256` **待填**（若保存） | `PENDING_GENERATION`；全部 `NOT_RUN` |
| `F01-PW-INT-*` | 改密中断故障快照描述符 | 未来由授权故障注入执行者在 `change_password` 各写入点生成/记录 | `PV-PRIV-OLD-01`→`PV-PRIV-NEW-01` | 中断点、meta/对象摘要 **待填** | `PENDING_FAULT_INJECTION`；全部 `NOT_RUN` |

> 本表只是**待生成清单**，不表示上述文件已经存在；本轮及本卡均只维护两份 Markdown 文档，未创建任何向量二进制、语料文件、密钥、盐、nonce 或摘要。表中固定样本的观测字段（如盐/nonce/对象 ID/摘要）不是后续生成的可固定/注入/重用输入；协议静态格式字段与固定样本观测字段按 §5 分开。

## 7. 生成所需条件（后续授权执行清单）

1. **授权与角色**：由有权限的 Linux 侧执行者/维护者执行，独立合格审查者监督；本卡作者不生成、不自批。生成前确认未修改 Linux 源码、测试替身、随机源或参数。
2. **固定来源**：记录实际 Git 提交/工作树差异（不得仅抄文档基线），对 `vaultcrypt.py`、`encrypted.py`、`library.py`、`files.py`、`trash.py`（及实际使用的辅助文件）计算 SHA-256 填入 Manifest；记录 Python/OS/架构、`cryptography` 与 OpenSSL 版本、来源/安装摘要及 Argon2id 可用性。未核验环境时停止生成。
3. **真实默认入口**：交换包只经 `src/forest/vaultcrypt.py` 的 `export_library`/`encrypt`/`pack` 正式入口，使用模块未修改的 `KDF_MEMORY_KIB=262144`、`KDF_ITERATIONS=3`、`KDF_LANES=4`，不传 `memory_kib`/`iterations`/`lanes` 覆盖；私库只经 `src/forest/vault/encrypted.py` 的 `PrivateLibrary.create`/`change_password`，确认未被 `tests/test_private.py` 的 `fast` 或 `tests/test_vaultcrypt.py` 的 `fast_kdf` 猴补丁影响。记录实际常量与调用事实。
4. **随机源**：保持原样 `os.urandom` 与 `uuid.uuid4`；不固定种子、不替换、不重用。每次重新生成自然得到不同密文，按要求只核验结构/内容，不要求相同密文字节。
5. **纯虚构输入**：只使用本文件 `FICT-CORPUS-01` 和公开虚构口令；禁止真实资料、真实联系人、真实库或未读取/未授权的测试夹具；生成前在独立临时目录准备输入，输出仅登记虚构样本。
6. **固定保存与字段填写**：生成后保存固定样本副本；按 §5/§6.2 分别填写协议静态格式字段与固定样本自身观测字段（摘要/长度/头字节/盐/nonce/对象清单等）；明确标记 `generated_by`、`generated_at`、工具链与 `digest_filled_by`；保留原始固定样本只读，测试只用副本，固定输入样本始终不改。禁止把固定样本观测到的随机字段注入新生成或跨样本重用。
7. **语料与口令来源**：四个必需语料只取同一版本 `FICT-CORPUS-01` 的冻结精确字节（UTF-8 无 BOM、LF、末尾恰好一个 LF）；可选头像另行登记为独立变体/向量，不改写现有固定向量。历史交换包使用制作时独立包口令（本样本 `PV-RV1-EXPORT-01`），不以新旧库口令替代，也不以包口令替代库口令。
8. **负例与故障注入**：错口令/截断/篡改/资源/隐藏成员等由固定样本复制后确定性变异或在隔离测试环境构造；不修改正式固定样本，不降低正式参数。非默认 KDF 负例仅在后续合格安全负责人批准其隔离测试夹具方案时处理，本卡不生成；改密中断/取消/结果未知由授权故障注入执行者按 `VECTOR-CASES.md` §1.2 与 `FP-C06` 各写入点记录，不手工编造半写状态。
9. **验证与冻结门槛**：执行者完成保存摘要核对和一次不同密文的重新生成逻辑核对后，仍须独立合格审查与真实互读/负例实测（当前全部 `NOT_RUN`）；在此之前所有条目保持 `DRAFT/NOT_FROZEN/PENDING_INDEPENDENT_REVIEW`。GAP-015 未关闭前，私库导出时间语义及 Android 正式导出 `SUCCESS` 判定永远不得标为已冻结/通过；`RV-C02` 的 Linux 读回/内容对照只能独立记录，不得据此判正式导出成功。

## 8. 未证实假设与未决项

- **未运行**：本轮未执行任何测试、构建、加密/解密、随机数检查、Git 核对或设备验证；Linux 测试仅 `TEST_PRESENT`，Android 全部 `NOT_RUN`。
- **环境未证实**：`cryptography`/OpenSSL 版本、Argon2id 支持、原生 ABI、CSPRNG 质量、nonce/盐唯一性、常量时间与内存归零均未核实。
- **私库真实参数**：已读源码 `_derive` 固定 262144/3/4，但 `tests/test_private.py` 的 autouse `fast` 将所有已读私库测试替换为 8192/1/1；未定位私库真实默认参数直接测试，因此私库正式样本必须显式生成并记录证据。
- **Android 实现/错误码未定**：A03 封闭错误码尚未实现；用例中的 `AuthFailed`/`Unsupported`/`Limit`/`Conflict`/`Cancelled`/`IoFailure` 等是规划类别，实际映射待 A03/I/V/Q 任务定义。本工作树未定位 A03 原文；`FC-097/098/101/105/107` 仅按本卡引述采用，未独立核对 A03 文件。不得据此声称 UI/日志行为已验证。
- **未读取项**：`tests/conftest.py` 与 `tests/fixtures/library/*` 的只读尝试被环境策略阻止；其内容/`lib_dir` 构造未核实，不作为本计划依据。
- **GAP 未关闭**：GAP-015（私库导出 tar mtime=0 与时间语义）保持阻断；即使 `RV-C02` 可独立记录 Linux 读回和内容对照，GAP-015 冻结前也不得据此判正式导出 `SUCCESS` 或往返通过。GAP-001（Linux 宽松 KDF 范围 vs Android 默认严格）、GAP-003（RMVAULT1 错误分类差异）、GAP-013（隐藏归档成员未显式拒绝）等仍是差异/待补验证，不得写成已解决。
- **发布/取消/未知结果判据**：取消、I/O 错误、中断、锁定、授权撤回、迟到回调和回执丢失按最终发布事实判定；发布同步先完成则保留完整新库，结果未知先遮盖只读核实；无库初始化不要求旧会话，发现实际目标后须按实际目标重新认证。上述为用例约束，Android 实现尚未验证（`NOT_RUN`）。
- **口令边界决策**：口令最大长度/强度提示策略在 A02 中标为待产品/安全决策；本计划只固定至少 12 原始码点及 NFC→UTF-8 顺序。
- **时间与摘要未填**：所有固定样本摘要、生成时间、源提交、审查人姓名/角色分配、实际测试结果均待填或待指派；不得虚构。
- **冻结与安全结论**：未冻结、无安全结论；独立合格审查与实际互读/负例/故障注入实测完成前，不签发任何通过意见；GAP-015 阻断保持。

## 9. 关联与反例入口

- 用例、可观察预期、发布边界两侧对照断言与“固定输入样本始终不改”约束：见同目录 `VECTOR-CASES.md`（特别是 §1.2 与 `RV-C02`/`RV-C10`/`FP-C05`/`FP-C06`）。
- 关联 A02：SP-001/SP-002/SP-003/SP-005/SP-006/SP-007/SP-008/SP-009/SP-010/SP-011、SP-079、GAP-001/GAP-003/GAP-013/GAP-015、TC-001–TC-008、TC-011、TC-014；关联 A03/I01/I02/I04/I05/K01/K02/K03/V01–V03/Q01/Q02。
- **最终状态：PENDING INDEPENDENT REVIEW。全部实际验证：NOT_RUN。GAP-015：保持阻断。**
