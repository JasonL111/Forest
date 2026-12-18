#!/usr/bin/env python3
"""Deterministic generator for the public fictional corpus FICT-CORPUS-01.

Scope (task F01-2A):
  * writes exactly four UTF-8/no-BOM/LF/single-final-LF plaintext files under
    ``FICT-CORPUS-01/`` plus the sibling ``MANIFEST.json``;
  * writes no cryptographic material, private library, exchange package or
    optional avatar;
  * is deterministic: the same tooling pair (this file + sibling
    ``validate_corpus.py``) reproduces byte-identical output;
  * contains the candidate fictional literals as its authoring source; it does
    not read or copy ``tests/fixtures`` or any real data.

Usage:
  python3 -B generate_corpus.py --output <fresh-empty-dir>
  python3 -B generate_corpus.py --check [--output <existing-corpus-dir>]

Exit codes: 0 success, 1 failure, 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True

MANIFEST_NAME = "MANIFEST.json"
SAMPLE_TREE = "FICT-CORPUS-01"
VALIDATOR_NAME = "validate_corpus.py"
GENERATOR_NAME = "generate_corpus.py"
TESTS_RELATIVE_PATH = "tests/test_corpus.py"

MANIFEST_SCHEMA = "FICT-CORPUS-MANIFEST"
MANIFEST_SCHEMA_VERSION = 1
CORPUS_ID = "FICT-CORPUS-01"
CORPUS_VERSION = "0.1-draft"
SNAPSHOT_REVISION = "R1"
FREEZE_STATUS = "PENDING_INDEPENDENT_REVIEW"
TASK_ID = "F01-2A"

PLANNING_BASELINE = "0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd"
WORK_SNAPSHOT_BASELINE = "445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1"

REQUIRED_DIRECTORIES = ("people", "people/attachments")

# --------------------------------------------------------------- literals
# Candidate frozen bytes for FICT-CORPUS-01.  All text is UTF-8, LF-only,
# no BOM, NUL-free and ends with exactly one LF.  Names are explicitly
# fictional (虚构...); nothing here is real personal data.

TEMPLATE_MD = """---
# FICT-F01-TEMPLATE-01 · 虚构新人物模板（FICT-CORPUS-01 候选快照；不得用于真实资料）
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
"""

FICT_LIN_MD = """---
name: 虚构林澄
aliases: [林澄（虚构）, Fictional Lin Cheng]
tags: [虚构人物, 林业调查, 方向记录]
email: fict.lin@example.invalid
phone: []
contact_every: 30
role: 虚构样地调查员
org: 栈桥虚构林场
field: 样地影像与路径记录
met: 2026-04-12
met_via: 虚构春季样地会
introduced_by: 虚构周岚
hometown: 雾杉镇（虚构）
birthday: 1993-09-21
location: 北坡虚构观测点
language: 中文 / English
last_contact: 2027-02-20
next_contact: 2027-03-20
next_reason: 回传虚构样地照片与路径记录
---

# 虚构林澄（FICT-F01-PERSON-01）

> 本文件全部内容为公开测试用虚构资料，不代表任何真实人物、机构或联系方式。

## 人物印象
- 虚构人物；习惯先手绘路线示意图，再整理为文字记录。
- 随身带一枚虚构罗盘符号 🧭，用来核对方向与记录顺序。
- 与虚构周岚在同一个虚构林场协作，但两人的资料彼此独立。

## 近期关注
- 春季虚构样地复测与影像归档。
- 在 2027-03-20 前后回传虚构样地照片。

## 我能提供的帮助
- 解释虚构样地编号与路径命名规则。
- 校对虚构观测记录中的日期与方向描述。

## 专长与资源
- 样地调查、路径记录、中文与英文双语整理。
- 保管虚构林场的旧版手绘地图（不含真实地理信息）。

## 往来记录
- 2027-02-20 电话 确认虚构样地清单与下次联系时间
- 2027-01-15 线上 交换虚构观测记录模板

## 人情往来
| 日期 | 类型 | 内容 | 场合 | 备注 |
|---|---|---|---|---|
| 2027-02-18 | 帮忙 | 校对虚构样地编号 | 线上 | 无金额 |

