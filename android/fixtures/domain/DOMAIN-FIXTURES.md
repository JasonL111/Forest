# Forest Android F02 领域虚构样本定义（DOMAIN-FIXTURES）

- 任务：F02-1（领域虚构样本与预期结果设计）· 仅设计，**未生成真实文件树、二进制或密码学向量**
- 状态：**DRAFT · NOT VERIFIED · PENDING INDEPENDENT REVIEW**
- 日期：2026-12-17
- 依据基线：B0（`docs/android/Forest-Android-Plan-v0.1.md`、`docs/android/Forest-Android-Tasks-v0.1.csv`），以及任务说明中已合并 A02 审查提交 `b4f7eb9ad2bdddc5d878fb01026e6a16b84243c8d3ef21d1fc018c342a466bb8` 对应的 `android/planning/threat/THREAT-MODEL.md`、`SECURITY-PARITY.md`。本轮未执行 Shell、Git、网络、配置修改、安装、构建或测试；提交哈希取自任务说明，未通过 Git 复核。
- 只读依据：Linux 工作区当前源码与测试的只读提取。测试只记 `TEST_PRESENT`，未运行；全部 Android 结果为 `NOT_RUN`。
- 本轮只写本文件与 `DOMAIN-EXPECTED.md`；不创建真实目录树、二进制、图片、附件、归档包或密码学向量。F02-2 按本文件重建；F01 负责正式参数密码学向量与交换包基准，二者不得互相冒用证据。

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
- 每个样本定义有稳定 ID；预期文件使用**同一 ID** 记录初态、动作、预期、拒收条件、Linux 符号及关联 M/Q/A02 条目。两组 ID 集合必须完全一致（见两文末尾双向核对）。文中 `F02-*-SRC`、`F02-EXCL-03-FILE/DIR` 等仅为逻辑源库、子型或别名说明，不是独立样本预期 ID；独立样本 ID 严格以两文末尾 44 个总表为准。
- 逻辑库是具名样本的输入组合，不表示本轮生成目录树。例如 `LIB-TODAY-CORE = [F02-TD-P01..P05, P08, P09]`；`LIB-SEARCH = [F02-TD-P01, P02, P06]`；具体输入在预期文件中逐例写明。
- 除另行声明字节配方外，代码块中的 Markdown 文本都是**可直接保存的虚构 UTF-8 文本**：无 BOM、每行以 LF（`0A`）结束、末尾有换行。若代码块声明了字节配方（BOM、CRLF、CR、末尾无换行、非法 UTF-8、超限文件），以字节配方为准；不能由普通编辑器排版保真的样本在条目中显式说明。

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

- 字节配方：UTF-8 有效字节，无 BOM；以
  `b"---\nname: F02-MD-10\n---\n"` 开头，后面追加 ASCII 字节 `0x61`（`a`）直到文件总长度**恰好**为 `5 * 1024 * 1024 + 1 = 5242881` 字节，末尾再补一个 `0x0A`；即文件总长 `5242882` 字节（仍大于 `MAX_NOTE_BYTES = 5242880`）。不保存这 5 MiB 正文到仓库；F02-2 在临时目录按配方生成并记录 `st_size`。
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
- **隐藏项与三组必测**：
  1. **整目录跳过计一**：`people/` 下以 `.` 开头的目录或符号链接目录整项记入 `skipped` 一次（路径带尾斜杠），不递归、不计内部文件数；内部内容未枚举，其状态为未知，不得宣称已检查。
  2. **范围外未枚举记未知**：根目录下 `ai/`、`tools/`、`.forest-trash/` 及其他非 `_template.md`/非 `people/` 根项不由 `collect` 枚举；结果必须记 `UNKNOWN`（未枚举/未检查），不得写成“0 个/干净/已检查”。
  3. **范围内不可读则失败**：范围内本应读取/遍历的可见普通文件或目录不可读时，交换失败，不静默跳过、不当作空、不产生可见成功包；隐藏/链接项因不进入故不读取其内容。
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
- 生成配方（F02-2 执行，当前未生成）：由受控测试图像生成器产生一张**合法可解码的小 JPEG**，字节以 `FF D8 FF` 开头，长度 ≤ `512 * 1024` 字节，像素数 ≤ `1,000,000`；嵌入合成注释/APP 元数据标记 ASCII `F02-AV-01-META` 和虚构唯一标记 `F02-FICT-AV-01`。实际尺寸、字节、长度与 SHA-256 在 F02-2 生成时记录；本文件不填造摘要、不声称已解码或已通过 Android 解码验收。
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

