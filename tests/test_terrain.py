"""地形读取、诊断和 NBT 往返，不依赖用户存档。"""

import io
import json
import zlib

import nbtlib as nb
import numpy as np
import pytest

from mcgen.blockdata import AIR, registry
from mcgen.compiler import compile_spec
from terrain import Site, player_center, scan
from terrain.__main__ import main, verify_world
from terrain.plan import Plan, read_patch, routes
from terrain.site import Y0, unpack


def test_unpack_signed_long_and_padding():
    # 5 bit 索引，每个 long 只放 12 个。填充 bit 故意设成 1。
    assert unpack([-1, 12], 13, 32, 4).tolist() == [31] * 12 + [12]
    assert unpack(None, 4, 1, 4).tolist() == [0] * 4
    assert unpack([0, 0], 64, 3, 1).tolist() == [0] * 64
    assert unpack([1 << 8], 10, 2, 1).tolist() == [0] * 8 + [1, 0]
    with pytest.raises(ValueError, match="越界"):
        unpack([7], 1, 3, 1)
    with pytest.raises(ValueError, match="长度"):
        unpack([12], 13, 32, 4)


def synthetic_world(world):
    def save(root, path):
        path.parent.mkdir(exist_ok=True, parents=True)
        nb.File(root, gzipped=True).save(str(path))

    version = nb.Int(registry().data_version)
    save({"Data": nb.Compound({"DataVersion": version})}, world / "level.dat")
    save(
        {
            "Pos": nb.List[nb.Double]([nb.Double(-0.3), nb.Double(12), nb.Double(-0.2)]),
            "Dimension": nb.String("minecraft:overworld"),
        },
        world / "players/data/demo.dat",
    )
    folder = world / "dimensions/minecraft/overworld/region"
    folder.mkdir(parents=True)
    for cx, cz in [(-1, -1), (0, -1), (-1, 0), (0, 0)]:
        sections = nb.List[nb.Compound]()
        for y in range(-4, 20):
            b = nb.Compound(palette=nb.List[nb.Compound]([nb.Compound(Name=nb.String("minecraft:air"))]))
            if y == 0:
                b["palette"].append(nb.Compound(Name=nb.String("minecraft:stone")))
                longs = np.zeros(256, dtype=np.int64)
                longs[3 * 16 + 15] = 1 << 60  # x=15, y=3, z=15
                b["data"] = nb.LongArray(longs)
            sections.append(
                nb.Compound(
                    Y=nb.Byte(y),
                    block_states=b,
                    biomes=nb.Compound(palette=nb.List[nb.String]([nb.String("minecraft:plains")])),
                )
            )
        root = nb.File(
            dict(
                xPos=nb.Int(cx),
                zPos=nb.Int(cz),
                yPos=nb.Int(-4),
                sections=sections,
                Status=nb.String("minecraft:full"),
                DataVersion=version,
                block_entities=nb.List[nb.Compound](),
            )
        )
        stream = io.BytesIO()
        root.write(stream)
        data = b"\x02" + zlib.compress(stream.getvalue())
        pos = (cx % 32 + 32 * (cz % 32)) * 4
        header = bytearray(8192)
        header[pos : pos + 4] = bytes([0, 0, 2, 1])
        record = len(data).to_bytes(4, "big") + data
        (folder / f"r.{cx}.{cz}.mca").write_bytes(header + record.ljust(4096, b"\0"))


def test_scan_across_four_regions(tmp_path):
    world = tmp_path / "world"
    synthetic_world(world)
    assert player_center(world) == (-1, -1)
    initial = {p: p.read_bytes() for p in world.rglob("*") if p.is_file()}
    site = scan(world, radius=1)
    assert site.block(-1, 3, -1).short == "stone"
    assert site.biome(0, 319, 0) == "minecraft:plains"
    assert site.block(0, 3, 0).is_air
    assert site.slice("x", -1)[3 - Y0, 1] == site.palette.index(registry().parse("stone"))
    assert site.slice("z", -1).shape == (384, 3)
    assert site.slice("y", 3).shape == (3, 3)
    assert site.region((-2, 0, -2), (0, 1, 0)).shape == (2, 3, 3)
    assert site.column(-1, -1)[3 - Y0].short == "stone"
    with pytest.raises(ValueError, match="超出"):
        site.block(-3, 3, -1)
    with pytest.raises(ValueError, match="尚未生成"):
        scan(world, (-20, -1), 0)
    path = tmp_path / "site.npz"
    site.save(path)
    assert Site.load(path).digest() == site.digest()
    assert initial == {p: p.read_bytes() for p in world.rglob("*") if p.is_file()}


def ground():
    ids = np.zeros((384, 9, 9), dtype=np.uint16)
    ids[60 - Y0] = 1
    return Site(
        "demo",
        -4,
        -4,
        ids,
        (AIR, registry().parse("stone")),
        np.zeros((96, 9, 9), dtype=np.uint16),
        ("minecraft:plains",),
        frozenset(),
    )


def result(items, rooms=None):
    return compile_spec(
        dict(blocks=[dict(pos=list(p), state=state, tag=tag) for p, state, tag in items], rooms=rooms or []),
        registry(),
        {},
    )


