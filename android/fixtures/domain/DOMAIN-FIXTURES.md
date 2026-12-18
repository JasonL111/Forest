# Forest Android F02 领域虚构样本定义（DOMAIN-FIXTURES）

- 任务：F02-1（领域虚构样本与预期结果设计）· 仅设计，**未生成真实文件树、二进制或密码学向量**
- 状态：**DRAFT · NOT VERIFIED · PENDING INDEPENDENT REVIEW**
- 日期：2026-12-17
- 依据基线：B0（`docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv`），以及任务说明中已合并 A02 审查提交 `b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8` 对应的 `android/planning/threat/THREAT-MODEL.md`、`SECURITY-PARITY.md`。本轮未执行 Shell、Git、网络、配置修改、安装、构建或测试；提交哈希取自任务说明，未通过 Git 复核。
- 只读依据：Linux 工作区当前源码与测试的只读提取。测试只记 `TEST_PRESENT`，未运行；全部 Android 结果为 `NOT_RUN`。
- 本轮只写本文件与 `DOMAIN-EXPECTED.md`；不创建真实目录树、二进制、图片、附件、归档包或密码学向量。F02-2 按本文件重建；F01 负责正式参数密码学向量与交换包基准，二者不得互相冒用证据。
- 本轮 F02-1 收口（依据 #67 与监制核对）：保留 44 个稳定 ID、已有预期和证据标签；集中补充生成清单、隔离规则、写入禁令/待裁定差异、XC-06/XC-07 口径与 F02-2 最小交接；仍不生成样本或摘要、不创建第三份文件。

## 0. 约定、状态标签与无重名规则

### 0.1 只用虚构资料

本文全部人名、别名、组织、地点、邮箱、事件、日期、编号、注释均为虚构。邮箱统一使用保留的 `.invalid` 域名；不写入真实联系人、真实笔记、真实头像、真实附件、真实路径或真实库内容。所有样本内稳定标记使用 `F02-*` 命名空间，便于后续唯一标记扫描。

### 0.2 三类结论口径

本文及预期文件严格区分，不把设计目标写成 Linux 现状或已实现事实：

- **`[静态推导]`**：从已读 B0 Linux 源码直接推导的行为与常量；仍未运行测试。
- **`[产品目标]`**：来自 Android 计划/A02 的必须继承或更严格目标；尚未实现、未验证，统一状态 `NOT_RUN`。
- **`[待确认]`**：接口、契约、三端时间语义或异常策略尚未冻结；不得自行假设或放行。

### 0.3 文件路径、稳定 ID 与逻辑库

- 所有样本文件路径均为逻辑路径，**本轮不创建**；文件名/人物 stem 全局唯一，重名覆盖禁止。唯一的同名显示对是有意的 `F02-TD-P01` 与 `F02-TD-P02`（都显示为「林青禾」，stem 不同）。
- 每个样本定义有稳定 ID；预期文件使用**同一 ID** 记录初态、动作、预期、拒收条件、Linux 符号及关联 M/Q/A02 条目。两组 ID 集合必须完全一致（见两文末尾双向核对）。文中 `F02-*-SRC`、`F02-EXCL-03-FILE/DIR/MISSING`、共享字节配方 `F02-EXCL-NOTE`/`F02-EXCL-03-UNREADABLE` 等仅为逻辑源库、子型、字节配方名或别名说明，不是独立样本预期 ID；独立样本 ID 严格以两文末尾 44 个总表为准。
- 逻辑库是具名样本的输入组合，不表示本轮生成目录树。例如 `LIB-TODAY-CORE = [F02-TD-P01, F02-TD-P02, F02-TD-P03, F02-TD-P04, F02-TD-P05, F02-TD-P08, F02-TD-P09]`；`LIB-SEARCH = [F02-TD-P01, F02-TD-P02, F02-TD-P06]`；具体输入在预期文件中逐例写明。
- 除另行声明字节配方外，代码块中的 Markdown 文本都是**可直接保存的虚构 UTF-8 文本**：无 BOM、每行以 LF（`0A`）结束、末尾有换行。若代码块声明了字节配方（BOM、CRLF、CR、末尾无换行、非法 UTF-8、超限文件），以字节配方为准；不能由普通编辑器排版保真的样本在条目中显式说明。
- **表内省略号、换行与转义规则**：范围写法（如 `F02-MD-00` 至 `F02-MD-10` 的列举）和表格里的 `…`/`...` 只表示引用或列举，不得成为文件内容；表格/行内代码中的 `\n`、`\r\n`、`0A` 等只是记号，不得写入字面反斜杠或字母。实际输入必须来自完整代码块、逐行字节配方、显式十六进制或列明长度的确定性规则；禁止用省略号截断、表格自动换行、Markdown 转义或编辑器“另存为”补全输入。

### 0.4 不虚构摘要与二进制

本文件不给出任何尚未生成二进制文件的长度、SHA-256 或 SHA-256 摘要；相关表格统一写 `PENDING_F02_2`（未生成、未计算）。F02-2 生成后应在独立生成清单中记录实际字节长度与摘要，且不得反向修改本文件的虚构声明。Markdown 文本样本也不预填哈希，避免把文档排版差异误当真实字节证据。

## 1. Markdown 格式、解析与写回样本（`F02-MD-*`）

以下样本覆盖未知键、注释、字段顺序、BOM、CRLF/LF/CR、末尾换行、复杂只读结构、重复键、未闭合/无 frontmatter、非法 UTF-8、超限文件。复杂结构与损坏结构分开定义；只读/拒绝依据见 `DOMAIN-EXPECTED.md` 同 ID 条目。

### `F02-MD-00` · 虚构模板 `_template.md`

- 字节配方：UTF-8，无 BOM，LF，末尾 `0A`。
- 逻辑路径：`_template.md`（唯一 `_template.md`；其他样本不得再占用此路径）。

```markdown
---
name:
aliases: []
tags: []
email:
phone: []
contact_every:
role:
org:
field:
met:
met_via:
introduced_by:
hometown:
birthday:
location:
language:
last_contact:
next_contact:
next_reason:
---

## 人物印象
## 近期关注
## 我能提供的帮助
## 专长与资源
## 往来记录
## 人情往来
## 待跟进事项
## 引荐
```

### `F02-MD-01` · 可编辑基线：LF、未知键、注释、非标准字段顺序

- 字节配方：UTF-8，无 BOM，LF，末尾 `0A`；保留行尾注释与空行。
- 逻辑路径：`people/f02-md01-lu-zhiyuan.md`。

```markdown
---
name: 陆知远
aliases: [知远, Zhiyuan Lu]
tags: [林业调查, lidar]  # 虚构标签，保留行尾注释
# 未知字段与注释行：F02-MD-01
forestry_id: F02-MD-01
favorite_tree: 水杉

email: f02.md01@example.invalid
phone: []
contact_every: 30
role: 调查员
org: 栈桥虚构林场
field: 无人机测量
met: 2026-04-12
met_via: 虚构春季研讨会
introduced_by: 周岚
hometown: 云杉镇（虚构）
birthday: 1992-03-07
location: 北坡虚构观测点
language: 中文 / English
last_contact: 2027-02-20
next_contact: 2027-03-05
next_reason: 回传春季样地清单
unknown_block: 保留原文
---

# F02-MD-01 虚构人物资料

## 人物印象
- 全部为虚构；用于多行 Markdown 与字段保真样本。
- 维护样地记录和仪器借用清单。

## 近期关注
- 春季航测进度。

## 我能提供的帮助
- 解释虚构样地编号规则。

## 专长与资源
- 无人机测量、样地照片整理。

## 往来记录
- 2027-02-20 电话 确认春季样地清单

## 人情往来
| 日期 | 类型 | 内容 | 场合 | 备注 |
|---|---|---|---|---|
| 2027-02-18 | 帮忙 | 校对虚构样地编号 | 线上 | 无金额 |

## 待跟进事项
### 我答应对方的
- [ ] 寄出样地照片（截止 2027-03-12）

## 引荐
- 无。
```

### `F02-MD-02` · UTF-8 BOM + CRLF + 行尾注释 + 未知键

- 字节配方：先将下方代码块按 UTF-8 编码；在**最前**插入字节 `EF BB BF`（UTF-8 BOM）；把每一行结尾的 LF（`0A`）替换为 CRLF（`0D 0A`），包括最后一行；不得再去掉 BOM 或转换行尾。
- 逻辑路径：`people/f02-md02-xu-qinghe.md`。
- 说明：代码块本身以 LF 展示便于阅读；真实样本以字节配方为准。

```markdown
---
name: 许清和
f02_id: F02-MD-02
favorite_tree: 香樟  # 行尾注释保留
unknown_key: BOM 与 CRLF 样本
---

## 人物印象
- 全部虚构；BOM、CRLF 与末尾换行按字节保留。
```

### `F02-MD-03` · LF + 文件末尾无换行 + 未知键

- 字节配方：UTF-8，无 BOM；各行以 LF 分隔；**最后一行末尾不写换行字节**（文件最后字节不是 `0A`）。下方代码块显示的末尾换行仅用于排版，保存时删除。
- 逻辑路径：`people/f02-md03-song-wanzhou.md`。

```markdown
---
name: 宋晚舟
f02_id: F02-MD-03
favorite_tree: 楠木
---
## 人物印象
- 文件末尾没有 LF；全部虚构。
```

### `F02-MD-04` · 混合 CRLF / LF / CR 行尾（逐行字节配方）

- 字节配方：UTF-8，无 BOM；对下方代码块按显示行拆分（含空行），逐行设置行尾：
  - 第 1 行 `---`：CRLF（`0D 0A`）
  - 第 2 行 `name: 叶知秋`：LF（`0A`）
  - 第 3 行 `f02_id: F02-MD-04`：CRLF（`0D 0A`）
  - 第 4 行 `favorite_tree: 枫杨`：CR（`0D`）
  - 第 5 行 `unknown_note: 混合行尾样本保留`：LF（`0A`）
  - 第 6 行（空行）起及最后一行：LF（`0A`），末尾保留 LF
- 逻辑路径：`people/f02-md04-ye-zhiqiu.md`。

```markdown
---
name: 叶知秋
f02_id: F02-MD-04
favorite_tree: 枫杨
unknown_note: 混合行尾样本保留

## 人物印象
- 混合 CRLF、LF、CR 的原文行尾按字节保留；全部虚构。
```

