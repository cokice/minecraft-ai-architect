# Minecraft AI Architect · 建筑设计指南

适用于 Codex、Claude Code、Gemini CLI 等能操作项目文件的 AI 助手。默认用简体中文交流，按用户要求切换语言。代码和 JSON 使用 UTF-8 无 BOM。

## 设计流程

1. 确认用户的尺寸、风格、用途、入口方向和地形条件。目标为 Minecraft Java 26.2 原版方块，文件名和规格名保持一致，使用小写字母、数字、下划线或连字符。
2. 先读 [规格手册](docs/spec.md)。用 [tiny_hut](examples/tiny_hut.json) 了解最小结构，参考 [specs](specs/) 中的成品理解大型建筑。用户要求新设计时从零规划，同名作品先备份，未经许可不覆盖。
3. 自己设计房间、屋顶、地基、家具和通行路线。可直接写 `specs/<name>.json`，或用 Python 生成。每个房间都在 `rooms` 中标注，写清用途、范围和层高。屋顶使用 `tag: "roof"` 标记，便于掀顶预览。
4. 用 `python compile.py specs/<name>.json` 编译。检查退出码、`report.txt`、回读校验、`render/exterior_all.png`、`roofless.png`、各层 `floorN_cutaway.png` 与 `floorN_plan.png`。修复错误后重新编译。可在迭代时加 `--no-render`，最终检查要出图。不要用 `--force` 掩盖错误。
5. 检查从门外到各房间的路线、楼梯净空、门扇、床位和箱盖。按需编写专用检查，可以参考 [showcase](showcase/README.md)。向用户区分静态检查与实际游戏测试。
6. 交付 JSON、预览、尺寸、入口方向和 `out/<name>/IMPORT.md` 中对应的导入指令。普通蓝图以西北角为基准，向 +X 东、+Z 南展开。原版结构的 Y 偏移以实际输出为准。

## 地形与存档

- 如需依地形设计，先读 [terrain/README.md](terrain/README.md)，使用已关闭世界的副本或现有快照。区块必须已生成。先看坡度、河床和剖面，再确定支柱与需要挖空的坐标。
- 仅在用户要求时把导出文件复制到明确的世界或 WorldEdit 目录。先检查实际路径与文件冲突，不假设启动器、操作系统、世界名称或安装位置。
- 原址放置使用差异模板与 `report.json` 的 `patch.origin`。保留备份，不直接改写原世界。禁止把私人存档、快照、凭证和本地日志加入公开提交。

## 工具索引

- 方块表位于 `data/26.2/blocks.json`。机器可读的格式见 [spec.schema.json](docs/spec.schema.json)。
- 新家具放在 `prefabs/` 中，参考手册第 7 节。运行 `python tools/prefab_catalog.py` 更新目录。
- 日常测试运行 `python -m pytest tests -q`。编译和预览不需要启动 Minecraft。
