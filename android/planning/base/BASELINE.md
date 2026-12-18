# Forest Android · Phase 0 · A01 基线登记（BASELINE）

- 任务：A01 基线与变更登记（P0）；唯一授权写入路径 `android/planning/base/`
- 交付轮次：R1 首轮 + R2 修正 + R2-1 状态同步（同路径重发；内部复核 R1 `CHANGES REQUIRED` → R2 修正并确认 PASS；R2-1 MINOR 已修正；外部独立复核未进行、待总负责人安排，本文件不构成独立复核或阶段门通过）
- 状态：`PENDING INDEPENDENT REVIEW`；**G0 未通过**；不宣布任何阶段门、安全验收或发布通过
- 对应登记：`CHANGE-REGISTER.md`（六 PR/A02/工作树/B1/A05 增补建议）、`G0-GAPS.md`（G0 缺口表）
- 日期：2026-12-18
- 输入来源：工作区源码快照（当前 main `445a1d2…`，工作树干净）；规划/审阅基线 `0f5b35e…`；Linux B0 `b7a1e53…`；A02 `b4f7eb9…`/合并 `70d81d2…`；六个 PR 见 `CHANGE-REGISTER.md`
- 证据边界：本轮只做仓库读取、差异分析与文档登记；未联网、未安装依赖、未构建、未运行 Linux 测试、未做 Git 写操作、未修改共享 CSV/既有文档/Linux/Windows

## 1. 目的、口径与不宣称事项

本文件锁定 Android Phase 0 的**基线身份**与**Linux 保证登记**：依据来自哪个不可变提交；Linux 现有保证有哪些可定位的路径、符号与证据等级；这些保证对 Android 意味着什么、有哪些反例与未证明项。它不回答“Android 已实现或已通过”，也不把文档合并、PR 可合并或 CI 绿灯当作安全证明。

### 1.1 基线不得混用

| 标识 | 含义 | 本文件用途 |
|---|---|---|
| `B0` | Linux 源码/测试/安全文档读取锚点 `b7a1e53…`（标签 `v1.1.4`） | Linux 保证的源码与测试取证基线；**不包含** Android 规划文档、A02 或六个 PR |
| `P-plan` | 任务卡/refs.json 所称规划基线 `0f5b35e…`（合并 #65） | 六个 PR 的声明基线、审阅锚点；是当前 main 的祖先，不是当前 main |
| `A02` | `android/planning/threat/` 两份文档，PR #64 头 `b4f7eb9…`、合并 `70d81d2…` | 威胁模型、SP/TC/GAP 编号与安全要求来源；单独登记，不并入 B0 或六个 PR |
| `HEAD` | 当前 main `445a1d2…`（合并 #78），工作树干净 | 本次交付的不可变快照基线；六个 PR 与 A02 均已合入 |
| 六个 PR | #66 A03、#67 F02、#68 D01、#72 A05、#77 F01、#78 A04 的 PR 头与合并提交 | 候选文档变更；逐项登记实际合并、文件归属与待复核状态，见 `CHANGE-REGISTER.md` |
| `B1` | L01/L02 实际合并差异单 | **未生成**：本基线未见 L01/L02 合入；不得编造 |

`B0 → 2ba1e10（规划/任务表）→ f348a4e（.gitignore）→ a441124（#62 Windows 规划）→ 70d81d2（#64 A02）→ 0f5b35e（#65 WP01 = P-plan）→ 37465ea（#66）→ 6888e7a（#67）→ 328735e（#68）→ bda0cdd（#72）→ de1e86e（#77）→ 445a1d2（#78 = HEAD）` 是当前 main 的一线历史。B0 不含 `docs/android/`；规划文档与任务表在 `2ba1e10` 加入。因此“B0 计划”“P-plan 规划基线”“HEAD 交付快照”三者不得写成同一提交，见 `CHANGE-REGISTER.md` 第 2 节。

### 1.2 证据等级与状态口径

沿用 A02 的正式口径，不新增或改写其含义：

- `SOURCE`：实际源码中的函数、常量或控制逻辑存在（A01 在 B0=HEAD 的指定文件内按标识符/字面量边界核对）。
- `DOCUMENTATION`：文档或规划声明，不等同于实现证明。
- `TEST_PRESENT`：仓库存在相关测试名；**不代表已运行或通过**。A01 已核对引用测试名存在于 `tests/test_*.py`。
- `UNCONFIRMED`：证据不足、未定位实现、存在未完成调查或 L02 未合并；未知不等于可以忽略。
- `SOURCE` 与 `TEST_PRESENT` 只说明“在 B0=HEAD 的不可变文件里能定位到源码/测试名”，不说明运行通过、Android 对等或发布可用。
- 状态沿用 `REQUIRED`/`UNVERIFIED`/`BLOCKED`/`OUT_OF_SCOPE` 与失败范围 `RELEASE_BLOCKER`/`FEATURE_BLOCKER`/`DEVICE_BLOCKER`/`PENDING_EVIDENCE`；本轮所有 Android 验证均为 `NOT_RUN`。
- 本轮环境未运行 Linux pytest（缺少 pytest/PySide6；A01 任务卡也仅授权仓库读取与差异分析）。因此本文件所有 Linux 保证仍是 `TEST_PRESENT` 级，不写“测试通过”。

### 1.3 不宣称事项

1. 不宣布 G0、G1–G5、安全验收、独立复核或发布通过；团队建议状态见 `G0-GAPS.md` 与 `TEAM-REPORT.md`。
2. 不把六个 PR 已合并、任务卡所列 CI run ID 或文档内部自检当作独立安全证明；CI 工作流 `.github/workflows/ci.yml` 只运行 Linux 仓库测试，不含 Android 构建/真机/安全审计。
3. 不把 Linux 行为直接当作 Android 目标：Linux 明文标准库、明文回滚日志、桌面沙箱、best-effort 防转储等已知差距不得移植为 Android 可接受状态。
4. 不修改 Linux/Windows 源码、既有文档、共享 CSV、根配置或其他工位产物；不复制其他团队未完成内容。
5. 不承诺运行时内存即时彻底擦除、介质级安全删除、抗整库旧快照回滚或已失陷系统防护。

## 2. 基线身份与不可变引用

### 2.1 关键提交

| 标识 | 提交 SHA-256（Git 对象格式为 sha256） | 树 / 标签 / 时间 | 角色与说明 |
|---|---|---|---|
| `B0` | `b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437` | 树 `67e95760abfe5f61f2a72d1e3d5e0c7f019542d7cba84c99302654c406dd6a56`；附注标签 `v1.1.4`；2026-12-16T02:50:22-05:00；合并 #61 | Linux 源码/测试/安全文档读取锚点；B0 不含 `docs/android/` 与 `android/` |
| `P-plan` | `0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd` | 合并 #65（首父 `70d81d2…`，次父 `6ab0217…`）；2026-12-17T01:19:10-05:00 | 任务卡/refs.json 声明规划基线；六个 PR 的声明 base；是 HEAD 的祖先 |
| `HEAD` | `445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1` | 树 `57127b7ba0c522e78ada9c58cd3f153a0d53e680ffafbfa76d736edcda9d5a87`；合并 #78；2026-12-18T00:23:50-05:00 | 当前 main 与本次交付快照；工作树干净；`git describe --tags` 为 `v1.1.4-29-g445a1d2` |
| `A02` | 头 `b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8`；合并 `70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0` | 合并 #64（首父 `a441124…`，次父 `b4f7eb9…`）；2026-12-17T00:22:36-05:00 | 威胁模型与安全对等基线；单独登记，见 `CHANGE-REGISTER.md` 第 4 节 |
| `#66 A03` | 头 `855b7c07…`；合并 `37465ead…` | 2026-12-17T23:42:48-05:00 | 接口契约与可判定场景；见 `CHANGE-REGISTER.md` |
| `#67 F02` | 头 `f371dba3…`；合并 `6888e7ac…` | 2026-12-17T23:43:08-05:00 | 领域虚构样本与预期；见 `CHANGE-REGISTER.md` |
| `#68 D01` | 头 `3d7e1a3c…`；合并 `328735e0…` | 2026-12-17T23:43:17-05:00 | 视觉基础与四页面设计研究；见 `CHANGE-REGISTER.md` |
| `#72 A05` | 头 `8efbc1c1…`；合并 `bda0cdd7…` | 2026-12-18T00:23:26-05:00 | 设备准入、隔离架构与验收矩阵；见 `CHANGE-REGISTER.md` |
| `#77 F01` | 头 `53dcaf5d…`；合并 `de1e86e3…` | 2026-12-18T00:23:37-05:00 | 密码学互操作向量计划与用例；见 `CHANGE-REGISTER.md` |
| `#78 A04` | 头 `fa9bad8e…`；合并 `445a1d26…`（= HEAD） | 2026-12-18T00:23:50-05:00 | 构建准备与验收；见 `CHANGE-REGISTER.md` |

### 2.2 B0 与当前 main 的差异范围（只读复核）

- `B0..HEAD` 共 29 个提交，first-parent 11 个；`git diff --name-status B0 HEAD` 共 23 项：新增 22 个文件（`android/**` **15** = 六 PR 13 + A02 2；`docs/android/` 2；`docs/windows/` 5；15+2+5=22）、修改 `.gitignore` 1 项（`f348a4e` 追加 `opencode.json*`，不属六个 PR、A02 或 A01）。无删除、无重命名。
- `git diff --stat B0 HEAD -- src tests bin packaging flatpak .github docs/SECURITY-MODEL.md docs/DEVELOPMENT.md docs/USER-GUIDE.md AGENTS.md` 为空：**Linux 源码、测试、CI 与安全/开发/用户文档自 B0 起未变化**。因此本文件以 B0 为 Linux 保证锚点；B0 抓取的源码/测试内容与 HEAD 相同（路径存在性与符号核对在 HEAD 工作副本完成，可由 B0 树复现）。
- `B0..HEAD` 无 L01/L02 合并提交，`src/`、`tests/` 无变化：L01/L02 的实际合入差异不存在，B1 未生成（见 `CHANGE-REGISTER.md` 第 6 节）。

### 2.3 规划基线声明与实际分支点的差异（发现项）

- refs.json 为六个 PR 声明 `base=0f5b35e…`。实际 Git 拓扑为：`#66/#67/#68` 以 `70d81d2…`（#64 合并后、#65 之前）为分支点，`#72/#77/#78` 直接以 `0f5b35e…` 为父；`A02` 以 `a441124…` 为父。旧版声明不影响“PR 已合入 HEAD 且文件字节未变”的结论，但复现 `0f5b35e..PR头` 时会把 #66/#67/#68 在 #65 之前的全部改动算入；本登记改用实际父提交与合并提交核对，见 `CHANGE-REGISTER.md` 第 3 节。
- 这属于“声明输入与实际拓扑不一致”的复核触发项，不构成安全证明或验收通过。