### `F02-MD-05` · 复杂结构只读字段（块列表、嵌套映射、块标量、锚点/别名、显式标签、流映射）

- 字节配方：UTF-8，无 BOM，LF，末尾 `0A`。
- 逻辑路径：`people/f02-md05-bai-yu.md`。
- 样本性质：**可加载但复杂字段只读**；不把复杂字段交给任意 YAML 类型构造器，编辑器只允许改明确可编辑的普通标量行。

```markdown
---
name: 白榆
f02_id: F02-MD-05
aliases:
  - 榆树
  - Bai Yu
nested_profile:
  region: 虚构北坡
  tags:
    - 观察
summary_block: |
  第一行虚构摘要
  第二行保留原样
anchor_value: &f02anchor 虚构锚点
alias_value: *f02anchor
tagged_value: !!str 2027-03-05
flow_map: {kind: 虚构, level: 2}
editable_note: 可以改动这一行
---
## 人物印象
- 复杂结构只为只读保真样本，全部虚构；不得自动重写或展开 YAML。
```

### `F02-MD-06` · 重复键（第一键生效、后续原文保留）

- 字节配方：UTF-8，无 BOM，LF，末尾 `0A`。
- 逻辑路径：`people/f02-md06-jiang-cheng.md`。
- 样本性质：**静态为重复键保真但歧义**；Android 目标须明确只读或整项拒绝，不得静默改写。

```markdown
---
name: 江澄
f02_id: F02-MD-06
favorite_tree: 银杏
name: 第二个名字只保留不采用
---
## 人物印象
- 重复键样本，全部虚构。
```

### `F02-MD-07` · 未闭合 frontmatter（损坏结构）

- 字节配方：UTF-8，无 BOM，LF，末尾 `0A`；没有第二个 `---` 闭合行。
- 逻辑路径：`people/f02-md07-unclosed.md`。
- 样本性质：**只读隔离**；原文完整保留，不自动补闭合行、不截正文。

```markdown
---
name: unclosed-fixture
f02_id: F02-MD-07
```

### `F02-MD-08` · 无 frontmatter（纯正文损坏/异常结构）

- 字节配方：UTF-8，无 BOM，LF，末尾 `0A`。
- 逻辑路径：`people/f02-md08-no-frontmatter.md`。
- 样本性质：**字段写入拒绝；整文件是否只读在 Linux 源码存在缺口，Android 目标待确认**。

```markdown
# 无 frontmatter 虚构样本

只有正文，没有字段分隔行。
```

### `F02-MD-09` · 非 UTF-8 字节（不能以 Markdown 文本保真，给出字节配方）

- 字节配方（不是 UTF-8 文本）：文件精确字节为
  `b"---\nname: F02-MD-09\n---\n\xff\n"`；即十六进制
  `2D 2D 2D 0A 6E 61 6D 65 3A 20 46 30 32 2D 4D 44 2D 30 39 0A 2D 2D 2D 0A FF 0A`。
  其中 `FF` 是原始字节 `0xFF`，不是合法的 UTF-8 编码字符；不得替换为 U+FFFD、GBK 或其他编码。
- 逻辑路径：`people/f02-md09-invalid-utf8.md`。
- 样本性质：**解析拒绝并隔离**；文件不得被解码改写或删除。

### `F02-MD-10` · 超限笔记（> 5 MiB，生成型字节配方，不保存全量正文）

- 字节配方：UTF-8 有效字节，无 BOM；以精确前缀 24 字节 `2D 2D 2D 0A 6E 61 6D 65 3A 20 46 30 32 2D 4D 44 2D 31 30 0A 2D 2D 2D 0A`（即 ASCII `---\nname: F02-MD-10\n---\n` 的 24 字节）开头，随后追加 `5242881 - 24 = 5242857` 个 ASCII 字节 `0x61`（`a`），使文件总长度**恰好**为 `5 * 1024 * 1024 + 1 = 5242881` 字节，末尾再追加一个 `0x0A`；即文件总长精确为 `5242882` 字节（仍大于 `MAX_NOTE_BYTES = 5242880`）。不保存这 5 MiB 正文到仓库；F02-2 在临时目录按配方生成并记录 `st_size`；`5242857` 与长度是规则常量，不是表格省略或换行记号。
- 逻辑路径：`people/f02-md10-oversize.md`。
- 样本性质：**限额拒绝/隔离**；不得截断成合法笔记或读入无上限解析。

## 2. 今天、搜索与日历样本（`F02-TD-P*`、`F02-TODAY-C*`、`F02-SEARCH-C*`、`F02-CAL-C*`）

### 2.1 固定业务日期与原则

- 主业务日期固定为 **`2027-03-05`**；闰日与跨年另设明确日期（见 `F02-CAL-C02` 至 `C04`）。
- 业务日期由调用参数注入，不依赖运行机器时钟、时区或文件名 mtime；资料中的日期是 Markdown 内容字段，不是文件系统 mtime 或归档成员时间（与 GAP-015 区分）。
- 推迟选项来自源码常量 `POSTPONE_DAYS = (1, 3, 7, 30)`，按自然日 `timedelta(days=n)` 计算；不是自然月或工作日。`GUI` 文案“一个月后”只对应 30 天。
- 以下所有 P 文件均为可直接保存的 UTF-8 Markdown 文本：无 BOM、LF、末尾 `0A`。文件名/stem 全局唯一；本文件不创建物理目录树。

### 2.2 今日/搜索原始人物资料样本

#### `F02-TD-P01` · 林青禾（同名 A；跨语言搜索；联系推迟基线）

- 逻辑路径：`people/f02-td-lin-a.md`。

```markdown
---
name: 林青禾
aliases: [青禾, Qinghe Lin]
tags: [林业调查, lidar]
contact_every: 30
role: 调查员
org: 栈桥虚构林场
field: 无人机遥感
location: 北坡虚构观测点
language: 中文 / English
last_contact: 2027-03-01
next_contact: 2027-03-05
next_reason: 回传春季样地清单
f02_id: F02-TD-P01
---

## 人物印象
- 用 LiDAR 做样地调查，负责春季航测。

## 往来记录
- 2027-03-01 电话 确认样地编号 F02-TD-P01
```

#### `F02-TD-P02` · 林青禾（同名 B；不同组织、角色与正文）

- 逻辑路径：`people/f02-td-lin-b.md`。
- 与 `F02-TD-P01` 显示名相同但 stem、组织、别名、正文不同；用于同名消歧，不得覆盖 A。

```markdown
---
name: 林青禾
aliases: [北坡青禾]
tags: [档案整理]
role: 档案员
org: 北坡虚构档案馆
field: 档案编目
location: 虚构借阅室
language: 中文
last_contact: 2027-02-01
next_contact: 2027-03-05
next_reason: 核对借阅清单
f02_id: F02-TD-P02
---

## 人物印象
- 负责借阅清单和档案编目，与 A 是不同虚构人物。

## 往来记录
- 2027-02-01 电话 确认借阅室开放时间
```

#### `F02-TD-P03` · 周岚（联系周期逾期 → 好久不见）

- 逻辑路径：`people/f02-td-zhou-lan.md`。

```markdown
---
name: 周岚
aliases: []
tags: [联络]
contact_every: 30
last_contact: 2027-01-24
role: 联络员
org: 栈桥虚构林场
f02_id: F02-TD-P03
---

## 人物印象
- 逾期联系周期样本，全部虚构。
```

#### `F02-TD-P04` · 沈砚（有联系频率但从未联系）

- 逻辑路径：`people/f02-td-shen-yan.md`。

```markdown
---
name: 沈砚
aliases: []
tags: [观察]
contact_every: 14
role: 观察员
org: 虚构北坡观察点
f02_id: F02-TD-P04
---

## 人物印象
- 有联系频率但没有 last_contact；全部虚构。
```

#### `F02-TD-P05` · 闻舟（待办、完成、取消、逾期、无日期、跨年截止）

- 逻辑路径：`people/f02-td-wen-zhou.md`。
- 含 9 条开放任务与 2 条关闭任务（`[x]` 已完成、`[-]` 已取消）；`（截止 YYYY-MM-DD）` 为任务解析的一部分。

```markdown
---
name: 闻舟
aliases: []
tags: [培训, 设备]
role: 协调员
org: 虚构春季培训组
f02_id: F02-TD-P05
---

## 人物印象
- 负责设备借用与春季培训；任务全部为虚构。

## 待跟进事项
### 我答应对方的
- [ ] 寄出样地照片（截止 2027-03-01）
- [ ] 核对春季清单（截止 2027-03-05）
- [ ] 回复设备借用邮件（截止 2027-03-06）
- [ ] 整理培训签到（截止 2027-03-08）
- [ ] 更新观测日志（截止 2027-03-12）
- [ ] 补写访谈摘要（截止 2027-04-04）
- [ ] 确认跨年场次（截止 2028-01-15）
- [ ] 无到期日的草稿
- [x] 已完成项（截止 2027-03-03）
- [-] 已取消项（截止 2027-03-02）
### 对方答应我的
- [ ] 对方回传校准表（截止 2027-03-10）
```

#### `F02-TD-P06` · Nadia Okoro（跨语言姓名/中文别名/英文正文与标签）

- 逻辑路径：`people/f02-td-nadia.md`。
- 标签 `watershed` 只用于 tag 过滤测试；正文含英文 `Forestry`、`soil` 与中文 `土壤`；不包含 `LiDAR`。

```markdown
---
name: Nadia Okoro
aliases: [欧可柔, N. Okoro]
tags: [watershed, 流域]
role: Researcher
org: 虚构流域观测站
field: 土壤取样
location: 虚构河湾样地
language: English / 中文
f02_id: F02-TD-P06
---

## 人物印象
- Forestry survey and soil sampling; 记录土壤取样。

## 往来记录
- 2027-02-28 邮件 共享虚构采样表
```

#### `F02-TD-P07` · 苏遥（闰日生日、跨年与月度重要日期）

- 逻辑路径：`people/f02-td-su-yao.md`。
- `important_dates` 为 JSON 字符串列表；生日为虚构闰日 `1996-02-29`；`月底归档` 初始日期为 1 月 31 日，按 `_in_month` 截到当月最后一天；`年度校准` 为 1 月 1 日 yearly、lead 2。

