#!/usr/bin/env python3
"""Read-only, fail-closed validator for the FICT-CORPUS-01 candidate.

It checks that MANIFEST.json and the sample tree FICT-CORPUS-01/ match the
frozen candidate snapshot and the public fictional constants from
VECTOR-PLAN §4.2-§4.3 / VECTOR-CASES §2.  It never writes, never follows
links and reports only relative labels (no local absolute paths).

Anchoring boundary: the validator anchors structure, fixed paths/markers,
frozen four-file lengths/SHA-256, sample bytes, manifest structural fields,
passphrase mapping constants, its own source hash and (when present alongside
MANIFEST.json) the generator hash.  It does NOT anchor MANIFEST.json's own
whole-file SHA-256 or free-text notes; the package-level MANIFEST.sha256 and
the reported manifest_sha256 cover that boundary (see README §5).

Exit codes: 0 valid, 1 validation failure, 2 usage error.
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import json
import os
import re
import stat
import sys
import unicodedata
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

MANIFEST_NAME = "MANIFEST.json"
EXPECTED_SAMPLE_TREE = "FICT-CORPUS-01"
EXPECTED_DIRECTORIES = ("people", "people/attachments")
EXPECTED_FILE_PATHS = (
    "_template.md",
    "people/fict-lin.md",
    "people/fict-zhou.md",
    "people/attachments/fict-note.txt",
)

MANIFEST_SCHEMA = "FICT-CORPUS-MANIFEST"
MANIFEST_SCHEMA_VERSION = 1
CORPUS_ID = "FICT-CORPUS-01"
CORPUS_VERSION = "0.1-draft"
SNAPSHOT_REVISION = "R1"
FREEZE_STATUS = "PENDING_INDEPENDENT_REVIEW"
TASK_ID = "F01-2A"
PLANNING_BASELINE = "0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd"
WORK_SNAPSHOT_BASELINE = "445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1"

VALIDATOR_NAME = "validate_corpus.py"
GENERATOR_NAME = "generate_corpus.py"
TESTS_RELATIVE_PATH = "tests/test_corpus.py"

# Frozen snapshot anchors (independent of MANIFEST.json declarations).
EXPECTED_FILE_BYTES: dict[str, int] = {
    "_template.md": 441,
    "people/fict-lin.md": 1898,
    "people/fict-zhou.md": 1931,
    "people/attachments/fict-note.txt": 760,
}
EXPECTED_FILE_SHA256: dict[str, str] = {
    "_template.md": "cb36a6bd98198bd400723db04544dd28e8398eadeacd9d1bd0d43a28fba3a686",
    "people/fict-lin.md": "1ba0245e6af5aed7290199ed301e001f5a3348ccb9c3ba9ff27724e1cdb8a55d",
    "people/fict-zhou.md": "4ac850e3ceee3d26980c0779c28c934b71c1acc1e41cbaf3a5eadac114b332a1",
    "people/attachments/fict-note.txt": "96ddba9bafe362b7b064830def99eb48c58ef6da38ea3629fc554aade3e0c34a",
}

EXPECTED_FILE_META: dict[str, dict[str, Any]] = {
    "_template.md": {
        "role": "template",
        "marker": "FICT-F01-TEMPLATE-01",
        "required_tokens": (
            "虚构", "虚构新人物模板", "## 人物印象", "## 近期关注", "## 我能提供的帮助",
            "## 专长与资源", "## 往来记录", "## 人情往来", "## 待跟进事项", "## 引荐",
        ),
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（_template.md）",
    },
    "people/fict-lin.md": {
        "role": "person-primary-supplementary-plane",
        "marker": "FICT-F01-PERSON-01",
        "required_tokens": ("虚构", "虚构林澄", "🧭", "## 人物印象", "## 往来记录", "## 待跟进事项"),
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（people/fict-lin.md）",
    },
    "people/fict-zhou.md": {
        "role": "person-second-same-name-boundary",
        "marker": "FICT-F01-PERSON-02",
        "required_tokens": (
            "虚构", "虚构周岚", "同名", "别名边界", "## 人物印象", "## 往来记录", "## 待跟进事项",
        ),
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（people/fict-zhou.md）",
    },
    "people/attachments/fict-note.txt": {
        "role": "attachment-raw-bytes",
        "marker": "FICT-F01-ATTACHMENT-01",
        "required_tokens": ("虚构", "虚构附件", "虚构周岚", "🧭", "2027-02-18"),
        "source": "generate_corpus.py 内嵌 FICT-CORPUS-01 候选纯虚构字面量（people/attachments/fict-note.txt）",
    },
}

OPTIONAL_AVATAR_MARKER = "FICT-F01-AVATAR-OPT-01"
ALL_MARKERS = tuple(meta["marker"] for meta in EXPECTED_FILE_META.values()) + (OPTIONAL_AVATAR_MARKER,)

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

OPTIONAL_AVATAR = {
    "included": False,
    "path": "people/avatars/fict-lin.jpg",
    "variant_id": "FICT-CORPUS-01-OPT-AVATAR",
    "marker": OPTIONAL_AVATAR_MARKER,
    "status": "NOT_PRESENT",
    "rule": (
        "FICT-CORPUS-01 候选快照不含可选头像；样本树内出现 people/avatars/ 或任何额外项必须拒绝"
        "（OPTIONAL_AVATAR_PRESENT/UNEXPECTED_ENTRY）。可选头像若启用，必须作为独立语料变体 "
        "FICT-CORPUS-01-OPT-AVATAR 与独立向量 ID 登记，不得替换本候选成员或摘要。"
    ),
}

FICTIONAL_SAFEGUARDS = {
    "explicit_markers_required": True,
    "fictional_token": "虚构",
    "email_domain_suffix": ".invalid",
    "phone_fields_must_be_empty": True,
    "forbid_ascii_digit_runs_of_7_or_more": True,
}
SAFEGUARDS_NOTE_NEEDLE = "不能替代人工隐私复核"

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

CORPUS_SOURCE = (
    "由 F01-2A 在 generate_corpus.py 中内嵌的候选纯虚构字面量确定性生成；"
    "未复制 tests/fixtures，未读取或使用任何真实资料、真实联系人、真实库或真实附件。"
)
NO_CRYPTO_DETAILS = (
    "本交付仅含公开纯虚构明文语料、清单与引用映射；未生成任何密钥、盐、nonce、"
    "密文、口令派生结果、私库或交换包。"
)
PASSPHRASE_SPEC_REF = "VECTOR-PLAN §4.2–§4.3；VECTOR-CASES §2"

_PV_ROWS = (
    ("F01-PV-01", "PV-CH-12", "松风竹影清泉明月石桥小雨", "NFC", "PV-C01"),
    ("F01-PV-02", "PV-CH-11", "松风竹影清泉明月石桥小", "NFC", "PV-C02"),
    ("F01-PV-03", "PV-EM-12", "松风竹影清泉明月石桥🧭🧭", "NFC", "PV-C03"),
    ("F01-PV-04", "PV-EM-11", "松风竹影清泉明月石桥🧭", "NFC", "PV-C04"),
    ("F01-PV-05", "PV-NFC-BOTH-NFC", "Café Léna 2027!", "NFC", "PV-C05"),
    ("F01-PV-06", "PV-NFC-BOTH-NFD", "Cafe\u0301 Le\u0301na 2027!", "NFD", "PV-C05"),
    ("F01-PV-07", "PV-NFC-ONE-NFC", "Café Léna 7", "NFC", "PV-C06"),
    ("F01-PV-08", "PV-NFC-ONE-NFD", "Cafe\u0301 Le\u0301na 7", "NFD", "PV-C06"),
)
_PV_CASE_ROWS = (
    ("PV-C01", ("F01-PV-01",), "ACCEPT"),
    ("PV-C02", ("F01-PV-02",), "REJECT"),
    ("PV-C03", ("F01-PV-03",), "ACCEPT"),
    ("PV-C04", ("F01-PV-04",), "REJECT"),
    ("PV-C05", ("F01-PV-05", "F01-PV-06"), "ACCEPT_BOTH_NFC_EQUAL"),
    ("PV-C06", ("F01-PV-07", "F01-PV-08"), "NFC_REJECT_NFD_ACCEPT"),
)
TOP_LEVEL_KEYS = (
    "manifest_schema", "manifest_schema_version", "corpus_id", "corpus_version",
    "snapshot_revision", "freeze_status", "status_note", "task_id", "sample_tree",
    "required_directories", "limits", "byte_constraints", "files", "optional_avatar",
    "fictional_safeguards", "rejection_contract", "provenance", "passphrase_refs",
    "independent_review",
)


class Issue:
    __slots__ = ("code", "path", "detail")

    def __init__(self, code: str, path: str, detail: str) -> None:
        self.code = code
        self.path = path
        self.detail = detail

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "path": self.path, "detail": self.detail}


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _is_int(value: object) -> bool:
    return type(value) is int


def _is_hex64(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _strict_equal(actual: object, expected: object) -> bool:
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():  # type: ignore[union-attr]
            return False
        return all(_strict_equal(actual[key], expected[key]) for key in expected)  # type: ignore[index]
    if isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(  # type: ignore[arg-type]
            _strict_equal(a, b) for a, b in zip(actual, expected)  # type: ignore[arg-type]
        )
    return actual == expected


def _path_problem(value: object) -> str | None:
    if not isinstance(value, str) or not value:
        return "path must be a non-empty string"
    if len(value) > 1024:
        return "path is too long"
    if "\x00" in value:
        return "path contains NUL"
    if value.startswith("/") or value.startswith("\\"):
        return "path must be relative"
    if re.match(r"^[A-Za-z]:", value):
        return "path must not contain a drive prefix"
    if "\\" in value:
        return "path must use forward slashes only"
    if value.endswith("/"):
        return "path must not end with a slash"
    for part in value.split("/"):
        if part in ("", ".", ".."):
            return "path contains an empty or traversal component"
        if part.startswith("."):
            return "path contains a hidden component"
        if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in part):
            return "path contains a control character"
    return None


def _expected_descriptors() -> list[dict[str, Any]]:
    out = []
    for descriptor_id, input_id, text, form, case_id in _PV_ROWS:
        nfc = unicodedata.normalize("NFC", text)
        raw_cp = len(text)
        out.append({
            "descriptor_id": descriptor_id,
            "input_id": input_id,
            "input": text,
            "input_form": form,
            "input_codepoints_hex": " ".join(f"{ord(ch):04X}" for ch in text),
            "raw_codepoints": raw_cp,
            "nfc_codepoints": len(nfc),
            "nfc_utf8_bytes": len(nfc.encode("utf-8")),
            "utf16_code_units": len(text.encode("utf-16-le")) // 2,
            "expected_length_stage": "ACCEPT" if raw_cp >= 12 else "REJECT",
            "case_id": case_id,
            "status": "NOT_RUN",
        })
    return out


def _expected_cases(descriptors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {item["descriptor_id"]: item for item in descriptors}
    return [
        {
            "case_id": case_id,
            "descriptor_ids": list(descriptor_ids),
            "input_ids": [by_id[item]["input_id"] for item in descriptor_ids],
            "expected_outcome": outcome,
            "status": "NOT_RUN",
        }
        for case_id, descriptor_ids, outcome in _PV_CASE_ROWS
    ]


# ------------------------------------------------------------- safe reading


class ReadError(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail


def _read_fd_bounded(fd: int, max_bytes: int) -> bytes:
    st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode):
        raise ReadError("WRONG_TYPE", "entry is not a regular file")
    if st.st_nlink != 1:
        raise ReadError("HARDLINK", "hard links are not allowed")
    if st.st_size > max_bytes:
        raise ReadError("LIMIT_EXCEEDED", f"file size {st.st_size} exceeds limit {max_bytes}")
    chunks: list[bytes] = []
    total = 0
    while True:
        try:
            chunk = os.read(fd, 65536)
        except OSError:
            raise ReadError("UNREADABLE", "read failed") from None
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise ReadError("LIMIT_EXCEEDED", f"file exceeds limit {max_bytes}")
        chunks.append(chunk)
    data = b"".join(chunks)
    if len(data) != st.st_size:
        raise ReadError("UNREADABLE", "file changed while reading")
    return data


def _open_relative_file(root_fd: int, rel_path: str) -> int:
    parts = rel_path.split("/")
    current = root_fd
    owned: list[int] = []
    try:
        for part in parts[:-1]:
            try:
                nxt = os.open(
                    part,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC
                    | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0),
                    dir_fd=current,
                )
            except OSError as exc:
                if exc.errno == errno.ELOOP:
                    raise ReadError("SYMLINK", "symlink in parent path") from None
                if exc.errno in (errno.EACCES, errno.EPERM):
                    raise ReadError("UNREADABLE", "parent directory is unreadable") from None
                raise ReadError("UNREADABLE", "parent directory could not be opened") from None
            owned.append(nxt)
            current = nxt
        try:
            return os.open(
                parts[-1],
                os.O_RDONLY | os.O_CLOEXEC
                | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0),
                dir_fd=current,
            )
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise ReadError("SYMLINK", "symlink is not allowed") from None
            if exc.errno in (errno.EACCES, errno.EPERM):
                raise ReadError("UNREADABLE", "file is not readable") from None
            if exc.errno == errno.ENOENT:
                raise ReadError("MISSING_ENTRY", "file disappeared while opening") from None
            raise ReadError("UNREADABLE", "file could not be opened") from None
    finally:
        for fd in owned:
            try:
                os.close(fd)
            except OSError:
                pass


def _read_regular_simple(path: Path, max_bytes: int) -> bytes:
    fd = os.open(str(path), os.O_RDONLY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0))
    try:
        return _read_fd_bounded(fd, max_bytes)
    finally:
        os.close(fd)


# --------------------------------------------------------------- manifest


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def _reject_constant(_token: str) -> Any:
    raise ValueError("non-finite JSON number")


def _decode_manifest(data: bytes, add) -> dict[str, Any] | None:
    if b"\x00" in data:
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest contains NUL")
    if data.startswith(b"\xef\xbb\xbf"):
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest must be UTF-8 without BOM")
    if b"\r" in data:
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest must use LF line endings only")
    if not data.endswith(b"\n") or data.endswith(b"\n\n"):
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest must end with exactly one LF")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest is not valid UTF-8")
        return None
    try:
        parsed = json.loads(
            text, object_pairs_hook=_reject_duplicate_pairs, parse_constant=_reject_constant
        )
    except (ValueError, RecursionError):
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest is not valid JSON or has duplicate keys")
        return None
    if not isinstance(parsed, dict):
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest root must be a JSON object")
        return None
    return parsed


def _check_keys(obj: dict[str, Any], keys: tuple[str, ...], label: str, add) -> None:
    for key in keys:
        if key not in obj:
            add("MANIFEST_INVALID", MANIFEST_NAME, f"{label} missing field {key!r}")
    for key in obj:
        if key not in keys:
            add("UNKNOWN_FIELD", MANIFEST_NAME, f"{label} unknown field {key!r}")


def _validate_manifest_schema(manifest: dict[str, Any], add) -> dict[str, tuple[int, str] | None]:
    declared: dict[str, tuple[int, str] | None] = {path: None for path in EXPECTED_FILE_PATHS}
    _check_keys(manifest, TOP_LEVEL_KEYS, "manifest", add)
    for key, expected in (
        ("manifest_schema", MANIFEST_SCHEMA),
        ("corpus_id", CORPUS_ID),
        ("corpus_version", CORPUS_VERSION),
        ("snapshot_revision", SNAPSHOT_REVISION),
        ("freeze_status", FREEZE_STATUS),
        ("task_id", TASK_ID),
    ):
        if manifest.get(key) != expected:
            add("MANIFEST_INVALID", MANIFEST_NAME, f"field {key!r} must equal the frozen value")
    if not (_is_int(manifest.get("manifest_schema_version")) and manifest.get("manifest_schema_version") == 1):
        add("MANIFEST_INVALID", MANIFEST_NAME, "manifest_schema_version must be integer 1")
    for key in ("status_note",):
        if not isinstance(manifest.get(key), str) or not manifest[key].strip():  # type: ignore[index]
            add("MANIFEST_INVALID", MANIFEST_NAME, f"{key} must be a non-empty string")

    sample_tree = manifest.get("sample_tree")
    problem = _path_problem(sample_tree)
    if problem:
        add("UNSAFE_PATH", MANIFEST_NAME, f"sample_tree: {problem}")
    elif sample_tree != EXPECTED_SAMPLE_TREE:
        add("MANIFEST_INVALID", MANIFEST_NAME, "sample_tree must equal the frozen tree name")
    if not _strict_equal(manifest.get("required_directories"), list(EXPECTED_DIRECTORIES)):
        add("MANIFEST_INVALID", MANIFEST_NAME, "required_directories must equal frozen value")
    for item in manifest.get("required_directories") or []:
        problem = _path_problem(item)
        if problem:
            add("UNSAFE_PATH", MANIFEST_NAME, f"required_directories: {problem}")
    if not _strict_equal(manifest.get("limits"), LIMITS):
        add("MANIFEST_INVALID", MANIFEST_NAME, "limits must equal frozen value")
    if not _strict_equal(manifest.get("byte_constraints"), BYTE_CONSTRAINTS):
        add("MANIFEST_INVALID", MANIFEST_NAME, "byte_constraints must equal frozen value")

    # files
    files = manifest.get("files")
    if not isinstance(files, list):
        add("MANIFEST_INVALID", MANIFEST_NAME, "files must be a list")
    else:
        if len(files) != len(EXPECTED_FILE_PATHS):
            add("MANIFEST_INVALID", MANIFEST_NAME, "files must contain exactly 4 entries")
        for index, expected_path in enumerate(EXPECTED_FILE_PATHS):
            label = f"files[{index}]"
            if index >= len(files):
                add("MANIFEST_INVALID", MANIFEST_NAME, f"missing {label}")
                continue
            entry = files[index]
            if not isinstance(entry, dict):
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label} must be an object")
                continue
            _check_keys(
                entry,
                ("path", "role", "required", "encoding", "bom", "newline", "final_newline_count",
                 "nul_allowed", "marker", "required_tokens", "byte_length", "sha256", "source"),
                label, add,
            )
            path = entry.get("path")
            problem = _path_problem(path)
            if problem:
                add("UNSAFE_PATH", MANIFEST_NAME, f"{label}.path: {problem}")
            if path != expected_path:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.path must equal frozen path")
            meta = EXPECTED_FILE_META[expected_path]
            if entry.get("role") != meta["role"]:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.role must equal frozen value")
            if entry.get("required") is not True:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.required must be true")
            if entry.get("encoding") != "UTF-8":
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.encoding must be UTF-8")
            if entry.get("bom") is not False:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.bom must be false")
            if entry.get("newline") != "LF":
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.newline must be LF")
            if not (_is_int(entry.get("final_newline_count")) and entry.get("final_newline_count") == 1):
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.final_newline_count must be 1")
            if entry.get("nul_allowed") is not False:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.nul_allowed must be false")
            if entry.get("marker") != meta["marker"]:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.marker must equal frozen marker")
            if not _strict_equal(entry.get("required_tokens"), list(meta["required_tokens"])):
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.required_tokens must equal frozen value")
            if entry.get("source") != meta["source"]:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.source must equal frozen value")
            length, digest = entry.get("byte_length"), entry.get("sha256")
            length_ok = _is_int(length) and length > 0
            digest_ok = _is_hex64(digest)
            if not length_ok:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.byte_length must be a positive integer")
            if not digest_ok:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.sha256 must be 64 lowercase hex digits")
            if length_ok and length != EXPECTED_FILE_BYTES[expected_path]:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.byte_length differs from frozen constant")
            if digest_ok and digest != EXPECTED_FILE_SHA256[expected_path]:
                add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.sha256 differs from frozen constant")
            if length_ok and digest_ok:
                declared[expected_path] = (length, digest)
            elif length_ok:
                declared[expected_path] = (length, EXPECTED_FILE_SHA256[expected_path])
            elif digest_ok:
                declared[expected_path] = (EXPECTED_FILE_BYTES[expected_path], digest)

    avatar = manifest.get("optional_avatar")
    if not isinstance(avatar, dict):
        add("MANIFEST_INVALID", MANIFEST_NAME, "optional_avatar must be an object")
    else:
        problem = _path_problem(avatar.get("path"))
        if problem:
            add("UNSAFE_PATH", MANIFEST_NAME, f"optional_avatar.path: {problem}")
        if not _strict_equal(avatar, OPTIONAL_AVATAR):
            add("MANIFEST_INVALID", MANIFEST_NAME, "optional_avatar must equal frozen value")

    safeguards = manifest.get("fictional_safeguards")
    if not isinstance(safeguards, dict):
        add("MANIFEST_INVALID", MANIFEST_NAME, "fictional_safeguards must be an object")
    else:
        expected_keys = set(FICTIONAL_SAFEGUARDS) | {"note"}
        if set(safeguards) != expected_keys:
            add("MANIFEST_INVALID", MANIFEST_NAME, "fictional_safeguards fields must equal frozen set")
        for key, expected in FICTIONAL_SAFEGUARDS.items():
            if not _strict_equal(safeguards.get(key), expected):
                add("MANIFEST_INVALID", MANIFEST_NAME, f"fictional_safeguards.{key} must equal frozen value")
        note = safeguards.get("note")
        if not isinstance(note, str) or SAFEGUARDS_NOTE_NEEDLE not in note:
            add("MANIFEST_INVALID", MANIFEST_NAME, "fictional_safeguards.note must state manual-review limitation")

    if not _strict_equal(manifest.get("rejection_contract"), REJECTION_CONTRACT):
        add("MANIFEST_INVALID", MANIFEST_NAME, "rejection_contract must equal frozen value")

    provenance = manifest.get("provenance")
    if not isinstance(provenance, dict):
        add("MANIFEST_INVALID", MANIFEST_NAME, "provenance must be an object")
    else:
        _check_keys(
            provenance,
            ("task_card", "planning_baseline", "work_snapshot_baseline", "corpus_source",
             "source_snapshot_note", "source_refs", "tooling", "no_crypto_materials",
             "no_crypto_details"),
            "provenance", add,
        )
        if provenance.get("task_card") != TASK_ID:
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.task_card must equal task ID")
        if provenance.get("planning_baseline") != PLANNING_BASELINE:
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.planning_baseline must equal frozen baseline")
        if provenance.get("work_snapshot_baseline") != WORK_SNAPSHOT_BASELINE:
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.work_snapshot_baseline must equal frozen baseline")
        if provenance.get("corpus_source") != CORPUS_SOURCE:
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.corpus_source must equal frozen statement")
        if not isinstance(provenance.get("source_snapshot_note"), str) or not provenance["source_snapshot_note"].strip():
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.source_snapshot_note must be non-empty")
        refs = provenance.get("source_refs")
        if not isinstance(refs, list) or len(refs) != len(SOURCE_REFS):
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.source_refs must list frozen source docs")
        else:
            for index, expected_ref in enumerate(SOURCE_REFS):
                ref = refs[index]
                label = f"provenance.source_refs[{index}]"
                if not isinstance(ref, dict):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"{label} must be an object")
                    continue
                _check_keys(ref, ("doc", "path", "sections", "pr", "commit"), label, add)
                problem = _path_problem(ref.get("path"))
                if problem:
                    add("UNSAFE_PATH", MANIFEST_NAME, f"{label}.path: {problem}")
                if not _strict_equal(ref, dict(expected_ref)):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"{label} must equal frozen source reference")
        tooling = provenance.get("tooling")
        if not isinstance(tooling, dict):
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.tooling must be an object")
        else:
            for key in ("generator", "validator", "tests"):
                if key not in tooling:
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"provenance.tooling missing {key!r}")
            for key in tooling:
                if key not in ("generator", "validator", "tests"):
                    add("UNKNOWN_FIELD", MANIFEST_NAME, f"provenance.tooling unknown {key!r}")
            for label, expected_path in (("generator", GENERATOR_NAME), ("validator", VALIDATOR_NAME)):
                item = tooling.get(label)
                if not isinstance(item, dict):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"provenance.tooling.{label} must be an object")
                    continue
                _check_keys(item, ("path", "version", "sha256"), f"provenance.tooling.{label}", add)
                if item.get("path") != expected_path:
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"provenance.tooling.{label}.path must equal frozen value")
                if not (_is_int(item.get("version")) and item.get("version") == 1):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"provenance.tooling.{label}.version must be 1")
                if not _is_hex64(item.get("sha256")):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"provenance.tooling.{label}.sha256 must be hex64")
            tests = tooling.get("tests")
            if not isinstance(tests, dict):
                add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.tooling.tests must be an object")
            else:
                _check_keys(tests, ("path",), "provenance.tooling.tests", add)
                if tests.get("path") != TESTS_RELATIVE_PATH:
                    add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.tooling.tests.path must equal frozen value")
        if provenance.get("no_crypto_materials") is not True:
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.no_crypto_materials must be true")
        if provenance.get("no_crypto_details") != NO_CRYPTO_DETAILS:
            add("MANIFEST_INVALID", MANIFEST_NAME, "provenance.no_crypto_details must equal frozen statement")

    passphrase = manifest.get("passphrase_refs")
    if not isinstance(passphrase, dict):
        add("MANIFEST_INVALID", MANIFEST_NAME, "passphrase_refs must be an object")
    else:
        _check_keys(
            passphrase,
            ("spec_ref", "public_fictional_constants_only", "never_for_real_vault",
             "execution_status", "descriptor_count", "case_count", "descriptors", "cases"),
            "passphrase_refs", add,
        )
        if passphrase.get("spec_ref") != PASSPHRASE_SPEC_REF:
            add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, "passphrase_refs.spec_ref must equal frozen reference")
        if passphrase.get("public_fictional_constants_only") is not True:
            add("MANIFEST_INVALID", MANIFEST_NAME, "public_fictional_constants_only must be true")
        if passphrase.get("never_for_real_vault") is not True:
            add("MANIFEST_INVALID", MANIFEST_NAME, "never_for_real_vault must be true")
        if passphrase.get("execution_status") != "NOT_RUN":
            add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, "execution_status must be NOT_RUN")
        expected_descriptors = _expected_descriptors()
        expected_cases = _expected_cases(expected_descriptors)
        if not (_is_int(passphrase.get("descriptor_count")) and passphrase.get("descriptor_count") == 8):
            add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, "descriptor_count must be 8")
        if not (_is_int(passphrase.get("case_count")) and passphrase.get("case_count") == 6):
            add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, "case_count must be 6")
        descriptors = passphrase.get("descriptors")
        if not isinstance(descriptors, list) or len(descriptors) != 8:
            add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, "descriptors must contain 8 entries")
        else:
            for index, expected in enumerate(expected_descriptors):
                actual = descriptors[index]
                label = f"passphrase_refs.descriptors[{index}]"
                if not isinstance(actual, dict):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"{label} must be an object")
                    continue
                _check_keys(actual, tuple(expected) + ("note",), label, add)
                for key, value in expected.items():
                    if not _strict_equal(actual.get(key), value):
                        add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, f"{label}.{key} mismatch")
                if not isinstance(actual.get("note"), str) or not actual["note"].strip():
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.note must be non-empty")
        cases = passphrase.get("cases")
        if not isinstance(cases, list) or len(cases) != 6:
            add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, "cases must contain 6 entries")
        else:
            for index, expected in enumerate(expected_cases):
                actual = cases[index]
                label = f"passphrase_refs.cases[{index}]"
                if not isinstance(actual, dict):
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"{label} must be an object")
                    continue
                _check_keys(actual, tuple(expected) + ("note",), label, add)
                for key, value in expected.items():
                    if not _strict_equal(actual.get(key), value):
                        add("PASSPHRASE_REF_MISMATCH", MANIFEST_NAME, f"{label}.{key} mismatch")
                if not isinstance(actual.get("note"), str) or not actual["note"].strip():
                    add("MANIFEST_INVALID", MANIFEST_NAME, f"{label}.note must be non-empty")

    review = manifest.get("independent_review")
    if not isinstance(review, dict):
        add("MANIFEST_INVALID", MANIFEST_NAME, "independent_review must be an object")
    else:
        _check_keys(review, ("status", "reviewer", "reviewed_at", "note"), "independent_review", add)
        if review.get("status") != "PENDING":
            add("MANIFEST_INVALID", MANIFEST_NAME, "independent_review.status must be PENDING (no self-approval)")
        if review.get("reviewer") is not None:
            add("MANIFEST_INVALID", MANIFEST_NAME, "independent_review.reviewer must be null before assignment")
        if review.get("reviewed_at") is not None:
            add("MANIFEST_INVALID", MANIFEST_NAME, "independent_review.reviewed_at must be null before review")
        if not isinstance(review.get("note"), str) or not review["note"].strip():
            add("MANIFEST_INVALID", MANIFEST_NAME, "independent_review.note must be non-empty")
    return declared


def _validate_tooling_hashes(corpus_dir: Path, manifest: dict[str, Any], add) -> None:
    provenance = manifest.get("provenance")
    if not isinstance(provenance, dict):
        return
    tooling = provenance.get("tooling")
    if not isinstance(tooling, dict):
        return
    val = tooling.get("validator")
    if isinstance(val, dict) and _is_hex64(val.get("sha256")):
        try:
            own = Path(__file__).resolve().read_bytes()
        except OSError:
            add("MANIFEST_HASH_MISMATCH", MANIFEST_NAME, "cannot read validator source for hash check")
        else:
            if _sha256_hex(own) != val.get("sha256"):
                add("MANIFEST_HASH_MISMATCH", MANIFEST_NAME, "validator source hash does not match manifest")
    gen = tooling.get("generator")
    if isinstance(gen, dict) and _is_hex64(gen.get("sha256")) and gen.get("path") == GENERATOR_NAME:
        gen_path = corpus_dir / GENERATOR_NAME
        try:
            gst = os.lstat(gen_path)
        except FileNotFoundError:
            gst = None
        except OSError:
            add("MANIFEST_HASH_MISMATCH", MANIFEST_NAME, "cannot inspect sibling generator")
            gst = None
        if gst is not None:
            if stat.S_ISLNK(gst.st_mode):
                add("SYMLINK", GENERATOR_NAME, "tooling generator must not be a symlink")
            elif stat.S_ISREG(gst.st_mode):
                if gst.st_nlink != 1:
                    add("HARDLINK", GENERATOR_NAME, "tooling generator must not be a hard link")
                try:
                    gdata = _read_regular_simple(gen_path, LIMITS["manifest_max_bytes"])
                except OSError:
                    add("MANIFEST_HASH_MISMATCH", MANIFEST_NAME, "cannot read sibling generator")
                else:
                    if _sha256_hex(gdata) != gen.get("sha256"):
                        add("MANIFEST_HASH_MISMATCH", MANIFEST_NAME, "generator source hash does not match manifest")


# ------------------------------------------------------------------ content


_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+")
_PHONE_FIELD_RE = re.compile(r"(?m)^phone:[ \t]*(.*)$")
_DIGIT_RUN_RE = re.compile(r"[0-9]{7,}")
_BOM_BYTES = b"\xef\xbb\xbf"


def _validate_text_content(rel_path: str, data: bytes, add) -> None:
    label = f"{EXPECTED_SAMPLE_TREE}/{rel_path}"
    meta = EXPECTED_FILE_META[rel_path]
    if b"\x00" in data:
        add("NUL_BYTE", label, "NUL byte is not allowed")
    if b"\r" in data:
        kind = "CRLF" if b"\r\n" in data else "CR"
        add("CR_OR_CRLF", label, f"{kind} line ending is not allowed; LF only")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        add("INVALID_UTF8", label, "file is not valid UTF-8")
        text = None
    if data.startswith(_BOM_BYTES):
        add("BOM", label, "UTF-8 BOM is not allowed")
    elif text is not None and "\ufeff" in text:
        add("BOM", label, "U+FEFF BOM character is not allowed")
    if not data.endswith(b"\n") or data.endswith(b"\n\n"):
        add("FINAL_NEWLINE", label, "file must end with exactly one LF and no extra final blank line")
    if text is None:
        return
    marker = meta["marker"]
    count = text.count(marker)
    if count == 0:
        add("MARKER_MISSING", label, f"required unique marker {marker} is missing")
    elif count > 1:
        add("MARKER_DUPLICATED", label, f"marker {marker} must occur exactly once")
    for other in ALL_MARKERS:
        if other != marker and other in text:
            add("FOREIGN_MARKER", label, f"foreign marker {other} must not appear in this file")
    for token in meta["required_tokens"]:
        if token not in text:
            add("REQUIRED_TOKEN_MISSING", label, f"required fictional token {token!r} is missing")
    if "虚构" not in text:
        add("REQUIRED_TOKEN_MISSING", label, "required fictional token '虚构' is missing")
    for match in _EMAIL_RE.findall(text):
        domain = match.rsplit("@", 1)[-1].lower()
        if not domain.endswith(".invalid"):
            add("NON_FICTIONAL_CONTACT", label, "email domain is not the reserved .invalid domain")
    if rel_path.endswith(".md"):
        for match in _PHONE_FIELD_RE.finditer(text):
            if match.group(1).strip() not in ("", "[]"):
                add("NON_FICTIONAL_CONTACT", label, "phone field must be empty in fictional corpus")
    if _DIGIT_RUN_RE.search(text):
        add("NON_FICTIONAL_CONTACT", label, "contains 7+ consecutive ASCII digits")


# --------------------------------------------------------------------- tree


def _validate_tree(corpus_fd: int, declared: dict[str, tuple[int, str] | None], add) -> dict[str, dict[str, Any]]:
    actual_info: dict[str, dict[str, Any]] = {}
    expected_dirs = set(EXPECTED_DIRECTORIES)
    expected_files = set(EXPECTED_FILE_PATHS)
    try:
        root_st = os.stat(EXPECTED_SAMPLE_TREE, dir_fd=corpus_fd, follow_symlinks=False)
    except FileNotFoundError:
        add("MISSING_ENTRY", EXPECTED_SAMPLE_TREE, "sample tree directory is missing")
        return actual_info
    except OSError:
        add("UNREADABLE", EXPECTED_SAMPLE_TREE, "sample tree cannot be inspected")
        return actual_info
    if stat.S_ISLNK(root_st.st_mode):
        add("SYMLINK", EXPECTED_SAMPLE_TREE, "sample tree must not be a symlink")
        return actual_info
    if not stat.S_ISDIR(root_st.st_mode):
        add("WRONG_TYPE", EXPECTED_SAMPLE_TREE, "sample tree must be a directory")
        return actual_info
    try:
        root_fd = os.open(
            EXPECTED_SAMPLE_TREE,
            os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0),
            dir_fd=corpus_fd,
        )
    except OSError as exc:
        add("SYMLINK" if exc.errno == errno.ELOOP else "UNREADABLE", EXPECTED_SAMPLE_TREE, "sample tree cannot be opened")
        return actual_info

    seen: set[str] = set()
    readable: set[str] = set()

    def walk(dir_fd: int, rel: str) -> None:
        try:
            names = sorted(os.listdir(dir_fd))
        except OSError:
            add("UNREADABLE", f"{EXPECTED_SAMPLE_TREE}/{rel}".rstrip("/"), "directory cannot be listed")
            return
        for name in names:
            child_rel = f"{rel}/{name}" if rel else name
            label = f"{EXPECTED_SAMPLE_TREE}/{child_rel}"
            try:
                st = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
            except OSError:
                add("UNREADABLE", label, "entry cannot be inspected")
                continue
            seen.add(child_rel)
            mode = st.st_mode
            if stat.S_ISLNK(mode):
                add("SYMLINK", label, "symlinks are not allowed")
                continue
            if name.startswith("."):
                add("HIDDEN_ENTRY", label, "hidden entries are not allowed")
                continue
            if child_rel == "people/avatars" or child_rel.startswith("people/avatars/"):
                add("OPTIONAL_AVATAR_PRESENT", label, "optional avatar variant must not be mixed into FICT-CORPUS-01")
                continue
            if stat.S_ISDIR(mode):
                if child_rel in expected_files:
                    add("WRONG_TYPE", label, "expected a regular file, found a directory")
                    continue
                if child_rel in expected_dirs:
                    try:
                        child_fd = os.open(
                            name,
                            os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0),
                            dir_fd=dir_fd,
                        )
                    except OSError as exc:
                        add("SYMLINK" if exc.errno == errno.ELOOP else "UNREADABLE", label, "directory cannot be opened")
                        continue
                    try:
                        walk(child_fd, child_rel)
                    finally:
                        os.close(child_fd)
                else:
                    add("UNEXPECTED_ENTRY", label, "extra directory is not part of FICT-CORPUS-01")
                continue
            if stat.S_ISREG(mode):
                if child_rel in expected_dirs:
                    add("WRONG_TYPE", label, "expected a directory, found a regular file")
                    continue
                if child_rel not in expected_files:
                    add("UNEXPECTED_ENTRY", label, "extra file is not part of FICT-CORPUS-01")
                    continue
                if st.st_nlink != 1:
                    add("HARDLINK", label, "hard links are not allowed")
                    continue
                readable.add(child_rel)
                continue
            add("UNSUPPORTED_FILE_TYPE", label, "only regular files and directories are allowed")

    try:
        walk(root_fd, "")
    finally:
        os.close(root_fd)
    for rel_dir in EXPECTED_DIRECTORIES:
        if rel_dir not in seen:
            add("MISSING_ENTRY", f"{EXPECTED_SAMPLE_TREE}/{rel_dir}", "required directory is missing")
    for rel_path in EXPECTED_FILE_PATHS:
        if rel_path not in seen:
            add("MISSING_ENTRY", f"{EXPECTED_SAMPLE_TREE}/{rel_path}", "required file is missing")
    if not readable:
        return actual_info
    try:
        root_fd = os.open(
            EXPECTED_SAMPLE_TREE,
            os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0),
            dir_fd=corpus_fd,
        )
    except OSError:
        add("UNREADABLE", EXPECTED_SAMPLE_TREE, "sample tree cannot be reopened")
        return actual_info
    try:
        for rel_path in EXPECTED_FILE_PATHS:
            if rel_path not in readable:
                continue
            label = f"{EXPECTED_SAMPLE_TREE}/{rel_path}"
            try:
                fd = _open_relative_file(root_fd, rel_path)
                try:
                    data = _read_fd_bounded(fd, LIMITS["sample_file_max_bytes"])
                finally:
                    os.close(fd)
            except ReadError as exc:
                add(exc.code, label, exc.detail)
                continue
            except OSError:
                add("UNREADABLE", label, "file could not be read")
                continue
            actual_len, actual_sha = len(data), _sha256_hex(data)
            actual_info[rel_path] = {"path": rel_path, "byte_length": actual_len, "sha256": actual_sha}
            target = declared.get(rel_path)
            if target is None:
                target_len, target_sha = EXPECTED_FILE_BYTES[rel_path], EXPECTED_FILE_SHA256[rel_path]
                source = "frozen snapshot"
            else:
                target_len, target_sha = target
                source = "manifest/frozen snapshot"
            if actual_len != target_len:
                add("LENGTH_MISMATCH", label, f"actual length {actual_len} differs from {source} length {target_len}")
            if actual_sha != target_sha:
                add("SHA256_MISMATCH", label, f"actual SHA-256 differs from {source} SHA-256")
            _validate_text_content(rel_path, data, add)
    finally:
        os.close(root_fd)
    return actual_info


# ----------------------------------------------------------------- validate


def _finish(result: dict[str, Any], issues: list[Issue]) -> dict[str, Any]:
    result["errors"] = [issue.as_dict() for issue in issues]
    result["ok"] = not issues
    return result


def validate_corpus(corpus_dir: Path) -> dict[str, Any]:
    issues: list[Issue] = []

    def add(code: str, path: str, detail: str) -> None:
        issues.append(Issue(code, path, detail))

    result: dict[str, Any] = {
        "ok": False,
        "corpus_id": CORPUS_ID,
        "corpus_version": CORPUS_VERSION,
        "snapshot_revision": SNAPSHOT_REVISION,
        "freeze_status": FREEZE_STATUS,
        "sample_tree": EXPECTED_SAMPLE_TREE,
        "manifest_sha256": None,
        "file_count": len(EXPECTED_FILE_PATHS),
        "directory_count": len(EXPECTED_DIRECTORIES),
        "passphrase_descriptor_count": 8,
        "passphrase_case_count": 6,
        "files": [],
        "errors": [],
    }
    corpus_dir_str = os.path.abspath(str(corpus_dir))
    try:
        cst = os.lstat(corpus_dir_str)
    except OSError:
        add("CORPUS_DIR_INVALID", ".", "corpus directory is missing or cannot be inspected")
        return _finish(result, issues)
    if stat.S_ISLNK(cst.st_mode):
        add("SYMLINK", ".", "corpus directory must not be a symlink")
        return _finish(result, issues)
    if not stat.S_ISDIR(cst.st_mode):
        add("CORPUS_DIR_INVALID", ".", "corpus path is not a directory")
        return _finish(result, issues)
    try:
        corpus_fd = os.open(
            corpus_dir_str,
            os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0),
        )
    except OSError:
        add("CORPUS_DIR_INVALID", ".", "corpus directory cannot be opened")
        return _finish(result, issues)

    manifest: dict[str, Any] | None = None
    try:
        try:
            mst = os.stat(MANIFEST_NAME, dir_fd=corpus_fd, follow_symlinks=False)
        except FileNotFoundError:
            add("MANIFEST_MISSING", MANIFEST_NAME, "manifest file is missing")
            mst = None
        except OSError:
            add("UNREADABLE", MANIFEST_NAME, "manifest cannot be inspected")
            mst = None
        if mst is not None:
            if stat.S_ISLNK(mst.st_mode):
                add("SYMLINK", MANIFEST_NAME, "manifest must not be a symlink")
            elif not stat.S_ISREG(mst.st_mode):
                add("MANIFEST_INVALID", MANIFEST_NAME, "manifest must be a regular file")
            elif mst.st_nlink != 1:
                add("HARDLINK", MANIFEST_NAME, "manifest must not be a hard link")
            elif mst.st_size > LIMITS["manifest_max_bytes"]:
                add("MANIFEST_INVALID", MANIFEST_NAME, "manifest exceeds size limit")
            else:
                try:
                    fd = os.open(
                        MANIFEST_NAME,
                        os.O_RDONLY | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0)
                        | getattr(os, "O_NONBLOCK", 0),
                        dir_fd=corpus_fd,
                    )
                except OSError as exc:
                    add("SYMLINK" if exc.errno == errno.ELOOP else "UNREADABLE", MANIFEST_NAME, "manifest cannot be opened")
                    fd = None
                if fd is not None:
                    try:
                        manifest_raw = _read_fd_bounded(fd, LIMITS["manifest_max_bytes"])
                    except ReadError as exc:
                        add(exc.code, MANIFEST_NAME, exc.detail)
                        manifest_raw = None
                    finally:
                        os.close(fd)
                    if manifest_raw is not None:
                        result["manifest_sha256"] = _sha256_hex(manifest_raw)
                        manifest = _decode_manifest(manifest_raw, add)
        declared: dict[str, tuple[int, str] | None] = {path: None for path in EXPECTED_FILE_PATHS}
        if manifest is not None:
            declared = _validate_manifest_schema(manifest, add)
            _validate_tooling_hashes(Path(corpus_dir_str), manifest, add)
        actual_info = _validate_tree(corpus_fd, declared, add)
        result["files"] = [
            actual_info.get(path) or {"path": path, "byte_length": None, "sha256": None}
            for path in EXPECTED_FILE_PATHS
        ]
    finally:
        os.close(corpus_fd)
    return _finish(result, issues)


def _human_report(result: dict[str, Any]) -> str:
    if result["ok"]:
        return (
            f"OK corpus={result['corpus_id']} version={result['corpus_version']} "
            f"revision={result['snapshot_revision']} files={result['file_count']} "
            f"dirs={result['directory_count']} manifest_sha256={result['manifest_sha256'] or 'n/a'} "
            f"passphrase_descriptors={result['passphrase_descriptor_count']} "
            f"passphrase_cases={result['passphrase_case_count']}"
        )
    lines = [f"FAIL corpus={result['corpus_id']} errors={len(result['errors'])}"]
    for err in result["errors"]:
        lines.append(f"  [{err['code']}] {err['path']}: {err['detail']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="validate_corpus.py",
        description="Read-only fail-closed validation of the FICT-CORPUS-01 candidate and manifest.",
    )
    parser.add_argument("--corpus-dir", type=Path, default=None, metavar="DIR")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON report")
    args = parser.parse_args(argv)
    target = Path(os.path.abspath(__file__)).parent if args.corpus_dir is None else args.corpus_dir
    try:
        result = validate_corpus(target)
    except Exception:
        result = {
            "ok": False,
            "corpus_id": CORPUS_ID,
            "corpus_version": CORPUS_VERSION,
            "snapshot_revision": SNAPSHOT_REVISION,
            "freeze_status": FREEZE_STATUS,
            "sample_tree": EXPECTED_SAMPLE_TREE,
            "manifest_sha256": None,
            "file_count": len(EXPECTED_FILE_PATHS),
            "directory_count": len(EXPECTED_DIRECTORIES),
            "passphrase_descriptor_count": 8,
            "passphrase_case_count": 6,
            "files": [],
            "errors": [{"code": "VALIDATION_ERROR", "path": ".", "detail": "unexpected validation error (fail-closed)"}],
        }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(_human_report(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
