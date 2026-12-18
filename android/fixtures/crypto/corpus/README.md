# FICT-CORPUS-01 公开纯虚构语料候选（F01-2A）

- 任务：`F01-2A`「冻结公开虚构语料候选」（唯一授权写入目录 `android/fixtures/crypto/corpus/`）
- 语料 ID / 版本：`FICT-CORPUS-01` / `0.1-draft`，快照修订 `R1`
- 状态：**`PENDING INDEPENDENT REVIEW`**；**未冻结、未批准、不构成安全结论**。独立复核成员由总负责人另行指派；作者不得自批。
- 清单模式：`FICT-CORPUS-MANIFEST` v1；机器可读清单为同目录 `MANIFEST.json`（**位于样本树之外**）。
- 范围：仅公开纯虚构明文语料、清单、生成器、只读校验器与标准库测试。**未生成**任何密钥、盐、nonce、密文、口令派生结果、私库、交换包或可选头像；未读取或复制 `tests/fixtures`，未使用真实资料。

## 1. 目录结构

```text
android/fixtures/crypto/corpus/
  MANIFEST.json                       # 语料清单 + 八个口令描述符/六个 PV 用例引用映射
  README.md                           # 本说明
  generate_corpus.py                  # 确定性生成器（内嵌候选纯虚构字面量）
  validate_corpus.py                  # 只读、失败关闭校验器
  tests/test_corpus.py                # Python 3 标准库 unittest（77 个测试方法）
  FICT-CORPUS-01/                     # 候选样本树：只允许以下四个文件与两个目录
    _template.md                      # FICT-F01-TEMPLATE-01
    people/fict-lin.md                # FICT-F01-PERSON-01（含 🧭）
    people/fict-zhou.md               # FICT-F01-PERSON-02
    people/attachments/fict-note.txt  # FICT-F01-ATTACHMENT-01
```

- 样本树 `FICT-CORPUS-01/` 内**只有四个必需普通文件**与结构目录 `people/`、`people/attachments/`；清单、脚本、测试、README 均在样本树之外。
- 可选头像 `people/avatars/fict-lin.jpg` **不属于** `FICT-CORPUS-01`，当前**缺失**；若出现在样本树内，校验器以 `OPTIONAL_AVATAR_PRESENT` 拒绝。启用头像必须建立独立语料变体 `FICT-CORPUS-01-OPT-AVATAR` 与独立向量 ID，不得替换本候选成员或摘要。

## 2. 固定版本与摘要

- 清单文件 `MANIFEST.json`：16771 字节，SHA-256 `626d7f84b1a7e1e43020036ceb1c263037da621e677bf6747b4ae10b3d255556`。
- 工具来源（记录于清单 `provenance.tooling`）：
  - `generate_corpus.py`：1 版，SHA-256 `fb2ac31bdcfb9a9863922bd7c29222bbe92ead16c0ad5feb11b9011e4e952e2b`
  - `validate_corpus.py`：1 版，SHA-256 `e684181757ce2ffceb4019538eab606e5cac8abe2b7d6aa37bc3c47b6d0c58ad`
  - 测试：`tests/test_corpus.py`（清单仅登记路径，不固定其摘要）
- 四个语料成员的精确字节数（UTF-8 无 BOM 文本的字节数）与 SHA-256：

| 相对样本树路径 | 字节数 | SHA-256 | 唯一标记 | 用途 |
|---|---:|---|---|---|
| `_template.md` | 441 | `cb36a6bd98198bd400723db04544dd28e8398eadeacd9d1bd0d43a28fba3a686` | `FICT-F01-TEMPLATE-01` | 新人物模板；标记位于 frontmatter 注释行 |
| `people/fict-lin.md` | 1898 | `1ba0245e6af5aed7290199ed301e001f5a3348ccb9c3ba9ff27724e1cdb8a55d` | `FICT-F01-PERSON-01` | `虚构林澄`；中文正文 + 补充平面符号 `🧭` |
| `people/fict-zhou.md` | 1931 | `4ac850e3ceee3d26980c0779c28c934b71c1acc1e41cbaf3a5eadac114b332a1` | `FICT-F01-PERSON-02` | `虚构周岚`；第二人物/同名与别名边界基线 |
| `people/attachments/fict-note.txt` | 760 | `96ddba9bafe362b7b064830def99eb48c58ef6da38ea3629fc554aade3e0c34a` | `FICT-F01-ATTACHMENT-01` | 纯虚构附件；用于附件原字节无损核对 |

