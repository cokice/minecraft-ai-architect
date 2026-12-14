"""建筑规格编译器 CLI。

用法:
    python compile.py examples/tiny_hut.json            # 编译 + 渲染 + 导出（有 error 时不导出）
    python compile.py spec.json --force                     # 有 error 也导出
    python compile.py spec.json --no-render                 # 跳过 PNG
输出目录: out/<name>/
    report.txt / report.json   工具错误（非法方块/状态、格式、未知预制件、多格方块冲突）
    compile_log.jsonl          每次编译追加一行
    layers.txt                 分层 ASCII + 图例
    render/*.png               外观 4 视角、掀顶、每层剖切与平面、逐层剖面
    <name>.schem / <name>.nbt / <name>.mcfunction / datapack/
    IMPORT.md                  导入指令
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

from mcgen.blockdata import DEFAULT_VERSION, registry
from mcgen.compiler import Issue, compile_spec
from mcgen.export import write_mcfunction, write_nbt, write_schem
from mcgen.prefab import load_library
from mcgen.render import ascii_layers, render_all
from mcgen.verify import verify_dir

ROOT = Path(__file__).resolve().parent


def safe_name(s) -> str:
    """单一路径段：只含 a-z0-9_.-，且不能全是点（防止 '..' 越出 out/）。"""
    s = re.sub(r"[^a-z0-9_.-]+", "_", str(s).lower()).strip("_")
    return s if s and s.strip(".") else "building"


def clear_exports(out: Path):
    """删除上一版导出，避免编译失败后残留旧成果。"""
    for old in list(out.glob("*.schem")) + list(out.glob("*.nbt")) + list(out.glob("*.mcfunction")) \
            + [out / "export.json", out / "IMPORT.md"]:
        if old.exists():
            old.unlink()
    shutil.rmtree(out / "datapack", ignore_errors=True)


def sha256_of(paths) -> str:
    h = hashlib.sha256()
    for p in sorted(paths, key=str):
        h.update(Path(p).name.encode())
        h.update(Path(p).read_bytes())
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Minecraft 建筑规格编译器")
    ap.add_argument("spec")
    ap.add_argument("--out", default=str(ROOT / "out"))
    ap.add_argument("--version", default=DEFAULT_VERSION)
    ap.add_argument("--force", action="store_true", help="有 error 也导出")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--scale", type=int, default=14)
    args = ap.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    reg = registry(args.version)
    prefab_errors: list[str] = []
    lib = load_library(reg, errors=prefab_errors)  # 坏的家具文件记为错误，不中断
    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"[ERROR E_JSON] {args.spec} 第 {e.lineno} 行第 {e.colno} 列: {e.msg}")
        return 2
    res = compile_spec(spec, reg, lib)
    for msg in prefab_errors:
        res.issues.insert(0, Issue("error", "E_PREFAB_FILE", "prefabs", None, msg))
    name = safe_name(res.name)
    out = Path(args.out) / name
    out.mkdir(parents=True, exist_ok=True)

    lo, hi = res.bbox()
    size = [hi[i] - lo[i] + 1 for i in range(3)]
    dy = -1 - (res.ground_y - lo[1])
    nerr = len(res.errors)
    nwarn = sum(1 for i in res.issues if i.level == "warning")

    # ---- 报告
    lines = [f"# {res.name}  (MC {reg.version}, DataVersion {reg.data_version})",
             f"包围盒 {list(lo)} → {list(hi)}，尺寸 {size[0]}×{size[1]}×{size[2]}（x×y×z），"
             f"方块 {res.stats['blocks']}，状态种类 {res.stats['unique_states']}",
             f"错误 {nerr}，警告 {nwarn}", ""]
    lines += [str(i) for i in res.issues] or ["（无问题）"]
    lines += ["", "## 房间"]
    for r in res.rooms:
        lines.append(f"- {r.id} ({r.purpose}) {list(r.lo)} → {list(r.hi)}")
    lines += ["", "## 方块用量（前 25）"] + [f"- {n} ×{c}" for n, c in res.stats["by_block"][:25]]
    (out / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "report.json").write_text(json.dumps({
        "name": res.name, "version": reg.version, "data_version": reg.data_version,
        "bbox": [list(lo), list(hi)], "size": size, "errors": nerr, "warnings": nwarn,
        "issues": [i.to_json() for i in res.issues], "stats": res.stats}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    (out / "layers.txt").write_text(ascii_layers(res), encoding="utf-8")
    with open(out / "compile_log.jsonl", "a", encoding="utf-8") as lf:
        lf.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "spec": str(args.spec),
                             "errors": nerr, "warnings": nwarn, "blocks": res.stats["blocks"]},
                            ensure_ascii=False) + "\n")

    print("\n".join(lines[:3]))
    for i in res.issues:
        if i.level != "info":
            print(" ", i)

    if not args.no_render:
        render_all(res, reg, out / "render", scale=args.scale)
        print(f"渲染: {out / 'render'}")

    if nerr and not args.force:
        clear_exports(out)
        print(f"\n有 {nerr} 个错误，未导出（已删除上一版导出）。修改 spec 后重新编译（或 --force 强制导出）。")
        return 1

    # ---- 导出
    clear_exports(out)
    write_schem(res, reg, out / f"{name}.schem", offset=(0, dy, 0))
    write_nbt(res, reg, out / f"{name}.nbt")
    n_cmd = write_mcfunction(res, out / f"{name}.mcfunction", y_offset=dy)
    dp = out / "datapack" / f"mcgen_{name}"
    if dp.exists():
        shutil.rmtree(dp)
    (dp / "data" / "mcgen" / "function").mkdir(parents=True)
    pv = reg.info["pack_version"]
    (dp / "pack.mcmeta").write_text(json.dumps({"pack": {
        "description": f"mcgen: {res.name}",
        "min_format": [pv["data_major"], pv["data_minor"]], "max_format": pv["data_major"]}}, indent=2),
        encoding="utf-8")
    shutil.copy(out / f"{name}.mcfunction", dp / "data" / "mcgen" / "function" / f"{name}.mcfunction")

    ver = verify_dir(out, reg)
    bad = {k: v for k, v in ver.items() if v}
    for k, v in ver.items():
        print(f"校验 {k}: {'OK' if not v else f'{len(v)} 个问题'}")
        for p in v[:10]:
            print("   ", p)

    imp = f"""# 导入 {res.name}（Minecraft Java {reg.version}）