- 逻辑源库 `F02-EXCL-01-SRC` 的 `people/` 计划包含：
  - 普通笔记 `people/f02-excl-note.md`（最小虚构 Markdown：`---\nname: 排除笔记\nf02_id: F02-EXCL-01\n---\n## 人物印象\n- 正常文件。\n`）
  - 可见目录 `people/f02-archive/`，其中含隐藏目录 `people/f02-archive/.secret/`；`.secret/` 内至少 2 个文件（`hidden-a.bin`、`nested/hidden-b.bin`，实际内容未要求读取，由 F02-2 在临时目录创建，用于证明不递归计数）
  - 隐藏普通文件 `people/f02-archive/.hidden.txt`
  - 隐藏 Markdown `people/.hidden.md`
  - 临时隐藏文件 `people/.forest-abc.tmp`
  - 符号链接 `people/f02-link.bin` -> 不存在/不读取的目标（F02-2 建临时链接；不跟随）
  - 可选的 `_template.md` 不纳入本样本；无真实树本轮生成。
- 计数重点：`people/f02-archive/.secret/` 在 `skipped` 中只计 **1** 条（目录本身），内部 2 个文件不计入 `skipped`；`.forest-abc.tmp` 被静默排除、不计入 `skipped`（GAP-009 静态差异）；隐藏文件、隐藏 `.md`、符号链接各按各自一项处理。具体顺序与静态/产品差异见预期同 ID。

#### `F02-EXCL-02` · 范围外未枚举记未知

- 逻辑源库 `F02-EXCL-02-SRC`：根目录除合法 `_template.md` 与 `people/` 外，计划含 `ai/f02-old.key`、`tools/f02-readme.txt`、`.forest-trash/f02-token/old.md`、`outside-f02.txt`（均为生成型虚构内容；本轮不创建）；`people/` 仅含一个合法笔记（可复用最小笔记 `people/f02-excl-note.md` 的独立副本或空目录，预期说明以空 `people/` 或正常笔记均可，固定本样本为可见普通笔记 `people/f02-excl-note.md`，无隐藏项）。
- 重点：`collect` 只检查 `_template.md` 与遍历 `people/`；范围外根项不枚举、不出现在 `skipped`，状态记 `UNKNOWN` 而非 0/干净。

#### `F02-EXCL-03` · 范围内不可读则失败

- 逻辑源库 `F02-EXCL-03-SRC` 分两个生成子型，由 F02-2 在非 root 测试用户下创建权限：
  - `F02-EXCL-03-FILE`：合法 `people/` 内可见普通文件 `people/f02-unreadable.md`，权限 `0000`（内容为合法虚构 Markdown 字节但本轮不生成）；另含可见正常笔记 `people/f02-excl-note.md`。
  - `F02-EXCL-03-DIR`：合法 `people/` 下可见目录 `people/f02-unreadable-dir/`，权限 `0000`，内部有占位文件（不读取）。
- 重点：范围内可见文件读取失败或可见目录遍历失败必须抛出/失败，不当作跳过、不输出成功包。若测试以 root 运行可绕过权限，必须改用非特权用户或显式注入 I/O 错误并记录，不得用 root 结果冒充失败证据。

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

## 4. 重建方法（留给 F02-2，不执行）

