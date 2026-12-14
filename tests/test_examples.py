"""验收：examples/ 下每个 spec 零错误编译，导出的 .schem / .nbt / .mcfunction 全部通过 blocks.json 回读校验。"""
import json
from pathlib import Path

import pytest

from mcgen.blockdata import registry
from mcgen.compiler import compile_spec
from mcgen.export import write_mcfunction, write_nbt, write_schem
from mcgen.multiblock import companions
from mcgen.prefab import load_library
from mcgen.verify import verify_dir

ROOT = Path(__file__).resolve().parent.parent
REG = registry()
LIB = load_library(REG)
EXAMPLES = sorted((ROOT / "examples").glob("*.json"))


@pytest.mark.parametrize("path", EXAMPLES, ids=[p.stem for p in EXAMPLES])
def test_example_compiles_and_exports(path, tmp_path):
    res = compile_spec(json.loads(path.read_text(encoding="utf-8")), REG, LIB)
    assert not res.errors, "\n".join(map(str, res.errors))
    # 没有半张床/半扇门
    st = {p: c.state for p, c in res.grid.items()}
    for p, s in st.items():
        for (dx, dy, dz), other in companions(s):
            assert st.get((p[0] + dx, p[1] + dy, p[2] + dz)) == REG.normalize(other)
    write_schem(res, REG, tmp_path / "a.schem")
    write_nbt(res, REG, tmp_path / "a.nbt")
    write_mcfunction(res, tmp_path / "a.mcfunction")
    report = verify_dir(tmp_path, REG)
    assert len(report) == 3
    assert all(v == [] for v in report.values()), report


@pytest.mark.parametrize("path", EXAMPLES, ids=[p.stem for p in EXAMPLES])
def test_example_matches_json_schema(path):
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((ROOT / "docs" / "spec.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(json.loads(path.read_text(encoding="utf-8")), schema)