```markdown
---
name: 苏遥
aliases: []
tags: [日历]
role: 记录员
org: 虚构节气档案室
f02_id: F02-TD-P07
birthday: 1996-02-29
important_dates: ['["年度校准","2027-01-01","yearly",2]', '["闰日回访","2024-02-28","yearly",0]', '["月底归档","2027-01-31","monthly",3]']
---

## 人物印象
- 虚构日历规则样本；没有真实生日或真实事件。
```

> 注：`important_dates` 中 `闰日回访` 的原始日期为 `2024-02-28`（不是 2 月 29 日）；在 2027 年按 yearly lead=0 取 `2027-02-28`，在 2028 年取 `2028-02-28`。生日 `1996-02-29` 才按 `_in_month` 在平年归到 2 月 28 日、闰年取 2 月 29 日。该设计区分“每年固定月日截断”和“原始日期 2 月 28 日”的差异。

#### `F02-TD-P08` · 岑知夏（人情往来：未来日期、无日期、最新行）

- 逻辑路径：`people/f02-td-cen-zhixia.md`。
- `人情往来` 表含 3 行：2027-03-02（受助）、2027-03-09（未来送礼）、日期为空的无日期行；表格行原文必须保留。

```markdown
---
name: 岑知夏
aliases: []
tags: [往来]
role: 记录员
org: 虚构河湾档案室
last_contact: 2027-02-20
f02_id: F02-TD-P08
---

## 人物印象
- 记录虚构往来表格和未填写日期的行；未来行不参与今天。

## 人情往来
| 日期 | 类型 | 内容 | 场合 | 备注 |
|---|---|---|---|---|
| 2027-03-02 | 受助 | 代收快递 | 虚构门厅 | 无金额 |
| 2027-03-09 | 送礼 | 尚未发生的行 | 未来 | 不参与今天 |
|  | 帮忙 | 无日期手工行 |  | 保留 |
```

#### `F02-TD-P09` · 何晚（7 天内计划联系 + 提前提醒边界）

- 逻辑路径：`people/f02-td-he-wan.md`。
- `next_contact: 2027-03-12` 距 `2027-03-05` 为 7 天；默认 `due_days=7` 包含（`days <= due_days`），`due_days=6` 不包含。

```markdown
---
name: 何晚
aliases: [晚晚]
tags: [场地]
role: 协调员
org: 虚构河湾会场
f02_id: F02-TD-P09
next_contact: 2027-03-12
next_reason: 确认春季培训场地
---

## 人物印象
- 负责虚构场地协调与 7 天提前提醒边界样本。
```

### 2.3 场景输入索引（原始数据引用上节和 `F02-MD-*`/附件样本）

以下 ID 只定义输入/样本组合，不复制文件；预期见 `DOMAIN-EXPECTED.md` 同 ID。

| 场景 ID | 输入样本与参数 | 目的 |
|---|---|---|
| `F02-TODAY-C01` | `[F02-TD-P01, P02, P03, P04, P05, P08, P09]`，业务日期 `2027-03-05`，默认 `due_days=7`；另比较 P01/P02 输入顺序交换 | 今天各分区、同名并列、逾期、无日期、最近互动、徽标 |
| `F02-TODAY-C02` | `[F02-TD-P01]`，业务日期 `2027-03-05`，动作 `postpone_contact` 到 `+1/+3/+7/+30` 天（各自从初态独立出发） | 联系推迟 1/3/7/30 天；理由/字段不变；默认 7 天边界 |
| `F02-TODAY-C03` | `[F02-TD-P05]`，业务日期 `2027-03-05`，任务完成及对「核对春季清单」推迟 `+1/+3/+7/+30` 天（各自独立） | 任务完成/推迟、原定日期、徽标、禁止改字段 |
| `F02-TODAY-C04` | `[F02-TD-P03, P04, P05, P08]`，业务日期 `2027-03-05` | 逾期、无日期任务/无日期往来、周期与从未联系、措辞与排序 |
| `F02-SEARCH-C01` | 逻辑搜索库 `[F02-TD-P01, P02, P06]`；空查询/空白查询、tag 过滤 | 空查询过滤、空检索、tag 精确匹配 |
| `F02-SEARCH-C02` | `[F02-TD-P01, P02, P06]`；查询 `林青禾`/`栈桥`/`档案馆`/`Qinghe`/`北坡青禾`/`青禾` | 同名消歧、stem 排序、mention/keyword 差异、QuickNote 限制 |
| `F02-SEARCH-C03` | `[F02-TD-P01, P02, P06]`；`Nadia`/`欧可柔`/`Qinghe`/`Forestry`/`LiDAR`/`ＬｉＤＡＲ`/`Nadia soil`/`forester`/`watershed`、标签过滤 | 跨语言、全角/NFKC 差异、无翻译/无词干、标签与正文分离 |
| `F02-SEARCH-C04` | `[F02-TD-P01, P02, P06]`；`rank` 的手动/标签/mention/关键词优先级与边界 | 检索层顺序、空结果、去重与同层顺序依据 |
| `F02-CAL-C01` | `[F02-TD-P07]`，业务日期 `2027-03-05` | 基准日无即将到来项 |
| `F02-CAL-C02` | `[F02-TD-P07]`，业务日期 `2027-12-30` | 跨年重要日期提前量、月度 31 日与排序 |
| `F02-CAL-C03` | `[F02-TD-P07]`，业务日期 `2028-01-02` | 跨年已过后隐藏/次次出现；闰年 2 月末 |
| `F02-CAL-C04` | 纯日期规则样本（无人物）；基准日 `2027-03-05`、`2027-12-31`、`2028-02-28`、`2028-02-29` 与 `POSTPONE_DAYS` | 推迟 1/3/7/30 自然日跨月/闰日/跨年 |
| `F02-CAL-C05` | `[F02-TD-P07]`，业务日期 `2027-02-24`，生日项 `mark_date` 到 `dates_done` | 日期完成标记只隐藏当次；不写回生日字段 |

### 2.4 额外说明：年份与重要日期样本的精确值

- `F02-TD-P07` 的 `birthday: 1996-02-29` 与 `重要日期` 是对 `important_dates.py` 的 `full_date`、`_in_month`、`ImportantDate.occurrence` 的输入；年份 2027 非闰年、2028 为闰年。
- `F02-TD-P07` 在 2027-03-05 的焦点不是生日，而是证明闰日年度项在非闰年归到 2 月最后一天后已过期、下一 occurrence 跳到 2028-02-29；`F02-CAL-C02/C03` 专门验证跨年与提前量窗口。
- `F02-TD-P05` 的跨年任务 `确认跨年场次（截止 2028-01-15）` 用于 `promise_due` 跨年 ISO 输出，不用于推断 2027 年业务日期。

## 3. 附件、头像、交换排除与时间样本（`F02-LIB-*`、`F02-DEL-01`、`F02-AV-*`、`F02-ATT-01`、`F02-EXCL-*`、`F02-XFER-01`、`F02-TIME-01`）

### 3.1 通用定义

- **空库**：标准库 `people/` 必须存在、不是软链接、为目录；可无 `_template.md`、可无 `vault.meta`；加密库空库 `active_files=[]`。有模板/无模板拆成两个样本。
- **已有头像**：`people/avatars/<stem>.jpg` 普通文件；Linux `avatar.check_data` 只校验 JPEG 魔数 `FF D8 FF` 与长度 ≤ `512 * 1024` 字节，不解码、不剥离元数据；`people/avatars` 是否软链接由 `files.read_file` 的逐段 `O_NOFOLLOW` 拒绝。头像字节在来源、包内、恢复后必须原样保留；本轮不生成图片。
- **附件**：`people/` 下任意非隐藏普通文件（可位于子目录，包括 `.bin` 等），无扩展名/类型白名单；不扫描、不解码、不剥离元数据；只作为不透明字节随交换流转。本轮只在字节配方中定义，不生成二进制。
- **已删除人物**：标准库通过 `PlainTrash.trash` 把 `people/<name>` 原子移动到 `.forest-trash/<token>/<name>`；token 匹配 `[0-9]{10,11}-[a-f0-9]{32}-[a-f0-9]{64}`（删除时间、随机 ID、原内容 SHA-256）；加密库只在认证索引映射到 `.forest-trash/<token>/<name>`（同一密文对象，磁盘无明文 `.forest-trash` 目录，GAP-007）。回收站笔记不进入交换包；`people/avatars/<stem>.jpg` 在普通回收后仍留在 `people/`（除非永久删除且无同名活笔记/无其他同名回收副本才由 `remove_entry` 清理，详见预期）。
- **隐藏项与三组必测（XC-06 收口口径）**：
  1. **根目录不计入，整目录跳过计一**：根目录及 `people/` 目录本身不计入 `chosen`/`files`/`skipped`；`people/` 下以 `.` 开头的目录或符号链接目录整项记入 `skipped` 一次（路径带尾斜杠），不递归、不计内部文件数；内部内容未枚举，其状态为未知，不得宣称已检查。
  2. **范围外未枚举记未知，已知零写 Known(0)**：根目录下 `ai/`、`tools/`、`.forest-trash/` 及其他非 `_template.md`/非 `people/` 根项不由 `collect` 枚举；结果必须记 `UNKNOWN`（未枚举/未检查），不得写成“0 个/Known(0)/干净/已检查”。范围内已实际枚举并确认没有跳过/错误的类别才写 `Known(0)`，不得与范围外 `UNKNOWN` 混用。
  3. **范围内缺件或不可读则失败且无正常摘要**：范围内应存在的 `people/`/成员缺失，或本应读取/遍历的可见普通文件或目录不可读/消失时，交换失败，不静默跳过、不当作空、不产生正常成功摘要/回执/包摘要或可见成功包；隐藏/链接项因不进入故不读取其内容。
- **不虚构摘要**：头像/附件/归档包全部是生成型样本；本文件不写真实字节摘要。F02-2 生成后记录字节长度和 SHA-256；在此之前任何表格的摘要/长度都写 `PENDING_F02_2`。
- **不自动重绘/剥离元数据/解码**：Linux `gui/avatars.py` 的 `render`/`encode`/`QUALITY=88` 只属于“新建头像”旧流程，不是 Android 首版已有字节规则；Android 首版按 A02 SP-050 无损保留合法已有头像/附件，解码未独立验收时只显示姓名首字、禁用未经批准解码路径与明文缩略图缓存、头像不进模型。P5 X06 新头像不在本组样本中。

