import ast
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

path = Path(r"D:\Game\RosOfflineReborn\tools\battle_character.py")
tree = ast.parse(path.read_bytes())
functions = {}
constant_names = {
    "JUMP_FALLBACK_ANIM_STATES",
    "JUMP_TAKEOFF_EXIT_TIME",
    "JUMP_STAGE_TRANSIT_NORMALIZED",
    "JUMP_LANDING_TO_MOVE_TRANSIT_SECONDS",
    "JUMP_LANDING_TO_IDLE_TRANSIT_SECONDS",
}
constants = []
for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in {
        "_reduced_jump_fallback_action", "_jump_landing_window_seconds",
        "_jump_takeoff_window_seconds", "_jump_transition_seconds",
    }:
        functions[node.name] = node
    if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id in constant_names
            for target in node.targets):
        constants.append(node)
assert set(functions) == {
    "_reduced_jump_fallback_action", "_jump_landing_window_seconds",
    "_jump_takeoff_window_seconds", "_jump_transition_seconds",
}
module = ast.Module(body=constants + [
    functions["_reduced_jump_fallback_action"],
    functions["_jump_landing_window_seconds"],
    functions["_jump_takeoff_window_seconds"],
    functions["_jump_transition_seconds"],
], type_ignores=[])
ast.fix_missing_locations(module)
ns = {}
exec(compile(module, str(path), "exec"), ns)

action = ns["_reduced_jump_fallback_action"]
window = ns["_jump_landing_window_seconds"]
takeoff_window = ns["_jump_takeoff_window_seconds"]
transit = ns["_jump_transition_seconds"]
assert action("jump") == "takeoff"
assert action("jump_fwd") == "takeoff"
assert action("jump_air") == "hold"
assert action("jump_air_fwd") == "hold"
assert action("fall") == "hold"
assert action("jump_end") == "landing"
assert action("jump_end_fwd") == "landing"
assert window(0.0) == 0.9
assert window(3.0) == 0.9
assert window(3.0001) == 0.25
assert window(63.0) == 0.25
assert takeoff_window(None) is None
assert takeoff_window(0.0) is None
assert math.isclose(takeoff_window(1000.0), 0.9)
assert math.isclose(takeoff_window(333.333328), 0.2999999952)
assert transit("jump") == 0.1
assert math.isclose(transit("jump", raw_source_length=1000.0), 0.1)
assert math.isclose(transit("jump_air", raw_source_length=333.333328), 0.0333333328)
assert transit("jump_fwd") == 0.1
assert transit("jump_air") == 0.1
assert transit("jump_air_fwd") == 0.1
assert transit("jump_end") == 0.1
assert transit("jump_end_fwd") == 0.1
assert transit("idle") is None
assert transit("idle", leaving_landing=True) == 0.2
assert transit("fwd", leaving_landing=True) == 0.3

source = path.read_text(encoding="utf-8")
assert 'reduced_action = _reduced_jump_fallback_action(state)' in source
assert 'elif reduced_action == "hold":' in source
assert 'reduced_action == "landing" intentionally falls through' in source
assert 'self._fallback_landing_variant = _jump_end_landing_variant(touch_speed)' in source
assert 'time.time() + _jump_landing_window_seconds(horiz_speed)' in source
assert '_runtime_flag(JUMP_FALLBACK_ANIM_FLAG, True)' in source
jump_method_source = source[
    source.index("    def _jump(self):"):
    source.index("    # -- horizontal wall collision")
]
assert 'WJ_FALLBACK_JUMP_START_SECONDS.txt' not in jump_method_source
assert 'takeoff_window = _jump_takeoff_window_seconds(raw_takeoff_len)' in source
assert 'transit=sky_transit if sky_transit is not None else jump_transit' in source
assert 'source_raw_len_for_transit = self._anim_clip_length(source_clip_for_transit)' in source

# Assert the constants above still match the extracted old-client body tree,
# rather than merely agreeing with another handwritten test fixture.
tree_path = path.parent / "re" / "d050fd51.dat"
root = ET.parse(tree_path).getroot()
motion = next(sm for sm in root.findall("./StateMachines/StateMachine")
              if sm.get("Title") == "motion states")
