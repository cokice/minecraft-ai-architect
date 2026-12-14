# 安装与运行

在仓库根目录启动所有命令。常规编译是一条运行完就退出的命令，不要求常驻服务、开放端口或联网调用模型。准备 Python 3.10+ 和 [requirements.txt](../requirements.txt) 中的依赖，参见[快速开始](../README.md)。Ubuntu 若缺少虚拟环境模块，可以先安装 `python3-venv` 和 `python3-pip`。

## 常用目录

| 路径 | 内容 |
| --- | --- |
| [compile.py](../compile.py) | 命令行入口，支持 `--out`、`--no-render`、`--scale`、`--version` |
| [mcgen](../mcgen/) | 方块状态、旋转镜像、多格处理、编译、渲染、导出与回读 |
| [data/26.2](../data/26.2/) | 26.2 的方块状态表、代表色与版本元数据 |
| [examples](../examples/) / [specs](../specs/) | 两个入门示例和八份作品规格 |
| [prefabs](../prefabs/) | 自定义家具，初始为空，格式见[规格手册](spec.md) |
| [terrain](../terrain/) | 读取主世界快照、检查位置和通路、导出正反差异模板 |
| [showcase](../showcase/) / [azurea_atlas](../azurea_atlas/) | 作品设计和附加验证、可选材质渲染与图册工具 |
| [tools](../tools/) / [tests](../tests/) | 数据提取、游戏验证、演示和自动化测试 |

## 如何检查输出

```bash
python compile.py examples/stone_cottage.json --out out/check
python -m pytest tests -q
```

结果在 `out/check/stone_cottage/`。从 `report.txt` 开始检查，`layers.txt` 包含 ASCII 分层图与完整方块图例。`render/` 包含四向外观、掀顶、分层剖视和俯视平面，`--scale` 默认 14。命令返回非零时请看控制台诊断。同一目录内上次生成的导出可能会被清理，单独保留满意的版本。

`.nbt`、`.schem` 和 `.mcfunction` 都会回读校验方块状态。箱子、木桶和讲台等方块实体没有预置物品。静态校验无法推断所有游戏内交互。请在独立测试世界评估实际效果。

## 可选的 Java 步骤

普通使用可以跳过本节。要重新提取 26.2 数据，请准备 Java 25，设置 `JAVA_HOME` 或确保 `java` 在 `PATH` 中。

```bash
python tools/fetch_data.py --version 26.2
```

工具使用 Mojang 版本清单下载对应的客户端与服务端 JAR 到 `cache/`，核对摘要，运行游戏的数据生成器，更新 `data/26.2/`。`blocks.json` 来自生成器的方块报告，`colors.json` 使用纹理代表色与部分手工修正。`version.json` 记录 DataVersion 4903 和数据包版本。切换其他版本需自行重新验证兼容性，地形工具只支持 26.2。

[ingame_test.py](../tools/ingame_test.py) 可用官方服务端启动全新的本机测试世界，分别验证原版结构与数据包。它默认要求手动确认 Minecraft EULA，使用 `127.0.0.1:25599` 和最多 2 GiB Java 堆，会重建 `cache/26.2/server_test/`。该步骤不包含在 CI 中。先查看 `python tools/ingame_test.py --help` 和脚本中的说明。

## 私人文件

将世界、备份和密钥留在仓库之外。`out/` 内的编译记录可能含本地路径，快照和图册可能含世界坐标。发布设计时只选择需要分享的规格、脚本和已检查的预览图。
