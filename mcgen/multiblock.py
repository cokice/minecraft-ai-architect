"""多格方块：床（head/foot）、双格高方块（门、高草、大花、滴水叶…，half=upper/lower）。

companions(state) 给出“另一半”的相对位置与状态，编译器据此自动补全并检查完整性。
"""
from __future__ import annotations

from .blockdata import BlockState
from .transform import DIR_VEC


def is_bed(st: BlockState) -> bool:
    return st.short.endswith("_bed") and st.get("part") in ("head", "foot")


def is_double_tall(st: BlockState) -> bool:
    if st.get("half") not in ("upper", "lower"):
        return False
    if st.short == "pitcher_crop":  # 原版 PitcherCropBlock.isDouble：age >= 3 才占两格
        return int(st.get("age", "0")) >= 3
    return True


def companions(st: BlockState) -> list[tuple[tuple[int, int, int], BlockState]]:
    """返回 [(相对偏移, 另一半状态)]；非多格方块返回 []。

    床：facing 指向床头。foot 在 p，则 head 在 p + facing。
    双格高：lower 在 p，则 upper 在 p + (0,1,0)，其余属性（facing/hinge/open…）相同。
    """
    if is_bed(st):
        dx, _, dz = DIR_VEC[st.get("facing")]
        if st.get("part") == "foot":
            return [((dx, 0, dz), st.with_(part="head"))]
        return [((-dx, 0, -dz), st.with_(part="foot"))]
    if is_double_tall(st):
        if st.get("half") == "lower":
            return [((0, 1, 0), st.with_(half="upper"))]
        return [((0, -1, 0), st.with_(half="lower"))]
    return []


def part_label(st: BlockState) -> str:
    if is_bed(st):
        return "床头" if st.get("part") == "head" else "床尾"
    if is_double_tall(st):
        kind = "门" if st.short.endswith("_door") else "双格方块"
        return f"{kind}{'上半' if st.get('half') == 'upper' else '下半'}"
    return st.short