states = {state.get("Title"): state for state in motion.findall("State")}
for title in ("jump", "jump_fwd"):
    state = states[title]
    auto = next(t for t in state.findall("Transition") if t.get("ExitTime") != "-1.0")
    assert math.isclose(float(auto.get("ExitTime")), 0.9, rel_tol=0.0, abs_tol=1e-6)
    assert math.isclose(float(auto.get("smoothTransitDuration")), 0.1,
                        rel_tol=0.0, abs_tol=1e-6)
for title in ("jumping", "jumping_fwd"):
    assert states[title].get("loop") == "True"
jump_end_transitions = states["jumpEnd"].findall("Transition")
moving_exit = next(t for t in jump_end_transitions if t.find("Condition") is not None)
idle_exit = next(t for t in jump_end_transitions if t.find("Condition") is None)
assert math.isclose(float(moving_exit.get("ExitTime")), 0.25)
assert math.isclose(float(moving_exit.get("smoothTransitDuration")), 0.3)
assert math.isclose(float(idle_exit.get("ExitTime")), 0.9, abs_tol=1e-6)
assert math.isclose(float(idle_exit.get("smoothTransitDuration")), 0.2, abs_tol=1e-6)

# Playback contract: an authored jump crossfade must keep the outgoing pose
# alive. Same-clip replay retains stop-before-one-shot, and an engine that
# rejects the explicit-duration overload must fall back without a stop-induced
# blank pose.
play_node = next(node for node in ast.walk(tree)
                 if isinstance(node, ast.FunctionDef) and
                 node.name == "_play_model_animation")
play_module = ast.Module(body=[play_node], type_ignores=[])
ast.fix_missing_locations(play_module)
play_ns = {
    "sys": sys,
    "JUMP_STATE_LOOP": {
        "jump": False, "jump_fwd": False,
        "jump_end": False, "jump_end_fwd": False,
        "jump_air": True, "jump_air_fwd": True, "fall": True,
    },
    "SKYDIVE_STATE_LOOP": {},
    "VAULT_STATE_LOOP": {},
    "_model_current_anim_name": lambda model: model.current,
    "_anim_name_matches": lambda current, target: current == target,
    "_runtime_flag": lambda *args, **kwargs: False,
    "_model_anim_alive": lambda *args, **kwargs: True,
    "_wj_anim_probe_on": lambda: False,
    "_wj_anim_probe_log": lambda *args, **kwargs: None,
}
exec(compile(play_module, str(path), "exec"), play_ns)
play = play_ns["_play_model_animation"]


class FakeModel:
    def __init__(self, current, reject_explicit=False):
        self.current = current
        self.reject_explicit = reject_explicit
        self.calls = []
        self.stops = 0

    def stop_animation(self):
        self.stops += 1

    def play_animation(self, *args):
        self.calls.append(args)
        if self.reject_explicit and len(args) == 4:
            raise TypeError("explicit transit unsupported")
        self.current = args[0]
        return True


model = FakeModel("hand_jump_2")
ok, played, err = play(
    model, ("hand_jump_low",), anim_names={"hand_jump_low"},
    state="jump_end", transit=0.05)
assert ok and played == "hand_jump_low" and err is None
assert model.stops == 0
assert model.calls[0] == ("hand_jump_low", 1, 0.05, 0)

same = FakeModel("hand_jump_low")
ok, played, err = play(
    same, ("hand_jump_low",), anim_names={"hand_jump_low"},
    state="jump_end", transit=0.05)
assert ok and same.stops == 1

fallback = FakeModel("hand_jump_2", reject_explicit=True)
ok, played, err = play(
    fallback, ("hand_jump_low",), anim_names={"hand_jump_low"},
    state="jump_end", transit=0.05)
assert ok and fallback.stops == 0
assert len(fallback.calls[0]) == 4
assert fallback.calls[1] == ("hand_jump_low", 1, 0)

print("jump animation tree reduction tests passed")