1. **隔离环境**：F02-2 在仓库外临时目录或明确测试临时根中创建逻辑库；非特权用户运行；不读取任何真实用户目录；不联网；所有输入均由本文件生成器产生。
2. **字节写入**：用二进制写入生成 Markdown 文本，禁止文本模式自动转换行尾；按各条目字节配方插入 BOM（`EF BB BF`）、CRLF/CR、删除末尾换行、写入非法字节或超限填充；生成后立即断言关键字节与长度（如 `BOM`、`\r\n`、最后字节、`st_size`）。
3. **目录与权限**：按逻辑库组合复制/写入唯一文件名；不重名覆盖已存在目标；为 `F02-EXCL-03` 创建权限 `0000` 的可见文件/目录；为 `F02-EXCL-01` 创建隐藏目录、隐藏文件、临时文件和符号链接；隐藏/范围外内容保持不被遍历断言。其余样本不需要真实物理树时只在测试内用内存对象/Document 构造。
4. **头像/附件/包**：`F02-AV-01` 由受控图像生成器产生合法小 JPEG 并嵌入合成元数据；`F02-AV-02` 与 `F02-ATT-01` 按精确字节配方写入；所有二进制生成后另写生成清单记录长度、SHA-256、生成工具版本与原始字节来源；在生成前不在任何文档填摘要。正式参数 RMVAULT1 v1 包由 F01/Linux 侧生成并与 F02-2 协调，F02-2 不私造密文头/密钥/密码学向量。
5. **时间控制**：用文件系统 API 设置 `F02-XFER-01` 固定非零源 mtime 与 `F02-TIME-01` 的 mtime=0；导出后检查 tar 成员 mtime、gzip 压缩头 MTIME、外层 RMVAULT1 头字段（只检查字段存在/时间语义，不把随机盐/nonce 或密文摘要写成固定向量）。恢复后检查 `stat` 的整数秒并记录“当前恢复时间/无可恢复原时间”，不把恢复后的当前时间误记为源时间。
6. **不执行/不批准**：本文件不构成本轮执行的生成、测试、构建、设备或安全验证结论；F02-2 生成结果与本设计冲突时停止并回报，不私改 A02、任务表、Linux/Windows 文件或接口契约。

## 5. 样本 ID 总表（与预期双向核对用）

本文件定义的全部稳定 ID（共 44 个）：

- Markdown/格式（11）：`F02-MD-00`、`F02-MD-01`、`F02-MD-02`、`F02-MD-03`、`F02-MD-04`、`F02-MD-05`、`F02-MD-06`、`F02-MD-07`、`F02-MD-08`、`F02-MD-09`、`F02-MD-10`
- 今日/搜索/日历独立人物（9）：`F02-TD-P01`、`F02-TD-P02`、`F02-TD-P03`、`F02-TD-P04`、`F02-TD-P05`、`F02-TD-P06`、`F02-TD-P07`、`F02-TD-P08`、`F02-TD-P09`
- 今日场景（4）：`F02-TODAY-C01`、`F02-TODAY-C02`、`F02-TODAY-C03`、`F02-TODAY-C04`
- 搜索场景（4）：`F02-SEARCH-C01`、`F02-SEARCH-C02`、`F02-SEARCH-C03`、`F02-SEARCH-C04`
- 日历场景（5）：`F02-CAL-C01`、`F02-CAL-C02`、`F02-CAL-C03`、`F02-CAL-C04`、`F02-CAL-C05`
- 附件/头像/排除/交换/时间（11）：`F02-LIB-EMPTY-01`、`F02-LIB-EMPTY-02`、`F02-DEL-01`、`F02-AV-01`、`F02-AV-02`、`F02-ATT-01`、`F02-EXCL-01`、`F02-EXCL-02`、`F02-EXCL-03`、`F02-XFER-01`、`F02-TIME-01`

**本轮未生成真实文件树、二进制、图片、附件、归档包或密码学向量；全部生成留待 F02-2。**
