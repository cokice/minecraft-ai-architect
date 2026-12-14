# 建筑规格（spec）格式

LLM 输出的 JSON。机器可读 schema：[`spec.schema.json`](spec.schema.json)；已有家具列表：[`prefabs.md`](prefabs.md)（初始为空）。
编译：`python compile.py <spec.json>`。

## 1. 坐标系与约定

- 与原版一致：**x 向东、y 向上、z 向南**。整数方块坐标，可为负数。
- 所有区间（`from`/`to`）**两端都包含**，顺序无所谓。
- `ground_y`（默认 0）：与世界**地表方块层**（草方块那层）对齐的 y；`ground_y + 1` 与玩家脚同高。
- 方位词：`north`(-z) `south`(+z) `east`(+x) `west`(-x)。

## 2. 方块状态写法

- 完整字符串：`oak_stairs[facing=east,half=bottom]`；`minecraft:` 前缀可省。
- 没写的属性取该方块的**默认状态值**（来自 blocks.json），导出时总是写完整状态。
- 非法方块名 / 属性 / 属性值 → **编译报错**（不会静默丢弃），并给出合法值或相近的方块名。
- 26.x 注意：`chain` 已改名 `iron_chain`；新增 `*_shelf`、`copper_*` 等。拿不准就先写，编译器会告诉你对不对。
- `palette` 别名：`"palette": {"wall": "spruce_planks", "post": "spruce_log"}`，之后任何方块字段可写 `"$wall"`、`"$post[axis=y]"`（别名后追加属性）。

## 3. 顶层字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 建筑名 → 导出文件名（转小写，非 `a-z0-9_.-` 变 `_`） |
| `description` | string | 可选 |
| `mc_version` | string | 可选；与校验数据版本不一致时警告 |
| `ground_y` | int | 默认 0，见上 |
| `palette` | object | 别名表 |
| `shell` | array | 外壳原语（优先级 0） |
| `rooms` | array | 房间（优先级 1：仅当给了 `floor` 时铺地板） |
| `openings` | array | 门窗开洞（优先级 2） |
| `furniture` | array | 家具预制件（优先级 3） |
| `blocks` | array | 兜底单方块（优先级 4，覆盖一切） |

## 4. `shell` 外壳原语（按数组顺序写入，后写覆盖先写）

外壳只支持 `box`、`hollow_box` 和 `line`。屋顶形状、材料和楼梯朝向由设计者自行指定。
外壳条目和 `blocks` 条目均可写 `"tag": "roof"`，在掀顶预览中隐藏这些方块。标签不改变方块的放置方式或覆盖顺序。

### box — 实心长方体
```json
{"type": "box", "from": [9,1,1], "to": [9,3,9], "block": "spruce_planks"}
```
`block` 可以是 `"air"`，用来挖空。

### hollow_box — 空心盒（四面墙 + 地板 + 天花板）
```json
{"type": "hollow_box", "from": [0,0,0], "to": [16,4,10], "block": "$wall",
 "floor": "cobblestone", "ceiling": "$wall", "corners": "spruce_log[axis=y]", "open": ["top"]}
```
| 字段 | 说明 |
|---|---|
| `block` | 墙体方块 |
| `floor` / `ceiling` | 底面 / 顶面方块；省略 = 同 `block`；`false` = 不要这一面 |
| `corners` | 四条竖棱用的方块（如原木柱） |
| `open` | 省略的面：`top` `bottom` `north` `south` `east` `west` |


### line — 直线
```json
{"type": "line", "from": [0,4,0], "to": [16,4,0], "block": "spruce_log[axis=x]"}
```
轴对齐时就是一排；非轴对齐按 3D 取整。

## 5. `rooms` 房间

```json
{"id": "living", "purpose": "living", "from": [1,1,1], "to": [8,3,9], "floor": "spruce_planks"}
```
| 字段 | 说明 |
|---|---|
| `id` | 唯一 |
| `purpose` | 任意字符串（如 `living`、`bedroom`），仅作标注 |
| `from`/`to` | **室内空气体积**（不含墙、地板、天花板） |
| `floor` | 可选；在 `from.y - 1` 层铺该房间的地板 |

## 6. `openings` 门窗

```json
{"type": "door", "pos": [4,1,0], "facing": "north", "block": "spruce_door", "hinge": "left", "double": false}
{"type": "window", "from": [6,2,0], "to": [7,2,0], "block": "glass_pane"}
{"type": "hole", "from": [9,1,2], "to": [9,2,3]}
```
- **door**：`pos` = 下半门位置（上半自动补全）。`facing` = 门所在墙的**朝外方向**（室内门：朝向你进门之前所在的一侧，比如走廊）。生成的门方块 `facing` = 朝内。`double: true` 在“面朝屋内的右手边”再放一扇，铰链镜像。
- **window**：挖开区域并填 `block`（默认 `glass_pane`），玻璃板自动连接到相邻墙/玻璃。
- **hole**：只挖空（门洞、拱口）。

