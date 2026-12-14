"""阶段 1：下载官方 server.jar / client.jar，运行数据生成器，提取方块数据与代表色。

用法:
    python tools/fetch_data.py [--version 26.2] [--java PATH]

产物（data/<version>/）:
    blocks.json        数据生成器 reports/blocks.json 原样拷贝（校验唯一依据）
    version.json       {"id", "data_version", "java_version", ...}
    colors.json        {block_name: [r,g,b,a]}，从 client.jar 纹理取平均色
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"


def fetch(url: str, dest: Path, sha1: str | None = None) -> Path:
    if dest.exists() and (sha1 is None or _sha1(dest) == sha1):
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"  下载 {url}")
    with urllib.request.urlopen(url) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    if sha1 and _sha1(dest) != sha1:
        raise RuntimeError(f"SHA1 不匹配: {dest}")
    return dest


def _sha1(p: Path) -> str:
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_java(explicit: str | None, need_major: int) -> str:
    cands = [explicit] if explicit else []
    if os.environ.get("JAVA_HOME"):
        cands.append(str(Path(os.environ["JAVA_HOME"]) / "bin" / "java"))
    cands.append("java")
    for c in cands:
        if not c:
            continue
        try:
            out = subprocess.run([c, "-version"], capture_output=True, text=True).stderr
        except OSError:
            continue
        # 'java version "25.0.4"' / 'openjdk version "25.0.4"'
        try:
            ver = out.split('"')[1]
            major = int(ver.split(".")[0])
        except (IndexError, ValueError):
            continue
        if major >= need_major:
            return c
    raise RuntimeError(f"找不到 Java {need_major}+，请安装或用 --java 指定")


def run_datagen(java: str, server_jar: Path, workdir: Path) -> Path:
    """在独立目录运行数据生成器，返回 generated/ 目录。

    26.x 实测：仍是 bundler 格式的 server.jar，旧调用方式可用：
        java -DbundlerMainClass=net.minecraft.data.Main -jar server.jar --reports
    """
    gen = workdir / "generated"
    if (gen / "reports" / "blocks.json").exists():
        return gen
    workdir.mkdir(parents=True, exist_ok=True)
    cmd = [java, "-DbundlerMainClass=net.minecraft.data.Main", "-jar", str(server_jar), "--reports"]
    print("  运行:", " ".join(cmd))
    r = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True)
    (workdir / "datagen.log").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode != 0 or not (gen / "reports" / "blocks.json").exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise RuntimeError("数据生成器运行失败，见 datagen.log")
    return gen


def extract_colors(client_jar: Path, block_names: list[str]) -> dict[str, list[int]]:
    """从客户端资源取每种方块的代表色：
    blockstates/<name>.json -> 第一个 model -> 沿 parent 合并 textures -> 选代表纹理 -> 平均色。
    灰度纹理（草/树叶等需要群系着色）用固定的森林色覆盖。"""
    from PIL import Image

    zf = zipfile.ZipFile(client_jar)
    names = set(zf.namelist())
    A = "assets/minecraft/"

    def read_json(path):
        return json.loads(zf.read(path)) if path in names else None

    def strip_ns(r: str) -> str:
        return r.split(":", 1)[1] if ":" in r else r

    def model_textures(model_ref: str) -> dict:
        tex, ref, seen = {}, strip_ns(model_ref), set()
        while ref and ref not in seen:
            seen.add(ref)
            m = read_json(f"{A}models/{ref}.json")
            if not m:
                break
            for k, v in m.get("textures", {}).items():
                tex.setdefault(k, v)
            ref = strip_ns(m["parent"]) if "parent" in m else None
        # 解析 #引用
        for _ in range(5):
            for k, v in list(tex.items()):
                if isinstance(v, str) and v.startswith("#"):
                    tex[k] = tex.get(v[1:], v)
        return tex

    def first_model(bs: dict):
        if "variants" in bs:
            v = next(iter(bs["variants"].values()))
            v = v[0] if isinstance(v, list) else v
            return v.get("model")
        if "multipart" in bs:
            for part in bs["multipart"]:
                a = part["apply"]
                a = a[0] if isinstance(a, list) else a
                if "model" in a:
                    return a["model"]
        return None

    cache = {}

    def avg(tex_ref: str):
        path = f"{A}textures/{strip_ns(tex_ref)}.png"
        if path in cache:
            return cache[path]
        if path not in names:
            cache[path] = None
            return None
        img = Image.open(io.BytesIO(zf.read(path))).convert("RGBA")
        w, h = img.size
        img = img.crop((0, 0, w, min(h, w)))  # 动画纹理只取第一帧
        px = [p for p in img.get_flattened_data() if p[3] > 0] if hasattr(img, "get_flattened_data")             else [p for p in img.getdata() if p[3] > 0]
        if not px:
            cache[path] = None
            return None
        n = len(px)
        col = [sum(p[i] for p in px) // n for i in range(3)]
        col.append(round(n / (img.size[0] * img.size[1]) * 255))
        cache[path] = col
        return col

    TINT = {
        "grass_block": [95, 159, 53, 255], "short_grass": [95, 159, 53, 200],
        "tall_grass": [95, 159, 53, 200], "fern": [95, 159, 53, 200], "large_fern": [95, 159, 53, 200],
        "oak_leaves": [72, 140, 40, 230], "birch_leaves": [128, 167, 85, 230],
        "spruce_leaves": [97, 153, 97, 230], "jungle_leaves": [48, 187, 11, 230],
        "acacia_leaves": [72, 140, 40, 230], "dark_oak_leaves": [72, 140, 40, 230],
        "mangrove_leaves": [146, 193, 54, 230], "vine": [72, 140, 40, 180],
        "lily_pad": [32, 128, 48, 200], "water": [63, 118, 228, 180], "lava": [207, 92, 20, 255],
        "air": [0, 0, 0, 0], "cave_air": [0, 0, 0, 0], "void_air": [0, 0, 0, 0],
        "light": [0, 0, 0, 0], "structure_void": [0, 0, 0, 0], "barrier": [0, 0, 0, 0],
        "redstone_wire": [170, 0, 0, 200], "water_cauldron": [70, 70, 75, 255],
    }
    PREFER = ["all", "side", "texture", "wool", "front", "top", "end", "cross", "plant",
              "pattern", "particle"]

    colors: dict[str, list[int]] = {}
    for b in block_names:
        short = b.split(":", 1)[1]
        if short in TINT:
            colors[short] = TINT[short]
            continue
        col = None
        bs = read_json(f"{A}blockstates/{short}.json")
        if bs:
            mref = first_model(bs)
            if mref:
                tex = model_textures(mref)
                for key in PREFER:
                    if key in tex and not str(tex[key]).startswith("#"):
                        col = avg(tex[key])
                        if col:
                            break
                if not col:
                    for v in tex.values():
                        if isinstance(v, str) and not v.startswith("#"):
                            col = avg(v)
                            if col:
                                break
        if not col:  # 兜底：同名纹理
            for suf in ("", "_top", "_side", "_front"):
                col = avg(f"block/{short}{suf}")
                if col:
                    break
        if short.endswith("_leaves") and short not in TINT and col:
            col = [72, 140, 40, 230] if col[0] == col[1] == col[2] else col
        if col:
            colors[short] = col
    # 实体渲染方块（床/箱子/旗帜）的模型只有粒子纹理，按语义修正
    for short in list(colors):
        for suf in ("_bed", "_banner", "_wall_banner"):
            if short.endswith(suf) and short[: -len(suf)] + "_wool" in colors:
                colors[short] = colors[short[: -len(suf)] + "_wool"]
    for short in ("chest", "trapped_chest"):
        colors[short] = [155, 108, 42, 255]
    colors["ender_chest"] = [30, 50, 50, 255]
    return colors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="26.2")
    ap.add_argument("--java")
    args = ap.parse_args()

    out = ROOT / "data" / args.version
    out.mkdir(parents=True, exist_ok=True)

    print("[1/4] 读取 version manifest")
    manifest = json.loads(urllib.request.urlopen(MANIFEST_URL).read())
    entry = next((v for v in manifest["versions"] if v["id"] == args.version), None)
    if not entry:
        raise SystemExit(f"manifest 中没有版本 {args.version}")
    vj_path = fetch(entry["url"], CACHE / args.version / "version.json", entry.get("sha1"))
    vj = json.loads(vj_path.read_text(encoding="utf-8"))
    need_java = vj.get("javaVersion", {}).get("majorVersion", 21)

    print("[2/4] 下载 server.jar / client.jar")
    server = fetch(vj["downloads"]["server"]["url"], CACHE / args.version / "server.jar",
                   vj["downloads"]["server"]["sha1"])
    client = fetch(vj["downloads"]["client"]["url"], CACHE / args.version / "client.jar",
                   vj["downloads"]["client"]["sha1"])

    print(f"[3/4] 运行数据生成器（需要 Java {need_java}）")
    java = find_java(args.java, need_java)
    gen = run_datagen(java, server, CACHE / args.version / "datagen")
    shutil.copy(gen / "reports" / "blocks.json", out / "blocks.json")

    # DataVersion：server.jar 内的 version.json（bundler 外层直接有）
    with zipfile.ZipFile(server) as z:
        inner = json.loads(z.read("version.json"))
    info = {
        "id": args.version,
        "data_version": inner["world_version"],
        "protocol_version": inner.get("protocol_version"),
        "pack_version": inner.get("pack_version"),
        "java_version": need_java,
        "datagen_command": "java -DbundlerMainClass=net.minecraft.data.Main -jar server.jar --reports",
    }
    (out / "version.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")

    print("[4/4] 从 client.jar 纹理提取代表色")
    blocks = json.loads((out / "blocks.json").read_text(encoding="utf-8"))
    colors = extract_colors(client, list(blocks))
    (out / "colors.json").write_text(json.dumps(colors, indent=0), encoding="utf-8")
    print(f"完成: {len(blocks)} 种方块, DataVersion={info['data_version']}, "
          f"代表色 {len(colors)}/{len(blocks)}")


if __name__ == "__main__":
    main()