## 3. 基线内容、工作树状态与所有权

- `HEAD` 树共 192 个文件。`work` 隔离工作副本按 HEAD 导出，192/192 文件与 HEAD 的 git blob SHA-256 逐文件一致；工作副本不含 `.git`。
- 原始只读仓库 `HEAD` 为 `445a1d2…`、分支 `main`、工作树干净；本轮所有 Git 查询均为单次进程级只读命令（`GIT_OPTIONAL_LOCKS=0` 与 `git -c safe.directory=…`），未写任何 Git 配置、未提交/切分支/fetch/pull/push。
- A01 只新增 `android/planning/base/` 下三份文件：`BASELINE.md`、`CHANGE-REGISTER.md`、`G0-GAPS.md`；未修改既有文件，未改共享 CSV、计划文档、Linux/Windows、CI 或根配置。
- 目录所有权（相对仓库根）：A02 `android/planning/threat/`；A03 `android/contracts/`；F02 `android/fixtures/domain/`；D01 `android/design/foundation/`；A05 `android/planning/device/`；F01 `android/fixtures/crypto/`；A04 `android/build-logic/`；A01 `android/planning/base/`。六个 PR 的首父差异各自只新增其目录内文件；A02 文件在合并后未改动。候选文件共 **15**（A02 2 + 六 PR 13）的 SHA-256 与 blob 归属见 `CHANGE-REGISTER.md` 第 3、4、8 节。

## 4. Linux 保证登记（59 项，Linux 锚定）

本登记以 A02 `SECURITY-PARITY.md` 的 65 个 SP 条目为安全要求来源，但**按基线要求独立重登记**：每项列出来源路径与关键符号（在 B0=HEAD 的 Linux 树可定位）、证据等级、Android 责任任务与验证门、反例（TC/关键负例）及未证明项/缺口。SP 编号与 A02 一致；A02 的完整安全属性、测试名与关闭条件以 A02 原文为准。A02 的 6 条 Android 正式决策衍生要求（SP-078–083）单列于 §5，不冒充 Linux 保证。

证据列代码：`S`=SOURCE、`D`=DOCUMENTATION、`T`=TEST_PRESENT（未运行）、`U`=UNCONFIRMED。所有行均为 `NOT_RUN` 的运行验证状态；`REQUIRED` 等安全状态沿用 A02。A01 对 59 行登记与 A02 原文的路径集合、逐文件符号边界核对结果见 §7.1 与第 7.2 节；**59 行路径集合与 A02 路径集合逐项相等，全部登记符号在指定文件内按标识符/字面量边界定位**。

### 4.1 密码学与交换协议（SP-001–SP-011）

| SP | Linux 保证摘要（现状，非 Android 已实现） | 路径::关键符号（B0=HEAD） | 证据 | Android 责任 / 门 / TC | 反例（关键负例；TC） | 未证明项 / 缺口 |
|---|---|---|---|---|---|---|
| SP-001 | 口令按原始 Unicode 码点数检查 ≥12，再 NFC→UTF-8；Argon2id 256 MiB、3 轮、4 路、32 字节；不 trim/截断 | `src/forest/vaultcrypt.py::MIN_PASSPHRASE, _passphrase_bytes, KDF_MEMORY_KIB, KDF_ITERATIONS, KDF_LANES, KEY_LEN`；`src/forest/vault/encrypted.py::_derive` | S D T U | 主 K01；G1/G4；TC-001、TC-033 | 11 码点/UTF-16 计数/trim/降参/测试 KDF 入正式包（TC-001） | 无最大长度或强度强制；`fast_kdf`/`fast` 降低参数，私库真实默认 KDF 无直接测试；Android 库/ABI/RNG/KAT 未定（`UNCONFIRMED`） |
| SP-002 | RMVAULT1 v1 魔数/头长/UTF-8 JSON；随机盐/nonce；原始前缀与头作 AAD；错口令、篡改、截断失败关闭 | `src/forest/vaultcrypt.py::MAGIC, VERSION, MAX_HEADER, encrypt, decrypt, _parse_header` | S D T | 主 I01；G1/G3/G4；TC-002、TC-033 | 单字节篡改/头或尾截断/伪长度/错口令仍产生输出（TC-002） | Linux 接受宽 KDF 范围（见 SP-005/GAP-001）；无跨实现向量；错误分类见 SP-011 |
| SP-003 | 认证完成后才解析 gzip/PAX tar；成员只允许 `_template.md` 与 `people/` 普通文件目录；拒绝绝对路径/`..`/链接/重复；限额 | `src/forest/vaultcrypt.py::_allowed, _check_members, collect, MAX_FILE, MAX_UNPACKED, MAX_MEMBERS` | S D T U | 主 I02；G1/G3/G4；TC-007、TC-033 | 未认证流进解析器/穿越/链接/重复/炸弹/隐藏成员（TC-007） | 桌面限额需按手机重定；Linux 导入产出明文目录；隐藏成员未显式拒绝（GAP-013）；Android 归档峰值未测 |
| SP-004 | 导入导出原子写/私有权限/独立口令/读回结构校验；不覆盖已有目标 | `src/forest/vaultcrypt.py::_write_new, _finish_export, export_library, export_private, import_library, _check_members`；`src/forest/vault/encrypted.py::active_files, export_plain` | S D T U | 主 I05、I04；G1/G4；TC-007、TC-008、TC-009、TC-033 | 覆盖目标/短写/verify 跳过/源在导出中变化（TC-008、TC-009） | Linux 读回仅结构校验、`verify=False` 可跳过、verify 失败可能残留目标（GAP-002）；时间语义未冻结（GAP-015）；D-002 完整成功判定未实现 |
| SP-005 | Linux 接受 KDF 参数范围 8192–524288 KiB、1–6 轮、1–8 路且 `encrypt` 可覆盖；Android 首版严格限定默认参数 | `src/forest/vaultcrypt.py::_check_int, MAX_KDF_MEMORY_KIB, MAX_KDF_ITERATIONS, MAX_KDF_LANES, encrypt, decrypt` | S D T U | 主 I01；G1/G4；TC-001 | 低参数/单字段偏低/更高参数/未知 KDF 被接受或触发 KDF 分配（TC-001） | D-001 要求 Android 拒绝全部非默认组合；Linux 不改格式；GAP-001/XC-01 待关闭 |
| SP-006 | 创建时随机 32 字节主密钥，随机 16 字节盐经 Argon2id 派生密钥后 AES-256-GCM 包裹；头固定并校验 | `src/forest/vault/encrypted.py::MAGIC, HEADER, create, _wrap, _unwrap, _derive` | S D T U | 主 K02；G1/G4；TC-004 | 盐/标签/头篡改仍可解包或生成弱密钥（TC-004） | `fast` 替身降低私库 KDF 参数，未见私库真实默认 KDF 与盐/标签逐字节篡改直接测试；密钥内存不清零 |
| SP-007 | 每个对象/索引独立随机 12B nonce；AAD 为 `MAGIC+context`（key、`index`+原头、对象 ID）；禁止跨对象替换；索引上限 32 MiB | `src/forest/vault/encrypted.py::_seal, _open, _wrap, _commit, _put, _load_index, INDEX_LIMIT` | S D T U | 主 K03；G1/G3/G4；TC-004、TC-033 | 对象 ID 互换/旧头重放/索引或对象跨用途替换（TC-004、TC-005） | AAD 字节布局跨实现未验证；对象 ID 互换/旧头直接测试未定位；索引失败路径映射与库/ABI 未核 |
| SP-008 | 密钥解包、索引加载、对象读取在认证失败/错口令/篡改/截断时失败关闭；锁定或过期快照拒绝导出 | `src/forest/vault/encrypted.py::_unwrap, _load_index, _open, _commit, lock, active_files`；`src/forest/vaultcrypt.py::decrypt` | S D T U | 主 V01；G1/G3/G4；TC-005 | 错口令/密文截断/索引损坏后返回部分明文或半开库（TC-005） | 错误类型未完全统一；对象 ID 互换/旧头/盐标签篡改直接测试未定位；`resume` 快照语义与 UI 泄露未验 |
| SP-009 | 改密先校验当前口令，仅用同一主密钥重新包裹并重认证索引，`.enc` 不变；旧备份/旧导出仍可能解密；锁定清密钥与映射引用 | `src/forest/vault/encrypted.py::change_password, lock, resume`；`docs/USER-GUIDE.md`；`docs/SECURITY-MODEL.md` | S D T U | 主 V03；G4；TC-006、TC-033 | 改密中断/旧口令仍可解/把改密当撤销旧备份（TC-006、TC-033） | 未见改密负例、旧备份可解与中断测试；不轮换主密钥；锁定仅丢引用；`resume` 用内存快照（GAP-011） |
| SP-010 | 原语来自 `cryptography`（Argon2id/AESGCM），无自写算法；测试替身降低 KDF，需真实参数与跨实现向量支撑对等证据 | `src/forest/vaultcrypt.py`；`src/forest/vault/encrypted.py`；`tests/test_vaultcrypt.py::test_real_default_parameters`；`tests/test_private.py::fast` | S D T U | 主 K01/K02/K03；G1/G5；TC-001、TC-034 | 自研算法/未审库/测试 KDF 或测试密钥入正式构建/未核 ABI 与 RNG（TC-034） | 未核验 cryptography/OpenSSL 版本、来源、原生 ABI、RNG、常量时间、nonce 无重复与跨实现向量；`UNVERIFIED`；GAP-001/GAP-015 |
| SP-011 | 错误分类不泄露正文/密钥；源码区分 `NotAnExport`、`UnsupportedExport`、`WrongPassphraseOrDamaged`，CLI 按类显示文案/退出码 | `src/forest/vaultcrypt.py::_parse_header, decrypt, PassphraseTooShort, NotAnExport, UnsupportedExport, WrongPassphraseOrDamaged` | S D T U | 主 A03；G3/G4；TC-003、TC-034 | 以错误文案/退出码形成口令或内容 oracle/向 UI 传播原始异常（TC-003） | Linux 错误分类不统一；GUI 呈现未核实；Android 封闭错误码与 oracle 反例待冻结（GAP-003/XC-04）；`UNVERIFIED` |

### 4.2 数据存储、事务与恢复（SP-021–SP-035）

