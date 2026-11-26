import ast
from pathlib import Path

path = Path(r"D:\Game\RosOfflineReborn\tools\battle_character.py")
tree = ast.parse(path.read_bytes())
methods = {}
for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in {
        "_dir_bucket", "_stable_ground_dir_bucket"
    }:
        methods[node.name] = node
assert set(methods) == {"_dir_bucket", "_stable_ground_dir_bucket"}
module = ast.Module(body=[
    ast.Assign(targets=[ast.Name(id="VELOCITY2_REFRESH_THRESHOLD", ctx=ast.Store())],
               value=ast.Constant(value=1.0)),
    ast.ClassDef(name="Dummy", bases=[], keywords=[], decorator_list=[],
                 body=[methods["_dir_bucket"], methods["_stable_ground_dir_bucket"]]),
], type_ignores=[])
ast.fix_missing_locations(module)
ns = {}
exec(compile(module, str(path), "exec"), ns)


def states(samples, ax, az):
    obj = ns["Dummy"]()
    return [obj._stable_ground_dir_bucket(lx, lz, ax, az) for lx, lz in samples]

as_jitter = [(-33.0, -33.01), (-33.02, -33.0), (-31.9, -31.91), (-34.0, -33.99)]
ds_jitter = [(33.0, -33.01), (33.02, -33.0), (31.9, -31.91), (34.0, -33.99)]
assert states(as_jitter, -1.0, -1.0) == ["back"] * len(as_jitter)
assert states(ds_jitter, 1.0, -1.0) == ["back"] * len(ds_jitter)
assert states([(-45.0, -0.1), (-33.01, -33.0), (-32.9, -33.0)], -1.0, -1.0) == ["left", "left", "left"]
obj = ns["Dummy"]()
assert obj._stable_ground_dir_bucket(-33.0, -33.01, -1.0, -1.0) == "back"
assert obj._stable_ground_dir_bucket(-45.0, -10.0, -1.0, -1.0) == "left"
assert obj._stable_ground_dir_bucket(33.0, -33.0, 1.0, -1.0) == "back"
source = path.read_text(encoding="utf-8")
assert "state = self._stable_ground_dir_bucket(lx, lz, ax, az)" in source
assert "self._fallback_ground_dir_state = None\n            state = \"idle\"" in source
print("diagonal animation stabilization tests passed")
