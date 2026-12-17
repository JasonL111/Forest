# forest 的 Flatpak 包

应用 ID：`io.github.jasonl111.Forest`。运行时 `org.kde.Platform//6.11`，PySide6 来自
`io.qt.PySide.BaseApp//6.11`，llama-server 在清单里从源码编译，只带 Vulkan 后端。

## 文件

| 文件 | 作用 |
|---|---|
| `io.github.jasonl111.Forest.yml` | 构建清单 |
| `python3-deps.json` | PyYAML、cffi、pycparser、cryptography |
| `io.github.jasonl111.Forest.desktop` | 菜单项 |
| `io.github.jasonl111.Forest.metainfo.xml` | AppStream 信息（软件中心和 Flathub 用） |
| `forest.sh` | `/app/bin/forest`，启动程序 |
| `forest-check-sandbox.sh` | `/app/bin/forest-check-sandbox`，检查模型的隔离环境 |
| `screenshots/` | metainfo 引用的两张截图（测试库里的虚构数据） |

图标用仓库里的 `data/forest.svg`。

## 构建和安装（openSUSE Tumbleweed）

```sh
sudo zypper install flatpak flatpak-builder
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
cd forest   # 仓库根目录
python3 packaging/version.py stamp   # 把 git 标签里的版本写进 src/forest/_version.py
flatpak-builder --user --install --install-deps-from=flathub --force-clean \
    build-dir flatpak/io.github.jasonl111.Forest.yml
flatpak run io.github.jasonl111.Forest
```

第一次构建要下载 KDE 运行时、SDK 和 PySide BaseApp（合计几个 GB），再编译 llama.cpp
（Vulkan 着色器要编十几分钟）。

## 测试步骤和预期结果

1. **模型的隔离环境**

   ```sh
   flatpak run --command=forest-check-sandbox io.github.jasonl111.Forest
   ```

   预期四行都是 ✓，最后一行「结果：通过」：

   ```
   ✓ 正常的隔离环境通过检查，里面的 llama-server 看到的设备：Vulkan0
     forest-landlock: active (ABI …)
   ✓ 拒绝了哈希不匹配的模型
   ✓ 故意给网络的隔离环境被拒绝：隔离环境里还有网络
   ✓ 故意多给设置文件夹的隔离环境被拒绝：隔离环境里能看到多余的文件夹
   结果：通过
   ```

   如果 Landlock 不可用，诊断会显示 `unavailable; primary sandbox retained`，原有隔离不受影响。
   第一行的设备列表里应该有你的显卡（RX 9060 XT 是 `Vulkan0`）。如果是「无」，说明
   Mesa 的 Vulkan 驱动没进到 Flatpak 里，先运行 `flatpak update` 装上 GL 扩展。

2. **打开笔记库**：「库 › 打开库…」弹出的是系统的文件选择窗口（门户）。选中的文件夹
   forest 才能读写，别的文件夹它看不到。授权由 Flatpak 记住，下次直接打开。
   这个窗口由桌面的门户后端提供（KDE 是 xdg-desktop-portal-kde，GNOME 是
   xdg-desktop-portal-gnome）。Flatpak 版没有别的办法拿到文件夹的访问权，所以没装后端时
   forest 会直接说明打不开选择窗口，而不是弹一个只看得到沙箱内部的窗口。AppImage 版不受影响。

3. **本地模型**：「设置 › 本地模型」。后端只有 Vulkan，程序固定是
   `/app/bin/llama-server`。下载或放入模型后点启动，状态应变成「就绪 · Vulkan · 沙箱里」。

4. **隔离环境建不起来时**：比如门户服务没运行，状态是「没有启动：模型的隔离环境建不起来」，
   下面一行写原因。不会问要不要关掉沙箱运行，Flatpak 版没有这个选项。笔记照常能用。

5. **字体**：英文和数字用随包的 JetBrains Mono，中文默认用随包的思源黑体，
   「设置 › 中文字体」可切换到同样随包、大一号的霞鹜文楷，不依赖系统装了什么字体。

