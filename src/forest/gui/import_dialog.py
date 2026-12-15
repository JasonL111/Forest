"""The preview shown before contacts from a .vcf or CSV file are written.

One row per contact: what will happen to it (new note, skip, merge into an
existing person), its name, a phone or email to recognise it by, the file
name a new note gets, and why a row looks like a duplicate.  Nothing is
written here; the window does that after 导入.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QHeaderView, QTableWidget, QTableWidgetItem,
)

from .. import contacts_import as ci
from ..i18n import tr, trn
from ..vault.frontmatter import FrontmatterError
from ..vault.library import LibraryError
from ..vault.naming import is_valid_stem
from .dialogs import _label, _Shell
from .labels import field_label
from .widgets import ChevronCombo

COL_ACTION, COL_NAME, COL_DETAIL, COL_STEM, COL_NOTE = range(5)


def _reason(why: str) -> str:
    return {"name": tr("姓名相同"), "phone": tr("手机号相同"), "email": tr("邮箱相同")}.get(why, "")


def summary_lines(result: ci.ParseResult, entries: list[ci.Entry], file_name: str) -> list[str]:
    """What the dialog says above the table, one sentence each."""
    dups = sum(1 for e in entries if e.match or e.earlier >= 0)
    lines = [trn("从「{file}」读到 {n} 人。点「导入」之前不会写入任何文件。", len(entries), file=file_name)]
    if dups:
        lines.append(trn("{n} 人可能已经在库里或在文件里重复，默认跳过；也可以合并，"
                         "合并只补上空着的资料，不改已有的。", dups))
    if result.custom_keys:
        lines.append(tr("认不出的列存为自定义资料：{keys}。",
                        keys=tr("、").join(field_label(k) for k in result.custom_keys[:8])
                        + (tr("等") if len(result.custom_keys) > 8 else "")))
    if result.photo_links:
        lines.append(trn("{n} 张照片是网络链接，没有下载。", result.photo_links))
    if result.without_name:
        lines.append(trn("{n} 条没有姓名、邮箱或电话，已略过。", result.without_name))
    if result.truncated:
        lines.append(tr("文件里超过 {n} 人，只读了前 {n} 人。", n=ci.MAX_CONTACTS))
    return lines


class ImportDialog(_Shell):
    """``entries`` are changed in place: each one's action and file name."""

    def __init__(self, parent, result: ci.ParseResult, entries: list[ci.Entry], file_name: str,
                 names: dict[str, str], exists):
        super().__init__(parent, tr("导入联系人"), "\n".join(summary_lines(result, entries, file_name)),
                         width=820)
        self.resize(980, 580)
        self.entries = entries
        self._exists = exists
        self.combos: list[ChevronCombo] = []

        has_dups = any(e.match for e in entries)
        if has_dups:
            row = QHBoxLayout()
            row.addWidget(_label(tr("库里已有的人："), "DialogText"))
            self.bulk = ChevronCombo(self)
            self.bulk.setObjectName("ImportBulk")
            self.bulk.addItem(tr("全部跳过"), ci.SKIP)
            self.bulk.addItem(tr("全部合并"), ci.MERGE)
            self.bulk.currentIndexChanged.connect(self._bulk_changed)
            row.addWidget(self.bulk)
            row.addStretch(1)
            self.body.addLayout(row)
        else:
            self.bulk = None

        t = self.table = QTableWidget(len(entries), 5, self)
        t.setObjectName("ImportTable")
        t.setHorizontalHeaderLabels([tr("方式"), tr("姓名"), tr("联系方式"), tr("文件名"), tr("说明")])
        t.verticalHeader().setVisible(False)
        t.setShowGrid(False)
        t.setWordWrap(False)
        t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        t.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked
                          | QAbstractItemView.EditTrigger.EditKeyPressed
                          | QAbstractItemView.EditTrigger.SelectedClicked)
        h = t.horizontalHeader()
        h.setSectionResizeMode(COL_ACTION, QHeaderView.ResizeMode.ResizeToContents)
        h.setSectionResizeMode(COL_NAME, QHeaderView.ResizeMode.Interactive)
        h.setSectionResizeMode(COL_DETAIL, QHeaderView.ResizeMode.Interactive)
        h.setSectionResizeMode(COL_STEM, QHeaderView.ResizeMode.Interactive)
        h.setStretchLastSection(True)
        h.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for i, e in enumerate(entries):
            self._fill_row(i, e, names)
        t.setColumnWidth(COL_NAME, 140)
        t.setColumnWidth(COL_DETAIL, 180)
        t.setColumnWidth(COL_STEM, 130)
        t.itemChanged.connect(self._stem_edited)
        self.body.addWidget(t, 1)

        self.error = _label("", "DialogError")
        self.error.setVisible(False)
        self.body.addWidget(self.error)
        self.add_button(tr("取消"), self.reject)
        self.ok_button = self.add_button(tr("导入"), self._try_accept, primary=True)
        self._update_count()

    # ---------------------------------------------------------------- rows
    def _fill_row(self, i: int, e: ci.Entry, names: dict[str, str]) -> None:
        c = e.contact
        combo = ChevronCombo(self.table)
        if e.match:
            combo.addItem(tr("跳过"), ci.SKIP)
            combo.addItem(tr("合并到「{name}」", name=names.get(e.match, e.match)), ci.MERGE)
            combo.addItem(tr("仍然新建"), ci.CREATE)
            note = tr("可能是「{name}」（{why}）", name=names.get(e.match, e.match), why=_reason(e.reason))
        elif e.earlier >= 0:
            combo.addItem(tr("跳过"), ci.SKIP)
            combo.addItem(tr("仍然新建"), ci.CREATE)
            note = tr("和前面的「{name}」重复（{why}）",
                      name=self.entries[e.earlier].contact.name, why=_reason(e.reason))
        else:
            combo.addItem(tr("新建"), ci.CREATE)
            combo.addItem(tr("跳过"), ci.SKIP)
            extras = []
            if c.photo:
                extras.append(tr("有头像"))
            n = len(c.fields)
            if n:
                extras.append(trn("另有 {n} 项资料", n))
            note = tr("、").join(extras)
        combo.setCurrentIndex(max(combo.findData(e.action), 0))
        # The theme's padding and drawn chevron aren't in the size hint.
        fm = combo.fontMetrics()
        combo.setMinimumWidth(max(fm.horizontalAdvance(combo.itemText(k)) for k in range(combo.count())) + 64)
        combo.currentIndexChanged.connect(lambda _i, row=i: self._action_changed(row))
        self.combos.append(combo)
        self.table.setCellWidget(i, COL_ACTION, combo)
        for col, text in ((COL_NAME, c.name),
                          (COL_DETAIL, (c.phones or c.emails or [""])[0]),
                          (COL_STEM, e.stem), (COL_NOTE, note)):
            item = QTableWidgetItem(text)
            item.setToolTip(text)
            flags = Qt.ItemFlag.ItemIsEnabled
            if col == COL_STEM:
                flags |= Qt.ItemFlag.ItemIsEditable
            item.setFlags(flags)
            self.table.setItem(i, col, item)
        self._show_stem(i)

    def _show_stem(self, i: int) -> None:
        """A file name only means something for a new note."""
        item = self.table.item(i, COL_STEM)
        if item is None:
            return
        creating = self.entries[i].action == ci.CREATE
        self.table.blockSignals(True)
        item.setText(self.entries[i].stem if creating else "")
        flags = Qt.ItemFlag.ItemIsEnabled | (Qt.ItemFlag.ItemIsEditable if creating else Qt.ItemFlag.NoItemFlags)
        item.setFlags(flags)
        self.table.blockSignals(False)

    def _action_changed(self, row: int) -> None:
        self.entries[row].action = self.combos[row].currentData()
        self._show_stem(row)
        self._update_count()

    def _bulk_changed(self, _index: int) -> None:
        action = self.bulk.currentData()
        for i, e in enumerate(self.entries):
            if e.match:
                self.combos[i].setCurrentIndex(self.combos[i].findData(action))

    def _stem_edited(self, item: QTableWidgetItem) -> None:
        if item.column() == COL_STEM and self.entries[item.row()].action == ci.CREATE:
            self.entries[item.row()].stem = item.text().strip()

    def _update_count(self) -> None:
        n = sum(1 for e in self.entries if e.action in (ci.CREATE, ci.MERGE))
        self.ok_button.setText(trn("导入 {n} 人", n) if n else tr("导入"))
        self.ok_button.setEnabled(n > 0)

    # ------------------------------------------------------------- accept
    def validate(self) -> str:
        return check_stems(self.entries, self._exists)

    def _try_accept(self) -> None:
        msg = self.validate()
        if msg:
            self.error.setText(msg)
            self.error.setVisible(True)
        else:
            self.accept()