### 3.2 空库样本

#### `F02-LIB-EMPTY-01` · 空库（无模板）

- 逻辑定义：标准库 `F02-EMPTY-NO-TEMPLATE` 仅含非软链接空目录 `people/`；没有 `_template.md`、`vault.meta`、其他根项；无真实文件生成。
- 说明：同时用于加密库空源的逻辑源；不生成包/密钥/摘要。

#### `F02-LIB-EMPTY-02` · 空库（有模板）

- 逻辑定义：标准库 `F02-EMPTY-WITH-TEMPLATE` 含 `_template.md`（精确字节等于 `F02-MD-00`）与非软链接空目录 `people/`；无其他根项；无真实文件生成。

### 3.3 已删除人物样本

#### `F02-DEL-01` · 任晚移入回收站（标准库/加密库）

- 逻辑源库 `F02-DEL-SRC`：
  - `people/f02-del-ren.md`（UTF-8，无 BOM，LF，末尾 `0A`）原文：

```markdown
---
name: 任晚
f02_id: F02-DEL-01
---
## 人物印象
- 已移入回收站的虚构人物；头像在普通回收后仍保留在 people/avatars/。
```

  - `people/avatars/f02-del-ren.jpg`：头像字节使用 `F02-AV-01` 的生成配方；不写摘要，`PENDING_F02_2`。
  - 可选模板 `_template.md` 不纳入本样本（避免把模板计数混入已删除人物判断）。

### 3.4 已有头像与附件字节样本（生成型，不写摘要）

#### `F02-AV-01` · 合法已有头像（带合成元数据标记，不自动改写）

- 逻辑成员：`F02-AV-01` 定义头像字节配方；在 `F02-XFER-01` 中落位为 `people/avatars/f02-xfer.jpg`。单独测试可在独立临时库使用 `people/avatars/f02-av01.jpg`，不得与 `f02-xfer.jpg` 指向同一文件或同库重名覆盖。
- 生成配方（F02-2 执行，当前未生成）：由受控测试图像生成器按固定种子生成一张 **16×16 像素**的 RGB 合成图（像素 `(x,y)` 的 R/G/B 为 `(x*16, y*16, (x+y)*8)` 的确定性整数，不使用任何真实照片或外部图像文件），编码为**合法可解码的小 JPEG**（固定编码器版本与质量参数写入生成清单），字节以 `FF D8 FF` 开头，长度 ≤ `512 * 1024` 字节，像素数 ≤ `1,000,000`；嵌入合成注释/APP 元数据标记 ASCII `F02-AV-01-META` 和虚构唯一标记 `F02-FICT-AV-01`。允许变化：不同受控 JPEG 编码器/版本产生的实际字节、长度与 SHA-256 可在生成清单记录后变化，但必须满足上述像素/魔数/长度/标记/可解码条件，且同一生成批次内源、包内、恢复后逐字节一致；本文件不填造摘要、不声称已解码或已通过 Android 解码验收。
- 说明：Linux `check_data` 仅检查前缀与长度；F02-2 可用合法小 JPEG 同时验证导出/导入后逐字节保留与不剥离元数据，但不得把 Qt/Linux 重编码结果当作 Android 首版规则。

#### `F02-AV-02` · JPEG 魔数但不可解码的已有头像（回退首字 / 原字节保留）

- 逻辑成员：`people/avatars/f02-av02.jpg`（逻辑 owner 名 `f02-av02`；可与测试库其他人物同库，不覆盖其他文件）。
- 字节配方（精确，F02-2 生成）：`b"\xff\xd8\xff\xe0F02-AV-02-NOT-DECODABLE\n\xff\xd9"`；长度 ≤ 512 KiB；包含 JPEG 魔数但内容不是可完整解码 JPEG。
- 说明：Linux `avatar.check_data` 通过（魔数 + 长度），`Library.read_avatar` 可原字节读出；`gui/avatars.AvatarStore.image` 的 `decode` 应返回 `None` 并回退姓名首字，但该文件不得被改写、截断或替换。无摘要预填，`PENDING_F02_2`。

#### `F02-ATT-01` · 已有附件（不透明字节，原样保留）

- 逻辑成员：`people/f02-xfer/files/f02-att01.bin`。
- 字节配方（精确，F02-2 生成）：十六进制
  `46 30 32 2D 41 54 54 2D 30 31 0D 0A 00 01 FF 0A`
  （ASCII `F02-ATT-01\r\n` 后接 `00 01 FF 0A`，共 16 字节；不是文本，不按扩展名/类型解码）。本文件不写摘要；F02-2 可记录长度 16 与 SHA-256 到独立生成清单。

### 3.5 隐藏、排除与不可读三组样本

#### `F02-EXCL-01` · 整目录跳过计一（含隐藏文件/目录/临时项/符号链接）

- 逻辑源库 `F02-EXCL-01-SRC` 的 `people/` 计划包含（根目录仅 `people/`；根目录本身不计入任何计数）：
  - 普通笔记 `people/f02-excl-note.md`：字节等于共享配方 `F02-EXCL-NOTE`（见本节末完整代码块；UTF-8 无 BOM、LF、末尾 `0A`）。
  - 可见目录 `people/f02-archive/`，其中含隐藏目录 `people/f02-archive/.secret/`；`.secret/` 内固定生成两个不读取的文件：`people/f02-archive/.secret/hidden-a.bin`（精确 ASCII 字节 `F02-EXCL-01-SECRET-A` 后接一个 `0A`）与 `people/f02-archive/.secret/nested/hidden-b.bin`（精确 ASCII 字节 `F02-EXCL-01-SECRET-B` 后接一个 `0A`），仅用于证明不递归计数。
  - 隐藏普通文件 `people/f02-archive/.hidden.txt`（精确 ASCII 字节 `F02-EXCL-01-HIDDEN-TXT` 后接一个 `0A`）。
  - 隐藏 Markdown `people/.hidden.md`（精确 ASCII 字节 `F02-EXCL-01-HIDDEN-MD` 后接一个 `0A`）。
  - 临时隐藏文件 `people/.forest-abc.tmp`（精确 ASCII 字节 `F02-EXCL-01-TMP` 后接一个 `0A`）。
  - 符号链接 `people/f02-link.bin` -> 相对目标 `../__f02_excl01_missing_target__`（不存在/不读取；F02-2 在临时目录建符号链接，不跟随）。
  - 可选 `_template.md` 不纳入本样本；无真实树本轮生成。
- 计数重点：`people/` 根目录本身不计入 `chosen`/`files`/`skipped`；`people/f02-archive/.secret/` 在 `skipped` 中只计 **1** 条（目录本身），内部 2 个文件不计入 `skipped`；`.forest-abc.tmp` 被静默排除、不计入 `skipped`（GAP-009 静态差异）；隐藏普通文件与隐藏 `.md` 各一项、符号链接一项，故静态 `skipped` 共 4 条；Android 目标不得静默漏报临时项，须单独报告类别/计数。未枚举的范围外根项状态为 `UNKNOWN`；范围内实际枚举且为零的类别写 `Known(0)`。具体顺序与静态/产品差异见预期同 ID。

#### `F02-EXCL-02` · 范围外未枚举记未知

- 逻辑源库 `F02-EXCL-02-SRC`：根目录含合法 `_template.md`（字节精确等于 `F02-MD-00`）、`people/` 与 `ai/f02-old.key`、`tools/f02-readme.txt`、`.forest-trash/f02-token/old.md`、`outside-f02.txt`；四个范围外条目使用确定性 ASCII 虚构字节（按键名分别为 `F02-EXCL-02-AI-KEY`、`F02-EXCL-02-TOOL-README`、`F02-EXCL-02-TRASH-OLD`、`F02-EXCL-02-OUTSIDE`，各后接一个 `0A`，本轮不创建且生成后不读取/不枚举）。`people/` 固定仅含可见普通笔记 `people/f02-excl-note.md`（字节等于共享配方 `F02-EXCL-NOTE`，无隐藏项）。
- 重点：`collect` 只检查 `_template.md` 与遍历 `people/`；根目录本身不计入；范围外根项不枚举、不出现在 `skipped`，状态记 `UNKNOWN`（未枚举）而非 `Known(0)`/干净；范围内 `people/` 实际枚举且无跳过项，写 `Known(0)`。

#### `F02-EXCL-03` · 范围内缺件或不可读则失败

- 逻辑源库 `F02-EXCL-03-SRC` 分三个生成子型，由 F02-2 在非 root 测试用户下创建权限：
  - `F02-EXCL-03-FILE`：合法 `people/` 内可见正常笔记 `people/f02-excl-note.md`（字节等于 `F02-EXCL-NOTE`）与可见普通文件 `people/f02-unreadable.md`，后者字节等于共享配方 `F02-EXCL-03-UNREADABLE`（见本节末；本轮不生成），生成后 chmod `0000`。
  - `F02-EXCL-03-DIR`：合法 `people/` 下可见目录 `people/f02-unreadable-dir/`，其中先写入占位文件 `people/f02-unreadable-dir/placeholder.md`（精确 ASCII 字节 `F02-EXCL-03-DIR-PLACEHOLDER` 后接一个 `0A`），再把目录 chmod 为 `0000`；不读取内部占位内容。
  - `F02-EXCL-03-MISSING`：范围内缺件子型，由两类确定性子测试组成：`F02-EXCL-03-MISSING-PEOPLE` 的库根缺少应有 `people/` 目录；`F02-EXCL-03-MISSING-MEMBER` 在枚举后、读取前确定删除已列出的 `people/f02-vanish.md`（或等价本地故障注入，不读真实数据）。两者都必须失败。
- 重点：范围内可见文件读取失败、可见目录遍历失败或范围内缺件必须抛出/失败，不当作跳过/空/`Known(0)`、不输出成功包，不产生正常成功摘要/回执或包摘要。若测试以 root 运行可绕过权限，必须改用非特权用户或显式注入 I/O 错误并记录，不得用 root 结果冒充失败证据。

共享字节配方（不是独立样本 ID；本轮不生成文件）：

`F02-EXCL-NOTE`：UTF-8，无 BOM，LF，末尾 `0A`：

