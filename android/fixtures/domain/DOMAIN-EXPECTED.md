# Forest Android F02 领域虚构样本预期结果（DOMAIN-EXPECTED）

- 任务：F02-1（领域虚构样本与预期结果设计）· 仅设计，**未生成真实文件树、二进制或密码学向量**
- 状态：**DRAFT · NOT VERIFIED · PENDING INDEPENDENT REVIEW**
- 日期：2026-12-17
- 对应样本文件：`android/fixtures/domain/DOMAIN-FIXTURES.md`（同一稳定 ID；本文件不复制或另立原始字节）。
- 依据基线：B0 `docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv`，以及任务说明中已合并 A02 审查提交 `b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8` 对应的 `android/planning/threat/THREAT-MODEL.md`、`SECURITY-PARITY.md`。本轮未执行 Shell、Git、网络、配置修改、安装、构建或测试；提交哈希取自任务说明，未通过 Git 复核。
- 验证状态：所有 Linux 测试名称仅证明 `TEST_PRESENT`，**未运行、不表示通过**；所有场景结果本轮为 **`NOT_RUN`**，不构成 Android 批准、I05/G4 放行或独立审查结论。
- 本轮 F02-1 收口（依据 #67 与监制核对）：保留 44 个稳定 ID、已有预期与证据标签；新增 0.5 写入禁令/待裁定差异与非法 UTF-8/超限分离，明确搜索过滤与排名分列、XC-06/XC-07 口径和 F02-2 交接引用；不生成样本或摘要、不创建第三份文件。

## 0. 口径与使用规则

### 0.1 三类结论

- **`[静态推导]`**：依据已读 B0 Linux 源码直接得出；仍未运行测试。若本文件与未来实际运行结果不一致，先回报差异，不私改样本或 A02。
- **`[产品目标]`**：来自 Android 计划/A02 的必须继承或更严格要求；尚未实现，状态 `NOT_RUN`。不把目标写成现有 Linux 行为。
- **`[待确认]`**：契约、Android 实现边界、三端时间语义或错误/交互尚未冻结；停止点见各条，不自行假设接口。
- **`NOT_RUN`**：所有本轮场景均未执行；测试仅 `TEST_PRESENT`，不虚构运行、批准、截图、设备结果或摘要。

### 0.2 样本与预期双向对应

本文件对 `DOMAIN-FIXTURES.md` 的全部 44 个稳定 ID 逐一同 ID 列出：初态、动作、预期结果、拒收条件、Linux 文件与符号、关联 M01–M04/Q01 与 A02 条目。样本 ID 总表见本文件末尾；人工核对结果见交付说明。任何新增/删除/重命名样本须同步两份文件，禁止重名覆盖样本路径。文中 `F02-*-SRC`、`F02-EXCL-03-FILE/DIR` 等只是逻辑源库/子型名称，不是独立样本预期 ID；独立 ID 严格为两文末尾 44 个总表。

### 0.3 不虚构二进制与加密学证据

样本中的头像、附件、归档包与时间样本均为生成型；本轮没有实际生成的二进制，**不写任何虚构摘要或长度断言**。需要摘要/长度处写 `PENDING_F02_2`；F02-2 生成后另行记录实际长度与 SHA-256。正式参数密码学向量与交换包基准由 F01/Linux 负责，F02 不生成、不冒用；本轮全部相关场景 `NOT_RUN`。

### 0.4 A02 条目简称

- `SP-003` / `SP-004` / `SP-021` / `SP-023` / `SP-024` / `SP-025` / `SP-026` / `SP-027` / `SP-028` / `SP-030` / `SP-032` / `SP-033` / `SP-034` / `SP-050` / `SP-051` / `SP-052` / `SP-079` / `SP-080` / `SP-081` 等为 `SECURITY-PARITY.md` 的安全保障条目；`TC-007`/`TC-008`/`TC-011`/`TC-012`/`TC-013`/`TC-014`/`TC-015`/`TC-018`/`TC-022`/`TC-033` 为验证场景；`GAP-002`/`GAP-006`/`GAP-007`/`GAP-009`/`GAP-013`/`GAP-014`/`GAP-015` 为差异条目；`AS-005`/`AS-006`/`AS-007`/`AS-008`/`AS-009` 为资产条目。本文未重新命名或批准任何 A02 条目。
- F02-2 的最小生成/校验文件清单、需要的本地权限与无真实数据证明方案见 `DOMAIN-FIXTURES.md` 第 5 节；可生成清单与共享/隔离规则见同文件第 4 节。本轮不生成样本或摘要、不创建第三份文件。

### 0.5 写入禁令、待裁定差异与非法 UTF-8/超限分离

> 依据 #66 C-M01 收口：保留 BOM、换行、未知字段及未改动字节的要求不变。对以下结构损坏/歧义样本，Android 必须**禁止普通写入**（字段/正文/任务/往来/日期标记的 `set/save/commit/batch` 普通编辑路径一律不得成功）；Linux 静态可编辑行为只作现状基线，不构成 Android 通过答案。

| ID | Linux 静态基线（`[静态推导]`，仅现状） | Android 共同禁令（`[产品目标]`） | 待裁定候选 A：整项只读（`[待确认]`） | 待裁定候选 B：整项拒绝/隔离（`[待确认]`） |
|---|---|---|---|---|
| `F02-MD-05` | 复杂字段只读，`editable_note` 普通标量在 Linux 静态可改；`check.run` 仅 issue，roundtrip/field_rewrite 可能为 0 | 复杂结构文件禁止普通写入；不得把 `editable_note` 或任何字段当作可提交编辑；不得自动展开/重写 YAML | 可加载但整文档只读：读字段/正文可显示，所有普通写入返回只读错误，原字节保留 | 解析/加载阶段以封闭不支持/结构错误拒绝整项：不进入可编辑文档/普通库列表，原字节隔离保留、不删除 |
| `F02-MD-06` | 重复键第一行生效，改其他字段/首行时第二行保留；`check.run` 报 `duplicate_keys` issue | 重复键文件禁止普通写入；不得静默丢弃/改写第二行，不得以第一值为可提交编辑 | 可加载但整文档只读：显示只读状态，任何普通写入被拒绝，两行原文保留 | 解析/加载阶段以封闭歧义/结构错误拒绝整项：不进入可编辑文档，原字节隔离保留、不删除 |
| `F02-MD-07` | 未闭合：`problem="unclosed"`，`Library.load` 设只读原因，`save` 抛 `ReadOnlyError`，`Document.set` 抛 `NoFrontmatter`；`scan` 可列出只读原因 | 未闭合文件禁止普通写入；不得自动补 `---`、截断正文或静默改写 | 可加载/列出但整文档只读：所有普通写入被拒绝，原字节完整保留 | 解析/加载阶段以封闭未闭合错误拒绝整项：隔离不出现在普通库列表，原字节保留、不删除 |

- **不能给同一断言两个通过答案**：A/B 是互斥待裁定差异，不是“只读或拒绝均可通过”。每条测试必须先绑定唯一 `disposition`（`READ_ONLY` 或 `REJECT`）；`A` 测试只断言只读行为，`B` 测试只断言拒绝/隔离行为，禁止一条断言同时接受两种结果。A03/M01 冻结策略前，两项候选均为 `[待确认]`、不标通过；普通写入禁令本身必须对两候选都成立并可独立核对。`F02-MD-08` 的字段写入拒绝与整项策略同样按待裁定处理，不与 MD-05/06/07 合并成同一断言。
- **非法 UTF-8 与超限分离**：`F02-MD-09` 是**非法 UTF-8 字节**（小文件含原始 `FF`，`DecodeError`/`not-utf8` 类别），不得归为超限；`F02-MD-10` 是**合法 UTF-8 超限文件**（精确总长 `5242882` > `MAX_NOTE_BYTES=5242880`，应在解析前按大小/限额拒绝，`OSError`/限额类别，不得报 `not-utf8` 或先无界读入）。两者使用不同初态、不同观察字段和不同闭合错误码候选（名称待 A03 冻结），不得用同一泛化“拒绝”断言覆盖；同一测试不得给两种分类同时通过。

## 1. Markdown 格式、解析与写回预期（`F02-MD-*`）

> 本组预期关联 M01（无损往返/未知字段/复杂结构）、M04（编辑与旧版本拒绝）、Q01（互操作内容基线）及 A02 `SP-032`、`SP-033`、`TC-015`、`TC-033`。所有动作均以只读加载或构造内存文档为前提，不在本轮写磁盘；测试未运行。

| ID | 初态 | 动作 | 预期结果（静态/产品目标/待确认） | 拒收条件 | Linux 文件与符号 | 关联 M/Q 与 A02 |
|---|---|---|---|---|---|---|
| `F02-MD-00` | `_template.md`：UTF-8 无 BOM、LF、末尾 LF；字段与 H2 章节如样本文件 | `Document.from_bytes`/`to_bytes`；`Library.prepare_person` 与 `create_person` 填合法 stem/name/新字段 | `[静态推导]` 未编辑逐字节往返相等；`has_frontmatter=True`；空标量与空列表字段可编辑；`current_section_headings` 不改现代 H2；准备的新人物在 frontmatter 末尾用主导 LF 追加字段，正文不变。`[产品目标]` Android 新建不静默改写模板未知字段/章节。`[待确认]` A03 文档模型接口。`NOT_RUN` | `NoFrontmatter`；模板无 frontmatter 时 `LibraryError("template has no frontmatter")`；非法 stem `ValueError`；已存在 stem `FileExistsError`；超过 `MAX_NOTE_BYTES` 拒绝；禁止覆盖已存在文件或静默改未知字段 | `vault/frontmatter.py` `Document.from_bytes/parse/render/to_bytes/set`；`vault/body.py:current_section_headings`；`vault/library.py` `Library.prepare_person/create_person/create_note/MAX_NOTE_BYTES`；`vault/naming.py:is_valid_stem`；`vault/check.py:run` | `M01, Q01`；`SP-032`、`TC-015`、`TC-033`；测试仅 `TEST_PRESENT`（如 `test_round_trip_restores_template_and_people`） |
| `F02-MD-01` | 基线：LF、未知键 `forestry_id`/`favorite_tree`/`unknown_block`、列首注释、行尾注释、非标准字段顺序、多行正文 | 读取字段；未编辑往返；把 `favorite_tree: 水杉` 改 `银杏` 后 `Library.save`；运行只读检查（未执行） | `[静态推导]` `from_bytes()`→`to_bytes()` 与原文逐字节相等；`name`/`aliases`/`tags`/未知键按 `BaseLoader` 字符串或列表读出；注释行、空行、行尾注释、未知键与字段顺序保留；仅改 `favorite_tree` 时字节差异仅限该值；`tags` 行尾注释仍保留；`check.run` 无问题。`[产品目标]` Android 同保真且旧版本/外部修改拒写。`[待确认]` M04 版本化变更结构。`NOT_RUN` | 非 UTF-8 不属于本条；外部修改/删除后保存抛 `ConflictError("modified"/"deleted")`；只读/超限保存 `ReadOnlyError`；非法新键名 `ValueError`；丢失注释/未知键/字段顺序或改写其他行即拒收；不得把 `favorite_tree` 折叠、丢空行 | `vault/frontmatter.py` `Document._parse_block/_find/get/set/_verify/render_value`、`BOM`/`split_lines`；`vault/library.py` `Library.load/save/changed_on_disk/atomic_replace`；`vault/person.py:Person`；`vault/check.py` | `M01, M04, Q01`；`SP-032`、`TC-015`、`TC-033`、`SP-023`/`TC-011`（旧写/冲突基线） |
| `F02-MD-02` | UTF-8 BOM `EF BB BF` + 全行 CRLF（含末尾 CRLF）+ 行尾注释与未知键 | 字节往返；改 `favorite_tree` 单行并检查 BOM/行尾；运行只读检查（未执行） | `[静态推导]` `Document.bom` 保留 BOM；`dominant_newline` 为 CRLF；所有行（含末尾）保持 CRLF；`to_bytes()` 与源字节相等；编辑只改目标行值并保持该行 CRLF、BOM 与其他行原字节；`check.run` 往返相等。`[产品目标]` Android 字节保真，不因平台文本层去 BOM/换行。`NOT_RUN` | 去 BOM、把 CRLF 归一为 LF、去掉末尾 CRLF、改写注释/其他行均判失败（`roundtrip_fail` 或字节 diff）；不得将 BOM 当正文或当未知字段丢失 | `vault/frontmatter.py` `BOM/to_bytes/split_lines/line_ending/dominant_newline`；`vault/library.py:save`；`vault/check.py:run` | `M01, Q01`；`SP-032`、`TC-015`、`TC-033` |
| `F02-MD-03` | LF、末尾无换行（最后字节非 `0A`）、未知键与注释 | 往返；改 `favorite_tree`；`Document.set` 追加新键 `favorite_color`；检查 EOF | `[静态推导]` 原文字节往返完全相等；最后字节仍非 `0A`；改已有行只改值；新增键追加于 frontmatter 末尾并用主导 LF，但正文末行仍无结尾换行；`body._insert` 在追加正文时保持无末尾换行约定；`check.run` 往返相等。`[产品目标]` Android 不得自动补 EOF 换行。`NOT_RUN` | 末尾新增 `0A`、把所有行改成 CRLF、丢失未知键/注释/最后行、或保存后改变其他行即拒收 | `vault/frontmatter.py:split_lines/line_ending/Document.set/_parse_block`；`vault/body.py:_insert`；`vault/library.py:save`；`vault/check.py:run` | `M01, Q01`；`SP-032`、`TC-015`、`TC-033` |
| `F02-MD-04` | 混合行尾：第 1/3 行 CRLF、第 2/5 行及第 6 行起 LF、第 4 行 CR；未知键 | 往返；分别编辑 `name`（LF 行）和 `favorite_tree`（CR 行）；只读检查 | `[静态推导]` `split_lines` 逐行保留 CRLF/LF/CR；未编辑 `to_bytes()` 与源字节完全相等；编辑行保持该行原行尾；注释/未知键/其余行原字节不变；`dominant_newline` 按多数计算为 LF，新增键用 LF；`check.run` 往返相等。`[产品目标]` Android 保留逐行换行语义，不统一化。`NOT_RUN` | 任一行行尾被归一化、CR 被当普通字符/丢失、改写未知键/注释、或字节往返不一致即拒收 | `vault/frontmatter.py` `_LINE_RE/split_lines/line_ending/dominant_newline/Document.parse/render/to_bytes/set`；`vault/library.py:save`；`vault/check.py:run` | `M01, Q01`；`SP-032`、`TC-015`、`TC-033` |
| `F02-MD-05` | 块列表 `aliases`、嵌套映射 `nested_profile`、块标量 `summary_block`、锚点/别名、显式标签、流映射，另有 Linux 静态普通标量 `editable_note` | 解析读取各字段；Linux 静态基线可查看 `editable_note` 与复杂字段；Android 目标对整文件禁止普通写入；运行只读检查 | `[静态推导]` 整文件可加载，复杂字段 `FieldLine.kind="field"`、`value=None`、`is_editable=False`；块列表/块标量可经 `shown` 读只读值，嵌套映射/锚点/别名/标签/流映射不被解析为可写值；`set` 复杂字段抛 `NotEditable`；Linux 静态改 `editable_note` 只改该普通标量行（**仅 Linux 静态基线，不是 Android 通过答案**）；`check.run` 报 `verbatim_fields` issue 但静态退出谓词只看 roundtrip/field_rewrite，故 `roundtrip_fail=0`、`field_rewrite_fail=0`。`[产品目标]` Android **禁止普通写入**（包括 `editable_note`、任何字段、正文和日期标记），受限 Markdown 深度/别名/字节/时间上限，禁任意 YAML 类型构造；`[待确认]` 按 0.5 单独裁定整项只读（A）或整项拒绝（B），不把两者合成同一通过断言；错误码与资源上限 A03/M01 冻结。`NOT_RUN` | 任何复杂字段被展开、重写、解释执行 YAML 标签/锚点、被当成普通可编辑值、`NotEditable` 被吞掉后写入；Android 普通写入成功或把 `editable_note` 可编辑当通过；同一断言同时接受只读或拒绝两种答案；资源无上限；`check.run` 的 issue 被误判成无问题或自动修写 | `vault/frontmatter.py` `_OPAQUE_START/_parse_value/_block_value/_parse_block/Document.set/is_editable`；`vault/check.py:run`；`vault/library.py:save` | `M01, M04, Q01`；`SP-032`、`TC-015`、`SP-052`/`TC-023`（受限原生 Markdown/任意 YAML 类型构造限制）、`GAP-014`（检查边界） |
| `F02-MD-06` | 重复键 `name` 两行：第一行 `江澄`，第二行 `第二个名字只保留不采用`；另有未知键 | 读取 `name` 作只读展示/诊断；尝试普通写入（改 `favorite_tree`、首行、删除重复键等）必须禁止；只读检查 | `[静态推导]` `_find/get/set/remove` 只用第一行；读取得 `江澄`；Linux 静态改其他字段保留两行原字节，改/删 `name` 只影响第一行、第二行原文保留（**仅 Linux 静态基线，不是 Android 通过答案**）；`check.run` 报 `duplicate_keys` issue，roundtrip 相等。`[产品目标]` Android 重复键文件**禁止普通写入**，不得静默用第一键却继续改写或丢弃第二行；`[待确认]` 按 0.5 单独裁定整项只读（A）或整项拒绝（B）及封闭错误码（A03/M01），不得用同一断言同时接受两种答案。`NOT_RUN` | 静默丢弃第二行、改写第二行、把第二值当主值、不报告重复、Android 正常普通写入成功；`check` 仅 issue 不能当作 Android 安全结论；同一断言同时接受只读或拒绝 | `vault/frontmatter.py` `_find/get/set/remove/keys`；`vault/check.py:run`（duplicate_keys）；`vault/library.py:load/save` | `M01, Q01`；`SP-032`、`TC-015`、`GAP-014`（检查报告边界） |
| `F02-MD-07` | 未闭合 frontmatter：首行 `---` 后无闭合行，无 BOM、LF、末尾 LF | `Document.parse/from_bytes`；`Library.load/scan/save`；尝试普通写入必须禁止；只读检查 | `[静态推导]` `has_frontmatter=False`、`problem="unclosed"`、`body` 为全文；未编辑 `to_bytes()` 等于源字节；`Library.load` 设置 `read_only_reason="unclosed"`；`Library.save` 抛 `ReadOnlyError`；`Document.set` 抛 `NoFrontmatter`；`Library.scan` 返回该人物并带只读原因（不抛异常、不删除）；`check.run` 报无 frontmatter（未闭合）issue，roundtrip 相等。`[产品目标]` Android **禁止普通写入**，原字节保留，禁自动补 `---` 或截正文；`[待确认]` 按 0.5 单独裁定整项只读（A）或整项拒绝（B）及错误码/UI 呈现，不合并为同一通过答案。`NOT_RUN` | 自动补闭合行、截断为正文、丢弃文件、写入/保存成功、把未闭合当正常 frontmatter 编辑、`scan` 静默删除或改写原文件；同一断言同时接受只读或拒绝 | `vault/frontmatter.py:Document.parse/render/to_bytes`（`problem="unclosed"`）；`vault/library.py:load/scan/save`（`ReadOnlyError`）；`vault/check.py:run` | `M01, Q01`；`SP-032`、`TC-015`、`SP-033`/`TC-015` |
| `F02-MD-08` | 无 frontmatter：纯 Markdown 正文，无首行 `---` 分隔块 | `Document.parse`；`Person.set`；只读检查；检查只读保存门槛（静态） | `[静态推导]` `has_frontmatter=False`、`problem=None`，正文可读、`to_bytes()` 往返相等；`Document.set` 抛 `NoFrontmatter`；`Person.name` 回退 stem；`Library.load` **未**设置 `read_only_reason`；仅用 `Person.set_body` 改正文的路径在 `Library.save` 中未被 `read_only_reason` 拦截（源码静态存在缺口，不在本轮运行）；`check.run` 报 `no_frontmatter` issue，roundtrip 相等且退出谓词可能仍为 0。`[产品目标]` 按 M01/A02 对无 frontmatter/异常结构明确只读或整项拒绝，禁止字段/任务/往来静默编辑；`[待确认]` 是否允许显式正文-only 编辑及错误码，A03/M01 冻结。`NOT_RUN` | 字段/任务/日期写入绕过 `NoFrontmatter`、仅 `check` 报 issue 就允许提交、无提示改写正文、把无 frontmatter 当正常人物编辑保存 | `vault/frontmatter.py:NoFrontmatter/Document.parse`；`vault/person.py:set/set_body/name`；`vault/library.py:load/save`；`vault/check.py:run`（no_frontmatter） | `M01, Q01`；`SP-032`、`TC-015`、`GAP-014`（`check.run` 退出/异常边界） |
| `F02-MD-09` | 非 UTF-8 字节 `b"---\nname: F02-MD-09\n---\n\xff\n"`（末为原始 `FF`；字节配方见样本定义） | `Document.from_bytes`；`Library.scan`；只读检查；单独断言非法 UTF-8 分类 | `[静态推导]` `from_bytes` 抛 `DecodeError`；`Library.scan` 捕获并记 `errors` 类别 `not-utf8`，不进入 `people` 列表，源文件不写不改；`check.run` 计 `not_utf8` issue；按源码退出谓词只看 `roundtrip_fail`/`field_rewrite_fail`，静态上可能仍返回 0（未运行，按 GAP-014/SP-033 记录）。`[产品目标]` 明确按**非法 UTF-8/编码拒绝**隔离，返回非敏感错误，不展示原文到日志/UI，不改写编码、不删除；不得与超限 `F02-MD-10` 共用同一分类/断言。`[待确认]` Android 封闭编码错误码与是否参与库统计，A03/M01。`NOT_RUN` | 用 `FFFD`/GBK/UTF-16 替换解码、忽略非法字节继续解析、静默删除文件、错误信息含原文/路径、把 `not-utf8` 当已通过；把本样本分类为超限 | `vault/frontmatter.py:DecodeError/Document.from_bytes`；`vault/library.py:scan`（`not-utf8`）；`vault/check.py:run` | `M01, Q01`；`SP-032`、`SP-033`、`TC-015`、`GAP-014` |
| `F02-MD-10` | 超限笔记：有效 UTF-8/无 BOM 起始 frontmatter + ASCII 填充，精确总长 `5242882` 字节（> `5242880`；生成配方见样本定义） | `Library.scan/load/save`；只读检查；限额读取；单独断言超限分类 | `[静态推导]` `files.read_file` 对超限文件抛 `OSError`（大小限制）；`Library.load` 不返回人物；`Library.scan` 捕获 `OSError` 记 `unreadable`，源文件不改；`Library.save` 对超限数据抛 `ReadOnlyError`；`check.run` 先 `path.read_bytes()` 再 `lib.load`，`load` 的 `OSError` 不在只捕获 `DecodeError` 的 `try` 中，静态会抛出未捕获异常/中止（GAP-014，未运行）。`[产品目标]` Android 在解析前按**大小限制**拒绝并给非敏感限额错误，不能无界读入内存、截断后接受或静默删文件；不得与非法 UTF-8 `F02-MD-09` 共用同一分类/断言。`[待确认]` 最终大小上限与限额错误码，A03/M01。`NOT_RUN` | 截断到限制内接受、将超限当空/跳过、无界读入、未报告错误、保存后改变文件、只读检查误报成功；把本样本报成非法 UTF-8 | `vault/files.py:read_file`；`vault/library.py` `MAX_NOTE_BYTES/load/scan/save`；`vault/check.py:run`（读取在 try 外、只捕获 `DecodeError`） | `M01, Q01`；`SP-032`、`SP-033`、`TC-015`、`GAP-014` |