def check_stems(entries: list[ci.Entry], exists) -> str:
    """What is wrong with the file names of the new notes, or ""."""
    seen: set[str] = set()
    for e in entries:
        if e.action != ci.CREATE:
            continue
        if not is_valid_stem(e.stem):
            return tr("「{name}」的文件名只能用小写字母、数字和连字符，比如 xiao-wang", name=e.contact.name)
        if e.stem in seen or exists(e.stem):
            return tr("文件名「{stem}」已经有人用了", stem=e.stem)
        seen.add(e.stem)
    return ""


# ------------------------------------------------------------------ writing

IMPORT_MAX_PIXELS = 16_000_000


def avatar_from_photo(photo: bytes) -> bytes | None:
    """The stored avatar for an embedded contact photo: decoded with the
    decoder its first bytes name (JPEG, PNG or WebP only), the centre square
    redrawn at 256 px and written as a fresh JPEG without metadata."""
    from . import avatars
    image = avatars.decode(photo, IMPORT_MAX_PIXELS, auto_transform=True)
    if image is None:
        return None
    return avatars.encode(avatars.render(image, avatars.default_square(image)))


@dataclass
class Outcome:
    created: list[str] = field(default_factory=list)      # stems
    merged: list[str] = field(default_factory=list)       # stems
    skipped: int = 0
    failed: list[str] = field(default_factory=list)       # contact names
    kept: int = 0             # existing values left as they were
    photos: int = 0


def write(library, entries: list[ci.Entry]) -> Outcome:
    """Create and merge as the entries say.  Each note is written on its
    own (atomically); one that fails is reported and the rest go on."""
    out = Outcome()
    for e in entries:
        c = e.contact
        if e.action == ci.SKIP:
            out.skipped += 1
            continue
        try:
            if e.action == ci.CREATE:
                library.create_person(e.stem, c.name, ci.new_fields(c))
                out.created.append(e.stem)
                stem = e.stem
            elif e.action == ci.MERGE and e.match:
                person = library.load(library.people_dir / f"{e.match}.md")
                if person.read_only_reason:
                    out.failed.append(c.name)
                    continue
                r = ci.merge(person, c)
                library.save(person)
                out.merged.append(e.match)
                out.kept += len(r.kept) + len(r.locked)
                stem = e.match
            else:
                out.skipped += 1
                continue
        except (OSError, ValueError, TypeError, LibraryError, FrontmatterError):
            out.failed.append(c.name)
            continue
        if c.photo:
            try:
                if library.read_avatar(stem) is None and (data := avatar_from_photo(c.photo)):
                    library.set_avatar(stem, data)
                    out.photos += 1
            except (OSError, ValueError):
                pass
    return out
