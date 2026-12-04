# 截图的私有存储

<!-- generated:languages -->
[English](DATA.md) | **简体中文**
<!-- /generated:languages -->

截图里是真实的屏幕像素和 UI 观察结果，所以只写进一个私有、带版本管理的伴生仓，绝不写进本仓库或临时目录。存储结构是 [layout.json](layout.json)：代码按地址要节点，路径由这棵树决定。截图字段、操作前的检查和错误回执见 [CLI 与元素 schema](skills/screen-vision/reference/schema.md)（英文）。

## 初始化存储

在真正需要截图之前，工具一直处于未初始化状态。第一次截图前：

1. 给伴生仓建一个私有远端（比如 `screen-vision-config`）并 clone 下来。真实截图放进去之前，远端必须已经是私有的。
2. 安装 [requirements.txt](requirements.txt) 里的 `jsonschema`，以及负责解析伴生仓的 `fleet_guards` 包：clone [fleet-guards](https://github.com/DaizeDong/fleet-guards)，用 `git config --global fleet.guards <checkout>` 记下位置，再运行 `pip install -e "$(git config --get fleet.guards)"`。
3. 运行 `python skills/screen-vision/scripts/config_cli.py init --config-dir <companion clone>`。它会写入解析器标记、配置版本戳和 `.gitignore`，所有设置都从默认值开始（见 [CONFIG.md](CONFIG.md)，英文）。
4. 用 `SCREEN_VISION_CONFIG=<companion clone>` 让工具指向它，或者把它 clone 成本仓库同级的 `screen-vision-config`，解析器确认它是本工具的伴生仓后就会用它。没有家目录或仓库内的 fallback。旧的 `SCREEN_VISION_DATA_DIR` 会被拒绝，改用指向伴生仓根目录的 `SCREEN_VISION_CONFIG`。

## 目录结构

<!-- generated:layout -->
Generated from `layout.json`. Code asks for an address; the tree decides the path.

- `config/`: owner-written settings, never written by the skill
  - `settings.json` `settings`: Capture defaults (layers, OCR engine, UIA depth, annotation, summary size) and the action freshness bound; overrides only (validated by `config.schema.json` document `settings`).
- `data/`: everything else the skill keeps
  - `captures/{capture}/` `captures`: One folder per capture: the frame and what was observed in it. Kept while a task, a pending action or a chosen deliverable needs it; a saved capture never authorizes a later action.
    - `screen.png` `capture-frame`: The captured frame, in physical pixels of the resolved target.
    - `elements.json` `capture-elements`: Every UIA and OCR element observed in the frame, with ids, rectangles and identity; click.py reads it.
    - `capture.json` `capture-manifest`: The capture receipt: requested and resolved scope, time, backend, monitor, counts and warnings; written last, so its presence marks a complete capture.
    - `annotated.png` `capture-annotated`: Optional numbered Set-of-Mark view of the frame; can be redrawn from the frame and elements.
- local, `%LOCALAPPDATA%/skill-local/screen-vision-<id8>/`: losable caches, logs and scratch
  - `ocr-input/{capture}.png` `ocr-input`: The cropped, masked image the OCR stage reads, one per capture; an intermediate that is never versioned and can be deleted once the capture is done.

Skeleton: `.companion`, `.skill-config.json`, `README.md`, `.gitignore`.
<!-- /generated:layout -->

## 截图前检查什么

存储准入只看路径：截图时不调用 Git 或 GitHub，DATA 不进公开仓靠的是提交和推送钩子。读任何像素之前，截图会要求：伴生仓位于本工具的工作树之外；新的截图目录还不存在；每个输出路径都归某个声明过的节点所有，路径上没有 `.git`，也没有符号链接或 junction。伴生仓缺失或被拒就报错，不会退到别处去写。

每次截图新建 `data/captures/<id>/`，id 是 UTC 时间加一段随机后缀（`20261204-153012-1a2b3c4d`）。`--capture-id` 可以另起一个新 id，只能用小写字母、数字和连字符。2.0.0 之前的截图保留原来的 `run-<hex>` 目录名。

## 保留

当前任务、待执行的操作或特意选作最终交付的成果还用得上某个截图目录，就留着它。`annotated.png` 能从截图和元素重画，最先删。OCR 输入图放在本机、丢了也无妨，截图完成后就可以删。保存下来的观察永远不能授权之后的操作：`click.py` 每次都会重新核对当前身份，并拒绝超过 `settings /click/max_capture_age_seconds`（默认 60 秒）的截图。

## 截图失败

截图失败可能留下不完整的目录。JSON 先写到 `<name>.tmp`，再原子替换，所以失败后可能残留 `capture.json.tmp` 或 `elements.json.tmp`，并且没有 `capture.json`。删之前先确认写入进程已经停了，并读一下失败回执；不要把暂存文件改名成正式产物，也不要把这次截图当成功。重试时换一个新的截图 id。