**本组附加说明（静态推导与边界）**：

- 已读 `frontmatter.py` 表明 `check.run` 的退出码只看 `roundtrip_fail` 与 `field_rewrite_fail`；`not_utf8`、无 frontmatter、重复键、verbatim 等只记 issue，不必然使退出非零（`F02-MD-06/07/08/09`）。这是 Linux 检查现行行为，不是 Android 可忽略这些问题的许可。
- `F02-MD-05` 的复杂字段全部不经任意 YAML 类型构造器解释；`BaseLoader` 仅用于值读取，复杂值仍按原文保留。Android 目标须另外施加深度/别名/字节/处理时间上限；具体常量 `[待确认]`。
- `F02-MD-05`、`F02-MD-06`、`F02-MD-07` 的 Android 普通写入禁令已冻结（见 0.5），只读或整项拒绝的互斥待裁定策略在 A03/M01 冻结前均为 `[待确认]`；不得把 Linux 静态可编辑行为当 Android 答案，不得用一条断言同时接受两种候选。`F02-MD-08`、`F02-MD-09`、`F02-MD-10` 的封闭错误码/统计策略在 A03/M01 冻结前为 `[待确认]`；`MD-09` 非法 UTF-8 与 `MD-10` 超限必须分开分类、分开观察，不得互相替代。

## 2. 今天/搜索/日历样本预期（`F02-TD-P*`、`F02-TODAY-C*`、`F02-SEARCH-C*`、`F02-CAL-C*`）

### 2.1 原始人物数据文件预期（`F02-TD-P01`–`P09`）

> 以下行均以 `DOMAIN-FIXTURES.md` 中同名原始 Markdown 为初态；动作是只读解析/读取，不写回。所有字段值按字符串/字符串列表处理；列表与日期按现有源码规则解析。测试仍为 `TEST_PRESENT`/未运行。

| ID | 初态（关键字段） | 动作 | 预期结果（静态推导） | 拒收条件 | Linux 文件与符号 | 关联 M/Q 与 A02 |
|---|---|---|---|---|---|---|
| `F02-TD-P01` | `name: 林青禾`；`aliases: [青禾, Qinghe Lin]`；`tags: [林业调查, lidar]`；`contact_every: 30`；`last_contact: 2027-03-01`；`next_contact: 2027-03-05`；`next_reason: 回传春季样地清单`；正文有 `LiDAR` 与 2027-03-01 往来行 | 只读解析；单人与业务日期 `2027-03-05` 构建今天；搜索查询（见 C02/C03） | `[静态推导]` 字段字符串/列表正确读取；单人文库今天 `contacts=[P01 PLANNED days=0]`、`upcoming=[]`、`quiet=[]`、`recent=[P01 days=4, entry="电话 确认样地编号 F02-TD-P01"]`、`tasks=[]`、`bad_fields=[]`、`badge=1`；名称为同名 A，stem `f02-td-lin-a` 区分于 B；正文/字段不被构建改写 | 若把 P01/P02 当作同一人物合并、覆盖；若 `next_reason`/日期/正文被改写；若 `recent` 忽略 `last_contact` 或改写 `last_contact`；若因计划联系错误进入 `quiet`（计划在未来应压制周期） | `vault/person.py:Person.name/aliases/tags/date/contact_every/field`；`today.build/latest_entry/latest_exchange`；`vault/body.section_text` | `M02, M03, Q01`；`AS-005`、`AS-006`、`AS-007`、`AS-009`；`SP-032`/`TC-015`（基准语料）、`TC-018`（锁后检索目标）；`NOT_RUN` |
| `F02-TD-P02` | `name: 林青禾`（与 P01 同名）；`aliases: [北坡青禾]`；`tags: [档案整理]`；`role: 档案员`；`org: 北坡虚构档案馆`；`last_contact: 2027-02-01`；`next_contact: 2027-03-05`；`next_reason: 核对借阅清单` | 只读解析；制表今天；搜索同名/组织查询 | `[静态推导]` 字段正确读取；单人今天 `contacts=[P02 PLANNED days=0]`、`upcoming=[]`、`quiet=[]`、`recent=[]`（2027-02-01 距今 32 天 > `RECENT_DAYS=14`）、`tasks=[]`、`bad_fields=[]`、`badge=1`；与 P01 同显示名但 stem 不同，不合并；profile 可搜到 `档案馆` 等 | 若同名导致 B 被 A 覆盖/去重；若把 B 的 `last_contact` 当 A 的；若把 32 天错误算入最近互动；若改写别名/组织/正文 | `vault/person.py:Person.name/field/profile_text`；`today.build`；`search/filter.py:matches/filter_people` | `M02, M03, Q01`；`AS-005`、`AS-009`；`SP-032`、`TC-015`；`NOT_RUN` |
| `F02-TD-P03` | `name: 周岚`；`contact_every: 30`；`last_contact: 2027-01-24`；无 `next_contact` | 只读解析；业务日期 `2027-03-05` 构建今天/提醒 | `[静态推导]` `last+30=2027-02-23`，距今天 `-10` 天；`quiet=[ContactItem(CYCLE, date=2027-02-23, days=-10)]`；`contacts=[]`、`upcoming=[]`、`recent=[]`、`tasks=[]`；`reminders.build` 静态会入 `stale`（`days=40`、`every=30`、`over=10`）而今天 `quiet` 用结束日排序键 `days=-10`；两处为不同视图，不混算 | 若逾期周期被漏掉或显示为今天；若把 `last_contact` 改为 `next_contact`/写回；若 `reminders.stale` 的 `over` 被当今天 `quiet.days`；若 `last_contact` 缺失/坏值未区分 | `today.build`；`reminders.build`；`vault/person.py:date/contact_every`；`datetime.timedelta`；`parse_date` | `M02, Q01`；`AS-006`、`AS-007`；`SP-032`、`TC-015`；`NOT_RUN` |
| `F02-TD-P04` | `name: 沈砚`；`contact_every: 14`；无 `last_contact`、无 `next_contact` | 只读解析；业务日期 `2027-03-05` 构建今天/提醒 | `[静态推导]` `quiet=[ContactItem(NEVER, date=None, days=0, last=None, every=14)]`；`contacts=[]`、`upcoming=[]`、`recent=[]`、`tasks=[]`；`reminders.build` 入 `never`；不得把从未联系当逾期 CYCLE 或伪造日期 | 若 `NEVER` 与 `CYCLE` 混淆、伪造 `date`、写入 `last_contact`、把未设频率者列入安静区 | `today.build`（`NEVER` 分支）；`reminders.build`（`never`）；`person.contact_every` | `M02, Q01`；`AS-006`、`AS-007`；`SP-032`/`TC-015`；`NOT_RUN` |
| `F02-TD-P05` | `name: 闻舟`；`待跟进事项` 下 9 条开放任务、1 条 `[x]` 已完成、1 条 `[-]` 已取消；`我答应对方的` 与 `对方答应我的` 两组；含 2027-03-01 至 2028-01-15 截止与 1 条无日期 | 解析 `Person.tasks()`；业务日期 `2027-03-05` 构建今天；`promise_due` 措辞；完成/推迟见 C03 | `[静态推导]` `list_tasks` 得 11 条，其中开放 9 条；已完成为 `DONE`、已取消为 `CANCELLED`，均不进入 `Today.tasks`；开放任务按 `(due is None, due or today)` 排序为：寄出样地照片 2027-03-01、核对春季清单 2027-03-05、回复设备借用邮件 2027-03-06、整理培训签到 2027-03-08、对方回传校准表 2027-03-10、更新观测日志 2027-03-12、补写访谈摘要 2027-04-04、确认跨年场次 2028-01-15、无到期日的草稿 due=None（各 due 互不相同，顺序确定）；`badge=2`（due<=今天：03-01 与 03-05）；`direction` 按小节正确解析；`tasks=[]` 之外没有联系/日期/往来项 | 若 `[x]`/`[-]` 被当开放；若方向（我/对方）错误；若移除截止日期或改标题；若把无日期排到有日期前；若错误修改任何任务行；若重复解析/丢任务 | `vault/body.py` `list_tasks/sections/_TASK_RE/parse_due/Task/task_text`；`today.build`；`reminders.build/promise_due`；`vault/person.py:tasks` | `M02, M04, Q01`；`AS-006`、`AS-007`；`SP-032`、`TC-015`；`NOT_RUN` |
| `F02-TD-P06` | `name: Nadia Okoro`；`aliases: [欧可柔, N. Okoro]`；`tags: [watershed, 流域]`；正文 `Forestry survey and soil sampling; 记录土壤取样。`；无联系/任务/往来字段 | 只读解析；搜索过滤/分词/排层（见 C01/C03/C04） | `[静态推导]` 字段可读；今天无 contacts/upcoming/quiet/recent/tasks；搜索 haystack 含 name/aliases/stem/profile_text/body，**不含 tags**；`watershed` 只在 `tag` 参数精确匹配命中；正文 `Forestry`/`soil` 进 haystack；`LiDAR` 不在 P06 任何字段/正文 | 若标签被错误并入普通查询 haystack；若把 `欧可柔` 当不存在或做翻译/音译；若中英文大小写未按 `casefold`；若改变原文 | `vault/person.py:profile_text/aliases/tags`；`search/filter.py:matches/filter_people/all_tags`；`search/tokenize.py:tokens` | `M03, Q01`；`AS-005`、`AS-009`；`SP-032`/`TC-015`、`TC-018`；`NOT_RUN` |
| `F02-TD-P07` | `name: 苏遥`；`birthday: 1996-02-29`；`important_dates` 含 `年度校准`（2027-01-01 yearly lead2）、`闰日回访`（2024-02-28 yearly lead0）、`月底归档`（2027-01-31 monthly lead3）；无联系频率/任务/往来 | `ImportantDate.decode`；`today.build` 在 `2027-03-05`、`2027-12-30`、`2028-01-02`、`2027-02-24` 等日期（见 CAL） | `[静态推导]` 3 条重要日期均可解码；生日 `full_date` 得 1996-02-29；业务日期 `2027-03-05` 时今天 `upcoming=[]`（见 CAL-C01）；`2027-12-30` 时 `upcoming` 顺序为 `月底归档` 2027-12-31 days1、`年度校准` 2028-01-01 days2（见 CAL-C02）；`2028-01-02` 时 `upcoming=[]`（CAL-C03）；`bad_fields=[]`；不改写 `birthday`/`important_dates`/body | 若把 1996-02-29 在平年错误显示为 3 月 1 日或丢失；若把 `2024-02-28` 的 yearly 当 2 月 29 日；若月度 1 月 31 日溢出成 3 月；若把重要日期当联系频率；若改原字段 | `important_dates.py:full_date/_in_month/ImportantDate.decode/occurrence/records`；`today._dates_for/build`；`reminders._important_for`；`vault/body.sections` | `M02, Q01`；`AS-006`、`AS-007`；`SP-032`、`TC-015`、`TC-018`；`NOT_RUN` |
| `F02-TD-P08` | `name: 岑知夏`；`last_contact: 2027-02-20`；`人情往来` 3 行：2027-03-02 受助/代收快递、2027-03-09 送礼/尚未发生的行、日期空/帮忙/无日期手工行 | 解析 `person.exchanges()`；业务日期 `2027-03-05` 构建今天；查看 `ExchangePanel._order`（只读） | `[静态推导]` `list_exchanges()` 得 3 行，日期分别为 2027-03-02、2027-03-09、空（`day` 2027-03-02、2027-03-09、None）；`latest_exchange(person, 2027-03-05)` 只取 2027-03-02 受助/代收快递（未来 03-09 与空日期被过滤）；今天 `recent=[P08 days=3, entry="", exchange=2027-03-02 受助/代收快递]`；不改变 `last_contact`（仍 2027-02-20）；`ExchangePanel._order` 静态按 `(d is not None, d.toordinal if d else 0, i)` 降序得 03-09、03-02、无日期；无日期行与未来行原文保留 | 若把未来/无日期行计入 `latest_exchange` 或 `recent`；若删除/改写无日期行；若 `latest_exchange` 改 `last_contact`；若把面板顺序用于 `today` 结果造成未来行进入；若丢失表格列/转义 | `vault/body.py:list_exchanges/_tables/_read_row/Exchange.day`；`today.latest_exchange/latest_entry/build`；`vault/person.py:exchanges`；`gui/exchanges.py:ExchangePanel._order` | `M02, M04, Q01`；`AS-006`、`AS-007`；`SP-032`、`TC-015`；`NOT_RUN` |
| `F02-TD-P09` | `name: 何晚`；`aliases: [晚晚]`；`next_contact: 2027-03-12`；`next_reason: 确认春季培训场地`；无 `last_contact`/频率 | 只读解析；业务日期 `2027-03-05` 以 `due_days=7` 与 `due_days=6` 构建今天 | `[静态推导]` `next_contact - today = 7`；默认 `due_days=7` 时 `upcoming=[P09 Upcoming date=2027-03-12 days=7 kind=PLANNED title="" reason=确认春季培训场地]`；`contacts=[]`、`quiet=[]`、`recent=[]`、`tasks=[]`、`bad_fields=[]`；`due_days=6` 时不进入 `upcoming`（条件 `days <= due_days` 为假）；无 `last_contact`/无频率故不伪造周期项 | 若把 7 天边界当不含（`<` 而非 `<=`）；若 `due_days=6` 仍列出；若把未来计划当逾期/联系事项；若写回 `next_contact` 或 `next_reason` | `today.build`（`nxt-days` 分支/lines 180-188）；`reminders.build`；`person.date`；`parse_date` | `M02, Q01`；`AS-006`、`AS-007`；`SP-032`、`TC-015`；`NOT_RUN` |

### 2.2 今日场景预期（`F02-TODAY-C01`–`C04`）

#### `F02-TODAY-C01` · 今日分区、同名并列、逾期/无日期、最近互动与徽标