尺寸 {size[0]}×{size[1]}×{size[2]}（x 东 × y 上 × z 南）。放置基准：**建筑西北角（x、z 最小）对齐你站的位置**，
地面层（spec 的 ground_y={res.ground_y}）对齐你脚下那层方块，门槛与脚同高。建筑朝 +x（东）、+z（南）方向展开。

## 方式 A：原版结构 .nbt（推荐，无需 mod）
1. 复制 `{name}.nbt` 到 `<存档>/generated/minecraft/structure/{name}.nbt`
   （26.x 目录名是单数 `structure`；旧版是 `structures`）
2. 进入存档（或已在游戏中则执行 `/reload`），站到建筑西北角位置，执行：
   `/place template minecraft:{name} ~ ~{dy} ~`
   （地面层以上的空气会一并放置，清掉场地上的树和草；地面层及以下保留原地形）

## 方式 B：WorldEdit .schem（Sponge v3）
1. 复制 `{name}.schem` 到 `config/worldedit/schematics/`（Fabric/NeoForge）或 `plugins/WorldEdit/schematics/`（Paper）
2. `//schem load {name}.schem`（WorldEdit 7.4 需要带扩展名，可按 Tab 补全）→ 站到西北角 → `//paste -a`（-a 跳过空气、保留地形；不加 -a 会连地面层未定义的格子一起清成空气）
   （文件已内置 Offset=[0,{dy},0]，地面层自动对齐脚下）

## 方式 C：数据包函数（纯 setblock，{n_cmd} 条）
1. 复制 `datapack/mcgen_{name}` 整个文件夹到 `<存档>/datapacks/`
2. `/reload` → 站到西北角 → `/function mcgen:{name}`（先清空地面以上的包围盒，再逐个 setblock）

箱子 / 木桶 / 讲台 等方块实体为空（内容 TODO）。
"""
    (out / "IMPORT.md").write_text(imp, encoding="utf-8")
    (out / "export.json").write_text(json.dumps({
        "time": time.strftime("%Y-%m-%d %H:%M:%S"), "spec": str(args.spec),
        "spec_sha256": sha256_of([args.spec]),
        "prefabs_sha256": sha256_of((ROOT / "prefabs").glob("*.json")),
        "errors": nerr, "forced": bool(nerr)}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n导出完成: {out}")
    print(f"  /place template minecraft:{name} ~ ~{dy} ~      （.nbt 放到 <存档>/generated/minecraft/structure/）")
    print(f"  //schem load {name}.schem  →  //paste -a")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