def test_separate_ground_canopy_water():
    site = ground().overlay(
        {
            (0, 61, 0): registry().parse("water"),
            (0, 62, 0): registry().parse("seagrass"),
            (0, 65, 0): registry().parse("oak_leaves"),
            (1, 61, 0): registry().parse("short_grass"),
        }
    )
    assert site.ground_y(0, 0) == 60
    assert site.heightmap(0, 0, 1, 0, "water").tolist() == [[62, Y0 - 1]]
    assert site.heightmap(0, 0, 1, 0, "canopy").tolist() == [[65, Y0 - 1]]
    assert site.ground_y(1, 0) == 60
    assert site.heightmap(0, 0, 1, 0, "top").tolist() == [[65, 61]]


def test_sparse_placement_and_restore_leave_holes_untouched(tmp_path):
    site = ground().overlay({(0, 61, 0): registry().parse("dirt")})
    before = site.digest()
    r = result(
        [((-2, 0, 0), "air", "shell"), ((2, 1, 0), "spruce_log", "footing"), ((0, 0, 0), "stone", "shell")]
    )
    plan = Plan(site, r, (0, 60, 0))
    assert plan.merged.block(0, 61, 0).short == "dirt"
    assert plan.summary()["changed"] == 2
    info = plan.export(tmp_path)
    assert info["origin"] == (-2, 60, 0)
    edits = read_patch(tmp_path / "build.nbt", info["origin"])
    assert set(edits) == {(-2, 60, 0), (2, 61, 0)}
    restored = site.overlay(edits).overlay(read_patch(tmp_path / "restore.nbt", info["origin"]))
    assert np.array_equal(restored.ids, site.ids)
    assert site.digest() == before
    with pytest.raises(FileExistsError):
        plan.export(tmp_path)


def test_unsafe_edits_block_export(tmp_path):
    site = ground().overlay(
        {
            (0, 61, 0): registry().parse("water"),
            (1, 61, 0): registry().parse("sand"),
            (2, 61, 0): registry().parse("tall_grass[half=lower]"),
            (2, 62, 0): registry().parse("tall_grass[half=upper]"),
            (-1, 61, 0): registry().parse("oak_log"),
            (-2, 61, 0): registry().parse("chest"),
        }
    )
    site.protected = frozenset({(-2, 61, 0)})
    r = result(
        [
            ((0, 0, 0), "air", "shell"),
            ((1, 0, 0), "air", "shell"),
            ((2, 1, 0), "air", "shell"),
            ((3, 2, 0), "spruce_log", "footing"),
            ((-1, 1, 0), "air", "shell"),
            ((-2, 1, 0), "air", "shell"),
        ],
        [{"id": "cellar", "from": [0, 1, 0], "to": [1, 2, 0]}],
    )
    plan = Plan(site, r, (0, 60, 0))
    assert {
        "unsupported",
        "liquid_edge",
        "partial_multiblock",
        "protected",
        "tree",
        "uncleared_room",
        "falling_block",
    } <= {key for key, _ in plan.issues}
    with pytest.raises(ValueError):
        plan.export(tmp_path)
    assert not list(tmp_path.glob("*.nbt"))
    with pytest.raises(ValueError, match="超出"):
        Plan(site, r, (4, 60, 0))


def test_stairs_and_door_clearance():
    site = ground()
    st = registry().parse
    steps = site.overlay({(1, 61, 0): st("spruce_stairs[facing=east]"), (2, 61, 0): st("stone")})
    assert routes(steps, (0, 61, 0))[(2, 62, 0)] == 2
    blocked = steps.overlay({(0, 63, 0): st("stone")})
    assert (2, 62, 0) not in routes(blocked, (0, 61, 0))
    r = result([((0, 1, 0), "spruce_door[facing=east]", "door"), ((1, 1, 0), "stone", "shell")])
    p = Plan(site, r, (0, 60, 0), (-1, 1, 0), {"target": (1, 1, 0)})
    assert {"blocked_door", "unreachable:target"} <= {key for key, _ in p.issues}


def test_world_drift_and_player_selection(tmp_path):
    world = tmp_path / "save"
    synthetic_world(world)
    s = scan(world, radius=1)
    verify_world(s, world)
    with pytest.raises(ValueError, match="不一致"):
        verify_world(s.overlay({(-1, 3, -1): AIR}), world)
    (world / "players/data/other.dat").touch()
    with pytest.raises(ValueError, match="唯一玩家"):
        player_center(world)
    assert scan(world, (-1, -1), radius=1).digest() == s.digest()


def test_cli_overlay_and_single_html(tmp_path):
    snapshot = tmp_path / "site.npz"
    ground().save(snapshot)
    spec = tmp_path / "spec.json"
    spec.write_text(
        json.dumps({"name": "test", "blocks": [{"pos": [1, 1, 0], "state": "oak_log"}]}), encoding="utf-8"
    )
    layout = tmp_path / "layout.json"
    layout.write_text(
        json.dumps({"origin": [0, 60, 0], "sections": [["z", 0, 57, 63]], "title": "</script>"}),
        encoding="utf-8",
    )
    out = tmp_path / "case"
    args = ["plan", str(snapshot), str(spec), str(layout), "--out", str(out)]
    main(args)
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["patch"]["origin"] == [1, 61, 0] and report["changed"] == 1
    doc = (out / "index.html").read_text(encoding="utf-8")
    assert doc.count("data:image/png;base64,") == 4 and doc.count("</script>") == 1
    with pytest.raises(ValueError, match="非空"):
        main(args)
