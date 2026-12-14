# 原址建造

`terrain` 读取已关闭的 Minecraft Java 26.2 主世界，按实际方块和高差预览建筑。扫描和合成不会写入世界。选址、削坡范围和地基形状由设计者决定。

## 不用存档也能试

在项目根目录激活 Python 环境后运行以下命令。

```bash
python -m tools.terrain_demo
```

示例用代码构造一块溪流旁的土地，在上面放置 [tiny_hut](../examples/tiny_hut.json)。打开 `out/terrain_demo/plan/index.html`，拖动分隔线对比施工前后，也可以看垂直剖面。再次运行时用 `--out out/demo_2` 换个空目录。

- `scan/site.npz` 保存原地形，`scan/terrain.png` 和 `scan/columns.csv` 用于选址。
- `plan/layout.json` 记录建筑原点、起点、目的地和视角，可以复制后编辑。
- `plan/report.json` 给出影响范围和路径检查，`plan/changes.csv` 列出每一项改动。
- `plan/build.nbt` 和 `plan/restore.nbt` 包含相同位置的前后方块。示例的两个文件只对应合成地形，请勿放进真实世界。

## 使用自己的存档

先在游戏中靠近目标地点，等周围区块生成，保存并退出世界。若来自服务器，请使用停服副本或一致性快照。将整个存档放到仓库之外，保留原件。以下 Bash 命令中 `WORLD` 指向包含 `level.dat` 的目录，请替换路径和坐标。

```bash
WORLD="$HOME/mc-private/world-copy"
python -m terrain scan "$WORLD" --center 100 200 --radius 32 --out out/my_scan
python -m terrain query out/my_scan/site.npz --column 100 200
python -m terrain query out/my_scan/site.npz --block 100 64 200
python -m terrain query out/my_scan/site.npz --heightmap 96 196 104 204
python -m terrain section out/my_scan/site.npz x 100 --y 40 100 --out out/my_scan/cut.png
python -m terrain check out/my_scan/site.npz "$WORLD"
```

PowerShell 使用 `$WORLD = 'D:\mc-private\world-copy'`，其余 Python 命令相同。若只有一名主世界玩家，可省略 `--center X Z`。扫描半径为 0 至 128 格，包含边界。扫描覆盖 Y = −64 至 319，区块需完整生成。`--kind` 可取 `ground`、`water`、`canopy`、`top` 或 `lava`。

如果只想让另一台机器离线做设计，可以在本地执行扫描，私下传输 `site.npz`。快照记录文件夹名、坐标、方块、群系和方块实体位置，不含容器物品、玩家背包或实体数据。放置前仍要回到持有存档的机器复查。

## 让建筑适应场地

1. 参考 [川濑居布局](kawase.layout.json) 和 [设计脚本](../showcase/build_kawase.py) 的处理方式。按自己的快照确定门槛、柱脚和需要挖空的位置。用 `tag: "footing"` 标记承重柱，显式写入 `air` 表示挖空。其他未写入位置保留。`rooms` 只标注房间。
2. 保存设计和布局。`origin` 是建筑局部 `(0,0,0)` 的世界坐标，`start`、`goals` 是局部脚部坐标。`bounds` 是世界坐标的西、北、东、南边界，`sections` 的值为轴、世界坐标、最低和最高 Y。`views` 的 0 到 3 分别表示东南、东北、西北和西南。
3. 以下命令假设你已写好 `specs/my_house.json` 和 `my_house.layout.json`。在有存档副本的机器上加 `--world` 核实快照。只有快照时可省略这个参数，稍后用 `terrain check` 复查。

```bash
python compile.py specs/my_house.json
python -m terrain plan out/my_scan/site.npz specs/my_house.json my_house.layout.json --world "$WORLD" --out out/my_plan
```

4. 检查 `report.json`、`footprint.png`、剖面和差异清单。检测到冲突时工具会停止导出，修正后请换一个空目录再运行。普通旧建筑可能无法被自动识别。
5. 备份后，将差异模板分别以独立名称复制到测试世界的 `generated/minecraft/structure/` 下，例如 `my_house_build.nbt` 和 `my_house_restore.nbt`。进入测试世界后执行 `/place template minecraft:my_house_build X Y Z`。三个数字使用报告里的 **`patch.origin`**，可能与布局的 `origin` 不同。还原模板也用同一组坐标。

还原模板只恢复清单中的方块状态，无法找回物品、实体、流体扩散和邻居更新造成的变化，并会覆盖这些位置后续的编辑。路线检查按两格净空、可开木门、可走楼梯近似，不模拟跳跃、红石或全部碰撞箱。

## 用 Python 查询快照

```python
from terrain import Site

site = Site.load("out/my_scan/site.npz")
print(site.block(100, 64, 200))
print(site.biome(100, 64, 200))
print(site.ground_y(100, 200))
print(site.heightmap(96, 196, 104, 204, "water"))
```

`column(x, z)` 返回完整高度的方块调色板索引。`slice("x", x)` 和 `region(start, end)` 返回数组，体积数据按 `[y, z, x]` 排列。高度图按 `[z, x]` 排列，未找到时为 −65。