| SP | Linux 保证摘要（现状，非 Android 已实现） | 路径::关键符号（B0=HEAD） | 证据 | Android 责任 / 门 / TC | 反例（关键负例；TC） | 未证明项 / 缺口 |
|---|---|---|---|---|---|---|
| SP-021 | 读取拒绝绝对/空/`..` 路径，逐段打开不跟随软链，仅普通文件且限长；人物路径限定 `people/` 顶层 | `src/forest/vault/files.py::read_file`；`src/forest/vault/library.py::read_note, is_library, person_paths`；`src/forest/vault/naming.py::is_valid_stem`；`src/forest/vault/avatar.py::file_name` | S D T | 主 V01、I02；G1/G3；TC-010 | 绝对路径/穿越/软链/特殊文件/隐藏项/超长读取（TC-010） | `read_file` 穿越/NUL 单测未定位；`check.run` 首行读取例外（SP-033）；Android 文件系统原语待验；文件名/隐藏定义跨端未冻结 |
| SP-022 | 同目录临时文件 + 0600 + fsync；原子 replace / 不覆盖创建；目录 fsync；失败不把半写暴露为已提交 | `src/forest/vault/library.py::_write_temp, atomic_replace, atomic_create, _fsync_dir, NEW_FILE_MODE`；`src/forest/vault/avatar.py`；`src/forest/vault/files.py` | S D T | 主 V02；G1/G4；TC-011 | 各写入点中断/掉电/覆盖/权限/目录同步失败导致半写或旧版损坏（TC-011） | `atomic_replace` 保留原权限；目录 fsync 失败可能已替换；`_write_new` 存在检查竞态；GAP-010 |
| SP-023 | 保存前重读或核对认证元数据快照，外部修改/删除返回冲突并拒绝覆盖；无改动不写；只读拒绝保存 | `src/forest/vault/library.py::save, changed_on_disk, read_only_reason`；`src/forest/vault/encrypted.py::_commit` | S D T | 主 V02、M04；G1/G4；TC-008、TC-011 | 外部修改/删除/过期快照/双写被静默覆盖或合并（TC-011） | 标准库无跨进程锁、检查与替换间 TOCTOU；外部编辑器不参与锁；Android 会话/版本竞争未验 |
| SP-024 | 批量保存预检、排他锁、明文回滚日志、失败回滚；恢复校验摘要，内容与新旧均不符则拒绝 | `src/forest/vault/batch.py::JOURNAL, LIMIT, save, recover`；`src/forest/vault/library.py::atomic_create` | S D T U | 主 V02、V03；G4；TC-012 | 部分写入/外部编辑/崩溃后误覆盖/恢复策略错误（TC-012） | 回滚日志含完整明文旧文件；`recover` 无内部门槛（GUI 主路径有确认，非 GUI 依赖调用方；GAP-008）；Android 不移植明文机制 |
| SP-025 | 标准库为明文 Markdown，回滚日志含旧明文；不提供静态机密性；仅作数据语义参考 | `src/forest/vault/batch.py`、`src/forest/vault/library.py`、`src/forest/vault/trash.py` | S D T | 主 S01、V01；G1/G5；TC-012；`OUT_OF_SCOPE` | 明文库/明文数据库/明文回滚/明文临时项进入 Android 构建或备份（TC-012） | Android 首版禁止明文库与明文中间件；禁止入口与唯一标记扫描未执行；若进入构建升级为 `RELEASE_BLOCKER` |
| SP-026 | 崩溃可留 `.forest-*.tmp`/明文导入暂存；`export_plain` 为显式明文导出且非整目录原子；导入暂存 0700/0600、写完改名 | `src/forest/vault/library.py::_write_temp`；`src/forest/vault/batch.py`；`src/forest/vault/encrypted.py::export_plain`；`src/forest/vaultcrypt.py::_write_new, import_library` | S D T U | 主 I03、I04、I05；G1/G3/G4；TC-007、TC-009、TC-012 | 崩溃残留明文/短写/权限撤销/认证失败仍落盘（TC-007、TC-009） | 无统一启动清理；`scan` 仅查 `people/` 下临时项；Android 无明文暂存与失败残留报告未实现 |
| SP-027 | 认证索引只接受受控路径/结构、32 位对象 ID、合法保留期；索引上限 32 MiB；锁定清密钥与映射 | `src/forest/vault/encrypted.py::META, INDEX_LIMIT, _load_index, _validate, lock` | S D T | 主 K03、V01；G1/G3；TC-010 | 异常路径/oid/days/畸形结构/超限索引被接受（TC-010） | 索引大小/时间/对象数可见；锁定仅丢引用；`resume` 快照与旧会话失效语义待核；GAP-007 |
| SP-028 | 新密文对象先落盘，再原子提交认证索引；提交前核对快照；失败不产生索引指向半写对象；改密不改 `.enc` | `src/forest/vault/encrypted.py::_commit, _put, _update, active_files, change_password` | S D T | 主 K03、V02；G1/G4；TC-006、TC-011 | 提交中断/并发/删除异常导致索引指向半写对象或丢失旧版（TC-011） | 无自动 GC/修复、删除不保证介质擦除、`_update` 删除不 fsync；完整旧目录可回滚；改密不撤销旧备份；GAP-011 |
| SP-029 | 对象读取限长并认证对象 ID 上下文；篡改/缺对象/错口令/锁定/过期失败关闭；恢复不覆盖同名 | `src/forest/vault/encrypted.py::_seal, _open, _read, _validate, trash, lock, active_files` | S D T | 主 K02、K03、V01、V03；G1/G3/G4；TC-005、TC-013 | 密文/索引/META 篡改或截断后返回部分内容/半开库/覆盖恢复（TC-005、TC-013） | 对象 ID 互换/旧头/盐标签篡改直接测试未定位；加密回收无磁盘 `.forest-trash/`（GAP-007）；错误无敏感细节待 UI 验证 |
| SP-030 | 加密回收站为认证索引中的路径映射（保持同一密文对象）；恢复不覆盖；永久删除删对象与无主头像；保留期受控 | `src/forest/vault/encrypted.py::trash, remove_entry, _validate`；`src/forest/vault/trash.py::DAYS` | S D T U | 主 V03、U06；G3/G4；TC-013 | 恢复覆盖同名/删除后仍可读/保留期错误/向用户暗示明文回收目录（TC-013） | 删除字节在介质上仍可留；保留期清理调用点未全部读取（`UNCONFIRMED`）；`USER-GUIDE` 的物理目录表述与源码不一致（GAP-007） |
| SP-031 | 明文库回收不覆盖改名、摘要校验、保留策略；依赖 `renameat2(RENAME_NOREPLACE)`，不支持即失败不降级 | `src/forest/vault/trash.py::PlainTrash, Entry, _move, expire, DAYS` | S D T | 主 V03、U06；G4；TC-013 | 覆盖恢复/摘要不符仍删/不支持原语时复制回退（TC-013） | 机制不直接移植 Android；token 暴露删除时间/摘要/原文件名；依赖 Linux 原语；GAP-010 |
| SP-032 | Markdown 读写保留 BOM/换行/末尾换行/注释/未知字段/原值；编辑只改目标行；坏 UTF-8 隔离；未闭合标记 | `src/forest/vault/frontmatter.py::Document, _verify, DecodeError`；`src/forest/vault/check.py::run`；`src/forest/vault/library.py::scan` | S D T U | 主 M01；G3/G4；TC-015、TC-033 | 复杂结构/重复键/未闭合/超长/非法 UTF-8 被静默改写或按错误类别误判（TC-015） | `check.run` 首行未走 `read_file` 且不捕 `FrontmatterError`（GAP-014）；Android 解析限制与 MD-05/06/07 只读或拒绝（A/B 待裁定）未实现 |
| SP-033 | 只读一致性检查覆盖字节/字段往返、日期、重复字段；`Library.scan` 隔离坏文件并标记临时项但不删 | `src/forest/vault/check.py::run`；`src/forest/vault/library.py::scan` | S D T | 主 V01；G3/G4；TC-015 | 缺对象/无效索引/损坏对象/快照失败仍半开；把 `scan` 隔离当 `check.run` 保证（TC-015） | `check.run` 仅覆盖顶层明文、不检查加密库、首行读取无保护（GAP-014）；Android 全库校验（密文/索引/引用/快照）未实现 |
| SP-034 | 导出/导入校验目标与成员，仅允许规定文件/目录；输出私有权限；导入失败不覆盖、不产生可见半成品 | `src/forest/vault/encrypted.py::collect, active_files`；`src/forest/vaultcrypt.py::_write_new, import_library, _allowed, _check_members` | S D T | 主 I01、I02、I03、I04、I05；G1/G3/G4/G5；TC-007、TC-014、TC-033 | 隐藏/链接/绝对/覆盖/重复/特殊项进入库或包；临时文件静默不计数（TC-014） | `.forest-*` 静默跳过不计数（GAP-009）；隐藏归档成员未显式拒绝（GAP-013）；Android 读回/提供方/排除报告未验 |
| SP-035 | 安全依赖 `flock`、硬链接、`renameat2(RENAME_NOREPLACE)`、目录 fsync、`O_NOFOLLOW`；不支持即失败或排除 | `src/forest/vault/library.py::atomic_create, _fsync_dir`；`src/forest/vault/trash.py::_move`；`src/forest/vault/encrypted.py::_commit`；`src/forest/vaultcrypt.py::_write_new, import_library` | S D T U | 主 V02、S01、I03；G1/G4/G5；TC-009、TC-011；`DEVICE_BLOCKER` | 平台不支持原语仍以普通复制+改名冒充原子；掉电/强杀后损坏（TC-011） | 网络盘/FUSE 等差异与真实不支持文件系统未测；Android 文件系统/提供方原语矩阵未验；GAP-010 |

### 4.3 应用进程、会话与隐私（SP-041–SP-056）