- `MANIFEST.json` 记录每项 `path`、`byte_length`、`sha256`、`marker`、`required_tokens`、编码/换行约束与来源；同时把四文件长度与摘要作为独立常量锚定在 `validate_corpus.py` 中（`EXPECTED_FILE_BYTES` / `EXPECTED_FILE_SHA256`），防止清单与文件被协调改写。
- 三份 Markdown 的 frontmatter 字段与本仓库现有模板/人物字段一致（19 个标准字段）；人物邮箱仅使用保留域名 `.invalid`，`phone: []`；文件名 stem（`fict-lin`、`fict-zhou`）符合现有 `is_valid_stem`。

## 3. 统一字节与虚构约束

- 四个文本文件统一为 **UTF-8 无 BOM**、**仅 LF（U+000A）**、**禁止 CR/CRLF**、**禁止 NUL**、**末尾恰好一个 LF**（不得多出空行）。
- 每个文件含**恰好一次**自己的 `FICT-F01-*` 标记，且不得出现其他成员的标记或可选头像标记 `FICT-F01-AVATAR-OPT-01`；四个文件均含 `虚构` 字样。
- 纯虚构辅助规则（校验器强制，规则见清单 `fictional_safeguards`）：邮箱域名必须是 `.invalid`；Markdown 的 `phone` 字段必须为空；不得出现连续 7 位及以上 ASCII 数字。该规则是辅助核查，**不能替代人工隐私复核**。
- 所有内容为公开测试常量，明确使用 `虚构林澄`、`虚构周岚`、`栈桥虚构林场`、`雾杉镇（虚构）` 等虚构命名；不得把本语料用于真实资料库。
- 候选用语：本快照/注释采用“候选快照/候选纯虚构字面量”等中性措辞；即使工程文件里出现“快照”“固定摘要”等字样，也不表示正式冻结或批准。状态以清单 `freeze_status=PENDING_INDEPENDENT_REVIEW` 与独立复核结果为准。

## 4. 八个口令描述符与六个 PV 用例引用

引用关系维护在 `MANIFEST.json` 的 `passphrase_refs` 中；只登记 `VECTOR-PLAN.md` §4.2–§4.3 与 `VECTOR-CASES.md` §2 的公开虚构常量，**不是秘密**，不得用于真实库；`execution_status` 与各项 `status` 均为 `NOT_RUN`，本卡不运行口令语义或 KDF。

### 4.1 八个描述符 `F01-PV-01`–`F01-PV-08`

| 描述符 | 输入 ID | 原始输入（公开虚构） | 原始码点 / NFC 码点 / NFC UTF-8 字节 | UTF-16 单元（诊断） | 用例 | 长度阶段预期 |
|---|---|---|---|---|---:|---|---|
| `F01-PV-01` | `PV-CH-12` | `松风竹影清泉明月石桥小雨` | 12 / 12 / 36 | 12 | `PV-C01` | ACCEPT |
| `F01-PV-02` | `PV-CH-11` | `松风竹影清泉明月石桥小` | 11 / 11 / 33 | 11 | `PV-C02` | REJECT |
| `F01-PV-03` | `PV-EM-12` | `松风竹影清泉明月石桥🧭🧭` | 12 / 12 / 38 | 14 | `PV-C03` | ACCEPT |
| `F01-PV-04` | `PV-EM-11` | `松风竹影清泉明月石桥🧭` | 11 / 11 / 34 | 12 | `PV-C04` | REJECT |
| `F01-PV-05` | `PV-NFC-BOTH-NFC` | `Café Léna 2027!`（NFC） | 15 / 15 / 17 | 15 | `PV-C05` | ACCEPT |
| `F01-PV-06` | `PV-NFC-BOTH-NFD` | `Cafe\u0301 Le\u0301na 2027!`（NFD） | 17 / 15 / 17 | 17 | `PV-C05` | ACCEPT |
| `F01-PV-07` | `PV-NFC-ONE-NFC` | `Café Léna 7`（NFC） | 11 / 11 / 13 | 11 | `PV-C06` | REJECT |
| `F01-PV-08` | `PV-NFC-ONE-NFD` | `Cafe\u0301 Le\u0301na 7`（NFD） | 13 / 11 / 13 | 13 | `PV-C06` | ACCEPT |

