"""Run a complete terrain preview on a synthetic hillside, without a world save."""

import argparse
from pathlib import Path

import numpy as np

from mcgen.blockdata import AIR, registry
from terrain import Site
from terrain.__main__ import build, survey
from terrain.site import Y0, Y1

ROOT = Path(__file__).resolve().parents[1]


def hillside():
    """A level plot by a stream. The north-facing door opens onto the path."""
    size = 29
    parse = registry().parse
    names = ("stone", "dirt", "grass_block", "water", "gravel", "oak_log", "oak_leaves[persistent=true]")
    palette = (AIR, *(parse(name) for name in names))
    ids = np.zeros((Y1 - Y0 + 1, size, size), dtype=np.uint16)
    for z in range(size):
        for x in range(size):
            river = abs(x - (4 + z // 10))
            ridge = max(0, (x + z // 3 - 25) // 2, (z - 18) // 3)
            ground = 64 + ridge - max(0, 3 - river)
            top = ground - Y0
            ids[:top - 2, z, x] = 1
            ids[top - 2:top, z, x] = 2
            ids[top, z, x] = 5 if river <= 2 or (x == 14 and z < 11) else 3
            ids[top + 1:64 - Y0, z, x] = 4

    for x, z in ((2, 6), (8, 4), (21, 5), (23, 17), (12, 24), (23, 25)):
        foot = int(np.flatnonzero(ids[:, z, x])[-1]) + 1
        ids[foot + 3:foot + 5, z - 2:z + 3, x - 2:x + 3] = 7
        ids[foot + 5:foot + 6, z - 1:z + 2, x - 1:x + 2] = 7
        ids[foot:foot + 5, z, x] = 6
    biomes = np.zeros((ids.shape[0] // 4, size, size), dtype=np.uint16)
    return Site("synthetic", 0, 0, ids, palette, biomes, ("minecraft:plains",), frozenset())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "out/terrain_demo")
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        parser.error("Output directory is not empty. Choose a new --out directory.")
    site = hillside()
    survey(site, args.out / "scan")
    layout = {
        "title": "溪岸木屋",
        "note": "沿碎石路从北门进屋。此处地形完全由示例构造，未读取游戏存档。",
        "origin": [11, 64, 11],
        "start": [3, 1, -4],
        "goals": {"门厅": [3, 1, 1], "床边": [3, 1, 4]},
        "views": [2, 1],
        "sections": [["x", 14, 58, 75]],
    }
    build(site, ROOT / "examples/tiny_hut.json", layout, args.out / "plan")
    print((args.out / "plan/index.html").resolve())


if __name__ == "__main__":
    main()