- **初态**：输入人物 `[F02-TD-P01, P02, P03, P04, P05, P08, P09]`（文件字节见样本定义）；业务日期 `2027-03-05`；默认 `due_days=7`；未执行任何写回。
- **动作**：调用 `today.build(people, date(2027,3,5))` 与 `Today.badge()`；再以交换前两项的输入顺序 `[P02, P01, P03, P04, P05, P08, P09]` 对比同名并列；调用 `person.exchanges()/tasks()` 和 `latest_exchange/latest_entry` 核对来源。
- **预期结果**：
  - `[静态推导]` **`contacts`**：人物 ID 集合 `{P01, P02}`；均为 `PLANNED`、`days=0`；P01 的 `reason=回传春季样地清单`，P02 的 `reason=核对借阅清单`。排序键为 `(days, name.casefold())`；两人键都为 `(0, "林青禾")`，相等时 Python 稳定排序保留**输入顺序**，源码没有 stem 兜底；因此输入 `[P01,P02]` 得 `[P01,P02]`，交换输入次序得 `[P02,P01]`，不得自创按 stem/内容决定并列顺序。
  - **`upcoming`**：人物 ID 集合 `{P09}`；仅 `Upcoming(date=2027-03-12, days=7, kind=PLANNED, title="", reason="确认春季培训场地")`。排序键 `(date, kind==PLANNED, name.casefold(), title.casefold())`，本集合仅一项。P01/P02/P03/P04/P05/P08 无其他 upcoming。
  - **`tasks`**：人物 ID 集合 `{P05}`；9 条开放任务按 `(due is None, due or today)` 得顺序：`寄出样地照片`（2027-03-01）、`核对春季清单`（2027-03-05）、`回复设备借用邮件`（2027-03-06）、`整理培训签到`（2027-03-08）、`对方回传校准表`（2027-03-10）、`更新观测日志`（2027-03-12）、`补写访谈摘要`（2027-04-04）、`确认跨年场次`（2028-01-15）、`无到期日的草稿`（due=None）。所有 due 互不相同，顺序确定；`[x]`/`[-]` 不出现。
  - **`quiet`**：人物 ID 集合 `{P03, P04}`；顺序 `[P03 CYCLE date=2027-02-23 days=-10, P04 NEVER date=None days=0]`；排序键 `(kind==NEVER, days, name.casefold())`，P03 的 `False` 在 P04 的 `True` 前，且 `-10 < 0`。
  - **`recent`**：人物 ID 集合 `{P08, P01}`；顺序 `[P08 days=3（exchange 2027-03-02 受助/代收快递）, P01 days=4（entry="电话 确认样地编号 F02-TD-P01"）]`；排序键 `(days, name.casefold())`；`RECENT_DAYS=14`、`RECENT_MAX=8` 未截断；P02 的 2027-02-01 距 32 天不入；P03/P04/P05/P09 无最近项。
  - **`bad_fields = []`**；**`badge()` = 4**：contacts 2 + upcoming `days==0` 的 0 + 开放任务 `due<=today` 的 2（2027-03-01 与 2027-03-05）。
  - `[产品目标]` Android 固定时钟注入、相同分区语义与顺序键，同名并列不得暗加未冻结 tie-break；`[待确认]` A03/M02 对并列展示与稳定性的契约。`NOT_RUN`。
- **禁止变化的字段**：所有输入人物文件字节、字段（尤其 `next_reason`、`last_contact`、`contact_every`）、正文、表格、任务行和行尾一律不变；`build` 是纯读取，不得写入 `last_contact`/`next_contact`/任何文件；不得将 P08 未来行/无日期行删除或改日期。
- **拒收条件**：漏/多人物 ID；同名并列被伪造成确定 stem 顺序；`tasks` 包含已完/已取消或丢无日期项；`quiet` 纳入有未来计划者；`recent` 纳入未来/无日期 exchange 或超过 14 天者；`badge` 不计逾期任务或错误计数；任何文件/字段被改写；错误把业务日期当系统日期；错误把联系频率与 `reminders` 的 `stale.over` 混为 Today 的 `quiet.days`。
- **Linux 文件与符号**：`src/forest/today.py` `build/RECENT_DAYS/RECENT_MAX/POSTPONE_DAYS/latest_entry/latest_exchange/Today.badge`；`src/forest/reminders.py` `promise_due/DEFAULT_DUE_DAYS`；`src/forest/vault/body.py` `list_tasks/list_exchanges/section_text`；`src/forest/vault/person.py` `date/contact_every/tasks/exchanges`；`src/forest/gui/exchanges.py` `ExchangePanel._order`（仅核对显示顺序，不替代 Today 语义）。已读测试名仅 `TEST_PRESENT`：`tests/test_today.py::test_today_versus_long_time_no_see`、`test_upcoming_birthdays_and_dates_and_marks`、`test_recent_contacts`、`test_recent_counts_exchanges`；未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, M04（只读基线/变更前状态）, Q01（数据基线）`；A02 `AS-005, AS-006, AS-007, AS-009；SP-032, TC-015；TC-018（锁后检索目标，非 Today 已实现）`；`GAP-015` 仅用于提醒业务日期不等于文件 mtime，未放行时间语义。

#### `F02-TODAY-C02` · 联系提醒推迟 1/3/7/30 天

- **初态**：输入 `[F02-TD-P01]`，业务日期 `2027-03-05`；初始今天 `contacts=[P01 PLANNED days=0 reason=回传春季样地清单]`、`upcoming=[]`、`quiet=[]`、`recent=[P01 days=4]`、`tasks=[]`、`badge=1`；`next_contact: 2027-03-05`、`next_reason: 回传春季样地清单`、`last_contact: 2027-03-01`、`contact_every: 30`。
- **动作**：对每个 `n ∈ {1,3,7,30}`，各自从同一初态调用 `today.postpone_contact(P01, D + timedelta(days=n))`（`_set` 仅写 `next_contact`），随后再次 `today.build([P01], D)`。
- **预期结果**：
  - `[静态推导]` 目标日期分别为 `2027-03-06`（+1）、`2027-03-08`（+3）、`2027-03-12`（+7）、`2027-04-04`（+30），全部按自然日；`next_contact` 行值改为对应 `YYYY-MM-DD`。
  - 写入后 `today.build`：**`contacts=[]`**；`tasks=[]`、`quiet=[]`、`bad_fields=[]`、`badge=0`；`recent=[P01 days=4]` 仍存在（因为 `last_contact` 未变）；`upcoming` 对 n=1/3/7 为 `[P01 PLANNED date=目标日, days=1/3/7, reason=回传春季样地清单]`，对 n=30 为 `[]`（30 天 > 默认 `due_days=7`，源码 `days <= due_days` 不含）。`next_contact` 在未来且 `planned_ahead=True`，不应出现周期项或 quiet。
  - `[产品目标]` Android 只写目标联系日期、保留理由/其他字段与行尾；不得自动改 `last_contact` 或伪造完成；`[待确认]` M04/A03 版本化提交承载。`NOT_RUN`。
- **禁止变化的字段**：除 `next_contact` 的值字节外，P01 的 `name/aliases/tags/contact_every/role/org/field/location/language/last_contact/next_reason/f02_id`、字段顺序、注释、正文、`## 往来记录` 行、行尾与末尾换行均不得变化；不得清空 `next_reason`，不得添加 `dates_done/dates_skipped` 或 exchange/task 行。
- **拒收条件**：日期算成自然月/工作日（如 2027-04-05 或 4 月 4 日以外）；+30 天在默认 7 天内错误显示 upcoming；+1/3/7 被当 `contacts` 而非 upcoming；清空 `next_reason` 或改 `last_contact`/`contact_every`；写入后 `last_contact` 改变导致 recent 消失；写入非目标人物或改其他行；行尾/BOM/未知键变化；`next_contact` 为 verbatim（非本样本）时 `NotEditable` 应拒绝而不静默写。
- **Linux 文件与符号**：`src/forest/today.py` `POSTPONE_DAYS=(1,3,7,30)`、`postpone_contact`、`_set`、`build`（`days <= due_days`）；`src/forest/gui/today_view.py` `postpone_label`（仅文案，1/3/7/30 对应明天/3天后/一周后/一个月后）；`src/forest/vault/frontmatter.py:Document.set/_verify`；`src/forest/vault/person.py:Person.set`。已读 `tests/test_today.py::test_postpone_keeps_the_reason` 为 `TEST_PRESENT`，未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, M04, Q01`；A02 `AS-006, AS-007；SP-032/TC-015；TC-018（锁后动作）`、`GAP-015`（业务日期非文件时间，仅边界说明）。

#### `F02-TODAY-C03` · 任务完成与推迟 1/3/7/30 天

- **初态**：输入 `[F02-TD-P05]`，业务日期 `2027-03-05`；初始 `Today.tasks` 含 9 条开放任务（见 P05 行），其中目标行是 `- [ ] 核对春季清单（截止 2027-03-05）`（`Task.state=open`、`title=核对春季清单`、`due=2027-03-05`、`first_due=None`）；初始 `badge=2`（逾期 03-01 + 今天 03-05）；`[x]`/`[-]` 两条不进入开放集合；无 `contacts/upcoming/quiet/recent`。
- **动作**：A. 对目标行调用 `set_task(target, done=True)`（或 `set_state(...,DONE)`）；B. 对 `n ∈ {1,3,7,30}` 各自从同一初态调用 `postpone_task(target, D + timedelta(days=n))`，再 `today.build([P05], D)` 与 `reminders.promise_due(updated_task, D)`。
- **预期结果**：
  - **完成 A**：`[静态推导]` 仅目标行标记从 `[ ]` 变 `[x]`；其余行/字符/截断的标题 `核对春季清单`、截止 `（截止 2027-03-05）`、`原定`（无）、缩进/行尾、frontmatter 与正文全部不变；`Today.tasks` 不再含该任务（人物 ID 集合仍 `{P05}`），`badge` 由 2 变 1（仅 03-01 逾期任务仍 `due<=today`）；不要把其他 `[x]`/`[-]` 改成开放，也不要改写其他已完成/已取消行（已完成已写的 `x`/`X` 保持原样）。
  - **推迟 B**：`[静态推导]` 目标行分别变为 `- [ ] 核对春季清单（截止 2027-03-06，原定 2027-03-05）`（+1）、`（截止 2027-03-08，原定 2027-03-05）`（+3）、`（截止 2027-03-12，原定 2027-03-05）`（+7）、`（截止 2027-04-04，原定 2027-03-05）`（+30）；`Task.title` 仍 `核对春季清单`，`due` 为对应日期，`first_due=2027-03-05`，`state=open`；`Today.tasks` 仍含该开放任务（人物 ID 集合 `{P05}`），`badge` 由 2 变 1（目标 due 已 > 今天，只剩逾期 03-01 任务计入）；排序键仍为 `(due is None, due or today)`，目标任务与其他已有任务的 due 可能并列（如 +1 与 03-06 的回复邮件），并列时源码稳定排序保留文件/输入顺序，不按姓名/stem 自创次序；不要求把目标放到其他并列项前。`promise_due` 静态措辞：+1 `明天截止`/`soon`；+3 `3 天后截止`/`soon`；+7 `7 天后截止`/`soon`（`<=7`）；+30 `4月4日截止`/`neutral`（同年且 >7 天）。若再次从 +3 推到 +7，`原定` 仍为第一次 `2027-03-05`；若移回 `2027-03-05`，`原定` 删去（`first_due == due` 规则）。
  - `[产品目标]` Android 只改目标行批准差异、保留原定/理由/其他字段，旧版本冲突拒写；`[待确认]` M04/A03 变更对象/版本契约。`NOT_RUN`。
- **禁止变化的字段**：除目标行 `[ ]`→`[x]` 或目标行中 `截止/原定` 文本外，P05 的全部 frontmatter、`name/aliases/tags/role/org/f02_id`、`## 人物印象`、`## 待跟进事项` 的其他 10 条任务（含 `- [x] 已完成项...` 与 `- [-] 已取消项...` 原样）、子标题、空行、行尾、末尾换行不得变化；不得修改其他任务的标题/截止/方向/标记；不得改 `last_contact`/新增 exchange。
- **拒收条件**：标记归一化其他任务；丢失/重排已有 `原定`；把完成项显示为开放或修改已完/已取消项；`badge` 不减少或计入已完项；+1/3/7/30 任一日期错、把自然日换成工作日/月；改写目标行以外的字节；未保留读取基线/旧版本而把旧版本覆盖；行号/原文不匹配时应抛 `LineMismatch` 而不是按索引盲改其他行；`postpone_task` 对不存在/非任务行不得写入。
- **Linux 文件与符号**：`src/forest/today.py` `POSTPONE_DAYS/build/badge/due_text/postpone_label`；`src/forest/vault/body.py` `list_tasks/parse_due/task_text/set_task/set_state/postpone_task/_task_at/LineMismatch`；`src/forest/reminders.py:promise_due/DEFAULT_DUE_DAYS`；`src/forest/gui/today_view.py:_task_row`；`src/forest/vault/person.py:set_task/set_task_state/postpone_task`。已读 `tests/test_today.py` 任务/措辞相关测试名为 `TEST_PRESENT`（未运行）；`tests/test_today_gui.py` 与 `test_reminders_naming.py` 任务名仅由只读工人报告，未在本轮运行。
- **关联 M01–M04/Q01 与 A02**：`M02, M04, Q01`；A02 `AS-006, AS-007；SP-032/TC-015；SP-023/TC-011（旧版本拒写基线）、SP-075/TC-018（锁后动作目标）`；`GAP-015` 仅作业务日期≠文件时间提示。

#### `F02-TODAY-C04` · 逾期、无日期与措辞/边界专项

- **初态**：输入 `[F02-TD-P03, P04, P05, P08]`，业务日期 `2027-03-05`；P03 周期已结束（2027-02-23，天数 -10）、P04 NEVER、P05 开放任务（含 03-01 逾期、03-05 今天、无日期）、P08 有 03-02/03-09/无日期往来行。
- **动作**：`today.build(people, D)`；对 P05 各开放任务调用 `reminders.promise_due(task, D)`；对 P08 调用 `latest_exchange(person,D)` 与 `list_exchanges()`；不写回。
- **预期结果**：
  - `[静态推导]` `contacts=[]`；`upcoming=[]`；`tasks` 人物集合 `{P05}`（9 条开放，顺序同 C01，无日期任务最后）；`quiet=[P03 CYCLE days=-10, P04 NEVER days=0]`；`recent=[P08 days=3, exchange 2027-03-02 受助/代收快递]`；`bad_fields=[]`；`badge=2`（仅 P05 的 03-01 与 03-05 开放任务 `due<=today`；contacts/upcoming days0 均无）。
  - `promise_due` 静态措辞：03-01 任务 `("过期 4 天","overdue")`；03-05 `("今天截止","today")`；03-06 `明天截止`/`soon`；03-08 `3 天后截止`/`soon`；03-12 `7 天后截止`/`soon`；04-04 `4月4日截止`/`neutral`；2028-01-15 `2028-01-15 截止`/`neutral`（跨年）；无日期任务 `("","")`；已完/已取消任务若被单独询问 `promise_due` 返回 `("","")`。
  - P08 `latest_exchange` 只取 2027-03-02，忽略未来 2027-03-09 与空日期行；`list_exchanges()` 仍返回 3 行且原文不变。
  - `[产品目标]` Android 逾期/无日期/措辞与固定业务日期一致，不伪造成今天/不带日期的默认日期；`[待确认]` A03/M02 文案本地化键与字段契约。`NOT_RUN`。
