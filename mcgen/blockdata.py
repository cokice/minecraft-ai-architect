"""方块状态的解析、格式化与校验。

校验唯一依据：data/<version>/blocks.json（官方数据生成器产物）。
"""
from __future__ import annotations

import difflib
import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VERSION = "26.2"


@dataclass(frozen=True)
class BlockState:
    """不可变方块状态。name 总是带命名空间，如 minecraft:oak_stairs。"""
    name: str
    props: tuple[tuple[str, str], ...] = ()

    @staticmethod
    def make(name: str, props: dict[str, str] | None = None) -> "BlockState":
        if ":" not in name:
            name = "minecraft:" + name
        return BlockState(name, tuple(sorted((props or {}).items())))

    @staticmethod
    def parse(s: str) -> "BlockState":
        """解析 'oak_stairs[facing=east,half=bottom]'。语法错误抛 ValueError。"""
        s = s.strip()
        if "[" in s:
            if not s.endswith("]"):
                raise ValueError(f"方块状态语法错误（缺少 ']'）: {s!r}")
            name, rest = s[:-1].split("[", 1)
            props = {}
            if rest.strip():
                for part in rest.split(","):
                    if "=" not in part:
                        raise ValueError(f"方块状态语法错误（'{part}' 缺少 '='）: {s!r}")
                    k, v = part.split("=", 1)
                    k, v = k.strip(), v.strip()
                    if k in props:
                        raise ValueError(f"方块状态中属性 '{k}' 重复: {s!r}")
                    props[k] = v
        else:
            name, props = s, {}
        name = name.strip()
        if not name:
            raise ValueError(f"方块名为空: {s!r}")
        return BlockState.make(name, props)

    @property
    def short(self) -> str:
        return self.name.split(":", 1)[1] if self.name.startswith("minecraft:") else self.name

    @property
    def p(self) -> dict[str, str]:
        return dict(self.props)

    def get(self, key: str, default: str | None = None) -> str | None:
        for k, v in self.props:
            if k == key:
                return v
        return default

    def with_(self, **kw: str) -> "BlockState":
        d = self.p
        d.update({k: str(v) for k, v in kw.items()})
        return BlockState(self.name, tuple(sorted(d.items())))

    def with_props(self, d: dict[str, str]) -> "BlockState":
        return BlockState(self.name, tuple(sorted(d.items())))

    def __str__(self) -> str:
        if not self.props:
            return self.short
        return f"{self.short}[{','.join(f'{k}={v}' for k, v in self.props)}]"

    def full(self) -> str:
        """带命名空间的完整字符串（导出用）。"""
        if not self.props:
            return self.name
        return f"{self.name}[{','.join(f'{k}={v}' for k, v in self.props)}]"

    @property
    def is_air(self) -> bool:
        return self.name in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")


AIR = BlockState.make("air")


class StateError(ValueError):
    """方块状态非法。message 面向 LLM：说明哪里错、合法值是什么。"""


class BlockRegistry:
    def __init__(self, version: str = DEFAULT_VERSION):
        d = ROOT / "data" / version
        if not (d / "blocks.json").exists():
            raise FileNotFoundError(f"缺少 {d / 'blocks.json'}，先运行 python tools/fetch_data.py --version {version}")
        self.version = version
        raw = json.loads((d / "blocks.json").read_text(encoding="utf-8"))
        self.props: dict[str, dict[str, list[str]]] = {}
        self.defaults: dict[str, dict[str, str]] = {}
        for name, info in raw.items():
            self.props[name] = info.get("properties", {})
            default = next((s for s in info["states"] if s.get("default")), info["states"][0])
            self.defaults[name] = default.get("properties", {})
        self.info = json.loads((d / "version.json").read_text(encoding="utf-8"))
        self.data_version: int = self.info["data_version"]
        cpath = d / "colors.json"
        self.colors: dict[str, list[int]] = json.loads(cpath.read_text()) if cpath.exists() else {}
        self._short_names = [n.split(":", 1)[1] for n in self.props]

    def exists(self, name: str) -> bool:
        if ":" not in name:
            name = "minecraft:" + name
        return name in self.props

    def has_prop(self, state: BlockState, key: str) -> bool:
        return key in self.props.get(state.name, {})

    def suggest(self, short: str, n: int = 3) -> list[str]:
        return difflib.get_close_matches(short, self._short_names, n=n, cutoff=0.6)

    def normalize(self, state: BlockState) -> BlockState:
        """校验并补全默认属性；非法则抛 StateError（带原因与合法值）。"""
        if state.name not in self.props:
            sug = self.suggest(state.short)
            hint = f"，你是不是想写: {', '.join(sug)}" if sug else ""
            raise StateError(f"未知方块 '{state.short}'（{self.version} 中不存在）{hint}")
        legal = self.props[state.name]
        given = state.p
        for k, v in given.items():
            if k not in legal:
                if legal:
                    raise StateError(f"方块 '{state.short}' 没有属性 '{k}'，可用属性: {', '.join(legal)}")
                raise StateError(f"方块 '{state.short}' 没有任何属性，不能写 [{k}={v}]")
            if v not in legal[k]:
                raise StateError(f"方块 '{state.short}' 的属性 {k}={v} 非法，合法值: {', '.join(legal[k])}")
        full = dict(self.defaults[state.name])
        full.update(given)
        return state.with_props(full)

    def parse(self, s: str) -> BlockState:
        """解析 + 校验 + 补默认值。"""
        try:
            st = BlockState.parse(s)
        except ValueError as e:
            raise StateError(str(e)) from None
        return self.normalize(st)

    def color(self, state: BlockState) -> tuple[int, int, int, int]:
        c = self.colors.get(state.short)
        return tuple(c) if c else (255, 0, 255, 255)


@lru_cache(maxsize=4)
def registry(version: str = DEFAULT_VERSION) -> BlockRegistry:
    return BlockRegistry(version)
