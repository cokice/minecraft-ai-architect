# 建筑作品集

每份 `specs/*.json` 都可以独立编译。示例命令请在仓库根目录运行。

```bash
python compile.py specs/kaede.json
python -m showcase.verify_kaede
```

| 作品 | 规格 | 方块数 | 设计重点 |
| --- | --- | ---: | --- |
| 青汀渔舍 | [cabin_gpt](../specs/cabin_gpt.json) | 2,092 | 池塘、卧阁与临水钓台 |
| 松影庄 | [cabin_gpt_deluxe](../specs/cabin_gpt_deluxe.json) | 5,178 | 三翼住宅、自动熔炼和温室 |
| 枫隐御殿 | [kaede](../specs/kaede.json) | 17,492 | 四层和风宅、飞檐与贯顶信标 |
| 星汐庄园 | [tidewatch](../specs/tidewatch.json) | 11,431 | 铜顶钟楼、樱桥与壁炉长厅 |
| 川濑居 | [kawase](../specs/kawase.json) | 3,073 | 从河埠经工坊登坡入宅 |
| 潮汐小筑 | [lagoon](../specs/lagoon.json) | 2,252 | 海景阁楼、棕榈树和落日钓台 |
| 汐光庄园 | [azurea](../specs/azurea.json) | 9,320 | 灯塔、海上工坊、书房和泳池 |
| 栖潮桥 | [azurea_span](../specs/azurea_span.json) | 1,776 | 跨海双塔步行桥，与汐光庄园衔接 |

| 栖潮桥 · 游戏实拍 | 汐光庄园工坊 · 游戏实拍 |
| --- | --- |
| ![栖潮桥](../docs/images/bridge.jpg) | ![海上工坊](../docs/images/workshop.jpg) |

## 设计脚本和成品规格

`build_*.py`、`write_kaede.py` 是各次设计使用的脚本。**部分脚本在运行或导入时直接重写同名规格。** 如需改造，请在副本里操作。青汀渔舍与较早的 `build_cabin_gpt.py` 设计不同。该脚本单独输出到 `out/design_drafts/cabin_gpt_legacy.json`，查看或导出当前作品以 `specs/` 为准。

编译同名规格后可运行 `python -m showcase.verify_kaede`、`python -m showcase.verify_tidewatch` 或 `python -m showcase.verify_cabin_gpt_deluxe`。这些脚本各自检查对应建筑的路径、设备、结构或导出结果。

原址作品按当时的场地设计，普通编译可以查看建筑本身。要在不同的地形落地，请参考[原址建造](../terrain/README.md)重新核查标高和地基。`build_kawase`、`build_lagoon`、`build_azurea`、`build_azurea_span` 等脚本需要对应的历史 `out/<name>_scan/site.npz`，部分脚本还需前一阶段的快照。真实快照、备份和施工中的世界不随仓库分发。

## 可选的视觉工具

![枫隐御殿西北立面](../docs/images/kaede.png)

上图由常规编译器生成。若要尝试作品专用材质预览，请安装 `python -m pip install -r showcase/requirements.txt`，准备可创建 OpenGL 上下文的环境，将 `MC_CLIENT_JAR` 指向自己合法安装的 26.2 客户端 JAR。编译枫隐御殿后可运行 `python -m showcase.preview_kaede`。海岛预览还需要相应地形快照。

[azurea_atlas](../azurea_atlas/) 保留汐光庄园专用手册、相册和施工脚本，属于原项目案例，依赖当时的地形、素材及专用环境。`build.py` 和世界对比脚本通过 `MC_DEMO_WORLD` 读取对应的演示世界，`check.py` 使用 Playwright、Chromium、PyMuPDF 和 pdftoppm。附加 Python 依赖在 [azurea_atlas/requirements.txt](../azurea_atlas/requirements.txt)。

摄影脚本与 Windows 施工工具通过 `MC_GAME_DIR` 定位隔离的演示游戏目录。`photo_session.py` 会复制世界并调整演示环境中的游戏选项。`stage.py` 依赖 `MC_CLASSPATH_FILE`、专用差异文件和固定区块，发布步骤会替换演示世界的区域文件。[Java 源码](../azurea_atlas/staging/)保留用于研究该场地的离线施工过程。请勿对日常游戏目录或在用的世界运行这些专用脚本。