## 7. `furniture` 家具

家具 = `prefabs/` 目录里的预制件文件。新项目中 `prefabs/` 为空，需要的家具自己做（7.2 节）；也可以不用家具，直接用 `blocks` 逐块摆。

### 7.1 在 spec 里放置

```json
{"prefab": "my_table", "pos": [7,1,2], "facing": "west", "mirror": false, "align": "corner",
 "replace": {"oak": "spruce"}, "room": "living"}
```
| 字段 | 说明 |
|---|---|
| `prefab` | 预制件名（预制件文件里的 `name`） |
| `facing` | 家具**正面**在世界中的朝向。预制件内部约定正面朝北（见 7.2），放置时整体旋转到 facing |
| `pos` | 默认（`align: "corner"`）：旋转后**占地包围盒的最小角**（x/y/z 都最小）。facing 为 east/west 时占地的 x、z 尺寸互换 |
| `align` | `"anchor"`：`pos` = 预制件锚点（`anchor`）的世界坐标，绕锚点旋转 |
| `mirror` | `true`/`"x"` 东西镜像，`"z"` 南北镜像（先镜像再旋转） |
| `replace` | 方块名子串替换，如换木种、换颜色；替换后仍需合法 |
| `room` | 可选，仅作标注 |

家具方块直接覆盖该位置已有的方块（墙、地板、门窗、别的家具都会被覆盖）。旋转/镜像时方块状态（facing、axis、rotation、hinge、楼梯和铁轨的 shape、箱子 type、连接属性等）自动同步变换。

### 7.2 预制件文件格式（`prefabs/<任意文件名>.json`）

```json
{
 "name": "my_table",
 "description": "说明文字（可选）",
 "tags": ["标签（可选）"],
 "size": [2, 1, 1],
 "anchor": [0, 0, 0],
 "replaces_shell": false,
 "blocks": [
  {"pos": [0, 0, 0], "to": [1, 0, 0], "state": "oak_slab[type=top]"}
 ]
}
```
| 字段 | 说明 |
|---|---|
| `name` | 唯一名字，spec 里用它引用（省略时用文件名） |
| `size` | 包围盒尺寸 [x, y, z]，所有方块必须在 `0 ≤ 坐标 < size` 内 |
| `anchor` | 锚点（局部坐标），默认 [0,0,0]；只在 `align: "anchor"` 时使用 |
| `blocks` | `{pos, state}` 或 `{pos, to, state}`（长方体填充）；后写覆盖先写；方块状态写法同第 2 节 |
| `replaces_shell` | 为 true 时，预制件里的 `air` 会把已有方块挖空；否则 `air` 被忽略 |
| `description` / `tags` | 仅作说明，不影响编译 |

局部坐标约定：x 东、y 上、z 南；**正面（使用者一侧）朝北（-z）**，背面在 z 最大一侧。
床、门等多格方块只写一半也行，编译时自动补全（补全后的格子也必须在 size 内）。
预制件文件有错（JSON 语法、方块非法、越界、重名）时，编译报 `E_PREFAB_FILE` 并跳过该文件。
新增或修改后可运行 `python tools/prefab_catalog.py` 更新 `docs/prefabs.md` 与缩略图 `docs/prefabs.png`。

## 8. `blocks` 兜底单方块

```json
{"pos": [3,3,-2], "state": "lantern[hanging=true]"}
{"pos": [10,1,-1], "to": [14,1,-1], "state": "oak_leaves[persistent=true]"}
```
无条件覆盖。

## 9. 编译流程与优先级

1. `shell`(0) → `rooms` 地板(1) → `openings`(2) → `furniture`(3) → `blocks`(4) 依次写入，后写覆盖先写。写什么得到什么。
2. **多格方块补全**：床（foot/head，`facing` 指向床头）、门与所有 `half=upper/lower` 的方块（高草、大型蕨、向日葵、丁香、玫瑰丛、牡丹、瓶子草、小型垂滴叶…）。只写一半即可；另一半的位置若已被同层或更晚写入的方块占用 → 报错并**移除这一半**，保证导出里没有半张床 / 半扇门。
3. **自动连接**：栅栏、玻璃板、铁栏杆、墙的 `north/east/south/west`（墙还有 `up` 与 low/tall）按邻居重新计算（你写的连接值会被覆盖）。
4. 全量状态复核（对照 blocks.json）。

## 10. 报错

格式：`[级别 代码] 来源JSON路径 @ [x, y, z]: 原因`。有 error 时不导出（`--force` 可强制）。

