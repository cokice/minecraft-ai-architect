"""编译器：校验报错、优先级、检查项、外壳原语、导出回读。"""
import json
from pathlib import Path

import nbtlib
import pytest

from mcgen.blockdata import registry
from mcgen.compiler import compile_spec
from mcgen.export import write_nbt, write_schem
from mcgen.prefab import load_library
from mcgen.verify import verify_nbt, verify_schem

REG = registry()
LIB = load_library(REG, Path(__file__).parent / "fixtures" / "prefabs")  # 测试用物件，默认家具目录为空


def build(**spec):
    return compile_spec(spec, REG, LIB)


def codes(res):
    return [i.code for i in res.issues]


# ---------------------------------------------------------------- 校验报错
def test_unknown_block_reports_position_and_suggestion():
    res = build(blocks=[{"pos": [1, 2, 3], "state": "oak_stair[facing=east]"}])
    e = res.errors[0]
    assert e.code == "E_STATE" and e.pos == (1, 2, 3) and e.source == "blocks[0]"
    assert "oak_stairs" in e.msg  # 给出建议


def test_illegal_property_value_lists_legal_values():
    res = build(blocks=[{"pos": [0, 0, 0], "state": "oak_stairs[facing=up]"}])
    assert "north" in res.errors[0].msg and "facing=up" in res.errors[0].msg


def test_unknown_property():
    res = build(blocks=[{"pos": [0, 0, 0], "state": "stone[axis=x]"}])
    assert res.errors and "没有任何属性" in res.errors[0].msg


def test_renamed_block_chain():
    res = build(blocks=[{"pos": [0, 0, 0], "state": "chain[axis=y]"}])
    assert "iron_chain" in res.errors[0].msg


def test_palette_alias():
    res = build(palette={"log": "spruce_log"}, blocks=[{"pos": [0, 0, 0], "state": "$log[axis=x]"}])
    assert not res.errors
    assert res.grid[(0, 0, 0)].state.get("axis") == "x"


def test_unknown_prefab_suggestion():
    res = build(furniture=[{"prefab": "t_barel", "pos": [0, 0, 0]}])
    assert res.errors[0].code == "E_PREFAB" and "t_barrel" in res.errors[0].msg


def test_errors_not_silently_dropped():
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [2, 0, 0], "block": "notablock"}])
    assert len(res.errors) == 3 and {e.pos for e in res.errors} == {(0, 0, 0), (1, 0, 0), (2, 0, 0)}


# ---------------------------------------------------------------- 优先级
def test_priority_blocks_override_everything():
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [0, 0, 0], "block": "stone"}],
                blocks=[{"pos": [0, 0, 0], "state": "gold_block"}])
    assert res.grid[(0, 0, 0)].state.short == "gold_block"


def test_furniture_overwrites_wall_as_written():
    """写什么得到什么，家具覆盖墙，不报错。"""
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [0, 2, 4], "block": "stone"}],
                furniture=[{"prefab": "t_barrel", "pos": [0, 0, 1]}])
    assert not res.errors
    assert res.grid[(0, 0, 1)].state.short == "barrel"


def test_later_furniture_overwrites_earlier():
    res = build(furniture=[{"prefab": "t_barrel", "pos": [0, 0, 0]}, {"prefab": "t_pot", "pos": [0, 0, 0]}])
    assert not res.errors
    assert res.grid[(0, 0, 0)].state.short == "potted_flowering_azalea_bush"


def test_window_carves_and_panes_connect():
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [4, 3, 0], "block": "oak_planks"}],
                openings=[{"type": "window", "from": [1, 1, 0], "to": [3, 2, 0]}])
    mid = res.grid[(2, 1, 0)].state
    assert mid.short == "glass_pane"
    assert mid.get("east") == "true" and mid.get("west") == "true" and mid.get("north") == "false"
    edge = res.grid[(1, 1, 0)].state
    assert edge.get("west") == "true"  # 连到墙


def test_fence_connections():
    res = build(blocks=[{"pos": [0, 0, 0], "to": [2, 0, 0], "state": "oak_fence"},
                        {"pos": [1, 0, 1], "state": "stone"}])
    c = res.grid[(1, 0, 0)].state
    assert (c.get("east"), c.get("west"), c.get("south"), c.get("north")) == ("true", "true", "true", "false")


# ---------------------------------------------------------------- 外壳
@pytest.mark.parametrize("style", ["gable", "hip", "flat"])
def test_removed_roof_primitive_is_rejected(style):
    spec = {"shell": [{"type": "roof", "style": style, "from": [0, 4, 0], "to": [6, 4, 6],
                       "material": "spruce"}]}
    res = build(**spec)
    assert codes(res) == ["E_SCHEMA"]
    assert res.errors[0].source == "shell[0] roof"
    assert not res.grid


