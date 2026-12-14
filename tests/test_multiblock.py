"""多格方块自动补全：床头↔床尾、下门↔上门、高草/大花上下半；冲突时报错且不留半张床/半扇门。"""
from pathlib import Path
import pytest

from mcgen.blockdata import registry
from mcgen.compiler import compile_spec
from mcgen.multiblock import companions
from mcgen.prefab import load_library
from mcgen.transform import DIR_VEC, HORIZ

REG = registry()
LIB = load_library(REG, Path(__file__).parent / "fixtures" / "prefabs")  # 测试用物件，默认家具目录为空


def build(**spec):
    return compile_spec(spec, REG, LIB)


def states(res):
    return {p: c.state for p, c in res.grid.items() if not c.state.is_air}


def assert_no_halves(res):
    st = states(res)
    for p, s in st.items():
        for (dx, dy, dz), other in companions(s):
            q = (p[0] + dx, p[1] + dy, p[2] + dz)
            assert st.get(q) == REG.normalize(other), f"{s} @ {p} 缺另一半 @ {q}: {st.get(q)}"


@pytest.mark.parametrize("facing", HORIZ)
def test_bed_foot_completes_head(facing):
    res = build(blocks=[{"pos": [0, 0, 0], "state": f"red_bed[facing={facing},part=foot]"}])
    assert not res.errors
    dx, _, dz = DIR_VEC[facing]
    head = states(res)[(dx, 0, dz)]
    assert head.short == "red_bed" and head.get("part") == "head" and head.get("facing") == facing
    assert_no_halves(res)


@pytest.mark.parametrize("facing", HORIZ)
def test_bed_head_completes_foot(facing):
    res = build(blocks=[{"pos": [5, 1, 5], "state": f"blue_bed[facing={facing},part=head]"}])
    dx, _, dz = DIR_VEC[facing]
    foot = states(res)[(5 - dx, 1, 5 - dz)]
    assert foot.get("part") == "foot" and foot.get("facing") == facing
    assert_no_halves(res)


@pytest.mark.parametrize("half,other_y", [("lower", 1), ("upper", -1)])
def test_door_halves(half, other_y):
    res = build(blocks=[{"pos": [0, 5, 0], "state": f"spruce_door[facing=east,half={half},hinge=right,open=true]"}])
    other = states(res)[(0, 5 + other_y, 0)]
    assert other.short == "spruce_door"
    assert other.get("half") != half
    assert (other.get("facing"), other.get("hinge"), other.get("open")) == ("east", "right", "true")
    assert_no_halves(res)


@pytest.mark.parametrize("plant", ["tall_grass", "large_fern", "sunflower", "lilac", "rose_bush", "peony",
                                   "pitcher_plant"])
def test_tall_plants(plant):
    res = build(blocks=[{"pos": [0, 0, 0], "state": f"{plant}[half=lower]"}])
    assert states(res)[(0, 1, 0)].short == plant
    assert states(res)[(0, 1, 0)].get("half") == "upper"


def test_small_dripleaf_keeps_facing():
    res = build(blocks=[{"pos": [0, 0, 0], "state": "small_dripleaf[half=lower,facing=west]"}])
    up = states(res)[(0, 1, 0)]
    assert up.get("half") == "upper" and up.get("facing") == "west"


def test_conflict_reports_error_and_removes_half():
    res = build(blocks=[{"pos": [0, 0, 0], "state": "red_bed[facing=north,part=foot]"},
                        {"pos": [0, 0, -1], "state": "stone"}])
    # stone 在 blocks[1]，同层后写；床头位置被占
    assert any(i.code == "E_MULTIBLOCK" for i in res.errors)
    msg = next(i for i in res.errors if i.code == "E_MULTIBLOCK")
    assert msg.pos == (0, 0, 0) and "[0, 0, -1]" in msg.msg
    assert all(s.short != "red_bed" for s in states(res).values())  # 不留半张床
    assert_no_halves(res)


def test_furniture_bed_head_into_wall_overwrites():
    """家具层晚于外壳层，床头补全覆盖墙，床保持完整。"""
    res = build(shell=[{"type": "box", "from": [0, 0, 3], "to": [5, 3, 3], "block": "stone"}],
                furniture=[{"prefab": "t_bed", "pos": [0, 1, 2], "facing": "north"}])
    assert not res.errors
    assert states(res)[(0, 1, 3)].get("part") == "head"
    assert_no_halves(res)


def test_door_opening_has_both_halves():
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [4, 3, 0], "block": "oak_planks"}],
                openings=[{"type": "door", "pos": [2, 1, 0], "facing": "north", "block": "birch_door"}])
    st = states(res)
    assert st[(2, 1, 0)].get("half") == "lower" and st[(2, 2, 0)].get("half") == "upper"
    assert st[(2, 1, 0)].get("facing") == "south"  # 门 facing = 朝屋内
    assert_no_halves(res)


def test_double_door_mirrored_hinges():
    res = build(shell=[{"type": "box", "from": [0, 0, 0], "to": [5, 3, 0], "block": "oak_planks"}],
                openings=[{"type": "door", "pos": [2, 1, 0], "facing": "north", "double": True}])
    st = states(res)
    # 朝外 north → 朝内 south；第二扇在“面朝屋内的右手边” = west，即 x=1
    a, b = st[(2, 1, 0)], st[(1, 1, 0)]
    assert b.short == "oak_door" and a.get("hinge") == "left" and b.get("hinge") == "right"
    assert_no_halves(res)


@pytest.mark.parametrize("name", sorted(LIB))
@pytest.mark.parametrize("facing", HORIZ)
@pytest.mark.parametrize("mirror", [False, "x"])
def test_every_prefab_every_orientation_compiles_clean(name, facing, mirror):
    res = build(furniture=[{"prefab": name, "pos": [10, 5, 10], "facing": facing, "mirror": mirror}])
    assert not res.errors, [str(e) for e in res.errors]
    assert_no_halves(res)
    for s in states(res).values():
        assert REG.normalize(s) == s
    # corner 对齐：占地包围盒最小角 == pos
    pts = list(states(res)) + [p for p, c in res.grid.items()]
    fp = LIB[name].footprint(facing)
    assert all(10 <= p[0] < 10 + fp[0] and 5 <= p[1] < 5 + fp[1] and 10 <= p[2] < 10 + fp[2] for p in pts)
