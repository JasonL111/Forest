# 开发说明

## 从源码运行

依赖全部来自 openSUSE 官方源，不需要 pip：

```sh
sudo zypper install python313-pyside6 python313-PyYAML python313-cryptography python313-pytest
bin/forest [库目录]
```

本地模型还需要 `bubblewrap`、`libseccomp2` 和提供 `/usr/bin/llama-server` 的 `llamacpp` 包。`bin/forest` 设置了 `PYTHONDONTWRITEBYTECODE=1`，运行时不会在仓库里生成 `__pycache__`。

开发和试用时请用测试库的副本，不要直接用真实的库：

```sh
cp -r tests/fixtures/library /tmp/forest-demo
bin/forest /tmp/forest-demo
```

测试库里的四个人物都是虚构的。测试库的日期在 2027 年，想看「今天」页的效果可以用环境变量固定「今天」（只对这次启动有效，不写入设置）：

```sh
FOREST_TODAY=2027-03-05 bin/forest /tmp/forest-demo
```

想在不碰真实文件的情况下试卸载，可以指定一个临时主目录：

```sh
mkdir -p /tmp/forest-home
HOME=/tmp/forest-home XDG_CONFIG_HOME=/tmp/forest-home/.config \
XDG_DATA_HOME=/tmp/forest-home/.local/share XDG_STATE_HOME=/tmp/forest-home/.local/state \
bin/forest
```

## 测试

在仓库根目录运行：

```sh
python3 -B -m pytest
```

- 界面测试使用 Qt 的 offscreen 模式，不会弹出窗口，也不需要 pytest-qt。没有安装 PySide6 时界面测试自动跳过。
- 加密相关的测试需要 `python313-cryptography`，并要求它支持 Argon2id（OpenSSL 3.2 及以上）。可以这样确认：

  ```sh
  python3 -c "from cryptography.hazmat.primitives.kdf.argon2 import Argon2id as A; import os; A(salt=os.urandom(16), length=32, iterations=3, lanes=4, memory_cost=262144).derive(b'x'*12); print('Argon2id OK')"
  ```

- 沙箱测试会真的用 bwrap 建立沙箱。bwrap 无法建立沙箱的机器（比如部分容器）上，这几项会显示为 skipped，其余沙箱测试改用 `tests/fake_bwrap.py` 运行。
- 测试只使用 `tests/fixtures/library/` 里的虚构人物，并且都在临时目录的副本上进行。`-B` 加上 pytest 配置里的 `-p no:cacheprovider`，跑完不会在仓库里留下缓存文件。

CI（`.github/workflows/ci.yml`）在每次推送和 Pull Request 时运行完整测试，使用真正的 bubblewrap，任何测试被跳过都算失败。

## 打包

### AppImage

需要 docker 或 podman，在仓库根目录运行：

```sh
packaging/build.sh
```

脚本先下载 `packaging/sources.txt` 里固定版本的 wheel 和 llama.cpp 源码并核对 SHA-256（缓存在 `packaging/cache/`，不进 Git），然后在固定摘要的 Ubuntu 24.04 和 python:3.13 镜像里编译 llama-server 和 AppImage 运行时（`packaging/runtime/runtime.c`，静态链接 libfuse3 和 squashfuse），装配后打成 squashfs。时间戳取最后一次提交的时间。

输出在 `dist/`：AppImage、它的 `.sha256`，以及记录各组件版本和来源的 `BUNDLE.json`。各组件的许可证文本放在 AppImage 内的 `licenses/` 目录。第一次构建要编译 llama.cpp，需要十几分钟；之后有缓存。

AppImage 的组成：Python 3.13、PySide6/Qt 6、PyYAML、cryptography、llama-server（Vulkan）、bubblewrap、JetBrains Mono、霞鹜文楷（Regular、Medium）和思源黑体（简体中文子集的 Regular、Medium、Bold）。有 FUSE 3（`fusermount3`）时直接挂载运行；没有时先解到 `$TMPDIR` 的临时目录，退出时删除，启动会慢几秒。

### Flatpak

见 [flatpak/README.md](../flatpak/README.md)。

### GitHub Actions

- 改动 `packaging/` 或 `flatpak/` 时，CI 会试打对应的包。也可以在 Actions 里手动运行 `appimage` 或 `flatpak`，产物保留 7 天。
- AppImage 的检查用包里的 Python、bubblewrap 和模型启动参数运行 `llama-server --version`，再模拟找不到 bubblewrap，确认模型不会启动。
- Flatpak 的检查安装刚生成的单文件包，在子沙箱里运行设备检查，并验证多给网络或设置目录时会拒绝运行。
- 这些检查都不需要下载模型，也不验证真机 GPU 的推理。

## 发布

版本号只写在 git 标签里，仓库里没有要手改的版本号。在 main 的最新提交上打标签并推送：

```sh
git tag v1.2.0
git push origin v1.2.0
```

`packaging/version.py` 从标签读出版本（`v1.2.0` → `1.2.0`），AppImage 和 Flatpak 的文件名、`BUNDLE.json`、`forest.__version__` 和 Flatpak metainfo 的 `<release>` 都用它，构建时自动写入。不在标签上的构建用 `git describe` 的结果（如 `1.2.0-3-gabc1234`），CI 的浅克隆里没有标签时是 `0.0.0-gabc1234`。