```markdown
---
name: 排除笔记
f02_id: F02-EXCL-01
---
## 人物印象
- 正常文件。
```

`F02-EXCL-03-UNREADABLE`：UTF-8，无 BOM，LF，末尾 `0A`：

```markdown
---
name: 不可读笔记
f02_id: F02-EXCL-03
---
## 人物印象
- 范围内可见但不可读；生成后权限 0000。
```

### 3.6 交换字节与时间清单样本

#### `F02-XFER-01` · 源、包内、恢复后三份清单（标准库/加密库）

- 逻辑源库 `F02-XFER-SRC` 成员：
  - `_template.md`：字节精确等于 `F02-MD-00`
  - `people/f02-xfer.md`：UTF-8 无 BOM、LF、末尾 `0A`，原文：

```markdown
---
name: 许行舟
f02_id: F02-XFER-01
email: f02.xfer@example.invalid
birthday: 1992-03-07
last_contact: 2027-03-05
next_contact: 2027-03-12
next_reason: 核对交换字节示例
---
## 人物印象
- 交换清单样本；全部为虚构资料，头像与附件只做原字节保留示例。
## 往来记录
- 2027-03-02 电话 业务日期字段示例
## 待跟进事项
### 我答应对方的
- [ ] 核对清单（截止 2027-03-05）
```

  - `people/avatars/f02-xfer.jpg`：字节配方同 `F02-AV-01`
  - `people/f02-xfer/files/f02-att01.bin`：字节配方同 `F02-ATT-01`
- 源 mtime 与摘要：**本轮不设置也不生成文件**；F02-2 生成时把源四个文件的 mtime 设为可记录的固定非零正整数（实际值、`st_size`、SHA-256 写入独立生成清单，不写死在本设计）；本文件所有字节摘要/长度占位均为 `PENDING_F02_2`。
- 业务日期：仅上述 Markdown 内容中的 `1992-03-07`、`2027-03-05`、`2027-03-12`、`2027-03-02`、任务截止 `2027-03-05`；头像/附件内合成元数据标记是字节内容，不是业务日期；业务日期与文件 mtime/gzip 头/RMVAULT1 头无换算关系。
- 生成方式：标准库用 `vaultcrypt.export_library` 与 `import_library`；加密库用 `PrivateLibrary.create(source=...)`、`export_private`、`import_library`（或 F02-2 未来约定的验证路径）；正式参数包由 F01/Linux 生成后再纳入，不在本轮生成密钥/密文/摘要/向量。

#### `F02-TIME-01` · mtime=0 与私库时间语义样本（GAP-015 未冻结）

- 逻辑源库 `F02-TIME-SRC`：
  - `people/f02-time-zero.md`（UTF-8，无 BOM，LF，末尾 `0A`）原文：

```markdown
---
name: 时零
f02_id: F02-TIME-01
---
## 人物印象
- mtime=0 样本，全部虚构；业务日期字段不是文件时间。
```

  - F02-2 生成该普通文件后将源文件 mtime 显式设为 `0`（epoch 秒 `0`，并核验 `int(st_mtime) == 0`；若文件系统拒绝则记录为阻塞，不伪造）。
- 另设对照：同一逻辑源文件以非零正整数 mtime `Mpos`（F02-2 记录实际值）生成一份标准库导出与一份加密库 `export_private` 导出；用于区分标准库成员 mtime 保留、私库强制 0、gzip 头始终 0。
- 本轮不生成包、不生成摘要；所有实际 mtime/摘要 `PENDING_F02_2`。

## 4. F02-2 可生成清单（44 ID 分组、共享、隔离与观察）

> 本节是 F02-2 的生成契约，**本轮不创建任何文件/目录/样本/摘要**。全部相对路径以 F02-2 的隔离临时根 `R/` 为根；实际生成值、长度、mtime、SHA-256 在 F02-2 生成清单中记录（生成前继续使用 `PENDING_F02_2`）。表中的省略号/范围/行内转义按 0.3 规则仅为记号，不是输入字节。

### 4.1 根布局、共享文件与禁止同库

- **`R/base/`（基础树/共享输入库）**：仅放正向基础文件：`_template.md`、`people/f02-md01-lu-zhiyuan.md`、`people/f02-md02-xu-qinghe.md`、`people/f02-md03-song-wanzhou.md`、`people/f02-md04-ye-zhiqiu.md`、`people/f02-td-lin-a.md`、`people/f02-td-lin-b.md`、`people/f02-td-zhou-lan.md`、`people/f02-td-shen-yan.md`、`people/f02-td-wen-zhou.md`、`people/f02-td-nadia.md`、`people/f02-td-su-yao.md`、`people/f02-td-cen-zhixia.md`、`people/f02-td-he-wan.md`、`people/avatars/f02-av01.jpg`、`people/avatars/f02-av02.jpg`、`people/f02-xfer/files/f02-att01.bin`。`R/base/` 是共享输入银行：场景只读取/复制其列出的成员；需要库根时物化到 `R/derived/<ID>/`，不得把整个 `R/base/` 当作任意导出的完整库断言。
- **`R/derived/`（派生动作）**：存放只读场景的临时库根（仅复制表中列出的 `base/people/...` 成员）和写入/导出/恢复动作的独立初态副本/输出；每个动作从独立初态出发，禁止复用已改动文件。
- **`R/negative/`（负例隔离目录）**：`R/negative/F02-MD-05/`、`R/negative/F02-MD-06/`、`R/negative/F02-MD-07/`、`R/negative/F02-MD-08/`、`R/negative/F02-MD-09/`、`R/negative/F02-MD-10/`、`R/negative/F02-EXCL-01/`、`R/negative/F02-EXCL-02/`、`R/negative/F02-EXCL-03-FILE/`、`R/negative/F02-EXCL-03-DIR/`、`R/negative/F02-EXCL-03-MISSING-PEOPLE/`、`R/negative/F02-EXCL-03-MISSING-MEMBER/` 各自独立。
- **共享字节来源**：`F02-MD-00` 的 `_template.md` 字节被 `F02-MD-00`、`F02-LIB-EMPTY-02`、`F02-XFER-01`、`F02-EXCL-02` 各自复制为独立文件（同字节、不同根，不硬链接）；`F02-AV-01` 字节配方用于 `R/base/people/avatars/f02-av01.jpg`、`R/derived/F02-XFER-01/std/people/avatars/f02-xfer.jpg`、`R/derived/F02-XFER-01/priv/people/avatars/f02-xfer.jpg`、`R/derived/F02-DEL-01/std/people/avatars/f02-del-ren.jpg` 与 `R/derived/F02-DEL-01/priv/people/avatars/f02-del-ren.jpg`（各自独立文件，不得指向同一 inode/符号链接）；`F02-ATT-01` 字节用于 `R/base/people/f02-xfer/files/f02-att01.bin` 与 XFER 各自成员副本；`F02-EXCL-NOTE` 字节用于 EXCL-01/02/03 各自 `people/f02-excl-note.md` 独立副本；TD-P01/P02/P06 共享于 Search 场景，P07 共享于 CAL 场景，Today 场景只取表中列出的子集。
- **表格路径记号**：下表 `{a,b}` 仅表示将花括号连同内容分别展开为 `a` 或 `b` 的字面路径段（例如 `{n1,n3,n7,n30}` 展开为四个目录名），花括号/逗号/星号本身不得出现在生成路径；`/` 是路径分隔符；不使用省略号、换行或转义序列拼路径。表中“只读/无新落盘”条目不得生成未列文件。
- **不应同库出现**：MD-05、MD-06、MD-07、MD-08、MD-09、MD-10 六个负例目录互不同库且不得进入 `R/base/` 或 `R/derived/` 正常库；EXCL-01、EXCL-02、EXCL-03 的各个子根互不同库且不得与正向样本混放（尤其 EXCL-02 的 `ai/`、`tools/`、`.forest-trash/`、`outside-f02.txt` 不得出现在其他库）；`F02-AV-01` 的不同落位路径不得同库同时出现或共享 inode；`F02-XFER-01` 的源、导出包、恢复目录分属不同路径，导出目标不得在源/加密库根内；`F02-TIME-01` 的 `mtime=0` 与 `Mpos`、标准库与私库变体各用独立根；P01/P02 显示名同为林青禾但 stem 不同，任何场景都不得互相覆盖/合并。

### 4.2 基础树组（19 个 ID）