- NFD 行的精确码点序列以 `MANIFEST.json` 的 `input` 与 `input_codepoints_hex` 为准（含 `U+0301` 组合重音）；`PV-NFC-BOTH-NFD` 与 `PV-NFC-BOTH-NFC` 在 NFC 后输入字节相同；`PV-NFC-ONE-NFD` 原始 13 码点通过长度阶段，NFC 后 11 码点不二次检查，故与 `PV-NFC-ONE-NFC` 的接受结果不同。
- 八个描述符与六个用例的绑定与 `VECTOR-PLAN.md` §4.3 表及 `VECTOR-CASES.md` §2 一一对应，无重复、无遗漏；测试会解析这两份源文档做交叉核对（源文档不在包内时该测试显式跳过）。

### 4.2 六个 PV 用例 `PV-C01`–`PV-C06`

| 用例 | 对应描述符 | 对应输入 ID | 预期结果 |
|---|---|---|---|
| `PV-C01` | `F01-PV-01` | `PV-CH-12` | ACCEPT |
| `PV-C02` | `F01-PV-02` | `PV-CH-11` | REJECT |
| `PV-C03` | `F01-PV-03` | `PV-EM-12` | ACCEPT |
| `PV-C04` | `F01-PV-04` | `PV-EM-11` | REJECT |
| `PV-C05` | `F01-PV-05`, `F01-PV-06` | `PV-NFC-BOTH-NFC`, `PV-NFC-BOTH-NFD` | `ACCEPT_BOTH_NFC_EQUAL` |
| `PV-C06` | `F01-PV-07`, `F01-PV-08` | `PV-NFC-ONE-NFC`, `PV-NFC-ONE-NFD` | `NFC_REJECT_NFD_ACCEPT` |

其余 `VECTOR-PLAN.md` §4.2 补充公开常量（如 `PV-RV1-EXPORT-01`、`PV-PRIV-*`）不在本清单重复登记，仍以 `VECTOR-PLAN.md` 为准；本清单不生成任何密码材料、私库或交换包。

## 5. 校验器与生成器

所有命令从仓库根目录相对执行；`<...>` 为占位符，不写入交付文档的绝对路径。

```bash
# 校验已提交候选（只读、失败关闭；默认检查脚本所在 corpus 目录）
python3 -B android/fixtures/crypto/corpus/validate_corpus.py
python3 -B android/fixtures/crypto/corpus/validate_corpus.py --json
python3 -B android/fixtures/crypto/corpus/validate_corpus.py --corpus-dir <corpus-dir>

# 确定性生成到干净目录（目标必须不存在或为空）
python3 -B android/fixtures/crypto/corpus/generate_corpus.py --output <fresh-dir>

# 只读核对现有语料是否与生成器预期逐字节一致
python3 -B android/fixtures/crypto/corpus/generate_corpus.py --check
python3 -B android/fixtures/crypto/corpus/generate_corpus.py --check --output <corpus-dir>

# 标准库测试
python3 -B -m unittest discover -s android/fixtures/crypto/corpus/tests -p 'test_corpus.py' -v
```

校验器行为要点：

