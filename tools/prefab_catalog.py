"""生成预制件目录：docs/prefabs.md（尺寸/标签/锚点/说明）+ docs/prefabs.png（每件的等轴缩略图，朝北摆放）。

新增或修改 prefabs/*.json 后重新运行：python tools/prefab_catalog.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw  # noqa: E402

from mcgen.blockdata import registry  # noqa: E402
from mcgen.compiler import compile_spec  # noqa: E402
from mcgen.prefab import load_library  # noqa: E402
from mcgen.render import _font, combine, render_iso  # noqa: E402


def main():
    reg = registry()
    lib = load_library(reg)
    by_tag: dict[str, list[str]] = {}
    for name, p in lib.items():
        for t in p.tags:
            by_tag.setdefault(t, []).append(name)
    lines = [
        "# 家具预制件目录", "",
        (f"共 {len(lib)} 件。缩略图见 `docs/prefabs.png`（均为 facing=north 摆放，从西北方看，即看到正面）。"
         if lib else "目前没有家具。在 `prefabs/` 新增家具文件（格式见 `docs/spec.md` 第 7 节）后重新运行 `python tools/prefab_catalog.py`。"), "",
        "约定：局部坐标 x 东 / y 上 / z 南；**正面（使用者一侧）朝北**，背面在 z 最大一侧。",
        "放置时 `facing` = 正面朝向；默认 `pos` = 旋转后占地盒最小角；`\"align\": \"anchor\"` 时 `pos` = 锚点。",
        "facing 为 east/west 时占地的 x、z 尺寸互换。", "",
    ]
    if lib:
        lines += ["| 名称 | 尺寸 x×y×z | 锚点 | 标签 | 说明 |", "|---|---|---|---|---|"]
    for name, p in sorted(lib.items()):
        sx, sy, sz = p.size
        extra = "；可覆盖外壳(replaces_shell)" if p.replaces_shell else ""
        note = p.meta.get("notes")
        lines.append(f"| `{name}` | {sx}×{sy}×{sz} | {list(p.anchor)} | {', '.join(p.tags)} | "
                     f"{p.description}{extra}{'；' + note if note else ''} |")
    if by_tag:
        lines += ["", "## 按标签", ""]
    for t, names in sorted(by_tag.items()):
        lines.append(f"- **{t}**: {', '.join(f'`{n}`' for n in sorted(names))}")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "prefabs.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    png = ROOT / "docs" / "prefabs.png"
    if not lib:
        if png.exists():
            png.unlink()
        print("prefabs/ 为空：docs/prefabs.md 已更新，未生成缩略图")
        return
    tiles = []
    for name, p in sorted(lib.items()):
        res = compile_spec({"furniture": [{"prefab": name, "pos": [0, 0, 0]}]}, reg, lib)  # 补全 + 自动连接
        cells = {pos: c.state for pos, c in res.grid.items()}
        im = render_iso(cells, reg, 2, scale=16)  # 从西北看，正面朝向观察者
        tile = Image.new("RGB", (220, 190), (238, 240, 244))
        im.thumbnail((210, 150))
        tile.paste(im, ((220 - im.width) // 2, 34 + (150 - im.height) // 2))
        d = ImageDraw.Draw(tile)
        d.text((6, 4), name, fill=(20, 20, 20), font=_font(13))
        d.text((6, 19), f"{p.size[0]}x{p.size[1]}x{p.size[2]}  front=N, seen from NW", fill=(110, 110, 110), font=_font(11))
        tiles.append(tile)
    combine(tiles, cols=6, gap=4).save(ROOT / "docs" / "prefabs.png")
    print(f"写出 docs/prefabs.md 与 docs/prefabs.png（{len(lib)} 件）")


if __name__ == "__main__":
    main()