| 代码 | 级别 | 含义 |
|---|---|---|
| `E_STATE` | error | 方块名 / 属性 / 属性值非法（附合法值或相近方块名） |
| `E_SCHEMA` | error | 字段缺失或类型错误 |
| `E_PREFAB` | error | spec 引用了不存在的预制件（附相近名称） |
| `E_PREFAB_FILE` | error | 预制件文件本身有错（JSON、方块、越界、重名） |
| `E_MULTIBLOCK` | error | 床/门/双格植物的另一半放不下 |
| `E_INTERNAL` | error | 变换后状态非法（编译器缺陷） |
| `W_SCHEMA` / `W_VERSION` | warning | 未知字段 / 版本不一致 |

## 11. 输出

`out/<name>/`：`report.txt`、`report.json`、`layers.txt`（分层 ASCII + 图例）、`render/*.png`、`<name>.schem`、`<name>.nbt`、`<name>.mcfunction`、`datapack/`、`IMPORT.md`。
导出坐标平移到包围盒最小角；放置时**建筑西北角（x、z 最小）对齐玩家位置**，`ground_y` 层对齐脚下地表。
包围盒内地面层以上未定义的格子导出为空气（清场）；地面层及以下未定义的格子在 .nbt / .mcfunction 中不写（保留原地形），.schem 只能写空气，所以用 `//paste -a`。屋外花草放在 `ground_y + 1`，由原地形支撑。

---

## 示例 1：四坡屋顶单间（格式参考）

`examples/tiny_hut.json`

```json
{
 "name": "tiny_hut",
 "palette": {
  "wall": "oak_planks",
  "log": "oak_log"
 },
 "shell": [
  {
   "type": "hollow_box",
   "from": [
    0,
    0,
    0
   ],
   "to": [
    6,
    4,
    6
   ],
   "block": "$wall",
   "corners": "$log[axis=y]",
   "floor": "cobblestone"
  },
  {"type": "box", "from": [-1, 5, -1], "to": [-1, 5, -1], "block": "spruce_stairs[facing=south,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [0, 5, -1], "to": [6, 5, -1], "block": "spruce_stairs[facing=south]", "tag": "roof"},
  {"type": "box", "from": [7, 5, -1], "to": [7, 5, -1], "block": "spruce_stairs[facing=south,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [-1, 5, 0], "to": [-1, 5, 6], "block": "spruce_stairs[facing=east]", "tag": "roof"},
  {"type": "box", "from": [7, 5, 0], "to": [7, 5, 6], "block": "spruce_stairs[facing=west]", "tag": "roof"},
  {"type": "box", "from": [-1, 5, 7], "to": [-1, 5, 7], "block": "spruce_stairs[facing=north,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [0, 5, 7], "to": [6, 5, 7], "block": "spruce_stairs[facing=north]", "tag": "roof"},
  {"type": "box", "from": [7, 5, 7], "to": [7, 5, 7], "block": "spruce_stairs[facing=north,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [0, 6, 0], "to": [0, 6, 0], "block": "spruce_stairs[facing=south,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [1, 6, 0], "to": [5, 6, 0], "block": "spruce_stairs[facing=south]", "tag": "roof"},
  {"type": "box", "from": [6, 6, 0], "to": [6, 6, 0], "block": "spruce_stairs[facing=south,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [0, 6, 1], "to": [0, 6, 5], "block": "spruce_stairs[facing=east]", "tag": "roof"},
  {"type": "box", "from": [6, 6, 1], "to": [6, 6, 5], "block": "spruce_stairs[facing=west]", "tag": "roof"},
  {"type": "box", "from": [0, 6, 6], "to": [0, 6, 6], "block": "spruce_stairs[facing=north,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [1, 6, 6], "to": [5, 6, 6], "block": "spruce_stairs[facing=north]", "tag": "roof"},
  {"type": "box", "from": [6, 6, 6], "to": [6, 6, 6], "block": "spruce_stairs[facing=north,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [1, 7, 1], "to": [1, 7, 1], "block": "spruce_stairs[facing=south,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [2, 7, 1], "to": [4, 7, 1], "block": "spruce_stairs[facing=south]", "tag": "roof"},
  {"type": "box", "from": [5, 7, 1], "to": [5, 7, 1], "block": "spruce_stairs[facing=south,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [1, 7, 2], "to": [1, 7, 4], "block": "spruce_stairs[facing=east]", "tag": "roof"},
  {"type": "box", "from": [5, 7, 2], "to": [5, 7, 4], "block": "spruce_stairs[facing=west]", "tag": "roof"},
  {"type": "box", "from": [1, 7, 5], "to": [1, 7, 5], "block": "spruce_stairs[facing=north,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [2, 7, 5], "to": [4, 7, 5], "block": "spruce_stairs[facing=north]", "tag": "roof"},
  {"type": "box", "from": [5, 7, 5], "to": [5, 7, 5], "block": "spruce_stairs[facing=north,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [2, 8, 2], "to": [2, 8, 2], "block": "spruce_stairs[facing=south,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [3, 8, 2], "to": [3, 8, 2], "block": "spruce_stairs[facing=south]", "tag": "roof"},
  {"type": "box", "from": [4, 8, 2], "to": [4, 8, 2], "block": "spruce_stairs[facing=south,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [2, 8, 3], "to": [2, 8, 3], "block": "spruce_stairs[facing=east]", "tag": "roof"},
  {"type": "box", "from": [4, 8, 3], "to": [4, 8, 3], "block": "spruce_stairs[facing=west]", "tag": "roof"},
  {"type": "box", "from": [2, 8, 4], "to": [2, 8, 4], "block": "spruce_stairs[facing=north,shape=outer_right]", "tag": "roof"},
  {"type": "box", "from": [3, 8, 4], "to": [3, 8, 4], "block": "spruce_stairs[facing=north]", "tag": "roof"},
  {"type": "box", "from": [4, 8, 4], "to": [4, 8, 4], "block": "spruce_stairs[facing=north,shape=outer_left]", "tag": "roof"},
  {"type": "box", "from": [3, 9, 3], "to": [3, 9, 3], "block": "spruce_slab[type=bottom]", "tag": "roof"}
 ],
 "rooms": [
  {
   "id": "main",
   "purpose": "bedroom",
   "from": [
    1,
    1,
    1
   ],
   "to": [
    5,
    3,
    5
   ]
  }
 ],
 "openings": [
  {
   "type": "door",
   "pos": [
    3,
    1,
    0
   ],
   "facing": "north",
   "block": "oak_door"
  },
  {
   "type": "window",
   "from": [
    0,
    2,
    2
   ],
   "to": [
    0,
    2,
    4
   ]
  }
 ],
 "blocks": [
  {
   "pos": [
    4,
    1,
    4
   ],
   "state": "red_bed[facing=south,part=foot]"
  },
  {
   "pos": [
    3,
    3,
    3
   ],
   "state": "lantern[hanging=true]"
  }
 ]
}
```