- **禁止变化的字段**：P03/P04/P05/P08 全部原文件字节与字段；尤其 P03 无 `next_contact` 写入、P04 无伪 `last_contact`、P05 全部任务行（含无日期行）不改、P08 三行往来表（含未来和无日期）不改、`last_contact` 不变。
- **拒收条件**：把逾期显示为 `0`/今天；把无日期任务排到有 due 前或给其伪造 due；丢弃无日期往来行或未来行；删除 `原定`/截止文本；把 P03/P04 放错 quiet 区；`badge` 计入 quiet/recent 或漏逾期任务；跨年截止显示为月日省略年份；把业务日期改为文件 mtime 或当前系统时间。
- **Linux 文件与符号**：`src/forest/today.py:build/latest_exchange/latest_entry/RECENT_DAYS`；`src/forest/reminders.py:promise_due/DEFAULT_DUE_DAYS/MONTHS`；`src/forest/vault/body.py:parse_due/list_tasks/list_exchanges`；`src/forest/vault/person.py:date/contact_every`。已读 `tests/test_today.py` 相关测试及 `tests/test_reminders_naming.py` 名（仅工人报告）为 `TEST_PRESENT`，未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, Q01`；A02 `AS-006, AS-007；SP-032/TC-015`；`GAP-015`（业务日期不得混作 mtime；时间语义仍未冻结）。

### 2.3 搜索场景预期（`F02-SEARCH-C01`–`C04`）

> 公共口径（**过滤与排名分开，不互相替代，不伪造顺序**）：逻辑搜索库 `[F02-TD-P01, F02-TD-P02, F02-TD-P06]`，无真实文件生成。
> 1. **过滤层 `matches/filter_people`**：haystack 为 `name + aliases + stem + profile_text + body`（`tags` 不在 haystack；`profile_text` 排除 `name/aliases/tags`）；query 只 `casefold()` + 空白切词，无 NFKC/去重音/翻译/词干；`filter_people` 只按 `(name.casefold(), stem)` 排序，tag 过滤与普通 query 分开。
> 2. **排名层 `rank/retrieve`**：`tokenize.tokens` 先 NFKC 再 casefold，CJK 单字或重叠二元组（受停用词过滤），非 CJK 词长度≥2或纯数字（受停用词过滤）；本轮未读取停用词文件内容，依赖停用词的具体断言只按源码/已有测试 `TEST_PRESENT` 记录而不声称运行。`rank` 层优先级 `MANUAL→TAG→MENTION→KEYWORD`；源码明确的同层顺序键只有：MANUAL 按传入 manual 顺序，TAG 按 `(name.casefold(), stem)`，MENTION 按 `stem` 升序，KEYWORD 按 `(-score, stem)` 且受 `max_keyword` 截断；分数具体浮点值不作为固定断言。`_mentioned` 检查完整 name/alias/stem（长度<2跳过；ASCII 词边界，非 ASCII `n in question`；无 NFKC）；关键词分数 `name 权重5、tag 权重3、body TF-IDF`，仅取同 token 重叠；`rank` 对空查询返回空候选。
> 3. **分别记录**：过滤结果与排名结果分开断言；不得用 filter 的排序/集合推断 rank 的层或顺序，也不得用 rank 结果替代 filter 过滤。只对上述明确排序键/层断言顺序；其余仅断言层、ID 集合或结果存在性，不凭空编造 tie-break 顺序。全部搜索只读，不改变任何人物文件。

#### `F02-SEARCH-C01` · 空查询与 tag 过滤

- **初态**：搜索库 `[F02-TD-P01, P02, P06]`；查询 `""` 或 `"   "`；tag `None`/`"watershed"`/`"不存在"`。
- **动作**：`filter.matches/filter_people`；`retrieve.rank(people, "")`；`retrieve.retrieve(people, "", budget=8192)`（预算示例仅用于确认空候选，不依赖实际 token 计算）。
- **预期结果**：
  - **过滤层** `[静态推导]` `matches(p, "", None)` 与 `matches(p, "   ", None)` 对 P01/P02/P06 全为 `True`（空白 split 后无词）；`filter_people(..., "")` 与空白查询结果顺序均为 `[P06, P01, P02]`，排序键 `(name.casefold(), stem)`：`"nadia okoro"` 的 ASCII `n` 在 `"林青禾"` 之前；P01/P02 同名按 stem `f02-td-lin-a < f02-td-lin-b`。
  - **过滤层** `filter_people(..., query="", tag="watershed")` 结果 `[P06]`（标签 casefold 精确匹配）；`tag="不存在"` 结果 `[]`；`filter_people(..., query="watershed", tag=None)` 结果 `[]`（P06 的 tag 不进入普通 haystack，且正文/其他字段无 `watershed` 子串）；该点须与 `tag="watershed"` 的 `[P06]` 区分。
  - **排名层** `rank(people, "") == []`（无 manual/tag；空 token、无 mention、keyword_scores 无项）；`rank(people, "", manual=["f02-td-lin-b"], tags=["watershed"])` 按 MANUAL/TAG 层顺序返回 `[P02 MANUAL, P06 TAG]`（manual 顺序固定）；`retrieve(people, "", 8192)` 返回 `selected=[]`、`skipped=[]`、`budget=8192`。排名结果不与过滤结果混写。
  - `[产品目标]` Android 空查询/空检索行为一致；查询、结果、标签与候选在锁/切库后不得保留可关联引用或写盘（A02 AS-009/M03）；`[待确认]` A03/M03 会话与结果类型、空查询 UI 语义与停用词资源归属。`NOT_RUN`。
- **禁止变化的字段**：三人全部原字节与字段不变；搜索不写历史/缓存/设置/查询日志；不把 tags 复制进 profile_text/haystack 后改变结果；不改变 P01/P02/P06 的 `last_contact`/正文等。
- **拒收条件**：空白查询不返回全部/产生空结果相反；tag 与普通查询混用；空查询错误返回关键词候选；过滤输出顺序未按 `(name.casefold(), stem)` 或把过滤顺序/集合当作排名结果；把 P01/P02 去重合并；将查询/结果写入持久化；未对锁后旧回调作废（后者为产品安全目标，安全门阻断项）。
- **Linux 文件与符号**：`src/forest/search/filter.py:matches/filter_people/all_tags`；`src/forest/search/tokenize.py:tokens`；`src/forest/search/retrieve.py:rank/keyword_scores/retrieve`；`src/forest/vault/person.py:name/aliases/tags/profile_text`。已读 `tests/test_search.py::test_tokens_chinese_bigrams_and_english_words`、`test_keyword_scoring` 为 `TEST_PRESENT`，未运行。
- **关联 M01–M04/Q01 与 A02**：`M03, Q01`；A02 `AS-009；SP-032/TC-015（数据语料）；TC-018（锁后结果/串库目标）；SP-075/TC-018`；`GAP-015` 不适用于内存查询但业务日期独立注入。

#### `F02-SEARCH-C02` · 同名消歧与 QuickNote 限制

- **初态**：搜索库 `[F02-TD-P01, P02, P06]`（P01/P02 均 `name: 林青禾`，stem 分别为 `f02-td-lin-a`/`f02-td-lin-b`）；查询 `"林青禾"`、`"青禾"`、`"栈桥"`、`"档案馆"`、`"Qinghe"`、`"北坡青禾"`。
- **动作**：`filter_people` 各查询；`rank` 对 `"林青禾"`、`"青禾"`；静态查看 `gui/today_view.py:QuickNote.set_people/stem`；不写回。
- **预期结果**：
  - **过滤层** `[静态推导]` `filter_people("林青禾")` → `[P01, P02]`（两人 name 都匹配；顺序 `(name.casefold(), stem)` 得 P01→P02）。`filter_people("栈桥")` → `[P01]`（org/profile）；`filter_people("档案馆")` → `[P02]`（org/profile；P01/P06 无此子串）；`filter_people("Qinghe")` → `[P01]`（P01 alias `Qinghe Lin` 含子串，P02 无英文别名）；`filter_people("北坡青禾")` → `[P02]`（P02 alias；P01 仅含 `北坡`，不匹配整词）。
  - **排名层** `rank(people, "林青禾")` → `[P01 MENTION, P02 MENTION]`：完整 name 都出现在问题中，按 MENTION 层的 stem 排序 `f02-td-lin-a`→`f02-td-lin-b`，同 stem 去重保留首层；关键词候选不再重复添加。`rank(people, "青禾")` → `[P01 MENTION, P02 KEYWORD]`：P01 的 alias `青禾` 完整出现在问题中，进入 MENTION；P02 的 name `林青禾`/alias `北坡青禾`不是问题中完整子串（`n in q` 为假），但 `tokenize("青禾")` 的 `青禾` 与 P02 name 的 CJK 二元组重叠，进入 KEYWORD；顺序为层优先级而非同等顺序。`rank(people,"Qinghe")` 不产生 `Qinghe Lin` 的完整 alias mention（完整 alias 不在问题内），仅有 P01 的 KEYWORD 候选；若查询为完整 `Qinghe Lin 最近` 才进入 P01 MENTION（静态依据 `_mentioned`）。
  - `[静态推导/待确认]` `QuickNote.set_people` 过滤只读人物后按 `name.casefold()` 排序（无 stem 次序），`QuickNote.stem()` 对输入文本先按 `text == name or text == stem` 返回列表中**第一个**匹配项；输入 `"林青禾"` 时无法可靠区分 P01/P02（依赖列表顺序，不能凭角色/组织/头像假设消歧），输入精确 stem 才可区分。`[产品目标]` Android 同名消歧必须保留稳定人物 ID/stem 并可明确选择，不把同名合并或静默猜第一个；`[待确认]` U02/U03/U04 与 A03 选择模型/展示消歧字段（不得假定头像或唯一组织可消歧）。`NOT_RUN`。
- **禁止变化的字段**：三人原字节与所有字段不变；不得因同名写回/合并/重命名任一文件或改 stem；不得把查询结果历史写盘。
- **拒收条件**：同名只返回一人/按 name 覆盖；同名排序伪造成除 stem 外的未冻结规则；`QuickNote` 精确同名返回第一项却宣称可可靠消歧；把 P02 的 `档案馆`、`北坡青禾` 命中到 P01；对 `rank` 的层顺序/完整名边界错误；查询结果跨库/锁后残留（产品安全目标）。
- **Linux 文件与符号**：`src/forest/search/filter.py:matches/filter_people`；`src/forest/search/retrieve.py:_mentioned/_names/rank`；`src/forest/search/tokenize.py:tokens`；`src/forest/gui/today_view.py:QuickNote.set_people/stem`；`src/forest/gui/people.py:detail_line`（仅显示 role/org/tags，不是消歧保证）；`tests/test_search.py::test_mentions_by_name_alias_and_filename` 等 `TEST_PRESENT`，未运行。
- **关联 M01–M04/Q01 与 A02**：`M03, Q01`；A02 `AS-005, AS-009；SP-032/TC-015；TC-018（锁后结果/串库与迟到回调目标）`；`[待确认]` 不假定头像/其他字段作为同名消歧依据，符合 A02 对显示敏感字段最小化的约束（TB-009/AS-009）。

#### `F02-SEARCH-C03` · 跨语言、全角/NFKC、无翻译/无词干与标签边界

- **初态**：搜索库 `[F02-TD-P01, P02, P06]`；P01 正文 `LiDAR`、alias `Qinghe Lin`；P06 name `Nadia Okoro`、alias `欧可柔`、tag `watershed`、正文 `Forestry survey and soil sampling; 记录土壤取样。`；无其他隐藏字符串依赖。
- **动作**：`filter_people` 分别查询 `"Nadia"`、`"欧可柔"`、`"Qinghe"`、`"Forestry"`、`"LiDAR"`、`"ＬｉＤＡＲ"`、`"Nadia soil"`、`"forester"`、`"watershed"`（无 tag）；`tokens("LiDAR")`、`tokens("ＬｉＤＡＲ")`；`rank(people,"ＬｉＤＡＲ")`；`rank(people,"Nadia Okoro")`、`rank(people,"欧可柔")`；只读。
- **预期结果**：
  - **过滤层** `[静态推导]` filter：`"Nadia"`→`[P06]`（name casefold）；`"欧可柔"`→`[P06]`（alias 子串）；`"Qinghe"`→`[P01]`（alias 子串）；`"Forestry"`→`[P06]`（正文 casefold）；`"LiDAR"`→`[P01]`（正文 P01；P06 无 LiDAR）；`"Nadia soil"`→`[P06]`（两个词都作为子串出现）；`"forester"`→`[]`（无翻译/无词干：`Forestry` 不包含 `forester`，中文 `林业` 不等于 `forester`）；`"watershed"`→`[]`（tag 不进入 filter haystack，正文/其他字段无该词）。
  - **过滤层** filter 全角 `"ＬｉＤＡＲ"`→`[]`：`filter.matches` 不调用 NFKC，haystack 为 ASCII `LiDAR`，全角字符经 `casefold` 仍是全角，不能匹配。`tokens("LiDAR")` 与 `tokens("ＬｉＤＡＲ")` 按源码为 `["lidar"]`（NFKC+casefold；均非 CJK、长度≥2）；停用词名单本轮未读，`lidar` 是否不在停用词表为 `[待确认]`，由 F02-2 核验（现有 `test_search.py` 相关断言仅 `TEST_PRESENT`）。
  - **排名层** `rank(people,"ＬｉＤＡＲ")`→`[P01 KEYWORD]`：tokenize 把全角折成 `lidar`；P01 正文有 `lidar`（tag `lidar` 也计入权重），P06/P02 无 `lidar`；仅 keyword 层候选 P01。`rank(people,"Nadia Okoro")`→`[P06 MENTION]`（完整 name 出现在问题）；`rank(people,"欧可柔")`→`[P06 MENTION]`（非 ASCII 完整 alias 出现在问题，`_mentioned` 使用 `in`）；`rank(people,"Nadia")` 不会因 name 完整串不在问题内而进入 MENTION，若有 token 命中只在 KEYWORD（本样本 P06 name token `nadia` 命中，顺序仍仅 P06，标注层为 KEYWORD 以核对该边界）。
  - `[产品目标]` Android 保持 filter 与 tokenizer 的规范化差异或按 A03 新契约明确变更（不得静默改语义）；不翻译查询、不把标签/别名混入错误字段；`[待确认]` 停用词资源、Unicode 版本/大小写实现跨 Kotlin/JVM 与 Python 的等价验证（F02 未冻结 Android 实现方案）。`NOT_RUN`。
- **禁止变化的字段**：三人原文件字段/正文/标签/别名/字节不变；查询无副作用、不写索引/历史/设置；不把显示名、组织或头像复制进查询结果持久化。
- **拒收条件**：把 filter 加 NFKC 后误称与源码一致且未走契约；或 tokenizer 不做 NFKC 导致全角查询错误；把 `watershed` tag 当普通查询命中；翻译/词干/重音折叠后改变集合；`rank` 把只有部分 name 的查询误判为 MENTION；`Nadia soil` 只要一个词就命中；修改样本中的中英文/别名/正文来凑结果；查询/结果持久化或锁后残留。
- **Linux 文件与符号**：`src/forest/search/filter.py:matches/filter_people`；`src/forest/search/tokenize.py:tokens/_CJK/_RUN_RE/skip stopwords`；`src/forest/search/retrieve.py:_mentioned/keyword_scores/rank`；`src/forest/vault/person.py:profile_text`；已读 `tests/test_search.py::test_tokens_chinese_bigrams_and_english_words`、`test_mentions_by_name_alias_and_filename`、`test_keyword_scoring` 为 `TEST_PRESENT`，未运行。停用词文件内容未在本轮读取，依赖停用词的具体集合标注 `[待确认]`（不虚构其内容）。
- **关联 M01–M04/Q01 与 A02**：`M03, Q01`；A02 `AS-005, AS-009；SP-032/TC-015；TC-018（锁后查询/结果无残留）`；`[待确认]` Unicode/停用词跨实现差异进入 A03/测试契约。

#### `F02-SEARCH-C04` · 检索分层、去重与空结果顺序依据

- **初态**：搜索库 `[F02-TD-P01, P02, P06]`；输入组合：
  1. `rank(people, "", manual=[], tags=[])`
  2. `rank(people, "Nadia Okoro", manual=["f02-td-lin-b"], tags=["watershed"])`
  3. `rank(people, "青禾", manual=[], tags=[])`
  4. `rank(people, "Alexander", manual=[], tags=[])`
- **动作**：只调用 `rank`（本场景只验证排名层，不混入过滤结果与 filter 排序）；核对 `MANUAL/TAG/MENTION/KEYWORD` 层、去重与 `max_keyword=10` 默认；不写回。
- **预期结果**：
  - `[静态推导]` 1 → `[]`（空查询无 manual/tag/mention/keyword）。
  - 2 → `[P02 MANUAL, P06 TAG]`：`manual` 中存在的 stem 先按给定 manual 顺序加入；TAG 层对 `watershed` 命中 P06，按 `(name.casefold(), stem)` 加入；随后 MENTION/KEYWORD 中的 P06 已被 `seen` 去重不重复；无第三项。
  - 3 → `[P01 MENTION, P02 KEYWORD]`：P01 的完整 alias `青禾` 命中 mention；P02 不进 mention（完整 name/alias 不在问题中），但 name/alias 的 CJK token `青禾` 命中关键词层；P01 已被 mention 去重，故不重复为 KEYWORD；若关键词层只有 P02 一个候选，顺序确定。分数具体浮点值不是本样本断言（只断言层、ID 与顺序键；不主张跨实现浮点逐位相等）。
  - 4 → `[]`：无 mention（无名字/别名/stem 为 `Alexander`，且无 ASCII 词边界误命中），无 token 命中关键词；验证不做翻译/别名扩展/模糊匹配。
  - `[产品目标]` Android 检索分层、去重、空结果和结果引用清理一致；`[待确认]` A03/M03 候选/分数接口是否暴露、分数跨实现容差或只比较顺序/集合，浮点与停用词资源未冻结。`NOT_RUN`。
- **禁止变化的字段**：所有人物文件/字段/正文/标签不变；不写历史、不持久化候选、不改变人物顺序源数据；去重只影响结果，不改源列表。
- **拒收条件**：层优先级错乱（如 keyword 先于 manual/tag/mention）；同 stem 重复输出；空查询返回关键词结果；将 `青禾` 的 P02 误标 MENTION 或把 P01 重复输出；`Alexander` 通过翻译/模糊/子串误命中；把过滤顺序/集合冒充排名顺序或凭空添加未定义的 tie-break；查询/结果跨锁/切库保留（产品安全目标）。
- **Linux 文件与符号**：`src/forest/search/retrieve.py:MANUAL/TAG/MENTION/KEYWORD/rank/keyword_scores/_mentioned/_names/retrieve`；`src/forest/search/tokenize.py:tokens`；`src/forest/search/filter.py`；已读 `tests/test_search.py::test_priority_layers`、`test_keyword_scoring` 为 `TEST_PRESENT`，未运行。
- **关联 M01–M04/Q01 与 A02**：`M03, Q01`；A02 `AS-009；SP-032/TC-015；TC-018（锁后结果与查询无残留引用目标）`；`[待确认]` 分数接口与停用词未冻结，不将未运行测试当通过。

### 2.4 日历/闰日/跨年场景预期（`F02-CAL-C01`–`C05`）

#### `F02-CAL-C01` · 基准业务日期 `2027-03-05`

- **初态**：`[F02-TD-P07]`；业务日期 `2027-03-05`；`birthday=1996-02-29`；`important_dates` 三条（`年度校准` 2027-01-01 yearly lead2、`闰日回访` 2024-02-28 yearly lead0、`月底归档` 2027-01-31 monthly lead3）。
- **动作**：`today.build([P07], date(2027,3,5))`；只读。
- **预期结果**：`[静态推导]` `contacts=[]`、`upcoming=[]`、`tasks=[]`、`quiet=[]`、`recent=[]`、`bad_fields=[]`、`Today.empty()==True`、`badge=0`。逐项 occurrence：生日 `_in_month(2027,2,29)=2027-02-28` 早于今天，下一个为 `2028-02-29`（days=361 > lead7 隐藏）；`年度校准` 下个 `2028-01-01`（days=302 >2 隐藏）；`闰日回访` 下个 `2028-02-28`（days=360 >0 隐藏）；`月底归档` 候选 `2027-03-31`（days=26 >3 隐藏）。`[产品目标]` Android 同日历规则与注入日期；`[待确认]` 日期语义实现/时区（仅日期，不采用系统时区）。`NOT_RUN`。
- **禁止变化字段**：P07 全部原始字节/字段（生日与重要日期列表、正文、标签、行尾）；不得写回 `dates_done/dates_skipped`。
- **拒收条件**：平年把生日显示为 3 月 1 日或 2 月 29 日；把 `闰日回访` 的 2024-02-28 原日期改成 2 月 29 日；把月度 1 月 31 日溢出到 3 月；把过期 occurrence 显示在今天；写回/自动补日期字段；把业务日期当文件 mtime。
- **Linux 文件与符号**：`src/forest/important_dates.py` `full_date/_in_month/ImportantDate.occurrence/records/decode`；`src/forest/today.py:_dates_for/build`；`src/forest/reminders.py:_important_for`。已读 `tests/test_important_dates.py` 相关测试名仅工人报告 `TEST_PRESENT`；未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, Q01`；A02 `AS-006, AS-007；SP-032/TC-015`；`GAP-015` 仅强调业务日期与 mtime/容器头分离。

#### `F02-CAL-C02` · 跨年与月度 31 日：业务日期 `2027-12-30`

- **初态**：`[F02-TD-P07]`；业务日期 `2027-12-30`。
- **动作**：`today.build([P07], date(2027,12,30))`。
- **预期结果**：`[静态推导]` `upcoming` 人物 ID 集合 `{P07}`，按排序键 `(date, kind==PLANNED, name.casefold(), title.casefold())` 得顺序：
  1. `月底归档`（kind=`date`，date=`2027-12-31`，days=1，title=`月底归档`；monthly 从 2027-01-31 取 2027-12 的 `_in_month(2027,12,31)=2027-12-31`，`1 <= lead3`）；
  2. `年度校准`（kind=`date`，date=`2028-01-01`，days=2，title=`年度校准`；yearly 从 2027-01-01 取 2028-01-01，跨年，`2 <= lead2`）。
  其他项：生日 `2028-02-29` days=61 >7 隐藏；`闰日回访` `2028-02-28` days=60 >0 隐藏；`contacts/tasks/quiet/recent=[]`、`bad_fields=[]`、`badge=0`（无 days==0 upcoming）。`[产品目标]` Android 固定日期跨年、提前量窗口与排序键一致；`[待确认]` 跨年日期本地化展示格式由 D01/UI 冻结，但底层业务日期/排序不被 UI 改写。`NOT_RUN`。