| SP | Linux 保证摘要（现状，非 Android 已实现） | 路径::关键符号（B0=HEAD） | 证据 | Android 责任 / 门 / TC | 反例（关键负例；TC） | 未证明项 / 缺口 |
|---|---|---|---|---|---|---|
| SP-041 | 启动读取资料前关闭核心转储并设 `PR_SET_DUMPABLE=0`；失败提示但不阻止；检查 Yama ptrace 限制 | `src/forest/harden.py::disable_core_dumps, ptrace_restricted, PR_SET_DUMPABLE`；`src/forest/__main__.py` | S D T U | 主 S04；G1/G5；TC-016 | 核心转储/ptrace/崩溃报告含笔记、人名、口令或唯一标记（TC-016） | 失败仅警告；`exec` 后复位；Yama 仅主机检查；未验证真实 core 生成/ptrace 阻断；Android 厂商转储/调试未验 |
| SP-042 | 未捕获/线程异常与 Qt 诊断输出固定占位或不输出，避免回溯泄露输入/路径/正文 | `src/forest/harden.py::private_diagnostics` | S D T | 主 S04；G1/G5；TC-016 | 异常回溯、原生库输出或错误对话框展示原文/路径/正文（TC-016） | 仅覆盖已挂钩入口；原生扩展/C 库/崩溃处理器/其他日志是否绕过未验证；Android 异常/崩溃脱敏未验 |
| SP-043 | 日志仅固定事件名与受限短值，0600/0700、256 KiB 轮转；不记录正文/人名/路径/异常原文 | `src/forest/safelog.py::EVENTS, event, _SAFE_VALUE, MAX_BYTES` | S D T U | 主 S04；G1/G5；TC-016 | 日志含人名/路径/计数关联/请求体/异常原文；权限/符号链接跟随（TC-016） | `os.open` 未用不跟随标志、字段名无白名单、父目录权限受 umask 影响；`notes=N` 口径冲突；系统/厂商日志未验 |
| SP-044 | 设置仅白名单键与类型/范围，坏内容回退；0600/0700 原子写；不保存口令/正文 | `src/forest/settings.py::Settings, load, save`；`src/forest/paths.py` | S D T | 主 S03、S01；G1/G5；TC-016、TC-020 | 口令/人名/正文进入设置或备份；类型/范围越界被接受（TC-016、TC-020） | 实际保存库路径、最近库、模型名、`server_path` 等（GAP-005）；权限受 umask/已存在目录影响；Android 设置/备份未验 |
| SP-045 | 加密库 10 分钟闲置计时；屏保 `ActiveChanged` 尝试锁定；键鼠/触摸/滚轮/移动重置计时 | `src/forest/gui/storage.py::IdleLock.arm, timer, eventFilter` | S D T U | 主 S02；G1/G2；TC-017 | 超时未锁/屏保不锁/休眠恢复未锁/旧内容重现（TC-017） | 屏保信号真实触发、失焦/最小化是否锁、休眠/暂停计时未确认；非加密库不启用闲置锁；Android 生命周期/时钟未验 |
| SP-046 | 菜单与 Ctrl+L 主动锁；先重置速记/锁库/隐藏/重置助手/停模型；重新认证后才恢复 | `src/forest/gui/storage.py::IdleLock.lock`；`src/forest/gui/main_window.py`；`src/forest/vault/encrypted.py::lock, resume` | S D T U | 主 S02；G1/G2/G5；TC-017 | 锁后旧画面/旧提交/未重认证即恢复；首帧残留（TC-017） | 源码顺序先锁库后隐藏，残影未证明；清引用不等于内存/未保存文本/缓存清零；`resume` 用快照；锁对话框用普通输入框；GAP-011 |
| SP-047 | 切库/关闭/退出先确认未保存，锁加密库、清速记、停模型；切库重置助手/预览 | `src/forest/gui/main_window.py::activate_library, closeEvent`；`src/forest/gui/storage.py` | S D T U | 主 S02；G2/G4；TC-018 | 旧库结果串库；切库/关闭后模型未停或助手历史残留（TC-018） | 仅离开旧加密库才停模型；标准库→加密库未停 `llama-server`；`closeEvent` 未清助手历史/答案；旧 QPixmap 可能被持有；GAP-011 |
| SP-048 | 建库/改密/解锁使用密码输入、敏感 IME 提示与禁右键，关闭清空；导出/导入口令局部丢弃；锁清密钥引用 | `src/forest/gui/vault_dialogs.py::_password_field, _PassphraseDialog`；`src/forest/gui/main_window.py`；`src/forest/vault/encrypted.py::lock`；`src/forest/gui/storage.py::password` | S D T U | 主 S03；G1/G5；TC-021 | 口令被自动填充/预测/剪贴板/无障碍/截屏读取或写入持久状态（TC-021） | 锁定对话框 `storage.password()` 用普通 `QInputDialog`；Python/Qt 不清零；Android IME/剪贴板/自动填充/无障碍/重建未验；GAP-011 |
| SP-049 | 语言切换重启先走退出流程；`exec` 同进程替换、关闭 fd>2、无 shell、重置部分信号；失败保留原进程 | `src/forest/relaunch.py::command, restart, _close_on_exec`；`src/forest/gui/main_window.py`；`src/forest/__main__.py` | S D T | 主 S02；G2/G3；TC-019 | 旧密钥/笔记/环境经重启带入新进程；绕过关闭流程或 shell 注入（TC-019） | `exec` 非内存清零；保留环境与 stdio；信号/继承状态重置不完整；`set_inheritable` 失败被吞；部分测试 skipif；Android 无 exec，需重建后重新认证 |
| SP-050 | 首版合法已有头像/附件及未改动字节无损保留；未独立验收安全解码只显示首字；禁明文缩略图缓存与模型输入 | `src/forest/gui/avatars.py::sniff, decode, read_source, SOURCE_MAX_BYTES, SOURCE_MAX_PIXELS, SOURCE_MAX_SIDE`；`src/forest/vault/avatar.py::MAX_AVATAR_BYTES, check_data`；`src/forest/vault/library.py::set_avatar, read_avatar`；`src/forest/vault/files.py` | S D T U | 主 I04、V01；G1/G3/G4/G5；TC-022、TC-033 | 导入/导出/显示自动重绘、重编码、删元数据、丢字节、未批准解码或明文缓存（TC-022） | Android 首版无损保留/首字回退无实现；Linux `read_source` 允许用户选中源软链（GAP-006）；Qt 解码器/元数据剥离未验证 |
| SP-051 | 用户新选头像裁剪/重绘去元数据/256×256 JPEG 属 P5 X06；不得提前进首版或自动处理既有文件 | `src/forest/gui/avatars.py::load_source, render, encode, WORK_SIDE, QUALITY` | S D T | 主 X06（P5）；P5/T5；TC-022；`FEATURE_BLOCKER` | X06 代码/入口提前进入首版，或首版自动改写已有头像/附件（升级 `RELEASE_BLOCKER`） | P5 未实现未验收；Linux 依赖 Qt 编码器；首版不得自动重绘；Android 具体实现未定 |
| SP-052 | 预览/回答不嵌入浏览器、不渲染 HTML；仅受限 Markdown；本地相对图片限大小/像素，失败占位；不加载远程资源 | `src/forest/gui/preview.py::SafeBrowser, show_markdown, loadResource`；`src/forest/gui/answer_view.py::MarkdownNoHTML` | S D T | 主 U03、M01；G2/G5；TC-023 | HTML/远程图片/越界本地资源/脚本在预览中执行（TC-023） | 依赖 Qt 解析器/解码器攻击面；Android 原生 Markdown/限制/资源边界未实现；`UNCONFIRMED` |
| SP-053 | 链接不自动打开；确认前显示主机与 URL；仅允许带主机且无用户信息的 `http`/`https` 或合规 `mailto` | `src/forest/gui/preview.py::_on_anchor`；`src/forest/gui/answer_view.py`；`src/forest/gui/dialogs.py::confirm_link` | S D T | 主 U03、M01；G2/G5；TC-023 | 自动外链/非白名单协议/host 伪造/误点；首版出现外链入口（TC-023） | 确认后外部程序/网站成为信任方；Android 首版不交付外链；Intent/外链入口审计未做 |
| SP-054 | 复制仅纯文本并带 KDE 密码管理器提示；界面说明剪贴板管理器可能保留；长正文转剪贴板有提示 | `src/forest/gui/answer_view.py::KLIPPER_HINT, createMimeDataFromSelection`；`src/forest/gui/assistant_page.py::_copy_secret`；`src/forest/gui/mailer.py` | S D T U | 主 S03；G1/G5；TC-021、TC-023 | 自动复制/富文本/剪贴板历史/跨应用保留敏感内容（TC-021） | `KLIPPER_HINT` 仅 KDE 约定；其他桌面/剪贴板管理器可忽略；Android 13+ 预览/历史/输入法访问未确认 |
| SP-055 | 准备邮件只交地址/主题/正文，无抄送/密送/附件、不自动发送；地址清洗防参数注入；优先桌面门户，否则 RFC 6068 `mailto` | `src/forest/mail.py::split_draft, clean_address, mailto_url`；`src/forest/gui/mailer.py::compose`；`src/forest/gui/assistant_page.py::prepare_mail` | S D T | 主 S01、I03；G5；TC-023 | 自动发送/携带附件或抄送/地址参数注入/隐式外发（TC-023） | 邮件程序/门户是外部信任方，可保留或上传；回退 `xdg-open` 依赖桌面环境；Android 首版不含邮件/分享/外发 |
| SP-056 | Android 剪贴板、IME、辅助服务、屏幕捕获与最近任务边界尚无 Android 证据；需真机验证 | `src/forest/gui/preview.py`、`src/forest/gui/vault_dialogs.py`、`src/forest/gui/storage.py`、`docs/android/Forest-Android-Plan-v0.1.md` | D U | 主 S03；G1/G2/G5；TC-019、TC-021；`UNVERIFIED`/`DEVICE_BLOCKER` | 锁后 TalkBack 可读旧节点、IME/自动填充泄露、录屏/投屏/最近任务泄露、状态重建恢复旧内容（TC-019、TC-021） | 无 Android 构建/真机证据；IME/辅助服务为披露的信任假设；最低版本/支持机型未冻结；D-005 |

### 4.4 AI、模型与外部边界（SP-061–SP-077，首版排除；P5 另审）

