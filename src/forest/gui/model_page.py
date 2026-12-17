"""The 本地模型 page (设置 › 本地模型… in the menu bar): pick and download a model, start and stop llama-server,
and see that it runs in the sandbox.

All the work happens in ``ModelController``; this page only shows its state
and forwards clicks.  Nothing from the notes is ever sent from here: the
only question this page can ask the model is a fixed test sentence.
"""

from __future__ import annotations

from html import escape

from PySide6.QtCore import QMimeData, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QLabel, QLineEdit, QProgressBar,
    QPushButton, QRadioButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

from .. import bundle, flatpak
from ..i18n import tr
from ..llm.presets import BACKENDS
from .dialogs import human_size
from .editor import _Card, _centered, _label, _Segmented
from .llm_control import TEST_PROMPT, ModelController, Status
from .widgets import Switch

PHASE_TONE = {"idle": "neutral", "checking": "soon", "verifying": "soon", "loading": "soon",
              "ready": "ready", "stopping": "soon", "exited": "overdue", "failed": "overdue"}
BACKEND_LABELS = {"ROCm0": "ROCm", "Vulkan0": "Vulkan", "none": "CPU"}
KLIPPER_HINT = "x-kde-passwordManagerHint"
# 上下文 steps (token).  0 = the model's own default.  An 8 GB card fits the
# 12B model with 8192, the E4B model with 32768.
CTX_STEPS = (0, 2048, 4096, 8192, 16384, 32768, 65536, 131072)


class _CtxSpin(QSpinBox):
    """上下文: only the arrows (buttons, keys, wheel) change it, in CTX_STEPS;
    the text can't be typed into or selected."""

    def __init__(self):
        super().__init__()
        self.setRange(CTX_STEPS[0], CTX_STEPS[-1])
        self.setSpecialValueText(tr("按模型默认"))
        self.setSuffix(" token")
        le = self.lineEdit()
        le.setReadOnly(True)
        le.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        le.setCursor(Qt.CursorShape.ArrowCursor)
        le.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        le.selectionChanged.connect(lambda: le.deselect())
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def stepBy(self, steps: int) -> None:
        v = self.value()
        if steps > 0:
            higher = [s for s in CTX_STEPS if s > v]
            target = higher[min(steps, len(higher)) - 1] if higher else v
        else:
            lower = [s for s in CTX_STEPS if s < v]
            target = lower[max(len(lower) + steps, 0)] if lower else v
        self.setValue(target)

    def stepEnabled(self):
        flags = QSpinBox.StepEnabledFlag.StepNone
        if self.value() < CTX_STEPS[-1]:
            flags |= QSpinBox.StepEnabledFlag.StepUpEnabled
        if self.value() > CTX_STEPS[0]:
            flags |= QSpinBox.StepEnabledFlag.StepDownEnabled
        return flags


def _button(text: str, primary: bool = False, flat: bool = False) -> QPushButton:
    b = QPushButton(text)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if primary:
        b.setProperty("primary", True)
    if flat:
        b.setProperty("flat", True)
    return b


class _ModelRow(QFrame):
    def __init__(self, page: "ModelPage", name: str):
        super().__init__()
        self.setObjectName("ModelRow")
        self.name = name
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 2, 0, 2)
        h.setSpacing(12)
        self.radio = QRadioButton()
        self.radio.setCursor(Qt.CursorShape.PointingHandCursor)
        v = QVBoxLayout()
        v.setSpacing(1)
        self.title = _label("", "ReminderTitle")
        self.detail = _label("", "ReminderDetail")
        self.detail.setWordWrap(True)
        v.addWidget(self.title)
        v.addWidget(self.detail)
        self.bar = QProgressBar()
        self.bar.setObjectName("ThinProgress")
        self.bar.setTextVisible(False)
        self.bar.setFixedWidth(120)
        self.bar.setRange(0, 1000)
        self.action = _button("")
        self.delete = _button(tr("删除"), flat=True)
        self.delete.setProperty("danger", True)
        self.delete.setVisible(False)
        h.addWidget(self.radio, 0, Qt.AlignmentFlag.AlignVCenter)
        h.addLayout(v, 1)
        h.addWidget(self.bar, 0, Qt.AlignmentFlag.AlignVCenter)
        h.addWidget(self.action, 0, Qt.AlignmentFlag.AlignVCenter)
        h.addWidget(self.delete, 0, Qt.AlignmentFlag.AlignVCenter)


