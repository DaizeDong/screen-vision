# 截图的私有存储

<!-- generated:languages -->
[English](DATA.md) | **简体中文**
<!-- /generated:languages -->

截图里是真实的屏幕像素和 UI 观察结果，所以只写进一个私有、带版本管理的伴生仓，绝不写进本仓库或临时目录。每个产物的路径、产生方、使用方和保留规则都声明在 [storage.contract.json](storage.contract.json) 里；截图字段、操作前的检查和错误回执见 [CLI 与元素 schema](skills/screen-vision/reference/schema.md)（英文）。

## 初始化存储

在真正需要截图之前，工具一直处于未初始化状态。第一次截图前：

1. 给伴生仓建一个私有远端（比如 `screen-vision-config`）并 clone 下来。真实截图放进去之前，远端必须已经是私有的。
2. 安装 [requirements.txt](requirements.txt) 里的 `jsonschema`，以及负责解析伴生仓的 `fleet_guards` 包：clone [fleet-guards](https://github.com/DaizeDong/fleet-guards)，用 `git config --global fleet.guards <checkout>` 记下位置，再运行 `pip install -e "$(git config --get fleet.guards)"`。
3. 运行 `python skills/screen-vision/scripts/config_cli.py init --config-dir <companion clone>`。它会写入解析器标记、配置版本戳、`.gitignore` 和 `data/`，所有设置都从默认值开始（见 [CONFIG.md](CONFIG.md)，英文）。
4. 用 `SCREEN_VISION_CONFIG=<companion clone>` 让工具指向它，或者用 `SCREEN_VISION_DATA_DIR=<companion clone>/data` 直接指定目录。

解析器的查找顺序是：先 `SCREEN_VISION_DATA_DIR`，再 `SCREEN_VISION_CONFIG` 下的 `data/`，最后是同级目录里一个能证明自己是本工具伴生仓的 `screen-vision-config` clone 下的 `data/`。没有家目录或仓库内的 fallback。切换 `SCREEN_VISION_CONFIG` 时，先清掉继承下来的 `SCREEN_VISION_DATA_DIR`，因为它优先。

## 截图前检查什么

存储准入只看路径：截图时不调用 Git 或 GitHub，DATA 不进公开仓靠的是提交和推送钩子。读任何像素之前，截图会要求：选定的目录存在，名字叫 `data`，位于本工具的工作树之外；每个输出都是声明过的文件名，统一放在 `data/captures/` 正下方的一个新目录里；路径上没有 `.git`，也没有符号链接或 junction。目录缺失或被拒就报错，不会退到别处去写。

默认每次截图新建 `data/captures/run-<id>/`。`--out-dir` 可以另指一个新目录，但必须直接位于 `data/captures/` 下面。

## 保留

当前任务、待执行的操作或特意选作最终交付的成果还用得上某组截图，就留着它；各产物的具体规则写在契约里。`annotated.png` 和 `ocr-input.png` 是可以重建的中间产物，最先删。保存下来的观察永远不能授权之后的操作：`click.py` 每次都会重新核对当前身份，并拒绝超过 `settings /click/max_capture_age_seconds`（默认 60 秒）的截图。

## 截图失败

截图失败可能留下不完整的产物。JSON 先写到 `<name>.tmp`，再原子替换，所以失败后可能残留 `capture.json.tmp` 或 `elements.json.tmp`。删之前先确认写入进程已经停了，并读一下失败回执；不要把暂存文件改名成正式产物，也不要把这次截图当成功。重试时换一个新的截图目录。
