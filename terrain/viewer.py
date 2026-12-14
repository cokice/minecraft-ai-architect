"""生成单文件离线图册。相同投影的图像按像素比较。"""

import base64
import html
import json
from pathlib import Path


def make_viewer(out, name, layout, report):
    def image(file):
        return "data:image/png;base64," + base64.b64encode((out / file).read_bytes()).decode()

    pairs = []
    for rot in layout.get("views", [2]):
        pairs.append(
            [
                ("东南", "东北", "西北", "西南")[rot] + "视角",
                image(f"before_{rot}.png"),
                image(f"after_{rot}.png"),
            ]
        )
    for axis, val, _, _ in layout.get("sections", []):
        pairs.append(
            [
                f"{axis.upper()} = {val} 剖面",
                image(f"{axis}_{val}_before.png"),
                image(f"{axis}_{val}_after.png"),
            ]
        )
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    data = dict(
        pairs=pairs,
        changes=report["changed"],
        added=report["added"],
        replaced=report["replaced"],
        carved=report["carved"],
        routes=report["walk_steps"],
        start=report["start"],
        origin=report["patch"]["origin"],
        name=name,
        note=layout.get("note", ""),
        title=layout.get("title", name),
    )
    text = template.replace("@@TITLE@@", html.escape(data["title"]))
    text = text.replace("@@DATA@@", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
    (out / "index.html").write_text(text, encoding="utf-8")