## 模型的隔离环境是怎么建的

bubblewrap 不能在 Flatpak 里面再套一层，所以用 Flatpak 自己的子沙箱
`flatpak-spawn --sandbox`（`src/forest/llm/flatpak_sandbox.py`）：

- `--no-network`：没有网络；
- 没有任何文件夹，只给两样：模型文件只读（`--sandbox-expose-path-ro`），
  socket 文件夹可写（`--sandbox-expose-path`，在 `~/.var/app/<应用 ID>/.runtime/run`）；
- 只给显卡（`--sandbox-flag=share-gpu`），没有窗口、声音、D-Bus；
  forest 本身为「听写」申请了声音（`--socket=pulseaudio`），只在听写时打开麦克风，子沙箱拿不到；
- 下载了语音组件时，它和模型文件一样只读开放、启动前核对 SHA-256；
- API 密钥走管道（`--forward-fd`），不落盘；
- 环境变量清空（`--clear-env`）；
- `--watch-bus`：forest 退出（包括被强杀）时，子沙箱跟着结束。

子沙箱里先跑 `src/forest/llm/subsandbox_guard.py`，从里面检查一遍再启动 llama-server：
`/.flatpak-info` 里没有网络、没有 socket、除显卡外没有设备、没有多余的文件夹和 D-Bus；
除 `lo` 外没有网卡；模型文件（和语音组件）可读且只读；主目录下除了通往模型文件的那条路什么都看不到；
设置文件夹和日志文件夹不存在；文档门户里没有文件（笔记库是通过门户授权的，子沙箱必须看不到）。
任何一项不对就打印原因、退出码 121，llama-server 不会启动。都通过后把 RLIMIT_CORE 设为 0
（子沙箱是门户启动的，不继承 forest 自己的限制），再尝试安装 [Landlock 附加规则](../docs/SECURITY-MODEL.md#landlock-附加文件隔离)，
最后用一个从零构建的环境 exec llama-server。

## 数据放在哪里

Flatpak 把 XDG 目录指到 `~/.var/app/io.github.jasonl111.Forest/` 下，所以：

| 内容 | 位置 |
|---|---|
| 设置 | `~/.var/app/io.github.jasonl111.Forest/config/forest/` |
| 模型和哈希记录 | `~/.var/app/io.github.jasonl111.Forest/data/forest/` |
| 事件日志（不含笔记内容） | `~/.var/app/io.github.jasonl111.Forest/.local/state/forest/` |
| Qt 的字体和着色器缓存 | `~/.var/app/io.github.jasonl111.Forest/cache/` |
| socket | `~/.var/app/io.github.jasonl111.Forest/.runtime/run/` |

「设置 › 卸载 forest…」删掉上面这些。应用本身用软件中心卸载，或者
`flatpak uninstall --delete-data io.github.jasonl111.Forest`；笔记库的访问授权用
`flatpak permission-reset io.github.jasonl111.Forest` 清掉。笔记库本身不动。

## 已知限制

- 通过门户打开的笔记库在 `/run/user/<uid>/doc/…` 下。别的程序改了笔记，forest 不一定立刻
  看到；切回 forest 窗口时会检查一遍。
- Flatpak 版只有 Vulkan，没有 ROCm。

## 提交 Flathub 之前还要做的

- 清单里 forest 模块的源是 `type: dir`。Flathub 只收 `type: git` 加 `tag` 和 `commit`。
- cryptography 用的是 PyPI 上的二进制 wheel（它要 Rust 才能从源码编）。Flathub 审核可能
  要求从源码编，那就要加 rust-stable SDK 扩展和 cargo 源。
- llama.cpp 的源现在是 PyPI 上 llama-cpp-python 0.3.38 里带的那份，可以换成 llama.cpp
  官方的 git tag。
- 截图链接指向 main 分支上的 `flatpak/screenshots/`，合并后才有效。
- 应用 ID 用的是 `io.github.jasonl111`，提交时 Flathub 会让你用 GitHub 账号验证。