- 只读：只用只读 `os.open`/`os.stat`/`os.listdir`；不写文件、不生成缓存；输出不包含本机绝对路径。
- 不跟随链接：样本树、清单与全部成员均以 `lstat` 与 `O_NOFOLLOW` 检查；符号链接、硬链接、FIFO/设备等特殊项一律拒绝；对样本树根、目录、文件逐级不跟随。
- 清单位于样本树之外；校验器从固定常量（不是清单内容）推导期望路径，避免用被篡改的路径做遍历。任何清单字段缺失/多余/类型错误、未知字段、重复 JSON 键、路径绝对/越界/隐藏分量都拒绝。
- 拒绝码登记在 `MANIFEST.json.rejection_contract`，主要类别：
  - 树结构：`UNEXPECTED_ENTRY`、`HIDDEN_ENTRY`、`MISSING_ENTRY`、`OPTIONAL_AVATAR_PRESENT`、`SYMLINK`、`HARDLINK`、`UNSUPPORTED_FILE_TYPE`、`WRONG_TYPE`、`LIMIT_EXCEEDED`、`UNREADABLE`
  - 字节/文本：`BOM`、`CR_OR_CRLF`、`NUL_BYTE`、`INVALID_UTF8`、`FINAL_NEWLINE`、`MARKER_MISSING`、`MARKER_DUPLICATED`、`FOREIGN_MARKER`、`REQUIRED_TOKEN_MISSING`、`LENGTH_MISMATCH`、`SHA256_MISMATCH`、`NON_FICTIONAL_CONTACT`
  - 清单/映射/工具链：`MANIFEST_MISSING`、`MANIFEST_INVALID`、`UNSAFE_PATH`、`UNKNOWN_FIELD`、`MANIFEST_HASH_MISMATCH`、`PASSPHRASE_REF_MISMATCH`
- 校验范围是 `MANIFEST.json` 与清单声明的样本树 `FICT-CORPUS-01/`。样本树之外的脚本、测试、README、清单不是语料成员；可选头像若出现在样本树内（`people/avatars/` 或 `people/avatars/fict-lin.jpg`）会被拒绝。
- 失败关闭：任何 findings 非空、读取失败或内部异常均返回非零；不输出“部分通过”。四文件长度/SHA-256 常量同时锚定清单声明与实际文件，故只改文件、只改清单声明或两者协调改动都会被拒绝。
- **锚定边界（复核改进点 N3 明确）**：
  - 校验器实际锚定：样本树结构/类型/链接、固定四个路径与标记/token、四文件冻结长度/SHA-256、样本字节约束、清单结构字段与声明值、8 个描述符/6 个用例公开常量、`validate_corpus.py` 自身摘要，以及（当 `generate_corpus.py` 与 `MANIFEST.json` 同目录时）生成器摘要。
  - 校验器**不锚定** `MANIFEST.json` 自身整体 SHA-256，也不对 `status_note`、`independent_review.note`、口令/用例 `note` 等自由文本逐字校验；仅改动这些自由文本时，单靠 `validate_corpus.py` 可能仍返回 `ok=true`。
  - 因此必须结合**包级 `MANIFEST.sha256`**（覆盖 `changes/.../MANIFEST.json` 整文件）或校验器输出中的 `manifest_sha256`（当前为 `626d7f84b1a7e1e43020036ceb1c263037da621e677bf6747b4ae10b3d255556`）核对清单整体未被改写；任何清单字节改动都会在包级 `MANIFEST.sha256` 校验中失败。
  - 生成器摘要校核仅在 `generate_corpus.py` 位于被校验语料目录（与 `MANIFEST.json` 同目录）时执行；在仅含 `MANIFEST.json`+样本树的目录（如干净生成输出目录）中该校核按设计跳过且不报错。正式包布局与工作副本布局中生成器在场，故会实际校核并拒绝被改生成器（`MANIFEST_HASH_MISMATCH`）。
  - 未来若需要让校验器独立锚定清单整体或自由文本，应作为新修订加强，并同步更新清单/校验器/测试与包级摘要，不得静默替换 R1 字节。

