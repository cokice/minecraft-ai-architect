"""外部审查发现的问题的回归测试。"""
from pathlib import Path
import nbtlib
import pytest

from mcgen.blockdata import registry
from mcgen.compiler import compile_spec
from mcgen.export import write_mcfunction, write_nbt, write_schem
from mcgen.multiblock import companions
from mcgen.prefab import load_library
from mcgen.verify import verify_schem

REG = registry()
LIB = load_library(REG, Path(__file__).parent / "fixtures" / "prefabs")  # 测试用物件，默认家具目录为空


def build(**spec):
    return compile_spec(spec, REG, LIB)


def test_door_overwritten_by_later_layer_stays_whole():
    """#6：openings 放橡木门，blocks 把下半换成云杉门 → 最终是完整云杉门，无报错。"""
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [2, 3, 0], "block": "stone"}],
                openings=[{"type": "door", "pos": [1, 1, 0], "facing": "north", "block": "oak_door"}],
                blocks=[{"pos": [1, 1, 0], "state": "spruce_door[facing=south,half=lower]"}])
    assert not res.errors, [str(e) for e in res.errors]
    lo, up = res.grid[(1, 1, 0)].state, res.grid[(1, 2, 0)].state
    assert (lo.short, lo.get("half"), up.short, up.get("half")) == ("spruce_door", "lower", "spruce_door", "upper")


@pytest.mark.parametrize("spec", [
    {"blocks": [None]}, {"shell": "x"}, {"rooms": [1, 2]}, {"palette": []},
    {"openings": [{"type": "door", "pos": [0, 0, 0], "facing": "north", "block": "$missing"}]},
    {"furniture": [{"prefab": "t_barrel", "pos": [0, 0, 0], "replace": "oak"}]},
    {"blocks": [{"pos": [0, 0, 0], "state": 123}]}, [],
])
def test_malformed_input_reports_errors_not_exceptions(spec):
    """#7：坏输入产生结构化错误，不抛异常。"""
    res = compile_spec(spec, REG, LIB)
    assert res.errors


def test_null_section_is_treated_as_empty():
    assert not compile_spec({"shell": None}, REG, LIB).errors


@pytest.mark.parametrize("age,double", [(0, False), (1, False), (2, False), (3, True), (4, True)])
def test_pitcher_crop_double_only_from_age_3(age, double):
    """#12：原版 PitcherCropBlock.isDouble = age >= 3。"""
    res = build(blocks=[{"pos": [0, 0, 0], "state": f"pitcher_crop[age={age},half=lower]"}])
    assert not res.errors
    assert ((0, 1, 0) in res.grid) == double


def test_mcfunction_keeps_explicit_underground_air(tmp_path):
    """#11：spec 明确在地下挖空的格子，.mcfunction 也要 setblock air。"""
    res = build(ground_y=0, shell=[{"type": "box", "from": [0, 0, 0], "to": [2, 2, 2], "block": "stone"},
                                   {"type": "box", "from": [1, -3, 1], "to": [1, 0, 1], "block": "air"}])
    write_mcfunction(res, tmp_path / "a.mcfunction", y_offset=-1)
    lines = (tmp_path / "a.mcfunction").read_text().splitlines()
    air = [ln for ln in lines if ln.startswith("setblock") and ln.endswith("minecraft:air replace")]
    assert len(air) == 4  # y = -3..0 共 4 格
    write_nbt(res, REG, tmp_path / "a.nbt")
    n = nbtlib.load(str(tmp_path / "a.nbt"))
    pal = [str(e["Name"]) for e in n["palette"]]
    assert sum(1 for b in n["blocks"] if pal[int(b["state"])] == "minecraft:air" and int(b["pos"][1]) <= 3) >= 4


def test_schem_unsigned_dimensions(tmp_path):
    """#15：Sponge v3 尺寸为 unsigned short，> 32767 也能写入与回读。"""
    res = build(blocks=[{"pos": [0, 0, 0], "state": "stone"}, {"pos": [40000, 0, 0], "state": "stone"}])
    write_schem(res, REG, tmp_path / "a.schem")
    s = nbtlib.load(str(tmp_path / "a.schem"))["Schematic"]
    assert int(s["Width"]) & 0xFFFF == 40001
    assert verify_schem(tmp_path / "a.schem", REG) == []


def test_no_half_multiblocks_after_cross_overwrites():
    res = build(blocks=[{"pos": [0, 0, 0], "state": "red_bed[facing=east,part=foot]"},
                        {"pos": [0, 0, 0], "state": "blue_bed[facing=west,part=foot]"}])
    st = {p: c.state for p, c in res.grid.items()}
    for p, s in st.items():
        for (dx, dy, dz), other in companions(s):
            assert st.get((p[0] + dx, p[1] + dy, p[2] + dz)) == REG.normalize(other)
