#!/usr/bin/env python3
"""Standard-library unittest suite for the FICT-CORPUS-01 candidate.

Covers the canonical corpus, manifest/tree/content rejection cases, clean-room
reproducibility, read-only validator behaviour and a cross-check of the eight
passphrase descriptors and six PV cases against VECTOR-PLAN §4.2-§4.3 and
VECTOR-CASES §2 when those source documents are present.

Run from the repository root:
  python3 -B -m unittest discover -s android/fixtures/crypto/corpus/tests -p 'test_corpus.py' -v
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

CORPUS_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = CORPUS_DIR / "MANIFEST.json"
VALIDATOR = CORPUS_DIR / "validate_corpus.py"
GENERATOR = CORPUS_DIR / "generate_corpus.py"
SAMPLE_NAME = "FICT-CORPUS-01"
TREE = CORPUS_DIR / SAMPLE_NAME
PYTHON = sys.executable

FILE_PATHS = (
    "_template.md",
    "people/fict-lin.md",
    "people/fict-zhou.md",
    "people/attachments/fict-note.txt",
)
MARKERS = {
    "_template.md": "FICT-F01-TEMPLATE-01",
    "people/fict-lin.md": "FICT-F01-PERSON-01",
    "people/fict-zhou.md": "FICT-F01-PERSON-02",
    "people/attachments/fict-note.txt": "FICT-F01-ATTACHMENT-01",
}
ALL_MARKERS = tuple(MARKERS.values()) + ("FICT-F01-AVATAR-OPT-01",)
EXPECTED_DIRS = ("people", "people/attachments")
PLANNING_BASELINE = "0f5b35e1ec6bb10e6a4412a5a2cd75281f4e2f7ddec65bad3588e128ff5879bd"
WORK_BASELINE = "445a1d261e1d7a1cd7ed0fd9f1901fb2e3aaf5056842c04965f7b5a5184e16e1"

# Independent copy of public constants from VECTOR-PLAN §4.3:
# descriptor -> (input_id, input, raw, nfc, nfc_utf8, utf16, case, stage, form)
EXPECTED_DESCRIPTORS = {
    "F01-PV-01": ("PV-CH-12", "松风竹影清泉明月石桥小雨", 12, 12, 36, 12, "PV-C01", "ACCEPT", "NFC"),
    "F01-PV-02": ("PV-CH-11", "松风竹影清泉明月石桥小", 11, 11, 33, 11, "PV-C02", "REJECT", "NFC"),
    "F01-PV-03": ("PV-EM-12", "松风竹影清泉明月石桥🧭🧭", 12, 12, 38, 14, "PV-C03", "ACCEPT", "NFC"),
    "F01-PV-04": ("PV-EM-11", "松风竹影清泉明月石桥🧭", 11, 11, 34, 12, "PV-C04", "REJECT", "NFC"),
    "F01-PV-05": ("PV-NFC-BOTH-NFC", "Café Léna 2027!", 15, 15, 17, 15, "PV-C05", "ACCEPT", "NFC"),
    "F01-PV-06": ("PV-NFC-BOTH-NFD", "Cafe\u0301 Le\u0301na 2027!", 17, 15, 17, 17, "PV-C05", "ACCEPT", "NFD"),
    "F01-PV-07": ("PV-NFC-ONE-NFC", "Café Léna 7", 11, 11, 13, 11, "PV-C06", "REJECT", "NFC"),
    "F01-PV-08": ("PV-NFC-ONE-NFD", "Cafe\u0301 Le\u0301na 7", 13, 11, 13, 13, "PV-C06", "ACCEPT", "NFD"),
}
EXPECTED_CASES = {
    "PV-C01": (["F01-PV-01"], ["PV-CH-12"], "ACCEPT"),
    "PV-C02": (["F01-PV-02"], ["PV-CH-11"], "REJECT"),
    "PV-C03": (["F01-PV-03"], ["PV-EM-12"], "ACCEPT"),
    "PV-C04": (["F01-PV-04"], ["PV-EM-11"], "REJECT"),
    "PV-C05": (["F01-PV-05", "F01-PV-06"], ["PV-NFC-BOTH-NFC", "PV-NFC-BOTH-NFD"], "ACCEPT_BOTH_NFC_EQUAL"),
    "PV-C06": (["F01-PV-07", "F01-PV-08"], ["PV-NFC-ONE-NFC", "PV-NFC-ONE-NFD"], "NFC_REJECT_NFD_ACCEPT"),
}
ABS_PATH_PATTERN = re.compile(r"(?<![\w.])/(?:tmp|var|home|root|etc|usr)/")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    return sha256_hex(path.read_bytes())


class CorpusTestBase(unittest.TestCase):
    maxDiff = None

    def _run_validator(self, corpus_dir: Path, *, json_mode: bool = True):
        cmd = [PYTHON, "-B", str(VALIDATOR), "--corpus-dir", str(corpus_dir)]
        if json_mode:
            cmd.append("--json")
        proc = subprocess.run(
            cmd, cwd=str(CORPUS_DIR), capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120,
        )
        report = None
        if json_mode:
            try:
                report = json.loads(proc.stdout)
            except json.JSONDecodeError:
                report = None
        return proc, report

    def _assert_no_absolute_paths(self, text: str, corpus_dir: Path) -> None:
        for needle in (str(corpus_dir), str(corpus_dir.resolve()), str(CORPUS_DIR), str(CORPUS_DIR.resolve())):
            self.assertNotIn(needle, text)
        self.assertNotRegex(text, ABS_PATH_PATTERN)
        self.assertNotIn("Traceback", text)

    def _assert_valid(self, corpus_dir: Path) -> dict:
        proc, report = self._run_validator(corpus_dir)
        self.assertEqual(proc.returncode, 0, f"stdout={proc.stdout!r} stderr={proc.stderr!r}")
        self.assertIsNotNone(report, f"invalid JSON: {proc.stdout!r}")
        assert report is not None
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["corpus_id"], "FICT-CORPUS-01")
        self.assertEqual(report["corpus_version"], "0.1-draft")
        self.assertEqual(report["freeze_status"], "PENDING_INDEPENDENT_REVIEW")
        self.assertEqual(report["file_count"], 4)
        self.assertEqual(report["directory_count"], 2)
        self._assert_no_absolute_paths(proc.stdout, corpus_dir)
        return report

    def _assert_rejected(self, corpus_dir: Path, *expected_codes: str) -> dict:
        proc, report = self._run_validator(corpus_dir)
        self.assertNotEqual(proc.returncode, 0, f"validator unexpectedly accepted: {proc.stdout!r}")
        self.assertIsNotNone(report, f"invalid JSON: {proc.stdout!r} stderr={proc.stderr!r}")
        assert report is not None
        self.assertFalse(report["ok"])
        found = {err["code"] for err in report["errors"]}
        for code in expected_codes:
            self.assertIn(code, found, f"expected {code}, got {sorted(found)}")
        self._assert_no_absolute_paths(proc.stdout, corpus_dir)
        self.assertEqual(proc.stderr, "")
        return report

    def _copy_corpus(self, *, with_generator: bool = False) -> Path:
        root = Path(tempfile.mkdtemp(prefix="fict-corpus-test-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        corpus = root / "corpus"
        corpus.mkdir()
        shutil.copytree(TREE, corpus / SAMPLE_NAME)
        shutil.copy2(MANIFEST_PATH, corpus / "MANIFEST.json")
        if with_generator:
            shutil.copy2(GENERATOR, corpus / "generate_corpus.py")
        return corpus

    def _read_manifest(self, corpus_dir: Path) -> dict:
        return json.loads((corpus_dir / "MANIFEST.json").read_text(encoding="utf-8"))

    def _write_manifest(self, corpus_dir: Path, manifest: dict) -> None:
        text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
        (corpus_dir / "MANIFEST.json").write_bytes(text.encode("utf-8"))

    def _mutate_manifest(self, corpus: Path, mutate) -> None:
        manifest = self._read_manifest(corpus)
        mutate(manifest)
        self._write_manifest(corpus, manifest)

    def _sub_file(self, corpus: Path, rel_path: str, old: str, new: str, count: int = 1) -> None:
        path = corpus / SAMPLE_NAME / rel_path
        data = path.read_bytes()
        old_b, new_b = old.encode("utf-8"), new.encode("utf-8")
        self.assertIn(old_b, data, f"mutation target not found in {rel_path}: {old!r}")
        path.write_bytes(data.replace(old_b, new_b, count))

    def _tree_snapshot(self, root: Path) -> dict[str, tuple[str, str]]:
        out: dict[str, tuple[str, str]] = {}
        for current, dirs, files in os.walk(root, followlinks=False):
            current_path = Path(current)
            rel_dir = current_path.relative_to(root).as_posix()
            rel_dir = "" if rel_dir == "." else rel_dir
            for name in sorted(dirs):
                out[f"{rel_dir}/{name}" if rel_dir else name] = ("dir", "")
            for name in sorted(files):
                rel = f"{rel_dir}/{name}" if rel_dir else name
                path = current_path / name
                out[rel] = ("symlink", "") if path.is_symlink() else ("file", file_digest(path))
        return out


# ================================================================ canonical


class CanonicalCorpusTests(CorpusTestBase):
    def test_validator_accepts_canonical_corpus(self):
        report = self._assert_valid(CORPUS_DIR)
        manifest = self._read_manifest(CORPUS_DIR)
        self.assertEqual(report["manifest_sha256"], sha256_hex(MANIFEST_PATH.read_bytes()))
        self.assertEqual(report["files"], [
            {"path": e["path"], "byte_length": e["byte_length"], "sha256": e["sha256"]}
            for e in manifest["files"]
        ])

    def test_validator_human_output_relative_and_read_only(self):
        before = self._tree_snapshot(CORPUS_DIR)
        proc = subprocess.run(
            [PYTHON, "-B", str(VALIDATOR)], cwd=str(CORPUS_DIR), capture_output=True,
            text=True, encoding="utf-8", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = [line for line in proc.stdout.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("OK corpus=FICT-CORPUS-01 version=0.1-draft"))
        self.assertIn("files=4 dirs=2", lines[0])
        self.assertIn("passphrase_descriptors=8 passphrase_cases=6", lines[0])
        self._assert_no_absolute_paths(proc.stdout, CORPUS_DIR)
        self.assertEqual(proc.stderr, "")
        self.assertEqual(before, self._tree_snapshot(CORPUS_DIR))

    def test_manifest_matches_digests_and_exact_tree(self):
        manifest = self._read_manifest(CORPUS_DIR)
        self.assertEqual(manifest["sample_tree"], SAMPLE_NAME)
        self.assertEqual(manifest["required_directories"], list(EXPECTED_DIRS))
        self.assertEqual([e["path"] for e in manifest["files"]], list(FILE_PATHS))
        snapshot = self._tree_snapshot(TREE)
        expected = {"_template.md": "file", "people": "dir", "people/fict-lin.md": "file",
                    "people/fict-zhou.md": "file", "people/attachments": "dir",
                    "people/attachments/fict-note.txt": "file"}
        self.assertEqual(set(snapshot), set(expected))
        for rel, kind in expected.items():
            self.assertEqual(snapshot[rel][0], kind, rel)
        for entry in manifest["files"]:
            data = (TREE / entry["path"]).read_bytes()
            self.assertEqual(entry["byte_length"], len(data), entry["path"])
            self.assertEqual(entry["sha256"], sha256_hex(data), entry["path"])
            self.assertEqual(entry["marker"], MARKERS[entry["path"]])
        self.assertIs(manifest["optional_avatar"]["included"], False)
        self.assertEqual(manifest["optional_avatar"]["status"], "NOT_PRESENT")
        self.assertEqual(manifest["optional_avatar"]["path"], "people/avatars/fict-lin.jpg")
        self.assertFalse((TREE / "people/avatars").exists())

    def test_manifest_encoding_json_hygiene_and_dual_baselines(self):
        data = MANIFEST_PATH.read_bytes()
        self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", data)
        self.assertNotIn(b"\x00", data)
        self.assertTrue(data.endswith(b"\n") and not data.endswith(b"\n\n"))

        def no_dupes(pairs):
            out = {}
            for k, v in pairs:
                if k in out:
                    raise ValueError(f"duplicate key {k}")
                out[k] = v
            return out

        manifest = json.loads(data.decode("utf-8"), object_pairs_hook=no_dupes)
        self.assertEqual(manifest["manifest_schema"], "FICT-CORPUS-MANIFEST")
        self.assertEqual(manifest["manifest_schema_version"], 1)
        self.assertEqual(manifest["freeze_status"], "PENDING_INDEPENDENT_REVIEW")
        self.assertEqual(manifest["independent_review"]["status"], "PENDING")
        self.assertIsNone(manifest["independent_review"]["reviewer"])
        self.assertIs(manifest["provenance"]["no_crypto_materials"], True)
        self.assertEqual(manifest["provenance"]["planning_baseline"], PLANNING_BASELINE)
        self.assertEqual(manifest["provenance"]["work_snapshot_baseline"], WORK_BASELINE)
        self.assertIn(PLANNING_BASELINE, manifest["provenance"]["source_snapshot_note"])
        self.assertIn(WORK_BASELINE, manifest["provenance"]["source_snapshot_note"])

    def test_sample_files_byte_and_marker_rules(self):
        for rel in FILE_PATHS:
            data = (TREE / rel).read_bytes()
            with self.subTest(path=rel):
                self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
                self.assertNotIn(b"\r", data)
                self.assertNotIn(b"\x00", data)
                self.assertTrue(data.endswith(b"\n"))
                self.assertFalse(data.endswith(b"\n\n"))
                text = data.decode("utf-8")
                self.assertEqual(text.count(MARKERS[rel]), 1)
                for other in ALL_MARKERS:
                    if other != MARKERS[rel]:
                        self.assertNotIn(other, text)
                self.assertIn("虚构", text)
                self.assertIsNone(re.search(r"[0-9]{7,}", text))

    def test_required_fictional_tokens(self):
        lin = (TREE / "people/fict-lin.md").read_text(encoding="utf-8")
        zhou = (TREE / "people/fict-zhou.md").read_text(encoding="utf-8")
        note = (TREE / "people/attachments/fict-note.txt").read_text(encoding="utf-8")
        template = (TREE / "_template.md").read_text(encoding="utf-8")
        for token in ("虚构林澄", "虚构周岚", "🧭"):
            self.assertIn(token, lin)
        for token in ("虚构周岚", "虚构林澄", "同名", "别名边界"):
            self.assertIn(token, zhou)
        for token in ("🧭", "2027-02-18", "虚构附件"):
            self.assertIn(token, note)
        self.assertIn("虚构新人物模板", template)
        for heading in ("## 人物印象", "## 近期关注", "## 我能提供的帮助", "## 专长与资源",
                        "## 往来记录", "## 人情往来", "## 待跟进事项", "## 引荐"):
            self.assertIn(heading + "\n", template)
        self.assertEqual(lin.count("🧭"), 1)
        self.assertEqual(note.count("🧭"), 1)

    def test_fictional_safeguards(self):
        for rel in FILE_PATHS:
            text = (TREE / rel).read_text(encoding="utf-8")
            with self.subTest(path=rel):
                self.assertNotIn("tests/fixtures", text)
                self.assertNotIn("RMVAULT1", text)
                self.assertNotIn("ForestPrivate01", text)
                for match in re.findall(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+", text):
                    self.assertTrue(match.lower().endswith(".invalid"), match)
                if rel.endswith(".md"):
                    for match in re.finditer(r"(?m)^phone:[ \t]*(.*)$", text):
                        self.assertIn(match.group(1).strip(), ("", "[]"))
        guard = self._read_manifest(CORPUS_DIR)["fictional_safeguards"]
        self.assertEqual(guard["fictional_token"], "虚构")
        self.assertEqual(guard["email_domain_suffix"], ".invalid")
        self.assertIs(guard["phone_fields_must_be_empty"], True)
        self.assertIs(guard["forbid_ascii_digit_runs_of_7_or_more"], True)
        self.assertIn("不能替代人工隐私复核", guard["note"])

    def test_template_and_person_frontmatter(self):
        template = (TREE / "_template.md").read_text(encoding="utf-8")
        self.assertTrue(template.startswith("---\n"))
        self.assertIn("\n---\n", template)
        self.assertIn("\nname:\n", template)
        for key in ("aliases", "tags", "email", "phone", "contact_every", "role", "org",
                    "met", "last_contact", "next_contact"):
            self.assertIn(f"\n{key}:", template)
        for rel, name in (("people/fict-lin.md", "虚构林澄"), ("people/fict-zhou.md", "虚构周岚")):
            text = (TREE / rel).read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: " + name + "\n"))
            self.assertIn("\nphone: []\n", text)
            self.assertTrue(text.endswith("。\n"))
            self.assertIn("## 引荐\n", text)
        note = (TREE / "people/attachments/fict-note.txt").read_text(encoding="utf-8")
        self.assertTrue(note.startswith("FICT-F01-ATTACHMENT-01\n"))
        self.assertNotIn("---\n", note)

    def test_no_crypto_materials_or_binary(self):
        for rel in FILE_PATHS:
            data = (TREE / rel).read_bytes()
            with self.subTest(path=rel):
                self.assertNotIn(b"\xff\xd8\xff", data)
                self.assertNotIn(b"RMVAULT1", data)
                self.assertNotIn(b"ForestPrivate01", data)
        snapshot = self._tree_snapshot(TREE)
        self.assertEqual(sorted(p for p, (k, _) in snapshot.items() if k == "file"), sorted(FILE_PATHS))
        manifest = self._read_manifest(CORPUS_DIR)
        self.assertIs(manifest["optional_avatar"]["included"], False)
        self.assertIs(manifest["provenance"]["no_crypto_materials"], True)
        self.assertIn("未生成任何密钥", manifest["provenance"]["no_crypto_details"])

    def test_passphrase_mapping_matches_constants(self):
        pv = self._read_manifest(CORPUS_DIR)["passphrase_refs"]
        self.assertEqual(pv["spec_ref"], "VECTOR-PLAN §4.2–§4.3；VECTOR-CASES §2")
        self.assertIs(pv["public_fictional_constants_only"], True)
        self.assertIs(pv["never_for_real_vault"], True)
        self.assertEqual(pv["execution_status"], "NOT_RUN")
        self.assertEqual(pv["descriptor_count"], 8)
        self.assertEqual(pv["case_count"], 6)
        self.assertEqual([d["descriptor_id"] for d in pv["descriptors"]], [f"F01-PV-{i:02d}" for i in range(1, 9)])
        self.assertEqual([c["case_id"] for c in pv["cases"]], [f"PV-C{i:02d}" for i in range(1, 7)])
        for item in pv["descriptors"]:
            (input_id, text, raw_cp, nfc_cp, nfc_utf8, utf16, case_id, stage, form) = EXPECTED_DESCRIPTORS[item["descriptor_id"]]
            with self.subTest(descriptor=item["descriptor_id"]):
                self.assertEqual(item["input_id"], input_id)
                self.assertEqual(item["input"], text)
                self.assertEqual(item["raw_codepoints"], raw_cp)
                self.assertEqual(item["nfc_codepoints"], nfc_cp)
                self.assertEqual(item["nfc_utf8_bytes"], nfc_utf8)
                self.assertEqual(item["utf16_code_units"], utf16)
                self.assertEqual(item["case_id"], case_id)
                self.assertEqual(item["expected_length_stage"], stage)
                self.assertEqual(item["input_form"], form)
                self.assertEqual(item["status"], "NOT_RUN")
                self.assertEqual(item["input_codepoints_hex"], " ".join(f"{ord(c):04X}" for c in text))
                self.assertTrue(item["note"].strip())
        for case in pv["cases"]:
            expected_ids, expected_inputs, expected_outcome = EXPECTED_CASES[case["case_id"]]
            with self.subTest(case=case["case_id"]):
                self.assertEqual(case["descriptor_ids"], expected_ids)
                self.assertEqual(case["input_ids"], expected_inputs)
                self.assertEqual(case["expected_outcome"], expected_outcome)
                self.assertEqual(case["status"], "NOT_RUN")
                self.assertTrue(case["note"].strip())
        by_id = {d["descriptor_id"]: d for d in pv["descriptors"]}
        self.assertEqual(unicodedata.normalize("NFC", by_id["F01-PV-06"]["input"]),
                         unicodedata.normalize("NFC", by_id["F01-PV-05"]["input"]))
        self.assertEqual(unicodedata.normalize("NFC", by_id["F01-PV-08"]["input"]),
                         unicodedata.normalize("NFC", by_id["F01-PV-07"]["input"]))

    def _find_doc(self, name: str) -> Path | None:
        candidates = [CORPUS_DIR.parent / name, *(p / name for p in CORPUS_DIR.parents)]
        return next((c for c in candidates if c.is_file()), None)

    def test_passphrase_mapping_docs_cross_check(self):
        plan_path, cases_path = self._find_doc("VECTOR-PLAN.md"), self._find_doc("VECTOR-CASES.md")
        if plan_path is None or cases_path is None:
            self.skipTest("VECTOR-PLAN.md/VECTOR-CASES.md are not present beside the corpus package")
        plan, cases = plan_path.read_text(encoding="utf-8"), cases_path.read_text(encoding="utf-8")
        pv = self._read_manifest(CORPUS_DIR)["passphrase_refs"]
        by_id = {item["descriptor_id"]: item for item in pv["descriptors"]}
        sec43 = plan.split("### 4.3", 1)[1].split("## 5.", 1)[0]
        rows = {}
        for line in sec43.splitlines():
            m = re.match(r"^\|\s*`(F01-PV-\d{2})`\s*\|\s*`([^`]+)`\s*\|\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)\s*"
                         r"\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|\s*$", line)
            if m:
                rows[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(4)), int(m.group(5)), m.group(6), m.group(7))
        self.assertEqual(len(rows), 8)
        for descriptor_id, (input_id, raw_cp, nfc_cp, nfc_utf8, case_id, status) in rows.items():
            item = by_id[descriptor_id]
            self.assertEqual((item["input_id"], item["raw_codepoints"], item["nfc_codepoints"],
                              item["nfc_utf8_bytes"], item["case_id"], item["status"]),
                             (input_id, raw_cp, nfc_cp, nfc_utf8, case_id, status))
        sec42 = plan.split("### 4.2", 1)[1].split("### 4.3", 1)[0]
        literals = {}
        for line in sec42.splitlines():
            m = re.match(r"^\|\s*`(PV-[A-Z0-9-]+)`\s*\|\s*`([^`]+)`", line)
            if m:
                literals[m.group(1)] = m.group(2)
        for descriptor_id in ("F01-PV-01", "F01-PV-02", "F01-PV-03", "F01-PV-04", "F01-PV-05", "F01-PV-07"):
            self.assertEqual(by_id[descriptor_id]["input"], literals[by_id[descriptor_id]["input_id"]])
        self.assertEqual(unicodedata.normalize("NFD", literals["PV-NFC-BOTH-NFC"]), by_id["F01-PV-06"]["input"])
        self.assertEqual(unicodedata.normalize("NFD", literals["PV-NFC-ONE-NFC"]), by_id["F01-PV-08"]["input"])
        desc_line = next(l for l in cases.splitlines() if "八个描述符" in l and "F01-PV-01" in l)
        for descriptor_id, input_id in re.findall(r"`(F01-PV-\d{2})=(PV-[A-Z0-9-]+)`", desc_line):
            self.assertEqual(by_id[descriptor_id]["input_id"], input_id)
        case_line = next(l for l in cases.splitlines() if "六个用例" in l and "PV-C01" in l)
        parsed = {}
        for segment in re.split("[；;。]", case_line.split("：", 1)[1]):
            m = re.search(r"PV-C\d\d", segment)
            if m:
                parsed[m.group(0)] = ["F01-PV-" + d for d in re.findall(r"(?:F01-PV-|/`?)(\d{2})", segment)]
        self.assertEqual(parsed, {c["case_id"]: c["descriptor_ids"] for c in pv["cases"]})
        self.assertEqual(len(parsed), 6)

    def test_generator_check_passes_canonical(self):
        proc = subprocess.run(
            [PYTHON, "-B", str(GENERATOR), "--check"], cwd=str(CORPUS_DIR), capture_output=True,
            text=True, encoding="utf-8", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(proc.stdout.startswith("OK FICT-CORPUS-01 check=reproducible files=4"))
        self.assertIn(sha256_hex(MANIFEST_PATH.read_bytes()), proc.stdout)
        self.assertNotIn(str(CORPUS_DIR), proc.stdout)
        self.assertEqual(proc.stderr, "")


# ================================================================ tooling


class ToolingAndReproducibilityTests(CorpusTestBase):
    def _run_generator(self, args: list[str], *, cwd: Path):
        return subprocess.run(
            [PYTHON, "-B", str(GENERATOR), *args], cwd=str(cwd), capture_output=True,
            text=True, encoding="utf-8", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120,
        )

    def test_generator_clean_reproducibility_two_runs(self):
        root = Path(tempfile.mkdtemp(prefix="fict-clean-gen-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        outputs = []
        for index in (1, 2):
            tool_dir = root / f"tool-{index}"
            tool_dir.mkdir()
            shutil.copy2(GENERATOR, tool_dir / "generate_corpus.py")
            shutil.copy2(VALIDATOR, tool_dir / "validate_corpus.py")
            out_dir = root / f"out-{index}"
            proc = subprocess.run(
                [PYTHON, "-B", str(tool_dir / "generate_corpus.py"), "--output", str(out_dir)],
                cwd=str(tool_dir), capture_output=True, text=True, encoding="utf-8",
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(proc.stdout.startswith("OK generated FICT-CORPUS-01"))
            outputs.append(out_dir)
        manifest_bytes = [(o / "MANIFEST.json").read_bytes() for o in outputs]
        self.assertEqual(manifest_bytes[0], manifest_bytes[1])
        self.assertEqual(manifest_bytes[0], MANIFEST_PATH.read_bytes())
        self.assertEqual(self._tree_snapshot(outputs[0] / SAMPLE_NAME), self._tree_snapshot(outputs[1] / SAMPLE_NAME))
        self.assertEqual(self._tree_snapshot(outputs[0] / SAMPLE_NAME), self._tree_snapshot(TREE))
        for out_dir in outputs:
            self._assert_valid(out_dir)

    def test_generator_refuses_non_empty_output(self):
        root = Path(tempfile.mkdtemp(prefix="fict-nonempty-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        out_dir = root / "out"
        out_dir.mkdir()
        sentinel = out_dir / "keep.txt"
        sentinel.write_text("keep\n", encoding="utf-8")
        proc = self._run_generator(["--output", str(out_dir)], cwd=root)
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(proc.stdout.startswith("FAIL"))
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep\n")
        self.assertFalse((out_dir / "MANIFEST.json").exists())
        self.assertFalse((out_dir / SAMPLE_NAME).exists())

    def test_generator_check_detects_tampering(self):
        corpus = self._copy_corpus()
        proc = self._run_generator(["--check", "--output", str(corpus)], cwd=CORPUS_DIR)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self._sub_file(corpus, "people/fict-lin.md", "Fictional Lin Cheng", "Fictional Lin Chenh")
        proc = self._run_generator(["--check", "--output", str(corpus)], cwd=CORPUS_DIR)
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(proc.stdout.startswith("FAIL"))

    def test_tooling_hashes_and_provenance(self):
        prov = self._read_manifest(CORPUS_DIR)["provenance"]
        self.assertEqual(prov["task_card"], "F01-2A")
        self.assertEqual(prov["planning_baseline"], PLANNING_BASELINE)
        self.assertEqual(prov["work_snapshot_baseline"], WORK_BASELINE)
        self.assertEqual(prov["tooling"]["generator"]["sha256"], sha256_hex(GENERATOR.read_bytes()))
        self.assertEqual(prov["tooling"]["validator"]["sha256"], sha256_hex(VALIDATOR.read_bytes()))
        self.assertEqual(prov["tooling"]["tests"]["path"], "tests/test_corpus.py")
        commits = {ref["doc"]: ref["commit"] for ref in prov["source_refs"]}
        self.assertEqual(commits["VECTOR-PLAN"], "53dcaf5d2c6f01c2b85eecb3a7099787c7b133b45bf403d529aa90408caba90c")
        self.assertEqual(commits["VECTOR-CASES"], "53dcaf5d2c6f01c2b85eecb3a7099787c7b133b45bf403d529aa90408caba90c")
        self.assertEqual(commits["CONTRACTS"], "855b7c07b39b8525d63615e44a9890838d8e78e3d9c0a7cd6dc3ea57d5a17b4f")
        self.assertEqual(commits["DOMAIN-FIXTURES"], "f371dba36e81ef6762d2ae9ca6abd50fc6255c14c06aa9734c278ec8c482f4b9")
        self.assertEqual(commits["DOMAIN-EXPECTED"], "f371dba36e81ef6762d2ae9ca6abd50fc6255c14c06aa9734c278ec8c482f4b9")

    def test_validator_read_only_on_protected_copy(self):
        corpus = self._copy_corpus()
        paths: list[Path] = []
        for current, _dirs, files in os.walk(corpus):
            current_path = Path(current)
            paths.append(current_path)
            paths.extend(current_path / name for name in files)
        before = {str(p.relative_to(corpus)): (p.stat().st_mtime_ns, p.stat().st_size) for p in paths}
        for path in sorted(paths, key=lambda p: len(p.parts), reverse=True):
            os.chmod(path, 0o500 if path.is_dir() else 0o400)
        try:
            self._assert_valid(corpus)
            after = {str(p.relative_to(corpus)): (p.stat().st_mtime_ns, p.stat().st_size) for p in paths}
            self.assertEqual(before, after)
        finally:
            for path in sorted(paths, key=lambda p: len(p.parts)):
                os.chmod(path, 0o700 if path.is_dir() else 0o600)

    def test_corpus_dir_edge_cases(self):
        root = Path(tempfile.mkdtemp(prefix="fict-edge-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        for label, target, code in (
            ("missing", root / "missing", "CORPUS_DIR_INVALID"),
            ("file", root / "a-file", "CORPUS_DIR_INVALID"),
            ("symlink", root / "linked", "SYMLINK"),
        ):
            if label == "file":
                target.write_text("x\n", encoding="utf-8")
            elif label == "symlink":
                real = root / "real-corpus"
                real.mkdir()
                shutil.copytree(TREE, real / SAMPLE_NAME)
                shutil.copy2(MANIFEST_PATH, real / "MANIFEST.json")
                os.symlink(real, target)
            with self.subTest(case=label):
                proc, report = self._run_validator(target)
                self.assertNotEqual(proc.returncode, 0)
                assert report is not None
                self.assertIn(code, {e["code"] for e in report["errors"]})
                self._assert_no_absolute_paths(proc.stdout, target)


# ================================================================ manifest


class ManifestRejectionTests(CorpusTestBase):
    def test_manifest_missing(self):
        corpus = self._copy_corpus()
        (corpus / "MANIFEST.json").unlink()
        self._assert_rejected(corpus, "MANIFEST_MISSING")

    def test_manifest_is_symlink(self):
        corpus = self._copy_corpus()
        target = corpus.parent / "real-manifest.json"
        shutil.copy2(corpus / "MANIFEST.json", target)
        (corpus / "MANIFEST.json").unlink()
        os.symlink(target, corpus / "MANIFEST.json")
        self._assert_rejected(corpus, "SYMLINK")

    def test_manifest_is_hardlink(self):
        corpus = self._copy_corpus()
        target = corpus.parent / "manifest-hardlink.json"
        shutil.copy2(corpus / "MANIFEST.json", target)
        (corpus / "MANIFEST.json").unlink()
        os.link(target, corpus / "MANIFEST.json")
        self._assert_rejected(corpus, "HARDLINK")

    def test_manifest_invalid_json(self):
        corpus = self._copy_corpus()
        (corpus / "MANIFEST.json").write_bytes(b"{not valid json\n")
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_bom(self):
        corpus = self._copy_corpus()
        data = (corpus / "MANIFEST.json").read_bytes()
        (corpus / "MANIFEST.json").write_bytes(b"\xef\xbb\xbf" + data)
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_crlf(self):
        corpus = self._copy_corpus()
        data = (corpus / "MANIFEST.json").read_bytes()
        (corpus / "MANIFEST.json").write_bytes(data.replace(b"\n", b"\r\n"))
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_bad_utf8(self):
        corpus = self._copy_corpus()
        data = (corpus / "MANIFEST.json").read_bytes()
        (corpus / "MANIFEST.json").write_bytes(data + b"\xff")
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_duplicate_keys(self):
        corpus = self._copy_corpus()
        data = (corpus / "MANIFEST.json").read_bytes()
        old = b'  "task_id": "F01-2A",\n'
        self.assertIn(old, data)
        (corpus / "MANIFEST.json").write_bytes(data.replace(old, old + old, 1))
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_unknown_top_level_field(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m.__setitem__("unexpected", True))
        self._assert_rejected(corpus, "UNKNOWN_FIELD")

    def test_manifest_sample_tree_traversal(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m.__setitem__("sample_tree", "../FICT-CORPUS-01"))
        self._assert_rejected(corpus, "UNSAFE_PATH")

    def test_manifest_sample_tree_absolute(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m.__setitem__("sample_tree", "/ABS/FICT-CORPUS-01"))
        self._assert_rejected(corpus, "UNSAFE_PATH")

    def test_manifest_file_path_traversal(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["files"][0].__setitem__("path", "../escape.md"))
        self._assert_rejected(corpus, "UNSAFE_PATH")

    def test_manifest_file_path_absolute(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["files"][0].__setitem__("path", "/ABS/path.md"))
        self._assert_rejected(corpus, "UNSAFE_PATH")

    def test_manifest_extra_file_entry(self):
        corpus = self._copy_corpus()

        def mutate(m):
            extra = dict(m["files"][0])
            extra["path"] = "extra.md"
            m["files"].append(extra)

        self._mutate_manifest(corpus, mutate)
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_missing_file_entry(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["files"].pop())
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_missing_required_field(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m.pop("optional_avatar"))
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_declared_sha256_tampered(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["files"][1].__setitem__("sha256", "0" * 64))
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_declared_length_tampered(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["files"][0].__setitem__("byte_length", m["files"][0]["byte_length"] + 1))
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_and_file_coordinated_tamper_rejected(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people/attachments/fict-note.txt"
        data = target.read_bytes() + "补充：未登记修订。\n".encode("utf-8")
        target.write_bytes(data)
        manifest = self._read_manifest(corpus)
        entry = next(item for item in manifest["files"] if item["path"] == "people/attachments/fict-note.txt")
        entry["byte_length"], entry["sha256"] = len(data), sha256_hex(data)
        self._write_manifest(corpus, manifest)
        self._assert_rejected(corpus, "MANIFEST_INVALID")

    def test_manifest_passphrase_descriptor_tampered(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["passphrase_refs"]["descriptors"][0].__setitem__("input", "松风竹影清泉明月石桥小"))
        self._assert_rejected(corpus, "PASSPHRASE_REF_MISMATCH")

    def test_manifest_passphrase_case_mapping_tampered(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["passphrase_refs"]["cases"][4].__setitem__("descriptor_ids", ["F01-PV-05"]))
        self._assert_rejected(corpus, "PASSPHRASE_REF_MISMATCH")

    def test_manifest_validator_hash_tampered(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["provenance"]["tooling"]["validator"].__setitem__("sha256", "f" * 64))
        self._assert_rejected(corpus, "MANIFEST_HASH_MISMATCH")

    def test_manifest_generator_hash_tampered(self):
        corpus = self._copy_corpus(with_generator=True)
        self._mutate_manifest(corpus, lambda m: m["provenance"]["tooling"]["generator"].__setitem__("sha256", "f" * 64))
        self._assert_rejected(corpus, "MANIFEST_HASH_MISMATCH")

    def test_manifest_avatar_path_traversal(self):
        corpus = self._copy_corpus()
        self._mutate_manifest(corpus, lambda m: m["optional_avatar"].__setitem__("path", "../fict-lin.jpg"))
        self._assert_rejected(corpus, "UNSAFE_PATH")

    def test_manifest_no_self_approval(self):
        cases = (
            ("freeze_status", lambda m: m.__setitem__("freeze_status", "FROZEN")),
            ("review_status", lambda m: m["independent_review"].__setitem__("status", "APPROVED")),
            ("reviewer", lambda m: m["independent_review"].__setitem__("reviewer", "self")),
        )
        for name, mutate in cases:
            corpus = self._copy_corpus()
            self._mutate_manifest(corpus, mutate)
            with self.subTest(case=name):
                self._assert_rejected(corpus, "MANIFEST_INVALID")


# ==================================================================== tree


class TreeRejectionTests(CorpusTestBase):
    def test_extra_file(self):
        corpus = self._copy_corpus()
        (corpus / SAMPLE_NAME / "notes.md").write_text("extra\n", encoding="utf-8")
        self._assert_rejected(corpus, "UNEXPECTED_ENTRY")

    def test_extra_directory(self):
        corpus = self._copy_corpus()
        (corpus / SAMPLE_NAME / "people" / "extra").mkdir()
        self._assert_rejected(corpus, "UNEXPECTED_ENTRY")

    def test_hidden_file(self):
        corpus = self._copy_corpus()
        (corpus / SAMPLE_NAME / ".hidden").write_text("hidden\n", encoding="utf-8")
        self._assert_rejected(corpus, "HIDDEN_ENTRY")

    def test_hidden_directory(self):
        corpus = self._copy_corpus()
        (corpus / SAMPLE_NAME / "people" / ".hidden").mkdir()
        self._assert_rejected(corpus, "HIDDEN_ENTRY")

    def test_missing_required_file(self):
        corpus = self._copy_corpus()
        (corpus / SAMPLE_NAME / "people" / "fict-zhou.md").unlink()
        self._assert_rejected(corpus, "MISSING_ENTRY")

    def test_missing_required_directory(self):
        corpus = self._copy_corpus()
        shutil.rmtree(corpus / SAMPLE_NAME / "people" / "attachments")
        self._assert_rejected(corpus, "MISSING_ENTRY")

    def test_optional_avatar_file(self):
        corpus = self._copy_corpus()
        avatar_dir = corpus / SAMPLE_NAME / "people" / "avatars"
        avatar_dir.mkdir()
        (avatar_dir / "fict-lin.jpg").write_bytes(b"\xff\xd8\xff\xe0" + b"\x00" * 16)
        self._assert_rejected(corpus, "OPTIONAL_AVATAR_PRESENT")

    def test_optional_avatar_empty_directory(self):
        corpus = self._copy_corpus()
        (corpus / SAMPLE_NAME / "people" / "avatars").mkdir()
        self._assert_rejected(corpus, "OPTIONAL_AVATAR_PRESENT")

    def test_script_or_manifest_inside_sample_tree(self):
        for name in ("validate_corpus.py", "MANIFEST.json", "generate_corpus.py"):
            corpus = self._copy_corpus()
            (corpus / SAMPLE_NAME / name).write_text("# extra\n", encoding="utf-8")
            with self.subTest(name=name):
                self._assert_rejected(corpus, "UNEXPECTED_ENTRY")

    def test_symlink_required_file(self):
        corpus = self._copy_corpus()
        outside = corpus.parent / "outside-zhou.md"
        shutil.copy2(corpus / SAMPLE_NAME / "people" / "fict-zhou.md", outside)
        target = corpus / SAMPLE_NAME / "people" / "fict-zhou.md"
        target.unlink()
        os.symlink(outside, target)
        self._assert_rejected(corpus, "SYMLINK")

    def test_symlink_extra_entry(self):
        corpus = self._copy_corpus()
        os.symlink("fict-zhou.md", corpus / SAMPLE_NAME / "people" / "fict-zhou-link.md")
        self._assert_rejected(corpus, "SYMLINK")

    def test_sample_tree_root_symlink(self):
        corpus = self._copy_corpus()
        real_tree = corpus.parent / "real-tree"
        shutil.move(str(corpus / SAMPLE_NAME), real_tree)
        os.symlink(real_tree, corpus / SAMPLE_NAME)
        self._assert_rejected(corpus, "SYMLINK")

    def test_hardlink_required_file(self):
        corpus = self._copy_corpus()
        outside = corpus.parent / "outside-zhou-hardlink.md"
        target = corpus / SAMPLE_NAME / "people" / "fict-zhou.md"
        shutil.copy2(target, outside)
        target.unlink()
        os.link(outside, target)
        self._assert_rejected(corpus, "HARDLINK")

    def test_fifo_entry(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("os.mkfifo is not available")
        corpus = self._copy_corpus()
        os.mkfifo(corpus / SAMPLE_NAME / "people" / "fifo")
        self._assert_rejected(corpus, "UNSUPPORTED_FILE_TYPE")

    def test_wrong_type_file_replaced_by_directory(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "_template.md"
        target.unlink()
        target.mkdir()
        self._assert_rejected(corpus, "WRONG_TYPE")

    def test_wrong_type_directory_replaced_by_file(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "attachments"
        shutil.rmtree(target)
        target.write_text("not a directory\n", encoding="utf-8")
        self._assert_rejected(corpus, "WRONG_TYPE")

    def test_unreadable_required_file(self):
        if os.geteuid() == 0:
            self.skipTest("permission checks are not meaningful as root")
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-zhou.md"
        original_mode = stat.S_IMODE(os.lstat(target).st_mode)
        os.chmod(target, 0o000)
        try:
            self._assert_rejected(corpus, "UNREADABLE")
        finally:
            os.chmod(target, original_mode)


# ================================================================= content


class ContentRejectionTests(CorpusTestBase):
    def test_bom_prepended(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-lin.md"
        target.write_bytes(b"\xef\xbb\xbf" + target.read_bytes())
        self._assert_rejected(corpus, "BOM")

    def test_crlf_converted(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-lin.md"
        target.write_bytes(target.read_bytes().replace(b"\n", b"\r\n"))
        self._assert_rejected(corpus, "CR_OR_CRLF")

    def test_lone_cr(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-zhou.md"
        target.write_bytes(target.read_bytes().replace(b"\n", b"\r", 1))
        self._assert_rejected(corpus, "CR_OR_CRLF")

    def test_nul_byte(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "attachments" / "fict-note.txt"
        data = target.read_bytes()
        target.write_bytes(data.replace(b"- \xe5\x85\xb3", b"- \x00\xe5\x85\xb3", 1))
        self._assert_rejected(corpus, "NUL_BYTE")

    def test_invalid_utf8(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-lin.md"
        data = target.read_bytes()
        self.assertIn(b"Cheng", data)
        target.write_bytes(data.replace(b"Cheng", b"Ch\xffng", 1))
        self._assert_rejected(corpus, "INVALID_UTF8")

    def test_missing_final_newline(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-zhou.md"
        data = target.read_bytes()
        self.assertTrue(data.endswith(b"\n"))
        target.write_bytes(data[:-1])
        self._assert_rejected(corpus, "FINAL_NEWLINE")

    def test_extra_final_newline(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-zhou.md"
        target.write_bytes(target.read_bytes() + b"\n")
        self._assert_rejected(corpus, "FINAL_NEWLINE")

    def test_same_length_one_byte_change_each_file(self):
        replacements = {
            "_template.md": ("## 引荐", "## 引介"),
            "people/fict-lin.md": ("Fictional Lin Cheng", "Fictional Lin Chenh"),
            "people/fict-zhou.md": ("Fictional Zhou Lan", "Fictional Zhou Lao"),
            "people/attachments/fict-note.txt": ("2027-02-18", "2027-02-19"),
        }
        for rel, (old, new) in replacements.items():
            corpus = self._copy_corpus()
            target = corpus / SAMPLE_NAME / rel
            before = target.read_bytes()
            old_b, new_b = old.encode("utf-8"), new.encode("utf-8")
            self.assertEqual(len(old_b), len(new_b), rel)
            self.assertIn(old_b, before, rel)
            after = before.replace(old_b, new_b, 1)
            self.assertEqual(len(before), len(after), rel)
            target.write_bytes(after)
            with self.subTest(path=rel):
                report = self._assert_rejected(corpus, "SHA256_MISMATCH")
                self.assertNotIn("LENGTH_MISMATCH", {e["code"] for e in report["errors"]}, rel)

    def test_missing_marker_each_file(self):
        for rel, marker in MARKERS.items():
            corpus = self._copy_corpus()
            target = corpus / SAMPLE_NAME / rel
            data = target.read_bytes()
            marker_b = marker.encode("utf-8")
            self.assertIn(marker_b, data)
            target.write_bytes(data.replace(marker_b, b"FICT-F01-REMOVED", 1))
            with self.subTest(path=rel):
                self._assert_rejected(corpus, "MARKER_MISSING")

    def test_duplicated_marker(self):
        corpus = self._copy_corpus()
        self._sub_file(corpus, "_template.md", "## 引荐\n", "## 引荐\n- FICT-F01-TEMPLATE-01 重复标记\n")
        self._assert_rejected(corpus, "MARKER_DUPLICATED")

    def test_foreign_marker(self):
        corpus = self._copy_corpus()
        self._sub_file(corpus, "_template.md", "## 引荐\n", "## 引荐\n- FICT-F01-PERSON-01 外来标记\n")
        self._assert_rejected(corpus, "FOREIGN_MARKER")

    def test_required_token_missing(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "fict-lin.md"
        data = target.read_bytes()
        symbol = "🧭".encode("utf-8")
        self.assertIn(symbol, data)
        target.write_bytes(data.replace(symbol, b"[missing]", 1))
        self._assert_rejected(corpus, "REQUIRED_TOKEN_MISSING")

    def test_non_invalid_email_domain(self):
        corpus = self._copy_corpus()
        self._sub_file(corpus, "people/fict-lin.md", "fict.lin@example.invalid", "fict.lin@example.com")
        self._assert_rejected(corpus, "NON_FICTIONAL_CONTACT")

    def test_non_empty_phone_field(self):
        corpus = self._copy_corpus()
        self._sub_file(corpus, "people/fict-zhou.md", "phone: []", "phone: [13800138000]")
        self._assert_rejected(corpus, "NON_FICTIONAL_CONTACT")

    def test_digit_run_contact_like(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "people" / "attachments" / "fict-note.txt"
        target.write_bytes(target.read_bytes() + "联系电话：13800138000\n".encode("utf-8"))
        self._assert_rejected(corpus, "NON_FICTIONAL_CONTACT")

    def test_truncated_file(self):
        corpus = self._copy_corpus()
        self._sub_file(corpus, "people/fict-zhou.md", "- 整理 2027 年春季虚构档案目录。\n", "")
        self._assert_rejected(corpus, "LENGTH_MISMATCH", "SHA256_MISMATCH")

    def test_oversized_file(self):
        corpus = self._copy_corpus()
        target = corpus / SAMPLE_NAME / "_template.md"
        target.write_bytes(b"x" * (5 * 1024 * 1024 + 1))
        self._assert_rejected(corpus, "LIMIT_EXCEEDED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