## 示例 2：平顶 + 女儿墙、双开门、别名、换色玻璃（格式参考）

`examples/stone_cottage.json`

```json
{
 "name": "stone_cottage",
 "description": "单层石屋：平顶带石砖墙女儿墙，东侧双开门，换材质的窗户。",
 "mc_version": "26.2",
 "ground_y": 0,
 "palette": {
  "wall": "stone_bricks",
  "trim": "polished_andesite"
 },
 "shell": [
  {
   "type": "hollow_box",
   "from": [
    0,
    0,
    0
   ],
   "to": [
    10,
    5,
    8
   ],
   "block": "$wall",
   "floor": "$trim",
   "open": [
    "top"
   ],
   "corners": "$trim"
  },
  {"type": "box", "from": [-1, 5, -1], "to": [11, 5, 9], "block": "$wall", "tag": "roof"},
  {"type": "box", "from": [-1, 6, -1], "to": [11, 6, -1], "block": "stone_brick_wall", "tag": "roof"},
  {"type": "box", "from": [-1, 6, 0], "to": [-1, 6, 9], "block": "stone_brick_wall", "tag": "roof"},
  {"type": "box", "from": [11, 6, 0], "to": [11, 6, 9], "block": "stone_brick_wall", "tag": "roof"},
  {"type": "box", "from": [0, 6, 9], "to": [10, 6, 9], "block": "stone_brick_wall", "tag": "roof"}
 ],
 "rooms": [
  {
   "id": "hall",
   "purpose": "living",
   "from": [
    1,
    1,
    1
   ],
   "to": [
    9,
    4,
    7
   ],
   "floor": "oak_planks"
  }
 ],
 "openings": [
  {
   "type": "door",
   "pos": [
    10,
    1,
    5
   ],
   "facing": "east",
   "block": "dark_oak_door",
   "double": true
  },
  {
   "type": "window",
   "from": [
    0,
    2,
    5
   ],
   "to": [
    0,
    3,
    6
   ]
  },
  {
   "type": "window",
   "from": [
    3,
    2,
    8
   ],
   "to": [
    7,
    3,
    8
   ],
   "block": "white_stained_glass_pane"
  }
 ],
 "blocks": [
  {
   "pos": [
    -1,
    6,
    -1
   ],
   "state": "lantern"
  },
  {
   "pos": [
    11,
    6,
    9
   ],
   "state": "lantern"
  },
  {
   "pos": [
    11,
    3,
    3
   ],
   "state": "wall_torch[facing=east]"
  },
  {
   "pos": [
    11,
    3,
    6
   ],
   "state": "wall_torch[facing=east]"
  }
 ]
}
```
