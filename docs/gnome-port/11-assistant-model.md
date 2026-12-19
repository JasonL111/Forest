# G11 助手接入本地模型与模型管理 / Assistant with the local model and model management

> Connect the Assistant to the existing local model and sandbox, with model download and selection, real library references, streaming and stop.

所属：GNOME 移植工作包，总览见 PR #85（`docs/gnome-port/README.md`）。基线：`main`（PR #81、#83、#84 合入后）。

## 范围 / Scope

- 模型管理：下载、选择、删除、上下文长度，放在设置的「模型」页或助手页内，二选一并写明理由
- 助手四种模式接真实模型和资料库引用，流式输出，停止，锁库时丢弃迟到的结果
- 沿用现有沙箱（bwrap、子沙箱无网络），不放宽权限
- 生成内容是建议，不代用户发送或写入

## 用到的 libadwaita 控件与 HIG 模式 / Widgets and HIG patterns

- `Adw.PreferencesPage` 列模型，下载进度在行内；删除用 `Adw.AlertDialog`
- 运行中用 `Adw.Spinner`（1.6+）和停止按钮
- 结果区可选中复制，默认不全选
- 依据：[GNOME HIG](https://developer.gnome.org/hig/)，具体章节在实现 PR 里写明

## 验收 / Acceptance

- 满足总览里的共用完成标准（翻译、键盘、Orca、宽窄窗、深浅色与强调色、隐私、测试）
- 沙箱不可用时给出清楚的说明，不假装可用
- 迟到输出在锁库、切换模式、停止后不显示

## 依赖 / Depends on

- 01；模型设置页依赖 10 / 01; model page depends on 10

## 不要碰 / Out of bounds

- 不改 `llm/server.py` 沙箱参数和模型文件校验
- Qt 版 `src/forest/gui/**`、资料库格式、加密实现、其他工作包的文件

## Qt 版对照 / Qt reference

- `gui/assistant_page.py`、`gui/model_page.py`、`gui/llm_control.py`、`gui/answer_view.py`
