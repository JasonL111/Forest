# G18 麦克风权限与可随时中断的录音 / Microphone permission and interruptible recording

> Give the GNOME Flatpak the same microphone access the Qt build has, and make `mic.py` recording stop at once on lock even when the audio device stalls.

所属：GNOME 移植工作包，总览见 [docs/gnome-port/README.md](README.md)。基线：`main`。这是 #97（G12 速记与听写）验收前缺的两块，#97 按规则不能自己改。

## 背景 / Why

- **权限**：#98 合入后的预览清单 `flatpak/io.github.jasonl111.Forest.Preview.json` 没有 PulseAudio 访问，预览包里没法听写。Qt 版清单 `flatpak/io.github.jasonl111.Forest.yml` 有 `--socket=pulseaudio`，用途写的是「只在速记听写期间打开麦克风，完成或取消即关闭；模型子沙箱不能访问」。按共用标准，GNOME 版权限与 Qt 版一致、不超过它。
- **锁库停麦延迟**：#97 在隔离的 PulseAudio 虚拟音源上测到，录音时如果音频设备挂起，`PulseSource.read_into` 里的 `pa_simple_read` 会一直阻塞；锁库调用 `Recording.stop()` 只能等线程最多 2 秒（`join(2)`），返回时还留着一条录音流，要等设备恢复供音才关闭。正常供音时锁库约 47 ms 返回，空闲时约 1.5 s。

## 范围 / Scope

- **Flatpak 权限**：在 `flatpak/io.github.jasonl111.Forest.Preview.json` 加上 `--socket=pulseaudio`，并在该清单的权限说明里写明用途，措辞与 Qt 版一致。只加这一项，不加 `--device=all` 等更宽的权限；模型子沙箱仍不能访问音频。
- **可中断的录音**（`src/forest/mic.py`）：
  - 录音读取不能无限阻塞。可选做法：改用带超时或非阻塞的读取（例如 PulseAudio 异步 API、`pa_simple` 读小块并检查停止标志、或在单独线程里读并由 `stop()` 关闭连接来打断），在 PR 里写明选择和理由。
  - `stop()`、`cancel()`、`wipe()` 在设备挂起时也要在短时间内返回（目标 ≤ 200 ms），返回时录音流已关闭，已录内容按现有规则清零。
  - 打断后不再写入缓冲区，不转写、不回填。
- **测试**：用假的音源模拟「读取挂起」，断言 `stop()` 在时限内返回、流已关闭、缓冲已清零；保留并通过现有 `tests/test_voice.py`。

## 验收 / Acceptance

- 预览 Flatpak 能在听写期间打开麦克风，完成或取消后关闭；`flatpak-builder-lint` 和 `tests/gnome_flatpak.py` 通过，权限说明齐全。
- 设备挂起时锁库，`Recording.stop()` 在 200 ms 内返回且没有残留录音流；正常和空闲情况不比现在慢。
- Qt 版速记听写行为不变：`tests/test_voice.py`、`tests/test_gui.py` 中相关测试通过（`mic.py` 是 Qt 和 GNOME 共用的）。
- GNOME 冒烟测试和常规 CI 全绿。PR 里写明实际验证结果；真麦克风和真设备留给 #100 实机验收。

## 依赖与顺序 / Depends on, merge order

- 不依赖其他未合入的包。
- 在 #97 之前或同时合入：合入后 #97 合并最新 main 即可完成验收。
- 在 G17（#106，libadwaita 1.7 升级）之前合入。

## 不要碰 / Out of bounds

- `src/forest/gnome/**`（速记界面归 #97）。
- 音频以外的 Flatpak 权限；Qt 版清单 `flatpak/io.github.jasonl111.Forest.yml`。
- 语音转写和模型沙箱（`llm/` 下的内容）、资料库格式、加密实现。