| SP | Linux 保证摘要（现状，非 Android 已实现） | 路径::关键符号（B0=HEAD） | 证据 | Android 责任 / 门 / TC | 反例（关键负例；TC） | 未证明项 / 缺口 |
|---|---|---|---|---|---|---|
| SP-061 | `llama-server` 在 bwrap 沙箱运行：无网络、无主目录/笔记库；沙箱失败或禁用即不启动；无绕过选项 | `src/forest/llm/sandbox.py::bwrap_argv, MODEL_IN, KEY_IN`；`src/forest/llm/server.py`；`src/forest/llm/syscalls.py::_DENY` | S D T | 主 X01、X02；P5；TC-025；`FEATURE_BLOCKER` | 模型监听网络/读库/读主目录/沙箱失败仍启动/存在无沙箱选项（TC-025） | 模型与用户同账户不能防同账户恶意程序；设备/FD 不在 Landlock；Android 首版无入口，P5 隔离未验 |
| SP-062 | 主沙箱后附加 Landlock，仅给运行所需访问；探测成功但规则安装失败不启动；不可用时保留主沙箱 | `src/forest/llm/landlock.py::install, restrict` | S D T | 主 X01、X02；P5；TC-025；`FEATURE_BLOCKER` | 规则安装失败仍启动/规则允许读主目录与笔记库（TC-025） | 不负责网络/元数据；不可用时安全强度回落；Android 等强文件隔离方案未确认 |
| SP-063 | Flatpak 环境不嵌套 bwrap，用 `flatpak-spawn --sandbox`；启动前逐项复核网络/设备/主目录/隐藏配置/模型摘要 | `src/forest/llm/flatpak_sandbox.py::spawn_argv`；`src/forest/llm/subsandbox_guard.py::check_info, check_network, run_checks` | S D T | 主 X01、X02；P5；TC-025；`FEATURE_BLOCKER` | 子沙箱弱化/多给网络或目录仍启动；无沙箱启动（TC-025） | 依赖 Flatpak 与子沙箱实现；Android 无 Flatpak，需另行等强验证 |
| SP-064 | 预设模型固定大小/SHA-256；自定义模型打开拒绝软链并校验前后身份；启动前与沙箱内复核摘要 | `src/forest/llm/models.py::open_model, verify`；`src/forest/llm/presets.py::PRESETS`；`src/forest/llm/server.py::LlamaServer.start`；`src/forest/gui/llm_control.py::ModelController.start` | S D T U | 主 X02；P5；TC-026；`FEATURE_BLOCKER` | 模型篡改/校验后被替换/未校验或自检失败仍加载（TC-026） | 自定义模型首次信任先入为主；Gemma 型号/许可/内存待 L02；Android 模型存储完整性未定 |
| SP-065 | `llama-server` 参数由单一函数生成并白名单校验，固定带 `--no-webui`、`-np 1`、`--no-slots`、`--cache-ram 0` 并以 `--device` 明确后端；禁用 RPC/下载/端口/槽保存；环境清空 | `src/forest/llm/argv.py::ALLOWED, FORBIDDEN, build, --no-webui, -np, --no-slots, --cache-ram, --device`；`src/forest/llm/sandbox.py::bwrap_argv, MODEL_IN, KEY_IN, --clearenv, 0400` | S D T | 主 X02；P5；TC-026；`FEATURE_BLOCKER` | 危险参数/端口/RPC/模型 URL/环境变量注入绕过白名单（TC-026） | 依赖 llama.cpp 对允许参数的安全处理与漏洞修复；Android 推理运行时/参数策略未定 |
| SP-066 | 仅用户点下载时联网；仅 HTTPS 到白名单主机/端口；逐跳限跳转、禁系统代理；独占 0600 写入，大小/哈希校验后替换，失败清理 | `src/forest/llm/download.py::host_allowed, _Redirects, ProxyHandler, O_EXCL, 0o600` | S D T U | 主 X02；P5；TC-027；`FEATURE_BLOCKER` | 非白名单主机/代理/越界跳转/哈希不符/覆盖已有文件/未确认下载（TC-027） | 无源码自动更新；自定义模型首次信任可被先入为主；网络元数据对目标主机可见；Android 首版完全无下载 |
| SP-067 | 模型 IPC 仅 0700 私有目录 Unix socket；每次启动新 API 密钥经只读管道注入不落盘；停止清密钥、杀进程、删 socket；输出仅内存 200 行 | `src/forest/llm/server.py::prepare_socket_dir, LlamaServer.stop, secrets.token_urlsafe`；`src/forest/llm/client.py::UnixHTTPConnection` | S D T | 主 X01、X02；P5；TC-028；`FEATURE_BLOCKER` | 非私有 socket/旧密钥复用/未停旧进程/输出落盘/TCP 暴露（TC-028） | 内存不保证擦除；同 UID 前提；Android Binder/FD/调用方身份/强制停止未确认 |
| SP-068 | 自定义模型首次信任记录 SHA-256 至 0600 文件；删除拒绝软链与异常名称并清除信任记录 | `src/forest/llm/models.py::forget, delete, model-hashes.json`；`src/forest/llm/download.py` | S D T | 主 X02；P5；TC-026；`FEATURE_BLOCKER` | 自定义模型来源不明仍加载/删除不彻底/信任记录被篡改（TC-026） | 首次信任前来源不可验证；信任文件依赖权限与账号隔离；Android 模型管理/撤销未定 |
| SP-069 | 助手 ASK/DRAFT/TOPICS/CHAT 上下文选择不同；ASK 可逐篇关闭；DRAFT/TOPICS 不因问题泄露；CHAT 仅显式选人引用；头像不进提示 | `src/forest/gui/assistant_page.py::refresh_notes, notes_to_send, why_not_send, _NoteRow`；`src/forest/llm/prompts.py::build_messages` | S D T | 主 X03；P5；TC-029；`FEATURE_BLOCKER` | 暗带未选笔记/头像；空上下文误解；CHAT 历史/自由知识越界（TC-029） | CHAT 保留最近两层且可结合模型知识；笔记行无正文预览；DRAFT/TOPICS 无空上下文；GAP-004；首版排除 AI |
| SP-070 | grounded 模式系统提示要求仅据笔记回答；笔记包裹并防逃逸；语言名受限；笔记与输出均不可信 | `src/forest/llm/prompts.py::wrap_notes, defang, clean_language, build_messages`；`src/forest/gui/assistant_page.py` | S D T | 主 X03、X04；P5；TC-029；`FEATURE_BLOCKER` | 笔记内指令逃逸/模型被提示注入/语言名注入（TC-029） | 提示层不能消除模型错误/注入；CHAT 非严格 grounded；Android 模板/注入矩阵未验；首版排除 |
| SP-071 | 模型输出按不可信内容渲染（安全 Markdown，无 HTML/远程资源）；链接先确认且仅 http/https/mailto；邮件只交最小字段、不自动发送、地址清洗 | `src/forest/gui/answer_view.py::SafeBrowser, MarkdownNoHTML`；`src/forest/gui/assistant_page.py`；`src/forest/gui/mailer.py::compose`；`src/forest/gui/dialogs.py::Prompter.confirm_link`；`src/forest/mail.py::clean_address` | S D T | 主 X03；P5；TC-029；`FEATURE_BLOCKER` | HTML/远程资源执行、自动外链、自动发信、地址参数注入（TC-029） | 外部程序/门户可保留内容；模型输出可能错误或幻觉；Android 首版无外链/邮件/分享 |
| SP-072 | 回答不自动写回；复制带纯文本与敏感提示，记入往来需二次确认；日志仅固定事件与短计数 | `src/forest/gui/assistant.py`；`src/forest/gui/assistant_page.py`；`src/forest/gui/main_window.py`；`src/forest/safelog.py` | S D T | 主 X03；P5；TC-029；`FEATURE_BLOCKER` | 自动写库/自动复制/日志记录正文、人名或关联计数（TC-029） | 剪贴板管理器可保留；`notes=N` 与 Android 禁止计数关联口径冲突；Android 首版排除 AI |
| SP-073 | 速记复用已校验模型/沙箱/socket，独立于助手；初筛发送临时编号目录、不传笔记全文；明确匹配或选中后才传正文并排除头像 | `src/forest/llm/capture.py::Session, identity, request, discover, detail`；`src/forest/gui/capture_page.py` | S D T | 主 X04；P5；TC-030；`FEATURE_BLOCKER` | 初筛传全文/头像/全库；临时编号被跨请求关联（TC-030） | 输入原文与全库临时目录初筛即对模型可见；正文发送后模型可见；内存不清零；Android 首版无速记 |
| SP-074 | 速记输出限定操作/字段/日期/不确定标记并做原文校验；默认不勾选冲突/删除；删除需确认；原子批量提交；旧回调拒收 | `src/forest/llm/capture.py`；`src/forest/capture.py::parse, Change, Rejected, OPS`；`src/forest/gui/capture_page.py`；`src/forest/vault/batch.py::save` | S D T | 主 X04；P5；TC-030；`FEATURE_BLOCKER` | 错人/无出处/不可核对变更被提交；旧回调/锁后保存；写明文草稿（TC-030） | 原文校验不保证事实正确；标准库回滚日志含明文（不移植）；Android 速记未实现；首版无入口 |
| SP-075 | 锁定/换库/关闭重置速记与助手、锁库、隐藏窗口、停模型并等待；在途响应通过会话/对象身份撤销 | `src/forest/gui/storage.py::IdleLock.lock`；`src/forest/gui/main_window.py::activate_library, closeEvent`；`src/forest/gui/assistant_page.py`；`src/forest/gui/capture_page.py` | S D T U | 主 S02、S03；G1/G2/G4；TC-018；`RELEASE_BLOCKER`（共享底座） | 锁后旧回答/旧速记显示或提交；切库后模型继续；关闭未取消助手（TC-018） | 顺序残影未证明；标准库→加密库未停模型；关闭未清助手历史；专用在途测试未定位；GAP-011；首版虽无 AI，共享锁/会话底座仍须等强 |
| SP-076 | L02 Gemma/语音未来功能**尚未合入**；现有文本速记不构成语音实现；L02 合并只触发独立差异审查，不自动解锁 X05 | `docs/android/Forest-Android-Plan-v0.1.md`（L02/X05）；无已定位语音源码或测试 | D U | 主 L02 合并独立审查/总指挥；G0 排除/L02 独立审查；TC-031；`BLOCKED`/`FEATURE_BLOCKER` | 以截图、文档描述或 WIP 分支当语音已实现证据；L02 合并即自动放行语音（TC-031） | 具体模型、校验来源、音频流向、临时文件、清理策略、纯内存转写与取消/来电/撤权/崩溃/锁定/切库/超时均未知；B1 未生成；`BLOCKED` |
| SP-077 | `docs/SECURITY-MODEL.md` 声明仅 `download.py` 一个联网模块且测试扫描确认；已在读测试中未定位该扫描断言 | `src/forest/llm/download.py::host_allowed`；`docs/SECURITY-MODEL.md` | D U | 主 A04、S01；G5；TC-024、TC-034；`UNVERIFIED`/`PENDING_EVIDENCE` | 以文档声明替代全仓扫描；忽略 Intent/提供方/外部程序间接外发（TC-024） | 未定位扫描断言、未做全仓网络扫描；“唯一联网模块”不等于无间接外发；GAP-012；Android 最终 APK 权限/组件/依赖/流量审计未做 |

## 5. Android 正式决策衍生要求（SP-078–SP-083，非 Linux 保证）

以下 6 项由 D-001–D-007 与 Android 规划直接产生，Linux 无可直接继承的等价保证；单列登记以免与 Linux 现状混淆。证据类型均含 `DOCUMENTATION` 与 `UNCONFIRMED`；验证状态全部 `NOT_RUN`。

