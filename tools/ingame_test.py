"""实机验证：用官方 26.x 服务端加载导出文件并逐格比对。

    python tools/ingame_test.py examples/tiny_hut.json --accept-eula

需要显式 --accept-eula（等于接受 Minecraft EULA: https://aka.ms/MinecraftEULA）。
流程：新建超平坦测试世界 → 放入 .nbt 与数据包 → 启动服务端（仅 127.0.0.1）→
  A. /place template 放在 x=0；B. /function 放在 x=OFFSET
  → 对每个非空气方块执行 `execute if block x y z <完整状态>`，统计通过/失败 → 关服。
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from compile import main as compile_main, safe_name  # noqa: E402
from mcgen.blockdata import DEFAULT_VERSION, registry  # noqa: E402
from mcgen.compiler import compile_spec  # noqa: E402
from mcgen.prefab import load_library  # noqa: E402
from tools.fetch_data import find_java  # noqa: E402

SURFACE_Y = -61  # 超平坦默认地表（草方块）所在 y


class Server:
    def __init__(self, java, jar, cwd):
        self.p = subprocess.Popen([java, "-Xmx2G", "-jar", str(jar), "--nogui"], cwd=cwd,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", bufsize=1)
        self.lines: list[str] = []
        self.lock = threading.Lock()
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self):
        for line in self.p.stdout:
            with self.lock:
                self.lines.append(line.rstrip("\n"))

    def send(self, cmd):
        self.p.stdin.write(cmd + "\n")
        self.p.stdin.flush()

    def wait_for(self, needle, timeout=300, start=0):
        t0 = time.time()
        while time.time() - t0 < timeout:
            with self.lock:
                for i in range(start, len(self.lines)):
                    if needle in self.lines[i]:
                        return i
            if self.p.poll() is not None:
                raise RuntimeError("服务端已退出:\n" + "\n".join(self.lines[-40:]))
            time.sleep(0.2)
        raise TimeoutError(f"等待 {needle!r} 超时:\n" + "\n".join(self.lines[-40:]))

    def mark(self):
        with self.lock:
            return len(self.lines)

    def since(self, i):
        with self.lock:
            return self.lines[i:]


def check_blocks(srv: Server, cells, origin, label):
    """逐格 execute if block。返回 (通过, 失败列表)。"""
    m = srv.mark()
    order = []
    for (x, y, z), st in cells:
        wx, wy, wz = x + origin[0], y + origin[1], z + origin[2]
        order.append(((wx, wy, wz), st))
        srv.send(f"execute if block {wx} {wy} {wz} {st.full()}")
    srv.send(f"say END_{label}")
    srv.wait_for(f"END_{label}", start=m, timeout=600)
    results = [ln for ln in srv.since(m) if "Test passed" in ln or "Test failed" in ln]
    fails = [order[i] for i, ln in enumerate(results) if "Test failed" in ln]
    return len(results) - len(fails), fails, len(results)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--version", default=DEFAULT_VERSION)
    ap.add_argument("--accept-eula", action="store_true")
    ap.add_argument("--offset", type=int, default=48, help="函数放置相对结构放置的 x 偏移")
    args = ap.parse_args()
    if not args.accept_eula:
        raise SystemExit("需要 --accept-eula（接受 Minecraft EULA: https://aka.ms/MinecraftEULA）")
    sys.stdout.reconfigure(encoding="utf-8")

    reg = registry(args.version)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    res = compile_spec(spec, reg, load_library(reg))
    name = safe_name(res.name)
    out = ROOT / "out" / name
    if compile_main([args.spec, "--no-render", "--version", args.version]) != 0:
        raise SystemExit("编译/导出失败")

    sv = ROOT / "cache" / args.version / "server_test"
    if sv.exists():
        shutil.rmtree(sv)
    (sv / "world" / "generated" / "minecraft" / "structure").mkdir(parents=True)
    shutil.copy(out / f"{name}.nbt", sv / "world" / "generated" / "minecraft" / "structure" / f"{name}.nbt")
    shutil.copytree(out / "datapack" / f"mcgen_{name}", sv / "world" / "datapacks" / f"mcgen_{name}")
    (sv / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    (sv / "server.properties").write_text("\n".join([
        "level-type=minecraft\\:flat", "online-mode=false", "server-ip=127.0.0.1", "server-port=25599",
        "spawn-protection=0", "max-players=1", "generate-structures=false", "view-distance=4",
        "simulation-distance=4", "enable-rcon=false", "enable-query=false", "motd=mcgen-test",
        "spawn-monsters=false"]) + "\n", encoding="utf-8")
    java = find_java(None, reg.info["java_version"])
    jar = ROOT / "cache" / args.version / "server.jar"
    srv = Server(java, jar, sv)
    try:
        srv.wait_for("Done (", timeout=600)
        lo, hi = res.bbox()
        size = [hi[i] - lo[i] + 1 for i in range(3)]
        # 结构最小角放在 (0, SURFACE_Y - (ground_y - lo.y), 0)
        oy = SURFACE_Y - (res.ground_y - lo[1])
        m = srv.mark()
        srv.send(f"forceload add -16 -16 {args.offset + size[0] + 16} {size[2] + 16}")
        srv.send("gamerule doDaylightCycle false")
        srv.send("datapack list enabled")
        srv.send("say STEP_SETUP")
        srv.wait_for("STEP_SETUP", start=m)
        time.sleep(3)
        setup = srv.since(m)
        print("\n".join(ln for ln in setup if "datapack" in ln.lower() or "enabled" in ln.lower()
                        or "forceload" in ln.lower() or "chunk" in ln.lower()))

        # A. /place template
        m = srv.mark()
        srv.send(f"place template minecraft:{name} 0 {oy} 0")
        srv.send("say STEP_PLACE")
        srv.wait_for("STEP_PLACE", start=m)
        print("\n".join(srv.since(m)[:-1]))
        cells = [((p[0] - lo[0], p[1] - lo[1], p[2] - lo[2]), c.state) for p, c in res.grid.items()
                 if not c.state.is_air]
        ok_a, fails_a, n_a = check_blocks(srv, cells, (0, oy, 0), "A")
        print(f"[/place template] 逐格比对: {ok_a}/{len(cells)} 通过（收到 {n_a} 条结果）")
        for pos, st in fails_a[:20]:
            print("   失败", pos, st)

        # B. /function（函数内已带 y 偏移：执行位置 = 脚下，即地表上一格）
        m = srv.mark()
        srv.send(f"execute positioned {args.offset} {SURFACE_Y + 1} 0 run function mcgen:{name}")
        srv.send("say STEP_FUNC")
        srv.wait_for("STEP_FUNC", start=m)
        print("\n".join(srv.since(m)[:-1]))
        ok_b, fails_b, n_b = check_blocks(srv, cells, (args.offset, oy, 0), "B")
        print(f"[/function] 逐格比对: {ok_b}/{len(cells)} 通过（收到 {n_b} 条结果）")
        for pos, st in fails_b[:20]:
            print("   失败", pos, st)
        summary = {"structure": [ok_a, len(cells)], "function": [ok_b, len(cells)],
                   "fails_structure": [[list(p), str(s)] for p, s in fails_a],
                   "fails_function": [[list(p), str(s)] for p, s in fails_b]}
        (out / "ingame_test.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    finally:
        try:
            srv.send("stop")
            srv.p.wait(timeout=120)
        except Exception:  # noqa: BLE001
            srv.p.kill()
        (sv / "console.log").write_text("\n".join(srv.lines), encoding="utf-8")
    return 0 if not (fails_a or fails_b) else 1


if __name__ == "__main__":
    sys.exit(main())
