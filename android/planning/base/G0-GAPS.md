# Forest Android · Phase 0 · G0 缺口表（G0-GAPS）

- 任务：A01 基线与变更登记（P0）；唯一授权写入路径 `android/planning/base/`
- 交付轮次：R1 首轮 + R2 修正 + R2-1 状态同步（同路径重发；内部复核 R1 `CHANGES REQUIRED` → R2 修正并确认 PASS；R2-1 MINOR 已修正；外部独立复核未进行、待总负责人安排）
- 状态：**G0 未通过**；本表只登记缺口与所需决定，不宣布任何阶段门、安全验收或发布通过
- 配套文件：`BASELINE.md`（基线身份与 Linux 保证登记）、`CHANGE-REGISTER.md`（变更、所有权、B1、A05 增补建议）
- 日期：2026-12-18
- 结论口径：A01 核心交付物齐备，建议团队状态 `PENDING INDEPENDENT REVIEW`；**G0 与 G0-REVIEW 均保持阻塞**，阻塞项与解除条件见本表

## 1. 口径与判定规则

- G0 是 Phase 0 基线阶段门。按计划第 03 节，P0 退出标准为“G0 固定依据、威胁表、接口、样本、目录归属。B1 未到时只冻结未受影响部分”；计划第 07 节要求“只有在目标提交上可复跑、证据齐全且已合并才计入已验收”，且“A01–A04 也需后续实际产物，不以本规划抵扣”。
- 按 `dependencies.csv`，G0-REVIEW 的前置为：A01、A02 复核、A03-VERIFY、A04-2C 含 CI 隔离证据、F01-2B、F02-2、D01-REVIEW，并“核对 A05 增补”。这些任务中多数属于 `02-after` 批次，本批 A01 不执行、也不得提前实施。
- 分发单 README 同步注明：“A02 已合入仍需核实审查记录。A05 设备规划随 G0 复核。GAP-015 未冻结，I05/G4 继续阻断。禁止用合并或测试工作流成功替代阶段验收。”
- 本表状态只用 `BLOCKED`、`PENDING_EVIDENCE`、`PENDING INDEPENDENT REVIEW`、`OPEN_DECISION` 表达；不使用“已通过”。所有 Android 验证仍为 `NOT_RUN`，Linux 测试仅 `TEST_PRESENT`。
- “已合并”“PR 可合并”“CI run ID 存在”均不等于“已验收”或“安全证明”；独立复核人由总指挥指派，作者不得自批。

## 2. G0 退出条件对照