| SP | 要求摘要 | Linux 参考/差距 | Android 责任 / 门 / TC | 反例（关键负例；TC） | 未证明项 / 阻断 |
|---|---|---|---|---|---|
| SP-078 | 首版 APK/依赖/原生库/资源/Manifest/组件不得含 AI、语音、模型运行时或隐藏入口；L02 合并只触发独立审查 | Linux 有模型/沙箱实现，但首版不链接；不是 Android 已排除证据 | 主 A04、S01；协作 R01/Q04/S04；G5（入口 G0 设计）；TC-024；`RELEASE_BLOCKER` | 传递依赖/原生库/隐藏组件/条件编译启用 AI/语音（TC-024） | Android 工程与最终 APK 尚未建立；无产物/SBOM/组件扫描证据 |
| SP-079 | 导出仅在一致源快照、读回完整认证解密、成员/路径/长度/摘要、时间/格式语义、排除项全部满足时才显示成功；失败不成功、保留源库、无明文暂存、残留可报告 | Linux `_finish_export` 仅结构校验、`verify=False` 可跳过、私库 mtime=0；是差距基线而非已满足 D-002 | 主 I05；协作 I03/I04/A03/Q01/Q02；G4；TC-008、TC-009、TC-033；`RELEASE_BLOCKER` | 源变化、摘要不符、verify 失败仍显示成功、明文暂存、外部残留不报告（TC-008、TC-009） | D-002 成功状态机未实现；时间语义 GAP-015 未冻结，I05/G4 阻断；Android 无测试 |
| SP-080 | 备份、设备迁移、跨平台传输不得含私库/缓存/索引/草稿/敏感状态；私库仅在凭据加密区 noBackupFilesDir；恢复/升级首帧锁定并重新认证 | Linux 桌面明文/路径偏好/旧备份可回滚不是 Android 可接受目标 | 主 S01；协作 S02/S03/A04/Q04/R02；G1/G5；TC-020；`RELEASE_BLOCKER` | 备份/换机/卸载重装/系统报告出现库或唯一标记；恢复自动解锁（TC-020） | 最低版本未冻结；noBackup 规则、厂商备份/迁移、BFU/AFU、升级恢复均未真机验证；Android 无实现 |
| SP-081 | 首版仅允许用户主动授权单个密文交换文件；禁持久目录授权/自动同步/外部工作库/明文中间件；选择器前锁、返回重认证并绑定原库版本；云提供方可能留存须披露 | Linux 本地文件导出/检查不是 Android ContentProvider/SAF 等价证明 | 主 I03；协作 S01/S02/I05/A03/U05；G1/G4/G5；TC-009；`RELEASE_BLOCKER` | 持久目录授权/目录树/短写/撤权/目标替换/重复回调/云留存未披露（TC-009） | 提供方授权模型、URI 权限生命周期、离线可验证目标、选择器往返与故障矩阵均未实现未验证 |
| SP-082 | 最低 Android 版本暂不冻结，初步仅评估有安全更新的 ARM64 真机；IME/用户启用辅助服务为披露的信任假设；保留无障碍，验证锁后节点、敏感输入与重建 | Linux 桌面 IME/无障碍/剪贴板行为不能替代 Android 验证 | 主 S03；协作 S01/S02/S04/Q03/Q04；G1/G5；TC-020、TC-021；`RELEASE_BLOCKER` | 锁后 TalkBack 读到旧节点；IME/自动填充泄露；未测设备列入支持；以关闭无障碍规避（TC-021） | 支持机型/版本/厂商矩阵、状态重建、投屏/录屏/最近任务均未验证；信任假设未披露定稿 |
| SP-083 | 构建可重复、工具链/依赖锁校验失败即停、CI 隔离且无发布密钥、最终 APK 权限/组件/依赖/ABI/来源/SBOM 可核；离线签名与发布授权分离；升级同签名单调版本；异常停止分发、禁止降级与旧库覆盖 | Linux 现有源码/测试/CI 不是 Android 供应链证据 | 主 A04、R01；协作 R02/R03/S04/Q04/维护者；G5；TC-032；`RELEASE_BLOCKER` | 未校验依赖/插件、密钥入 CI、debug 构建、不可解释差异、签名/版本不符、降级/旧库覆盖（TC-032） | Android 工程/Gradle/依赖锁/CI 隔离/SBOM/离线签名/候选复验/分发撤回均未开始；D-007 角色未落实 |

## 6. Linux 已知限制与 A02 差异登记（GAP-001–GAP-015）

A02 的 15 条 GAP 是本基线必须继承的“未证明/差异”边界；不因 PR 合并或文档标注而自动关闭。详细关闭条件见 A02 `SECURITY-PARITY.md` 第 8 节；G0 视角汇总见 `G0-GAPS.md`。

| GAP | 主题 | 对 Android 的直接影响 | A02 状态 | 是否阻断 Android |
|---|---|---|---|---|
| GAP-001 | RMVAULT1 KDF 参数范围（Linux 宽 8192–524288/1–6/1–8；Android D-001 仅默认 262144/3/4） | I01/F01 必须拒绝非默认与更高参数；发行包无测试 KDF | 实现差异 + Android 更严格 | 关闭前阻断 I01/F01/G4 负例与发行包审计 |
| GAP-002 | 导出读回仅结构校验、`verify=False` 可跳过、verify 失败可能残留目标 | I05 必须实现 D-002 完整成功判定与残留报告 | 实现差异 + Android 更严格 | 是（I05/G4） |
| GAP-003 | RMVAULT1 错误分类与 CLI/GUI 呈现不一致 | A03 封闭错误码、防 oracle；不照搬内部异常分类 | 文档表述 + 测试证据未定位 | 关闭前阻断 A03/I/UI 错误契约与 oracle 负例 |
| GAP-004 | 助手历史/回答呈现/上下文模式与文档不一致 | 首版排除 AI；P5 前须重新定义 CHAT/历史/预览/空上下文 | 文档表述 + 调查未完成 | 否（首版排除）；P5 设计冻结前阻断 |
| GAP-005 | 设置字段含库路径/模型名/`server_path` 等 | Android 仅最小白名单、无备份、不默认引入模型/路径偏好 | 文档表述 + Android 更严格 | 关闭前阻断设置/备份迁移验收 |
| GAP-006 | 头像源文件允许用户选中软链；库内读取才 `O_NOFOLLOW` | Android 不继承源软链行为；首版既有头像/附件无损保留、未验收解码仅首字 | 文档表述 + 测试证据未定位 | 否（更严格）；静默损坏/转换/明文泄露则阻断 |
| GAP-007 | 加密库回收站为索引虚拟映射，磁盘无 `.forest-trash/` | Android 用认证索引映射，不创建/不暗示明文回收目录 | 文档表述 + 测试证据未定位 | 关闭前阻断 U06/导出排除验收与文档一致性 |
| GAP-008 | `batch.recover(lib)` 无内部门槛；GUI 主路径有确认，非 GUI 依赖调用方 | Android 不移植明文回滚；恢复/清理需显式确认且失败留证 | 文档表述 + 测试证据未定位 | 关闭前阻断 V02 恢复确认/失败恢复验收 |
| GAP-009 | `.forest-*` 临时项静默跳过不计数；隐藏成员未显式拒绝 | Android 按 D-002 准确报告排除类别/跳过数，不静默跳过 | 文档表述 + 测试证据未定位 | 关闭前阻断 I05/U05 排除报告与三端口径协调 |
| GAP-010 | 平台原语（`renameat2`、硬链接、目录 fsync、`flock`）依赖与失败关闭 | Android 逐设备验证等强原子原语，不支持即失败/排除；不得复制+改名冒充 | 文档表述 + 调查未完成 | 关闭前阻断设备/路径矩阵与 V02/V03/G4；设备不满足为 `DEVICE_BLOCKER` |
| GAP-011 | 锁定顺序、速记草稿、缓存快照、关闭清理差异 | Android 先遮盖撤销再清理；未提交输入随锁丢弃；恢复重认证；不照搬缺陷 | 文档表述 + 调查未完成 | 关闭前阻断 S02/S03 锁定/重建/无障碍验收；共享漏洞触发即 `RELEASE_BLOCKER` |
| GAP-012 | “唯一联网模块”扫描断言未定位 | Android 核心 APK 仍强制无 `INTERNET`/无间接外发；不据此声明通过 | 测试证据未定位 + 调查未完成 | 关闭前阻断 Linux 差异关闭与 Android 发布前联网/组件审计；核心联网则 `RELEASE_BLOCKER` |
| GAP-013 | 归档隐藏成员未显式拒绝 | Android 必须显式拒绝隐藏路径分量/成员并补负例 | 实现差异（追加） | 关闭前阻断 I02/导入成员白名单与 G3/G4；隐藏项入包/入库阻断发布 |
| GAP-014 | `check.run` 读取边界与异常捕获缺口 | Android 全库校验覆盖密文/索引/引用/快照/解析异常，不半开、不删数据 | 实现差异 + 测试证据未定位（追加） | 关闭前阻断 V01/M01/G3–G4 校验验收；半开库阻断发布 |
| GAP-015 | 私库导出 tar 成员 `mtime=0` 与标准库/容器头/业务日期时间语义差异 | 三端未冻结；Android 不得自行决定或宣称继承私库 mtime；I05/G4 阻断 | 实现差异 + Android 更严格（追加） | **是**（时间语义冻结与测试前，导出成功判定不得通过） |

A02 `THREAT-MODEL.md` 另有 AS-001–AS-017 共 17 项资产与 TB-001–TB-015 共 15 条信任边界（TB 全部 `UNVERIFIED`、责任人待总指挥指定；AS-017/TB-015 为构建/发布资产与供应链边界，当前无实现证据）；`SECURITY-PARITY.md` 有 34 个 TC 场景。A02 整体仍标 `DRAFT · NOT VERIFIED`，其全部 34 个 TC 的 Android 验证状态均为 `NOT_RUN`，34 个验证场景仅设计。**A02 状态口径说明**：A03 两文档援引补充通知/监制通知称 A02 已通过 Android 内部文档验收并合并（`CONTRACTS.md:6`、`CONTRACT-CASES.md:4`）；D01 两文仅称“按任务输入合并”并注明 A02 正文仍标 `DRAFT · NOT VERIFIED`；A05 三文档仅称“已合并 A02 两份文档”。三种表述并存，A01 不据此宣布 A02 通过，见 `G0-GAPS.md` G0-05。