## 待跟进事项
### 我答应对方的
- [ ] 寄出虚构样地照片（截止 2027-03-12）
- [x] 回传虚构路径草图（截止 2027-02-25）

## 引荐
- 虚构周岚（同为 FICT-CORPUS-01 中的虚构人物）。
"""

FICT_ZHOU_MD = """---
name: 虚构周岚
aliases: [周岚（虚构）, Fictional Zhou Lan]
tags: [虚构人物, 档案管理, 同名边界]
email: fict.zhou@example.invalid
phone: []
contact_every: 45
role: 虚构档案管理员
org: 栈桥虚构林场
field: 虚构档案与借阅登记
met: 2026-05-08
met_via: 虚构春季样地会
introduced_by: 虚构林澄
hometown: 雾杉镇（虚构）
birthday: 1991-12-03
location: 栈桥虚构林场档案室
language: 中文
last_contact: 2027-02-11
next_contact: 2027-03-18
next_reason: 核对虚构附件借阅记录
---

# 虚构周岚（FICT-F01-PERSON-02）

> 本文件全部内容为公开测试用虚构资料；与虚构林澄是不同人物，供第二人物、同名/别名边界与附件核对使用。

## 人物印象
- 虚构人物；负责整理虚构林场的借阅卡片与附件目录。
- 与虚构林澄协作，但姓名、角色与联系节奏彼此独立，便于检查同名与别名边界。

## 近期关注
- 核对虚构附件 `people/attachments/fict-note.txt` 的借阅记录。
- 整理 2027 年春季虚构档案目录。

## 我能提供的帮助
- 解释虚构档案编号与借阅登记格式。
- 协助核对虚构附件的登记日期与保管人。

## 专长与资源
- 档案编目、借阅登记、虚构附件清单维护。
- 保管虚构林场的借阅卡片盒（不含真实资料）。

## 往来记录
- 2027-02-11 线上 核对虚构附件借阅记录
- 2027-02-18 线下 转交虚构便签与登记表

## 人情往来
| 日期 | 类型 | 内容 | 场合 | 备注 |
|---|---|---|---|---|
| 2027-02-18 | 帮忙 | 登记虚构附件借阅卡片 | 档案室 | 无金额 |

## 待跟进事项
### 我答应对方的
- [ ] 更新虚构附件借阅台账（截止 2027-03-15）

### 对方答应我的
- [ ] 回传虚构样地照片（截止 2027-03-12）

## 引荐
- 虚构林澄（FICT-CORPUS-01 中第一人物；两人的文件不得互相替代）。
"""

FICT_NOTE_TXT = """FICT-F01-ATTACHMENT-01
FICT-CORPUS-01 纯虚构附件（people/attachments/fict-note.txt）
============================================================

说明：本文件是公开测试用的纯虚构便签，不是真实文件；不得替换为真实附件或真实资料。

便签内容（全部虚构）
- 记录人：虚构周岚（栈桥虚构林场档案室）
- 关联人物：虚构林澄
- 关联事项：春季虚构样地照片与路径草图
- 虚构日期：2027-02-18
- 原字节核对：中文正文 + 补充平面符号 🧭 + 仅 LF 换行 + 末尾恰好一个 LF

