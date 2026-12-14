"""python -m terrain --help"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from . import Site, scan
from .plan import Plan, compile_file
from .site import Y0, Y1
from .views import chart, iso, section
from .viewer import make_viewer


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def inspect_column(site, x, z):
    y = site.ground_y(x, z)
    _, k, i = site.index(x, y, z)
    levels = {key: int(a[k, i]) if a[k, i] >= Y0 else None for key, a in site.levels.items()}
    return dict(x=x, z=z, biome=site.biome(x, y, z), material=str(site.block(x, y, z)), **levels)


def survey(site, out):
    if out.exists() and any(out.iterdir()):
        raise ValueError("扫描目录非空，请使用新的 --out 目录")
    out.mkdir(parents=True, exist_ok=True)
    site.save(out / "site.npz")
    with (out / "columns.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x", "z", "ground_y", "material", "water_y", "tree_y", "top_y", "lava_y", "biome"])
        for z in range(site.z0, site.z1 + 1):
            for x in range(site.x0, site.x1 + 1):
                if site.levels["ground"][z - site.z0, x - site.x0] < Y0:
                    writer.writerow([x, z, None, None, None, None, None, None, None])
                    continue
                c = inspect_column(site, x, z)
                writer.writerow(
                    [
                        x,
                        z,
                        c["ground"],
                        c["material"],
                        c["water"],
                        c["canopy"],
                        c["top"],
                        c["lava"],
                        c["biome"],
                    ]
                )
    metadata = site.metadata()
    metadata.pop("palette")
    metadata["sha256"] = site.digest()
    write_json(out / "metadata.json", metadata)
    chart(site).save(out / "terrain.png")
    iso(site).save(out / "before.png")
    print(f"{site.world}  {metadata['lo']} .. {metadata['hi']}  {out / 'site.npz'}")


def verify_world(site, world):
    radius = (site.x1 - site.x0) // 2
    fresh = scan(world, (site.x0 + radius, site.z0 + radius), radius)
    if fresh.digest() != site.digest():
        raise ValueError("存档与快照不一致，请重新扫描并检查差异")


def build(site, spec, layout, out):
    result = compile_file(spec)
    plan = Plan(site, result, layout["origin"], layout.get("start"), layout.get("goals"))
    if any(type(rot) is not int or rot not in range(4) for rot in layout.get("views", [])):
        raise ValueError("视角序号应为 0 至 3")
    # 每次使用独立的导出目录，避免拿旧的、已失效的 NBT 放置。
    if out.exists() and any(out.iterdir()):
        raise ValueError("输出目录非空，请使用新的 --out 目录")
    out.mkdir(parents=True, exist_ok=True)
    info = plan.summary()
    write_json(out / "report.json", info)
    write_json(out / "layout.json", layout)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    chart(site, plan.after).save(out / "footprint.png")
    with (out / "changes.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x", "y", "z", "before", "after", "source"])
        for p in sorted(plan.after):
            writer.writerow([*p, plan.before[p].full(), plan.after[p].full(), plan.cells[p].source])
    for axis, value, bottom, top in layout.get("sections", []):
        for label, view in [("before", site), ("after", plan.merged)]:
            section(view, axis, value, bottom, top, plan.after if label == "after" else None).save(
                out / f"{axis}_{value}_{label}.png"
            )
    bounds = layout.get("bounds", [site.x0, site.z0, site.x1, site.z1])
    land = site.heightmap(*bounds)
    frame = (
        max(
            Y0,
            min(
                int(np.percentile(land[land >= Y0], 5)) - 3 if (land >= Y0).any() else Y0,
                min(p[1] for p in plan.cells) - 1,
            ),
        ),
        max(int(view.heightmap(*bounds, "top").max()) for view in (site, plan.merged)),
    )
    for rot in layout.get("views", [2]):
        for label, view in [("before", site), ("after", plan.merged)]:
            iso(view, rot=rot, scale=19, bounds=bounds, frame=frame).save(out / f"{label}_{rot}.png")
    if plan.issues:
        raise ValueError(f"发现 {len(plan.issues)} 处冲突，已生成诊断图，未导出放置文件")
    patch = plan.export(out)
    info["patch"] = patch
    write_json(out / "report.json", info)
    if layout.get("views", [2]):
        make_viewer(out, result.name, layout, info)
    print(f"NBT 原点 {patch['origin']}，逐格回读及反向还原通过")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Minecraft 26.2 主世界地形快照与原址建筑")
    commands = ap.add_subparsers(dest="mode", required=True)
    get = commands.add_parser("scan", help="只读扫描关闭的单人存档，默认以玩家为中心")
    get.add_argument("world", type=Path)
    get.add_argument("--center", nargs=2, type=int, metavar=("X", "Z"))
    get.add_argument("--radius", type=int, default=32)
    get.add_argument("--out", type=Path, required=True)
    ask = commands.add_parser("query", help="查询世界坐标")
    ask.add_argument("snapshot", type=Path)
    group = ask.add_mutually_exclusive_group(required=True)
    group.add_argument("--column", nargs=2, type=int, metavar=("X", "Z"))
    group.add_argument("--block", nargs=3, type=int, metavar=("X", "Y", "Z"))
    group.add_argument("--heightmap", nargs=4, type=int, metavar=("X1", "Z1", "X2", "Z2"))
    ask.add_argument("--kind", choices=("top", "ground", "canopy", "water", "lava"), default="ground")
    cut = commands.add_parser("section", help="导出竖直剖面")
    cut.add_argument("snapshot", type=Path)
    cut.add_argument("axis", choices=("x", "z"))
    cut.add_argument("value", type=int)
    cut.add_argument("--y", type=int, nargs=2, default=(Y0, Y1))
    cut.add_argument("--out", type=Path, required=True)
    place = commands.add_parser("plan", help="编译、叠加、检查并生成精确 NBT 和还原 NBT")
    place.add_argument("snapshot", type=Path)
    place.add_argument("spec", type=Path)
    place.add_argument("layout", type=Path)
    place.add_argument("--out", type=Path, required=True)
    place.add_argument("--world", type=Path, help="导出前复查存档与快照一致")
    check = commands.add_parser("check", help="核对快照与新扫描是否匹配")
    check.add_argument("snapshot", type=Path)
    check.add_argument("world", type=Path)
    args = ap.parse_args(argv)
    if args.mode == "scan":
        survey(scan(args.world, args.center, args.radius), args.out)
        return
    site = Site.load(args.snapshot)
    if args.mode == "query":
        if args.column:
            print(json.dumps(inspect_column(site, *args.column), ensure_ascii=False))
        elif args.block:
            print(site.block(*args.block).full())
        else:
            print(np.array2string(site.heightmap(*args.heightmap, args.kind), threshold=sys.maxsize))
    elif args.mode == "section":
        section(site, args.axis, args.value, *args.y).save(args.out)
    elif args.mode == "check":
        verify_world(site, args.world)
        print("存档与快照一致", site.digest())
    elif args.mode == "plan":
        if args.world:
            verify_world(site, args.world)
        build(site, args.spec, json.loads(args.layout.read_text(encoding="utf-8")), args.out)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"terrain: {e}")
