"""建筑规格 JSON → 体素网格。

写入顺序（后写覆盖先写，写什么得到什么）：
    0 shell      外壳原语（box / hollow_box / line）
    1 rooms      房间地板（若房间指定 floor）
    2 openings   开洞 + 门窗
    3 furniture  家具预制件（预制件里的 air 只在 replaces_shell 的预制件中生效）
    4 blocks     单方块
    之后：多格方块补全 → 栅栏/玻璃板/墙自动连接 → 全量状态复核
只报告工具层面的错误：方块名/状态非法、格式错误、未知预制件、多格方块无法补全。
"""
from __future__ import annotations

import difflib
from collections import Counter
from dataclasses import dataclass, field

from .blockdata import AIR, BlockRegistry, BlockState, StateError
from .multiblock import companions, part_label
from .prefab import Prefab
from .shapes import category, is_opaque, is_solid_support
from .shell import box, hollow_box, line
from .transform import DIR_VEC, HORIZ, OPPOSITE

Vec = tuple[int, int, int]
SHELL, ROOMS, OPENINGS, FURNITURE, BLOCKS = range(5)
TOP_KEYS = {"name", "description", "mc_version", "ground_y", "palette", "shell", "rooms", "openings",
            "furniture", "blocks", "author"}


@dataclass
class Cell:
    state: BlockState
    layer: int
    source: str
    tag: str = "shell"
    group: str | None = None


@dataclass
class Issue:
    level: str          # error / warning / info
    code: str
    source: str         # JSON 路径，如 furniture[3] (double_bed)
    pos: Vec | None
    msg: str

    def __str__(self):
        at = f" @ {list(self.pos)}" if self.pos is not None else ""
        return f"[{self.level.upper()} {self.code}] {self.source}{at}: {self.msg}"

    def to_json(self):
        return {"level": self.level, "code": self.code, "source": self.source,
                "pos": list(self.pos) if self.pos is not None else None, "message": self.msg}


@dataclass
class Room:
    id: str
    purpose: str
    lo: Vec
    hi: Vec
    min_light: int = 1

    def contains(self, p: Vec) -> bool:
        return all(self.lo[i] <= p[i] <= self.hi[i] for i in range(3))


@dataclass
class Result:
    name: str
    grid: dict[Vec, Cell]
    issues: list[Issue]
    rooms: list[Room]
    ground_y: int
    stats: dict = field(default_factory=dict)

    @property
    def errors(self):
        return [i for i in self.issues if i.level == "error"]

    def solid_cells(self):
        return {p: c for p, c in self.grid.items() if not c.state.is_air}

    def bbox(self):
        """包围盒：所有写入的格子，包括显式空气（只挖空的地下室/井也要导出）。"""
        pts = list(self.grid) or [(0, 0, 0)]
        lo = tuple(min(p[i] for p in pts) for i in range(3))
        hi = tuple(max(p[i] for p in pts) for i in range(3))
        return lo, hi