- **禁止变化字段**：P07 全部原字节/字段/日期列表/正文；不得写 `dates_done`/`dates_skipped` 或修改 `next_contact` 等不存在字段。
- **拒收条件**：跨年 occurrence 仍返回 2027-01-01（已过期）或错算 2028-02-28 为闰日生日；提前量把 lead2 的 days=3 收入或 days=2 排除；`月底归档` 被算成 2027-12-31 之外日期；排序把两项颠倒；写入任何字段。
- **Linux 文件与符号**：`important_dates.py:_in_month/ImportantDate.occurrence`（yearly/monthly、`candidate>=today` 分支、跨年 `year+1`）；`today.py:_dates_for/build` 排序键；`reminders.py:_important_for`。`TEST_PRESENT` 相关测试未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, Q01`；A02 `AS-006, AS-007；SP-032/TC-015`；`GAP-015` 时间语义分离。

#### `F02-CAL-C03` · 跨年下次出现与闰年 2 月末：业务日期 `2028-01-02`

- **初态**：`[F02-TD-P07]`；业务日期 `2028-01-02`（2028 为闰年）。
- **动作**：`today.build([P07], date(2028,1,2))`。
- **预期结果**：`[静态推导]` `upcoming=[]`（人物 ID 集合 `∅`）；`contacts/tasks/quiet/recent=[]`、`bad_fields=[]`、`badge=0`。逐项：`年度校准` 2028-01-01 已过，下个 `2029-01-01`（days=365 > lead2 隐藏）；`闰日回访` 原日期 2024-02-28，2028 年 occurrence `2028-02-28`（days=57 > lead0 隐藏）；生日 `1996-02-29` 在闰年 occurrence `2028-02-29`（days=58 > lead7 隐藏）；`月底归档` `_in_month(2028,1,31)=2028-01-31`（days=29 >3 隐藏）。`[产品目标]` Android 对应跨年后不显示已过度 occurrence，闰年 2 月 29 日正确；`[待确认]` 同 CAL-C01。`NOT_RUN`。
- **禁止变化字段**：P07 原字节/字段/正文；不得写回或修正原日期。
- **拒收条件**：把 2028-02-29 当作非法日期跳过/崩溃；把 `闰日回访` 2024-02-28 错当 2 月 29 日；已过的 `年度校准` 仍以 2028-01-01 再报；把 days=58 的生日放进 lead7；写入字段。
- **Linux 文件与符号**：`important_dates.py:full_date/_in_month/ImportantDate.occurrence`（闰年 date 构造）；`today.py:_dates_for/build`；`GUI/today_view.py` 仅文案不计结果。
- **关联 M01–M04/Q01 与 A02**：`M02, Q01`；A02 `AS-006, AS-007；SP-032/TC-015`；`GAP-015` 业务日期≠文件时间。

#### `F02-CAL-C04` · 推迟 1/3/7/30 自然日跨月/闰日/跨年与任务措辞

- **初态**：纯日期规则输入（无人物 ID，人物集合 `∅`）；常量 `POSTPONE_DAYS=(1,3,7,30)`；基准日期集合 `{2027-03-05, 2027-12-31, 2028-02-28, 2028-02-29}`；另引用 `F02-TD-P05` 的任务措辞日期（不改文件）。
- **动作**：按 `base + datetime.timedelta(days=n)` 计算四个选项；`today.build` 对任务措辞的 `promise_due` 值（见 P05/C03/C04）；不写回。
- **预期结果**：`[静态推导]`
  - `2027-03-05` → `2027-03-06`、`2027-03-08`、`2027-03-12`、`2027-04-04`
  - `2027-12-31` → `2028-01-01`、`2028-01-03`、`2028-01-07`、`2028-01-30`（跨年；+30 自然日不是自然月）
  - `2028-02-28` → `2028-02-29`、`2028-03-02`、`2028-03-06`、`2028-03-29`（闰日）
  - `2028-02-29` → `2028-03-01`、`2028-03-03`、`2028-03-07`、`2028-03-30`（闰日次日）
  - 人物 ID 集合：`∅`；顺序依据：`POSTPONE_DAYS` 声明顺序 `(1,3,7,30)` 乘自然日，不用工作日/月份编号。`[产品目标]` Android 注入日期、不依赖系统时区/时钟；`[待确认]` 日期算术库实现与 A03 类型。`NOT_RUN`。
- **禁止变化字段**：无人物文件写回；若把该规则用于真实 P01/P05 动作，必须只改批准日期字段并保留 C02/C03 列的不可变字段；不得因跨年修改生日/重要日期原始字段或任务其他文字。
- **拒收条件**：按工作日/自然月算成 2027-04-05、2028-01-31 等；闰日跳过 2 月 29 日或抛非法日期；把 30 天误写为“下月同日”；跨年日期出现年错/少一天；修改人物样本或把 `mtime` 当业务日期。
- **Linux 文件与符号**：`src/forest/today.py:POSTPONE_DAYS`；`datetime.timedelta` 语义；`src/forest/gui/today_view.py:postpone_label`（文案：“明天/3天后/一周后/一个月后”，1 的文案由 `postpone_label` 特判，4 个值由 `POSTPONE_DAYS` 生成）；`reminders.promise_due`（跨年 `2028-01-15 截止` 分支）。`TEST_PRESENT` 未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, Q01`；A02 `AS-006, AS-007；SP-032/TC-015`；`GAP-015`（业务日期/文件 mtime/容器头分离提示）。

#### `F02-CAL-C05` · 日期完成标记只隐藏当次（`mark_date`）

- **初态**：`[F02-TD-P07]`；业务日期 `2027-02-24`；初始 `today.build([P07], 2027-02-24).upcoming` 应含生日 `2027-02-28 生日`（days=4 <= lead7）；`闰日回访` lead0 days4 >0 隐藏，`月底归档` monthly 2027-02-28 days4 >3 隐藏，`年度校准` 2028-01-01 days=311 >2 隐藏；无 `dates_done`/`dates_skipped` 字段。
- **动作**：取该生日 `Upcoming` 项，调用 `today.mark_date(person, item, today.DATES_DONE, date(2027,2,24))`；再调用 `today.build([P07], date(2027,2,24))`；另以 `dates_skipped` 对同一项做独立对照（不叠加到 `dates_done` 测试）。
- **预期结果**：`[静态推导]` 生日项 `kind="birthday"`、`title=""`、`date=2027-02-28`、`days=4`、`mark="2027-02-28 生日"`；`mark_date` 通过 `Document.set` 在 frontmatter 末尾追加新键 `dates_done: [2027-02-28 生日]`（主导 LF；现有字段/正文/行尾不变），并删除该键中日期 `< 2027-02-24` 的旧 mark（本初态无）；再次 `today.build` 的 `upcoming=[]`（生日当次被隐藏，其他项仍未到 lead）；`birthday: 1996-02-29`、`important_dates` 原文、`body`、`dates_skipped` 未被改动。静态上 `dates_done` 保留 `2027-02-28 生日`；下一次 2028 年 occurrence 的 mark 为 `2028-02-29 生日`，不会因旧 mark 隐藏（测试须用独立新日期/新初态，不在本轮运行）。对 `dates_skipped` 独立动作同理写入 `[2027-02-28 生日]` 并隐藏当次，不改 `dates_done`/原字段；`BIRTHDAY_MARK` 固定 `生日`，切换界面语言仍有效（静态 `BIRTHDAY_MARK="生日"`）。`[产品目标]` Android 固定业务日期与 mark 语义、原字段不改、标记存储不自动写回其他字段；`[待确认]` A03/M04 标记/日期项类型与版本化提交。`NOT_RUN`。
- **禁止变化字段**：除新追加的 `dates_done`（或独立对照的 `dates_skipped`）键及其值外，`name/aliases/tags/role/org/f02_id/birthday/important_dates` 全部原行、字段顺序/注释/正文/行尾均不变；不得把生日或重要日期原字段删改、不得改另一 mark 键、不得改 host 时间；不得把 `dates_done` 当普通可写块列表（若其为块列表，`_set` 应抛 `NotEditable`，本样本初态无该键）。
- **拒收条件**：修改 `birthday`/`important_dates`/正文；因界面语言改变 mark 文本（生日必须 `生日`）；写入过去日期未清理或删除非日期格式的旧 mark（源码 `marks` 分支保留非本格式项；本初态无但重入需保持）；对块列表形式 `dates_done` 强行重写而不是 `NotEditable`；把标记用于隐藏其他 occurrence/其他人物；未保留原字节/行尾；把业务日期写进文件 mtime。
- **Linux 文件与符号**：`src/forest/today.py` `DATES_DONE/DATES_SKIPPED/DATE_MARK_FIELDS/BIRTHDAY_MARK/marks/_marked/_dates_for/mark_date/Upcoming.mark `; `src/forest/important_dates.py:ImportantDate.occurrence/full_date/records/decode/encode`；`src/forest/vault/frontmatter.py:Document.set/is_editable`；`src/forest/vault/person.py:set/field`；已读 `tests/test_today.py::test_upcoming_birthdays_and_dates_and_marks`、`test_marks_drop_past_entries_and_keep_others`、`test_a_block_list_is_not_rewritten`、`test_birthday_mark_is_the_same_in_english` 为 `TEST_PRESENT`，未运行。
- **关联 M01–M04/Q01 与 A02**：`M02, M04, Q01`；A02 `AS-006, AS-007；SP-032/TC-015；SP-023/TC-011（旧版本拒写）`；`GAP-015` 业务日期≠mtime 提示。

## 3. 附件、头像、交换排除与时间预期（其余 11 个 ID）

> 本节所有生成型二进制/归档/秘密材料均未本轮生成；摘要/长度一律 `PENDING_F02_2`。全部 Android 验证为 `NOT_RUN`。与 A02 `SP-050/SP-051`（既有头像无损/解码门禁与 P5 X06 排除）、`SP-003/SP-004/SP-034/SP-079`（交换成员、读回、完整成功）、`GAP-002/006/007/009/013/015` 对应。
>
> **范围报告口径（XC-06）**：根目录及 `people/` 目录本身不计入 `chosen`/`files`/`skipped`；范围内整目录跳过只计 1；范围外未枚举根项状态为 `UNKNOWN`，不得写成 0/Known(0)/干净；范围内已枚举且确认没有跳过/错误的类别写 `Known(0)`（本节及 `LIB-EMPTY`/`XFER` 的 `skipped=[]` 表示该范围内类别为 `Known(0)`，不表示范围外根项已检查）；范围内缺件或不可读直接失败，不产生正常成功摘要/回执或包摘要。
>
> **时间清单口径（XC-07）**：源清单、包内成员清单、恢复后清单三份分开，不得合并；资料业务日期（内容字节）、tar 成员 mtime、gzip 容器头 MTIME 分列，RMVAULT1 头无时间字段；`GAP-015` 保持未冻结，不放行 I05/G4。

### `F02-LIB-EMPTY-01` · 空库（无模板）

- **初态**：逻辑标准库仅非软链接空目录 `people/`；无 `_template.md`/`vault.meta`/根项；无真实文件本轮生成。
- **动作**：只读 `Library.is_library/scan`；`vaultcrypt.collect`；F02-2 后续在合法口令/临时目标下执行 `export_library`→`import_library`、`PrivateLibrary.create(source=空标准库)`→`active_files`/`export_private`（本轮不运行，不产生包/密钥/摘要）。
- **预期结果**：
  - `[静态推导]` `is_library()==True`（`people/` 非链接目录且无 `vault.meta`）；`scan()` 得 `people=[]`、`errors=[]`、`has_temporary_files=False`；`collect(root)` 返回 `chosen=[]`、`skipped=[]`（根目录不计入；范围内已知零 = `Known(0)`）；`export_library` 静态 `people=0, files=0, skipped=[]`（范围内 `Known(0)`），归档无文件成员；`import_library` 静态在新目标创建 `people/` 空目录，`files=0, people=0`；空标准库作为源创建私库时 `active_files=[]`，`export_private` 静态 `people=0, files=0, skipped=[]`（空包，范围内 `Known(0)`）；源库不被删除或修改；范围外根项未枚举状态为 `UNKNOWN`。
  - `[产品目标]` Android 空库/空导出/恢复验证须一致，仍执行完整成功判定与重认证/版本绑定；空库不应伪造成功恢复内容或明文缓存；`[待确认]` A03/I02/I04 空包表示、包内目录与校验字段，不假定接口；`NOT_RUN`。
  - 实际包字节、tar/gzip 头、摘要：未生成，`PENDING_F02_2` / 由 F01 提供正式参数基准，不虚构摘要；空包时间语义仍受 `GAP-015` 约束，**本轮不放行 I05/G4**。
- **拒收条件**：把缺 `people/` 或 `people/` 为软链接当空库（`collect` 会抛 `VaultError("not a library: no people/ directory")`，`is_library` 为假）；把空库导出/导入显示为覆盖已有目录（`check_destination` 遇非空/文件/软链接/非目录拒绝）；在包中放入任何文件/隐藏项/明文；Android 产生明文临时目录或未验证即报成功；虚构摘要/密钥/nonce。
- **Linux 文件与符号**：`src/forest/vault/library.py:Library.is_library/scan`；`src/forest/vaultcrypt.py:collect/export_library/import_library/check_destination/MAX_MEMBERS`；`src/forest/vault/encrypted.py:PrivateLibrary.create/active_files/export_private`；`src/forest/vault/check.py:run`。已读 `tests/test_vaultcrypt.py` 相关测试名（如 `test_round_trip_restores_template_and_people` 非空库；空库无专门确认测试）仅 `TEST_PRESENT`，未运行。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-003, SP-004, SP-034, SP-079；TC-007, TC-008, TC-014, TC-033；GAP-002, GAP-015`。

### `F02-LIB-EMPTY-02` · 空库（有模板）

- **初态**：逻辑标准库含 `_template.md`（字节等于 `F02-MD-00`）与非软链接空 `people/`；无 `vault.meta`；无真实文件本轮生成。
- **动作**：同 `F02-LIB-EMPTY-01` 的只读/后续导出导入核对（本轮不运行、不生成摘要）。
- **预期结果**：
  - `[静态推导]` `is_library True`；`scan.people=[]`（模板不计人物），`errors=[]`；`collect` 返回 `chosen=[("_template.md", 路径)]`、`skipped=[]`（根目录不计入；范围内 `Known(0)`）；`export_library` 静态 `people=0, files=1, skipped=[]`（`Known(0)`）；包内仅 `_template.md` 普通文件（含自动目录成员按 `pack` 规则）；`import_library` 恢复 `_template.md` 原字节并创建空 `people/`，`files=1, people=0`；私库 `active_files` 含 `_template.md` 且无 `people/` 文件，`export_private` 静态 `files=1, people=0, skipped=[]`（`Known(0)`）；模板字节原样保留无改写。
  - `[产品目标]` Android 同样保留模板字节/范围报告，空 people 与模板存在与否分离；`[待确认]` 模板缺失/符号链接策略（本样本存在合法普通模板；符号链接模板静态 `collect` 记 `skipped=[_template.md]`，非本样本初态），A03/I02；`NOT_RUN`。
  - 包字节、gzip/tar 头、实际摘要未生成：`PENDING_F02_2`；I05/G4 仍受 GAP-015 阻断，不放行。
- **拒收条件**：把模板当人物/把模板链接当普通文件跟随；丢失模板原字节或改成普通人物；源被写回；包/恢复包含其他文件；未验证显示成功；伪造摘要/头参数。
- **Linux 文件与符号**：`vaultcrypt.collect`（`_template.md` 存在/链接分支）、`export_library/import_library`；`library.is_library/scan`；`encrypted.active_files/export_private`；`check.run`。相关 `TEST_PRESENT` 未运行。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-003, SP-004, SP-034, SP-079；TC-007, TC-008, TC-014, TC-033；GAP-002, GAP-015`。

### `F02-DEL-01` · 已删除人物（回收站笔记排除、头像保留/永久删除清理）

- **初态**：逻辑标准源库 `F02-DEL-SRC` 含 `people/f02-del-ren.md`（原文见样本文件）和 `people/avatars/f02-del-ren.jpg`（字节配方 `F02-AV-01`，不写摘要）；无模板；另以同内容构建加密库源（对象加密由 F02-2/F01 后续产生）。
- **动作**：A. 将人物移入回收站（标准 `Library.trash`→`PlainTrash.trash`；加密 `PrivateLibrary.trash`）；B. 标准/加密导出/导入及 `inspect`；C. 恢复（同名冲突/无冲突）；D. 永久删除（有无同名活笔记、有无另一同名回收副本）；不写回现有源，本轮仅静态推导、`NOT_RUN`。
- **预期结果**：
  - **移入回收后**：`[静态推导]` 标准 `people/f02-del-ren.md` 不在 `people/`，移动到 `.forest-trash/<token>/f02-del-ren.md`，token 匹配 `[0-9]{10,11}-[a-f0-9]{32}-[a-f0-9]{64}`（时间戳/随机 UUID/原文件 SHA-256）；原笔记字节不变。加密库 `trash` 仅认证索引把 `people/<name>` 映射到 `.forest-trash/<token>/<name>`（同一密文对象），磁盘不能出现明文 `.forest-trash/` 目录（GAP-007）。头像 `people/avatars/f02-del-ren.jpg` 在普通回收后仍在 `people/`（标准物理存在；加密索引保留该路径对象；`read_avatar` 仍可读）。`collect` 只遍历 `_template.md` 与 `people/`，不遍历 `.forest-trash/`（范围外、不枚举）也不含回收笔记；实际 `people/` 仍有头像普通文件，故标准 `export_library` 的包/结果含头像、不含回收笔记（`people` 计数 0，`files` 按实际成员含头像；无模板）；私库 `active_files` 排除 `.forest-trash/` 但包含头像对象，故 `export_private` 同样含头像、不含回收笔记，`skipped=[]`（范围内 `Known(0)`）；`inspect` 不列回收笔记。导出/导入不能看到回收站内笔记；回收站来源不进入交换内容。业务日期（笔记内 `f02_id` 等文本）原字节不变。
  - **恢复**：标准 `remove_entry(restore=True)` 经 `renameat2(RENAME_NOREPLACE)` 将回收笔记移回 `people/`，不覆盖同名；加密 `remove_entry(restore=True)` 若 `people/<name>` 已存在抛 `FileExistsError`，否则重新认证读取对象并映射回 `people/<name>`；恢复不改变头像字节；无冲突恢复后笔记/头像字节与初态一致。冲突时失败并保留回收条目与原目标，不得覆盖。
  - **永久删除**：标准永删前先校验回收笔记 SHA-256 等于 token 末段，异常抛 `OSError("trash content changed")` 不删；删除回收文件与 token 目录；仅当无同名活笔记且无其他同名回收副本时 `Library._avatar_orphaned` 为真，调用 `remove_avatar` 删除头像；若存在新建同名活笔记或另一同名回收副本，头像必须保留。加密库永久删除仅从认证索引移除对象映射并删除无主对象；仅当索引无同名活笔记且无其他同名回收副本时移除头像对象；若索引/对象异常不得误删未提交或他人物头像（`_update` 清理忽略部分 OSError 属静态限制，产品目标应 fail-closed/报告）。`restore` 不删除头像。
  - **`[产品目标]`** Android 首版认证回收/恢复不覆盖、永久删除确认与归属校验、无明文 `.forest-trash/` 目录；已删除/回收站项不得进入交换包/恢复新库；既有合法头像/附件字节不得被重绘/剥离元数据；`[待确认]` 孤立头像在回收期间是否属于导出范围、Android 回收/恢复/永久删除接口与 UI 确认策略未在 A03/V03 冻结，不自行决定删除或保留以外的改写；`NOT_RUN`。
