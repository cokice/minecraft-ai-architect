"""预览渲染：等轴视图（4 个方向）、掀顶视图、逐层平面剖面图、ASCII 分层字符画。

只用每种方块的代表色（data/<ver>/colors.json，取自官方客户端纹理平均色），不贴图。
"""
from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .blockdata import BlockRegistry, BlockState
from .compiler import Result, Room
from .shapes import boxes, category, is_opaque
from .transform import DIR_VEC, HORIZ, Transform

Vec = tuple[int, int, int]
BG = (238, 240, 244)
C30, S30 = math.cos(math.pi / 6), math.sin(math.pi / 6)
VIEW_NAMES = {0: "SE", 1: "NE", 2: "NW", 3: "SW"}  # 模型顺时针转 rot 次后从东南方看 = 原模型从该方向看


def _font(size=12):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # 旧 Pillow
        return ImageFont.load_default()


def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


# ------------------------------------------------------------------ 等轴
def render_iso(cells: dict[Vec, BlockState], reg: BlockRegistry, rot=0, scale=14, title=None) -> Image.Image:
    t = Transform(rot)
    m = {}
    for p, st in cells.items():
        if st.is_air:
            continue
        m[t.vec(p)] = t.state(st)
    if not m:
        return Image.new("RGB", (200, 100), BG)

    def proj(x, y, z):
        return ((x - z) * C30 * scale, (x + z) * S30 * scale - y * scale)

    polys = []  # (depth, poly_points, fill_rgba, outline)
    for (x, y, z), st in m.items():
        col = reg.color(st)
        alpha = col[3] if len(col) > 3 else 255
        full = is_opaque(st)
        for b in boxes(st):
            x0, y0, z0, x1, y1, z1 = b
            X0, Y0, Z0, X1, Y1, Z1 = x + x0, y + y0, z + z0, x + x1, y + y1, z + z1
            depth = (X0 + X1) / 2 + (Y0 + Y1) / 2 + (Z0 + Z1) / 2
            faces = []
            if not (full and (x, y + 1, z) in m and is_opaque(m[(x, y + 1, z)])):
                faces.append(([(X0, Y1, Z0), (X1, Y1, Z0), (X1, Y1, Z1), (X0, Y1, Z1)], 1.0))
            if not (full and (x, y, z + 1) in m and is_opaque(m[(x, y, z + 1)])):
                faces.append(([(X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)], .78))
            if not (full and (x + 1, y, z) in m and is_opaque(m[(x + 1, y, z)])):
                faces.append(([(X1, Y0, Z0), (X1, Y0, Z1), (X1, Y1, Z1), (X1, Y1, Z0)], .6))
            for pts, f in faces:
                fill = _shade(col, f) + (max(alpha, 70),)
                polys.append((depth, [proj(*p) for p in pts], fill, full))
    xs = [p[0] for _, pts, _, _ in polys for p in pts]
    ys = [p[1] for _, pts, _, _ in polys for p in pts]
    pad = 20
    top = 28 if title else 0
    W = int(max(xs) - min(xs)) + 2 * pad
    H = int(max(ys) - min(ys)) + 2 * pad + top
    ox, oy = pad - min(xs), pad + top - min(ys)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    polys.sort(key=lambda q: q[0])
    for _, pts, fill, full in polys:
        pts = [(px + ox, py + oy) for px, py in pts]
        d.polygon(pts, fill=fill, outline=(_shade(fill, .55) + (150,)) if full else None)
    if title:
        d.text((8, 6), title, fill=(30, 30, 30), font=_font(16))
    _compass(d, W - 60, top + 30, rot)
    return img


def _compass(d: ImageDraw.ImageDraw, cx, cy, rot):
    """在等轴图上画北向箭头。"""
    t = Transform(rot)
    vx, _, vz = t.vec(DIR_VEC["north"])
    px, py = (vx - vz) * C30, (vx + vz) * S30
    n = math.hypot(px, py) or 1
    ex, ey = cx + px / n * 22, cy + py / n * 22
    d.line((cx, cy, ex, ey), fill=(200, 30, 30), width=3)
    d.text((ex - 4 + px / n * 8, ey - 8 + py / n * 8), "N", fill=(200, 30, 30), font=_font(14))