| ID | 相对路径（`R/` 下） | 输入字节来源或确定性生成规则 | 动作 | 观察点 | 允许变化 |
|---|---|---|---|---|---|
| `F02-MD-00` | `base/_template.md` | 完整代码块 `F02-MD-00`，UTF-8 无 BOM、LF、末尾 `0A` | `Document.from_bytes/to_bytes`；`Library.prepare_person`/`create_person`（内存或独立副本） | 未编辑逐字节相等；模板字段/章节/新建追加字段行为按预期表 | 无（字节固定；新建对象结果按 EXPECTED） |
| `F02-MD-01` | `base/people/f02-md01-lu-zhiyuan.md` | 完整代码块 `F02-MD-01`，UTF-8 无 BOM、LF、末尾 `0A` | 读取/未知键/注释/字段顺序；`favorite_tree` 改值到独立内存副本；只读检查 | 往返逐字节相等；仅目标行变化；注释/未知键/空行保留 | 仅批准的单值编辑差异；文件字节本身固定 |
| `F02-MD-02` | `base/people/f02-md02-xu-qinghe.md` | 完整代码块 `F02-MD-02` UTF-8 编码，最前插入 `EF BB BF`，每行 LF 替换为 CRLF（含最后一行） | 字节往返；改 `favorite_tree` 行；只读检查 | BOM 保留、全 CRLF、其他行不变、往返相等 | 仅目标行值差异；BOM/换行不可变 |
| `F02-MD-03` | `base/people/f02-md03-song-wanzhou.md` | 完整代码块 `F02-MD-03` UTF-8 无 BOM，行间 LF，删除最后一行末尾的 `0A`（最后字节非 `0A`） | 往返；改 `favorite_tree`；追加 `favorite_color`；只读检查 | 末字节仍非 `0A`；新增键用主导 LF；其余字节不变 | 仅批准行/追加键差异；不得补 EOF 换行 |
| `F02-MD-04` | `base/people/f02-md04-ye-zhiqiu.md` | 完整代码块 `F02-MD-04` 逐行装配：第 1 行 `0D 0A`、第 2 行 `0A`、第 3 行 `0D 0A`、第 4 行 `0D`、第 5 行 `0A`、第 6 行及以后各行 `0A`，末行保留 `0A`；无 BOM | 往返；分别改 `name` 与 `favorite_tree`；只读检查 | 逐行行尾保留；目标行换行不变；其余行不变；主导换行 LF | 仅目标行值差异；行尾序列不可变 |
| `F02-TD-P01` | `base/people/f02-td-lin-a.md` | 完整代码块 `F02-TD-P01`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today 单人/场景；Search 过滤与排名分别执行 | 字段/正文/日期读取按预期 P01；`contacts`/`recent`/搜索命中等 | 无（只读文件字节固定） |
| `F02-TD-P02` | `base/people/f02-td-lin-b.md` | 完整代码块 `F02-TD-P02`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today 同名并列；Search 过滤与排名分别执行 | 与 P01 同显示名、不同 stem/组织/正文；不合并/不覆盖 | 无 |
| `F02-TD-P03` | `base/people/f02-td-zhou-lan.md` | 完整代码块 `F02-TD-P03`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today/提醒基线 | `CYCLE` 逾期 `days=-10`；不得改成 `next_contact` | 无 |
| `F02-TD-P04` | `base/people/f02-td-shen-yan.md` | 完整代码块 `F02-TD-P04`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today/提醒基线 | `NEVER`、`date=None`、`every=14`；不得伪造日期 | 无 |
| `F02-TD-P05` | `base/people/f02-td-wen-zhou.md` | 完整代码块 `F02-TD-P05`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today 任务/措辞；派生写入见 C03 | 11 条解析、9 条开放、状态/方向/截止/排序按预期 | 无（派生动作独立副本的批准行变化见 C03） |
| `F02-TD-P06` | `base/people/f02-td-nadia.md` | 完整代码块 `F02-TD-P06`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Search 过滤与排名分别执行 | 名字/别名/正文命中；tags 不进入普通 haystack；无 LiDAR | 无 |
| `F02-TD-P07` | `base/people/f02-td-su-yao.md` | 完整代码块 `F02-TD-P07`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；CAL 各业务日期；派生动作见 CAL-C05 | 闰日生日/important_dates/无联系频率按预期 | 无 |
| `F02-TD-P08` | `base/people/f02-td-cen-zhixia.md` | 完整代码块 `F02-TD-P08`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today/往来表 | 三行往来保留；`latest_exchange` 忽略未来/空日期行 | 无 |
| `F02-TD-P09` | `base/people/f02-td-he-wan.md` | 完整代码块 `F02-TD-P09`，UTF-8 无 BOM、LF、末尾 `0A` | 只读解析；Today `due_days=7` 与 `due_days=6` 对照 | 7 天边界包含/不包含；不伪造周期项 | 无 |
| `F02-LIB-EMPTY-01` | `derived/F02-LIB-EMPTY-01/`（仅空目录 `people/`） | 无文件；创建非软链接空目录 `people/`，无 `_template.md`/`vault.meta`/其他根项 | `Library.is_library/scan`；`collect`；导出/导入/私库空源核对 | 空库通过；`chosen=[]`、范围内 `skipped=Known(0)`、包无文件成员 | 实际目录创建时间不固定；字节层面无变化 |
| `F02-LIB-EMPTY-02` | `derived/F02-LIB-EMPTY-02/`（`_template.md` + 空 `people/`） | `_template.md` 复制 `F02-MD-00` 完整字节；空目录 `people/`；无其他根项 | 同上；模板字节核对 | 模板原字节保留；`people=[]`；模板不计人物；`skipped=Known(0)` | 无内容变化；时间/摘要记录值可变 |
| `F02-AV-01` | `base/people/avatars/f02-av01.jpg`；派生落位 `derived/F02-XFER-01/std/people/avatars/f02-xfer.jpg`、`derived/F02-XFER-01/priv/people/avatars/f02-xfer.jpg`、`derived/F02-DEL-01/std/people/avatars/f02-del-ren.jpg`、`derived/F02-DEL-01/priv/people/avatars/f02-del-ren.jpg` | 按 3.4 `F02-AV-01` 确定性配方生成（16×16 合成 RGB、合法 JPEG、魔数 `FF D8 FF`、≤512 KiB、≤1,000,000 像素、含 `F02-AV-01-META`/`F02-FICT-AV-01`） | `check_data`/`read_avatar`/`scan`；收集/导出/导入/`export_plain` 字节对照 | 合法魔数/长度；源、包、恢复字节一致；不重绘/不剥元数据、不计人物 | 编码器版本导致的 JPEG 实际字节/长度/SHA-256 可记录变化；同批次各端逐字节一致 |
| `F02-AV-02` | `base/people/avatars/f02-av02.jpg` | 精确字节 `FF D8 FF E0` + ASCII `F02-AV-02-NOT-DECODABLE` + `0A` + `FF D9`（即 3.4 配方） | `check_data`/`read_avatar`/`scan`；收集/导出/导入/`export_plain`；Linux `AvatarStore.image` 静态基线 | 魔数通过、不可解码回退首字；原字节在所有路径逐字节一致 | 无（字节固定；摘要记录） |
| `F02-ATT-01` | `base/people/f02-xfer/files/f02-att01.bin` | 精确 16 字节十六进制 `46 30 32 2D 41 54 54 2D 30 31 0D 0A 00 01 FF 0A` | 收集/打包/导入/`export_plain`；`scan/person_paths/read_asset` | 16 字节始终一致；不当人物；不按文本/扩展名解析 | 无（长度/字节固定） |

### 4.3 派生动作组（16 个 ID）

| ID | 相对路径（`R/` 下） | 输入字节来源或确定性生成规则 | 动作 | 观察点 | 允许变化 |
|---|---|---|---|---|---|
| `F02-TODAY-C01` | `derived/F02-TODAY-C01/`（需要库根时复制 `base/people/f02-td-lin-a.md`、`f02-td-lin-b.md`、`f02-td-zhou-lan.md`、`f02-td-shen-yan.md`、`f02-td-wen-zhou.md`、`f02-td-cen-zhixia.md`、`f02-td-he-wan.md`；无模板） | 上述 7 个 base 文件原字节；业务日期 `2027-03-05`、`due_days=7`；另以 P02/P01 输入交换比较 | `today.build`/`badge`；`exchanges/tasks/latest_*` | 分区集合/排序键/同名稳定并列/徽标按 EXPECTED，不改文件 | 仅预期的输入顺序交换导致同名并列顺序按输入保留；无字节变化 |
| `F02-TODAY-C02` | `derived/F02-TODAY-C02/{n1,n3,n7,n30}/people/f02-td-lin-a.md` | 四个独立目录均从 `base/people/f02-td-lin-a.md` 原字节复制；业务日期 `2027-03-05` | 各调用 `postpone_contact` 到 `+1/+3/+7/+30`，再 `today.build` | 仅 `next_contact` 值分别变 `2027-03-06/03-08/03-12/04-04`；其他字段/字节不变；`upcoming` 30 天不入 | 仅 `next_contact` 行批准差异；文件实际 mtime/摘要记录 |
| `F02-TODAY-C03` | `derived/F02-TODAY-C03/{done,n1,n3,n7,n30}/people/f02-td-wen-zhou.md` | 五个独立目录均从 `base/people/f02-td-wen-zhou.md` 原字节复制；业务日期 `2027-03-05` | done：目标任务标 `[x]`；n1/n3/n7/n30：目标任务 `postpone_task`；各再 `build`/`promise_due` | 仅目标行批准变化；其他 10 条任务/frontmatter/正文不变；`badge` 与 `promise_due` 按预期；并列不造序 | 仅目标行 `[ ]`/截止/原定批准差异；时间/摘要记录 |
| `F02-TODAY-C04` | `derived/F02-TODAY-C04/`（只读取 `base/people/f02-td-zhou-lan.md`、`f02-td-shen-yan.md`、`f02-td-wen-zhou.md`、`f02-td-cen-zhixia.md`；需要时独立复制） | 四个 base 文件原字节；业务日期 `2027-03-05` | `today.build`；`promise_due`；`latest_exchange`/`list_exchanges` | 逾期/无日期/措辞/最近往来按 EXPECTED；不写回 | 无字节变化 |
| `F02-SEARCH-C01` | 无新落盘（只读 `base/people/f02-td-lin-a.md`、`f02-td-lin-b.md`、`f02-td-nadia.md`） | 三个 base 文件原字节；查询 `""`/空白；tag `None`/`watershed`/`不存在` | **过滤**：`matches/filter_people`；**排名**：`rank/retrieve` | 过滤集合/排序键与排名层/结果分别记录；空查询过滤全部、排名空；tag 不进普通 haystack | 无文件变化；仅断言源定义顺序键 |
| `F02-SEARCH-C02` | 无新落盘（同 Search 库三个 base 文件） | 三个 base 文件原字节；查询按场景表列出的各值 | 过滤与排名分别执行；静态查看 `QuickNote` 同名限制 | 同名消歧、stem 排序、mention/keyword 边界、QuickNote 行为按 EXPECTED；不改写 | 无文件变化；未定义 tie 不造顺序 |
| `F02-SEARCH-C03` | 无新落盘（同 Search 库三个 base 文件） | 三个 base 文件原字节；跨语言/全角/标签查询按场景表 | 过滤、`tokenize.tokens`、排名分别执行 | 过滤与 NFKC 差异、无翻译/无词干、标签边界按 EXPECTED；停用词依赖标 `[待确认]` | 无文件变化；不新增顺序断言 |
| `F02-SEARCH-C04` | 无新落盘（同 Search 库三个 base 文件） | 三个 base 文件原字节；四组 manual/tags/query 输入按场景表 | 只调用 `rank`；对照层优先级/去重/`max_keyword` | MANUAL/TAG/MENTION/KEYWORD 层、去重、空结果按 EXPECTED；不混入 filter 顺序 | 无文件变化；不固定浮点分数值 |
| `F02-CAL-C01` | `derived/F02-CAL-C01/`（只读 `base/people/f02-td-su-yao.md`，需要时复制） | `base/people/f02-td-su-yao.md` 原字节；业务日期 `2027-03-05` | `today.build` | `empty=True`、`badge=0`、occurrence 隐藏按 EXPECTED | 无字节变化 |
| `F02-CAL-C02` | `derived/F02-CAL-C02/`（只读/复制 P07） | 同 P07 原字节；业务日期 `2027-12-30` | `today.build` | `月底归档`、`年度校准` 顺序/提前量按 EXPECTED | 无字节变化 |
| `F02-CAL-C03` | `derived/F02-CAL-C03/`（只读/复制 P07） | 同 P07 原字节；业务日期 `2028-01-02` | `today.build` | 跨年后隐藏与闰年 2 月末 occurrence 按 EXPECTED | 无字节变化 |
| `F02-CAL-C04` | 无文件（纯日期规则） | 无人物文件；基准日期集合 `2027-03-05/2027-12-31/2028-02-28/2028-02-29`；`POSTPONE_DAYS=(1,3,7,30)` | `base + timedelta(days=n)`；对照 `promise_due` 措辞 | 16 个日期偏移全部按 EXPECTED；不使用系统时区/时钟 | 无文件；仅日期文本按预期 |
| `F02-CAL-C05` | `derived/F02-CAL-C05/done/people/f02-td-su-yao.md` 与 `derived/F02-CAL-C05/skipped/people/f02-td-su-yao.md` | 两个独立目录均从 `base/people/f02-td-su-yao.md` 原字节复制；业务日期 `2027-02-24` | 分别 `mark_date` 写 `dates_done` 或 `dates_skipped`；再 `today.build` | 仅追加对应 mark 键；生日/important_dates/正文/其他键不变；当次隐藏、次年不受旧 mark 影响 | 仅批准的新键追加差异；实际 mtime/摘要记录 |
| `F02-DEL-01` | `derived/F02-DEL-01/std/` 与 `derived/F02-DEL-01/priv/`；各含 `people/f02-del-ren.md`、`people/avatars/f02-del-ren.jpg`；动作副本在独立子目录 | `people/f02-del-ren.md` 按 3.3 完整代码块字节；头像按 `F02-AV-01` 配方生成；无模板；私库由源复制创建（F02-2/F01 后才产生密文对象） | `trash`→导出/导入/`inspect`→恢复冲突/成功→永久删除（有无同名活笔记/回收副本） | 标准物理 `.forest-trash` vs 私库仅索引映射且无明文目录；头像保留/清理规则；回收笔记不入包；token 格式按预期 | token 时间戳/UUID/摘要、恢复/创建当前时间、密文随机值可变并记录；原笔记/头像字节不可变 |
| `F02-XFER-01` | `derived/F02-XFER-01/std/` 与 `priv/` 源根各含 `_template.md`、`people/f02-xfer.md`、`people/avatars/f02-xfer.jpg`、`people/f02-xfer/files/f02-att01.bin`；输出 `out/std.forest`、`out/priv.forest`；恢复 `restored/std/`、`restored/priv/` | `_template.md`=`F02-MD-00`；`people/f02-xfer.md` 按 3.6 完整代码块；头像=`F02-AV-01` 配方；附件=16 字节 `F02-ATT-01`；源四文件 mtime 固定非零正整数（实际值记录） | `export_library`/`export_private`→`inspect`/读回→`import_library`；分别记录源/包/恢复三清单 | 成员集合/字节/业务日期/头像附件原样；标准库 tar mtime=源整数、私库=0；gzip 头 MTIME=0；恢复后 mtime 规则；`skipped=Known(0)`（范围内）按预期 | 源 mtime 具体值 `Mpos` 记录；盐/nonce/密文/包长/摘要随机可变并记录；恢复当前时间可变；GAP-015 未冻结、I05/G4 不放行 |
| `F02-TIME-01` | `derived/F02-TIME-01/{std-zero,std-pos,priv-zero,priv-pos}/people/f02-time-zero.md`；各导出/恢复目标在各自子目录 | `people/f02-time-zero.md` 按 3.6 完整代码块；`zero` 源 mtime 设 `0` 并核验 `int(st_mtime)==0`；`pos` 源 mtime 设 `Mpos` 正整数（记录实际值）；私库由对应源创建 | 标准/私库导出检查 tar 成员 mtime、gzip 头 MTIME、RMVAULT1 头；导入检查恢复 `stat` 与三清单 | 标准 zero 成员 0→恢复跳过 utime 得当前时间；标准 pos 成员 Mpos→尝试恢复；私库两者成员 0→恢复当前时间；gzip 头始终 0；头无时间 | 实际 `Mpos`、恢复当前时间、文件系统精度可变并记录；盐/nonce/密文随机；GAP-015 未冻结、不放行 I5/G4 |