| G0 所需条件 | 当前事实（依据） | 证据等级 / 状态 | 对应缺口 |
|---|---|---|---|
| A01 基线与变更登记完成并独立复核 | R2 三文件已在交付包；正/负向检查已执行；施工成员 1 + 内部复核成员 1（review-a01，非作者）；内部复核 R1 `CHANGES REQUIRED`、R2 修正并确认通过（`REVIEW-R1.md`）；R2-1（状态同步）已修正；外部独立复核未进行、待总负责人安排 | 内部复核 R2 PASS；外部独立复核未进行；`PENDING INDEPENDENT REVIEW` | G0-17、G0-18 |
| 所有候选文档落到同一提交并核对输入差异 | 六 PR 与 A02 均已合入 HEAD `445a1d2…`；15 个候选文件（A02 2 + 六 PR 13）三处 blob 一致；但 PR 合并≠验收，D01/A03 行号引用漂移，跨 PR 依据多为摘要 | 已合入；内容/引用待合并后复核 | G0-03、G0-04、G0-14 |
| A02 独立复核 | 两份正文仍 `DRAFT · NOT VERIFIED`；A03 两文档援引通知称已通过内部文档验收，但无独立复核记录；D01/A05 仅称按输入/已合并；65 SP/34 TC/15 GAP/17 AS/15 TB 内部一致；35 SP 含 `UNCONFIRMED` | 文档存在；`BLOCKED`/`PENDING_EVIDENCE` | G0-03、G0-05、G0-07 |
| A03 接口契约 + A03-VERIFY | 26 契约、115 场景已合入但全 `NOT_RUN`；A03-3 未授权；A03-VERIFY 属 02-after 未执行 | `BLOCKED` | G0-03、G0-09、G0-12 |
| A04 构建逻辑 + A04-2C 含 CI 隔离证据 | 仅 `BUILD-PLAN.md`/`BUILD-ACCEPTANCE.md`；无工程/工具链/锁/缓存/CI/APK；A04-2A/2B/2C 未执行；无 CI 隔离证据 | `BLOCKED` | G0-09、G0-13 |
| F01 密码学向量 + F01-2B | 仅计划/用例文档；向量未生成未冻结；固定样本摘要/长度待填；GAP-015 保持阻断；F01-2B 属 02-after 未执行 | `BLOCKED` | G0-08、G0-09、G0-12 |
| F02 领域样本 + F02-2 | 仅 44 ID 设计（分组 11/9/4/4/5/11）；无文件树/二进制/摘要；MD-05/06/07 A/B 待裁定；F02-2 属 02-after 未执行 | `BLOCKED` | G0-09、G0-12 |
| D01 设计基础 + D01-REVIEW | 96 PV + 63 SUP 全 `NOT_RUN`；D01/G2 未通过；D01-2 未启动；HIG 未联网核对；D01-REVIEW 属 02-after 未执行；L01 未到 | `BLOCKED` | G0-01、G0-09、G0-12 |
| L01/L02 跟踪与 B1 | L01/L02 未合入，B1 未生成；共享任务表仍为阻塞；远程 WIP 分支未合入、未读取 | `BLOCKED`；B1 `NOT_GENERATED` | G0-01 |
| A05 增补登记与核对 | PR #72 三文件已合入；共享任务表/计划/依赖表无 A05 行；无负责人/独立复核人；31 DAM 全 `NOT_RUN`；支持清单 0 台 | `BLOCKED` / `OPEN_DECISION` | G0-02、G0-10、G0-16 |
| 目录归属与文件所有权 | 六 PR 文件归属与 15 个候选文件 blob 已核对一致；A05 缺任务归属；`.gitignore` 有范围外修改 | 部分完成；待裁决 | G0-02、G0-14、G0-16 |
| G0-REVIEW 独立阶段审查 | 属 02-after，尚未启动；前置多数未完成；A05 增补尚未可核对 | `BLOCKED` | G0-09 |
| 三端协调与安全差异关闭 | GAP-001/003/013/015 等未关闭；Windows 全部 `UNKNOWN`；GAP-015/XC-03 阻断 I05/G4 | `BLOCKED` | G0-08 |

## 3. G0 缺口总表（G0-01–G0-18）

