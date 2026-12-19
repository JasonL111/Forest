# G13 Flatpak 正式清单与应用信息 / Production Flatpak manifest and metainfo

> Prepare the GNOME build's production Flatpak: GNOME runtime, GPU access, the same permissions the Qt build already justifies and no more, complete metainfo, and Flathub lint.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- GNOME 版正式清单：`org.gnome.Platform` 50，`--device=dri`（GPU 绘制和模型的 Vulkan），`--socket=wayland` + `--socket=fallback-x11` + `--share=ipc`
- 网络和麦克风只在 11、12 接入后按 Qt 版清单的理由加入，不提前开
- metainfo 补全：截图、releases、OARS 评级、品牌色 `branding`、`developer`、`requires`/`recommends` 显示尺寸（支持手机宽度时写 `display_length`）
- `flatpak-builder-lint` 通过；x86_64 和 aarch64 构建
- 应用 ID：预览期继续用 `.Preview`；正式切换（16）时沿用 `io.github.jasonl111.Forest`，保证数据目录不变
- AppImage：GNOME 版不进 AppImage，Qt 版 AppImage 维持到 16 决定为止；在文档里写明

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- 无界面改动
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- `appstreamcli validate` 和 `flatpak-builder-lint` 无错误
- 权限每一项都有注释说明用途

## 依赖 / Depends on

- 03（图标）、04（版本说明）；可以先做 dri 和 lint / 03 and 04; start with dri and lint now

## 不要碰 / Out of bounds

- 不改 Qt 版清单 `io.github.jasonl111.Forest.yml` 和 AppImage 构建
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `flatpak/io.github.jasonl111.Forest.yml`（权限理由的参照）