`.github/workflows/release.yml` 先检查标签是否是 `v1.2.3` 或 `v1.2.3-rc1` 这样的版本，再运行测试，并行构建两种包，核对哈希后创建 GitHub Release，包含 AppImage、Flatpak、各自的校验文件和 `BUNDLE.json`。带连字符的版本（如 `v0.2.0-rc1`）标为预发布。手动运行 `release` 只测试、打包和校验，不发布；已有的 Release 不会被覆盖。

公开仓库的发布文件带有 GitHub 构建证明，可以用 `gh attestation verify 文件名 --repo JasonL111/Forest` 验证。私有仓库则在 Release 说明里链接一个由 GitHub Actions 签名的提交（标签 `proof/<版本标签>/<运行编号>-<尝试次数>`），其中记录了各文件的 SHA-256。签名或证明失败会阻止发布。

## 手动检查

以下检查需要真实的显卡和模型，CI 无法覆盖。

### 运行中的模型沙箱

模型处于「就绪」状态时，在终端运行：

```sh
p=$(pgrep -x llama-server | head -1); echo "llama-server pid: $p"
echo "--- 1. TCP/UDP 监听（应为空）"; ss -tulpn 2>/dev/null | grep -i llama
echo "--- 2. 网络命名空间（两行应不同）"; readlink /proc/$p/ns/net /proc/self/ns/net
echo "--- 3. 沙箱里的挂载（不应出现 /home）"; awk '{print $5}' /proc/$p/mountinfo | sort -u | tr '\n' ' '; echo
echo "--- 4. 环境变量（应只有 PATH HOME LANG）"; tr '\0' '\n' < /proc/$p/environ | cut -d= -f1 | tr '\n' ' '; echo
echo "--- 5. socket 目录（应只有 llama.sock）"; ls -la "$XDG_RUNTIME_DIR/forest/run"
```

### 模型文件被篡改

```sh
head -c 1M /dev/urandom > ~/.local/share/forest/models/tamper-test.gguf
```

在「本地模型」页信任这个文件，然后改动一个字节：

```sh
printf x >> ~/.local/share/forest/models/tamper-test.gguf
```

再点「启动」，应显示模型文件和记录的不一致、没有加载。最后删除这个文件。

### 沙箱不可用

停止模型，临时关闭 user namespace（`sudo sysctl user.max_user_namespaces=0`，先记下原值），再点「启动」：页面应写明沙箱建不起来、模型没有启动，笔记照常可以保存。测完恢复原值。

### 助手

用测试库，「关于谁」选一个人，问笔记里没有的信息（比如生日），回答应以「笔记里没有」开头并出现红色标记；问笔记里有的信息，回答应注明出自哪个文件。之后 `~/.local/state/forest/forest.log` 里不应出现人名或问题内容。

## 目录结构

```
bin/forest          启动脚本
scripts/            install-desktop.sh
data/               菜单项模板和图标
packaging/          AppImage 构建：build.sh  Dockerfile  assemble.py  launcher.sh  sources.txt  runtime/  version.py（从 git 标签取版本）
flatpak/            Flatpak 清单、菜单项、metainfo 和启动脚本
src/forest/
├── __main__.py     入口（先关闭核心转储，再启动界面）
├── gui/            主窗口、人物编辑、今天、本地模型页、助手、对话框
├── llm/            模型预设、参数白名单、沙箱、llama-server 进程、客户端、下载、提示词
├── vault/          frontmatter 和正文读写、标准库、加密库、回收站、只读检查工具
├── search/         分词、检索、列表筛选
├── vaultcrypt.py   加密导出和导入（也可以在命令行使用）
├── bundle.py       识别 AppImage 运行环境、选择 llama-server 和 bwrap、菜单项
├── flatpak.py      Flatpak 运行环境
├── reminders.py    提醒用到的日期规则
├── today.py        「今天」页的分组和就地修改
└── settings.py  paths.py  harden.py  safelog.py  uninstall.py
tests/              pytest 测试和虚构的测试库
docs/               设计说明、使用说明、安全设计和本文
```

## 约定

- 界面文字和文档用中文，代码、注释和提交信息用英文。
- 界面文字一律经过 `forest.i18n`：`tr("中文原文", name=值)` 在用到的地方翻译，`trn("{n} 人", n)` 处理英文单复数，模块级常量用 `tr_noop()` 标记、显示时再 `tr()`。中文原文就是键，英文写在 `src/forest/i18n/en.py`。`tests/test_i18n.py` 会检查每条界面文字都有英文、占位符一致、没有漏掉没翻译的中文。写进笔记的内容（段落标题、提示词、日期标记等）是数据，不翻译。
- 不引入需要 pip 安装的运行时依赖；新依赖需要在 openSUSE 官方源里有对应的包。
- 测试只用虚构数据，不要把真实笔记放进仓库、Issue 或日志。

## 速记

文本采集和复核位于 gui/capture_page.py。llm/capture.py 按实际 token 预算拆分身份目录，逐人请求结构化建议。capture.py 验证原文、操作和日期，生成 Change。vault/batch.py 预检版本并在独立文档上应用修改，再统一提交。其他输入方式可复用复核和保存层，目前没有音频采集或音频依赖。

用 `QT_QPA_PLATFORM=offscreen python -m pytest tests/test_capture.py tests/test_gui.py -k capture` 检查模拟响应、界面与写入失败。模拟响应不能衡量模型质量。实机另用虚构资料测试同名、多人饭局、转述、否定、完成承诺和超长上下文，检查归档前后的 Markdown 和今天页。打包检查共用 packaging/check_window.py。
