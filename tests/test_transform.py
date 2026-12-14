"""旋转 / 镜像单元测试。

1. 每件预制件旋转 4 次回到原状；镜像两次回到原状；所有中间状态都能通过 blocks.json 校验。
2. 对 blocks.json 中【所有方块的所有状态】做旋转/镜像：结果合法、rot⁴=id、mirror²=id。
3. 几何一致性：变换后状态的几何体 == 原几何体做同样的空间变换（楼梯 shape、门 hinge、
   活板门、栅栏连接、火把、梯子…都由此覆盖）；朝向向量、rotation(0–15)、铁轨、箱子左右也单独验证。
"""
from pathlib import Path
import itertools
import math

import pytest

from mcgen.blockdata import BlockState, registry
from mcgen.prefab import load_library
from mcgen.shapes import boxes, stair_quadrants
from mcgen.transform import (DIR_VEC, HORIZ, Transform, cw, facing_to_rot, mirror_state,
                             rotate_state, transform_in_box)

REG = registry()
LIB = load_library(REG, Path(__file__).parent / "fixtures" / "prefabs")  # 测试用物件，默认家具目录为空
TRANSFORMS = [Transform(r, m) for r in range(4) for m in (None, "x", "z")]


def all_states():
    for name, legal in REG.props.items():
        if not legal:
            continue
        keys = sorted(legal)
        # 状态数可能很大（红石线 3^4*16），完整笛卡尔积仍然只有 ~3 万量级
        for vals in itertools.product(*(legal[k] for k in keys)):
            yield BlockState(name, tuple(zip(keys, vals)))


ALL_STATES = list(all_states())


# ---------------------------------------------------------------- 预制件
@pytest.mark.parametrize("name", sorted(LIB))
def test_prefab_rotate_four_times_identity(name):
    p = LIB[name]
    blocks, size = p.completed(), p.size
    cur, cur_size = blocks, size
    for i in range(4):
        cur, cur_size = transform_in_box(cur, cur_size, Transform(1))
        for pos, st in cur:
            REG.normalize(st)  # 非法会抛 StateError
            assert all(0 <= pos[k] < cur_size[k] for k in range(3)), (name, i, pos, cur_size)
    assert cur_size == tuple(size)
    assert dict(cur) == dict(blocks)


@pytest.mark.parametrize("name", sorted(LIB))
@pytest.mark.parametrize("axis", ["x", "z"])
def test_prefab_mirror_twice_identity(name, axis):
    p = LIB[name]
    blocks = p.completed()
    once, s1 = transform_in_box(blocks, p.size, Transform(0, axis))
    for _, st in once:
        REG.normalize(st)
    twice, s2 = transform_in_box(once, s1, Transform(0, axis))
    assert dict(twice) == dict(blocks)


@pytest.mark.parametrize("name", sorted(LIB))
@pytest.mark.parametrize("facing", HORIZ)
def test_prefab_placement_anchor_and_front(name, facing):
    p = LIB[name]
    pos = (100, 64, -50)
    placed = dict(p.placed(pos, facing, align="anchor"))
    local = dict(p.blocks)
    if tuple(p.anchor) in local:
        assert placed[pos] == Transform(facing_to_rot(facing)).state(local[tuple(p.anchor)])
    # 正面（局部北 = (0,0,-1)）转到 facing 方向
    assert Transform(facing_to_rot(facing)).vec((0, 0, -1)) == DIR_VEC[facing]
    for st in placed.values():
        REG.normalize(st)


# ---------------------------------------------------------------- 全状态穷举
def test_all_states_count():
    assert len(ALL_STATES) > 20000


def test_all_states_stay_legal_and_invertible():
    bad = []
    for st in ALL_STATES:
        for t in TRANSFORMS:
            out = t.state(st)
            try:
                REG.normalize(out)
            except Exception as e:  # noqa: BLE001
                bad.append(f"{st} --{t}--> {out}: {e}")
        r = st
        for _ in range(4):
            r = rotate_state(r, 1)
        if r != st:
            bad.append(f"rot^4 != id: {st} -> {r}")
        for m in ("x", "z"):
            if mirror_state(mirror_state(st, m), m) != st:
                bad.append(f"mirror_{m}^2 != id: {st}")
    assert not bad, "\n".join(bad[:30])


# ---------------------------------------------------------------- 几何一致性
def _xf_box(b, t: Transform):
    """把单位格内的盒子绕格子中心变换。"""
    x0, y0, z0, x1, y1, z1 = b
    corners = []
    for x, z in ((x0, z0), (x1, z1)):
        vx, _, vz = _vec_f(t, x - .5, z - .5)
        corners.append((vx + .5, vz + .5))
    (ax, az), (bx, bz) = corners
    return (round(min(ax, bx), 4), y0, round(min(az, bz), 4), round(max(ax, bx), 4), y1, round(max(az, bz), 4))


def _vec_f(t: Transform, x, z):
    if t.mirror == "x":
        x = -x
    elif t.mirror == "z":
        z = -z
    for _ in range(t.rot % 4):
        x, z = -z, x
    return x, 0, z


