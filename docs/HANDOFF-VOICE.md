# 交接：语音速记（听写）

分支 `claude/project-thread-s273l6`，基于 main 的 b7a1e53。还没开 PR，也没合并；PR 由 JL 合并。

## 目标和已定的事

在「速记」页加语音输入：点按钮，对麦克风说，本机模型把话转成文字放进速记输入框，用户检查、修改后，照常点「智能整理」。

JL 定下的：

- **优先级**：安全绝对优先，其次是界面全面遵循 Apple HIG，最后才是功能。
- **不存录音文件**：调用麦克风，避免用户存 mp4 之类的文件造成泄漏。录音只在内存里，不落盘、不写临时文件、不联网，用完清零。
- **用 Gemma 转写**：JL 的原话是「先直接gemma,我试用感觉不好需要换再换」。所以不另装语音识别模型，而是给预设的 Gemma 4 12B 和 E4B 加载它们的音频组件（mmproj）。设计上要方便以后换成专门的语音模型：页面只依赖 `Transcriber` 接口。
- **转写后清理模型内存**：协调人转达的要求是，每次转写后想办法把音频从模型进程的内存里清掉，不要留到下一次请求；做到什么程度要如实说明。做法见下文「安全设计」。
- **按钮位置**：JL 说多一个语音按钮应该就够，也放在速记页，不符合 HIG 就换。现在是一个带麦克风图标的有边框按钮「听写」（英文 Dictate），放在主按钮「智能整理」左边。
- **改动范围**：界面改动只限速记输入区。另一个线程「Apple HIG pass over Forest」在做全局的 HIG 调整，两边要协调合并。

## 已完成（都已推送）

| 提交 | 内容 |
|---|---|
| 16df870 | 沙箱里加载语音组件。<br>• `presets.py` 加 `VoicePart`，12B 和 E4B 的 mmproj 固定了大小和 SHA-256。<br>• `models.py` 能识别语音组件（扩展名 `.mmproj`，不会被当成模型列出）。<br>• `argv.py` 允许 `--mmproj` 加 `--ctx-checkpoints 0`，两者必须一起出现，并且和 `--no-mmproj` 二选一。<br>• `sandbox.py` 把语音组件只读挂到 `/models/voice.gguf`，沙箱里逐个核对 SHA-256，Landlock 用 `--voice` 放行读取。<br>• Flatpak：`flatpak_sandbox.py` 和 `subsandbox_guard.py` 多开放一个只读文件，guard 也核对它的 SHA-256。<br>• `server.py`：语音组件和模型一样先校验，再启动。 |
| 82ff070 | 听写本身。<br>• `src/forest/mic.py`：通过 ctypes 调用 libpulse-simple，16 kHz 单声道 16 位，录进一块预先分配好的 bytearray（最长 120 秒）。<br>• `src/forest/llm/dictation.py`：按 30 秒切段，切在静音处，在内存里拼成 WAV 再送出，最后用一段静音覆盖。<br>• `src/forest/wipe.py`：用 memset 清零缓冲区。<br>• `client.py`：`transcribe()` 走 `/v1/chat/completions` 的 `input_audio`，`audio_input()` 读 `/props` 判断模型能不能听。<br>• `llm_control.py`：下载了语音组件就随模型一起加载；提供 `voice_state()` 和 `reload_with_voice()`，并支持下载和删除语音组件。<br>• `model_page.py`：模型下面多一行「语音组件」，可以下载、取消、删除。<br>• `capture_page.py`：「听写」按钮；录音条（红点、计时、音量条）；录音时显示「取消」和「完成」，Esc 取消；输入框只读；转写结果插到光标处，不超过 2000 字。<br>• `dialogs.py` 下载确认文案、`theme.py` 样式、`i18n/en.py` 英文，以及测试。 |
| b45c84a | 文档。<br>• `docs/USER-GUIDE.md` 听写段落，`docs/SECURITY-MODEL.md` 参数和「听写」一节。<br>• Flatpak 清单加 `--socket=pulseaudio`（只给 forest 本身），`flatpak/README.md` 同步。<br>• 一处测试修正。 |

## 安全设计（实现情况）

- **麦克风只在听写时打开。** 从点「听写」到点「完成」或「取消」，这段时间里页面一直显示红点和计时。下面这些情况都会关掉麦克风并清零录音：
  - 点「取消」或按 Esc；
  - 清空、锁库、切换资料库、关闭窗口（都会调用 `reset()`）；
  - 离开速记页（`hideEvent`）。
