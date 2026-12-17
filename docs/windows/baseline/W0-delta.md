# Forest Windows · WP01 开工基线与变更记录

2026-12-17 · Phase 0 · Windows 监制复核补记版 · 待提交与合入
建议分支 `windows/wp01`，本卡唯一拟提交路径 `docs/windows/baseline/W0-delta.md`。  
W0 = `f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b`；实施点 = `70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0`。

**结论**　W0 至实施点共七个提交，新增六份规划和威胁文档，未见 Linux 运行代码、共享依赖、测试、CI 配置或发布链变化。保留 W0 为历史基线。Windows 可与 Android 并行准备。本稿尚未合入，WP01 未登记为已验收，G0 未通过。

**证据范围**　包工头提交的 93 行原稿 SHA-256 为 `da9625195cb1f7a4bb4cd730ee7fc9da92bbdf3208126ef8e50df437d8d5ff75`。第 1.1 节及跨端进展由 Windows 监制据 GitHub 补记。原稿摘要仅识别复核输入。最终 PR 仍须验证实际变更路径、基点与候选文件摘要。

## 1　固定输入与新增文件

|用途|完整提交|说明|
|---|---|---|
|Windows 规划 W0|[f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b](https://github.com/JasonL111/Forest/tree/f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b)|历史基线；所有结论限于该快照及本次核对记录|
|上次 Windows 规划合入点 #62|[a441124337d74081668ee9ec32043e35714fd0913ed80c7ab6ffb5dc2b648f5c](https://github.com/JasonL111/Forest/tree/a441124337d74081668ee9ec32043e35714fd0913ed80c7ab6ffb5dc2b648f5c)|#62 合并点|
|Android 交接原件 A02-R1|[b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8](https://github.com/JasonL111/Forest/tree/b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8)|#64 头提交，Android 固定交接版本|
|本次主线核对点 #64|[70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0](https://github.com/JasonL111/Forest/tree/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|#64 合并点，本次实施点|

[W0 → 实施点](https://github.com/JasonL111/Forest/compare/f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0) · [#62 → 实施点](https://github.com/JasonL111/Forest/compare/a441124337d74081668ee9ec32043e35714fd0913ed80c7ab6ffb5dc2b648f5c...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)

W0 至实施点前进 7 个提交，落后 0。#62 至实施点前进 2 个提交，落后 0，仅增加下表前两项。Android 固定交接提交与 #64 合并点的文件树一致。

|新增文件|归属|当前工作区|
|---|---|---|
|[android/planning/threat/SECURITY-PARITY.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/android/planning/threat/SECURITY-PARITY.md)|#64|可读；内容为 Android A02 安全对等基线，状态见 §3|
|[android/planning/threat/THREAT-MODEL.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/android/planning/threat/THREAT-MODEL.md)|#64|可读；内容为 Android A02 威胁模型，状态见 §3|
|[docs/windows/Forest-Windows-Dispatch-v0.1.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/windows/Forest-Windows-Dispatch-v0.1.md)|#62|可读；Windows 派工与审查输入|
|[docs/windows/Forest-Windows-Handoff-v0.1.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/windows/Forest-Windows-Handoff-v0.1.md)|#62|可读；Linux 核验与跨端交接记录|
|[docs/windows/Forest-Windows-Plan-v0.1.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/windows/Forest-Windows-Plan-v0.1.md)|#62|可读；Windows 规划|
|[docs/windows/Forest-Windows-Tasks-v0.1.csv](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/windows/Forest-Windows-Tasks-v0.1.csv)|#62|可读；61 张任务卡登记表|

**清单复验**　GitHub compare 返回的变更类型均为 added。将上表路径逐一与实际清单比较，六项相同。另在内存中模拟漏列一项及额外混入共享文件 `src/forest/vaultcrypt.py`，两种偏差均被识别。

**任务影响（本次比较）**　六文件均为规划/威胁文档：#62 四份更新 Windows 规划、交接、任务表与派工输入，仍是 WP02–04、WF01–02、WD01 等 P0 下游的输入；#64 两份为 Android A02 文档，仅用于威胁矩阵、质量证据和跨端对照，不能据此判定 Android 实现或设备验收通过。净树记录未触及 Linux 运行代码、共享依赖、测试、CI 或发布链；若发现漏列共享变更，暂停相应下游并撤回旧证据。

### 1.1　提交级核对与 CI 证据

[全区间](https://github.com/JasonL111/Forest/compare/f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0) ahead_by=7，behind_by=0。下表由旧到新，每个链接以紧邻上一行的提交为基准，首行基准为 W0。各段 ahead_by=1、behind_by=0。独立读取各提交文件清单，并按比较接口核对新增类型。

|提交及比较|相对前一节点的树变化|核查结果|
|---|---|---|
|[107cb416c33b](https://github.com/JasonL111/Forest/compare/f348a4e29b39a1f04a0465dd6e47fc77a2c122e195c48db69a2059288e5e578b...107cb416c33b5e868ec9c65c3db027d908f0d44008e02d2e0a31e4574587e647)|新增 `docs/windows/Forest-Windows-Handoff-v0.1.md`|#62 交接记录|
|[0608226c1fd3](https://github.com/JasonL111/Forest/compare/107cb416c33b5e868ec9c65c3db027d908f0d44008e02d2e0a31e4574587e647...0608226c1fd3a72374c0c2d2d60a42773d9b871a910ea41f63af820510972d3d)|新增 `docs/windows/Forest-Windows-Tasks-v0.1.csv`|#62 任务表|
|[ac3950933375](https://github.com/JasonL111/Forest/compare/0608226c1fd3a72374c0c2d2d60a42773d9b871a910ea41f63af820510972d3d...ac39509333751a39d70eb2db7dc25de944bb5b14ed9eb1f1b8923bad76174ac0)|新增 `docs/windows/Forest-Windows-Dispatch-v0.1.md`|#62 派工手册|
|[68be5bdf7652](https://github.com/JasonL111/Forest/compare/ac39509333751a39d70eb2db7dc25de944bb5b14ed9eb1f1b8923bad76174ac0...68be5bdf76528b564bcf6a795d0b17281fdb12a2c208fba81949b0c45a13f714)|新增 `docs/windows/Forest-Windows-Plan-v0.1.md`|#62 计划，PR 头提交|
|[a441124337d7](https://github.com/JasonL111/Forest/compare/68be5bdf76528b564bcf6a795d0b17281fdb12a2c208fba81949b0c45a13f714...a441124337d74081668ee9ec32043e35714fd0913ed80c7ab6ffb5dc2b648f5c)|无额外差异|#62 合并点，较 W0 新增四份文档|
|[b4f7eb9ad2bd](https://github.com/JasonL111/Forest/compare/a441124337d74081668ee9ec32043e35714fd0913ed80c7ab6ffb5dc2b648f5c...b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8)|新增 `android/planning/threat/SECURITY-PARITY.md`、新增 `android/planning/threat/THREAT-MODEL.md`|#64 威胁模型与安全矩阵，PR 头提交|
|[70d81d2debb3](https://github.com/JasonL111/Forest/compare/b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|无额外差异|#64 合并点，较 #62 新增两份文档|

[#62](https://github.com/JasonL111/Forest/pull/62) 与 [#64](https://github.com/JasonL111/Forest/pull/64) 的目标均为 main，merged=true，PR 提交数分别为 4 和 1。两个头提交均可达，且各自与合并点的文件树一致。可见的七个节点与两组 PR 及合并记录吻合，未见额外改动、回退或共享代码变化。接口未直接提供父提交列表，未独立证明第一父链或服务器采用的合并选项。不得仅凭净差异推断历史。

### 1.2　持续集成

|对应提交|运行|结果|
|---|---|---|
|#62 头 68be5bdf|[tests 219](https://github.com/JasonL111/Forest/actions/runs/49971780326)|test 成功|
|#64 头 b4f7eb9a|[tests 222](https://github.com/JasonL111/Forest/actions/runs/49982958739)|test 成功|

上述两次运行返回的任务步骤均未列出跳过项，未逐条核查测试用例日志。W0、两个合并点及另三个 Windows 文档提交查询均为空。没有据此判断合并点上的 CI 成败，未执行 Windows 构建或设备验证。

## 2　Linux 依赖范围

监制核对了下表六个 PR 及 #62、#64 的 GitHub 元数据。八项均为 merged=true，目标均为 main，各合并提交与实施点比较均为 behind_by=0。#58 合并提交可达，满足 WP01 正例。合入关系不证明视觉或运行测试通过。

|PR|合并提交与实施点比较|接收范围|
|---|---|---|
|[#57](https://github.com/JasonL111/Forest/pull/57)|[bd21515cb0da](https://github.com/JasonL111/Forest/compare/bd21515cb0dad316ff475ee69667fb7bbf81e98ca54e90314f8dca3dfcd79807...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|L01 全产品 HIG 规则|
|[#58](https://github.com/JasonL111/Forest/pull/58)|[28a77dfc5167](https://github.com/JasonL111/Forest/compare/28a77dfc516759c1415fe86189bbb4e2a9811641c297fa32c15f69cdb6b29ca5...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|L01 导航、排版、焦点、选中状态|
|[#60](https://github.com/JasonL111/Forest/pull/60)|[8be908614413](https://github.com/JasonL111/Forest/compare/8be90861441310e8ee297a133945194912844d3d0e57e699a6ba2c7fe7580bb7...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|L01 窄窗、任务和联系人层级|
|[#55](https://github.com/JasonL111/Forest/pull/55)|[3dbda710583b](https://github.com/JasonL111/Forest/compare/3dbda710583bdd3c5e59d5de4bcc7920680d1dae6706e865f6c9fa58928cd5e7...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|L02 相关文本速记初版|
|[#56](https://github.com/JasonL111/Forest/pull/56)|[8fd1f07816d6](https://github.com/JasonL111/Forest/compare/8fd1f07816d6e26bd2f3919082739fdac1f3362185fb9f48fb070eb3e3336169...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|L02 相关混写和多人物核对|
|[#61](https://github.com/JasonL111/Forest/pull/61)|[b7a1e533c102](https://github.com/JasonL111/Forest/compare/b7a1e533c102833cdd2f608ffb41abf975f6571cb13becc3da0fb1b8ae2e8437...70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0)|文本建议逐条复核及写入说明，亦影响共享主题|

**L01　界面规则。** 据交接记录，#58 作者报告 offscreen 检查，#60 作者报告部分 GUI 和模型测试未完成；本轮未独立核查 #58 的测试命令/退出码、HIG 章节清单或截图复核，未取得 W0/实施点对应 CI 运行证明。静态 [theme.py](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/src/forest/gui/theme.py#L328) 的选中色（55–58）、字体与字号（134–199、564–568）、导航样式（341–350）、搜索框/表单/按钮/分段控件焦点（328、345、363、398、406、413、446、474–476、522、529）及速记页面样式（513–541）提供静态规则依据；`L328` 本身只是搜索框焦点，不能单独代表全部 L01。WD01 应覆盖锁定、今天、人物与编辑、导出与恢复四个样板；WD02、WD03、受影响 WU 和 WQ03 仍需 Windows 真机证据，尤其字体、高对比、选中状态、窄窗、键盘焦点、读屏和锁中断。若另有未列出的 L01 批次，按新 SHA 单独比对。

**L02　文本速记与语音边界。** 当前可审静态文件支持文本速记：`capture_page.py:440-447` 为 `QPlainTextEdit` 纯文本输入，`500-511` 限制 2000 字符；`llm/capture.py:80-89` 只接收文本并限制 2000 字符，`96-145` 构造文本 JSON 请求；[使用说明](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/USER-GUIDE.md#L112) 明确“只接受纯文本，不访问麦克风”；[开发说明](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/DEVELOPMENT.md#L196) 明确当前没有音频采集或音频依赖；[pyproject.toml](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/pyproject.toml#L11) 的 `dependencies = []` 未列音频包。所查实现中未见麦克风采集或转写入口。

**Gemma 预设不是语音证据。** `presets.py:25-40` 的 Gemma 4 12B QAT、Gemma 4 E4B QAT 仅是 GGUF 预设元数据（仓库、文件名、大小、SHA-256、上下文长度），没有音频、麦克风、权限或转写字段。仅有模型名称、PR 标题或截图不得把 L02 判为语音已合入；也不能据此断言其他分支没有语音工作。W0 至实施点无语音实现增量；若未来收到语音提交，须重查音频依赖、权限/授权、模型来源与许可、推理参数、录音到转写的数据流、日志、临时文件、锁定/取消、崩溃清理和真机测试。未核实项目不放行。

**#61 逐条语义与写入边界。** 据交接与静态源码，#61 以逐条校验取代早期整人拒绝语义：`llm/capture.py:219-255` 逐条 `parse`，捕获 `Rejected` 后带原因保留拒绝项并继续其余条目；`capture_page.py:338-359` 逐条列出未写入项，`371-391` 逐卡说明确认后的写入效果，`730-733` 说明暂不归档人数，`753-766` 对删除逐项确认后调用批量保存。边界是：整份模型回复结构不可读时 `llm/capture.py:136-138` 重试后抛 `InvalidResponse`，`capture_page.py:608-615` 仅把该人物卡标为失败并可重试，并非任何情况下整个人物都不会失败。`batch.py:103-105` 对加密库调用一次 `commit_notes(writes)`；`106-134` 对标准库使用目录排他锁、`.forest-capture.rollback` 回滚日志和逐文件原子替换/创建，不是单一原子多文件事务。上述仅为静态依据；capture 测试未运行，不能替代实机模型质量与写入失败验证。WX04 保留逐条核对语义，WX05 仍按 CSV 保持阻塞。

## 3　跨端讨论的效力与待决项

**A02 送审快照。** [THREAT-MODEL.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/android/planning/threat/THREAT-MODEL.md) 与 [SECURITY-PARITY.md](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/android/planning/threat/SECURITY-PARITY.md) 均标记 `DRAFT · NOT VERIFIED`：以上为送审时保留的标注，后续文档交接与复核见下文；所有未来 Android 验证为 `NOT_RUN`，Linux 测试仅 `TEST_PRESENT`，测试名存在不代表通过。当前统计为 65 条 SP、34 个 TC、15 条 GAP，Windows 对应潜在影响全部为 `UNKNOWN`。文档已合入，不能由此推断任一端实现已验收或 G0 已放行。

[Android 样本确认](https://github.com/JasonL111/Forest/issues/63#issuecomment-7795933005) · [固定版本交接](https://github.com/JasonL111/Forest/issues/63#issuecomment-7796035849) · [Windows 复核](https://github.com/JasonL111/Forest/issues/63#issuecomment-7796130150) · [工作目录说明](https://github.com/JasonL111/Forest/issues/63#issuecomment-7796321617) · [并行安排](https://github.com/JasonL111/Forest/issues/63#issuecomment-7796583983)

Android 监制已交接固定版本，Windows 侧完成跨端文档复核。Android 侧已下发 F02-1、D01-1，可与 A03 并行。目录或会话建成不代表交付。未新增 Windows 前置条件。

下表把样本约定、待裁决/待协调项和阻断/证据缺口分开列出。**所有样本约定均为暂定，尚待 Linux 确认与实际互测，不代表三端已冻结**；没有修改公共规范、签名流程或 Android 登记表。

|议题|分类|A02 / Windows 映射|当前约定、待决或阻断边界|
|---|---|---|---|
|XC-01|样本约定 + 待用户裁决|SP-001/002/005/006/007/010；GAP-001；TC-001/002/004/033；WF01（关联 WF03、WK01–03、WT01）|Linux 正式向量与私库向量分列。Linux 接受较宽 KDF 范围（8192–524288 KiB、1–6 轮、1–8 路），Android D-001 首版仅接收 RMVAULT1 v1 正式默认 262144 KiB/3 轮/4 路并拒绝其他组合（含更高参数）；Windows 首版是否只接收该默认组合**待用户裁决**。所查证据未覆盖私库真实默认 KDF 的直接测试；I/F/Q 验证未运行。|
|XC-02|样本约定 + 待产品/安全决策|SP-001；TC-001/033；WF01（关联 WF03、WK01–03）|先数原始 Unicode 码点，至少 12，再 NFC 和 UTF-8。10 个 ASCII 字母加 U+0065、U+0301 达 12，规范化后 11，仍过长度关；直接输入对应预组合形仅 11，拒绝。另测双方均达标、补充平面和首尾空格。不得宣称所有 NFC/NFD 等价输入必然同接受结果；最大口令长度与强度策略尚待决策。|
|XC-03|样本约定 + 待三端协调 + 阻断|SP-004/079；GAP-002/015；TC-008/009/033；WT05（关联 WQ01/02）|样本暂按 tar 成员 `mtime=0` 表示原时间不可恢复、无法区分纪元零；非零按秒单列，不可无损表示须报错；gzip 容器头时间与业务日期另检。**实现事实**：`vaultcrypt.pack` 对私库 `export_private` 的 reader 路径把 tar 成员 `info.mtime` 置 0，标准库 `export_library` 保留 `int(st_mtime)`；`gzip.compress(..., mtime=0)` 另将 gzip 容器头时间置 0；`import_library` 仅在 `m.mtime` 非零时恢复；Markdown/frontmatter 业务日期是内容数据，不是上述时间；已定位的时间恢复测试仅覆盖标准库。`_finish_export` 仅 `decrypt`+`_check_members`，未比对源快照/摘要/路径/长度/时间/排除项，`export_library(verify=False)` 可跳过读回；GAP-015 对 Android I05/G4 保持阻断，GAP-002 待关闭。三端时间语义未冻结；Windows `UNKNOWN`。|
|XC-04|样本约定；具体契约待协调裁决|SP-011；GAP-003；TC-003/034；WP03（关联 WC01、WU05）|提出不支持、超限与认证失败的独立提示，错口令与认证标签失败共用提示。Linux 源码区分 `NotAnExport`/`UnsupportedExport`/`WrongPassphraseOrDamaged` 及私库多类错误；CLI 已确认按类别显示不同文案与退出码，GUI 呈现未核实；GAP-003 开放，SP-011 仍 `UNVERIFIED`。**具体错误码与界面映射待 WP03/WC01 及三端确认**，不写成已冻结；若涉及公共规范变动按交接由用户决定。|
|XC-05|待三端协调 + 证据缺口|SP-009/028；TC-006/011；WP02（关联 WV03、WQ02、WV02）|改密不撤销历史副本；旧口令、旧整库备份、旧 `vault.meta`、旧导出仍可能解密旧内容。中断后只能重开完整旧版或新版，结果不明先复核，需披露旧备份风险及迁移路径。缺少实际中断与恢复证据，所查 Linux 证据未定位直接改密负例测试；不能宣称已验证。|
|XC-06|样本约定 + 待三端协调|SP-003/029/030/034；GAP-007/009/013；TC-013/014/033；WF02（关联 WT02、WV04、WQ01）|样本约定：整目录跳过计一个目录，文件与目录分列且不重复；范围外未枚举记未知，范围内不可读或范围不明判失败。该计数口径待 Linux 确认与互测。GAP-007：私库回收为认证索引虚拟映射，磁盘无 `.forest-trash/`，标准库才有物理目录；GAP-009：`.forest-*` 静默不计数；GAP-013：归档隐藏成员未显式拒绝。均未关闭；Windows `UNKNOWN`。|
|XC-07|样本约定 + 待三端协调 + 阻断|SP-032/033/050/051；GAP-013/014/015；TC-015/022/033；WF02（关联 WF04、WQ01、WQ06）|固定虚构业务日 2027-03-05。核对源、归档、恢复三份清单，保留 BOM、CRLF/LF、未知字段、注释及既有头像附件原字节；三份清单的具体字段、路径、长度、SHA-256、时间语义与排除项尚待样本规范，不能视为已冻结。GAP-013/014/015 未关闭；时间语义与 XC-03 联动。**WQ06 登记阻塞**，CSV 原因为“待 Android 可测版本”：Android 无可测构建时仅记录规格对照，三端互通声明保持阻塞，不得以 Windows 自测替代 Android 回读；WQ06 不跳 G5。|

## 4　证据层级、复验记录与后续工作

- **内部只读核查**　本轮由三路只读子核查分别检查基线、L01/L02、XC-01–07，均未写入文件、未操作 Git/联网、未自批。其中基线核查会话因权限层未能读取两份 Android 文件与 `pyproject.toml`，已如实记录；相关文件内容由包工头会话在授权清单内只读交叉核对。以上均为内部核对，不构成独立验收。
- **当前文件证据**　已只读核对 `AGENTS.md`、`docs/DEVELOPMENT.md`、`docs/USER-GUIDE.md`、`docs/SECURITY-MODEL.md`、四份 Windows 规划/交接/任务/派工文件、两份 Android 威胁文档、`src/forest/gui/theme.py`、`src/forest/gui/storage.py`、`src/forest/gui/capture_page.py`、`src/forest/llm/presets.py`、`src/forest/llm/capture.py`、`src/forest/vault/batch.py` 与 `pyproject.toml`。六份新增文件当前均可读，内容与引用仅在已读范围内核对；提交来源见第 1.1 节。
- **Git 与 CI**　包工头未运行 Git 或 CI。监制已核对远端历史与可见工作流，详见第 1 节。本地工作目录中的未跟踪文件仍须在提交前核查。
- **未执行项**　未运行 Linux pytest、桌面 GUI、模型质量/截图、Windows 构建、真机、读屏、设备或三端互测；未生成样本及摘要。`docs/DEVELOPMENT.md:198` 的 capture 测试命令未运行；`TEST_PRESENT` 不等于通过。A02 所有未来验证为 `NOT_RUN`。
- **后续复核**　提交前核对实际分支、基点、单文件范围和内容摘要。每次集成和 RC 前重新比较 W0、上次接收点与新 SHA；若漏列共享变更，暂停相应下游并撤回旧证据。仅 UI 改动重审 WD/WU/WQ03，仅音频改动重审 WX 与权限检查，共享存储、归档、依赖或发布链变化重跑受影响 WF/WQ 与候选验证；影响不明时停止发布。
- **后续工作**　WP01 独审、合入并登记后，方可由监制启动下一批；建议先并行 WP02 威胁矩阵、WP03 端口与错误码、WP04 依赖来源，随后 WF01 密码向量清单、WF02 无损样本与 WD01 四样板。每卡独立分支、文件范围和 PR，初始最多三名写入者，隔离不足时串行。本轮六卡均未据本稿派发。

[Windows 任务登记表](https://github.com/JasonL111/Forest/blob/70d81d2debb3b5db42e2bff03bf9df2eeed4715cdea2d34e01898efb65f7d6b0/docs/windows/Forest-Windows-Tasks-v0.1.csv) 共 61 卡，当前记录已验收 0，未开始 59，阻塞 WQ06、WX05，最早未过门 G0。任务表仍为规划版，WP01 登记状态仍为未开始；本稿未修改登记表，合入后再核对提交与证据。