### 4.4 负例隔离目录组（9 个 ID）

| ID | 相对路径（`R/` 下） | 输入字节来源或确定性生成规则 | 动作 | 观察点 | 允许变化 |
|---|---|---|---|---|---|
| `F02-MD-05` | `negative/F02-MD-05/people/f02-md05-bai-yu.md` | 完整代码块 `F02-MD-05`，UTF-8 无 BOM、LF、末尾 `0A`；根 `people/` 存在、无模板 | `from_bytes`/解析/只读检查；尝试普通写入 `editable_note` 及复杂字段均不得成功；待裁定只读/拒绝按 EXPECTED 0.5 | 复杂结构只读保真；Android 禁止普通写入；读/Linux 静态行为与待裁定分开 | 无字节变化；待裁定策略值尚未冻结 |
| `F02-MD-06` | `negative/F02-MD-06/people/f02-md06-jiang-cheng.md` | 完整代码块 `F02-MD-06`，UTF-8 无 BOM、LF、末尾 `0A` | 解析/只读检查；尝试普通写入（含改其他字段/删除重复键）不得成功；待裁定见 0.5 | 两行 `name` 原文均保留；不得静默丢弃/用第二值；Android 禁止普通写入 | 无字节变化；待裁定策略未冻结 |
| `F02-MD-07` | `negative/F02-MD-07/people/f02-md07-unclosed.md` | 完整代码块 `F02-MD-07`（首行 `---` 后无第二个闭合行），UTF-8 无 BOM、LF、末尾 `0A` | 解析/`Library.load/scan/save`；尝试普通写入/补闭合不得成功；待裁定见 0.5 | `has_frontmatter=False`、`problem=unclosed`；只读隔离/拒绝边界；原字节保留 | 无字节变化；待裁定策略未冻结 |
| `F02-MD-08` | `negative/F02-MD-08/people/f02-md08-no-frontmatter.md` | 完整代码块 `F02-MD-08`，UTF-8 无 BOM、LF、末尾 `0A` | 解析/`Person.set`/只读检查/保存门槛 | 字段写入 `NoFrontmatter`；正文只读隔离/整项策略按 EXPECTED；不静默改正文 | 无字节变化；待裁定策略未冻结 |
| `F02-MD-09` | `negative/F02-MD-09/people/f02-md09-invalid-utf8.md` | 精确十六进制 `2D 2D 2D 0A 6E 61 6D 65 3A 20 46 30 32 2D 4D 44 2D 30 39 0A 2D 2D 2D 0A FF 0A`（含原始 `FF`，非 UTF-8） | `from_bytes`/`Library.scan`/只读检查；做非法 UTF-8 分类断言（与超限分开） | `DecodeError`/`not-utf8`；隔离不删除/不替换编码/不改写；不得报超限 | 无字节变化；错误码名称待 A03 冻结 |
| `F02-MD-10` | `negative/F02-MD-10/people/f02-md10-oversize.md`（仅临时生成，不入仓） | 精确 24 字节前缀（`F02-MD-10` frontmatter 起始）+ `5242857` 个 `0x61` + 一个 `0x0A`，总长 `5242882`；合法 UTF-8/无 BOM | `Library.scan/load/save`、限额读取、只读检查；做超限分类断言（与非法 UTF-8 分开） | 解析前按限额拒绝；不得截断接受/无界读/当空；不得报非法 UTF-8 | 无内容变化；实际 `st_size` 和摘要记录 |
| `F02-EXCL-01` | `negative/F02-EXCL-01/people/f02-excl-note.md`；同根含 `people/f02-archive/.secret/hidden-a.bin`、`people/f02-archive/.secret/nested/hidden-b.bin`、`people/f02-archive/.hidden.txt`、`people/.hidden.md`、`people/.forest-abc.tmp`、符号链接 `people/f02-link.bin` -> `../__f02_excl01_missing_target__` | `F02-EXCL-NOTE` 完整字节；隐藏/临时文件按 3.5 精确 ASCII 标记字节；符号链接目标按规则不存在；根目录仅 `people/` | `collect`/导出；静态检查私库 `create(source)` 对 skipped 处理；导入隐藏成员负例单独核对 | 根目录不计；`.secret/` 整目录 skipped=1；静态 skipped 共 4 条；内部 2 文件不枚举；`.forest-abc.tmp` 静态漏报/GAP-009、Android 目标单独报告；不跟随链接 | 隐藏内部文件内容/链接目标只要符合规则且不被读取；实际目录顺序按源码；不伪造摘要 |
| `F02-EXCL-02` | `negative/F02-EXCL-02/` 含 `_template.md`、`people/f02-excl-note.md`、`ai/f02-old.key`、`tools/f02-readme.txt`、`.forest-trash/f02-token/old.md`、`outside-f02.txt` | `_template.md`=`F02-MD-00`；笔记=`F02-EXCL-NOTE`；四个范围外文件按 3.5 精确 ASCII 标记字节；本轮不创建且生成后不读取 | `collect`/导出/私库 create 源；核对范围报告状态；不访问范围外根项 | 根目录不计；范围内 `skipped=Known(0)`；范围外四项不枚举、不出现在 skipped、状态 `UNKNOWN` 非 Known(0)/干净；包不含界外项 | 范围外内容不读取/不参与断言；实际根目录 mtime 可变；不伪造摘要 |
| `F02-EXCL-03` | `negative/F02-EXCL-03-FILE/people/{f02-excl-note.md,f02-unreadable.md}`、`negative/F02-EXCL-03-DIR/people/f02-unreadable-dir/placeholder.md`、`negative/F02-EXCL-03-MISSING-PEOPLE/`（无 `people/`）、`negative/F02-EXCL-03-MISSING-MEMBER/people/`（枚举后读取前删除已列出文件） | 正常笔记=`F02-EXCL-NOTE`；不可读文件=`F02-EXCL-03-UNREADABLE` 后 chmod `0000`；DIR 占位文件先写入 `F02-EXCL-03-DIR-PLACEHOLDER` 后目录 chmod `0000`；MISSING 按缺件规则构造 | `collect`/`pack`/`export_library`/`PrivateLibrary.create(source)`；`Library.scan` 仅对照；非 root 运行或显式注入 I/O 错误 | 范围内不可读/缺件一律失败；无正常成功摘要/回执/包摘要/可见成功包；不静默跳过/不当作 Known(0)；源/既有目标不被覆盖；无敏感错误回显 | 异常类型/平台错误文本可映射为封闭错误并记录；不得用 root 绕过权限；实际 mtime/摘要记录 |