class ModelPage(QWidget):
    def __init__(self, ctl: ModelController, parent=None):
        super().__init__(parent)
        self.ctl = ctl
        self.rows: dict[str, _ModelRow] = {}

        self.eyebrow = _label(tr("设置"), "SectionLabel")
        self.title = _label(tr("本地模型"), "Display")
        self.subtitle = _label(tr("llama-server 只在这台电脑上运行：关在沙箱里，不联网，"
                               "只通过一个本机的 socket 和 forest 说话。"), "Subtitle")
        self.subtitle.setWordWrap(True)
        head = QWidget()
        hl = QVBoxLayout(head)
        hl.setContentsMargins(4, 32, 4, 20)
        hl.setSpacing(5)
        hl.addWidget(self.eyebrow)
        hl.addWidget(self.title)
        hl.addWidget(self.subtitle)

        # ---- status
        self.pill = _label("", "Pill")
        self.state = _label("", "StatusTitle")
        self.model_label = _label("", "ReminderDetail")
        self.verify_bar = QProgressBar()
        self.verify_bar.setObjectName("ThinProgress")
        self.verify_bar.setTextVisible(False)
        self.verify_bar.setRange(0, 100)
        self.btn_start = _button(tr("启动"), primary=True)
        self.btn_stop = _button(tr("停止"))
        self.btn_start.clicked.connect(self._start_clicked)
        self.btn_stop.clicked.connect(lambda: self.ctl.stop())
        top = QWidget()
        th = QHBoxLayout(top)
        th.setContentsMargins(0, 6, 0, 6)
        th.setSpacing(12)
        sv = QVBoxLayout()
        sv.setSpacing(2)
        line = QHBoxLayout()
        line.setSpacing(8)
        line.addWidget(self.state)
        line.addWidget(self.pill)
        line.addStretch(1)
        sv.addLayout(line)
        sv.addWidget(self.model_label)
        th.addLayout(sv, 1)
        th.addWidget(self.btn_stop, 0, Qt.AlignmentFlag.AlignVCenter)
        th.addWidget(self.btn_start, 0, Qt.AlignmentFlag.AlignVCenter)
        self.hint = _label("", "Hint")
        self.hint.setWordWrap(True)
        self.status_card = _Card()
        self.status_card.add_row(None, top)
        self.status_card.lay.addWidget(self.verify_bar)
        self.verify_bar.setContentsMargins(18, 0, 18, 0)
        self.hint_row = QWidget()
        hr = QHBoxLayout(self.hint_row)
        hr.setContentsMargins(18, 0, 18, 8)
        hr.addWidget(self.hint, 1)
        self.btn_log = _button(tr("复制日志"), flat=True)
        self.btn_log.setToolTip(tr("复制 llama-server 最后的输出，方便交给别人看。"
                                   "只在内存里，不写文件；已请求 Klipper 不记录。"))
        self.btn_log.clicked.connect(self.copy_log)
        hr.addWidget(self.btn_log, 0, Qt.AlignmentFlag.AlignTop)
        self.status_card.lay.addWidget(self.hint_row)

        # ---- test sentence
        self.btn_test = _button(tr("试一句"), flat=True)
        self.btn_test.clicked.connect(self._test_clicked)
        self.test_q = _label(tr("问：{prompt}", prompt=tr(TEST_PROMPT)), "ReminderDetail")
        self.test_a = _label("", "ReminderTitle")
        self.test_a.setWordWrap(True)
        tw = QWidget()
        tv = QVBoxLayout(tw)
        tv.setContentsMargins(0, 6, 0, 6)
        tv.setSpacing(3)
        tl = QHBoxLayout()
        tl.addWidget(self.test_q, 1)
        tl.addWidget(self.btn_test)
        tv.addLayout(tl)
        tv.addWidget(self.test_a)
        self.test_card = _Card()
        self.test_card.add_row(None, tw)

        # ---- models
        self.models_card = _Card()
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.folder = _label("", "Hint")
        self.folder.setWordWrap(True)
        self.folder.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        # ---- options
        self.backend = _Segmented([BACKEND_LABELS[b] for b in BACKENDS])
        self.backend.setMinimumWidth(200)
        self.backend.group.idClicked.connect(self._backend_clicked)
        self.ctx = _CtxSpin()
        self.ctx.setMinimumWidth(160)
        self.ctx.valueChanged.connect(self._ctx_changed)
        self.kv = Switch()
        self.kv.setAccessibleName(tr("省显存"))
        self.kv.toggled.connect(lambda on: self.ctl.set_option(kv_q8=on))
        kv_row = QWidget()
        kh = QHBoxLayout(kv_row)
        kh.setContentsMargins(0, 4, 0, 4)
        kh.setSpacing(10)
        kh.addWidget(self.kv)
        kv_hint = _label(tr("KV 缓存用 q8_0，省显存，回答质量略有下降"), "ReminderDetail")
        kv_hint.setWordWrap(True)
        kh.addWidget(kv_hint, 1)
        self.server_path = QLineEdit()
        self.server_path.setPlaceholderText("/usr/bin/llama-server")
        self.server_path.editingFinished.connect(self._path_changed)
        # All-in-one bundle: its own llama-server (Vulkan), or one given by path
        # (for example the system's ROCm build from the llamacpp package).
        self.server_kind = _Segmented([tr("内置"), tr("指定路径")])
        self.server_kind.setMinimumWidth(200)
        self.server_kind.group.idClicked.connect(self._server_kind_clicked)
        self.server_note = _label("", "ReminderDetail")
        self.server_note.setWordWrap(True)
        server_box = QWidget()
        sb = QVBoxLayout(server_box)
        sb.setContentsMargins(0, 4, 0, 4)
        sb.setSpacing(8)
        sb.addWidget(self.server_path)
        sb.addWidget(self.server_note)
        bundled = self.ctl.is_bundle()
        self.server_kind.setVisible(bundled)
        self.server_note.setVisible(bundled)
        self.options_card = _Card()
        self.options_card.add_row(tr("后端"), _left(self.backend))
        self.options_card.add_row(tr("上下文"), _left(self.ctx))
        self.options_card.add_row(tr("省显存"), kv_row)
        if flatpak.inside():  # one llama-server, no choice: only the note
            self.options_card.add_row(tr("程序"), server_box)
            self.options_hint = _label(tr("改动在下次启动时生效。模型只在隔离环境里运行，"
                                       "隔离环境建不起来就不启动。"), "Hint")
        elif bundled:        # 程序: 内置 | 指定路径, then the path and a note under it
            self.options_card.add_row(tr("程序"), _left(self.server_kind))
            self.options_card.add_row("", server_box)
            self.options_hint = _label(tr("改动在下次启动时生效。模型只在沙箱里运行，沙箱建不起来就不启动。"), "Hint")
        else:
            self.options_card.add_row(tr("程序"), server_box)
            self.options_hint = _label(tr("改动在下次启动时生效。模型只在沙箱里运行，沙箱建不起来就不启动。"), "Hint")

        self.options_hint.setWordWrap(True)
        col = QWidget()
        cl = QVBoxLayout(col)
        cl.setContentsMargins(0, 0, 0, 28)
        cl.setSpacing(12)
        cl.addWidget(self.status_card)
        cl.addWidget(self.test_card)
        cl.addSpacing(6)
        cl.addWidget(_section(tr("模型")))
        cl.addWidget(self.models_card)
        cl.addWidget(_indent(self.folder))
        cl.addSpacing(6)
        cl.addWidget(_section(tr("运行方式")))
        cl.addWidget(self.options_card)
        cl.addWidget(_indent(self.options_hint))
        holder = QWidget()
        hv = QVBoxLayout(holder)
        hv.setContentsMargins(0, 0, 0, 0)
        hv.setSpacing(0)
        hv.addWidget(_centered(head))
        hv.addWidget(_centered(col))
        hv.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setWidget(holder)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)

        ctl.status_changed.connect(self.show_status)
        ctl.models_changed.connect(self.refresh_models)
        ctl.download_progress.connect(self._on_download_progress)
        ctl.download_finished.connect(self._on_download_finished)
        ctl.trust_finished.connect(self._on_trust_finished)
        ctl.test_piece.connect(lambda p: self.test_a.setText(self.test_a.text() + p))
        ctl.test_finished.connect(self._on_test_finished)
        self.load_options()
        self.refresh_models()
        self.show_status(ctl.status)

    # ---------------------------------------------------------------- state
    def show_status(self, st: Status) -> None:
        self.state.setText(st.text)
        names = {"idle": tr("未启动"), "checking": tr("检查中"), "verifying": tr("核对 {percent}%", percent=max(st.progress, 0)),
                 "loading": tr("加载中"), "ready": tr("就绪"), "stopping": tr("停止中"), "exited": tr("已退出"),
                 "failed": tr("没启动")}
        self.pill.setText(names.get(st.phase, ""))
        self.pill.setVisible(bool(self.pill.text()) and self.pill.text() != st.text)
        self.pill.setProperty("tone", PHASE_TONE.get(st.phase, "neutral"))
        self.pill.style().unpolish(self.pill)
        self.pill.style().polish(self.pill)
        m = self.ctl.current_model()
        detail = m.label
        if self.ctl.running() or st.phase == "stopping":
            detail += tr(" · {backend} · 沙箱里", backend=BACKEND_LABELS.get(self.ctl.server.backend, self.ctl.server.backend))
        self.model_label.setText(detail)
        self.verify_bar.setVisible(st.phase == "verifying")
        self.verify_bar.setValue(max(st.progress, 0))
        self.hint.setText(st.hint)
        self.hint_row.setVisible(bool(st.hint))
        self.btn_log.setVisible((st.phase in ("exited", "failed") or bool(self.ctl.cpu_reason))
                                and self.ctl.has_log())
        self.btn_log.setText(tr("复制日志"))
        busy = self.ctl.busy()
        running = self.ctl.running()
        self.btn_start.setText(tr("重新启动") if st.phase == "exited" else tr("启动"))
        self.btn_start.setEnabled(not busy and not running)
        self.btn_stop.setEnabled(running or st.phase in ("checking", "verifying"))
        self.btn_stop.setText(tr("取消") if st.phase == "verifying" else tr("停止"))
        self.btn_test.setEnabled(st.phase == "ready")
        for row in self.rows.values():
            row.radio.setEnabled(not busy and not running)

    def load_options(self) -> None:
        s = self.ctl.settings
        choice = self.ctl.server_choice()
        backend = self.ctl.effective_backend()
        self.backend.buttons[BACKENDS.index(backend) if backend in BACKENDS else 0].setChecked(True)
        for b, button in zip(BACKENDS, self.backend.buttons):
            button.setEnabled(not choice.builtin or b in bundle.BUILTIN_BACKENDS)
        self.ctx.blockSignals(True)
        self.ctx.setValue(s.ctx)
        self.ctx.blockSignals(False)
        self.kv.blockSignals(True)
        self.kv.setChecked(s.kv_q8)
        self.kv.blockSignals(False)
        self.server_path.setText("" if s.server_path == bundle.BUILTIN else s.server_path)
        if flatpak.inside():
            self.server_kind.setVisible(False)
            self.server_path.setVisible(False)
            self.server_note.setText(tr("用 Flatpak 自带的 llama-server，只有 Vulkan。"
                                     "它在 Flatpak 另开的隔离环境里运行：不能联网，看不到你的文件，只能读模型文件。"))
        elif self.ctl.is_bundle():
            by_path = s.server_path != bundle.BUILTIN
            self.server_kind.buttons[1 if by_path else 0].setChecked(True)
            self.server_path.setVisible(by_path)
            if choice.builtin and s.server_path != bundle.BUILTIN:
                note = (tr("{server_path} 不存在，先用内置的。内置的 llama-server 只有 Vulkan；要用 ROCm，装上系统的 llamacpp 后选「指定路径」。", server_path=s.server_path))
            elif choice.builtin:
                note = (tr("用 forest 自带的 llama-server，只有 Vulkan。要用 ROCm，装上系统的 llamacpp "
                        "（sudo zypper install llamacpp）后选「指定路径」，填 /usr/bin/llama-server。"))
            else:
                note = tr("用这个路径上的 llama-server，后端 ROCm 和 Vulkan 都能选（看它支持哪个）。")
            self.server_note.setText(note)

    def refresh_models(self) -> None:
        # rebuild the card's rows
        _clear_layout(self.models_card.lay)
        self.models_card._rows = 0
        for b in self.group.buttons():
            self.group.removeButton(b)
        self.rows.clear()
        current = self.ctl.current_model().name
        for m in self.ctl.store.list():
            self._add_model_row(m, current)
            voice = self.ctl.store.voice(m)
            # The voice part sits under its model, once there is a model to
            # load it with (or it is already there).
            if voice is not None and (m.present or voice.present or self.ctl.downloading(voice.name)):
                self._add_voice_row(voice)
        self.folder.setText(tr("模型文件夹：{dir}　自己的 .gguf 文件放进去就会出现在这里。", dir=self.ctl.store.dir))
        self.show_status(self.ctl.status)

    def _add_voice_row(self, v) -> None:
        """One indented row for a model's voice part: no radio button (it is
        not a model to choose), only 下载, 取消 or 删除."""
        row = _ModelRow(self, v.name)
        policy = row.radio.sizePolicy()
        policy.setRetainSizeWhenHidden(True)
        row.radio.setSizePolicy(policy)
        row.radio.hide()
        row.title.setText(tr("语音组件"))
        parts = [tr("速记页的「听写」要用"), human_size(v.voice.size)]
        downloading = self.ctl.downloading(v.name)
        if downloading:
            parts.append(tr("正在下载"))
        elif not v.present:
            parts.append(tr("未下载"))
        else:
            parts.append(tr("已下载"))
        row.detail.setText(" · ".join(parts))
        row.bar.setVisible(downloading)
        if downloading:
            row.action.setText(tr("取消"))
            row.action.clicked.connect(lambda _=False, n=v.name: self.ctl.cancel_download(n))
        elif not v.present:
            row.action.setText(tr("下载"))
            row.action.setAccessibleName(tr("下载 {label} 的语音组件", label=v.voice.label))
            row.action.clicked.connect(lambda _=False, n=v.name: self.ctl.download(n))
        else:
            row.action.setVisible(False)
            row.delete.setVisible(True)
            row.delete.setAccessibleName(tr("删除 {label} 的语音组件", label=v.voice.label))
            row.delete.setToolTip("<qt>" + escape(tr("从模型文件夹删掉 {name}，腾出 {size}", name=v.name, size=human_size(v.size or 0))) + "</qt>")
            row.delete.clicked.connect(lambda _=False, n=v.name: self.ctl.delete_model(n))
        self.rows[v.name] = row
        self.models_card.add_row(None, row, inset=18 + 28)

    def _add_model_row(self, m, current: str) -> None:
        row = _ModelRow(self, m.name)
        row.title.setText(m.label)
        parts = []
        if m.preset:
            parts.append(tr(m.preset.note))
            parts.append(human_size(m.preset.size))
        elif m.size is not None:
            parts.append(human_size(m.size))
        if self.ctl.downloading(m.name):
            parts.append(tr("正在下载"))
        elif not m.present:
            parts.append(tr("未下载"))
        elif m.expected is None:
            parts.append(tr("还没记录哈希"))
        else:
            parts.append(tr("已下载"))
        row.detail.setText(" · ".join(parts))
        row.radio.setChecked(m.name == current)
        row.radio.toggled.connect(lambda on, n=m.name: on and self.ctl.choose(n))
        self.group.addButton(row.radio)
        row.bar.setVisible(self.ctl.downloading(m.name))
        if self.ctl.downloading(m.name):
            row.action.setText(tr("取消"))
            row.action.clicked.connect(lambda _=False, n=m.name: self.ctl.cancel_download(n))
        elif m.preset and not m.present:
            row.action.setText(tr("下载"))
            row.action.clicked.connect(lambda _=False, n=m.name: self.ctl.download(n))
        elif not m.preset and m.expected is None:
            row.action.setText(tr("信任…"))
            row.action.clicked.connect(lambda _=False, n=m.name: self.ctl.trust(n))
        else:
            row.action.setVisible(False)
        if m.present and not self.ctl.downloading(m.name):
            row.delete.setVisible(True)
            row.delete.setToolTip("<qt>" + escape(tr("从模型文件夹删掉 {name}，腾出 {size}", name=m.name, size=human_size(m.size or 0))) + "</qt>")
            row.delete.clicked.connect(lambda _=False, n=m.name: self.ctl.delete_model(n))
        self.rows[m.name] = row
        self.models_card.add_row(None, row, inset=18 + 28)

    # --------------------------------------------------------------- events
    def _start_clicked(self) -> None:
        if self.ctl.status.phase == "exited":
            self.ctl.restart()
        else:
            self.ctl.start()

    def _test_clicked(self) -> None:
        self.test_a.setText("")
        self.btn_test.setEnabled(False)
        self.ctl.test_line()

    def _on_test_finished(self, err: str) -> None:
        if err:
            self.test_a.setText(err)
        self.btn_test.setEnabled(self.ctl.status.phase == "ready")

    def copy_log(self) -> None:
        data = QMimeData()
        data.setText(self.ctl.log_text())
        data.setData(KLIPPER_HINT, b"secret")
        QGuiApplication.clipboard().setMimeData(data)
        self.btn_log.setText(tr("已复制"))

    def _ctx_changed(self, v: int) -> None:
        if v and v < 1024:
            v = 1024
        self.ctl.set_option(ctx=v)

    def _path_changed(self) -> None:
        if flatpak.inside():
            return
        p = self.server_path.text().strip()
        if p.startswith("/") and p.endswith("llama-server"):
            if p != self.ctl.settings.server_path:
                self.ctl.set_option(server_path=p)
                self.load_options()
        else:
            cur = self.ctl.settings.server_path
            self.server_path.setText("" if cur == bundle.BUILTIN else cur)

    def _server_kind_clicked(self, i: int) -> None:
        if i == 0:
            self.ctl.set_option(server_path=bundle.BUILTIN)
        else:
            self.ctl.set_option(server_path="/usr/bin/llama-server")
        self.load_options()

    def _backend_clicked(self, i: int) -> None:
        self.ctl.set_option(backend=BACKENDS[i])

    def _on_download_progress(self, name: str, done: int, total: int) -> None:
        row = self.rows.get(name)
        if not row:
            return
        if total <= 0:                       # the server or caller gave no size
            m = self.ctl.store.get(name)
            total = m.preset.size if m and m.preset else (m.voice.size if m and m.voice else 0)
        value = permille(done, total)
        if value is None:
            row.bar.setRange(0, 0)           # size unknown: busy bar
        else:
            row.bar.setRange(0, 1000)
            row.bar.setValue(value)
        p = row.detail.text().split(tr(" · 正在下载"))[0]
        of = f" / {human_size(total)}" if total > 0 else ""
        row.detail.setText(tr("{status} · 正在下载 {done}{of}", status=p, done=human_size(max(done, 0)), of=of))

    def _on_download_finished(self, name: str, err: str) -> None:
        if err and err != tr("已取消"):
            self.ctl.prompter.info(self, tr("下载没有完成"), err)

    def _on_trust_finished(self, name: str, err: str) -> None:
        if err:
            self.ctl.prompter.info(self, tr("没有记录"), err)


def permille(done: int, total: int) -> int | None:
    """Download progress as 0..1000 for the bar, or None when the size is unknown."""
    if total <= 0:
        return None
    return max(0, min(1000, done * 1000 // total))


def _section(text: str) -> QWidget:
    heading = _label(text, "CardTitle")
    heading.setContentsMargins(4, 0, 4, 0)
    return heading


def _indent(w: QWidget) -> QWidget:
    holder = QWidget()
    h = QHBoxLayout(holder)
    h.setContentsMargins(18, 0, 18, 0)
    h.addWidget(w)
    return holder


def _left(w: QWidget) -> QWidget:
    holder = QWidget()
    h = QHBoxLayout(holder)
    h.setContentsMargins(0, 0, 0, 0)
    h.addWidget(w)
    h.addStretch(1)
    return holder


def _clear_layout(lay) -> None:
    while lay.count():
        item = lay.takeAt(0)
        w = item.widget()
        if w is not None:
            w.hide()
            w.setParent(None)
            w.deleteLater()
        elif item.layout() is not None:
            _clear_layout(item.layout())
            item.layout().deleteLater()