def _norm(bs):
    return sorted(tuple(round(v, 4) for v in b) for b in bs)


GEOM_SUFFIXES = ("_stairs", "_door", "_trapdoor", "_fence", "_wall", "_pane", "wall_torch", "ladder",
                 "_button", "_fence_gate", "iron_chain", "lever")


def test_geometry_consistency_all_shaped_blocks():
    bad = []
    n = 0
    for st in ALL_STATES:
        if not st.short.endswith(GEOM_SUFFIXES):
            continue
        base = boxes(st)
        for t in TRANSFORMS:
            want = _norm(_xf_box(b, t) for b in base)
            got = _norm(boxes(t.state(st)))
            n += 1
            if want != got:
                bad.append(f"{st} --{t}--> {t.state(st)}")
    assert n > 5000
    assert not bad, "\n".join(bad[:30])


@pytest.mark.parametrize("facing,shape", list(itertools.product(HORIZ, ["straight", "inner_left", "inner_right",
                                                                   "outer_left", "outer_right"])))
def test_stair_quadrants_follow_transform(facing, shape):
    st = BlockState.make("oak_stairs", {"facing": facing, "shape": shape, "half": "bottom", "waterlogged": "false"})
    q = stair_quadrants(facing, shape)
    for t in TRANSFORMS:
        out = t.state(st)
        moved = {(int(_vec_f(t, a, b)[0]), int(_vec_f(t, a, b)[2])) for a, b in q}
        assert stair_quadrants(out.get("facing"), out.get("shape")) == moved, (st, t, out)


def test_stair_shape_semantics_match_vanilla():
    # 原版 StairBlock：前方邻居朝向 = facing 的逆时针 → OUTER_LEFT；只占 facing 半边与左半边交集
    assert stair_quadrants("north", "outer_left") == {(-1, -1)}   # 西北角
    assert stair_quadrants("north", "outer_right") == {(1, -1)}   # 东北角
    assert stair_quadrants("south", "inner_left") == {(-1, 1), (1, 1), (1, -1)}  # 南半 + 东半


def test_facing_vectors():
    for f in HORIZ + ["up", "down"]:
        st = BlockState.make("barrel", {"facing": f, "open": "false"})
        for t in TRANSFORMS:
            assert DIR_VEC[t.state(st).get("facing")] == t.vec(DIR_VEC[f])


def _rot16_vec(r):
    th = r * math.pi / 8  # 0=南, 4=西, 8=北, 12=东
    return (round(-math.sin(th), 6), round(math.cos(th), 6))


def test_rotation16_vectors():
    for r in range(16):
        st = BlockState.make("oak_sign", {"rotation": str(r), "waterlogged": "false"})
        for t in TRANSFORMS:
            vx, vz = _rot16_vec(r)
            ex, _, ez = _vec_f(t, vx, vz)
            gx, gz = _rot16_vec(int(t.state(st).get("rotation")))
            assert (round(ex, 5), round(ez, 5)) == (round(gx, 5), round(gz, 5)), (r, t)


def test_axis():
    for a, v in (("x", (1, 0, 0)), ("y", (0, 1, 0)), ("z", (0, 0, 1))):
        st = BlockState.make("oak_log", {"axis": a})
        for t in TRANSFORMS:
            w = t.vec(v)
            got = t.state(st).get("axis")
            assert {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[got] == tuple(abs(c) for c in w)


def _rail_dirs(shape):
    if shape.startswith("ascending_"):
        d = shape.split("_")[1]
        return {("asc", DIR_VEC[d])}
    return {DIR_VEC[d] for d in shape.split("_")}


def test_rails():
    for shape in REG.props["minecraft:rail"]["shape"]:
        st = BlockState.make("rail", {"shape": shape, "waterlogged": "false"})
        for t in TRANSFORMS:
            out = t.state(st).get("shape")
            want = {("asc", t.vec(v[1])) if v[0] == "asc" else t.vec(v) for v in _rail_dirs(shape)}
            assert _rail_dirs(out) == want, (shape, t, out)


def test_chest_halves():
    # type=left 的另一半在 facing 的顺时针方向（原版 ChestBlock.getConnectedDirection）
    for f in HORIZ:
        for typ in ("left", "right"):
            st = BlockState.make("chest", {"facing": f, "type": typ, "waterlogged": "false"})
            partner = DIR_VEC[cw(f)] if typ == "left" else DIR_VEC[cw(cw(cw(f)))]
            for t in TRANSFORMS:
                o = t.state(st)
                op = DIR_VEC[cw(o.get("facing"))] if o.get("type") == "left" else DIR_VEC[cw(cw(cw(o.get("facing"))))]
                assert op == t.vec(partner), (st, t, o)


def test_door_hinge_mirror():
    st = BlockState.make("oak_door", {"facing": "north", "half": "lower", "hinge": "left",
                                      "open": "false", "powered": "false"})
    assert mirror_state(st, "x").get("hinge") == "right"
    assert rotate_state(st, 1).get("hinge") == "left"
    assert rotate_state(st, 1).get("facing") == "east"