- **录音缓冲不扩容、不复制。** 转写后立刻 `wipe()`。为发送生成的 base64 副本和 WAV 副本，发送完也清零。转写结果只是文字，进输入框，不会自动整理。
- **模型侧是尽力而为。** llama-server 会把上一次请求的 KV 和音频编码缓冲留到下一次请求才覆盖。所以转写完，forest 再送一段和最长那段一样长的静音（`max_tokens=1`），覆盖同一位置。`--ctx-checkpoints 0` 让它不在内存里另存上下文副本。
  - 没做到的：模型进程已经释放的内存不会逐字节清零；只有停止模型才会全部释放。文档里已如实写明。
- **考虑过但没采用：** `/slots?action=erase` 需要 `--slot-save-path`（参数白名单禁止），而且只做 seq_rm，所以没用。
- **没有新增网络代码。** 「网络代码只能在 llm/」的测试仍然通过。
- **Flatpak 子沙箱没有声音。** guard 发现任何 socket 就拒绝启动。

## 还剩什么

1. 等 HIG 线程提交后，合并它的改动，解决冲突。冲突很可能在这几个文件：`capture_page.py`、`theme.py`、`model_page.py`、`i18n/en.py`。合并后重跑全部测试。
2. 截图，用虚构资料：
   - 中文和英文、浅色和深色各一组；
   - 状态包括：速记待命（有「听写」按钮）、正在听写、正在转写、本地模型页的语音组件行；
   - 再看一下窄窗口和放大字体。
3. 按 `docs/DEVELOPMENT.md#界面设计与验收` 写 PR 说明：
   - 列出适用的 HIG 章节：Buttons、Privacy、Layout、Accessibility，以及 macOS 对话框按钮顺序（取消在默认按钮左边）；
   - 写实际验证结果和未验证项。
4. 开 PR（`gh api`，有 PR 模板就照着填），订阅 PR 动态，把链接报告给 JL。
5. 可选：PROMPT.md 第 3 条参数白名单还写着 `--no-mmproj`。它是 JL 最初的需求文档，没改，在 PR 里说明即可。

## 环境和测试

```sh
git fetch origin claude/project-thread-s273l6 && git checkout claude/project-thread-s273l6
python3 -m pip install PySide6-Essentials pytest   # 已装可跳过
# 云端容器里界面测试需要这些系统库，缺了 PySide6 会因为 libEGL 跳过界面测试：
apt-get install -y libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
QT_QPA_PLATFORM=offscreen python3 -B -m pytest
```

上次全量结果：1057 passed，5 skipped（skip 的是需要真实 bwrap 或 Landlock 的用例）。

和语音直接相关的测试：

- `tests/test_voice.py`：参数、bwrap 和 Flatpak 挂载、切段、静音覆盖、缓冲清零、假麦克风、经由假 llama-server 的完整转写；
- `tests/test_gui.py` 里名字带 `dictation` 的用例和 `test_model_page_voice_part_row`。

`tests/fake_llama_server.py` 已经能处理 `--mmproj`、`/props` 和 `input_audio`：有声音的音频回「你好世界」，静音不回内容。

## 已知风险和待确认

- **12B 的 mmproj 是否真含音频编码器：** 是根据 llama.cpp 源码和 Google 文档推断的，没有实际下载验证（这个容器下载不了 Hugging Face 的文件）。运行时会读 `/props` 检查 `modalities.audio`，不支持就提示重新下载语音组件。两个固定的哈希值都和 Hugging Face 的两处页面核对过。
- **真实麦克风没测过：** 容器里有 libpulse-simple，但没有声音服务和麦克风，录音只用假输入测过。PipeWire 的 PulseAudio 兼容层理论上可用。
- **转写质量和速度：** 中文效果要等 JL 试用。提示词要求简体中文、数字写成阿拉伯数字。不满意就换专门的语音模型：实现一个新的 `Transcriber`，速记页不用改。
- **`--ctx-checkpoints 0` 的代价：** 加载了语音组件时，智能整理可能要多重算一些提示，会慢一点。没加载语音组件时不受影响。
- **E4B 的语音组件约 990 MB，比 12B 的 175 MB 大得多。** 下载前的确认框会写明大小。
- **加载中途补上语音组件：** 如果模型启动时还没有语音组件、之后才下载，点「完成」时会自动停止模型、带上语音组件重新加载，不再单独询问。这一步是否需要先问用户，留给 JL 决定。

工作笔记在 `/mnt/project-files/.task-notes/cmsg_014SyzRrGHfFyrVYd5zWfqCAMoaNfuwmhQ2xmc23owcXDr/working-notes.md`，只是参考，内容以代码和本文为准。
