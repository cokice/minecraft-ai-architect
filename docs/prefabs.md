# 家具预制件目录

目前没有家具。在 `prefabs/` 新增家具文件（格式见 `docs/spec.md` 第 7 节）后重新运行 `python tools/prefab_catalog.py`。

约定：局部坐标 x 东 / y 上 / z 南；**正面（使用者一侧）朝北**，背面在 z 最大一侧。
放置时 `facing` = 正面朝向；默认 `pos` = 旋转后占地盒最小角；`"align": "anchor"` 时 `pos` = 锚点。
facing 为 east/west 时占地的 x、z 尺寸互换。
