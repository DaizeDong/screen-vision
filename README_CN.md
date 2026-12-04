# screen-vision

<!-- generated:languages -->
[English](README.md) | **简体中文**
<!-- /generated:languages -->

截取桌面窗口，读出其中的 UI 元素和它们的物理像素坐标：先读无障碍树，读不到的再交给 OCR。点击元素是可选功能，默认只预览，真正点下去之前会先核验目标。

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v2.0.2](https://img.shields.io/badge/Version-v2.0.2-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## 这是什么

一个 Claude Code skill，用来查看和操作浏览器以外的窗口：原生 Win32 和 WinUI 应用、Electron、游戏和远程桌面。每次调用只做一轮截取、解析、返回，不常驻服务。`probe.py` 报告这台机器能做什么；`capture.py` 写出截图、可选的带编号标注图和元素列表；`click.py` 按 id 操作某个元素。

工作流程和硬规则见 [SKILL.md](skills/screen-vision/SKILL.md)；为什么这样设计、哪些东西绝不拿来交换，见 [PHILOSOPHY_CN.md](PHILOSOPHY_CN.md)。输出字段和操作前的检查见 [schema.md](skills/screen-vision/reference/schema.md)，各个后端和平台限制见 [backends.md](skills/screen-vision/reference/backends.md)（两份都是英文）。

它不做网页自动化（网页的 DOM 请用 Playwright），也不是图片编辑器。

## 安装

<!-- generated:install -->
```text
/plugin install github:DaizeDong/screen-vision
```
<!-- /generated:install -->

在 Windows 上截图只需要标准库，外加用来校验配置的 `jsonschema`。元素读取、OCR 和标注依赖 [requirements.txt](requirements.txt) 里的可选包：

```bash
pip install -r requirements.txt
```

截图只会写进一个私有伴生仓，由 `SCREEN_VISION_CONFIG` 指定，通过 `fleet_guards` 包解析。截图默认值和操作的时效上限也放在这个伴生仓里，定义见 [CONFIG.md](CONFIG.md)（英文）。怎么初始化伴生仓、截图在读像素之前查什么、保留多久、截图失败后怎么收拾，见 [DATA_CN.md](DATA_CN.md)。参与开发的人还要执行 `git config core.hooksPath .githooks`，让提交和推送经过隐私钩子。

## 限制

- 以 Windows 为主。macOS 和 Linux 通过 MSS 截图，但这两个系统原生的无障碍接口还没接上，实际表现也没验证过。Wayland 可能拦住静默截图。
- UIA 读不到的地方（没加 `--force-renderer-accessibility` 的 Chromium 或 Electron、部分 Qt 应用、canvas、游戏）退回 OCR。OmniParser 这类视觉后端不随包提供。
- 读取以管理员权限（UAC）运行的窗口，Python 也要以管理员权限运行。
- 操作要求截图还在配置的时效内（默认 60 秒），且目标没有变化；否则会要求重新截图。

## 文档

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)（英文）
- [DATA_CN.md](DATA_CN.md)
- [PHILOSOPHY_CN.md](PHILOSOPHY_CN.md)
- [ROADMAP.md](ROADMAP.md)（英文）
<!-- /generated:docs -->

## 致谢与引用

本仓库用 [skill-smith](https://github.com/DaizeDong/skill-smith)（MIT）构建，screen-vision 使用自己的 [LICENSE](LICENSE)。引用 screen-vision 请用 [CITATION.cff](CITATION.cff)（GitHub 上的 "Cite this repository"）。

## 许可

MIT 许可，见 [LICENSE](LICENSE)。