提醒
- 本附件用于检查附件原字节的无损读取、写回与摘要核对。
- 文件内不包含真实姓名、真实联系方式、真实路径或真实资料。
"""

FILES = (
    {
        "path": "_template.md",
        "role": "template",
        "marker": "FICT-F01-TEMPLATE-01",
        "required_tokens": (
            "虚构",
            "虚构新人物模板",
            "## 人物印象",
            "## 近期关注",
            "## 我能提供的帮助",
            "## 专长与资源",
            "## 往来记录",
            "## 人情往来",
            "## 待跟进事项",
            "## 引荐",
        ),
        "content": TEMPLATE_MD,
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（_template.md）",
    },
    {
        "path": "people/fict-lin.md",
        "role": "person-primary-supplementary-plane",
        "marker": "FICT-F01-PERSON-01",
        "required_tokens": (
            "虚构",
            "虚构林澄",
            "🧭",
            "## 人物印象",
            "## 往来记录",
            "## 待跟进事项",
        ),
        "content": FICT_LIN_MD,
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（people/fict-lin.md）",
    },
    {
        "path": "people/fict-zhou.md",
        "role": "person-second-same-name-boundary",
        "marker": "FICT-F01-PERSON-02",
        "required_tokens": (
            "虚构",
            "虚构周岚",
            "同名",
            "别名边界",
            "## 人物印象",
            "## 往来记录",
            "## 待跟进事项",
        ),
        "content": FICT_ZHOU_MD,
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（people/fict-zhou.md）",
    },
    {
        "path": "people/attachments/fict-note.txt",
        "role": "attachment-raw-bytes",
        "marker": "FICT-F01-ATTACHMENT-01",
        "required_tokens": (
            "虚构",
            "虚构附件",
            "虚构周岚",
            "🧭",
            "2027-02-18",
        ),
        "content": FICT_NOTE_TXT,
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（people/attachments/fict-note.txt）",
    },
)

EXPECTED_SAMPLE_TREE = SAMPLE_TREE
EXPECTED_DIRECTORIES = REQUIRED_DIRECTORIES
EXPECTED_FILE_PATHS = tuple(item["path"] for item in FILES)

OPTIONAL_AVATAR = {
    "included": False,
    "path": "people/avatars/fict-lin.jpg",
    "variant_id": "FICT-CORPUS-01-OPT-AVATAR",
    "marker": "FICT-F01-AVATAR-OPT-01",
    "status": "NOT_PRESENT",
    "rule": (
        "FICT-CORPUS-01 候选快照不含可选头像；样本树内出现 people/avatars/ 或任何额外项必须拒绝"
        "（OPTIONAL_AVATAR_PRESENT/UNEXPECTED_ENTRY）。可选头像若启用，必须作为独立语料变体 "
        "FICT-CORPUS-01-OPT-AVATAR 与独立向量 ID 登记，不得替换本候选成员或摘要。"
    ),
}

LIMITS = {"manifest_max_bytes": 1048576, "sample_file_max_bytes": 5242880}

BYTE_CONSTRAINTS = {
    "encoding": "UTF-8",
    "bom": False,
    "newline": "LF",
    "forbid_cr": True,
    "forbid_crlf": True,
    "forbid_nul": True,
    "final_newline_count": 1,
    "forbid_extra_final_lf": True,
    "marker_occurrences_per_file": 1,
    "forbid_foreign_markers": True,
}

FICTIONAL_SAFEGUARDS = {
    "explicit_markers_required": True,
    "fictional_token": "虚构",
    "email_domain_suffix": ".invalid",
    "phone_fields_must_be_empty": True,
    "forbid_ascii_digit_runs_of_7_or_more": True,
    "note": (
        "四文件均含唯一 FICT-F01 标记、虚构字样与正文；邮箱仅使用 .invalid 保留域名，"
        "phone 字段为空，且不含连续 7 位及以上 ASCII 数字。该规则用于辅助核查纯虚构与"
        "无联系方式；不能替代人工隐私复核。"
    ),
}

REJECTION_CONTRACT = {
    "corpus_dir_invalid": "CORPUS_DIR_INVALID",
    "extra_entry": "UNEXPECTED_ENTRY",
    "hidden_entry": "HIDDEN_ENTRY",
    "missing_entry": "MISSING_ENTRY",
    "optional_avatar_present": "OPTIONAL_AVATAR_PRESENT",
    "symlink": "SYMLINK",
    "hardlink": "HARDLINK",
    "unsupported_file_type": "UNSUPPORTED_FILE_TYPE",
    "wrong_type": "WRONG_TYPE",
    "unsafe_path": "UNSAFE_PATH",
    "limit_exceeded": "LIMIT_EXCEEDED",
    "unreadable": "UNREADABLE",
    "bom": "BOM",
    "cr_or_crlf": "CR_OR_CRLF",
    "nul_byte": "NUL_BYTE",
    "invalid_utf8": "INVALID_UTF8",
    "final_newline": "FINAL_NEWLINE",
    "marker_missing": "MARKER_MISSING",
    "marker_duplicated": "MARKER_DUPLICATED",
    "foreign_marker": "FOREIGN_MARKER",
    "required_token_missing": "REQUIRED_TOKEN_MISSING",
    "length_mismatch": "LENGTH_MISMATCH",
    "sha256_mismatch": "SHA256_MISMATCH",
    "non_fictional_contact": "NON_FICTIONAL_CONTACT",
    "manifest_missing": "MANIFEST_MISSING",
    "manifest_invalid": "MANIFEST_INVALID",
    "manifest_hash_mismatch": "MANIFEST_HASH_MISMATCH",
    "unknown_field": "UNKNOWN_FIELD",
    "passphrase_ref_mismatch": "PASSPHRASE_REF_MISMATCH",
    "internal_error": "VALIDATION_ERROR",
}

SOURCE_REFS = (
    {
        "doc": "VECTOR-PLAN",
        "path": "android/fixtures/crypto/VECTOR-PLAN.md",
        "sections": ["§4.1", "§4.2", "§4.3", "§6.2", "§6.3", "§6.4"],
        "pr": "#77",
        "commit": "53dcaf5d2c6f01c2b85eecb3a7099787c7b133b45bf403d529aa90408caba90c",
    },
    {
        "doc": "VECTOR-CASES",
        "path": "android/fixtures/crypto/VECTOR-CASES.md",
        "sections": ["§1.1", "§2", "§5"],
        "pr": "#77",
        "commit": "53dcaf5d2c6f01c2b85eecb3a7099787c7b133b45bf403d529aa90408caba90c",
    },
    {
        "doc": "CONTRACTS",
        "path": "android/contracts/CONTRACTS.md",
        "sections": ["C-I01", "C-I02", "C-M01"],
        "pr": "#66",
        "commit": "855b7c07b39b8525d63615e44a9890838d8e78e3d9c0a7cd6dc3ea57d5a17b4f",
    },
    {
        "doc": "DOMAIN-FIXTURES",
        "path": "android/fixtures/domain/DOMAIN-FIXTURES.md",
        "sections": ["§0.1", "§0.3", "F02-MD-00"],
        "pr": "#67",
        "commit": "f371dba36e81ef6762d2ae9ca6abd50fc6255c14c06aa9734c278ec8c482f4b9",
    },
    {
        "doc": "DOMAIN-EXPECTED",
        "path": "android/fixtures/domain/DOMAIN-EXPECTED.md",
        "sections": ["§0.5", "F02-MD-00"],
        "pr": "#67",
        "commit": "f371dba36e81ef6762d2ae9ca6abd50fc6255c14c06aa9734c278ec8c482f4b9",
    },
)

# Public fictional constants from VECTOR-PLAN §4.2-§4.3 and VECTOR-CASES §2.
# Not secrets; never use with a real vault.
_PV_ROWS = (
    ("F01-PV-01", "PV-CH-12", "松风竹影清泉明月石桥小雨", "NFC", "PV-C01",
     "中文 12 码点；通过长度阶段；UTF-16 单元同为 12。"),
    ("F01-PV-02", "PV-CH-11", "松风竹影清泉明月石桥小", "NFC", "PV-C02",
     "中文 11 码点；原始不足 12，拒绝；不得用 NFC 后 UTF-8 字节数替代。"),
    ("F01-PV-03", "PV-EM-12", "松风竹影清泉明月石桥🧭🧭", "NFC", "PV-C03",
     "补充平面 2 个码点（U+1F9ED ×2）；UTF-16 单元 14；通过长度阶段。"),
    ("F01-PV-04", "PV-EM-11", "松风竹影清泉明月石桥🧭", "NFC", "PV-C04",
     "补充平面 1 个码点；原始 11 码点，拒绝；UTF-16 单元为 12，不得按 UTF-16 误接收。"),
    ("F01-PV-05", "PV-NFC-BOTH-NFC", "Café Léna 2027!", "NFC", "PV-C05",
     "NFC 形式（é 为 U+00E9 ×2）；与 F01-PV-06 规范等价且双方原始均 >=12。"),
    ("F01-PV-06", "PV-NFC-BOTH-NFD", "Cafe\u0301 Le\u0301na 2027!", "NFD", "PV-C05",
     "NFD 形式；原始 17 码点，NFC 后 15 码点；通过长度阶段；NFC 后输入字节与 F01-PV-05 相同。"),
    ("F01-PV-07", "PV-NFC-ONE-NFC", "Café Léna 7", "NFC", "PV-C06",
     "NFC 形式；原始 11 码点，拒绝；NFC 后 UTF-8 13 字节不足为据。"),
    ("F01-PV-08", "PV-NFC-ONE-NFD", "Cafe\u0301 Le\u0301na 7", "NFD", "PV-C06",
     "NFD 形式；原始 13 码点通过长度阶段，NFC 后 11 码点不二次检查；接受结果可与 F01-PV-07 不同。"),
)
_PV_CASE_ROWS = (
    ("PV-C01", ("F01-PV-01",), "ACCEPT", "原始码点 12；先原始长度检查，再 NFC→UTF-8；可用于正式正向样本口令。"),
    ("PV-C02", ("F01-PV-02",), "REJECT", "原始少于 12，在 KDF/写入前拒绝；不得按 NFC 后 UTF-8 字节数或 UTF-16 单元放行。"),
    ("PV-C03", ("F01-PV-03",), "ACCEPT", "原始 12 码点通过；补充平面每字符按 1 码点；不得把 UTF-16 单元 14 当长度依据。"),
    ("PV-C04", ("F01-PV-04",), "REJECT", "原始仅 11 码点，拒绝；不得因 UTF-16 单元为 12 而误接受。"),
    ("PV-C05", ("F01-PV-05", "F01-PV-06"), "ACCEPT_BOTH_NFC_EQUAL",
     "双方原始均 >=12；NFC 后同为 15 码点 / 17 字节；不得因原始 17 与 15 不同而派生不同输入。"),
    ("PV-C06", ("F01-PV-07", "F01-PV-08"), "NFC_REJECT_NFD_ACCEPT",
     "NFC 形态原始 11 拒绝；NFD 形态原始 13 通过长度阶段，NFC 后仅 11 码点也不二次检查。"),
)
PASSPHRASE_SPEC_REF = "VECTOR-PLAN §4.2–§4.3；VECTOR-CASES §2"


def _codepoints_hex(text: str) -> str:
    return " ".join(f"{ord(ch):04X}" for ch in text)


def _passphrase_refs() -> dict:
    descriptors = []
    for descriptor_id, input_id, text, form, case_id, note in _PV_ROWS:
        nfc = unicodedata.normalize("NFC", text)
        raw_cp = len(text)
        descriptors.append({
            "descriptor_id": descriptor_id,
            "input_id": input_id,
            "input": text,
            "input_form": form,
            "input_codepoints_hex": _codepoints_hex(text),
            "raw_codepoints": raw_cp,
            "nfc_codepoints": len(nfc),
            "nfc_utf8_bytes": len(nfc.encode("utf-8")),
            "utf16_code_units": len(text.encode("utf-16-le")) // 2,
            "expected_length_stage": "ACCEPT" if raw_cp >= 12 else "REJECT",
            "case_id": case_id,
            "status": "NOT_RUN",
            "note": note,
        })
    by_id = {item["descriptor_id"]: item for item in descriptors}
    cases = []
    for case_id, descriptor_ids, outcome, note in _PV_CASE_ROWS:
        cases.append({
            "case_id": case_id,
            "descriptor_ids": list(descriptor_ids),
            "input_ids": [by_id[item]["input_id"] for item in descriptor_ids],
            "expected_outcome": outcome,
            "status": "NOT_RUN",
            "note": note,
        })
    return {
        "spec_ref": PASSPHRASE_SPEC_REF,
        "public_fictional_constants_only": True,
        "never_for_real_vault": True,
        "execution_status": "NOT_RUN",
        "descriptor_count": len(descriptors),
        "case_count": len(cases),
        "descriptors": descriptors,
        "cases": cases,
    }


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _script_dir() -> Path:
    return Path(__file__).resolve().parent


def _tool_hashes() -> tuple[str, str]:
    generator_sha = _sha256_hex(Path(__file__).resolve().read_bytes())
    validator_path = _script_dir() / VALIDATOR_NAME
    try:
        validator_sha = _sha256_hex(validator_path.read_bytes())
    except OSError as exc:
        raise SystemExit(
            f"error: sibling {VALIDATOR_NAME} is required for provenance hash: {exc.strerror}"
        ) from None
    return generator_sha, validator_sha


def expected_files() -> dict[str, bytes]:
    return {item["path"]: item["content"].encode("utf-8") for item in FILES}


def build_manifest(contents: dict[str, bytes]) -> dict:
    generator_sha, validator_sha = _tool_hashes()
    files = []
    for item in FILES:
        data = contents[item["path"]]
        files.append({
            "path": item["path"],
            "role": item["role"],
            "required": True,
            "encoding": "UTF-8",
            "bom": False,
            "newline": "LF",
            "final_newline_count": 1,
            "nul_allowed": False,
            "marker": item["marker"],
            "required_tokens": list(item["required_tokens"]),
            "byte_length": len(data),
            "sha256": _sha256_hex(data),
            "source": item["source"],
        })
    return {
        "manifest_schema": MANIFEST_SCHEMA,
        "manifest_schema_version": MANIFEST_SCHEMA_VERSION,
        "corpus_id": CORPUS_ID,
        "corpus_version": CORPUS_VERSION,
        "snapshot_revision": SNAPSHOT_REVISION,
        "freeze_status": FREEZE_STATUS,
        "status_note": (
            "候选精确字节与摘要已登记并可由生成器确定性重建；独立复核批准前保持 "
            "PENDING_INDEPENDENT_REVIEW，不得视为已冻结、已批准或安全通过。"
        ),
        "task_id": TASK_ID,
        "sample_tree": EXPECTED_SAMPLE_TREE,
        "required_directories": list(EXPECTED_DIRECTORIES),
        "limits": dict(LIMITS),
        "byte_constraints": dict(BYTE_CONSTRAINTS),
        "files": files,
        "optional_avatar": dict(OPTIONAL_AVATAR),
        "fictional_safeguards": dict(FICTIONAL_SAFEGUARDS),
        "rejection_contract": dict(REJECTION_CONTRACT),
        "provenance": {
            "task_card": TASK_ID,
            "planning_baseline": PLANNING_BASELINE,
            "work_snapshot_baseline": WORK_SNAPSHOT_BASELINE,
            "corpus_source": (
                "由 F01-2A 在 generate_corpus.py 中内嵌的候选纯虚构字面量确定性生成；"
                "未复制 tests/fixtures，未读取或使用任何真实资料、真实联系人、真实库或真实附件。"
            ),
            "source_snapshot_note": (
                "规划基线 0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd；"
                "工作区源码快照基线 445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1；"
                "输入文档取自只读工作区源码快照，提交 SHA 取自任务卡 refs.json；"
                "未执行 Git 写操作、未联网、未安装依赖。"
            ),
            "source_refs": [
                {
                    "doc": ref["doc"],
                    "path": ref["path"],
                    "sections": list(ref["sections"]),
                    "pr": ref["pr"],
                    "commit": ref["commit"],
                }
                for ref in SOURCE_REFS
            ],
            "tooling": {
                "generator": {"path": GENERATOR_NAME, "version": 1, "sha256": generator_sha},
                "validator": {"path": VALIDATOR_NAME, "version": 1, "sha256": validator_sha},
                "tests": {"path": TESTS_RELATIVE_PATH},
            },
            "no_crypto_materials": True,
            "no_crypto_details": (
                "本交付仅含公开纯虚构明文语料、清单与引用映射；未生成任何密钥、盐、nonce、"
                "密文、口令派生结果、私库或交换包。"
            ),
        },
        "passphrase_refs": _passphrase_refs(),
        "independent_review": {
            "status": "PENDING",
            "reviewer": None,
            "reviewed_at": None,
            "note": (
                "独立复核成员由总负责人另行指派；作者不得自批；本候选在独立复核批准前保持 "
                "PENDING_INDEPENDENT_REVIEW。"
            ),
        },
    }


def manifest_bytes(manifest: dict) -> bytes:
    return (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build_all() -> tuple[dict[str, bytes], bytes]:
    contents = expected_files()
    return contents, manifest_bytes(build_manifest(contents))


# ------------------------------------------------------------- safe checking


def _read_regular_nofollow(path: Path, max_bytes: int) -> bytes:
    flags = os.O_RDONLY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError("not a regular file")
        if st.st_nlink != 1:
            raise OSError("hard link is not allowed")
        if st.st_size > max_bytes:
            raise OSError("file exceeds limit")
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise OSError("file exceeds limit")
            chunks.append(chunk)
        data = b"".join(chunks)
        if len(data) != st.st_size:
            raise OSError("file changed while reading")
        return data
    finally:
        os.close(fd)


def _verify_existing(corpus_dir: Path) -> list[str]:
    problems: list[str] = []
    try:
        st = os.lstat(corpus_dir)
    except OSError as exc:
        return [f"corpus directory cannot be read: {exc.strerror or type(exc).__name__}"]
    if stat.S_ISLNK(st.st_mode):
        return ["corpus directory must not be a symlink"]
    if not stat.S_ISDIR(st.st_mode):
        return ["corpus path is not a directory"]

    contents, expected_manifest = build_all()
    manifest_path = corpus_dir / MANIFEST_NAME
    try:
        mst = os.lstat(manifest_path)
    except OSError:
        problems.append(f"{MANIFEST_NAME}: missing")
    else:
        if stat.S_ISLNK(mst.st_mode):
            problems.append(f"{MANIFEST_NAME}: symlink")
        elif not stat.S_ISREG(mst.st_mode):
            problems.append(f"{MANIFEST_NAME}: not a regular file")
        else:
            try:
                actual = _read_regular_nofollow(manifest_path, LIMITS["manifest_max_bytes"])
            except OSError as exc:
                problems.append(f"{MANIFEST_NAME}: unreadable ({exc.strerror or 'error'})")
            else:
                if actual != expected_manifest:
                    problems.append(f"{MANIFEST_NAME}: content differs from deterministic expectation")

    tree_root = corpus_dir / EXPECTED_SAMPLE_TREE
    try:
        tst = os.lstat(tree_root)
    except OSError:
        problems.append(f"{EXPECTED_SAMPLE_TREE}: missing")
        return problems
    if stat.S_ISLNK(tst.st_mode):
        problems.append(f"{EXPECTED_SAMPLE_TREE}: symlink")
        return problems
    if not stat.S_ISDIR(tst.st_mode):
        problems.append(f"{EXPECTED_SAMPLE_TREE}: not a directory")
        return problems

    actual_dirs: set[str] = set()
    actual_files: set[str] = set()

    def walk(directory: Path, rel: str) -> None:
        try:
            names = sorted(os.listdir(directory))
        except OSError:
            problems.append(f"{EXPECTED_SAMPLE_TREE}/{rel}".rstrip("/") + ": unreadable")
            return
        for name in names:
            child = directory / name
            child_rel = f"{rel}/{name}" if rel else name
            label = f"{EXPECTED_SAMPLE_TREE}/{child_rel}"
            try:
                cst = os.lstat(child)
            except OSError:
                problems.append(f"{label}: cannot stat")
                continue
            if stat.S_ISLNK(cst.st_mode):
                problems.append(f"{label}: symlink")
                continue
            if stat.S_ISDIR(cst.st_mode):
                actual_dirs.add(child_rel)
                walk(child, child_rel)
            elif stat.S_ISREG(cst.st_mode):
                if cst.st_nlink != 1:
                    problems.append(f"{label}: hard link")
                actual_files.add(child_rel)
            else:
                problems.append(f"{label}: unsupported file type")

    walk(tree_root, "")
    for rel_dir in EXPECTED_DIRECTORIES:
        if rel_dir not in actual_dirs:
            problems.append(f"{EXPECTED_SAMPLE_TREE}/{rel_dir}: missing directory")
    for rel_path in EXPECTED_FILE_PATHS:
        label = f"{EXPECTED_SAMPLE_TREE}/{rel_path}"
        if rel_path not in actual_files:
            problems.append(f"{label}: missing")
            continue
        try:
            st_file = os.lstat(tree_root / rel_path)
        except OSError:
            problems.append(f"{label}: cannot stat")
            continue
        if st_file.st_nlink != 1:
            continue
        try:
            data = _read_regular_nofollow(tree_root / rel_path, LIMITS["sample_file_max_bytes"])
        except OSError as exc:
            problems.append(f"{label}: unreadable ({exc.strerror or 'error'})")
            continue
        if data != contents[rel_path]:
            problems.append(f"{label}: bytes differ from deterministic expectation")
    expected_dirs = set(EXPECTED_DIRECTORIES)
    for rel_path in sorted(actual_files):
        if rel_path not in contents:
            problems.append(f"{EXPECTED_SAMPLE_TREE}/{rel_path}: unexpected file")
    for rel_dir in sorted(actual_dirs):
        if rel_dir not in expected_dirs:
            problems.append(f"{EXPECTED_SAMPLE_TREE}/{rel_dir}: unexpected directory")
    return problems


# ------------------------------------------------------------------- writing


def _write_new(path: Path, data: bytes, mode: int = 0o644) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags, mode)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(str(path), mode)
    except BaseException:
        try:
            os.close(fd)
        except OSError:
            pass
        raise


def _cleanup_created(corpus_dir: Path) -> None:
    tree_root = corpus_dir / EXPECTED_SAMPLE_TREE
    for path in [corpus_dir / MANIFEST_NAME, *(tree_root / p for p in EXPECTED_FILE_PATHS)]:
        try:
            os.unlink(str(path))
        except OSError:
            pass
    for directory in (tree_root / "people" / "attachments", tree_root / "people", tree_root):
        try:
            os.rmdir(str(directory))
        except OSError:
            pass


def generate_into(output_dir: Path) -> int:
    try:
        st = os.lstat(output_dir)
    except FileNotFoundError:
        st = None
    except OSError as exc:
        print(f"FAIL cannot inspect output directory: {exc.strerror or type(exc).__name__}")
        return 1
    if st is not None:
        if stat.S_ISLNK(st.st_mode):
            print("FAIL output directory must not be a symlink")
            return 1
        if not stat.S_ISDIR(st.st_mode):
            print("FAIL output path is not a directory")
            return 1
        try:
            if os.listdir(output_dir):
                print("FAIL output directory must be absent or empty")
                return 1
        except OSError as exc:
            print(f"FAIL cannot list output directory: {exc.strerror or type(exc).__name__}")
            return 1
    else:
        try:
            output_dir.mkdir(parents=True, mode=0o755)
        except OSError as exc:
            print(f"FAIL cannot create output directory: {exc.strerror or type(exc).__name__}")
            return 1

    contents, manifest_raw = build_all()
    tree_root = output_dir / EXPECTED_SAMPLE_TREE
    try:
        tree_root.mkdir(mode=0o755)
        os.chmod(str(tree_root), 0o755)
        for rel_dir in EXPECTED_DIRECTORIES:
            target = tree_root / rel_dir
            target.mkdir(mode=0o755)
            os.chmod(str(target), 0o755)
        for rel_path in EXPECTED_FILE_PATHS:
            _write_new(tree_root / rel_path, contents[rel_path])
        _write_new(output_dir / MANIFEST_NAME, manifest_raw)
    except OSError as exc:
        _cleanup_created(output_dir)
        print(f"FAIL write error: {exc.strerror or type(exc).__name__}")
        return 1

    problems = _verify_existing(output_dir)
    if problems:
        _cleanup_created(output_dir)
        print(f"FAIL generated output failed self-check ({len(problems)} problem(s))")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(
        f"OK generated {CORPUS_ID} revision={SNAPSHOT_REVISION} files=4 "
        f"manifest_sha256={_sha256_hex(manifest_raw)}"
    )
    return 0


def check_existing(corpus_dir: Path) -> int:
    problems = _verify_existing(corpus_dir)
    if problems:
        print(f"FAIL {CORPUS_ID} check failed ({len(problems)} problem(s))")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    contents, manifest_raw = build_all()
    print(
        f"OK {CORPUS_ID} check=reproducible files=4 "
        f"manifest_sha256={_sha256_hex(manifest_raw)}"
    )
    for path in EXPECTED_FILE_PATHS:
        print(f"  {_sha256_hex(contents[path])}  {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="generate_corpus.py",
        description="Deterministically generate or check the FICT-CORPUS-01 candidate.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        metavar="DIR",
        help=(
            "generation: absent/empty output directory that receives FICT-CORPUS-01/ and "
            "MANIFEST.json; with --check: corpus directory to check (default: script directory)"
        ),
    )
    parser.add_argument("--check", action="store_true", help="read-only reproduction check")
    args = parser.parse_args(argv)
    if args.check:
        return check_existing(args.output if args.output is not None else _script_dir())
    if args.output is None:
        parser.error("use --output DIR to generate, or --check to verify an existing corpus")
    return generate_into(args.output)


if __name__ == "__main__":
    raise SystemExit(main())