def test_schema_rejects_removed_roof_primitive():
    jsonschema = pytest.importorskip("jsonschema")
    path = Path(__file__).resolve().parents[1] / "docs" / "spec.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"shell": [{"type": "roof", "from": [0, 0, 0], "to": [2, 0, 2],
                                        "material": "oak"}]}, schema)


@pytest.mark.parametrize("primitive", ["box", "hollow_box", "line"])
def test_roof_tag_keeps_explicit_geometry_and_opening_priority(primitive):
    res = build(shell=[{"type": primitive, "from": [0, 4, 0], "to": [2, 4, 0],
                        "block": "spruce_stairs[facing=east]", "tag": "roof"}],
                openings=[{"type": "window", "from": [1, 4, 0], "to": [1, 4, 0], "block": "glass"}])
    assert not res.issues
    assert set(res.grid) == {(0, 4, 0), (1, 4, 0), (2, 4, 0)}
    for x in (0, 2):
        cell = res.grid[x, 4, 0]
        assert cell.tag == "roof" and cell.state == REG.parse("spruce_stairs[facing=east]")
    assert res.grid[1, 4, 0].tag == "window"
    assert res.grid[1, 4, 0].state.short == "glass"


def _room_box(furniture=()):
    return build(
        shell=[{"type": "hollow_box", "from": [0, 0, 0], "to": [6, 4, 6], "block": "stone"}],
        rooms=[{"id": "r", "purpose": "living", "from": [1, 1, 1], "to": [5, 3, 5]}],
        openings=[{"type": "door", "pos": [3, 1, 0], "facing": "north"}],
        furniture=list(furniture))


# ---------------------------------------------------------------- 导出回读
def test_export_roundtrip(tmp_path):
    res = _room_box(furniture=[{"prefab": "t_bed", "pos": [1, 1, 1], "facing": "south"},
                               {"prefab": "t_lamp", "pos": [3, 2, 3]}])
    write_nbt(res, REG, tmp_path / "a.nbt")
    write_schem(res, REG, tmp_path / "a.schem", offset=(0, -1, 0))
    assert verify_nbt(tmp_path / "a.nbt", REG) == []
    assert verify_schem(tmp_path / "a.schem", REG) == []
    # .schem 解码后与网格一致
    s = nbtlib.load(str(tmp_path / "a.schem"))["Schematic"]
    w, h, l = int(s["Width"]), int(s["Height"]), int(s["Length"])
    inv = {int(v): k for k, v in s["Blocks"]["Palette"].items()}
    data, vals, v, sh = bytes(b & 0xFF for b in s["Blocks"]["Data"]), [], 0, 0
    for byte in data:
        v |= (byte & 0x7F) << sh
        if byte & 0x80:
            sh += 7
        else:
            vals.append(v)
            v, sh = 0, 0
    lo, _ = res.bbox()
    for (x, y, z), c in res.grid.items():
        idx = (x - lo[0]) + (z - lo[2]) * w + (y - lo[1]) * w * l
        assert inv[vals[idx]] == c.state.full()
    assert list(s["Offset"]) == [0, -1, 0]
    # .nbt 结构
    n = nbtlib.load(str(tmp_path / "a.nbt"))
    assert int(n["DataVersion"]) == REG.data_version
    assert [int(v) for v in n["size"]] == [w, h, l]


def test_export_keeps_ground_terrain(tmp_path):
    """实机测试发现的 bug：包围盒内地面层被写成空气 → 屋外挖坑、花草掉落。"""
    from mcgen.export import write_mcfunction
    res = build(ground_y=0,
                shell=[{"type": "box", "from": [0, 0, 0], "to": [2, 2, 2], "block": "stone"}],
                blocks=[{"pos": [5, 1, 5], "state": "poppy"}])
    write_nbt(res, REG, tmp_path / "g.nbt")
    n = nbtlib.load(str(tmp_path / "g.nbt"))
    pal = [str(e["Name"]) for e in n["palette"]]
    lo, _ = res.bbox()
    ground_local_y = 0 - lo[1]
    for b in n["blocks"]:
        x, y, z = (int(v) for v in b["pos"])
        if y <= ground_local_y:
            assert pal[int(b["state"])] != "minecraft:air", (x, y, z)
    # 地面以上仍清场（空气写入）
    assert any(pal[int(b["state"])] == "minecraft:air" and int(b["pos"][1]) > ground_local_y for b in n["blocks"])
    write_mcfunction(res, tmp_path / "g.mcfunction", y_offset=-1)
    fills = [ln for ln in (tmp_path / "g.mcfunction").read_text().splitlines() if ln.startswith("fill")]
    assert fills and all(int(ln.split()[2].lstrip("~")) >= 0 for ln in fills)  # 起点 y ≥ 地面+1-1


def test_safe_name_single_segment():
    from compile import safe_name
    assert safe_name("..") == "building" and safe_name(".") == "building"
    assert "/" not in safe_name("../x") and "\\" not in safe_name(r"..\x")