| ID | 类别 | 缺口/事实 | 依据（路径/提交/命令） | 影响任务 / 阶段门 | 所需决定 / 解除条件 | 责任角色 | 状态 |
|---|---|---|---|---|---|---|---|
| G0-01 | B1 / L01 / L02 | L01/L02 未合入 main，B1 未生成；只能冻结未受影响部分 | `git log --first-parent B0..HEAD` 无 L01/L02 合并；`git diff --name-status B0 HEAD -- src tests` 为空；任务表 L01/L02 为阻塞；`CHANGE-REGISTER.md` §6 | L01、L02；D01–D04、U01–U06、Q03；X01–X05、Q04；F02（若协议变）；G0 冻结范围 | 出现实际 L01/L02 合并 SHA 与差异后，由 A01 生成 B1，重算影响 ID、重开安全门；在此之前保持阻塞，不以 WIP/截图代替 | 总指挥 + Linux 维护者/集成 | `BLOCKED` |
| G0-02 | A05 登记 | A05 文档已合入，但共享任务表/计划任务表/依赖表无 A05 行；无负责人/复核人；G0-REVIEW 已写“核对 A05 增补”；分发单注“A05 设备规划随 G0 复核” | 三份 `android/planning/device/` 文档自述“任务 CSV 尚未登记”；任务表/计划 §06 无 A05；`dependencies.csv` G0-REVIEW 行；`CHANGE-REGISTER.md` §7 | A05；G0-REVIEW；S01–S04、Q04、Q05、X01；共享登记 | 总指挥决定新增 A05 行/计划行/依赖与 G0 必过或延后；指派负责人与独立复核人；不改共享 CSV 的 A01 只提供建议 | 总指挥 + 共享登记所有者 | `OPEN_DECISION` |
| G0-03 | 验收状态 | 六 PR 与 A02 虽合入，但全部自述草案/待独立复核；#66/#67/#68 合并消息为 `checkpoint [review pending]`；refs.json 对 #72/#77/#78 标 `draft=true`；无独立复核记录 | 各文件状态头；`git show -s --format=%b <merge>`；refs.json；`CHANGE-REGISTER.md` §3、§4 | A02、A03、A04、F01、F02、D01、A05；G0/G0-REVIEW | 为每项指派非作者独立复核，留存范围/证据/意见/签核；更新状态元数据；不得以合并/CI/作者自检代替 | 总指挥 + 独立复核人 | `BLOCKED` |
| G0-04 | 跨 PR 集成 | 合并后的跨文档一致性未经作者实读核对：D01 两文共 10 处引用“A03 第 1083、1263 行”（`DESIGN-FOUNDATION.md` 4、`SCREEN-STUDIES.md` 6），合并后为空行；`DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 实际在 1089–1090、1282 行（另 1102 叙述）；A03 自述 R3/R4 仅据卡内摘要；F01/F02/A04 自述未纳入其他 Worktree 成果 | `grep -rn '1083、1263' android/design/foundation/`；`sed -n '1083p;1263p' android/contracts/CONTRACTS.md`；`grep -n 'DEVICE_POLICY_COVERED\|DEVICE_WRITE_BLOCKED' android/contracts/CONTRACTS.md`；各 PR 文档范围声明 | A03、D01、A05、F01、F02、A04；G0 | 以章节/符号锚点复核合并后文本；核对设备门/导出/错误/时间语义与交叉引用；记录复核结果与修正（如需要由所有者修订） | 总指挥 + A03/D01/A05 等所有者 | `PENDING_EVIDENCE` |
| G0-05 | A02 状态 | A02 正文标 `DRAFT · NOT VERIFIED`、A02 未完成、G0 未通过；**仅 A03 两文档**援引补充通知/监制通知称 A02 已通过 Android 内部文档验收并合并（`CONTRACTS.md:6`、`CONTRACT-CASES.md:4`）；D01 两文仅称“按任务输入合并”并注明正文 DRAFT（`DESIGN-FOUNDATION.md:10`、`SCREEN-STUDIES.md:11`）；A05 三文档仅称“已合并 A02 两份文档”；独立复核记录缺失；分发单注“A02 已合入仍需核实审查记录” | A02 两份状态头；A03/D01/A05 依据段；`BASELINE.md` §6；`CHANGE-REGISTER.md` §4 | A02 及全部 SP/TC/GAP 下游；G0 | 由独立复核确认 A02 实际状态与范围；统一状态元数据；不得以通知代替复核；未关闭项保持原状 | 总指挥 + A02 独立复核人 | `BLOCKED` |
| G0-06 | 共享登记陈旧 | 任务表 A01–D01 状态“未开始”、基线列 `B0`、PR/证据/负责人/复核人多空；L01/L02 阻塞；无 A05；计划 P0 退出未含 A05；依赖表未含 A05 任务行；本批不授权 A01 修改 | `docs/android/Forest-Android-Tasks-v0.1.csv`；计划 §03/§06/§07；`dependencies.csv` | 全部任务；G0；共享登记 | 独立复核后由总指挥/登记所有者统一更新状态、基线、PR、证据、负责人、复核人、A05；A01 不越权改共享文件 | 总指挥 + 共享登记所有者 | `PENDING_EVIDENCE` |
| G0-07 | 证据等级 | 无实际运行验证：Linux 32 个测试文件/634 个测试函数仅 `TEST_PRESENT`；A02 的 `相关测试名称` 字段 268 处/151 唯一、全文 371 处/152 唯一，均存在但未运行；A01 环境无 pytest/PySide6；无 JDK/Kotlin/Gradle/Android SDK/设备/实验室证据；A02 34 TC 全 `NOT_RUN`、35 SP 含 `UNCONFIRMED`、15 GAP 未关闭；A03/A04/F01/F02/D01/A05 全部 `NOT_RUN` | `TEST-RESULTS.md`；A02 统计；环境只读检查 | 全部 SP/TC；A02/A03/A04/F01/F02/D01/A05；G0/G1/G5 | 在获授权环境执行 Linux 测试、A03-VERIFY、A04-2C、F01-2B、F02-2、D01-REVIEW 与真机/实验室矩阵；记录通过/失败/跳过；`TEST_PRESENT` 不得升级为通过 | 总指挥 + 各任务执行/复核 | `BLOCKED` |
| G0-08 | 安全差异 / 时间语义 | GAP-015（私库/标准库 tar mtime、gzip 头时间、业务日期）未冻结，阻断 I05/G4；GAP-001/003/013 等未关闭；XC-01–XC-07 的 Windows 状态全为 `UNKNOWN`；D-002 成功谓词与错误枚举/隐藏成员口径未冻结 | A02 `SECURITY-PARITY.md` §8、§9；A03 §12；D01/F01 时间相关段；`BASELINE.md` §6 | I01/I02/I05、K01/F01、A03、M01/M04、Q01/Q04、G3/G4/G5 | 三端冻结时间/格式/排除/KDF/错误/隐藏成员规则；Android 实现与负例；Linux/Windows 记录差异；独立复核；GAP 关闭前不得宣称导出成功 | 总指挥 + 三端协调人 + Linux 维护者 + Windows 所有者 | `BLOCKED` |
| G0-09 | G0 前置未执行 | `dependencies.csv` 的 G0-REVIEW 要求 A03-VERIFY、A04-2C（含 CI 隔离证据）、F01-2B、F02-2、D01-REVIEW；均属 02-after，本批禁止提前实施，当前均未执行；A04 无工程/构建，A03 无 Kotlin，F01/F02 无生成物，D01 无 D01-2/评审 | `dependencies.csv` 的 G0-REVIEW 行及 A03-VERIFY/D01-REVIEW/A04-2C/F01-2B/F02-2 行；各任务状态；`CHANGE-REGISTER.md` §3 | G0-REVIEW、G0；A03/A04/F01/F02/D01 | 总指挥在 01-ready 复核后决定 02-after 调度；完成前置或明确重定 G0 范围并记录；未完成前 G0 不通过 | 总指挥 | `BLOCKED` |
| G0-10 | A05 外部证据与裁定 | 支持清单 0 台；无管理员/实验室启动链/SELinux/FBE/安全锁屏/补丁/备份迁移/崩溃/IME/原子原语/低内存性能证据；`EXT-01`–`EXT-07` 仅监制二手登记且 `EXT-05` 未固定提交；无独立签核；受控恢复不得宣称可用；ISOLATION-ARCHITECTURE §7（7 项）与 DEVICE-REQUIREMENTS §6（8 项，主题重叠）待裁定 | 三份 A05 文档（`DEVICE-REQUIREMENTS.md` §8、`ISOLATION-ARCHITECTURE.md` §7、`DEVICE-ACCEPTANCE-MATRIX.md` §5）；`CHANGE-REGISTER.md` §7 | A05；S01–S04、Q04、Q05、X01；G0/G1/G5 | 补齐 7+8 项监制决定；外部资料固定版本/提交与独立核验；支持清单/角色/实验室证据；受控恢复另行批准；未验证设备不得列入支持 | 总指挥 + 监制 + 实验室 + 独立复核人 | `BLOCKED` |
| G0-11 | A02 覆盖观察 | A02 有 AS-009（搜索索引及历史），但 65 SP 中无独立“内存搜索/查询不持久化”主目标；A03 已用 C-M02/C-S03 补契约并建议后续登记；A02 未修改 | A02 `THREAT-MODEL.md` AS-009；`SECURITY-PARITY.md` SP 列表；A03 `CONTRACTS.md` §12.1；A03 `CONTRACT-CASES.md` 覆盖说明 | A02、M03、S03、U03；G0 追踪完整性 | A02 所有者决定新增 SP/TC 或在既有 SP/TC 明确覆盖并说明；不要把 A03 的补充当作 A02 已更新 | A02 所有者 + 总指挥 | `PENDING_EVIDENCE` |
| G0-12 | 候选内容冻结 | F02 44 ID 仅设计、无生成文件/摘要，MD-05/06/07 只读/拒绝 A/B 未裁定；F01 向量未生成未冻结、GAP-015 阻断、`FC-*` 引用未读 A03 原文；D01 96 PV+63 SUP 全未运行、D01-2 未启动、HIG 未读；A03 115 场景全 `NOT_RUN`；A05 31 DAM 全 `NOT_RUN`；A04 无构建 | 各候选文档状态/覆盖节；A01 计数核对 | F01、F02、D01、A03、A04、A05；G0/G2/G3/G4 | 裁定 F02 A/B；授权 F02-2 生成与 F01-2B 正式向量；D01-2/D01-REVIEW/D03/D04；A03-VERIFY；A04-2A/2B/2C；A05 证据；独立复核 | 各任务所有者 + 总指挥 | `BLOCKED` |
| G0-13 | CI 证据 | 仓库 CI 只有 Linux pytest（`.github/workflows/ci.yml`；skipped>0 即失败）与打包工作流；无 Android 构建/设备/安全 CI；refs.json 的 6 个 CI run ID 为外部元数据，未联网核验状态/日志/跳过项；A04-2C 的 CI 隔离证据尚未产生 | `.github/workflows/` 列表与 `ci.yml`；refs.json；`BASELINE.md` §1.3；`CHANGE-REGISTER.md` §3.1 | A04、R01、Q04、G0/G5 | 如需引用 CI，须提供可核验的运行/跳过记录；A04 CI 隔离与最终 APK 审计另行取得；不得用 Linux CI 绿灯证明 Android 安全 | 总指挥 + A04/Q04 | `PENDING_EVIDENCE` |
| G0-14 | 变基与复现 | B0（Linux 锚点）、P-plan（规划基线）、HEAD（交付快照）、A02（审查基线）、六 PR 各不相同；任务表基线列统一写 B0；refs 声明 base 与实际分支点不一致（#66/#67/#68 实际自 `70d81d2`）；任务卡包本体未随目录下发 | `BASELINE.md` §2；`CHANGE-REGISTER.md` §3.3、§8；`baseline-spec` 核对结果 | 全部任务；G0 冻结与复现 | 每项证据绑定确切提交+文件 SHA；共享登记更新基线列；修正或注明 refs base；保留 A01 正向/负向复现触发；任何输入替换触发复核 | 总指挥 + A01 | `PENDING_EVIDENCE` |
| G0-15 | 设备门术语一致性 | **A03 两文档定义并使用** `APPROVED_LOCAL_STATE`（9 处）、`WRITE_BLOCK`（52 处）、`SAFETY_COVER_AND_REVOKE`（21 处），三者合计 82 处（`CONTRACTS.md` 63、`CONTRACT-CASES.md` 19）；并定义四个设备门枚举 `DEVICE_POLICY_COVERED`（4 处）、`DEVICE_WRITE_BLOCKED`（4 处）、`DEVICE_NOT_ADMITTED`（32 处）、`DEVICE_POLICY_BLOCKED`（29 处），四者合计 69 处（`CONTRACTS.md` 61、`CONTRACT-CASES.md` 8）；七者合计 151 处（`CONTRACTS.md` 124、`CONTRACT-CASES.md` 27）。**A05 三文档中这 7 个标识符均 0 次出现**（A05 另含 `DEVICE_BLOCKER` 49 处=26+5+18；`CONTRACTS.md` 含 2 处；不以通配声称 0），使用 `DAM-022`–`DAM-031` 与“未通过准入/未验证/已失格环境不得新增库、导入、普通写入”“已知失陷/关键保护失败/关键安全条件无可信依据时不索取口令、不解密、不导出”等概念表述；**D01 两文**定义“此设备暂不支持写入”写入受限屏态并引用 A03 的 `DEVICE_POLICY_COVERED`/`DEVICE_WRITE_BLOCKED` 语义：`DESIGN-FOUNDATION.md` 12 行/22 处（8+14）、`SCREEN-STUDIES.md` 17 行/31 处（10+21），合计 29 行/53 处。合并后未共同核对状态机、优先级与文案；D01 引用的 A03 行号已漂移 | A03 `CONTRACTS.md` C-U01/C-U02/C-U05、§12；A05 三文档；D01 `DESIGN-FOUNDATION.md`/`SCREEN-STUDIES.md`；变更登记 §3.2、§7.2 | A03、D01、A05；S01–S03、I03/I05、U01/U05、Q04 | G0 独立核对联合映射：`SAFETY_COVER_AND_REVOKE` 优先于 `WRITE_BLOCK`、写前/写后结果、未知/锁/重建一致、动作边界（新建/导入/写入/改密/发布/解密/导出/浏览/迁移）、首次恢复与选择器往返、无障碍与双语文案；改用稳定章节/符号锚点；不一致处由所有者修订 | 总指挥 + A03/D01/A05 所有者 + Q04 | `PENDING_EVIDENCE` |
| G0-16 | 跨团队/范围外改动 | `.gitignore` 在 `f348a4e` 被追加 `opencode.json*`，不属规划/PR/A01；`docs/windows/` 5 份文档在基线内但不在本批范围、Windows 全 `UNKNOWN`；共享 CSV/计划/依赖需总指挥更新；跨团队问题 XT-01–XT-08 待汇总 | `git diff B0 HEAD -- .gitignore`；`B0..HEAD` 差异；`scratch/CROSS-TEAM-ISSUES.md` | G0；共享登记；Windows 协调 | 总指挥确认 `.gitignore` 保留/回退并将 Windows 保持 `UNKNOWN`；统一处理跨团队问题与共享登记更新 | 总指挥 | `OPEN_DECISION` |
| G0-17 | 独立复核与触发机制 | A01 施工成员 1（负责人）+ 内部复核成员 1（review-a01，非作者）；内部复核 R1 结论 `CHANGES REQUIRED`（无 BLOCKER/MAJOR；2 MINOR + 5 NIT，F1–F7），R2 逐项修正并确认 PASS（R1 `CHANGES REQUIRED` 已解除）；另发现 R2-1 MINOR（R2 复核状态表述未同步），已在 R2-1 修正；正向检查 140/140（交付前快照）与 141/141（加入 A01 三文件后；第 141 项严格检查），4 组负向对照（替换输入、缺测试名、缺 SP、缺源码路径）均按预期触发失败；这些是文档/Git 不变量，**不是运行测试**；外部独立复核未进行、待总负责人安排；触发矩阵尚未被总指挥采纳为门禁流程 | `TEST-RESULTS.md`；`BASELINE.md` §7.3；`TEAM-REPORT.md`；`review/REVIEW-R1.md` | A01、G0 | 由总负责人安排外部独立复核（内部复核 R1/R2 已完成）；采纳输入替换/缺测/L01-L02 合入/A05 登记等触发条件；外部复核后修正并重建 | 总指挥 + 外部独立复核人 | `BLOCKED` |
| G0-18 | A01 交付自身限制 | A01 交付为 R2 三文件（R2-1 状态同步后同路径重发）；施工成员 1 + 内部复核成员 1（review-a01）；内部复核 R1 `CHANGES REQUIRED`、R2 修正并确认 PASS，R2-1 已修正；B1 未生成；Linux 测试未运行；A05 共享 CSV 未修改；未执行 02-after；未产生代码/构建/设备证据；外部独立复核未进行、待总负责人安排 | `DELIVERY.md`、`TEST-RESULTS.md`、`TEAM-REPORT.md` | A01；G0 | 外部独立复核确认 A01 完成度与限制；不把 A01 文档完成或内部复核当作 G0 通过；外部复核后更新状态 | 总指挥 + 外部独立复核人 | `PENDING INDEPENDENT REVIEW` |

## 4. 关键缺口说明与最小复现

### 4.1 G0-01 B1 未生成

- 最小复现：`git -C "$REPO" -c safe.directory="$REPO" log --first-parent --oneline b7a1e53…HEAD` 仅见规划/A02/六 PR 合并；`git -C "$REPO" -c safe.directory="$REPO" diff --name-status b7a1e53… HEAD -- src tests` 为空。
- 结论：没有 L01/L02 实际合入差异；B1 不能生成。远程未合入 HIG/语音 WIP 分支只作线索，不构成证据。
- 影响：D01–D04、U01–U06、Q03、X01–X05、Q04、F02（若协议变化）及任何依赖 B1 的共享边界复核。

### 4.2 G0-02 / G0-10 A05 登记与证据

- 最小复现：`grep -nE '^(A05|G0-REVIEW),' docs/android/Forest-Android-Tasks-v0.1.csv dependencies.csv` 仅命中 G0-REVIEW（任务表无 A05）；三份 A05 文档状态头均写“任务 CSV 尚未登记”。
- A05 的 31 行 DAM 全为 `NOT_RUN`；支持清单 0 台；外部资料只有二手登记；受控恢复不可宣称可用。
- 所需决定：可按 `CHANGE-REGISTER.md` §7 建议新增 A05 任务/计划/依赖并指派复核；或由总指挥明确其 G0 处理方式（纳入/延后）。

### 4.3 G0-03 / G0-05 合并、通知与验收状态

- 最小复现：`git show -s --format='%H %s%n%b' 37465ea 6888e7a 328735e` 的合并消息含 `checkpoint [review pending]`；A02 与六 PR 文档状态头为 `DRAFT`/`PENDING INDEPENDENT REVIEW`；仓库内无独立复核签核记录。
- A02 状态表述精确归属：仅 A03 两文档援引补充通知/监制通知（`CONTRACTS.md:6`、`CONTRACT-CASES.md:4`）；D01 两文仅称按任务输入合并并注明正文 DRAFT（`DESIGN-FOUNDATION.md:10`、`SCREEN-STUDIES.md:11`）；A05 三文档仅称已合并 A02 两份文档。
- A02 `THREAT-MODEL.md` 的 15 条信任边界 TB-001–TB-015 全部为 `UNVERIFIED`，责任人字段待总指挥指定；AS-017/TB-015 的构建/发布供应链资产尚无实现证据。
- 结论：即使 GitHub 允许合并、refs.json 提供 CI run ID，也不等于独立审查或安全验收；G0 不通过。

### 4.4 G0-04 行号漂移与跨文档引用

- 最小复现：`sed -n '1083p;1263p' android/contracts/CONTRACTS.md` 两行为空；`grep -n 'DEVICE_POLICY_COVERED\|DEVICE_WRITE_BLOCKED' android/contracts/CONTRACTS.md` 实际在 1089、1090、1282 行（另 1102 行为叙述）；`grep -rc '1083、1263' android/design/foundation/`：`DESIGN-FOUNDATION.md` 4 处、`SCREEN-STUDIES.md` 6 处，共 10 处。
- 结论：合并后引用应使用章节/符号锚点；G0 须复核设备门/导出状态在各文档的一致性。

### 4.5 G0-07 证据等级

- A01 环境：Python 3.13.5、Git 2.47.3（sha256 对象格式）、Node 24.24.0、cryptography 43.0.0；缺 pytest、PySide6、JDK/Kotlin/Gradle/Android SDK、zip/unzip、图像/CJK 渲染工具；未联网。
- 仓库存在 32 个测试文件、634 个测试函数；A02 的 `相关测试名称` 字段 268/151、全文 371/152、THREAT-MODEL 67/51 的唯一测试名均存在；A01 未运行 Linux pytest；Android 无工程/构建/设备证据。
- `TEST_PRESENT` 只证明测试名存在；本表所有安全项不得据此升级为通过。

### 4.6 G0-09 / G0-13 02-after 与 CI

- 依赖表 G0-REVIEW 要求 A03-VERIFY、A04-2C 含 CI 隔离证据、F01-2B、F02-2、D01-REVIEW，均未执行；A03-3/A04-2A/2B/2C/F01-2A/F02-2/D01-2 属后续批次。本批不得提前实施。
- 仓库仅有 Linux pytest/打包 CI；没有 Android 构建/CI 隔离/最终 APK 证据。refs.json 的 CI run ID 未被本团队联网核验。

## 5. A05 增补建议（G0 视角）

详见 `CHANGE-REGISTER.md` §7；G0 需处理的最小集合：

1. 在共享任务表新增 A05 行（P0、独占目录 `planning/device`、交付与拒收、状态待独立复核、负责人/复核人待指派、基线/PR/证据/阻塞），A01 不自行改表。
2. 在计划第 06 节任务表与第 03 节 P0 退出/G0 输入补列 A05；由总指挥明确 A05 是否 G0 必过。
3. 在依赖表新增 A05 行；将 A05 纳入 G0-REVIEW 前置（该行已有“核对 A05 增补”），并评估 S01–S04/Q04/Q05/X01 的输入依赖。
4. 补齐 7+8 项监制裁定、外部资料固定版本/提交与独立签核、支持清单/负责人/复核人；受控恢复另行批准。
5. 统一 A03/D01/A05 设备门状态与术语：A03 定义标识符；A05 使用 `DAM-022`–`DAM-031`/概念表述；D01 定义写入受限屏态；核对写限制/安全失败优先级、结果分类、未知与重建行为。
6. 任何情况下不得将 A05 的合并或草案当作“设备已准入/已支持/受控恢复可用”。

## 6. 反例与复核触发（G0 门禁建议）

以下情况发生时，不得放行 G0，应触发复核并更新本表：

| 触发 | 必须动作 |
|---|---|
| 任一输入文件/PR 文件/基线提交被替换或改写 | 重算 SHA/所有权/引用；重开 A01 复核与受影响任务 |
| 候选文件数/首父新增文件与登记不符 | 重算归属与文件列表；复核合并与交付 |
| 59 行登记的路径/符号在指定文件不可定位或与 A02 路径集合不一致 | 修正登记并复核全部受影响下游 |
| 引用测试名消失、测试未运行/被跳过、源码路径缺失 | 对应 SP/TC 保持 `NOT_RUN`/`PENDING_EVIDENCE`；不得写通过 |
| A02 SP/TC/GAP/AS/TB 计数或映射变化 | 重算覆盖与下游映射；A02 所有者/独立复核确认 |
| L01/L02 或 Linux 其他改动合入 | 生成 B1，重开共享边界与受影响安全门 |
| GAP-015 时间语义、GAP-001 KDF、GAP-013 隐藏成员等未冻结/未关闭 | I01/F01/I05/G4 保持阻断 |
| A02/PR 状态被改为“已验收”却无独立复核记录 | 不承认；保留 G0-03/G0-05 |
| A05 未登记/未指派/无独立复核 | G0-02/G0-10 保持阻塞 |
| 以 PR 可合并、CI 绿灯、作者自检、文档合并或截图描述替代安全证据 | 退回；不计入验收 |
| 跨文档依赖卡内摘要/行号而非合并后文本 | 重核受影响状态与引用；改用章节/符号锚点 |
| 02-after 前置未完成（A03-VERIFY/A04-2C/F01-2B/F02-2/D01-REVIEW） | G0-REVIEW 及 G0 保持阻塞 |

## 7. G0 结论与建议

- **G0 结论：未通过。** 依据：核心候选文档尚待独立复核与内容冻结；A03-VERIFY、A04-2C、F01-2B、F02-2、D01-REVIEW 未执行；L01/L02 未合入、B1 未生成；A05 未登记；A02 状态未统一；大量 `NOT_RUN`/`TEST_PRESENT`/`UNCONFIRMED`；GAP-015 等阻断开放；G0-REVIEW 未启动。
- **A01 建议的团队状态：`PENDING INDEPENDENT REVIEW`。** A01 的任务卡核心交付物（`BASELINE.md`、`CHANGE-REGISTER.md`、`G0-GAPS.md`）已在唯一授权路径完成（R2 三文件；施工成员 1 + 内部复核成员 1；内部复核 R1 `CHANGES REQUIRED` → R2 修正并确认 PASS，R2-1 已修正），且不影响其他工位；外部独立复核未进行、待总负责人安排；L01/L02 的 B1 未生成属于已登记的条件性阻塞，不表示 A01 可代替 G0 放行。
- **最小下一步（总指挥决定）**：① 安排 A01 外部独立复核，并推进 A02/A03/D01/A05 等独立复核/外部审查；② 处理 A05 登记与监制裁定；③ 统一 A02 状态元数据与共享登记；④ 安排 02-after（A03-VERIFY、A04-2A/2B/2C、F01-2B、F02-2、D01-REVIEW）与三端时间语义冻结；⑤ 跟踪 L01/L02 实际合并以触发 B1；⑥ 满足后再启动 G0-REVIEW，且仍不得以阶段门通过替代安全审查与独立复核。
- 本表不宣布 G0 通过、不进入下一批；完整交付说明见 `DELIVERY.md`、`TEAM-REPORT.md`。

**PENDING INDEPENDENT REVIEW**
