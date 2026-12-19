# G15 GNOME Wayland 实机与 Orca 验收 / GNOME Wayland and Orca acceptance

> Run the full acceptance pass on a real GNOME Wayland session with Orca, high contrast, large text and reduced motion, and record results against GNOME Circle criteria.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 用 `flatpak/gnome-preview-wayland-qa.py` 和门户验收文档，在干净的 GNOME 50 Wayland 会话里跑完
- Orca 逐页走一遍：名称、角色、状态播报、焦点顺序
- 高对比、大字体、减少动态效果、深色和不同强调色
- 对照 GNOME Circle 应用标准逐条记录（HIG、Flathub、许可、翻译、维护）
- 结果写成 `docs/hig/GNOME-ACCEPTANCE.md`，列出问题并开对应 issue 或回到各包修

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 无
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 每条结果写明环境（GNOME 版本、显卡、Orca 版本）
- 没跑的项写为未验证，不写通过

## 依赖 / Depends on

- 01–14 / All of 01–14

## 不要碰 / Out of bounds

- 只记录，不在本 PR 修功能
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `docs/hig/GNOME-PREVIEW.md`、`flatpak/GNOME-PORTAL-LIBRARY-ACCEPTANCE.md`
