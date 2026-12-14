"""快照的地形图、剖面图和同视点的建筑合成图。只做观察，不生成建筑方块。"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from mcgen.blockdata import registry
from mcgen.shapes import boxes, is_opaque
from mcgen.transform import Transform
from .site import Y0, Y1

PAPER, INK = "#f7f5ec", "#193535"


@lru_cache
def font(size, bold=False):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def shade(color, factor):
    return tuple(max(0, min(255, round(c * factor))) for c in color[:3])


def sheet(w, h, title, note):
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 5), fill="#287965")
    d.text((28, 22), title, fill=INK, font=font(26, True))
    d.text((29, 60), note, fill="#43605b", font=font(16))
    return im, d


def chart(site, edits=None):
    ground = site.levels["ground"]
    water = site.levels["water"]
    canopy = site.levels["canopy"]
    h, w = ground.shape
    scale = max(5, min(27, 1024 // w))
    x0, y0 = 77, 126
    width = max(810, x0 + w * scale + 42)
    im, d = sheet(
        width,
        y0 + scale * h + 84,
        "02    /    Footprint" if edits else "01    /    Terrain",
        "OVERWORLD     /     X east, Z south     /     Ground labels in world Y     /     Contours every 2 blocks",
    )
    occupied = {}
    for (x, y, z), s in (edits or {}).items():
        key = x - site.x0, z - site.z0
        occupied[key] = max(occupied.get(key, 0), 2 if s.is_air else 1)
    low, high = ground.min(), ground.max()
    step = max(4, math.ceil(48 / scale))
    for k in range(h):
        for i in range(w):
            a, b = x0 + i * scale, y0 + k * scale
            g, wet = int(ground[k, i]), int(water[k, i])
            f = (g - low) / max(1, high - low)
            color = (int(83 + 153 * f), int(145 + 64 * f), int(113 + 21 * f))
            if g < Y0:
                color = (209, 205, 192)
            if wet > g:
                color = shade((87, 173, 197), max(0.48, 1 - 0.052 * (wet - g - 1)))
            if canopy[k, i] > max(g, wet):
                color = (44, 99, 71)
            if (i, k) in occupied:
                color = (199, 80, 49) if occupied[i, k] == 2 else (100, 69, 53)
            d.rectangle((a, b, a + scale - 1, b + scale - 1), fill=color)
            if i and ground[k, i - 1] // 2 != g // 2:
                d.line((a, b, a, b + scale - 1), fill=shade(color, 0.67))
            if k and ground[k - 1, i] // 2 != g // 2:
                d.line((a, b, a + scale - 1, b), fill=shade(color, 0.67))
            if i % step == 0 and k % step == 0 and g >= Y0:
                d.text(
                    (a + scale // 2, b + scale // 2),
                    str(g),
                    font=font(12, True),
                    anchor="mm",
                    fill="white" if sum(color) < 370 else INK,
                )
            if k == 0 and i % step == 0:
                d.text((a + scale // 2, b - 15), str(i + site.x0), font=font(13), fill=INK, anchor="mm")
            if i == 0 and k % step == 0:
                d.text((a - 13, b + scale // 2), str(k + site.z0), font=font(13), fill=INK, anchor="rm")
    d.text((41, y0 - 16), "N", fill=INK, font=font(16, True), anchor="mm")
    items = [("#66a67a", "Low"), ("#ecd186", "High"), ("#55a9bf", "Water"), ("#2c6347", "Trees")]
    if edits:
        items.extend([("#644535", "Placed"), ("#c75031", "Carved")])
    for j, (color, label) in enumerate(items):
        a, b = x0 + j * 117, y0 + scale * h + 30
        d.rectangle((a, b, a + 18, b + 18), fill=color)
        d.text((a + 27, b), label, fill=INK, font=font(15))
    return im


def section(site, axis, value, bottom, top, edits=None):
    if axis not in ("x", "z") or not Y0 <= bottom <= top <= Y1:
        raise ValueError("剖面轴或 Y 范围有误")
    arr = site.slice(axis, value)[bottom - Y0 : top - Y0 + 1][::-1]
    h, w = arr.shape
    scale = max(4, min(26, 1340 // w, 1700 // h))
    base = site.z0 if axis == "x" else site.x0
    along = "Z" if axis == "x" else "X"
    im, d = sheet(
        max(810, 100 + w * scale),
        164 + h * scale,
        f"Section    /    {axis.upper()} = {value}",
        f"{along} increases to the right     /     Y {bottom} to {top}     /     Orange outlines mark excavated air",
    )
    for j, row in enumerate(arr):
        y = top - j
        for i, v in enumerate(row):
            x = base + i
            p = (value, y, x) if axis == "x" else (x, y, value)
            a, b = 68 + i * scale, 99 + j * scale
            st = site.palette[v]
            col = registry().color(st)[:3] if not st.is_air else "#e7f0ee"
            border = "#d46031" if edits and p in edits and st.is_air else PAPER
            d.rectangle((a, b, a + scale, b + scale), fill=col, outline=border)
            if i == 0 and y % max(2, 20 // scale) == 0:
                d.text((a - 12, b + scale // 2), str(y), fill=INK, anchor="rm", font=font(13))
            if j == h - 1 and i % max(4, 48 // scale) == 0:
                d.text((a + scale // 2, b + scale + 17), str(x), fill=INK, anchor="mm", font=font(13))
    return im


def iso(site, rot=2, scale=15, bounds=None, frame=None):
    """裁切表面以下有限深度。输出是施工示意，方块几何沿用 mcgen。"""
    t = Transform(rot)
    reg = registry()
    x0, z0, x1, z1 = bounds or (site.x0, site.z0, site.x1, site.z1)
    land = site.heightmap(x0, z0, x1, z1)
    g = land[land >= Y0]
    bottom, top = frame or (
        max(Y0, int(np.percentile(g, 5)) - 3) if g.size else Y0,
        int(site.heightmap(x0, z0, x1, z1, "top").max()),
    )
    if top < bottom:
        raise ValueError("当前区域没有可见方块")
    scale = min(scale, 1950 / (x1 - x0 + z1 - z0 + 2))
    s = scale * 2
    corners = [t.vec((x - x0, 0, z - z0)) for x in (x0, x1) for z in (z0, z1)]
    u = min(x - z - 1 for x, _, z in corners)
    v = min((x + z) * 0.5 for x, _, z in corners) - (top - bottom + 1)
    width = int((max(x - z + 1 for x, _, z in corners) - u) * s * 0.866) + 72
    height = int((max((x + z) * 0.5 + 1 for x, _, z in corners) - v) * s) + 72
    im = Image.new("RGB", (width, height), "#eff1e9")
    d = ImageDraw.Draw(im, "RGBA")

    def project(x, y, z):
        return (36 + (x - z - u) * s * 0.866, 36 + ((x + z) * 0.5 - y - v) * s)

    palette = [t.state(st) for st in site.palette]
    ids = site.region((x0, bottom, z0), (x1, top, z1))
    keep = np.array(
        [
            not st.is_air
            and st.short
            not in {"short_grass", "tall_grass", "seagrass", "tall_seagrass", "kelp", "kelp_plant"}
            for st in palette
        ]
    )
    grid = {}
    for y, z, x in np.argwhere(keep[ids]).tolist():
        grid[t.vec((x, y, z))] = palette[ids[y, z, x]]
    heights = {}
    for x, y, z in grid:
        heights[x, z] = max(y, heights.get((x, z), -1))
    colors = {
        "grass_block": (153, 175, 88),
        "short_grass": (159, 171, 74),
        "water": (68, 152, 179),
        "dirt": (151, 109, 75),
        "stone": (135, 137, 132),
        "acacia_leaves": (105, 143, 66),
        "oak_leaves": (83, 138, 66),
        "lantern": (255, 181, 54),
        "white_stained_glass": (173, 214, 218),
        "glass": (173, 214, 218),
        "glass_pane": (190, 224, 220),
    }
    geom = {st: boxes(st) for st in palette}
    opaque = {st for st in palette if is_opaque(st) or st.short == "water"}

    def covers(p):
        return grid.get(p) in opaque

    for (x, y, z), st in sorted(grid.items(), key=lambda it: sum(it[0])):
        full = st in opaque
        show_top = not full or not covers((x, y + 1, z))
        show_x = not full or not covers((x + 1, y, z))
        show_z = not full or not covers((x, y, z + 1))
        if not (show_top or show_x or show_z):
            continue
        col = colors.get(st.short, reg.color(st)[:3])
        alpha = 160 if "glass" in st.short else 255
        if st.short in ("water", "grass_block", "dirt", "stone") or st.short.endswith("_leaves"):
            col = shade(col, 0.955 + ((x * 47 + z * 17 + y * 13) % 11) * 0.009)
        if st.short == "water":
            depth = 1
            while depth < 9 and grid.get((x, y - depth, z)) == st:
                depth += 1
            col = shade(col, 1.13 - 0.041 * depth)
        shadow = any(heights.get((x - i // 2, z + i), -1) > y + i for i in range(1, 10))
        if shadow and st.short != "lantern":
            col = shade(col, 0.79)
        for a, b, c, e, f, g in geom[st]:
            a, b, c, e, f, g = a + x, b + y, c + z, e + x, f + y, g + z

            def face(pts, bright):
                color = shade(col, bright)
                d.polygon(
                    [project(*p) for p in pts],
                    fill=(*color, alpha),
                    outline=(*shade(color, 0.75), 110) if not full or st.short not in colors else None,
                )

            if show_x:
                face([(e, b, c), (e, b, g), (e, f, g), (e, f, c)], 0.68)
            if show_z:
                face([(a, b, g), (e, b, g), (e, f, g), (a, f, g)], 0.86)
            if st.short == "grass_block":
                grass = col
                col = (142, 112, 77)
                if show_x:
                    face([(e, b, c), (e, b, g), (e, f - 0.28, g), (e, f - 0.28, c)], 0.74)
                if show_z:
                    face([(a, b, g), (e, b, g), (e, f - 0.28, g), (a, f - 0.28, g)], 0.87)
                col = grass
            if show_top:
                face([(a, f, c), (e, f, c), (e, f, g), (a, f, g)], 1.09)
    return im.resize((width // 2, height // 2), Image.Resampling.LANCZOS)