- **禁止变化的字段**：回收/恢复期间笔记原字节、token 内摘要、头像原始字节（含合成元数据）不得改变；不得重编码/重绘头像；不得把 `.forest-trash` 内笔记当人物/交换成员；不得删除、覆盖其他同名人物或回收副本的头像；`last_contact` 等业务字段不被回收动作改写。
- **拒收条件**：回收笔记进入交换包或新库；头像被自动重绘/制元数据/解码改写/截断；恢复覆盖现有同名；永久删除未校验内容摘要、误删活笔记/其他回收副本头像、创建明文 `.forest-trash/`（加密库）；把回收站范围外项当已枚举干净（与 EXCL-02 一致性）；把标准库回收路径测试冒充加密库证据（A02 SP-030/TC-013）；伪造摘要/包字节。
- **Linux 文件与符号**：`src/forest/vault/trash.py` `BIN/.forest-trash/TOKEN/Entry/new_entry/PlainTrash.trash/trashed/remove_entry/_move/expire`；`src/forest/vault/library.py` `Library.remove_entry/_avatar_orphaned/remove_avatar/read_avatar`；`src/forest/vault/encrypted.py` `PrivateLibrary.trash/remove_entry/active_files/read_asset`；`src/forest/vaultcrypt.py:collect/export_library/export_private/import_library`。已读 `tests/test_avatar.py::test_trash_keeps_the_picture_until_the_note_is_gone_for_good`、`test_permanent_delete_keeps_a_newer_persons_picture`、`test_permanent_delete_keeps_the_picture_of_another_trashed_copy`、`test_private_exports_carry_pictures`；仅 `TEST_PRESENT`，未运行。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-003, SP-004, SP-030, SP-034, SP-050, SP-079；TC-007, TC-008, TC-013, TC-014, TC-022, TC-033；GAP-007, GAP-009, GAP-013, GAP-015`；`SP-051`（P5 X06 不进入首版，不重绘既有头像）。

### `F02-AV-01` · 合法已有头像（带合成元数据，原字节保留）

- **初态**：生成型字节样本（当前未生成、无摘要）：合法小 JPEG，前缀 `FF D8 FF`，长度 ≤ `512*1024` 字节，像素数 ≤ `1,000,000`，嵌入合成标记 `F02-AV-01-META`/`F02-FICT-AV-01`；在 `F02-XFER-01` 中落位为 `people/avatars/f02-xfer.jpg`；单独测试可在独立临时库使用 `people/avatars/f02-av01.jpg`，不与 `f02-xfer.jpg` 指向同一文件或同库重名覆盖。
- **动作**：只读 `avatar.check_data`/`Library.read_avatar`/`scan`；标准/私库收集、导出、导入、`export_plain` 逐字节对照；`AvatarStore.image` 仅作 Linux 显示基线、不写回；本轮不执行、不生成图片、不宣称解码器安全通过。
- **预期结果**：
  - `[静态推导]` `check_data` 仅校验 JPEG 魔数与长度（不解码/不剥离元数据）；`read_avatar` 经 `files.read_file` 有界 `O_NOFOLLOW` 读取原字节；`Library.scan` 不把它当人物；`collect` 将其作为 `people/avatars/...` 普通文件纳入；`pack`/`import_library`/`PrivateLibrary.create`/`export_private`/`export_plain` 以不透明字节复制，源/包/恢复后字节完全相等（含合成元数据标记）；不调用 `gui/avatars.encode`/`render`/Qt 重绘，不删除 EXIF/COM/ICC 等任何字节；`import_library` 仅恢复文件 mode 0600/mtime 规则（mtime 见 XFER），不转换图片。头像不计入 `ExportResult.people`（仍按 `.md` 计数）；文件长度到最终包前按 `MAX_FILE`/上限由 F02-2 生成时记录，不虚构值。
  - `[产品目标]` Android 首版既有头像导入/导出/显示无损保留原字节与未改动内容，不自动重绘/重编码/删元数据；解码未独立验收时只显示姓名首字、禁用未批准解码路径、无明文缩略图缓存、头像/附件不进模型/日志；P5 X06 新选头像裁剪/重绘/去元数据不进入首版，不自动处理本样本。`[待确认]` A03 附件/头像字节句柄与显示能力验收状态；F02-2 实际生成图像细节/长度/摘要，以及解码器独立验收（仍 `NOT_RUN`）。
- **禁止变化的字段/字节**：头像文件全部原始字节（含元数据标记）在源、包内、恢复后逐字节相同；源文件不被改写/删除；笔记不因 `set_avatar`/读取而改变（本样本不执行新选头像）；不得生成缩略图/缓存/模型输入；不得宣称摘要已计算。
- **拒收条件**：任何重绘/重编码/剥离元数据/转 PNG/缩小/降质/解码后重新编码；导入导出丢失/截断/追加字节；把头像计为人物或当笔记解析；未独立验收即调用系统/第三方解码器显示；写入明文缩略图缓存或把头像送模型/日志；使用符号链接/FIFO/超限文件冒充本样本（`read_avatar` 应 `OSError`、`check_data`/`set_avatar` 应拒绝）；虚构长度/SHA-256。
- **Linux 文件与符号**：`src/forest/vault/avatar.py` `AVATAR_DIR/SUFFIX/MAX_AVATAR_BYTES/JPEG_MAGIC/file_name/relative/check_data`；`src/forest/vault/library.py` `read_avatar/_check_avatar/read_asset`；`src/forest/vault/files.py:read_file`（O_NOFOLLOW/限长）；`src/forest/vaultcrypt.py:collect/pack/import_library`；`src/forest/vault/encrypted.py:PrivateLibrary.create/active_files/read_asset/export_plain`；`src/forest/gui/avatars.py:AvatarStore.image/decode/encode/render`（Linux 现状基线，新建流程不适用于首版既定字节）。已读 `tests/test_avatar.py` 多个名字仅 `TEST_PRESENT`，未运行；`tests/test_avatar_gui.py` 未读，不引用其断言为证据。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-050, SP-051, SP-079；TC-022, TC-033, TC-008；GAP-006, GAP-002, GAP-015`；`AS-008`、`TB-002/003`，不将 X06 放入首版。

### `F02-AV-02` · JPEG 魔数但不可解码的已有头像（回退首字，原字节保留）

- **初态**：生成型精确字节（当前未生成、无摘要）：`b"\xff\xd8\xff\xe0F02-AV-02-NOT-DECODABLE\n\xff\xd9"`；逻辑路径 `people/avatars/f02-av02.jpg`；逻辑 owner 为虚构 `f02-av02`，长度 ≤512 KiB，满足 `check_data` 前缀/大小但不构成可完整解码 JPEG。
- **动作**：只读 `check_data`/`read_avatar`/`scan`；标准/私库收集、导出、导入、`export_plain` 字节对照；Linux `AvatarStore.image` 静态调用 `decode`（仅作基线，不把 Qt 解码机制移植为 Android 必须使用）；不写回、不修复。
- **预期结果**：
  - `[静态推导]` `check_data` 通过（魔数 `FF D8 FF` + 长度）；`read_avatar` 返回完全相同原字节；`scan` 忽略头像；`collect` 纳入普通文件；标准/私库导出/导入/`export_plain` 逐字节一致，不重写/不删除/不尝试修复；`AvatarStore.image` 经 `decode` 返回 `None`（声明尺寸/解码失败）→ 界面回退绘制姓名首字，不修改文件；头像原文包含 `F02-AV-02-NOT-DECODABLE` 标记必须保留。
  - `[产品目标]` Android 首版不自动重绘/重编码/删元数据/修复/解码未验收图片；无安全解码独立验收时仅显示姓名首字、禁用未批准解码路径、无明文缓存/模型输入；本样本用于证明无解码也能字节无损流转；`[待确认]` 解码独立验收状态与 Android 显示回退路径（不假定已批准解码）。`NOT_RUN`。
- **禁止变化字段**：文件所有原始字节（含魔数、ASCII 标记、末尾 `FF D9`）在源/包/恢复后一致；不得触发生成/替换/删除头像；不得写 `people/avatars` 缓存；不得修改笔记。
- **拒收条件**：因不可解码而删除/替换/修复/重采样文件；错误将其当 PNG/WebP/文本；导出失败或丢成员；在 Android 未验收时调用系统/第三方解码器显示或写缓存；虚构摘要/长度；用超 512 KiB 文件或符号链接/FIFO 替代本样本（超限/特殊读取应 `OSError`，`check_data` 超限 `ValueError`）。
- **Linux 文件与符号**：`vault/avatar.py:check_data/file_name/MAX_AVATAR_BYTES`；`vault/library.py:read_avatar/_check_avatar`；`vault/files.py:read_file`；`vaultcrypt.collect/pack/import_library`；`encrypted.PrivateLibrary.create/active_files/read_asset/export_plain`；`gui/avatars.py:AvatarStore.image/decode`。`tests/test_avatar.py` 仅 `TEST_PRESENT`，未运行。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-050, SP-051, SP-079；TC-022, TC-033；GAP-006, GAP-015`。

### `F02-ATT-01` · 已有不透明附件（原字节保留）

- **初态**：生成型精确字节（当前未生成、无摘要）：十六进制 `46 30 32 2D 41 54 54 2D 30 31 0D 0A 00 01 FF 0A`（16 字节）；逻辑路径 `people/f02-xfer/files/f02-att01.bin`；位于可见非隐藏子目录。
- **动作**：标准/私库只读收集、打包、导入、`export_plain`；`Library.scan/person_paths`；对照源/包/恢复后字节；不解析/不嗅探类型、不生成摘要预设。
- **预期结果**：
  - `[静态推导]` `collect` 把该普通文件作为 `people/f02-xfer/files/f02-att01.bin` 纳入（目录成员自动由 `pack` 按 0700 生成）；`scan/person_paths` 不把它当人物（非顶层 `.md`）；`Library.load/read_asset` 不需要解码，原字节可读；标准/私库导出/导入/`export_plain` 成员字节与长度完全相等（16 字节，含 `00 FF 0D 0A` 等非文本字节）；不改变附件内容/格式/扩展名；`ExportResult.people` 不因附件增加，`files` 按成员数计；恢复 mode/目录规则按导入规则，mtime/时间语义见 `F02-XFER-01`/`F02-TIME-01`，不把业务日期与文件时间混用；本样本路径无隐藏组件，`_allowed/_check_members` 路径白名单通过。
  - `[产品目标]` Android 首版附件不透明无损保留，不解码/不预览/不送模型/不写明文缓存或缩略图；导入导出仅受限密文操作，范围/排除/时间语义按 D-002 与 GAP-015（未冻结）；`[待确认]` A03 附件字节/成员类型与显示入口（首版是否显示附件无需解码，只保留字节；具体接口未冻结）。`NOT_RUN`。
- **禁止变化字段/字节**：16 字节原始内容在源/包/恢复后完全一致；源笔记及所在目录其他成员不被修改；不得改扩展名/类型/权限为新样本依据（保存与导出只按规则处理，不将源权限误当内容）；不得截断到文本或追加空字节；不得把文件内容送入模型/日志/UI 正文。
- **拒收条件**：任何内容/长度/换行/二进制字节变化（尤其 `00`/`FF`/`0D` 被当文本处理）；把附件当人物笔记或扫描其正文；导出跳过或当空；导入生成明文/半成品；路径包含隐藏组件/绝对/`..`/反斜杠/NUL/软链接/特殊文件时仍被接受或静默当普通附件（应按 I02/Android 目标拒绝，静态 Linux 隐藏子路径缺口见 GAP-013 记录，不得据此放行）；伪造摘要/长度。
- **Linux 文件与符号**：`vaultcrypt.collect/pack/_allowed/_check_members/import_library/data_filter`；`vault/library.py:person_paths/scan/read_asset`；`vault/files.py:read_file`；`encrypted.PrivateLibrary.create/active_files/read_asset/export_plain`。已读 `tests/test_vaultcrypt.py` 相关成员/往返测试仅 `TEST_PRESENT`，未运行；隐藏归档成员具体缺口见 GAP-013，未见专门通过测试，不假定其被拒。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-003, SP-004, SP-050, SP-079, SP-034；TC-007, TC-008, TC-014, TC-022, TC-033；GAP-002, GAP-009, GAP-013, GAP-015`。

### `F02-EXCL-01` · 整目录跳过计一（隐藏项/临时项/符号链接）

- **初态**：逻辑源库 `F02-EXCL-01-SRC` 按样本文件定义仅含 `people/`（根目录本身不计入）：`people/f02-excl-note.md`（=`F02-EXCL-NOTE`）、`people/f02-archive/.secret/hidden-a.bin`、`people/f02-archive/.secret/nested/hidden-b.bin`、`people/f02-archive/.hidden.txt`、`people/.hidden.md`、`people/.forest-abc.tmp`、符号链接 `people/f02-link.bin`（指向不存在的 `../__f02_excl01_missing_target__`，不读取）；本轮不生成树/链接。
- **动作**：标准 `vaultcrypt.collect`/`export_library`（本轮不运行、不生成包）；检查 `skipped`、包成员、错误；检查 `PrivateLibrary.create(source)` 对 `skipped` 的静态处理；导入恶意归档隐藏成员部分仅作拒绝预期（不构造包；见拒收）。
- **预期结果**：
  - `[静态推导]` `collect` 对隐藏目录 `.secret` 整项追加一条 `skipped`（路径 `people/f02-archive/.secret/`，带尾斜杠），**只计 1 条**，不进入/不递归、不读取内部 2 个文件，内部成员与数量不枚举（内容状态未知）；`.hidden.txt` 与 `.hidden.md` 各作为普通隐藏文件记入 `skipped` 一条；符号链接文件 `f02-link.bin` 因 `lstat` 非普通文件记入 `skipped` 一条；`.forest-abc.tmp` 名字以 `.forest-` 开头被直接 `continue` 跳过且**不加入 `skipped`**（GAP-009 静态差异）；普通可见 `f02-excl-note.md` 进入 `chosen`；根目录及 `people/` 本身不计入 `chosen/files/skipped`；静态 `skipped` 共 4 条（目录 1 + 隐藏文件 2 + 链接 1），内部 2 个隐藏文件不计数；`skipped` 顺序由 `os.walk` + 排序目录/文件名决定（源码逐目录排序）；`export_library` 的 `ExportResult.skipped` 继承静态行为，包不含隐藏目录/隐藏文件/链接/临时文件；`collect` 不读取隐藏目录内部内容，所以其内部不可读也不触发失败（范围/跳过定义）；范围内已知跳过按实际条数报告（静态 4；Android 另报临时项后为确定已知计数），范围外根项仍为 `UNKNOWN`；普通可见范围的可读性见 EXCL-03。
  - `[产品目标]` Android 范围报告必须准确定义类别并显示实际排除/跳过项，根目录不计，整目录跳过计一不得展开内部计数或谎称内部干净；`GAP-009` 临时项不得静默漏报，须按 D-002/TC-014 报告类别/计数（已知类别写确定值，范围内无该项写 `Known(0)`，范围外未枚举写 `UNKNOWN`）；`[待确认]` A03/I05 排除报告字段/未知状态语义，尚未冻结。`NOT_RUN`。
- **禁止变化字段/字节**：`people/f02-excl-note.md` 原字节不写不改；隐藏/临时/链接项不被读取改写或移动（源库仅在导出时只读）；不得把 `.secret/` 内文件名称/数量展开成跳过条目或算入成员数；不得把任务/来源笔记复制进包或排除报告泄露真实内容。
- **拒收条件**：把根目录/`people/` 计入 counts；把 `.secret/` 计为 N 条或 0 条而非整目录 1 条；把内部 2 个隐藏文件再计为跳过；递归/读取隐藏目录内部、跟随符号链接、将隐藏项加入包；把 `.forest-abc.tmp` 静默遗漏而不按 Android 目标报告（静态差异须登记而非放行）；把未枚举范围外状态写成 `Known(0)`/干净；`people/` 为软链接或缺失仍导出成功（应 `VaultError` 且无正常摘要）；导入归档含 `people/.hidden.md`、`people/.forest-trash/...` 等隐藏路径时 Android 必须拒绝（GAP-013；Linux 静态 `_allowed/_check_members` 未见显式拒绝隐藏成员，不能以静态通过冒称安全）；伪造跳过计数/摘要。
- **Linux 文件与符号**：`vaultcrypt.py:collect`（`os.walk(..., followlinks=False, onerror=fail)`、隐藏目录/文件、`.forest-*` 的 `TMP_PREFIX` 分支、符号链接分支）、`export_library`、`_allowed/_check_members`（GAP-013 未显式拒隐藏）；`encrypted.py:PrivateLibrary.create`（`if skipped`）；`trash.py`（范围外 `.forest-trash`）；`tests/test_vaultcrypt.py::test_hidden_files_and_symlinks_are_skipped_and_reported`（仅 `TEST_PRESENT`，未运行；该测试断言反映 `.forest-*` 静默行为）。`test_unexpected_archive_entries_are_refused` 未覆盖隐藏成员（见 GAP-013），不假设通过。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-003, SP-034, SP-079；TC-007, TC-008, TC-014, TC-033；GAP-009, GAP-013`；`AS-007/AS-011` 范围/交换内容；`GAP-015` 时间语义不在本样本放行。

### `F02-EXCL-02` · 范围外未枚举记未知（根级 `ai/`、`tools/`、`.forest-trash/` 与其他根项）

- **初态**：逻辑源库 `F02-EXCL-02-SRC` 根目录含 `_template.md`（=`F02-MD-00`）、`people/f02-excl-note.md`（=`F02-EXCL-NOTE`）、`ai/f02-old.key`、`tools/f02-readme.txt`、`.forest-trash/f02-token/old.md`、`outside-f02.txt`（范围外四项按样本文件确定性 ASCII 虚构字节；本轮不创建）。各界外目录内部内容不由导出器枚举。
- **动作**：标准 `vaultcrypt.collect`/`export_library`；静态查看 `PrivateLibrary.create(source)` 的 `collect` 使用；核对 `skipped`、范围状态与包成员；不写回、不生成包。
- **预期结果**：
  - `[静态推导]` `collect` 仅检查 `_template.md`（本样本合法普通则入 `chosen`）并只遍历 `people/`；根目录本身不计入；根级 `ai/`、`tools/`、`.forest-trash/`、`outside-f02.txt` **不被枚举/读取/遍历**；它们不出现在 `chosen`，也**不出现**在 `skipped`；`ExportResult.skipped` 对它们没有任何记录；范围内 `people/` 已实际枚举且仅有普通笔记，其 `skipped=[]` 表示 `Known(0)`；由于根级界外项未被枚举，其报告状态必须是 **`UNKNOWN`（范围外未枚举）**，不能记为“0 个排除”“Known(0)”“已检查干净”或推断其不存在；包内成员也不含这些路径（源未收集；这是按范围排除，不是已经验证内容安全）；`PrivateLibrary.create(source)` 同样只调用 `collect`，不检查根级 `ai/tools`，静态不因这些根项失败，也不把它们计入 `skipped`（已知行为/待产品决策）。
  - `[产品目标]` Android 必须按 D-002/SP-034/TC-014 明确范围与排除类别，范围外未枚举项报 `UNKNOWN`/未检查，不得用 `Known(0)`/0/干净误导；已枚举且为零的范围内类别才写 `Known(0)`；不得读取/扫描无关根目录（最小访问），但范围报告需可解释；`[待确认]` Android 新库导入/导出接口如何表示“未枚举/未知”与是否拒绝未知根项（A03/I02/I05 未冻结，不自行假设）。`NOT_RUN`。
- **禁止变化字段/字节**：`people/f02-excl-note.md` 与 `_template.md` 只读不改；界外根项不读、不写、不移动、不纳入包；不把内容或文件名写入日志/UI；不得把未枚举项伪造成已检查/已计数/Known(0)。
- **拒收条件**：把根目录本身计入成员/跳过计数；导出/扫描读取或遍历 `ai/`、`tools/`、`.forest-trash/`、任意界外根项（范围外访问）；把未枚举项报成 0/Known(0)/干净/已检查；把界外项加入包；或反过来声称因它们存在而导出必然失败（静态 `collect` 不会因这些根项失败，除非 `people/` 缺失/软链接等自身条件）；用界外内容证明“包内无泄漏”而不做包成员核对；伪造计数/摘要。
- **Linux 文件与符号**：`vaultcrypt.py:collect`（只显式检查 `root/_template.md` 与 `root/people` 后 `os.walk(people)`；`skipped` 无根级其他路径）；`export_library`；`encrypted.PrivateLibrary.create`（调用 `collect`，仅 `if skipped`/成员数）；`vaultcrypt._allowed/_check_members`（归档白名单拒绝 `ai/`/`tools/` 等作为导入成员，与源导出范围不同）；`tests/test_vaultcrypt.py::test_ai_and_tools_are_left_out`（仅 `TEST_PRESENT`，未运行）。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-034, SP-079；TC-008, TC-014, TC-033；GAP-009, GAP-015`；`AS-007/AS-011`。

