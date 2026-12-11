# forest

离线、单用户的人脉笔记桌面应用（openSUSE Tumbleweed + KDE Plasma）。Markdown 文件是唯一的数据源；本地大模型（llama-server）在 bwrap 沙箱里运行，只通过 Unix socket 通信。

需求见 [PROMPT.md](PROMPT.md)。代码按阶段通过 PR 提交，每个阶段的 PR 里写明在本机怎么测试。