class Compiler:
    def __init__(self, spec: dict, reg: BlockRegistry, lib: dict[str, Prefab]):
        self.spec = spec
        self.reg = reg
        self.lib = lib
        self.grid: dict[Vec, Cell] = {}
        self.issues: list[Issue] = []
        self.rooms: list[Room] = []
        self.palette: dict[str, str] = {}
        self._cache: dict[str, BlockState | StateError] = {}

    # ------------------------------------------------------------ 工具
    def err(self, code, source, pos, msg):
        self.issues.append(Issue("error", code, source, pos, msg))

    def warn(self, code, source, pos, msg):
        self.issues.append(Issue("warning", code, source, pos, msg))

    def info(self, code, source, pos, msg):
        self.issues.append(Issue("info", code, source, pos, msg))

    def resolve_alias(self, s: str) -> str:
        if not isinstance(s, str) or not s.startswith("$"):
            return s
        name, _, rest = s[1:].partition("[")
        if name not in self.palette:
            raise StateError(f"palette 中没有别名 '${name}'，已有: {', '.join('$' + k for k in self.palette) or '（空）'}")
        base = self.palette[name]
        if not rest:
            return base
        extra = rest.rstrip("]")
        if "[" in base:
            return base[:-1] + "," + extra + "]"
        return f"{base}[{extra}]"

    def state(self, s, source: str, pos: Vec | None) -> BlockState | None:
        """解析 + 校验；失败记录错误（带位置与原因）并返回 None。同一错误字符串只详细报告一次。"""
        if not isinstance(s, str):
            self.err("E_TYPE", source, pos, f"方块状态必须是字符串，收到 {s!r}")
            return None
        key = s
        if key not in self._cache:
            try:
                self._cache[key] = self.reg.parse(self.resolve_alias(s))
            except StateError as e:
                self._cache[key] = e
        v = self._cache[key]
        if isinstance(v, StateError):
            self.err("E_STATE", source, pos, f"'{s}' → {v}")
            return None
        return v

    def vec(self, obj: dict, key: str, source: str, required=True) -> Vec | None:
        v = obj.get(key)
        if v is None:
            if required:
                self.err("E_SCHEMA", source, None, f"缺少字段 '{key}'（应为 [x, y, z] 整数数组）")
            return None
        if not (isinstance(v, list) and len(v) == 3 and all(isinstance(c, int) for c in v)):
            self.err("E_SCHEMA", source, None, f"字段 '{key}' 应为 [x, y, z] 整数数组，收到 {v!r}")
            return None
        return tuple(v)

    def put(self, pos: Vec, st: BlockState, layer: int, source: str, tag: str,
            group: str | None = None, replaces_shell=False) -> bool:
        if layer == FURNITURE and st.is_air and not replaces_shell:
            return False
        self.grid[pos] = Cell(st, layer, source, tag, group)
        return True

    def section(self, key: str) -> list:
        """取顶层数组字段；类型不对的条目报 E_SCHEMA 并替换成 {}（保持下标不变）。"""
        v = self.spec.get(key, [])
        if v is None:
            v = []
        if not isinstance(v, list):
            self.err("E_SCHEMA", key, None, f"'{key}' 应为数组，收到 {type(v).__name__}")
            return []
        out = []
        for i, item in enumerate(v):
            if not isinstance(item, dict):
                self.err("E_SCHEMA", f"{key}[{i}]", None, f"条目应为对象，收到 {item!r}")
                out.append({"__skip__": True})
            else:
                out.append(item)
        return out

    # ------------------------------------------------------------ 主流程
    def compile(self) -> Result:
        sp = self.spec
        name = sp.get("name") or "building"
        for k in sp:
            if k not in TOP_KEYS:
                self.warn("W_SCHEMA", k, None, f"未知顶层字段 '{k}'（会被忽略）。可用: {', '.join(sorted(TOP_KEYS))}")
        if sp.get("mc_version") and sp["mc_version"] != self.reg.version:
            self.warn("W_VERSION", "mc_version", None,
                      f"spec 声明 {sp['mc_version']}，但校验数据是 {self.reg.version}")
        pal = sp.get("palette", {})
        if not isinstance(pal, dict) or not all(isinstance(v, str) for v in pal.values()):
            self.err("E_SCHEMA", "palette", None, "palette 应为 {别名: 方块状态字符串}")
            pal = {}
        self.palette = dict(pal)
        self.do_shell(self.section("shell"))
        self.do_rooms(self.section("rooms"))
        self.do_openings(self.section("openings"))
        self.do_furniture(self.section("furniture"))
        self.do_blocks(self.section("blocks"))
        self.complete_multiblocks()
        self.auto_connect()
        self.final_validate()
        ground_y = sp.get("ground_y", 0)
        res = Result(name, self.grid, self.issues, self.rooms, ground_y)
        order = {"error": 0, "warning": 1, "info": 2}
        res.issues.sort(key=lambda i: order[i.level])
        solid = res.solid_cells()
        res.stats = {"blocks": len(solid), "unique_states": len({c.state for c in solid.values()}),
                     "by_block": Counter(c.state.short for c in solid.values()).most_common()}
        return res

    # ------------------------------------------------------------ 0 外壳
    def do_shell(self, items):
        for i, prim in enumerate(items):
            if prim.get("__skip__"):
                continue
            t = prim.get("type")
            src = f"shell[{i}] {t}"
            try:
                cells = self._shell_cells(prim, src)
            except (KeyError, ValueError, StateError) as e:
                self.err("E_SCHEMA", src, None, str(e))
                continue
            if cells is None:
                continue
            for pos, s, tag in cells:
                st = self.state(s, src, pos)
                if st is not None:
                    self.put(pos, st, SHELL, src, tag)

    def _shell_cells(self, prim, src):
        t = prim.get("type")
        if t not in ("box", "hollow_box", "line"):
            raise ValueError(f"未知外壳类型 '{t}'，可选 box / hollow_box / line")
        frm, to = self.vec(prim, "from", src), self.vec(prim, "to", src)
        if frm is None or to is None:
            return None
        if "block" not in prim:
            raise ValueError("缺少字段 'block'")
        tag = prim.get("tag", "shell")
        if not isinstance(tag, str):
            raise ValueError("字段 'tag' 应为字符串")
        if t == "box":
            return box(frm, to, prim["block"], tag=tag)
        if t == "line":
            return line(frm, to, prim["block"], tag=tag)
        opens = prim.get("open", [])
        bad = [f for f in opens if f not in ("top", "bottom", "north", "south", "east", "west")]
        if bad:
            raise ValueError(f"open 只能包含 top/bottom/north/south/east/west，收到 {bad}")
        return hollow_box(frm, to, prim["block"], floor=prim.get("floor"), ceiling=prim.get("ceiling"),
                          corners=prim.get("corners"), open_faces=opens, tag=tag)

    # ------------------------------------------------------------ 1 房间
    def do_rooms(self, items):
        seen = set()
        for i, r in enumerate(items):
            if r.get("__skip__"):
                continue
            src = f"rooms[{i}] {r.get('id', '?')}"
            lo, hi = self.vec(r, "from", src), self.vec(r, "to", src)
            if lo is None or hi is None:
                continue
            rid = r.get("id") or f"room{i}"
            if rid in seen:
                self.err("E_SCHEMA", src, None, f"房间 id '{rid}' 重复")
            seen.add(rid)
            lo, hi = tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi))
            room = Room(rid, r.get("purpose", "other"), lo, hi, r.get("min_light", 1))
            self.rooms.append(room)
            if r.get("floor"):
                for x in range(lo[0], hi[0] + 1):
                    for z in range(lo[2], hi[2] + 1):
                        pos = (x, lo[1] - 1, z)
                        st = self.state(r["floor"], src + " floor", pos)
                        if st is None:
                            break
                        self.put(pos, st, ROOMS, src, "room")

    # ------------------------------------------------------------ 2 门窗
    def do_openings(self, items):
        for i, o in enumerate(items):
            if o.get("__skip__"):
                continue
            t = o.get("type")
            src = f"openings[{i}] {t}"
            if t == "door":
                pos = self.vec(o, "pos", src)
                facing = o.get("facing")
                if pos is None:
                    continue
                if facing not in HORIZ:
                    self.err("E_SCHEMA", src, pos, f"门的 facing（墙的朝外方向）必须是 {HORIZ} 之一，收到 {facing!r}")
                    continue
                try:
                    block = self.resolve_alias(o.get("block", "oak_door"))
                except StateError as e:
                    self.err("E_STATE", src, pos, str(e))
                    continue
                hinge = o.get("hinge", "left")
                width = 2 if o.get("double") else 1
                for w in range(width):
                    # 双开门：第二扇在“面朝屋内时的右手边”，铰链镜像
                    inward = OPPOSITE[facing]
                    from .transform import cw
                    dx, _, dz = DIR_VEC[cw(inward)]
                    p = (pos[0] + dx * w, pos[1], pos[2] + dz * w)
                    h = hinge if w == 0 else ("right" if hinge == "left" else "left")
                    st = self.state(f"{block}[facing={inward},half=lower,hinge={h},open=false]", src, p)
                    if st is None:
                        break
                    if not st.short.endswith("_door"):
                        self.err("E_STATE", src, p, f"门的 block 应为 *_door，收到 {st.short}")
                        break
                    up = (p[0], p[1] + 1, p[2])
                    self.put(p, st, OPENINGS, src, "door")
                    self.put(up, st.with_(half="upper"), OPENINGS, src, "door")
            elif t in ("window", "hole"):
                frm, to = self.vec(o, "from", src), self.vec(o, "to", src)
                if frm is None or to is None:
                    continue
                block = "air" if t == "hole" else o.get("block", "glass_pane")
                for pos, s, _ in box(frm, to, block):
                    st = self.state(s, src, pos)
                    if st is None:
                        break
                    self.put(pos, st, OPENINGS, src, "window" if t == "window" else "hole")
            else:
                self.err("E_SCHEMA", src, None, f"未知开口类型 '{t}'，可选 door / window / hole")

    # ------------------------------------------------------------ 3 家具
    def do_furniture(self, items):
        for i, f in enumerate(items):
            if f.get("__skip__"):
                continue
            name = f.get("prefab")
            src = f"furniture[{i}] ({name})"
            if name not in self.lib:
                sug = difflib.get_close_matches(str(name), list(self.lib), n=3, cutoff=0.4)
                self.err("E_PREFAB", src, None, f"未知预制件 '{name}'" +
                         (f"，你是不是想写: {', '.join(sug)}" if sug else "") + "（完整列表见 docs/prefabs.md）")
                continue
            pos = self.vec(f, "pos", src)
            if pos is None:
                continue
            facing = f.get("facing", "north")
            if facing not in HORIZ:
                self.err("E_SCHEMA", src, pos, f"facing（家具正面朝向）必须是 {HORIZ} 之一，收到 {facing!r}")
                continue
            mirror = f.get("mirror") or None
            if mirror is True:
                mirror = "x"
            if mirror not in (None, "x", "z"):
                self.err("E_SCHEMA", src, pos, f"mirror 只能是 false / true / \"x\" / \"z\"，收到 {mirror!r}")
                continue
            p = self.lib[name]
            replace = f.get("replace", {})
            if not isinstance(replace, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                                        for k, v in replace.items()):
                self.err("E_SCHEMA", src, pos, "replace 应为 {\"原子串\": \"新子串\"}")
                continue
            group = f"furniture[{i}]"
            align = f.get("align", "corner")
            if align not in ("corner", "anchor"):
                self.err("E_SCHEMA", src, pos, f"align 只能是 \"corner\"（pos=占地最小角，默认）或 \"anchor\"（pos=锚点），收到 {align!r}")
                continue
            for wpos, st in p.placed(pos, facing, mirror, align=align):
                if replace and not st.is_air:
                    nm = st.short
                    for a, b in replace.items():
                        nm = nm.replace(a, b)
                    if nm != st.short:
                        try:
                            st = self.reg.normalize(BlockState(f"minecraft:{nm}", st.props))
                        except StateError as e:
                            self.err("E_STATE", src, wpos, f"replace 后得到非法方块: {e}")
                            continue
                self.put(wpos, st, FURNITURE, src, "furniture", group, p.replaces_shell)

    # ------------------------------------------------------------ 4 单方块
    def do_blocks(self, items):
        for i, b in enumerate(items):
            if b.get("__skip__"):
                continue
            src = f"blocks[{i}]"
            frm = self.vec(b, "pos", src)
            if frm is None:
                continue
            to = self.vec(b, "to", src, required=False) or frm
            for pos, s, _ in box(frm, to, b.get("state", "")):
                st = self.state(s, src, pos)
                if st is None:
                    break
                self.put(pos, st, BLOCKS, src, b.get("tag", "block"))

    # ------------------------------------------------------------ 多格方块
    def complete_multiblocks(self):
        for pos, snap in list(self.grid.items()):
            cell = self.grid.get(pos)
            if cell is not snap:  # 已被前面的补全覆盖或移除，快照过期
                continue
            st = cell.state
            for (dx, dy, dz), cst in companions(st):
                t = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
                cur = self.grid.get(t)
                if cur is None or cur.state.is_air:
                    # 空位（含被显式挖空的位置）直接补全：门/床必须完整
                    self.grid[t] = Cell(cst, cell.layer, cell.source, cell.tag, cell.group)
                elif cur.state == cst:
                    continue
                elif cur.layer < cell.layer:
                    # 与普通写入一致：后写的层覆盖先写的层
                    self.grid[t] = Cell(cst, cell.layer, cell.source, cell.tag, cell.group)
                else:
                    self.err("E_MULTIBLOCK", cell.source, pos,
                             f"{part_label(st)} {st} 需要另一半 {part_label(cst)} 放在 {list(t)}，"
                             f"但该处已是 {cur.state}（{cur.source}）。已移除这一半以免出现半张床/半扇门")
                    self.grid[pos] = Cell(AIR, cell.layer, cell.source + " (已移除)", cell.tag, cell.group)
        # 完整性复核
        for pos, cell in self.grid.items():
            for (dx, dy, dz), cst in companions(cell.state):
                t = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
                other = self.grid.get(t)
                if other is None or other.state != cst:
                    self.err("E_MULTIBLOCK", cell.source, pos,
                             f"{part_label(cell.state)} 不完整：{list(t)} 应为 {cst}，实际 {other.state if other else '空'}")

    # ------------------------------------------------------------ 自动连接
    def auto_connect(self):
        for pos, cell in self.grid.items():
            st = cell.state
            c = category(st)
            if c not in ("pane", "fence", "wall"):
                continue
            props = st.p
            conn = {}
            for d in ("north", "east", "south", "west"):
                if d not in props:
                    continue
                dx, _, dz = DIR_VEC[d]
                nb = self.grid.get((pos[0] + dx, pos[1], pos[2] + dz))
                conn[d] = nb is not None and self._connects(st, nb.state, d)
            if c == "wall":
                above = self.grid.get((pos[0], pos[1] + 1, pos[2]))
                tall = above is not None and is_opaque(above.state)
                for d, v in conn.items():
                    props[d] = ("tall" if tall else "low") if v else "none"
                straight = conn == {"north": True, "south": True, "east": False, "west": False} or \
                    conn == {"north": False, "south": False, "east": True, "west": True}
                props["up"] = "false" if straight and not tall else "true"
            else:
                for d, v in conn.items():
                    props[d] = "true" if v else "false"
            cell.state = st.with_props(props)

    def _connects(self, st: BlockState, nb: BlockState, d: str) -> bool:
        if nb.is_air:
            return False
        c, nc = category(st), category(nb)
        if nc == "fence_gate":
            f = nb.get("facing")
            return (f in ("north", "south")) != (d in ("north", "south"))
        if c == "pane":
            return nc in ("pane", "wall") or is_solid_support(nb)
        if c == "fence":
            if nc == "fence":
                return (st.short == "nether_brick_fence") == (nb.short == "nether_brick_fence")
            return is_solid_support(nb)
        if c == "wall":
            return nc in ("wall", "pane") or is_solid_support(nb)
        return False

    # ------------------------------------------------------------ 复核
    def final_validate(self):
        for pos, cell in self.grid.items():
            try:
                cell.state = self.reg.normalize(cell.state)
            except StateError as e:
                self.err("E_INTERNAL", cell.source, pos, f"变换后状态非法（编译器缺陷）：{e}")


def compile_spec(spec: dict, reg: BlockRegistry, lib: dict[str, Prefab]) -> Result:
    if not isinstance(spec, dict):
        return Result("building", {}, [Issue("error", "E_SCHEMA", "spec", None, "spec 顶层应为 JSON 对象")], [], 0,
                      {"blocks": 0, "unique_states": 0, "by_block": []})
    c = Compiler(spec, reg, lib)
    try:
        return c.compile()
    except Exception as e:  # noqa: BLE001  编译器缺陷或未覆盖的输入形状
        c.err("E_INTERNAL", "compile", None, f"编译中断：{type(e).__name__}: {e}")
        name = spec.get("name") if isinstance(spec.get("name"), str) else "building"
        return Result(name, c.grid, c.issues, c.rooms, spec.get("ground_y", 0) if isinstance(spec.get("ground_y"), int) else 0,
                      {"blocks": 0, "unique_states": 0, "by_block": []})