**跨文档引用发现**：D01 两文共 10 处引用“A03 第 1083、1263 行”（`DESIGN-FOUNDATION.md` 4 处、`SCREEN-STUDIES.md` 6 处）；合并后 `CONTRACTS.md` 的 1083/1263 行为空，`DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 实际位于 1089–1090 与 1282 行（另 1102 行为叙述）。合并后引用应改用章节/符号锚点，见 `G0-GAPS.md` G0-04/G0-15。

## 7. A01 独立核对结果与可复现性

### 7.1 已执行的只读核对（正向）

A01 对基线做了独立于 A02 自述的核对，全部通过（详见 `TEST-RESULTS.md`）：

1. **不可变身份**：HEAD、B0、P-plan、A02 与六 PR 头/合并提交、树哈希、标签与一线历史均与上表一致；`B0..HEAD` 的 `src/`、`tests/`、CI 与安全/开发/用户文档无变化。
2. **合并与所有权**：候选文件共 **15 个（A02 2 + 六 PR 13）**；`15` 由 A02 2 文件 + 各 PR 首父新增文件之和（#66 2、#67 2、#68 2、#72 3、#77 2、#78 2 = 13）构成，与 §8 表中的 15 个候选文件行、`CHANGE-REGISTER.md` §8.1 15 行一致。15 个文件在 PR 头、对应合并提交与 HEAD 三处的 git blob 完全一致；各 PR 首父差异只新增其目录内文件；六 PR 头均为 HEAD 祖先，且为对应合并提交的次父。
3. **A02 内部一致性与口径**：65 个 SP、65 行责任矩阵、34 个 TC、15 个 GAP、17 个 AS、15 个 TB 均唯一且引用闭合；65/65 SP 进入责任矩阵且被至少一个 TC 追踪。**测试名口径**：`相关测试名称` 字段 268 处 / 151 个唯一，全部存在；`SECURITY-PARITY.md` 全文反引号 `test_*` 为 371 处 / 152 个唯一，`THREAT-MODEL.md` 另 67 处 / 51 个唯一，152/152 全部在 `tests/test_*.py` 中找到。**符号口径**：`实际函数或常量` 字段内反引号项 635 个（不是全文反引号总数；该文全文为 2935 个）；按“标识符/符号规则”未定位 21 项，其中 **11 项实际在所列源码中以字面量/正则/标点出现**（`0400`、`p{i}`、`..`×2、`.md`、`[a-z0-9]+(?:-[a-z0-9]+)*`、`[a-f0-9]{32}`、`?`、`&`、`@`、`0`），**10 项为表达写法、状态标注、Python 内建或 Android 禁止 API**（`-np 1`、`0600`×2、`UNCONFIRMED`×2、`KeyboardInterrupt`、`0700/0600`、`10*60*1000`、`8*1024*1024`、`takePersistableUriPermission`），不在 Linux 源码中；原分类汇总（字面值/表达式/临时编号 9、路径/正则 5、字面标点 3、A02 状态标注 2、Python 内建 1、Android 禁止 API 1）本身正确，21 项均不是遗漏或错误转录的 Linux 符号；SP 列出的源码路径全部存在。
4. **候选文档内部计数**：A03 26 个契约、115 个 FC 案例，正向案例表与四组反查索引的关系对数均为 315/337/343/267（排除表头），双向一致；F02 两份文件均恰含 44 个稳定 ID 且集合相等（分组 11/9/4/4/5/11：MD 11、TD-P 9、TODAY 4、SEARCH 4、CAL 5、附件/头像/排除/交换/时间 11）；D01 96 个 PV、63 个 SUP；A05 31 个 DAM；F01 10/7/6 个 RV/FP/PV；A04 12 个 AC。
5. **Linux 保证登记逐项核对（59 行）**：从 `BASELINE.md` 59 行提取路径与符号，与 A02 每 SP 的 `Linux 源码路径` 逐项比对，**59/59 行路径集合相等**（双向）；所有登记符号在指定源码文件内按标识符/字面量边界定位（0 失败）；SP-065 登记为实际存在的 `argv.py::ALLOWED, FORBIDDEN, build` 与参数/环境符号，不含 `build_argv`；SP-056、SP-075 等全部使用仓库相对完整路径。A02 原文 635 项中 21 项未定位项的分类见上。
6. **关键常量抽查**：`MIN_PASSPHRASE=12`、`KDF_MEMORY_KIB=256*1024`（=262144）、`KDF_ITERATIONS=3`、`KDF_LANES=4`、`KEY_LEN=32`、`SALT_LEN=16`、`NONCE_LEN=12`、`TAG_LEN=16`、`MAGIC=RMVAULT1`/`ForestPrivate01`、`MAX_HEADER=4096`、`MAX_FILE=512MiB`、`MAX_UNPACKED=1GiB`、`MAX_MEMBERS=100000`、`INDEX_LIMIT=32MiB`、`NEW_FILE_MODE=0o600`、`MAX_NOTE_BYTES=5MiB`、`MAX_AVATAR_BYTES=512KiB`、`SOURCE_MAX_BYTES=40MiB`、`SOURCE_MAX_PIXELS=40_000_000`、`SOURCE_MAX_SIDE=20_000`、`JOURNAL=".forest-capture.rollback"`、`LIMIT=128MiB`、`MAX_BYTES=256KiB`、`IdleLock` 10 分钟计时、预览 8 MiB/12 MP 限制均可在源码定位（节点/值见 TEST-RESULTS）。
7. **工作副本与交付边界**：工作副本 192/192 文件与 HEAD 树逐文件 blob 一致；交付前仅新增 `android/planning/base/` 三文件；打包前检查无授权外路径、无绝对路径、无符号链接、无缓存/`.git`。

### 7.2 正向复现命令（占位符，不含本机路径）

在只读仓库根（以下记为 `$REPO`）执行；设置 `GIT_OPTIONAL_LOCKS=0`，不写 Git 配置：

```sh
# 基线身份与工作树
git -C "$REPO" -c safe.directory="$REPO" rev-parse HEAD 'HEAD^{tree}' main
git -C "$REPO" -c safe.directory="$REPO" status --porcelain=v1
git -C "$REPO" -c safe.directory="$REPO" rev-parse --show-object-format
git -C "$REPO" -c safe.directory="$REPO" rev-parse 'v1.1.4^{}' 'v1.1.4^{tree}'
git -C "$REPO" -c safe.directory="$REPO" describe --tags HEAD
# 一线历史与 B0..HEAD 范围
git -C "$REPO" -c safe.directory="$REPO" log --first-parent --oneline b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437..HEAD
git -C "$REPO" -c safe.directory="$REPO" diff --name-status b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437 HEAD
git -C "$REPO" -c safe.directory="$REPO" diff --stat b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437 HEAD -- src tests bin packaging flatpak .github docs/SECURITY-MODEL.md docs/DEVELOPMENT.md docs/USER-GUIDE.md AGENTS.md
# 合并归属与 PR 头/HEAD 一致性（以 A03 为例）
git -C "$REPO" -c safe.directory="$REPO" diff --name-status 37465ead^1 37465ead
git -C "$REPO" -c safe.directory="$REPO" merge-base --is-ancestor 855b7c07b39b8525d63615e44a9890838d8e78e3d9c0a7cd6dc3ea57d5a17b4f HEAD && echo ANCESTOR
git -C "$REPO" -c safe.directory="$REPO" rev-parse 855b7c07b39b8525d63615e44a9890838d8e78e3d9c0a7cd6dc3ea57d5a17b4f:android/contracts/CONTRACTS.md 37465ead:android/contracts/CONTRACTS.md HEAD:android/contracts/CONTRACTS.md
# 文件 SHA-256（在工作副本根执行；与 CHANGE-REGISTER 第 8 节、TEST-RESULTS 附录 A 对照）
sha256sum docs/android/Forest-Android-Plan-v0.1.md docs/android/Forest-Android-Tasks-v0.1.csv .github/workflows/ci.yml
# ID/覆盖计数（在工作副本根执行）
grep -cE '^#### SP-[0-9]{3} ' android/planning/threat/SECURITY-PARITY.md
grep -cE '^#### TC-[0-9]{3} ' android/planning/threat/SECURITY-PARITY.md
grep -cE '^#### GAP-[0-9]{3} ' android/planning/threat/SECURITY-PARITY.md
grep -cE '^### (AS|TB)-[0-9]{3} ' android/planning/threat/THREAT-MODEL.md
# 源码符号核对示例（SP-065 修正点）
grep -nE 'def build|ALLOWED|FORBIDDEN|no-webui|no-slots|cache-ram|--device' src/forest/llm/argv.py
grep -nE 'bwrap_argv|MODEL_IN|KEY_IN|--clearenv|0400' src/forest/llm/sandbox.py
```

A01 自检脚本位于团队 `scratch/`（**不随交付包**；使用 `python3 -B`）：`build_spec.py`、`verify_a02.py`、`verify_prs.py`、`verify_register.py`、`verify_docs.py`、`check_baseline.py`。复跑前提：提供只读仓库根（`--repo "$REPO"` 或 `FOREST_REPO`）、当前隔离工作副本（`--root`）与 `scratch/baseline-spec.json`；脚本无硬编码宿主路径。完整命令与结果见 `TEST-RESULTS.md`。**141 项正向检查是文档/Git 不变量（73 文件 SHA + 9 A02 + 8 候选文档 + 12 Git 基线/范围 + 36 PR Git + 3 工作副本），不是运行测试。**

### 7.3 反例：替换输入或缺测必须触发复核

**PR 可合并、CI 绿灯、文档内部自检、作者自评均不构成安全证明或 G0 通过。** 以下任一情况发生，必须重开 A01 复核并按 `CHANGE-REGISTER.md` 重算内容与所有权：

| 触发条件 | 最小检测方式 | 影响 |
|---|---|---|
| 任一登记输入文件字节变化（如替换 A02/PR/规划/安全文档） | 与 §8 输入 SHA-256 表或 `baseline-spec` 比较 | 重算归属/引用/差异；旧证据失效 |
| PR 头、合并或 HEAD 的文件 blob 不一致 | `git rev-parse <pr头>:<path> <merge>:<path> HEAD:<path>` 三处比对 | 合并后可能被改写；重审该 PR 与下游 |
| 候选文件数/首父新增文件与登记不符 | 各 PR 首父新增文件之和 + A02 文件数，与 §8/§8.1 行数比对 | 计数/归属错误；重算并复核 |
| BASELINE 59 行登记的路径/符号在指定文件不可定位，或路径集合与 A02 不一致 | `verify_register.py`；`grep`/源码边界匹配 | 登记依据不可复现；修正并复核 |
| A02 的 SP/TC/GAP/AS/TB 数量或映射变化，或引用测试名消失/源码路径消失 | 重跑 §7.1 的计数、覆盖、路径、测试名核对 | A02 及其下游契约/夹具/设计/设备/构建复核 |
| 声明或实际基线变化（例如重新指向另一规划基线；PR 实际分支点与 refs 声明不一致扩大） | 比对 refs 声明、merge-base 与合并首父 | 重算差异范围与影响 |
| L01/L02 或 Linux 其他改动合入 main（`src/`、`tests/`、共享格式/导出/日志/CI/权限等变化） | `git log --first-parent B0..HEAD`、`git diff --name-status B0 HEAD -- src tests ...` | 生成 B1、重开受影响安全门与 D01–D04/U01–U06/Q03/X01–X05/Q04/F02（如协议变化） |
| Linux 测试未被实际运行、测试被跳过、或仅有 `TEST_PRESENT` 被当作通过 | 测试执行记录与跳过检查（CI 要求 skipped=0） | 对应 SP/TC 保持 `NOT_RUN`/`PENDING_EVIDENCE`，不得记通过 |
| GAP-015 时间语义、GAP-001 KDF 策略、GAP-013 隐藏成员等未冻结/未关闭 | 检查三端协调记录与冻结规则 | I05/G4、I01/F01 等保持阻断 |
| A02 状态被更新为“已独立审查通过”但无独立复核记录 | 查独立复核人、范围、证据与签核记录 | 不承认口头/通知式通过；G0 不通过 |
| A05 仍无共享任务行/负责人/独立复核人 | 查共享 CSV/计划/依赖表与指派记录 | G0 缺少 A05 归属与验收路径（见 G0-GAPS） |
| 以 WIP/未合入分支或截图替代合入差异 | 查 main 一线历史与实际 diff | B1 不生成；L01/L02 保持阻塞 |
| 跨文档引用仅依据摘要或行号漂移（如 D01 引用 A03 行号） | 使用章节/符号锚点核对合并后文本 | 重核受影响状态/动作/术语一致性 |

A01 已用 4 个负向对照验证检测有效性：替换输入字节、移除被引用测试名、删除 SP 条目、移除被引用源码文件，均在隔离副本上触发失败（预期失败，详见 `TEST-RESULTS.md`）。第 141 项“工作副本新增文件”检查已要求 extras 精确等于 A01 三文件并逐文件校验普通/非空/非链接；在不含三文件的 192 文件副本上执行 `--allow-a01` 会失败（见 TEST-RESULTS）。

### 7.4 如何复算“内容与所有权”

1. 对每个 PR：取 `git diff --name-status <merge>^1 <merge>`，确认只新增本目录文件；取 `<merge>^2` 为 PR 头，取 `git merge-base --is-ancestor <pr头> HEAD` 确认已合入；累加各 PR 首父新增文件数与 A02 文件数，核对候选文件总数为 15（A02 2 + 六 PR 13）。
2. 对每个文件：比较 `<pr头>:path`、`<merge>:path`、`HEAD:path` 的 blob；再对工作副本文件计算 SHA-256，与 `CHANGE-REGISTER.md` 第 8 节与 `TEST-RESULTS.md` 附录 A 核对。
3. 对每个任务：核对声明目录 vs 实际文件路径；任何越界文件或跨目录改动触发复核。
4. 对 A02：单独核对 `b4f7eb9`/`70d81d2`/HEAD 三处 blob 与内容；不把它混入六个 PR 或 B0。
5. 对 59 行登记：重跑路径集合双向比对与符号边界匹配；任何不匹配触发复核。
6. 对 L01/L02：仅在 main 出现实际合并提交与差异时生成 B1；否则保持“未生成”。

## 8. 输入 SHA-256 表（不可变复核锚点）

以下为工作副本/HEAD 文件内容的 SHA-256（非 Git blob；Git blob SHA-256 见 `CHANGE-REGISTER.md` 第 8 节）。本表 22 行 = **7 个共享输入/规划/安全/CI 文件 + 15 个候选文件**；完整的 73 项核对清单（22 文档/CI + 42 源码 + 9 测试）与全部 64 位哈希见 `TEST-RESULTS.md` 附录 A。规划/任务表与候选文档的来源与提交见 `CHANGE-REGISTER.md`。

| 文件（相对仓库根） | SHA-256 | 归属 |
|---|---|---|
| `AGENTS.md` | `d76e69851df32368b94cdae6660d2114676e8dc563802a0ef4541db478fec2ab` | B0=HEAD；界面/HIG 共同约束 |
| `docs/DEVELOPMENT.md` | `cf2b84659c09a2f3cca21c4fef595737a3008e3a3d2406cdf71225c3687248cd` | B0=HEAD；界面设计与验收/测试说明 |
| `docs/SECURITY-MODEL.md` | `14128680320b91393712402d022363d224a5f21db9babb84b1d00f7039756c6a` | B0=HEAD；Linux 安全设计声明 |
| `docs/USER-GUIDE.md` | `e3ec133e1f1ef3442f72615e9e5d95c24e627677909ddfd88043089553f378da` | B0=HEAD；用户说明（含与源码差异条目） |
| `docs/android/Forest-Android-Plan-v0.1.md` | `3a171e658dd3f9412f6c39b42552681941d52605faebf85626e8837f22b79677` | `2ba1e10` 加入；规划基线 |
| `docs/android/Forest-Android-Tasks-v0.1.csv` | `1dac54e8493a5b3f9122e3896fe386de50f5dc88790be0e6b72207336f6a4125` | `2ba1e10` 加入；共享任务表（A01 未改） |
| `.github/workflows/ci.yml` | `c136448e0ce7f7f81d86b152bedb166d4932d50b93dd3b74d8fafab203a1c1fa` | B0=HEAD；Linux 测试 CI（非 Android CI） |
| `android/planning/threat/THREAT-MODEL.md` | `cef084bfab33d9be8f817fa0ef001de6b601764b6f2ca36da6c345f86c33bdcd` | A02（PR #64） |
| `android/planning/threat/SECURITY-PARITY.md` | `b43cbf261deb4c9f6f384c97d41935f2601bf9f57a1a2e593500c55cbb198b2f` | A02（PR #64） |
| `android/contracts/CONTRACTS.md` | `0a5db2481a8f393fac9cecc7be553885d938ec21c258e4561506fe5ddf550cc3` | A03（PR #66） |
| `android/contracts/CONTRACT-CASES.md` | `72239dd8f2e52ba2a2ff65a912680a47007a8cec1949da53348afc137aaf6aec` | A03（PR #66） |
| `android/fixtures/domain/DOMAIN-EXPECTED.md` | `b848b4dedd8c1dac341750f74c3f11515eae09cb6b5c6cdce5e1749be06efe5b` | F02（PR #67） |
| `android/fixtures/domain/DOMAIN-FIXTURES.md` | `147f104889e66a830b9c1d23736deb984293e73418a32bba49567e732916b79b` | F02（PR #67） |
| `android/design/foundation/DESIGN-FOUNDATION.md` | `b517e67cfc4acec5f0cfdb7be746b0496d246195161595fa1842bd298b907d58` | D01（PR #68） |
| `android/design/foundation/SCREEN-STUDIES.md` | `b21997a1ec04fa9b17aca36ef8514531bb822379a0222c1991ce2a4bf7babf59` | D01（PR #68） |
| `android/planning/device/DEVICE-ACCEPTANCE-MATRIX.md` | `35505bf9869545cab8cb89c8e6507db86e6a2fbf410bd21a1948759298b4464e` | A05（PR #72） |
| `android/planning/device/DEVICE-REQUIREMENTS.md` | `dfa438f03ef0bf3aead02e2a4285fbd9ad8a6aa7ce4dc2afa0379a75a0861194` | A05（PR #72） |
| `android/planning/device/ISOLATION-ARCHITECTURE.md` | `9cc6753091641871f2d5a3004803e8c1b892e400056dc65399a6bedbeedd39a9` | A05（PR #72） |
| `android/fixtures/crypto/VECTOR-CASES.md` | `b75397baa5db3785e96ee210b30b9c3a5605f7ad9ec57aadc6d59d89b04a4098` | F01（PR #77） |
| `android/fixtures/crypto/VECTOR-PLAN.md` | `dedd0cf1fbc8ced30481c562927b27daa4c94c765c56041cdf34ff461d1a5a1e` | F01（PR #77） |
| `android/build-logic/BUILD-ACCEPTANCE.md` | `274adc23db186abd4816a84ef092dc717c9e1aebd95f22b3c8984675615ccaeb` | A04（PR #78） |
| `android/build-logic/BUILD-PLAN.md` | `9c60b2f6b4d3aa727edb13abf3d36b5467770217db46d298617e1cb80e49b251` | A04（PR #78） |

关键 Linux 证据文件完整 SHA-256（B0=HEAD；完整 73 项清单见 `TEST-RESULTS.md` 附录 A）：

| 文件（相对仓库根） | SHA-256（64 位） |
|---|---|
| `src/forest/vaultcrypt.py` | `1b5b170200d7b4e38099b727ad888fd5c02a9d70fa1dc0dbf4f16e049c291b63` |
| `src/forest/vault/encrypted.py` | `2fcbbccb9780cdb8da68e01e76e4445dcaef51b8b3c2fa7beb36b20675aef3f6` |
| `src/forest/vault/library.py` | `ae411decdf12847522dc6eb9c7f8961a2c83bdecca29030aecd065378f0930dc` |
| `src/forest/vault/files.py` | `4168ba568f6b1291b80c338f101f8d1474879a13d124036f94e9d3715355890f` |
| `src/forest/vault/trash.py` | `176a067292fd5e03db0dd2f5fb2fc43218d1e2c63e05086712d399da1d77d80c` |
| `src/forest/vault/batch.py` | `3de184f0746058262b7ee91c0f286e72f5fb9641c322602a6122a45f46e8f236` |
| `src/forest/safelog.py` | `d404cd5c9c5967f97837d91fa0c9c57bfaceb5200884cf4b4ccf2c8f7b407809` |
| `src/forest/harden.py` | `e69b19151857b95341f7af107f28c127fd0feade76fc1acbe25c12a1a518e305` |
| `tests/test_vaultcrypt.py` | `e03e8a9fbb3daee45a5bb6feb732ef1a4adee2f6f833e15193750cd6db2e15b1` |
| `tests/test_private.py` | `e66b7869b075587a6c41611f9553c824431ad75c9063debf5ded7416febb6fa7` |

## 9. 结论与交接

- 本基线完成：基线分离（B0 / P-plan / A02 / 六 PR / HEAD）、Linux 59 项保证登记、6 项 Android 决策衍生要求登记、GAP 汇总、工作树与所有权核对、正向复现命令与负向触发规则。
- 本基线**未**完成/未通过：G0 未通过；A02/A03/A04/F01/F02/D01/A05 仍为草案或待独立复核；L01/L02 未合入，**B1 未生成**；A05 未登记进共享 CSV/计划/依赖；**外部独立复核未进行、待总负责人安排（内部复核 review-a01 已完成 R1 `CHANGES REQUIRED` → R2 修正并确认 PASS；R2-1 已修正）**；A01 交付为 R2 三文件；Linux 测试未运行、Android 验证全部 `NOT_RUN`；GAP-015 等阻断仍开放。
- 本文件建议状态：`PENDING INDEPENDENT REVIEW`。完整缺口与解除条件见 `G0-GAPS.md`；变更、B1 与 A05 增补建议见 `CHANGE-REGISTER.md`。

**PENDING INDEPENDENT REVIEW**
