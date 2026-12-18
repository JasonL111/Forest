# Forest Android · Phase 0 · A01 变更登记（CHANGE-REGISTER）

- 任务：A01 基线与变更登记（P0）；唯一授权写入路径 `android/planning/base/`
- 交付轮次：R1 首轮 + R2 修正 + R2-1 状态同步（同路径重发；内部复核 review-a01：R1 `CHANGES REQUIRED` → R2 修正并确认 PASS；R2-1 MINOR 已修正；外部独立复核未进行、待总负责人安排）
- 状态：`PENDING INDEPENDENT REVIEW`；**G0 未通过**；不宣布 PR 合并即验收、CI 绿灯即安全证明
- 对应文件：`BASELINE.md`（基线身份与 Linux 保证登记）、`G0-GAPS.md`（G0 缺口表）
- 日期：2026-12-18
- 输入来源：工作区源码快照（当前 main `445a1d2…`，干净工作树）；任务卡/审阅锚点；A02 `b4f7eb9…`；六个 PR 头与合并提交；共享任务表/依赖表（只读，未修改）

## 1. 口径与结论摘要

1. **实际状态**：在本基线 HEAD `445a1d2…` 上，A02（#64）与六个候选 PR（#66、#67、#68、#72、#77、#78）**均已合入 main**（GitHub merge commit，非 squash）。六个 PR 的 PR 头均为对应合并提交的次父，且均为 HEAD 祖先；候选文件共 **15 个（A02 2 + 六 PR 13）**（各 PR 首父新增文件数 2+2+2+3+2+2=13），它们在 PR 头、合并提交与 HEAD 三处的 blob 完全一致，无合入后改写。
2. **基线分离**：B0（Linux 源码锚点，不含任何 Android 文档）、P-plan（任务卡/refs.json 声明规划基线 `0f5b35e…`）、A02（`b4f7eb9…`/合并 `70d81d2…`）、六个 PR 与当前 main `445a1d2…` 分别登记，不混为同一基线；关系见 `BASELINE.md` §2。
3. **合并 ≠ 验收**：六份 PR 文档与 A02 正文均自述草案/待独立复核（`DRAFT`、`PENDING INDEPENDENT REVIEW`、`NOT_VERIFIED`、`NOT_RUN`）；#66/#67/#68 的合并提交消息带 `checkpoint [review pending]`；refs.json 对 #72/#77/#78 标 `draft=true`；仓库 CI 只跑 Linux pytest，不含 Android 构建/设备/安全验收。未发现独立复核记录，因此不能把“已合并”或 CI run ID 当作验收或安全证明。
4. **B1**：`B0..HEAD` 无 `src/`/`tests/` 变化，main 无 L01/L02 合并提交；**B1 未生成**，L01/L02 保持阻塞。远程存在未合入的 HIG/语音 WIP 分支线索，未读取、未合入、不作为 B1 依据。
5. **A05**：PR #72 的三份设备规划文档已合入，但共享任务表、计划任务表、dependencies.csv 均无 A05 行；A05 文档自述“任务 CSV 尚未登记”。本登记第 7 节给出增补建议，**未修改共享 CSV/计划/依赖表**。
6. **跨文档发现**：D01 文档共 10 处引用“A03 第 1083、1263 行”，合并后的 `CONTRACTS.md` 中这两行为空（`DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 实际在 1089–1090 行与 1282 行，另 1102 行为叙述）；refs.json 声明六个 PR 的 base 为 `0f5b35e…`，但 #66/#67/#68 实际以 `70d81d2…` 为分支点。二者均进入复核触发与 `G0-GAPS.md`。

## 2. B0 → HEAD 变更账（只读复核）

`B0` = `b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437`（`v1.1.4`）；`HEAD` = `445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1`。B0 之后 first-parent 共 11 个提交；`B0..HEAD` 合计 29 个提交（含 PR 分支提交），仅新增 22 个文档/规划文件并修改 `.gitignore`（22 = `android/**` 15 + `docs/android/` 2 + `docs/windows/` 5），Linux 源码、测试、CI 与安全/开发/用户文档无变化。

| 顺序 | 提交（短） | 类型 / 来源 | 变更范围（首父差异） | 与本登记关系 |
|---|---|---|---|---|
| — | `b7a1e53` | B0 / 标签 `v1.1.4` / 合并 #61 | Linux 源码/测试/安全文档锚点；当时无 `docs/android/`、无 `android/` | Linux 保证取证锚点 |
| 1 | `2ba1e10` | 直接提交 `docs: establish Android deployment plan and task registry` | A `docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv` | 规划与任务表来源；非 A02、非 PR |
| 2 | `f348a4e` | 直接提交 `update git ignore` | M `.gitignore`（追加 `opencode.json*`） | 与 Android 规划无关的基线改动；登记为范围外发现 |
| 3 | `a441124` | 合并 #62（Windows planning v0.1） | A `docs/windows/` 4 份规划/任务文件 | Windows 规划；本轮不读取/不依赖，不代其决策 |
| 4 | `70d81d2` | 合并 #64（A02） | A `android/planning/threat/THREAT-MODEL.md`、`SECURITY-PARITY.md` | A02 单独登记，见第 4 节 |
| 5 | `0f5b35e` | 合并 #65（Windows WP01） | A `docs/windows/baseline/W0-delta.md` | 任务卡/refs.json 所称 P-plan；Windows 内容不纳入 |
| 6 | `37465ea` | 合并 #66（A03） | A `android/contracts/{CONTRACTS,CONTRACT-CASES}.md` | 契约/场景，见第 3 节 |
| 7 | `6888e7a` | 合并 #67（F02） | A `android/fixtures/domain/{DOMAIN-EXPECTED,DOMAIN-FIXTURES}.md` | 领域样本设计，见第 3 节 |
| 8 | `328735e` | 合并 #68（D01） | A `android/design/foundation/{DESIGN-FOUNDATION,SCREEN-STUDIES}.md` | 视觉/四页面设计，见第 3 节 |
| 9 | `bda0cdd` | 合并 #72（A05） | A `android/planning/device/{DEVICE-ACCEPTANCE-MATRIX,DEVICE-REQUIREMENTS,ISOLATION-ARCHITECTURE}.md` | 设备规划，见第 3、7 节 |
| 10 | `de1e86e` | 合并 #77（F01） | A `android/fixtures/crypto/{VECTOR-CASES,VECTOR-PLAN}.md` | 密码学向量设计，见第 3 节 |
| 11 | `445a1d2` | 合并 #78（A04）= HEAD | A `android/build-logic/{BUILD-ACCEPTANCE,BUILD-PLAN}.md` | 构建准备，见第 3 节 |

补充事实：

- `git diff --name-status B0 HEAD` 输出 23 项：22 个新增（`android/**` **15** = 六 PR 13 + A02 2、`docs/android/` 2、`docs/windows/` 5）+ `.gitignore` 1 项修改；无删除、无重命名。15+2+5=22。
- `git diff --stat B0 HEAD -- src tests bin packaging flatpak .github docs/SECURITY-MODEL.md docs/DEVELOPMENT.md docs/USER-GUIDE.md AGENTS.md` 为空；Linux 测试文件共 32 个、634 个测试函数，未被本基线修改。
- `B0..HEAD` 的一线历史无 L01/L02、`android/linux-ui`、`android/linux-voice` 合并提交；远程 `refs/remotes/origin/claude/project-thread-*` 中存在未合入的 HIG 布局与语音速记 WIP 提交线索（不在 HEAD 可达历史），本登记未读取其内容、未用于 B1。
- `.gitignore` 的 `opencode.json*` 修改不属于六个 PR、A02、规划任务或 A01；不影响 Linux 测试/安全语义，但已作为范围外基线差异记录，建议由总指挥确认是否保留。

## 3. 六个 PR 的实际合并、文件归属与 HEAD 关系

### 3.1 汇总表

六个 PR 均为 GitHub merge commit：首父为合并前 main，次父为 PR 头；无 squash、无冲突解决改动。PR 分支的实际分支点与 refs.json 声明 base 的差异见 §3.3。

| PR / 任务 | 分支（refs） | PR 头 | 合并提交 | 合并时间（记录时区） | 分支提交数 | 首父 | 文件数 | 合并消息 | 文档状态 | refs.json `draft` / CI run ID（外部元数据，未联网核验） |
|---|---|---|---|---|---|---|---|---|---|---|
| #66 A03 接口契约 | `android/a03-contracts` | `855b7c07b39b8525d63615e44a9890838d8e78e3d9c0a7cd6dc3ea57d5a17b4f` | `37465ead764487b6b612de5a0a1d2168f668aa50461f1df96c645a4ffc7e79ce` | 2026-12-17T23:42:48-05:00 | 3 | `0f5b35e…` | 2 | `docs(android): A03 checkpoint [review pending]` | DRAFT · PENDING INDEPENDENT REVIEW | `false` / `50224764763` |
| #67 F02 领域样本 | `android/f02-domain-fixtures` | `f371dba36e81ef6762d2ae9ca6abd50fc6255c14c06aa9734c278ec8c482f4b9` | `6888e7acc7cd16f24fc2778c86c3744b86ff9c56ee7df795b0132cda4963767a` | 2026-12-17T23:43:08-05:00 | 2 | `37465ea…` | 2 | `docs(android): F02 checkpoint [review pending]` | DRAFT · NOT VERIFIED · PENDING INDEPENDENT REVIEW | `false` / `50224751072` |
| #68 D01 视觉基础 | `android/d01-design` | `3d7e1a3c647325bae002ccda37d5356cb1dc83b03f3cfc247a62053d440e1f79` | `328735e0287a3beedf3c908266e3f5b61977948a974733b68ad153650dd39b92` | 2026-12-17T23:43:17-05:00 | 3 | `6888e7a…` | 2 | `docs(android): D01 checkpoint [review pending]` | 候选设计稿 · PENDING INDEPENDENT REVIEW；D01/G2 未通过 | `false` / `50224737826` |
| #72 A05 设备规划 | `android/a05-device` | `8efbc1c1d76a37105cc5055169d27aced1688045799ebbda12cd17ad4054adc1` | `bda0cdd7aec1cabb78966880c14d7a9e215224b927d2ad7012c8f195408ad394` | 2026-12-18T00:23:26-05:00 | 2 | `328735e…` | 3 | `docs(android): A05-R1 设备准入、隔离架构与验收矩阵` | DRAFT · NOT VERIFIED · NOT_RUN | `true` / `50167384708` |
| #77 F01 密码学向量 | `android/f01-crypto-fixtures` | `53dcaf5d2c6f01c2b85eecb3a7099787c7b133b45bf403d529aa90408caba90c` | `de1e86e30402b5b18035d3885d0706f1b9210b375438bb2f01bf35f106dfb5e7` | 2026-12-18T00:23:37-05:00 | 1 | `bda0cdd…` | 2 | `docs(android): F01 define interoperability vector plan and acceptance cases` | DRAFT · NOT VERIFIED · PENDING INDEPENDENT REVIEW；向量未冻结 | `true` / `50224721816` |
| #78 A04 构建准备 | `android/a04-build` | `fa9bad8eabbd82c7a9aae9f4c5c7e7b62f4156a12954473a9ed4eb576042ac55` | `445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1` | 2026-12-18T00:23:50-05:00 | 1 | `de1e86e…` | 2 | `docs(android): A04 define unsigned release shell build and acceptance criteria` | DRAFT · NOT VERIFIED · NOT_RUN | `true` / `50224740411` |

- “首父”列为对应合并提交的第一父（合并前 main）；六次合并依次建立线性主线，最终 HEAD 为 #78 合并提交。
- refs.json 的 CI run ID 仅作外部元数据登记；本环境不联网，未核验其状态/日志/跳过项。仓库 `.github/workflows/` 仅有 `ci.yml`、`appimage.yml`、`flatpak.yml`、`release.yml`，其中 `ci.yml` 只运行 Linux pytest（skipped>0 即失败），**不存在 Android 构建/设备/安全 CI**；因此 CI 绿灯即使存在，也不能证明 Android 文档、契约、样本、安全或独立复核通过。
- refs.json `draft` 标记与合并事实并存：`#66/#67/#68` 标 `false`，但合并消息仍为 `checkpoint [review pending]`；`#72/#77/#78` 标 `true` 却已合并。两者都只作元数据，不作为验收结论。

### 3.2 逐 PR 详情（文件、提交与内容边界）

#### #66 A03 · 接口契约

- 文件与 SHA-256：
  - `android/contracts/CONTRACTS.md` — `0a5db2481a8f393fac9cecc7be553885d938ec21c258e4561506fe5ddf550cc3`（216196 bytes）
  - `android/contracts/CONTRACT-CASES.md` — `72239dd8f2e52ba2a2ff65a912680a47007a8cec1949da53348afc137aaf6aec`（143498 bytes）
- 分支提交（自 `70d81d2`）：`59335a7`（A03 checkpoint [review pending]）→ `d05ee04`（A03-R2 export contracts/cases pending review）→ `855b7c0`（align device gates and export reconciliation，PR 头）。
- 合并：`37465ea`；首父 `0f5b35e`；合并消息 `docs(android): A03 checkpoint [review pending]`。
- 内容边界（A01 核对）：26 个契约（`C-K/V/S/I/M/U` 系列）、115 个虚构场景（`FC-001`–`FC-115`）；A03 自述关系对数 315/337/343/267，A01 按正向案例表与四组反查索引重算均一致（排除表头），双向一致。所有场景 `NOT_RUN`；只定义语言无关类型/接口/假实现约束，不创建 Kotlin/Gradle/可执行文件。
- 关键待复核项：A03 自述其 R3/R4 仅依据卡内摘要（#66 R2、#72 DAM-023/024、#63 Windows 对照意见），未读取其他 PR 原文；指出 A02 65 SP 中无独立内存搜索 SP（AS-009 覆盖观察）；指出 A02 正文仍标 DRAFT 而通知称已通过内部验收；GAP-015/XC-03 使 I05/G4 阻断；GAP-003/XC-04 错误枚举未冻结。D01 对 A03 的行号引用在合并后漂移，见 §3.3。
- refs.json：`draft=false`，CI `50224764763`（外部元数据）。

#### #67 F02 · 领域虚构样本与预期

- 文件与 SHA-256：
  - `android/fixtures/domain/DOMAIN-EXPECTED.md` — `b848b4dedd8c1dac341750f74c3f11515eae09cb6b5c6cdce5e1749be06efe5b`（136364 bytes）
  - `android/fixtures/domain/DOMAIN-FIXTURES.md` — `147f104889e66a830b9c1d23736deb984293e73418a32bba49567e732916b79b`（69235 bytes）
- 分支提交（自 `70d81d2`）：`e5cc63f`（F02 checkpoint [review pending]）→ `f371dba`（deterministic recipes/expectations，PR 头）。
- 合并：`6888e7a`；首父 `37465ea`；合并消息 `docs(android): F02 checkpoint [review pending]`。
- 内容边界（A01 核对）：两份文件各含 44 个稳定 ID 且集合相等；分组为 Markdown 11、`F02-TD-P*` 9、TODAY 4、SEARCH 4、CAL 5、附件/头像/排除/交换/时间 11（即 11/9/4/4/5/11，合计 44）。全部为设计，**未生成真实文件树、二进制、图片、附件、归档包或摘要**；摘要/长度待 F02-2；MD-05/06/07 的“整项只读 vs 整项拒绝”为互斥待裁定（A/B），MD-09 非法 UTF-8 与 MD-10 超限分离。
- 关键待复核项：F02-2 生成/校验未运行；F01 正式向量与 F02 样本边界需协调；GAP-015 时间语义未冻结；作者自述未纳入其他 Worktree 成果、未做 Git 核验；所有场景 `NOT_RUN`。
- refs.json：`draft=false`，CI `50224751072`（外部元数据）。

#### #68 D01 · 视觉基础与四个核心画面

- 文件与 SHA-256：
  - `android/design/foundation/DESIGN-FOUNDATION.md` — `b517e67cfc4acec5f0cfdb7be746b0496d246195161595fa1842bd298b907d58`（91509 bytes）
  - `android/design/foundation/SCREEN-STUDIES.md` — `b21997a1ec04fa9b17aca36ef8514531bb822379a0222c1991ce2a4bf7babf59`（252900 bytes）
- 分支提交（自 `70d81d2`）：`92940ab`（D01 checkpoint [review pending]）→ `c021d03`（D01-R2 export states/safe labels pending review）→ `3d7e1a3`（align device/export screens，PR 头）。
- 合并：`328735e`；首父 `6888e7a`；合并消息 `docs(android): D01 checkpoint [review pending]`。
- 内容边界（A01 核对）：96 个基础预览组合 `PV-001`–`PV-096` + 63 个补测 `SUP-01`–`SUP-63`；全部 `NOT_RUN`；D01 正文明确“D01 未通过，G2 未通过”；D01-2 实际比例视觉稿、D03 渲染、D04 独立审美评审均未开始；Apple HIG 章节均未联网核对；L01 截图与差异未核对，候选样式不冻结。
- 关键待复核项：D01 两文共 10 处（`DESIGN-FOUNDATION.md` 4 处、`SCREEN-STUDIES.md` 6 处）引用“A03 第 1083、1263 行”；合并后 `CONTRACTS.md` 的 1083/1263 行为空，`DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 实际在 1089–1090 与 1282 行；D01 自述未直接读取 A03 文件；GAP-015/XC-03 导出时间阻断态、设备写入限制屏态与 A03/A05 状态语义需合并后复核。
- refs.json：`draft=false`，CI `50224737826`（外部元数据）。

#### #72 A05 · 设备安全与隔离准入规划

- 文件与 SHA-256：
  - `android/planning/device/DEVICE-ACCEPTANCE-MATRIX.md` — `35505bf9869545cab8cb89c8e6507db86e6a2fbf410bd21a1948759298b4464e`（75426 bytes）
  - `android/planning/device/DEVICE-REQUIREMENTS.md` — `dfa438f03ef0bf3aead02e2a4285fbd9ad8a6aa7ce4dc2afa0379a75a0861194`（57651 bytes）
  - `android/planning/device/ISOLATION-ARCHITECTURE.md` — `9cc6753091641871f2d5a3004803e8c1b892e400056dc65399a6bedbeedd39a9`（47116 bytes）
- 分支提交（自 `0f5b35e`）：`f33b453`（A05-R1 checkpoint）→ `8efbc1c`（align A05 support/isolation/X01 table separators，PR 头）。
- 合并：`bda0cdd`；首父 `328735e`；合并消息 `docs(android): A05-R1 设备准入、隔离架构与验收矩阵`。
- 内容边界（A01 核对）：`DAM-001`–`DAM-031` 共 31 行验收矩阵全部 `NOT_RUN`；受支持设备清单为空（0 台）；区分 `DEVICE_BLOCKER`/`FEATURE_BLOCKER`/`RELEASE_BLOCKER`；外部资料 `EXT-01`–`EXT-07` 仅为监制 2026-12-17 二手登记，`EXT-05` 未固定提交；无独立复核签核；文档自述“任务 CSV 尚未登记，本轮不修改 CSV”，且“设计草案不放行 G0/G1”。A05 未采用 A03 的 `APPROVED_LOCAL_STATE`/`WRITE_BLOCK`/`SAFETY_COVER_AND_REVOKE` 与四个设备门枚举 `DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED`/`DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED`（A05 三文档中这 7 个标识符均 0 次出现；但 A05 含 `DEVICE_BLOCKER` 49 处=26+5+18，不能以通配方式声称 0），而使用 `DAM-022`–`DAM-031` 与“未通过准入/未验证/已失格环境不得新增库、导入、普通写入”“已知失陷/关键保护失败/关键安全条件无可信依据时不索取口令、不解密、不导出”等概念表述。
- 关键待复核项：A05 无共享任务行/负责人/独立复核人；ISO 架构第 7 节 7 项与 DEVICE-REQUIREMENTS 第 6 节 8 项需监制裁定（本地运行时受信状态、受控恢复、证据有效期、无备份演练、X01 等强门槛、诊断边界、外部资料签核等，主题有重叠）；A02 未关闭项保持；需协调 A03/D01/A05 设备门术语与引用；见第 7 节与 `G0-GAPS.md`。
- refs.json：`draft=true`，CI `50167384708`（外部元数据）。

#### #77 F01 · 密码学互操作向量准备

- 文件与 SHA-256：
  - `android/fixtures/crypto/VECTOR-CASES.md` — `b75397baa5db3785e96ee210b30b9c3a5605f7ad9ec57aadc6d59d89b04a4098`（42082 bytes）
  - `android/fixtures/crypto/VECTOR-PLAN.md` — `dedd0cf1fbc8ced30481c562927b27daa4c94c765c56041cdf34ff461d1a5a1e`（46132 bytes）
- 分支提交（自 `0f5b35e`）：`53dcaf5`（1 个提交，PR 头）；合并 `de1e86e`；首父 `bda0cdd`；合并消息 `docs(android): F01 define interoperability vector plan and acceptance cases`。
- 内容边界（A01 核对）：用例集 `RV-C01`–`RV-C10`、`FP-C01`–`FP-C07`、`PV-C01`–`PV-C06`（10/7/6）；向量**未生成、未冻结**；固定样本摘要/长度/生成时间待填；GAP-015 始终保持阻断；全部验证 `NOT_RUN`；不修改 Linux 源码/测试/随机源/参数。
- 关键待复核项：F01-2B 尚未执行（Linux 正式参数向量生成）；A03 错误码/契约尚未实现，F01 文档引述的 `FC-097/098/101/105/107` 未独立核对；`tests/conftest.py` 与 `tests/fixtures/library/*` 在作者环境被策略阻止读取；GAP-001/003/013/015 未关闭。
- refs.json：`draft=true`，CI `50224721816`（外部元数据）。

#### #78 A04 · 构建准备与验收

- 文件与 SHA-256：
  - `android/build-logic/BUILD-ACCEPTANCE.md` — `274adc23db186abd4816a84ef092dc717c9e1aebd95f22b3c8984675615ccaeb`（31639 bytes）
  - `android/build-logic/BUILD-PLAN.md` — `9c60b2f6b4d3aa727edb13abf3d36b5467770217db46d298617e1cb80e49b251`（28950 bytes）
- 分支提交（自 `0f5b35e`）：`fa9bad8`（1 个提交，PR 头）；合并 `445a1d2`（= HEAD）；首父 `de1e86e`；合并消息 `docs(android): A04 define unsigned release shell build and acceptance criteria`。
- 内容边界（A01 核对）：`AC-01`–`AC-12` 共 12 个验收/反例场景全部 `NOT_RUN`；无 Android 工程、Gradle、Wrapper、版本目录、锁、依赖缓存、CI 入口、APK、SBOM 或签名材料；工具链/版本/摘要均未选定；文档明确 debug 构建当前不执行、不得以“未显式签名”证明无密钥；仅规划下一轮授权清单。
- 关键待复核项：A04-2A 工具链定版/A04-2C 空壳集成与双洁净构建/CI 隔离证据均未发生；A02 与 G0 未完成；构建环境、离线缓存、签名检查工具、CI 平台未定；实际复核人/集成人未登记。
- refs.json：`draft=true`，CI `50224740411`（外部元数据）。

### 3.3 PR 头与当前 HEAD 的关系（实际 Git 拓扑）

- 六个 PR 头均为 HEAD 祖先；且各为对应合并提交的次父：`git merge-base <合并> <PR头>` = `<PR头>`。
- 各 PR 头的文件 blob 在 PR 头、合并提交与 HEAD 三处相等；不存在合并后对候选文档的后续修改。
- refs.json 声明六个 PR `base=0f5b35e…`，实际 merge-base（`0f5b35e` 与 PR 头）为：
  - #66/#67/#68：`70d81d2…`（它们自 70d81d2 分支，早于 #65 合并；其 3/2/3 个分支提交均在该点之后）；
  - #72/#77/#78：`0f5b35e…`（直接以 P-plan 为父）；
  - A02 以 `a441124…` 为父，合并于 `70d81d2`。
- 影响：以 `0f5b35e..<PR头>` 取差异会混入 #65 之前的上下文；本登记以实际父提交、首父差异与三处 blob 比对为准。该声明/拓扑差异不改变文件归属与字节一致性，但作为复现触发项登记。

## 4. A02 单独登记

| 项目 | 内容 |
|---|---|
| 任务 | A02（威胁模型与安全对等基线）；文件 `android/planning/threat/THREAT-MODEL.md`、`SECURITY-PARITY.md` |
| PR / 分支 | #64；`android/a02-threat-model`；PR 头 `b4f7eb9…`；合并 `70d81d2…`；头父 `a441124…` |
| 合并时间 | 2026-12-17T00:22:36-05:00；合并消息 `docs(android): add A02 threat model and security parity baseline` |
| 文件 SHA-256 / 字节 | `THREAT-MODEL.md` `cef084bfab33d9be8f817fa0ef001de6b601764b6f2ca36da6c345f86c33bdcd`（104568）；`SECURITY-PARITY.md` `b43cbf261deb4c9f6f384c97d41935f2601bf9f57a1a2e593500c55cbb198b2f`（364995） |
| 与 B0 关系 | A02 以 B0 的 Linux 源码/测试/文档为证据锚点，但 A02 提交晚于 B0；B0 本身不含 A02 文件。B0..HEAD 的 Linux 源码/测试无变化，故 A02 引用的 B0 源码证据在 HEAD 仍可定位。 |
| 与 P-plan/HEAD 关系 | A02 合并早于 P-plan 与六个 PR；A02 文件在合并后未改动；A02 是 HEAD 的祖先内容，不构成 P-plan 的新增改动。 |
| 文档状态与 A02 表述归属 | 两份正文均标 `DRAFT · NOT VERIFIED`、“A02 整体未完成，G0 未通过，等待总指挥独立审查”。**A03 两文档**援引补充通知/监制通知称 A02 已通过 Android 内部文档验收并合并（`CONTRACTS.md:6`、`CONTRACT-CASES.md:4`）；**D01 两文**仅称 A02“按任务输入合并于审查提交”并注明正文仍标 `DRAFT · NOT VERIFIED`、G0 未通过（`DESIGN-FOUNDATION.md:10`、`SCREEN-STUDIES.md:11`）；**A05 三文档**仅称“已合并 A02 两份文档”。A01 不据此宣布 A02 通过。 |
| A01 独立核对 | 65 SP、65 行责任矩阵、34 TC、15 GAP、17 AS、15 TB 唯一且闭合；65/65 SP 进入矩阵并被 TC 覆盖；`相关测试名称` 字段 268 处/151 唯一、SECURITY-PARITY 全文 `test_*` 371 处/152 唯一、THREAT-MODEL 67 处/51 唯一，152/152 全部存在；源码路径全部存在；`实际函数或常量` 字段 635 个反引号项；按符号规则未定位 21 项（11 项字面出现 + 10 项非独立符号/标注/内建/禁止 API）已分类（见 `BASELINE.md` §7.1）。安全状态 `REQUIRED` 59、`UNVERIFIED` 4、`BLOCKED` 1、`OUT_OF_SCOPE` 1；含 `UNCONFIRMED` 证据类型 35 条。 |
| 未证明/阻断 | 所有 Linux 测试仅 `TEST_PRESENT`、未运行；所有 Android 验证 `NOT_RUN`；15 条 GAP 未关闭；Windows 全部 `UNKNOWN`；实际复核人未登记；A02 自身无独立复核记录。见 `BASELINE.md` §4–§6、`G0-GAPS.md`。 |
| 归属边界 | A02 不属六个 PR、不属 A01、不属 B0 文档集；A01 未修改 A02。 |

## 5. 当前工作树状态与可复现只读核验

### 5.1 已核状态（2026-12-18 UTC）

- 只读原仓库：`HEAD` = `445a1d2…`；分支 `main`；`git status --porcelain=v1` 为空（干净）；对象格式 `sha256`；`git describe --tags` = `v1.1.4-29-g445a1d2`；标签 `v1.1.4`（附注标签）指向 B0。
- `work/` 隔离工作副本：按 HEAD 导出 192 个文件，无 `.git`；192/192 文件与 HEAD 树的 git blob SHA-256 一致；交付前只有 `android/planning/base/` 下 A01 新增三文件（总计 195 个文件）。
- 原始仓库未被写入；A01 未执行 fetch/pull/push/commit/分支/配置修改；全部 Git 查询为单次进程级只读（`GIT_OPTIONAL_LOCKS=0`、`git -c safe.directory=…`）。
- `refs.json`、`dependencies.csv`、`TASK-CARD.md` 副本的 SHA-256：`refs.json` `7d04f54b458eb26d5a9c896bc2ffc4d9d9712f44d801bb42c2c754c74163e754`；`dependencies.csv` `0b5359006cbb06cb601cde5d8bfcf333f1143cb989b6155a9f626e9c5b2f0d51`（与总负责人下发记录一致）；`TASK-CARD.md` `ab223f10bd35a85f7e40ccf523da02ddddf910299197163efc83670ce27ea09c`。任务卡包本体未随团队目录下发，其 SHA-256 采用总负责人记录 `b36e05c6fd949ab21097ac78fd8eabeeaf296492198ea5f5362309134ad48d6f`（本团队未复核包体）。

### 5.2 只读复现命令（`$REPO` 为只读仓库根占位；输出中不记录本机路径）

```sh
# 1) 基线与工作树
git -C "$REPO" -c safe.directory="$REPO" rev-parse HEAD 'HEAD^{tree}' main
git -C "$REPO" -c safe.directory="$REPO" status --porcelain=v1
git -C "$REPO" -c safe.directory="$REPO" rev-parse --show-object-format
git -C "$REPO" -c safe.directory="$REPO" rev-parse 'v1.1.4^{}' 'v1.1.4^{tree}'
# 2) 一线历史与非 PR 提交
git -C "$REPO" -c safe.directory="$REPO" log --first-parent --format='%H %s' b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437..HEAD
git -C "$REPO" -c safe.directory="$REPO" diff --name-status b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437 HEAD
# 3) 六个 PR 的合并父提交、头文件与归属（逐个替换 PR头/合并/路径）
git -C "$REPO" -c safe.directory="$REPO" rev-parse '<merge>^1' '<merge>^2'
git -C "$REPO" -c safe.directory="$REPO" diff --name-status '<merge>^1' '<merge>'
git -C "$REPO" -c safe.directory="$REPO" rev-parse '<PR头>:<路径>' '<merge>:<路径>' 'HEAD:<路径>'
git -C "$REPO" -c safe.directory="$REPO" merge-base --is-ancestor '<PR头>' HEAD && echo ANCESTOR
git -C "$REPO" -c safe.directory="$REPO" merge-base '<声明base>' '<PR头>'
# 4) B0 的 Linux 面是否变化（应为空）
git -C "$REPO" -c safe.directory="$REPO" diff --stat b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437 HEAD -- src tests bin packaging flatpak .github docs/SECURITY-MODEL.md docs/DEVELOPMENT.md docs/USER-GUIDE.md AGENTS.md
# 5) L01/L02 合并与 B1 前提
git -C "$REPO" -c safe.directory="$REPO" log --first-parent --oneline b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437..HEAD
git -C "$REPO" -c safe.directory="$REPO" diff --name-status b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437 HEAD -- src tests
# 6) A02 独立复核（三处 blob 一致）
for p in android/planning/threat/THREAT-MODEL.md android/planning/threat/SECURITY-PARITY.md; do
  git -C "$REPO" -c safe.directory="$REPO" rev-parse "b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8:$p" "70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0:$p" "HEAD:$p"
done
```

工作副本文件哈希与结构检查（在工作副本根执行）：

```sh
sha256sum android/contracts/CONTRACTS.md android/contracts/CONTRACT-CASES.md \
  android/planning/threat/SECURITY-PARITY.md docs/android/Forest-Android-Plan-v0.1.md
grep -cE '^#### (SP|TC|GAP)-[0-9]{3} ' android/planning/threat/SECURITY-PARITY.md
grep -nE 'def build|ALLOWED|FORBIDDEN' src/forest/llm/argv.py
```

完整执行记录、计数校验与负向对照见 `TEST-RESULTS.md`。

## 6. L01 / L02 与 B1 状态

### 6.1 结论

**B1 未生成（`NOT_GENERATED`）**。本基线未见 L01/L02 的实际合入差异，禁止用文档描述、截图线索或未合入分支编造 B1。

### 6.2 依据（只读可复现）

1. `B0..HEAD` 的 first-parent 历史仅含 #62/#64/#65/#66/#67/#68/#72/#77/#78（及规划/`.gitignore` 提交）；无 L01/L02、`linux-ui`、`linux-voice` 合并提交。
2. `git diff --name-status B0 HEAD -- src tests` 为空：Linux 界面与语音/模型代码、测试、依赖、CI 均无变化；`B0..HEAD` 的 22 个新增文件全部是 `android/**`（15）、`docs/android/`（2）、`docs/windows/`（5）文档。
3. 共享任务表 `docs/android/Forest-Android-Tasks-v0.1.csv` 的 L01/L02 行：状态为 `阻塞`，`外部条件` 分别为 `Linux 界面合并`、`Linux 语音合并`，阻塞原因为 `待合并核验`。依赖表 `dependencies.csv` 的 L01/L02 行：`批次` 为 `等待前置交付后开工`，`依赖` 分别为 `A01 已登记且Linux 界面实际合入`、`A01 已登记且Linux 语音实际合入`；本基线中两行前置均未满足。
4. 远程 `refs/remotes/origin/claude/project-thread-*` 存在未合入 HEAD 的 HIG 布局与语音速记 WIP 提交线索；其内容未读取、未合入，不能作为 L01/L02 或 B1 依据。

### 6.3 对下游的影响与依据缺口

| 项 | 影响任务 / 门 | 当前处理与缺口 |
|---|---|---|
| L01 界面差异 | D01–D04、U01–U06、Q03；G2/G5 | D01 候选样式/组件/文案不冻结（`PENDING_L01`）；D01-2 未启动；D04 签核与 Q03 复验无法完成；缺 L01 合并 SHA、真实截图、共享焦点/选中/字段标签/对话框/导出文案差异单 |
| L02 语音与 Gemma | X01–X05、Q04；G0/L02 独立审查；F02（若复核协议变化） | L02 保持 `BLOCKED`；X05 不得因 L02 合并自动解锁；缺 L02 合并 SHA、模型/校验来源/音频流向/临时文件/清理路径/权限与取消证据；不得以“转写后清理”截图描述替代实现证据 |
| B1 差异单 | G0 冻结范围、Q04、全部共享边界 | **未生成**：无法确认 L01/L02 是否改动 vault/导出/数据字段/日志/权限/依赖/CI/文档；无法执行“命中共享边界即重开安全门、冻结受影响任务、标记旧证据失效”；G0 只能按“未受影响部分”冻结，不得宣称整体冻结 |
| A01 自身 | 本登记 | B1 触发条件满足后须重开 A01 复核，重新计算内容与所有权；受影响 ID 需登记到 B1 差异单与新的复核轮次 |

**触发条件**：当 main（或总指挥指定的集成基线）出现 L01/L02 实际合并提交或明确的合入差异时，复核其合并 SHA、改动范围、测试、截图与共享边界；据此单独生成 B1 差异单（旧值/新值/影响 ID/需重跑用例/结论/复核人）。在此之前 L01/L02 保持阻塞，B1 未生成。

## 7. A05 增补建议（仅建议，未修改共享 CSV）

### 7.1 事实依据

- PR #72 已合入 `android/planning/device/` 三份 A05 文档（见 §3）；三份文档开头均写“任务：A05-1 / A05-R1（新增规划工作；任务 CSV 尚未登记，本轮不修改 CSV）”。
- 共享任务表 `docs/android/Forest-Android-Tasks-v0.1.csv` 无 A05 行（行 2 为 A01，行 9/10 为 L01/L02；无 A05）；计划任务表 `docs/android/Forest-Android-Plan-v0.1.md` 第 06 节任务登记表也无 A05；P0 退出标准只写“A01–A04、F01–F02、D01，L01/L02 单列跟踪”；阶段门段落提到“A01–A04、F01–F02、D01”与 G0。
- `dependencies.csv` 的 G0-REVIEW 行前置已写“核对 A05 增补”，但没有 A05 任务行，也没有 S01–S04/Q04/Q05/X01 对 A05 的依赖登记。分发单 README 也注明“A02 已合入仍需核实审查记录。A05 设备规划随 G0 复核”。
- A05 文档内部要求：所有 Android 验证 `NOT_RUN`；支持清单 0 台；7 条外部 URL 仅为监制二手登记（`EXT-05` 未固定提交）；无独立复核签核；需监制裁定事项见 ISOLATION-ARCHITECTURE §7（7 项）与 DEVICE-REQUIREMENTS §6（8 项，主题有重叠）；设计草案不放行 G0/G1。

### 7.2 建议总指挥/共享登记所有者处理的增补项

> A01 无权修改共享 CSV、计划文档或依赖表；以下均为建议，需总指挥确认后由相应所有者修订。不得把 A05 记为已验收。

1. **在 `docs/android/Forest-Android-Tasks-v0.1.csv` 增加 A05 行**（字段建议；空白处由总指挥指派/填写，不虚构人员）：

   ```text
   A05,P0,planning/device,—,"设备安全与隔离准入要求、隔离架构与逐项保障映射、31 行设备与隔离验收矩阵（DAM-001–031）；支持清单、证据缺口、未准入/关键失败/受控恢复边界；未取得管理员/实验室证据前不放行 G0/G1","按阶段门；管理员/实验室证据与独立复核；外部资料核验",待独立复核,<待总指挥指派>,0f5b35e（规划）/445a1d2（合入）/b4f7eb9（A02）,"PR #72；头 8efbc1c；合并 bda0cdd","A01 复核 ID 计数/文件归属/路径；真机/构建/实验室 NOT_RUN",android/planning/device/,<待指派>,支持清单 0 台；无管理员/实验室证据；外部资料仅二手；受控恢复未获准；A02 未关闭项保持
   ```

   建议状态按实际填 `待独立复核` 或 `阻塞`，不得填“已验收”；独立复核人必须由总指挥指派，作者不得自批。
2. **在 `docs/android/Forest-Android-Plan-v0.1.md` 同步登记 A05**：第 06 节任务登记表增加 A05 行（独占路径 `planning/device`、交付与拒收测试、前置/外部条件）；第 03 节 P0 退出标准与阶段门输入补列 A05，并明确 G0 是否将 A05 作为必过项；第 07 节责任/角色映射补 A05 与监制/实验室/独立复核人的关系（仅角色，不虚构姓名）。
3. **在 `dependencies.csv` 增加 A05 行并评估下游依赖**：新增 `A05,设备准入与隔离规划,可立即分发…` 行；评估将 A05 加入 `G0-REVIEW` 前置（该行已含“核对 A05 增补”，建议显式列 `A05`），以及 S01/S02/S03/S04/Q04/Q05/X01 的输入依赖（A05 自身责任表已映射这些任务；至少应作为输入引用，是否硬前置由总指挥裁定）。
4. **补齐 A05 的验收与复核路径**：指定任务负责人、独立复核人（作者回避）、支持清单管理的监制/实验室/独立签核角色；为 `EXT-01`–`EXT-07` 补版本/提交固定、访问证据与独立签核；`EXT-05` 需固定提交或降级为背景资料；不得把二手资料写成 Build 已验证事实。
5. **裁定 A05 的监制事项与受控恢复**：本地运行时受信状态载体、受控恢复环境与独立复证、证据有效期 90 日与月检/发布前复评、无备份风险披露与恢复演练、X01 等强隔离判定、厂商诊断边界、外部资料签核；在裁定前不得宣称受控恢复可用、不得放行 G0/G1。
6. **统一 A03/D01/A05 的设备门术语与状态映射**：A03 两文档定义并使用 `APPROVED_LOCAL_STATE`（9 处）、`WRITE_BLOCK`（52 处）、`SAFETY_COVER_AND_REVOKE`（21 处），三者合计 82 处（`CONTRACTS.md` 63、`CONTRACT-CASES.md` 19）；并定义四个设备门枚举 `DEVICE_POLICY_COVERED`（4 处）、`DEVICE_WRITE_BLOCKED`（4 处）、`DEVICE_NOT_ADMITTED`（32 处）、`DEVICE_POLICY_BLOCKED`（29 处），四者合计 69 处（`CONTRACTS.md` 61、`CONTRACT-CASES.md` 8）；七者合计 151 处（`CONTRACTS.md` 124、`CONTRACT-CASES.md` 27）。A05 三文档中这 7 个标识符均 0 次出现（A05 另含 `DEVICE_BLOCKER` 49 处=26+5+18，`CONTRACTS.md` 含 2 处；不以通配声称 0），使用 `DAM-022`–`DAM-031` 与概念性表述；D01 两文定义“此设备暂不支持写入”写入受限屏态，并引用 A03 的 `DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 语义：`DESIGN-FOUNDATION.md` 12 行/22 处（8+14）、`SCREEN-STUDIES.md` 17 行/31 处（10+21），合计 29 行/53 处。需在 G0 逐项统一：设备门优先级（`SAFETY_COVER_AND_REVOKE` 先于 `WRITE_BLOCK`）、写限制与新建/导入/写入/改密/发布/解密/导出/浏览/迁移动作边界、首次恢复与选择器往返、导出结果动作白名单、未知/锁/重建/无障碍/双语文案，并消除行号引用漂移。
7. **明确 A05 的 G0 处理方式**：要么将 A05 列为 P0/G0 必过规划项（含独立复核与监制裁定），要么明确将其排除/延后并记录理由；不得出现“文档已合并但无任务行、无负责人、无复核、无验收口径”的悬空状态。

## 8. 文件 SHA-256、git blob 与所有权重算

### 8.1 候选文件三处一致（PR 头 = 合并 = HEAD）

候选文件共 **15 个 = A02 2 + 六 PR 13**（#66 2、#67 2、#68 2、#72 3、#77 2、#78 2）；下表 15 行与各 PR 首父新增文件数之和一致。A01 已核对三处 blob 相等；完整 Git blob 见下表（`CHANGE-REGISTER.md` §8.1）；内容 SHA-256 见本表及 `TEST-RESULTS.md` 附录 A / `BASELINE.md` §8。

| 归属 | 文件 | git blob（HEAD） | 内容 SHA-256 |
|---|---|---|---|
| A02 #64 | `android/planning/threat/THREAT-MODEL.md` | `ee0da88840a88067a2fb80ded1e848f3a1a470c2487d7b6e4f0ac0b701e51ac9` | `cef084bfab33d9be8f817fa0ef001de6b601764b6f2ca36da6c345f86c33bdcd` |
| A02 #64 | `android/planning/threat/SECURITY-PARITY.md` | `0ed839874ff22fb602ccdcdfa001030678a14c83920c7531b3541380921bbec5` | `b43cbf261deb4c9f6f384c97d41935f2601bf9f57a1a2e593500c55cbb198b2f` |
| A03 #66 | `android/contracts/CONTRACTS.md` | `ef6812c8e502a53bc2a569005361b95eb7a5a0ad9a77d6feda5d17177fa4d777` | `0a5db2481a8f393fac9cecc7be553885d938ec21c258e4561506fe5ddf550cc3` |
| A03 #66 | `android/contracts/CONTRACT-CASES.md` | `53975661f875b6e5062cf47219bb5574259592a39a034c514d9533e9180556a7` | `72239dd8f2e52ba2a2ff65a912680a47007a8cec1949da53348afc137aaf6aec` |
| F02 #67 | `android/fixtures/domain/DOMAIN-EXPECTED.md` | `21dbb9f985e475ebedcf3fc25223e86df5f56fc594e88fe19c76df7bfb428d4f` | `b848b4dedd8c1dac341750f74c3f11515eae09cb6b5c6cdce5e1749be06efe5b` |
| F02 #67 | `android/fixtures/domain/DOMAIN-FIXTURES.md` | `61be6ca9afea6efe379395da2c8df32152aa3cbf81e5e700419d0ae8ca3c2133` | `147f104889e66a830b9c1d23736deb984293e73418a32bba49567e732916b79b` |
| D01 #68 | `android/design/foundation/DESIGN-FOUNDATION.md` | `63cbc14882cb441d4df04ac27de6f56d5d788d70dbf6e41438fe315239e0da1d` | `b517e67cfc4acec5f0cfdb7be746b0496d246195161595fa1842bd298b907d58` |
| D01 #68 | `android/design/foundation/SCREEN-STUDIES.md` | `e9acaba5ad02f1017a8f78e29fb1983bf612d68979a23775e832a74a89cea7e2` | `b21997a1ec04fa9b17aca36ef8514531bb822379a0222c1991ce2a4bf7babf59` |
| A05 #72 | `android/planning/device/DEVICE-ACCEPTANCE-MATRIX.md` | `3d7807a20215b3bcb296945bfc5806a2a809a58cf660904ae5b356e1d5e72f4c` | `35505bf9869545cab8cb89c8e6507db86e6a2fbf410bd21a1948759298b4464e` |
| A05 #72 | `android/planning/device/DEVICE-REQUIREMENTS.md` | `2aecc659256b2b5d89eb0bdc14f8d14eab0803e89b568882457c2bb61f828d24` | `dfa438f03ef0bf3aead02e2a4285fbd9ad8a6aa7ce4dc2afa0379a75a0861194` |
| A05 #72 | `android/planning/device/ISOLATION-ARCHITECTURE.md` | `2a3de670039907116bb16e06626d84af6facd1fe144be19b0b2e0d822ee9ab9b` | `9cc6753091641871f2d5a3004803e8c1b892e400056dc65399a6bedbeedd39a9` |
| F01 #77 | `android/fixtures/crypto/VECTOR-CASES.md` | `c590965332494733929442c12cc0ed961f5e0906337d6415abe9d29d9cb13363` | `b75397baa5db3785e96ee210b30b9c3a5605f7ad9ec57aadc6d59d89b04a4098` |
| F01 #77 | `android/fixtures/crypto/VECTOR-PLAN.md` | `0818323ee77e4202b4e084c263ff91a6841a1f60ea608d2bf32ebe64460ad28c` | `dedd0cf1fbc8ced30481c562927b27daa4c94c765c56041cdf34ff461d1a5a1e` |
| A04 #78 | `android/build-logic/BUILD-ACCEPTANCE.md` | `fed0338b20ed1cd92008b8f32f3c0044acea29b9011d766a6addf94dec7098fb` | `274adc23db186abd4816a84ef092dc717c9e1aebd95f22b3c8984675615ccaeb` |
| A04 #78 | `android/build-logic/BUILD-PLAN.md` | `79e86e9d272b3fe17963a8c5ba32db95fbf02ca876cef6f7a5953b3791ba81b1` | `9c60b2f6b4d3aa727edb13abf3d36b5467770217db46d298617e1cb80e49b251` |

### 8.2 A01 本轮新增文件（`changes/` 内容）

| 路径（相对仓库根） | 说明 |
|---|---|
| `android/planning/base/BASELINE.md` | 基线身份、Linux 保证登记、反例/未证明项、复现命令与输入 SHA-256 表 |
| `android/planning/base/CHANGE-REGISTER.md` | 本文件：变更账、六 PR/A02 归属、工作树、B1、A05 增补建议、文件 SHA |
| `android/planning/base/G0-GAPS.md` | G0 缺口表、退出条件对照、复核触发条件与建议 |

未修改/未删除既有文件；未新增其他路径。

### 8.3 合入后重算内容与所有权的程序

1. 对每个 PR 用首父差异重算文件集合与目录归属；累加各 PR 文件数 + A02 文件数，核对候选文件总数 15（A02 2 + 六 PR 13）；若出现目录外文件或删除，触发复核。
2. 对每个文件比较 PR 头/合并/HEAD 三处 blob 与内容 SHA-256；若任一不等，旧“合入一致”结论失效并重审。
3. 重算 A02/PR 文档的稳定 ID 计数、关系数与交叉引用；重算测试名/源码路径存在性；若引用移动（如行号漂移），改用章节/符号锚点并更新受影响引用。
4. 对 BASELINE 59 行逐项重算路径集合双向比对与符号边界匹配；任何失败触发复核。
5. 重算共享登记（任务表、计划、依赖表）与 A05 增补状态；若未同步，G0 缺口保持。
6. 若 L01/L02 或 Linux 其他改动合入，重算 B1 与受影响 ID；命中共享边界即重开安全门。
7. 所有重算结果需由非作者独立复核；A01 不自行宣布通过。

## 9. 发现项、跨团队问题与交接

### 9.1 本轮关键发现

1. 六 PR 与 A02 实际已全部合入当前 main，但全部仍是草案/待独立复核；合并消息/`draft` 标记/文档状态互不一致，均不构成验收。
2. B1 未生成：L01/L02 无合入；共享任务表/依赖表也仍按待合并/阻塞登记。
3. A05 缺少共享任务行、负责人、独立复核人与验收口径；`G0-REVIEW` 前置已要求“核对 A05 增补”，但 A05 未登记，形成登记缺口。
4. D01 对 A03 的行号引用在合并后漂移（10 处；1083/1263 为空行；实际 1089–1090、1282，另 1102 为叙述）；跨 PR 协作大量依赖卡内摘要而非合并后文本核对。
5. refs.json 声明 base 与实际分支点不一致（#66/#67/#68 实际自 `70d81d2` 分支）；复现时需用实际父提交。
6. A02 状态口径冲突：A02 正文 DRAFT/NOT VERIFIED；**仅 A03 两文档**援引补充通知/监制通知称已通过内部文档验收并合并；D01 仅称按任务输入合并并注明 DRAFT，A05 仅称已合并。A02 另有 AS-009 无独立 SP 的覆盖观察（A03 已记录）。
7. 设备门术语分叉：A03 定义并使用 `APPROVED_LOCAL_STATE`/`WRITE_BLOCK`/`SAFETY_COVER_AND_REVOKE`（三者合计 82 处：`CONTRACTS.md` 63、`CONTRACT-CASES.md` 19）与四个设备门枚举 `DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED`/`DEVICE_NOT_ADMITTED`/`DEVICE_POLICY_BLOCKED`（四者合计 69 处：61+8；七者合计 151 处：124+27）；A05 三文档中这 7 个标识符均 0 次（A05 另含 `DEVICE_BLOCKER` 49 处），改用 `DAM-022`–`DAM-031` 与概念表述；D01 定义写入受限屏态（`DESIGN-FOUNDATION.md` 12 行/22 处、`SCREEN-STUDIES.md` 17 行/31 处）并引用 A03 的 `DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 语义。
8. `.gitignore` 的 `opencode.json*` 修改为范围外基线改动。
9. CI 仅 Linux pytest；refs.json 的 CI run ID 为未核验外部元数据；不能作为 Android 文档/安全/独立复核证明。

### 9.2 跨团队问题（同步写入 `scratch/CROSS-TEAM-ISSUES.md`；建议总指挥汇总）

| 编号 | 影响任务 | 事实 | 所需决定 | 当前处理 |
|---|---|---|---|---|
| XT-01 | A05、G0-REVIEW、A01 | A05 已合入但共享 CSV/计划/依赖表无 A05 行；G0-REVIEW 已写“核对 A05 增补” | 是否新增 A05 任务行/计划行/依赖；负责人/复核人；G0 是否必过 | A01 列出建议，不改共享文件；待总指挥 |
| XT-02 | A02、A03、D01、A05、G0 | A02 正文 DRAFT vs A03 两文档援引通知称已通过内部文档验收；D01 仅称按输入合并并注明 DRAFT；A05 仅称已合并 | 由独立复核确认 A02 实际状态并统一元数据；不得以通知代复核 | 登记为 G0-05；A01 不宣布 A02 通过 |
| XT-03 | A03、D01、A05 | D01 引用的 A03 行号 1083/1263 在合并后为空行（10 处；实际符号在 1089–1090、1282）；设备门术语在 A03、D01、A05 归属与表述不同 | 改用章节/符号锚点；G0 联合核对设备门优先级/动作/未知与重建口径 | 登记为 G0-04/G0-15；A01 仅记录，不改 D01/A03/A05 |
| XT-04 | L01、L02、D01–D04、U01–U06、Q03、X01–X05、Q04、F02、G0 | L01/L02 未合入，B1 未生成；远程有未合入 WIP 分支线索 | 何时以哪个合并 SHA 触发 B1；共享边界复评范围 | 保持 `BLOCKED`/`NOT_GENERATED`；触发后重开 A01 |
| XT-05 | A02、A04、S01、Q04 | 唯一联网模块扫描断言未定位（GAP-012）；CI 只跑 Linux；`UNCONFIRMED` 35 条与 15 GAP | 是否补 Linux 扫描/文档修订；Android 最终 APK 独立审计 | 登记为 G0-08/G0-13；A01 不扫全仓、不宣称通过 |
| XT-06 | A01、A05、A02 | 共享任务表状态/负责人/PR/证据/复核人列仍为空或“未开始”；基线列仍写 B0 | 由总指挥在独立复核后统一更新共享登记与阶段门结论 | A01 未改共享 CSV/计划/依赖；见 `G0-GAPS.md` |
| XT-07 | F02、M01/A03 | MD-05/06/07 的“只读 vs 拒绝”A/B 待裁定；F02-2 未生成；F01 向量依赖 GAP-015 | 由 A03/M01 负责人裁定唯一 disposition；F02-2/F01-2B 再生成 | 登记为 G0-12；A01 不代裁定 |
| XT-08 | A04、R01–R03、G0 | Android 工程/工具链/构建/CI 隔离/离线签名/SBOM 均未开始；A04 文档仍 DRAFT | 何时授权 A04-2A/2B/2C 与 R 系列；G0 是否等待 02-after 前置 | 登记为 G0-09；按批次限制未执行 02-after |

### 9.3 交接

- 本登记与 `BASELINE.md`、`G0-GAPS.md` 一并构成 A01 R1 交付；建议状态 `PENDING INDEPENDENT REVIEW`。
- 独立复核成员由总指挥指派；复核后由 A01 负责人逐项核实、修复可修复项、更新本文件/`TEAM-REPORT.md` 并重建同路径交付包；未能修复项如实保留。
- 本文件不宣布 G0 通过，不进入下一批任务。

**PENDING INDEPENDENT REVIEW**
