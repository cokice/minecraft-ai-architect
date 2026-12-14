# Minecraft AI Architect · Minecraft AI 建筑师

让 AI 设计一栋房子，在 Minecraft 里走进去。

用你习惯的 AI 编程助手写出建筑规格，交给 Python 编译器检查方块、生成剖面图，再把蓝图放进 Minecraft Java 版。**普通编译和预览可以在没有游戏、Java 或显卡的 Linux 服务器上运行。**

[![Test](https://github.com/cokice/minecraft-ai-architect/actions/workflows/test.yml/badge.svg)](https://github.com/cokice/minecraft-ai-architect/actions/workflows/test.yml)
**Java Edition 26.2** · **Python 3.10+** · [建筑规格](docs/spec.md) · [原址建造](terrain/README.md) · [作品与脚本](showcase/README.md) · [AI 使用指南](CLAUDE.md)

![汐光庄园游戏内实拍，夕阳下的主楼、灯塔和菜园](docs/images/azurea.jpg)

*汐光庄园 · 游戏内光影实拍。[主楼与海岛](specs/azurea.json)和[栖潮桥](specs/azurea_span.json)分为两份设计。*

## 在服务器上试建第一间木屋

需要 Git、Python 3.10 或更高版本、pip 和 venv。仓库已包含 26.2 方块状态表和预览用色表。

```bash
git clone https://github.com/cokice/minecraft-ai-architect.git
cd minecraft-ai-architect
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python compile.py examples/tiny_hut.json
```

Windows PowerShell 可在克隆后用 `python -m venv .venv` 创建环境，用 `.\.venv\Scripts\Activate.ps1` 激活，再运行相同的安装与编译命令。

打开 `out/tiny_hut/render/exterior_all.png` 看四个方向的外观。没有桌面环境时，下载 `out/tiny_hut/` 到本地即可。每次编译会刷新同名导出，保留旧版本可用 `--out out/revision_2` 指定另一个目录。

| 想做什么 | 运行命令 |
| --- | --- |
| 看四层宅邸的立面、剖面和逐层平面 | `python compile.py specs/kaede.json` |
| 快速导出，跳过 PNG | `python compile.py specs/kaede.json --no-render` |
| 在模拟河岸上检查建造前后的变化 | `python -m tools.terrain_demo` |
| 核查工具链 | `python -m pytest tests -q` |

## 让 AI 设计自己的房子

在仓库根目录打开能读写文件和运行命令的 AI 助手，例如 Codex、Claude Code 或 Gemini CLI。可以直接这样说。

> 先读 CLAUDE.md 和 docs/spec.md。为我设计一栋名叫 pine_haven 的双层云杉木生存屋，正门朝北，地面占地不超过 19 × 23 格。楼下是厨房和仓储工坊，楼上是卧室和朝河的露台。楼梯上方至少留两格净空。请标注每个房间，编译后查看剖面图，检查门、楼梯和床边能否通行，最后给我蓝图和放置指令。

AI 决定布局、造型、选材和家具。编译器接收 JSON，核对方块状态，处理连接与多格方块，并回读导出文件。仓库不内置模型，编译已有设计无需模型账号或 API 密钥。

![枫隐御殿第一层的两张等轴剖面图](docs/images/kaede-cutaway.png)

*编译器生成的[枫隐御殿](specs/kaede.json)一层剖面。代表色便于辨认墙体和房间，实际材质、光照与游戏画面有差异。*

## 把蓝图放进游戏

先在测试世界或备份副本里试放，使用有命令权限的账号。`out/<name>/IMPORT.md` 给出当前作品的放置原点和高度偏移。普通蓝图从西北角向东、向南展开。

| 方式 | 文件与操作 |
| --- | --- |
| 原版结构 | 将 `tiny_hut.nbt` 复制到 `<世界目录>/generated/minecraft/structure/`。进入世界或执行 `/reload`，再运行 `/place template minecraft:tiny_hut ~ ~-1 ~`。 |
| WorldEdit | 将 `tiny_hut.schem` 放进 WorldEdit 的 `schematics/`，执行 `//schem load tiny_hut.schem` 和 `//paste -a`。可用 `//undo` 撤销。 |
| 原版数据包 | 将 `datapack/mcgen_tiny_hut/` 整个放入世界的 `datapacks/`，执行 `/reload` 和 `/function mcgen:tiny_hut`。 |

普通结构会放置地面以上的空气，数据包会先清空地面以上的包围盒。WorldEdit 的 `-a` 跳过空气，原有树木或墙可能留在室内。要保留复杂地形，请先做原址检查。

## 顺着地形建造

| 川濑居 · 施工前 | 川濑居 · 建筑叠加预览 |
| --- | --- |
| ![河岸与山坡](docs/images/river-before.png) | ![河埠、工坊和山坡上的主屋](docs/images/river-after.png) |

`terrain` 读取已关闭世界的主世界区块，核查地基、门口、液体和行走路线。通过后生成离线对比网页，以及只含变更方块的 `build.nbt` 和 `restore.nbt`。先运行 `python -m tools.terrain_demo`，下载并打开 `out/terrain_demo/plan/index.html` 即可体验，无需提供存档。

要用自己的地图，请看[扫描、对比与还原](terrain/README.md)。存档和快照请存放在公开仓库之外。静态检查无法模拟全部游戏物理，放置前请保留完整备份。

## 继续探索

- [8 份完整作品与专用验证脚本](showcase/README.md) · 从单人木屋到海岛庄园。
- [规格手册](docs/spec.md) · [JSON Schema](docs/spec.schema.json) · [家具预制件](docs/prefabs.md)。
- [运行环境与项目结构](docs/setup.md) · 服务器使用、方块数据、可选 Java 验证与图册工具。

本项目为独立的社区工具，与 Mojang 或 Microsoft 无隶属关系，也未获其官方认可。仓库不包含游戏客户端、服务端、材质包、光影包或个人存档。