## 5. F02-2 最小生成与校验文件清单、权限与无真实数据证明

### 5.1 最小生成与校验文件清单

- **规范文件（已有，只读）**：`android/fixtures/domain/DOMAIN-FIXTURES.md` 与 `android/fixtures/domain/DOMAIN-EXPECTED.md`。本轮不创建第三份文件。
- **最小生成集合**：就是第 4 节 `4.2`、`4.3`、`4.4` 表中“相对路径”列出的集合，不额外生成重复副本或未列文件。分为：
  - 基础树共享文件 17 个（`base/_template.md`、`base/people/` 下 4 个 MD-01 至 MD-04、9 个 TD-P01 至 P09、`base/people/avatars/f02-av01.jpg`、`base/people/avatars/f02-av02.jpg`、`base/people/f02-xfer/files/f02-att01.bin`）；
  - 派生动作的最小根/输出：`F02-LIB-EMPTY-01/02` 两个根、`F02-TODAY-C02` 四个独立副本、`F02-TODAY-C03` 五个独立副本、`F02-CAL-C05` 两个独立副本、`F02-DEL-01` 标准/私库源根及动作副本、`F02-XFER-01` 标准/私库源根及 `out/restored`、`F02-TIME-01` 四个源/导出恢复根；`TODAY-C01/C04`、`SEARCH-C01` 至 `C04`、`CAL-C01` 至 `C04` 为只读内存动作，除需要库根时复制表中列出的 `base` 文件外不新增持久文件；
  - 负例隔离根：`F02-MD-05` 至 `F02-MD-10` 六个根、`F02-EXCL-01`、`F02-EXCL-02`、`F02-EXCL-03-FILE/DIR/MISSING-PEOPLE/MISSING-MEMBER` 各独立根。
- **待校验的最小对象**：上述每个生成文件/目录的路径、类型、权限位、`st_size`、SHA-256、源/包/恢复三清单（XFER/TIME）、跳过/未知状态（EXCL/LIB/XFER）、原字节与批准差异（MD/TODAY/CAL/DEL），以及 `F02-EXCL-03` 的失败无正常摘要行为。摘要、长度、实际 mtime 在生成前一律 `PENDING_F02_2`，本轮不填。
- **F02-2 未来验证记录文件（本轮不创建）**：生成清单/摘要记录（记录每个生成对象的 ID、相对路径、字节来源/规则、工具版本与种子、长度、SHA-256、权限、mtime、允许变化、验证结果）与各场景验证结果记录；正式密码学随机向量/正式参数包由 F01/Linux 提供，F02-2 不另造密钥/密文/向量。
- 现稿已有的字节配方、重建步骤、隔离规则和证据标签可直接引用：第 0.3、0.4、1、3.1–3.6、4 节与 `DOMAIN-EXPECTED.md` 对应 ID 行；不重复定义。

### 5.2 需要的本地权限

- 以**非特权 Unix 用户**运行（UID 非 root，无 `CAP_DAC_OVERRIDE`/`CAP_DAC_READ_SEARCH`、无 `sudo`）；仅在自己的专用隔离临时根 `R/`（目录权限 `0700`）内写入，文件默认 `0600`；不写入真实用户主目录、真实资料库、仓库其他路径或系统目录。
- 需要创建/删除目录和普通文件、创建符号链接（仅 `F02-EXCL-01`）、执行 `chmod 0000` 与测试后仅对自己的条目恢复权限以清理、执行 `utimensat/os.utime` 设置固定正整数 mtime 以及 `mtime=0` 的能力；若文件系统/容器不支持 `mtime=0`、symlink 或可验证的 `0000` 权限，记录为阻塞/改用显式故障注入并标明，不伪造结果。
- 需要只读访问本规范文档与受控生成器；不得读取真实照片/真实联系人/真实笔记/其他 worktree；不要求网络、安装依赖、构建 Android、真机或测试框架权限。`F02-EXCL-03` 若发现以 root 运行会绕过权限，必须改用非特权用户/故障注入，不得将 root 结果作为失败证据。

### 5.3 无真实数据证明方案

1. **来源闭合**：所有输入仅来自本文件完整代码块/字节配方/确定性合成生成器（含固定种子 16×16 JPEG 合成图）；不读取真实用户文件、外部图片、网络或真实资料库。生成器审计/配置只允许访问规范文档与 `R/`，生成前不导入真实数据。
2. **命名与标记闭合**：全部虚构人名、组织、地点、邮箱 `.invalid`、`F02-*` 稳定标记及 `F02-FICT-AV-01` 等唯一合成标记都在允许列表；生成清单逐文件记录来源规则 ID；生成器日志只记 ID、计数、长度、摘要和工具版本，不记路径到真实数据/正文。
3. **文件与权限证明**：生成前后记录 `R/` 与仓库受控文件的清单对比，证明只出现第 4 节列出的路径；以非特权用户 + 临时根 `0700` + 文件 `0600`（隔离负例 `0000` 除外）限制外部读取；用清单/长度/SHA-256/标记扫描核对没有未声明的二进制、外链、真实照片或额外副本。
4. **输出证明**：对生成树、包内成员、恢复树和失败残留执行唯一标记/来源扫描；所有文本均按配方验证 BOM/换行/UTF-8/非法字节/长度，所有二进制验证魔数/长度/合成标记；报告记录所有允许变化（编码器字节、随机密文、mtime、当前恢复时间）并与源/包/恢复一致性分开，不把随机值或未运行测试写成固定证据。
5. **状态与边界**：本轮仅写规范，未运行上述生成或校验；F02-2 实际执行结果仍按任务要求报告，未执行/未验证项一律 `NOT_RUN`，不生成真实数据、不替代 A02/F01 安全证据。

## 6. 重建方法（留给 F02-2，不执行）

1. **隔离环境**：F02-2 在仓库外临时目录或明确测试临时根中创建逻辑库；非特权用户运行；不读取任何真实用户目录；不联网；所有输入均由本文件生成器产生。
2. **字节写入**：用二进制写入生成 Markdown 文本，禁止文本模式自动转换行尾；按各条目字节配方插入 BOM（`EF BB BF`）、CRLF/CR、删除末尾换行、写入非法字节或超限填充；生成后立即断言关键字节与长度（如 `BOM`、`\r\n`、最后字节、`st_size`）。
3. **目录与权限**：按逻辑库组合复制/写入唯一文件名；不重名覆盖已存在目标；为 `F02-EXCL-03` 创建权限 `0000` 的可见文件/目录；为 `F02-EXCL-01` 创建隐藏目录、隐藏文件、临时文件和符号链接；隐藏/范围外内容保持不被遍历断言。其余样本不需要真实物理树时只在测试内用内存对象/Document 构造。
4. **头像/附件/包**：`F02-AV-01` 由受控图像生成器产生合法小 JPEG 并嵌入合成元数据；`F02-AV-02` 与 `F02-ATT-01` 按精确字节配方写入；所有二进制生成后另写生成清单记录长度、SHA-256、生成工具版本与原始字节来源；在生成前不在任何文档填摘要。正式参数 RMVAULT1 v1 包由 F01/Linux 侧生成并与 F02-2 协调，F02-2 不私造密文头/密钥/密码学向量。
5. **时间控制**：用文件系统 API 设置 `F02-XFER-01` 固定非零源 mtime 与 `F02-TIME-01` 的 mtime=0；导出后检查 tar 成员 mtime、gzip 压缩头 MTIME、外层 RMVAULT1 头字段（只检查字段存在/时间语义，不把随机盐/nonce 或密文摘要写成固定向量）。恢复后检查 `stat` 的整数秒并记录“当前恢复时间/无可恢复原时间”，不把恢复后的当前时间误记为源时间。
6. **不执行/不批准**：本文件不构成本轮执行的生成、测试、构建、设备或安全验证结论；F02-2 生成结果与本设计冲突时停止并回报，不私改 A02、任务表、Linux/Windows 文件或接口契约。

## 7. 样本 ID 总表（与预期双向核对用）

本文件定义的全部稳定 ID（共 44 个）：

- Markdown/格式（11）：`F02-MD-00`、`F02-MD-01`、`F02-MD-02`、`F02-MD-03`、`F02-MD-04`、`F02-MD-05`、`F02-MD-06`、`F02-MD-07`、`F02-MD-08`、`F02-MD-09`、`F02-MD-10`
- 今日/搜索/日历独立人物（9）：`F02-TD-P01`、`F02-TD-P02`、`F02-TD-P03`、`F02-TD-P04`、`F02-TD-P05`、`F02-TD-P06`、`F02-TD-P07`、`F02-TD-P08`、`F02-TD-P09`
- 今日场景（4）：`F02-TODAY-C01`、`F02-TODAY-C02`、`F02-TODAY-C03`、`F02-TODAY-C04`
- 搜索场景（4）：`F02-SEARCH-C01`、`F02-SEARCH-C02`、`F02-SEARCH-C03`、`F02-SEARCH-C04`
- 日历场景（5）：`F02-CAL-C01`、`F02-CAL-C02`、`F02-CAL-C03`、`F02-CAL-C04`、`F02-CAL-C05`
- 附件/头像/排除/交换/时间（11）：`F02-LIB-EMPTY-01`、`F02-LIB-EMPTY-02`、`F02-DEL-01`、`F02-AV-01`、`F02-AV-02`、`F02-ATT-01`、`F02-EXCL-01`、`F02-EXCL-02`、`F02-EXCL-03`、`F02-XFER-01`、`F02-TIME-01`

**本轮未生成真实文件树、二进制、图片、附件、归档包或密码学向量；全部生成留待 F02-2。**