### `F02-EXCL-03` · 范围内缺件或不可读则失败（不静默跳过、无正常摘要）

- **初态**：逻辑源库三个生成子型（非 root 权限）：`F02-EXCL-03-FILE` = 合法 `people/` 含可见不可读普通文件 `people/f02-unreadable.md`（=`F02-EXCL-03-UNREADABLE`，mode `0000`）与可见正常 `people/f02-excl-note.md`（=`F02-EXCL-NOTE`）；`F02-EXCL-03-DIR` = 合法 `people/` 含可见不可读目录 `people/f02-unreadable-dir/`（内部占位文件 `placeholder.md` 不读取，目录 mode `0000`）；`F02-EXCL-03-MISSING` 分为 `MISSING-PEOPLE`（库根缺 `people/`）与 `MISSING-MEMBER`（枚举后读取前确定删除已列出的可见成员 `people/f02-vanish.md` 或等价本地故障注入）。`_template.md` 可选不存在，避免干扰。
- **动作**：标准 `collect`/`export_library`；`pack`（标准读取路径）；`PrivateLibrary.create(source)`（源读取路径）；`Library.scan` 作为对照（不替代交换验证）；缺件子型执行缺目录/删除成员步骤；不写回、不生成成功包。
- **预期结果**：
  - `[静态推导]` FILE：`collect` 能 `lstat` 并向 `chosen` 纳入该可见普通文件（未打开内容）；`pack(files, reader=None)` 调 `path.read_bytes()` 读取时抛 `PermissionError`/`OSError`，异常向上传播；`export_library` 在 `_finish_export` 内先 `pack` 再 `encrypt`/`_write_new`，故目标文件**不创建**（已存在目标不被触碰；`overwrite` 无关）；不把该文件加入 `skipped`、不当作空/成功；源文件及正常笔记不变。DIR：`os.walk(..., onerror=fail)` 在枚举可见不可读目录时调用 `fail` 抛 `PermissionError`/`OSError`，`collect` 本身失败，不返回部分 `chosen` 当作成功；不静默跳过目录；不生成目标包。MISSING-PEOPLE：`collect` 对缺 `people/` 抛 `VaultError`（不是空库/不是 `Known(0)`），不生成包或正常摘要。MISSING-MEMBER：枚举后删除/读取失败必须传播失败，不把缺失成员静默跳过或写成 `Known(0)`。`PrivateLibrary.create(source)` 对 FILE：在循环 `source.read_asset(Path(name), MAX_FILE)` 处失败（`read_file` `O_NOENT...` 权限/打开失败），在最终 `_commit` 前停止；源不变、不产生可解锁完整库；静态 `dest.mkdir` 在循环前且无外层清理，目标目录/先前已写对象可能残留，Android 目标必须无可见半成品/或明确报告，不得照搬为成功（静态细节以源码为准，未运行验证）。`Library.scan` 对顶层不可读 `.md` 会捕获 `OSError` 记 `errors=("unreadable")`，但交换路径仍必须失败，不能用 scan 的错误列表当作成功导入/导出。
  - `[产品目标]` Android 导出/导入在范围内不可读或缺件时 fail-closed：保留源/目标原物、无成功回执/正常成功摘要/包摘要、无明文暂存、无可见新库、不把失败写成 `Known(0)` 跳过；返回封闭非敏感错误，不泄露路径/内容/异常原文；`[待确认]` A03 错误码与 I02/I04/I05 失败状态、外部残留报告语义。`NOT_RUN`。