## 6. 来源与可追溯性

- 任务卡：`F01-2A`。
- 双基线标识（复核改进点 N1 明确）：
  - 规划基线：`0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd`（任务卡给定）。
  - 工作区源码快照基线：`445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1`（`TEAM-BRIEFING.md` §1 指定；重建时只读核对原仓库 HEAD 一致）。
- 源文档锚点（完整 SHA 与章节见 `MANIFEST.json.provenance.source_refs`）：
  - `#77`（`53dcaf5d2c6f01c2b85eecb3a7099787c7b133b45bf403d529aa90408caba90c`）：`VECTOR-PLAN.md` §4.1–§4.3、§6.2–§6.4；`VECTOR-CASES.md` §1.1、§2、§5。
  - `#66`（`855b7c07b39b8525d63615e44a9890838d8e78e3d9c0a7cd6dc3ea57d5a17b4f`）：`CONTRACTS.md` C-I01、C-I02、C-M01。
  - `#67`（`f371dba36e81ef6762d2ae9ca6abd50fc6255c14c06aa9734c278ec8c482f4b9`）：`DOMAIN-FIXTURES.md` §0.1、§0.3、F02-MD-00；`DOMAIN-EXPECTED.md` §0.5、F02-MD-00。
- 输入来自只读工作区源码快照；未执行 Git 写操作、未联网、未安装依赖；未读取 `tests/fixtures`。工作区快照基线只读核对原仓库 HEAD 一致。
- 生成器内嵌四个候选纯虚构字面量；相同工具对（`generate_corpus.py` + `validate_corpus.py`）在干净目录中重复生成得到逐字节相同的样本树与 `MANIFEST.json`。

## 7. 未决、未运行与边界

- **独立复核：`PENDING` / 待总负责人指派**。本重建版本已吸收上一轮复核确认的改进点（双基线、耗时引用实际日志、锚定边界、未冻结中性措辞、跨团队引语来源更正），但本版本尚未经新一轮内部或外部复核，不得视为已复核或已冻结。当前状态只可为 `PENDING INDEPENDENT REVIEW`。
- 口令语义执行、Argon2id KAT/派生值：`NOT_RUN`，属后续 `K01` 等任务；本卡只登记公开虚构引用。
- `RMVAULT1 v1` / `ForestPrivate01` 正式向量、私库与交换包：`NOT_RUN`，属后续 `F01-2B`（`02-after`）等；本卡不进入 `02-after`/`03-P1`，不生成密码学二进制。与私库导出时间语义相关的 GAP-015 保持原状，不因本卡解阻断。
- 可选头像变体 `FICT-CORPUS-01-OPT-AVATAR`：`NOT_RUN` / 未生成，按 §6.3 留待 F02/隐私规则与独立登记。
- 真实姓名/资料的人工复核无法由校验器完全自动化；“无真实数据”依据来源闭合、明确虚构标记、`.invalid` 邮箱、空 phone 字段、无 7 位以上数字串与作者声明，仍需独立复核确认。
- **授权口径冲突（已登记）**：`VECTOR-PLAN.md` §6.3（F01-1 卡）写“本轮不生成任何语料文件或向量”，并称语料来源由 F02/授权语料所有者提供；本卡 `F01-2A` 任务卡明确授权“按 VECTOR-PLAN §6.3 创建 FICT-CORPUS-01 的四个精确原文及独立清单”。本团队按任务卡作为候选语料作者提交，未获独立复核批准前不得视为“冻结输入快照”；该口径请总负责人显式裁定并在 `F01-2B` 放行前核对独立复核状态。
- F01-2A 任务卡没有“自行设计并冻结……”原句；四文件文本由 F01-2A 按总负责人直接分派消息中的设计指示独立设计，未复制 `DOMAIN-FIXTURES.md` 正文或 `tests/fixtures`。若后续 F02/F01-2B 需要逐字对齐，请在冻结前决定并建立新语料修订。