def combine(images: list[Image.Image], cols=2, gap=8) -> Image.Image:
    rows = math.ceil(len(images) / cols)
    cw = max(i.width for i in images)
    ch = max(i.height for i in images)
    out = Image.new("RGB", (cols * cw + (cols - 1) * gap, rows * ch + (rows - 1) * gap), (255, 255, 255))
    for k, im in enumerate(images):
        out.paste(im, ((k % cols) * (cw + gap), (k // cols) * (ch + gap)))
    return out


# ------------------------------------------------------------------ 平面图
def _arrow(d, x, y, s, facing, color):
    vx, _, vz = DIR_VEC[facing]
    cx, cy = x + s / 2, y + s / 2
    tip = (cx + vx * s * .38, cy + vz * s * .38)
    px, py = -vz, vx
    b1 = (cx - vx * s * .2 + px * s * .25, cy - vz * s * .2 + py * s * .25)
    b2 = (cx - vx * s * .2 - px * s * .25, cy - vz * s * .2 - py * s * .25)
    d.polygon([tip, b1, b2], fill=color)


def render_plan(grid_states: dict[Vec, BlockState], reg: BlockRegistry, lo: Vec, hi: Vec,
                y_lo: int, y_hi: int, cell=18, title="", rooms: list[Room] = (),
                mode="top", lights_up_to: int | None = None) -> Image.Image:
    """俯视平面。mode="top"：每列取 [y_lo, y_hi] 内最高的非空气方块（掀顶俯视）；
    mode="slice"：只画 y_hi 这一层，空格显示下一层的淡色（水平剖面）。"""
    ml, mt = 34, 30 + (20 if title else 0)
    nx, nz = hi[0] - lo[0] + 1, hi[2] - lo[2] + 1
    W, H = ml + nx * cell + 10, mt + nz * cell + 10
    tf = _font(15)
    if title:
        W = max(W, int(tf.getlength(title)) + 16)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img, "RGBA")
    f = _font(10)
    if title:
        d.text((6, 4), title, fill=(20, 20, 20), font=_font(15))
    for i in range(nx):
        if nx <= 40 or (lo[0] + i) % 2 == 0:
            d.text((ml + i * cell + 2, mt - 14), str(lo[0] + i), fill=(90, 90, 90), font=f)
    for k in range(nz):
        d.text((4, mt + k * cell + 3), str(lo[2] + k), fill=(90, 90, 90), font=f)
    for i in range(nx):
        for k in range(nz):
            x, z = lo[0] + i, lo[2] + k
            X, Y = ml + i * cell, mt + k * cell
            st, faded, yy = None, False, None
            if mode == "slice":
                s0 = grid_states.get((x, y_hi, z))
                if s0 is not None and not s0.is_air:
                    st, yy = s0, y_hi
                else:
                    s1 = grid_states.get((x, y_hi - 1, z))
                    if s1 is not None and not s1.is_air:
                        st, faded, yy = s1, True, y_hi - 1
            else:
                for y in range(y_hi, y_lo - 1, -1):
                    s0 = grid_states.get((x, y, z))
                    if s0 is not None and not s0.is_air:
                        st, yy = s0, y
                        break
            if st is None:
                d.rectangle((X, Y, X + cell, Y + cell), outline=(235, 235, 235))
                continue
            col = reg.color(st)[:3]
            if faded:
                col = tuple(int(c * .35 + 255 * .65) for c in col)
            elif mode == "top":
                col = _shade(col, .75 + .25 * (yy - y_lo) / max(1, y_hi - y_lo))
            cat = category(st)
            inset = 0 if cat in ("full", "glass", "leaves", "slab_bottom", "slab_top", "stairs", "carpet",
                                 "bed", "low", "plate") else cell * .22
            d.rectangle((X + inset, Y + inset, X + cell - inset, Y + cell - inset), fill=col)
            d.rectangle((X, Y, X + cell, Y + cell), outline=(205, 205, 205))
            fc = st.get("facing")
            if not faded and fc in HORIZ and cat not in ("full",):
                lum = sum(col) / 3
                _arrow(d, X, Y, cell, fc, (255, 255, 255, 220) if lum < 110 else (0, 0, 0, 200))
    if lights_up_to is not None:
        from .shapes import light_emission
        for i in range(nx):
            for k in range(nz):
                x, z = lo[0] + i, lo[2] + k
                if any((s0 := grid_states.get((x, y, z))) is not None and light_emission(s0) > 0
                       for y in range(y_lo, lights_up_to + 1)):
                    X, Y = ml + i * cell + cell / 2, mt + k * cell + cell / 2
                    r = cell * .22
                    d.ellipse((X - r, Y - r, X + r, Y + r), fill=(255, 215, 0, 230), outline=(120, 90, 0))
    for r in rooms:
        x0, z0 = ml + (r.lo[0] - lo[0]) * cell, mt + (r.lo[2] - lo[2]) * cell
        x1, z1 = ml + (r.hi[0] - lo[0] + 1) * cell, mt + (r.hi[2] - lo[2] + 1) * cell
        d.rectangle((x0, z0, x1, z1), outline=(220, 40, 40, 200), width=2)
        d.text((x0 + 3, z0 + 2), r.id, fill=(200, 20, 20), font=_font(11))
    return img


# ------------------------------------------------------------------ ASCII
_POOL = list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#%&*+=?@$!~^:;<>/|{}()")


def ascii_layers(res: Result) -> str:
    lo, hi = res.bbox()
    states = {p: c.state for p, c in res.grid.items()}
    used = Counter(st for st in states.values() if not st.is_air)
    chars: dict[BlockState, str] = {}
    taken = set(".")
    # 优先用方块名首字母（大写 = 最常见的状态）
    for st, _ in used.most_common():
        cand = [st.short[0].upper(), st.short[0].lower()] + [c for c in _POOL]
        for c in cand:
            if c not in taken:
                chars[st] = c
                taken.add(c)
                break
    width = 1 if len(chars) == len(used) else 2
    if width == 2:  # 字符不够：两字符编码
        chars = {st: f"{i:02X}"[-2:] for i, st in enumerate(used)}
    out = [f"# {res.name}  包围盒 {list(lo)} → {list(hi)}  （x 向右为东，z 向下为南；'.' = 空气/未放置）", ""]
    for y in range(lo[1], hi[1] + 1):
        out.append(f"== y = {y} ==")
        out.append("     " + "".join(f"{(x % 100):>{width}}"[-width:] if width == 2 else str(abs(x) % 10)
                                     for x in range(lo[0], hi[0] + 1)))
        for z in range(lo[2], hi[2] + 1):
            row = []
            for x in range(lo[0], hi[0] + 1):
                st = states.get((x, y, z))
                row.append(chars[st] if st is not None and not st.is_air else "." * width)
            out.append(f"{z:>4} " + "".join(row))
        out.append("")
    out.append("== 图例（字符 → 完整方块状态，数量） ==")
    for st, c in sorted(chars.items(), key=lambda kv: kv[1]):
        out.append(f"  {c}  {st}  ×{used[st]}")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ 总入口
def floors(res: Result) -> list[tuple[int, int, list[Room]]]:
    """按房间最低 y 分组：[(站立层 y, 该层顶 y, 房间列表)]。"""
    g: dict[int, list[Room]] = {}
    for r in res.rooms:
        g.setdefault(r.lo[1], []).append(r)
    return [(y, max(r.hi[1] for r in rs), rs) for y, rs in sorted(g.items())]


def render_all(res: Result, reg: BlockRegistry, out_dir: Path, scale=14) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    states = {p: c.state for p, c in res.grid.items()}
    lo, hi = res.bbox()
    # 1) 外观 4 视角
    views = []
    for rot in range(4):
        im = render_iso(states, reg, rot, scale, f"exterior from {VIEW_NAMES[rot]}")
        p = out_dir / f"exterior_{VIEW_NAMES[rot]}.png"
        im.save(p)
        paths.append(p)
        views.append(im)
    combine(views).save(out_dir / "exterior_all.png")
    paths.append(out_dir / "exterior_all.png")
    fl = floors(res)
    # 2) 掀顶：去掉 roof 标签与顶层天花板以上
    if fl:
        top_cut = fl[-1][1]
        roofless = {p: c.state for p, c in res.grid.items() if c.tag != "roof" and p[1] <= top_cut}
        ims = [render_iso(roofless, reg, r, scale, f"roof removed, from {VIEW_NAMES[r]}") for r in (0, 2)]
        combine(ims).save(out_dir / "roofless.png")
        paths.append(out_dir / "roofless.png")
    # 3) 每层“娃娃屋”剖切（墙只保留到膝盖高，家具完整）+ 俯视平面
    for n, (fy, ftop, rooms) in enumerate(fl, 1):
        cut = {}
        for p, c in res.grid.items():
            if p[1] < fy - 1 or p[1] > ftop:
                continue
            if c.tag == "furniture" or c.tag == "block" or p[1] <= fy:
                cut[p] = c.state
        ims = [render_iso(cut, reg, r, scale + 4, f"floor {n} (y={fy}..{ftop}) cutaway, from {VIEW_NAMES[r]}")
               for r in (0, 2)]
        p = out_dir / f"floor{n}_cutaway.png"
        combine(ims).save(p)
        paths.append(p)
        plan = render_plan(states, reg, lo, hi, fy - 1, fy + 1,
                           title=f"floor {n} plan: cut at y={fy + 1} (yellow dot = light up to y={ftop})",
                           rooms=rooms, mode="top", lights_up_to=ftop)
        p = out_dir / f"floor{n}_plan.png"
        plan.save(p)
        paths.append(p)
    # 4) 每个 y 的水平剖面图合成一张
    panels = [render_plan(states, reg, lo, hi, y, y, cell=14, title=f"y = {y}",
                          rooms=[r for r in res.rooms if r.lo[1] <= y <= r.hi[1]], mode="slice")
              for y in range(lo[1], hi[1] + 1)]
    sheet = combine(panels, cols=min(4, len(panels)))
    sheet.save(out_dir / "layers.png")
    paths.append(out_dir / "layers.png")
    return paths