- **禁止变化字段/字节**：源正常笔记/模板/不可读文件内容不被改写或删除；不尝试 `chmod` 修复源；不将不可读/缺件项静默设为跳过/空/0/`Known(0)`；导出目标既有文件不被覆盖；Android 目标不产生明文临时/部分库。
- **拒收条件**：静默跳过可见不可读文件/目录或范围内缺件并返回成功/`skipped`/正常摘要；写空包/部分包/覆盖目标；删除/改写源；把 `Library.scan` 记 `unreadable` 当作交换成功；把缺 `people/` 当空库或 `Known(0)`；以 root 身份运行绕过权限后声称失败测试通过（须用非特权用户或故障注入并记录）；异常原文/真实路径含入日志/UI；残留可见半库/明文暂存（产品安全目标）；伪造摘要/成员列表。
- **Linux 文件与符号**：`src/forest/vaultcrypt.py:collect`（`onerror=fail` 抛错）、`pack`（`path.read_bytes()` 读取失败传播）、`export_library/_finish_export`（先打包加密后写目标）、`import_library`（异常清理边界另见既有证据）；`src/forest/vault/files.py:read_file`（`os.open` 失败）；`src/forest/vault/encrypted.py:PrivateLibrary.create`（源 `read_asset` 循环早于 `_commit`；无异常清理）；`src/forest/vault/library.py:scan/load`；`tests/test_vaultcrypt.py` 仅 `TEST_PRESENT`（未见范围内不可读失败专门测试，需 F02-2 补证，不虚构通过）。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-004, SP-026, SP-034, SP-079；TC-007, TC-008, TC-014, TC-033；GAP-002, GAP-009, GAP-013, GAP-015`。

### `F02-XFER-01` · 源、包内、恢复后三份清单（标准库 / 加密库）

- **初态**：逻辑源库 `F02-XFER-SRC` 成员（详见样本文件）：`_template.md`（= `F02-MD-00`）、`people/f02-xfer.md`（含业务日期字段/正文/任务）、`people/avatars/f02-xfer.jpg`（=`F02-AV-01` 字节配方）、`people/f02-xfer/files/f02-att01.bin`（=`F02-ATT-01` 16 字节配方）。源 mtime 为 F02-2 生成时记录的非零正整数值（实际值 `PENDING_F02_2`，不虚构）；源字节长度/SHA-256 未生成前均 `PENDING_F02_2`；无真实文件本轮生成。
- **动作**：F02-2 后续分别走 `STD`（`export_library`→`inspect`/读回→`import_library` 到新空目录）与 `PRIV`（`PrivateLibrary.create(source)`→`export_private`→`inspect`/读回→`import_library` 到新空目录，另核对 `export_plain` 仅作 Linux 现状基线、Android 禁止明文导出）；本轮只定义清单与静态推导，`NOT_RUN`，不生成包/摘要/向量。
- **预期结果（三份清单分列）**：
  - **三清单与时间字段分离（XC-07）**：源清单、包内成员清单、恢复后清单分别记录，不合并为单表；资料业务日期只在内容列/内容字节，tar 成员 mtime 只在成员字段，gzip 容器头 MTIME 单列在容器头清单，RMVAULT1 头无时间字段；`GAP-015` 保留未冻结，仍不放行 I05/G4。
  - **源清单（Source）**：

| 逻辑成员路径 | 类型/内容来源 | 业务日期（内容字段，非时间戳） | 源文件 mtime | 源长度/SHA-256 |
|---|---|---|---|---|
| `_template.md` | `F02-MD-00` UTF-8 LF | 无 | F02-2 记录正整数值 `PENDING_F02_2` | 未生成，`PENDING_F02_2`（不虚构摘要） |
| `people/f02-xfer.md` | 样本文件中 UTF-8 LF 原文 | 内容保留 `1992-03-07`、`2027-03-05`、`2027-03-12`、`2027-03-02`、任务截止 `2027-03-05` | 同上，正整数值 `PENDING_F02_2` | 未生成，`PENDING_F02_2` |
| `people/avatars/f02-xfer.jpg` | `F02-AV-01` 合法 JPEG 字节（含合成元数据） | 无业务日期；合成元数据是字节内容，不按日期解析 | 同上，正整数值 `PENDING_F02_2` | 未生成，`PENDING_F02_2` |
| `people/f02-xfer/files/f02-att01.bin` | `F02-ATT-01` 16 字节不透明附件 | 无 | 同上，正整数值 `PENDING_F02_2` | 16 字节；摘要未生成，`PENDING_F02_2` |

  - **包内成员清单（Package；仅成员，不含容器头）**：标准库与私库均为同一组文件成员（`_template.md`、`people/f02-xfer.md`、`people/avatars/f02-xfer.jpg`、`people/f02-xfer/files/f02-att01.bin`）并自动含父目录成员（`people`、`people/avatars`、`people/f02-xfer`、`people/f02-xfer/files`；`pack` 对目录 `DIRTYPE`/0700，文件成员 mode 0600；`pack` 用 PAX_FORMAT）。`[静态推导]` **标准库 `export_library`（reader=None）**：文件成员 `info.mtime = int(path.stat().st_mtime)`（源正整数秒）；**私库 `export_private`（reader=`lib.read_asset`）**：`reader is not None` 故所有文件成员 `info.mtime = 0`；目录成员静态默认 `mtime=0`（`TarInfo` 默认/源码未设目录 mtime）；容器头与成员 mtime 独立（见下表）。包内每个文件内容与业务日期文字保持源字节不变；标准/私库 `skipped=[]`（范围内 `Known(0)`）；`ExportResult` 静态 `people=1, files=4`（目录不计 `files` 的 `chosen` 计数；实际包成员另含目录）；`inspect` 返回 4 个普通文件名（按实际顺序）。所有包字节长度/SHA-256 未生成 `PENDING_F02_2`；本轮不搞密码学向量。

| 包内成员 | 标准库包内 | 私库包内 | 业务日期内容（非 mtime） | 字节/摘要状态 |
|---|---|---|---|---|
| `_template.md` | 同源字节，普通文件，PAX 成员 mtime=`int(st_mtime)`（源正整数记录值） | 同源字节，普通文件，成员 mtime=`0` | 无 | 未生成；实际长度/SHA-256 `PENDING_F02_2` |
| `people/f02-xfer.md` | 同源字节，普通文件，成员 mtime=`int(st_mtime)` | 同源字节，普通文件，成员 mtime=`0` | 源内容业务日期原字节不改 | 未生成；实际长度/SHA-256 `PENDING_F02_2` |
| `people/avatars/f02-xfer.jpg` | 同源头像字节（含合成元数据），普通文件，成员 mtime=`int(st_mtime)` | 同源字节，普通文件，成员 mtime=`0` | 无业务日期字节改写 | 未生成；实际长度/SHA-256 `PENDING_F02_2` |
| `people/f02-xfer/files/f02-att01.bin` | 同源 16 字节附件，普通文件，成员 mtime=`int(st_mtime)` | 同源 16 字节附件，普通文件，成员 mtime=`0` | 无 | 16 字节；摘要未生成 `PENDING_F02_2` |
| 自动目录成员 `people`、`people/avatars`、`people/f02-xfer`、`people/f02-xfer/files` | `DIRTYPE`/0700，源码未设目录 mtime（`0`） | 同左 | 无 | 实际头/顺序 F02-2 记录 |
| 包成员汇总 | `files=4, people=1, skipped=[]`（范围内 `Known(0)`） | `files=4, people=1, skipped=[]`（范围内 `Known(0)`） | 不含业务日期作为时间字段 | 未生成；包长度/摘要 `PENDING_F02_2` |

  - **容器头清单（独立于成员清单与业务日期；不属于成员 mtime）**：

| 容器头字段 | 标准库包内 | 私库包内 | 业务日期关系 | 状态 |
|---|---|---|---|---|
| gzip 容器头 MTIME | `0`（`gzip.compress(..., mtime=0)`） | `0` | 与业务日期无关；不把 gzip 头当资料日期或成员 mtime | 实际容器头由 F02-2 生成后记录 |
| 外层 RMVAULT1 v1 头 | 仅格式/KDF 参数/salt/cipher/nonce 等；无文件名/计数/时间 | 同左；正式默认参数由 F01/Linux 提供基准 | 无时间字段 | 盐/nonce/密文随机，不在本轮生成/不虚构摘要 |

  - **恢复后清单（Restored）**：标准/私库 `import_library` 均先认证/成员检查再解包到隐藏 staging，新目录权限 0700、文件 0600（不保留源权限），完成后改名；`files=4, people=1`（按 `.md` 计人物；模板/头像/附件不计人物）；恢复后四个文件字节与业务日期文字与源完全一致（含头像合成元数据、附件 16 字节；模板与笔记无 BOM 均按样本配方原样）。**mtime 恢复规则**：`import_library` 仅当 `m.mtime` 非零才 `os.utime(target, (m.mtime, m.mtime))`；目录不单独恢复源时间（创建时当前时间）；`tar`/`gzip` 容器头解包后不被保留为文件时间。因此：标准库源 mtime 为正整数 → 成员 tar mtime 为正整数 → 恢复后 `utime` 尝试恢复为 `int` 秒（实际文件系统精度/值由 F02-2 记录，不虚构；`test_imported_files_are_private_and_keep_mtime` 仅标准库 `TEST_PRESENT` 未运行）；私库源 mtime 虽为正整数但 tar 成员 mtime=0 → 恢复跳过 `utime` → 恢复后文件为创建时当前时间，**原 mtime 不可恢复**；gzip/RMVAULT1 容器头不恢复。恢复目录应仅含 `_template.md` 与 `people/` 树（空则 `people/`），无 `.forest-trash`/隐藏项/回收/`ai/tools`/明文临时文件；源库不删除。实际恢复长度/SHA-256/当前时间值由 F02-2 记录，不虚构摘要。

| 恢复后成员 | 业务日期（内容） | 恢复后 mtime（标准库） | 恢复后 mtime（私库） | 字节/摘要状态 |
|---|---|---|---|---|
| `_template.md` | 无 | 尝试恢复为源正整数 `int` 秒（记录实际值） | 当前恢复时间（创建时；非源 mtime） | 与源逐字节等长同字节；摘要 `PENDING_F02_2` |
| `people/f02-xfer.md` | 源内容业务日期原字节不变 | 尝试恢复为源正整数 `int` 秒 | 当前恢复时间（创建时；非源 mtime） | 与源逐字节相同；摘要 `PENDING_F02_2` |
| `people/avatars/f02-xfer.jpg` | 无业务日期；合成元数据原字节保留 | 尝试恢复为源正整数 `int` 秒 | 当前恢复时间（创建时；非源 mtime） | 与源逐字节相同，不重绘/不剥元数据；摘要 `PENDING_F02_2` |
| `people/f02-xfer/files/f02-att01.bin` | 无 | 尝试恢复为源正整数 `int` 秒 | 当前恢复时间（创建时；非源 mtime） | 与源 16 字节逐字节相同；摘要 `PENDING_F02_2` |
| 自动恢复目录 `people`、`people/avatars`、`people/f02-xfer`、`people/f02-xfer/files` | 无 | 不恢复源目录时间（创建时当前时间） | 同左 | 目录 0700（根/空 people 规则按源码）；实际记录 |

  - **恢复后容器头处理（独立于恢复后成员清单，不属成员 mtime）**：gzip 容器头 MTIME 与 RMVAULT1 头解包后丢弃，不写入文件 stat 时间，不在恢复库留下头文件或明文；不与业务日期、成员 mtime 或恢复后当前时间互换。

  - **`[产品目标]`** D-002 要求源快照一致、目标密文读回、完整认证解密、成员集合/路径/字节长度/逐文件摘要、必要时间与格式语义、排除项全部一致才报成功；Linux `_finish_export` 读回仅 `decrypt`+`_check_members` 结构校验、不比对源摘要/长度/时间/格式，`export_library(verify=False)` 可跳过读回、verify 失败可能留目标（GAP-002）；私库导出不保留 mtime（GAP-015）三端时间语义未冻结，**不得声称 Linux 私库保留 mtime，也不得放行 I05/G4**。Android 首版禁止明文暂存/明文导出/源删除，外部提供方交接另受 SP-081/TC-009 约束；本组为 F02 数据清单而非实现。
  - **`[待确认]`** A03 交换清单/时间语义类型、I05 完整成功判定状态机、GAP-015 三端冻结（gzip 头时间、tar 成员 mtime、业务日期分别校验/保留/归一化/丢弃规则）及 Windows `UNKNOWN`；F02-2 实际生成包/摘要与 F01 正式参数包分工。
- **禁止变化字段/字节**：源四文件跨源/包/恢复后字节、长度、业务日期文字完全一致；头像合成元数据与附件 16 字节不得转换；不将业务日期、文件 mtime、gzip 头时间、tar 成员时间互相替换；不删除/改写源库；不把明文导出/临时文件带入 Android；不动 `F02-TD-*` 等样本原文件；不将私库 mtime=0 报告为保留原时间；不虚构 SHA-256/长度/盐/nonce。
- **拒收条件**：导出写入源库 `people/` 内目标（`export_library` 应 `VaultError`）或加密库根内（`export_private` 应 `VaultError`）；不覆盖已有目标（默认 `FileExistsError`）；导入目标非空/文件/软链接/非空目录（`DestinationNotEmpty`/`VaultError`）；成员缺失/多出/路径/长度/摘要/业务日期文字/头像或附件字节任一变化；私库称保留 `st_mtime`、恢复把 mtime=0 当 0 或当原时间；用 gzip 头时间冒充成员 mtime；把 `verify=False` 或仅结构解密当完整成功；Android 明文暂存/明文库/外部工作库；隐藏/回收/`ai/tools` 进入包；未认证流进入 gzip/tar 解析；伪造摘要/向量/结果。
- **Linux 文件与符号**：`src/forest/vaultcrypt.py` `MAGIC/VERSION/KDF_*/MAX_*/collect/pack/export_library/export_private/_finish_export/encrypt/decrypt/_members/_check_members/import_library/_write_new`；`src/forest/vault/encrypted.py` `PrivateLibrary.create/active_files/read_asset/export_plain`；`src/forest/vault/files.py:read_file`；`src/forest/vault/body.py:list_tasks`（业务日期仅内容）；已读 `tests/test_vaultcrypt.py` `test_round_trip_restores_template_and_people`、`test_imported_files_are_private_and_keep_mtime`、`test_export_file_is_private`、`test_header_holds_no_names_and_every_export_differs`、`test_real_default_parameters`、`test_wrong_passphrase_is_rejected_and_writes_nothing`、`test_tampered_file_is_rejected`、`test_import_rejects_unrepresentable_timestamp`、`test_unexpected_archive_entries_are_refused` 等为 `TEST_PRESENT`，**未运行**；A02 已记录 `test_imported_files_are_private_and_keep_mtime` 仅标准库，私库 mtime 无测试定位。
- **关联 M/Q 与 A02**：`M01, Q01（主要互操作基线）`；A02 `SP-003, SP-004, SP-021, SP-050, SP-079, SP-034；TC-007, TC-008, TC-014, TC-022, TC-033；GAP-002, GAP-006, GAP-009, GAP-013, GAP-015`；`AS-007, AS-008, AS-011, AS-017`；**本轮不放行 I05/G4**。

### `F02-TIME-01` · mtime=0 与私库导出时间语义（GAP-015 未冻结）

- **初态**：逻辑源 `F02-TIME-SRC` 的 `people/f02-time-zero.md`（样本文件原文 UTF-8 无 BOM/LF/末尾 LF），F02-2 生成后设源文件 `mtime=0`（核验 `int(st_mtime)==0`）；另以同一原文复制为非零正整数 mtime `Mpos` 的对照源（实际数值由 F02-2 记录，不虚构）。业务日期内容仅原文中的 `F02-TIME-01` 标识/正文，没有实际业务日期字段；不得把 mtime 当业务日期。本轮不生成文件/包/摘要。
- **动作**：F02-2 后续按标准路径（源 mtime=0 与 Mpos 对照）：`export_library`→检查 tar 成员 mtime/gzip 头→`import_library`→检查恢复后 `stat`；按私库路径：`PrivateLibrary.create(source)`→`export_private`→检查包成员 mtime（应为 0）/gzip 头→`import_library`→检查恢复后 `stat`。本轮仅设计预期，`NOT_RUN`。
- **预期结果**：
  - **三清单与三个时间字段分列（XC-07）**：源清单只记源 `stat`/内容业务标识；包内成员清单只记 tar 成员 mtime（标准/私库规则见下表）；gzip 容器头 MTIME 与 RMVAULT1 头单列在容器头清单；恢复后清单只记恢复后 `stat`/内容业务标识。业务日期（本样本无实际业务日期字段，仅有 `F02-TIME-01` 标识/正文）、tar 成员 mtime、gzip 头 MTIME、恢复当前时间互不替代；`GAP-015` 保持未冻结，I05/G4 仍阻断。

| 源变体 | 业务日期（内容） | 包内 tar 成员 mtime | gzip 容器头 MTIME | 恢复后 stat（现行 Linux 静态） |
|---|---|---|---|---|
| 标准库 `std-zero`（源 mtime=0） | 无业务日期字段，标识/正文不变 | `0` | `0` | 跳过 `utime`，创建时当前时间（非 0/非可恢复原时间） |
| 标准库 `std-pos`（源 mtime=`Mpos`） | 同上 | `int(Mpos)` | `0` | 尝试恢复为 `Mpos`（精度/实际值记录） |
| 私库 `priv-zero`（源 mtime=0） | 同上 | `0`（reader 路径强制 0） | `0` | 跳过 `utime`，创建时当前时间 |
| 私库 `priv-pos`（源 mtime=`Mpos`） | 同上 | `0`（reader 路径强制 0） | `0` | 跳过 `utime`，创建时当前时间（非源 `Mpos`） |

  - `[静态推导]` **标准库 mtime=0 源**：`pack` reader=None 设文件成员 `info.mtime = int(path.stat().st_mtime) = 0`；`gzip.compress(..., mtime=0)` 容器头也是 0；`import_library` 仅 `if m.mtime` 为真才 `os.utime`，因 `0` 为假跳过恢复，故恢复后文件保留创建时当前时间，**不是 0，也不是可恢复的原时间**；`mtime=0` 在包内无法与“私库强制 0”或缺失时间区分，本样本按“**无可恢复原时间**”设计，不宣称恢复了 epoch 0。**标准库 Mpos 源**：成员 mtime=`int(Mpos)`，恢复时 `utime` 设为 `Mpos`（实际精度由 F02-2 记录）。**私库 export_private（reader 路径）**：不管源文件 mtime 是 0 还是 Mpos，所有文件成员 `info.mtime=0`（`pack` `reader is not None` 分支），因此恢复时同样跳过 `utime`，得到当前时间而非原 mtime；源/包/恢复内容与业务标识字节不变；目录成员 mtime=0 且不单独恢复；gzip 头 MTIME 始终 0；外层 RMVault1 头无时间/文件名/计数（盐/nonce/密文随机，不生成/不虚构）。所有实际生成长度/SHA-256/精确当前恢复时间/源整数 mtime 均由 F02-2 生成清单记录，本文件不填造摘要。
  - `[产品目标]` Android 必须按 D-002 区分 gzip 容器头时间、tar 成员时间与资料业务日期，三端冻结哪些属于数据完整性/stat 元数据/保留/归一化/丢弃；不得声称继承 Linux 私库保留 mtime；若无法保留必要时间且影响数据语义不得静默丢字段/显示成功；**GAP-015 未冻结，I05/G4 保持阻断，本样本不放行**。`[待确认]` 三端最终时间语义（Linux/Android/Windows，Windows `UNKNOWN`）、A03 时间字段模型与错误/成功判定、F02-2 实际生成数值。
- **禁止变化字段/字节**：`people/f02-time-zero.md`（及对照源）内容字节、`name/f02_id` 等原字段、行尾、业务标识在源/包/恢复后不变；不把 mtime=0 写成业务字段，不改文件包装换行；不把恢复后的当前时间写成源时间；不把 gzip 头/成员时间篡改为业务日期；不虚构摘要/长度/盐/nonce。
- **拒收条件**：声称恢复后仍是 mtime=0 或已恢复原 mtime（实际创建时间）；把 `mtime=0` 当作“原时间确实是 0 且保留”的语义承诺；私库导出声称保留源 mtime；把 gzip 容器头 MTIME 与 tar 成员 mtime/业务日期混为一谈；用业务日期字段替代 stat 时间或反过来；未区分 `mtime!=0` 的 `utime` 条件；为满足测试改系统时间/伪造 mtime/摘要；在 GAP-015 未冻结前放行 I05/G4 或宣称跨平台时间验证通过；产生明文中间文件（Android）。
- **Linux 文件与符号**：`vaultcrypt.py:pack`（`info.mtime = int(path.stat().st_mtime) if reader is None else 0`）、`gzip.compress(..., mtime=0)`、`export_library`、`export_private`、`import_library`（`if m.mtime: os.utime(target, (m.mtime, m.mtime))`）；`encrypted.py:active_files/read_asset/export_private`；`tests/test_vaultcrypt.py::test_imported_files_are_private_and_keep_mtime` 仅标准库 `TEST_PRESENT`（未运行；未覆盖私库 `export_private` mtime，A02 GAP-015 已登记）；`test_round_trip_restores_template_and_people` 等 `TEST_PRESENT` 未运行。
- **关联 M/Q 与 A02**：`M01, Q01`；A02 `SP-004, SP-079, SP-034；TC-008, TC-033；GAP-002, GAP-015`；`AS-007, AS-011`；**GAP-015 未冻结，不放行 I05/G4**。

## 4. A03 最小数据需求（不假定 A03 接口已冻结）

> 本节只列 F02 预期需要 A03 领域契约/类型/错误码/假实现表达的**最小语义数据**，不指定类名、方法名、包名、序列化字段名或最终错误枚举值。A03 尚未冻结；契约变动应按计划提交差异及影响 ID，由契约负责人发新版，消费者不得私造兼容层。所有 Android 实现与验证均为 `NOT_RUN`。

1. **人物与文件身份**
   - 稳定人物标识（stem/逻辑 ID）必须与显示 `name` 分离；支持同名不同 ID；支持 `_template.md` 与 `people/...` 逻辑成员路径、普通文件/目录/分节类型；禁止向 UI/领域暴露真实文件系统路径和裸密钥（A02 TB-002/A03）。
   - 需要区分：人物笔记、模板、已有头像、已有附件、回收站逻辑成员、隐藏/临时/范围外成员；回收站仅逻辑/认证索引映射，不要求磁盘明文 `.forest-trash/` 路径。
2. **Markdown 字节保真与解析状态**
   - 文档需要表达：原始字节或等价行序列、UTF-8 BOM 有无、每行行尾（CRLF/LF/CR）与末尾换行有无、frontmatter 存在与是否闭合（`unclosed`/`NoFrontmatter` 类问题）、字段顺序/未知键/注释/空行/无法解释的 other/verbatim 块、可编辑标记与只读原因、解析验证失败类别（非法 UTF-8、未闭合 frontmatter、超限、结构复杂/重复键/不可编辑等）。
   - 需要支持安全自校验：未编辑逐字节往返相等；单行/字段编辑只改变批准行且保留前缀/行尾注释/行尾；新增键按主导行尾追加；`set` 前后回读校验；只读/解析失败不得静默改写。重复键、无 frontmatter、非 UTF-8、超限、复杂 YAML 结构在 Android 的目标分类需可由封闭错误/只读状态表达：`MD-05/06/07` 普通写入禁令已冻结，A/B 只读或整项拒绝为互斥待裁定（A03/M01）；非法 UTF-8 与超限必须是不同封闭错误类别，二者不得共用泛化拒绝断言（名称待 A03 冻结）。
   - 需要冲突/版本基线语义：读取时基线、带预期版本的提交、修改/删除冲突、只读拒写；不向调用方传播原始异常/内容/路径。F02 的禁止变化字段清单用于验证差异仅限批准项。
3. **今天与提醒领域数据**
   - 注入业务日期（不使用设备时钟/时区）；`due_days` 默认 7；推迟选项 `1/3/7/30` 自然日；日期只用本地日期值（无伪时间戳）。
   - 分区项需要承载：联系计划（`planned/cycle/never`、date、days、reason、last、every）；即将到来（`birthday/date/planned`、date、days、title、reason、用于完成标记的 mark 字符串）；待办（人物 ID、state open/done/cancelled、title、due、first_due、direction mine/theirs、原文行标识/基线）；安静区（kind/date/days/last/every）；最近互动（人物 ID、last/seen、days、entry、可选 exchange 行信息）；错误字段 `bad_fields`（人物 ID、字段名，非具体值）。
   - 需要明确排序键与并列规则：Today 的 contacts/upcoming/tasks/quiet/recent 各自的排序键；输入顺序并列保留语义；源码无 stem/姓名兜底的并列不得在契约中暗加次序。需要日期完成标记 `dates_done/dates_skipped` 列表与 `mark` 语义、完成/推迟/记录联系/忽略的操作结果与不可编辑拒绝（`NotEditable`/日期非法/行不匹配等封闭结果）。日期算术需覆盖闰日/跨年/月度 31 日截断。
   - 需要区分业务日期（内容字段）、文件 stat mtime、tar 成员时间、容器头时间、恢复当前时间；时间语义字段在 GAP-015 冻结前须可表达未定/未知/不保留语义，禁止默认成“全部保留”。
4. **搜索领域数据**
   - 查询输入与标签过滤分开；普通过滤的规范化语义（`casefold` + 空白切词、无 NFKC/无翻译/无词干）与关键词检索的规范化语义（先 NFKC 再 casefold、CJK 单字/二元组、非 CJK 长度规则、停用词资源）不得混为同一个未声明步骤；需要能表达停用词/Unicode 资源的版本或测试归属（本轮未读取停用词内容，`[待确认]`）。
   - 匹配字段范围：`name/aliases/stem/profile_text/body` 进入普通 haystack，`tags` 仅 tag 精确过滤；“profile_text 排除 name/aliases/tags” 需可表达或可验证；空查询/仅空白的行为；同 tag 大小写处理。
   - 检索候选需要表达人物 ID/stem、层 `MANUAL/TAG/MENTION/KEYWORD`、分数（是否暴露/精度策略待 A03）、截断/跳过与预算选择结果；去重保留首层；排序键明确。查询、候选、结果引用需绑定会话/库版本以支持锁/切库后清理（产品目标，A02 AS-009/TC-018），不得有任何持久化查询历史/缓存字段。
5. **附件、头像、交换排除与时间语义的数据**
   - 成员字节以不透明字节/受控句柄表达；不得强制解码、重绘、剥离元数据、转码或嗅探内容类型来决定首版保留。需要表达已有头像/附件与人物/笔记的逻辑关联（头像按 stem 路径语义，附件按逻辑路径）且不把头像当人物或正文。
   - 交换范围与报告需要区分：范围内包含、范围内跳过且按项计数（隐藏目录计一、隐藏普通文件/链接按项）、范围内不可读失败、范围外未枚举且状态 `UNKNOWN`（不能折叠为 0/干净）；需要避免在报告中泄露内容/真实路径；跳过/排除类别和计数的封闭表示待 A03/I05 冻结。
   - 时间语义需要分别表达源文件 mtime（可为 0、正整数、未知/不可用）、包内成员 mtime（标准整数/私库强制 0/目录 0）、容器头时间（gzip MTIME=0，RMVAULT1 头无时间字段）、资料业务日期（内容字段）、恢复后时间（当前时间/尝试恢复值/不可恢复），并支持 GAP-015 未冻结时的“待定/不声明保留”状态；恢复/导出成功判定需要源快照、目标读回、成员集合/路径/长度/摘要/时间/格式/排除项一致的最小结果数据，但**不得在本轮假定 A03/I05 接口已冻结**，也不得要求把测试样本摘要写进本设计文档（实现运行时计算）。三清单必须分开：源清单/包内成员清单/恢复后清单；业务日期、成员 mtime、gzip 头时间分开，不得合并。
   - F02-2 最小生成/校验文件清单、非特权临时根权限与无真实数据证明方案见 `DOMAIN-FIXTURES.md` 第 5 节；本轮不生成样本/摘要、不创建第三份文件。
   - 错误需要封闭、非敏感：认证失败、格式/版本不支持、资源限额、只读、不可编辑、冲突、行不匹配、取消、I/O/不可读、未验证/部分残留等语义可由 A03 错误码表达，不携带内容/真实路径/原始异常；成功回执不得只含“写完”而缺少完整验证状态（D-002/SP-079）。
   - 需要支持后续验证的样本稳定 ID/来源/字节配方与生成清单（F02-2 记录实际长度/摘要）作为测试数据，而非运行时代码字段；Android 首版不包含 AI/模型/头像解码缓存/明文暂存/明文库等路径（A02 SP-025/SP-050/SP-051/SP-078）。

## 5. 覆盖与核对要点

- **格式**：已覆盖 UTF-8 BOM、CRLF/LF/CR 混合、末尾无换行、未知键、注释、字段顺序、复杂只读结构、重复键、未闭合/无 frontmatter、非法 UTF-8、超限文件；Markdown 排版不能保真的样本（BOM、CRLF、CR、末尾无换行、非法字节、超限）均给显式字节配方，无虚构摘要；MD-05/06/07 普通写入禁令、只读/拒绝互斥待裁定与 MD-09/MD-10 分类分离见 0.5。
- **今天/搜索**：固定业务日期 `2027-03-05`；闰日与跨年另设 `2027-12-30`、`2028-01-02`、`2028-02-28`、`2028-02-29` 等明确日期；覆盖同名消歧、跨语言、空查询、完成与推迟 1/3/7/30 天、逾期、无日期；每例列人物 ID 集合、顺序依据与禁止变化字段；并列无源码确定性处明确不造顺序；搜索过滤层与排名层分开断言，不互相替代。
- **附件/头像/交换**：定义空库（有/无模板）、已删除人物、已有头像（合法/不可解码）、已有附件、隐藏项、缺件/不可读项；既有合法字节原样保留、禁自动重绘/剥离元数据/解码；XC-06 三组必测（根目录不计、整目录跳过计一、范围外未枚举 `UNKNOWN`、范围内已知零 `Known(0)`、范围内缺件或不可读失败且无正常摘要）全部列出；源/包内/恢复后三份清单分列业务日期、成员 mtime、gzip 头时间（容器头单独清单）；`mtime=0` 按无可恢复原时间设计，GAP-015 未冻结，**不放行 I05/G4**。
- **未验证声明**：本文无任何实际运行测试、构建、Android 实现、真机、解码器安全验收、密码学审查或独立审批；所有测试名仅 `TEST_PRESENT`；所有 Android 验证 `NOT_RUN`。现有 fixture 文件 `tests/fixtures/library/*` 在本轮只读尝试中被配置策略拒绝，未作为样本证据；未读取停用词文件内容；F02-2 生成/运行前不声称任何摘要、长度、mtime 实测值或包内容。

## 6. 稳定 ID 总表（与 `DOMAIN-FIXTURES.md` 双向对应）

- Markdown/格式（11）：`F02-MD-00`、`F02-MD-01`、`F02-MD-02`、`F02-MD-03`、`F02-MD-04`、`F02-MD-05`、`F02-MD-06`、`F02-MD-07`、`F02-MD-08`、`F02-MD-09`、`F02-MD-10`
- 今日/搜索/日历独立人物（9）：`F02-TD-P01`、`F02-TD-P02`、`F02-TD-P03`、`F02-TD-P04`、`F02-TD-P05`、`F02-TD-P06`、`F02-TD-P07`、`F02-TD-P08`、`F02-TD-P09`
- 今日场景（4）：`F02-TODAY-C01`、`F02-TODAY-C02`、`F02-TODAY-C03`、`F02-TODAY-C04`
- 搜索场景（4）：`F02-SEARCH-C01`、`F02-SEARCH-C02`、`F02-SEARCH-C03`、`F02-SEARCH-C04`
- 日历场景（5）：`F02-CAL-C01`、`F02-CAL-C02`、`F02-CAL-C03`、`F02-CAL-C04`、`F02-CAL-C05`
- 附件/头像/排除/交换/时间（11）：`F02-LIB-EMPTY-01`、`F02-LIB-EMPTY-02`、`F02-DEL-01`、`F02-AV-01`、`F02-AV-02`、`F02-ATT-01`、`F02-EXCL-01`、`F02-EXCL-02`、`F02-EXCL-03`、`F02-XFER-01`、`F02-TIME-01`

> 双向人工核对：本文与 `DOMAIN-FIXTURES.md` 均恰好包含上述 44 个 ID，每个 ID 两文各出现且生成清单分入基础树（19）、派生动作（16）、负例隔离目录（9）三组；唯一有意同名显示是 `F02-TD-P01`/`P02` 的「林青禾」（stem 不同）；隔离根之间共享的 `_template.md`/`people/f02-excl-note.md` 是独立字节副本、不在同一库重名出现。未发现孤立样本或孤立预期。所有未执行场景保持 `NOT_RUN`，无伪造测试/批准/摘要。

**PENDING INDEPENDENT REVIEW**
