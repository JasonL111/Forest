"""Read-only self-check of a library:  python3 -m forest.vault.check <库目录>

Opens every people/*.md for reading only, then checks in memory that:
  * parsing and rendering again gives back exactly the same bytes;
  * every editable field can be written back and reads back the same value;
  * date fields are YYYY-MM-DD or empty.

It never writes to the library and prints only counts.  With --show-names it
also lists file names and field names (never values or note text).
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

from .frontmatter import DecodeError, FieldLine, _parse_block, render_value, split_lines
from .library import Library
from .person import DATE_FIELDS, BadDate


def _field_roundtrips(line: FieldLine) -> bool:
    rendered = render_value(line.value)
    text = line.prefix + (f" {rendered}" if rendered else "") + line.comment + "\n"
    parsed = _parse_block(split_lines(text))
    return len(parsed) == 1 and parsed[0].key == line.key and parsed[0].value == line.value


def run(root: Path, show_names: bool) -> int:
    lib = Library(root)
    if not lib.is_library():
        print("没有找到 people/ 目录，这不像一个库。")
        return 2
    counts = Counter()
    issues: list[tuple[str, str]] = []
    for path in lib.person_paths():
        counts["files"] += 1
        data = path.read_bytes()
        try:
            person = lib.load(path)
        except DecodeError:
            counts["not_utf8"] += 1
            issues.append((path.name, "不是 UTF-8，应用会把它列为无法打开"))
            continue
        doc = person.doc
        if doc.to_bytes() != data:
            counts["roundtrip_fail"] += 1
            issues.append((path.name, "读后原样写回会改变内容（请把这条结果告诉我，不要发文件）"))
        if not doc.has_frontmatter:
            counts["no_frontmatter"] += 1
            issues.append((path.name, "没有 frontmatter" + ("（未闭合）" if doc.problem else "")))
            continue
        for line in doc.lines:
            if line.kind == "field":
                counts["fields"] += 1
                if line.value is None:
                    counts["verbatim_fields"] += 1
                    issues.append((path.name, f"字段 {line.key} 是多行或特殊写法，界面里只读、原样保留"))
                elif not _field_roundtrips(line):
                    counts["field_rewrite_fail"] += 1
                    issues.append((path.name, f"字段 {line.key} 改写后读回不一致"))
            elif line.kind == "comment":
                counts["comment_lines"] += 1
            elif line.kind == "other":
                counts["other_lines"] += 1
                issues.append((path.name, "frontmatter 里有一行既不是字段也不是注释，原样保留"))
        for key in DATE_FIELDS:
            try:
                person.date(key)
            except BadDate:
                counts["bad_dates"] += 1
                issues.append((path.name, f"字段 {key} 不是 YYYY-MM-DD"))
        keys = [l.key for l in doc.lines if l.kind == "field"]
        dup = [k for k, n in Counter(keys).items() if n > 1]
        for k in dup:
            counts["duplicate_keys"] += 1
            issues.append((path.name, f"字段 {k} 出现了不止一次，界面只用第一个"))

    print(f"人物文件：{counts['files']}")
    print(f"原样往返一致：{counts['files'] - counts['not_utf8'] - counts['roundtrip_fail']}"
          f" / {counts['files']}")
    print(f"字段总数：{counts['fields']}，其中只读保留：{counts['verbatim_fields']}，"
          f"改写读回不一致：{counts['field_rewrite_fail']}")
    print(f"注释行：{counts['comment_lines']}，其他保留行：{counts['other_lines']}")
    print(f"非 UTF-8：{counts['not_utf8']}，没有 frontmatter：{counts['no_frontmatter']}，"
          f"日期格式不对：{counts['bad_dates']}，重复字段：{counts['duplicate_keys']}")
    if show_names:
        for name, what in issues:
            print(f"  {name}: {what}")
    elif issues:
        print(f"有 {len(issues)} 条需要注意的地方；加 --show-names 可以看到是哪些文件"
              "（只显示文件名和字段名，不显示内容）。")
    ok = counts["roundtrip_fail"] == 0 and counts["field_rewrite_fail"] == 0
    print("结论：" + ("通过，读取和写回不会改动你没编辑的内容。" if ok else "有问题，请把上面的数字发给我。"))
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m forest.vault.check",
                                 description="只读检查一个库能否被无损读写。")
    ap.add_argument("library", type=Path)
    ap.add_argument("--show-names", action="store_true",
                    help="列出有问题的文件名和字段名（不显示值和正文）")
    args = ap.parse_args(argv)
    return run(args.library, args.show_names)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())
