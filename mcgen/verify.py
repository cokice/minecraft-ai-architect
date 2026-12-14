"""回读导出文件，逐个方块状态对照 blocks.json 校验（验收第 3 条）。"""
from __future__ import annotations

import re
from pathlib import Path

import nbtlib

from .blockdata import BlockRegistry, BlockState, StateError


def _check(reg: BlockRegistry, st: BlockState, where: str, problems: list[str]):
    try:
        full = reg.normalize(st)
    except StateError as e:
        problems.append(f"{where}: {st} → {e}")
        return
    if full != st:
        missing = sorted(set(dict(full.props)) - set(dict(st.props)))
        problems.append(f"{where}: {st} 缺少属性 {missing}（导出应写完整状态）")


def verify_nbt(path: Path, reg: BlockRegistry) -> list[str]:
    f = nbtlib.load(str(path))
    root = f
    problems = []
    if int(root["DataVersion"]) != reg.data_version:
        problems.append(f"DataVersion={int(root['DataVersion'])}，应为 {reg.data_version}")
    size = [int(v) for v in root["size"]]
    pal = root["palette"]
    for i, e in enumerate(pal):
        props = {k: str(v) for k, v in e.get("Properties", {}).items()}
        _check(reg, BlockState.make(str(e["Name"]), props), f"{path.name} palette[{i}]", problems)
    for b in root["blocks"]:
        pos = [int(v) for v in b["pos"]]
        if not all(0 <= pos[k] < size[k] for k in range(3)):
            problems.append(f"{path.name}: 方块坐标 {pos} 超出 size {size}")
        if not 0 <= int(b["state"]) < len(pal):
            problems.append(f"{path.name}: 调色板索引越界 {int(b['state'])}")
    return problems


def verify_schem(path: Path, reg: BlockRegistry) -> list[str]:
    f = nbtlib.load(str(path))
    s = f["Schematic"]
    problems = []
    if int(s["Version"]) != 3:
        problems.append(f"Version={int(s['Version'])}，应为 3")
    if int(s["DataVersion"]) != reg.data_version:
        problems.append(f"DataVersion 不匹配: {int(s['DataVersion'])}")
    w, h, l = (int(s[k]) & 0xFFFF for k in ("Width", "Height", "Length"))  # unsigned short
    pal = {str(k): int(v) for k, v in s["Blocks"]["Palette"].items()}
    for key in pal:
        try:
            st = BlockState.parse(key)
        except ValueError as e:
            problems.append(f"{path.name} palette '{key}': {e}")
            continue
        _check(reg, st, f"{path.name} palette", problems)
    data = bytes(b & 0xFF for b in s["Blocks"]["Data"])
    n, i, val, shift = 0, 0, 0, 0
    for byte in data:
        val |= (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
            continue
        if val >= len(pal):
            problems.append(f"{path.name}: Data 第 {n} 项索引 {val} 越界")
        n += 1
        val, shift = 0, 0
    if n != w * h * l:
        problems.append(f"{path.name}: Data 解出 {n} 项，应为 {w * h * l}")
    return problems


_SETBLOCK = re.compile(r"^setblock\s+\S+\s+\S+\s+\S+\s+(\S+)")


def verify_mcfunction(path: Path, reg: BlockRegistry) -> list[str]:
    problems = []
    for ln, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = _SETBLOCK.match(line)
        if m:
            try:
                st = BlockState.parse(m.group(1))
            except ValueError as e:
                problems.append(f"{path.name}:{ln}: {e}")
                continue
            _check(reg, st, f"{path.name}:{ln}", problems)
    return problems


def verify_dir(out_dir: Path, reg: BlockRegistry) -> dict[str, list[str]]:
    res = {}
    for p in sorted(out_dir.rglob("*")):
        if p.suffix == ".nbt":
            res[str(p.relative_to(out_dir))] = verify_nbt(p, reg)
        elif p.suffix == ".schem":
            res[str(p.relative_to(out_dir))] = verify_schem(p, reg)
        elif p.suffix == ".mcfunction":
            res[str(p.relative_to(out_dir))] = verify_mcfunction(p, reg)
    return res
