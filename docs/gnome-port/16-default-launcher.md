# G16 切换 Linux 默认界面为 GNOME 版 / Make GNOME the default Linux interface

> Once parity and acceptance are done, make the GNOME interface the default Linux launcher, keep a path back to Qt during transition, and decide the AppImage's future.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- `forest` 命令在 Linux 默认启动 GNOME 版，保留 Qt 版的退路一段时间
- 去掉「预览」字样和示例模式入口（示例模式只留给测试）
- README、开发说明和发布流程更新
- AGENTS.md / DEVELOPMENT.md 的界面规范增加 GNOME 部分（由维护者决定措辞）

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 无新增
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 从旧版升级后资料库和设置原样可用
- 发布前由维护者确认，不自动发布

## 依赖 / Depends on

- 15，以及维护者的决定 / 15 and the maintainer's decision

## 不要碰 / Out of bounds

- 本 PR 不发布、不提交 Flathub 或 GNOME Circle
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `src/forest/__main__.py`、`packaging/` 相关
