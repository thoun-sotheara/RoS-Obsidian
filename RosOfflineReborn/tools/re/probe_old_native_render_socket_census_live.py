# -*- coding: utf-8 -*-
"""Read-only OLD-client render, animation, and weapon-socket census.

The caller may inject LOG_PATH and SAMPLE_LABEL through an isolated execfile
namespace.  This script only reads existing objects and appends diagnostic
records; it does not schedule callbacks or invoke gameplay methods.
"""
from __future__ import print_function

import os
import time
import traceback


try:
    LOG_PATH
except NameError:
    LOG_PATH = os.path.join(
        r"D:\Game\RosOfflineReborn\tools\logs",
        "OLD_NATIVE_RENDER_SOCKET_CENSUS_%d.log" % os.getpid())
try:
    SAMPLE_LABEL
except NameError:
    SAMPLE_LABEL = "manual"

MAX_VALUE = 900
MAX_FIELDS = 48


def safe_repr(value, limit=MAX_VALUE):
    try:
        rendered = repr(value)
    except Exception as exc:
        rendered = "<repr-error %r>" % (exc,)
    try:
        rendered = rendered.replace("\r", "\\r").replace("\n", "\\n")
    except Exception:
        rendered = "<unprintable>"
    if len(rendered) > limit:
        rendered = rendered[:limit] + "..."
    return rendered


def desc(value):
    if value is None:
        return "None"
    try:
        return "%s.%s@0x%x" % (
            type(value).__module__, type(value).__name__, id(value))
    except Exception:
        return safe_repr(value, 180)


def get(owner, name, default=None):
    if owner is None:
        return default
    try:
        return getattr(owner, name)
    except Exception:
        return default


def position(value):
    if value is None:
        return None
    transform = get(value, "transform", None)
    for owner in (transform, value):
        if owner is None:
            continue
        try:
            return getattr(owner, "position")
        except Exception:
            pass
    return None


def rotation(value):
    if value is None:
        return None
    transform = get(value, "transform", None)
    for owner in (transform, value):
        if owner is None:
            continue
        for name in ("rotation", "localRotation", "direction", "yaw"):
            try:
                return getattr(owner, name)
            except Exception:
                pass
    return None


def component(owner, name):
    if owner is None:
        return None
    try:
        getter = getattr(owner, "GetComponent", None)
        if callable(getter):
            return getter(name)
    except Exception:
        pass
    return None


def write(category, **fields):
    parts = [category, "sample=%s" % safe_repr(SAMPLE_LABEL, 80)]
    for key in sorted(fields):
        parts.append("%s=%s" % (key, safe_repr(fields[key])))
    stream = open(LOG_PATH, "a")
    stream.write("%.6f %s\n" % (time.time(), " ".join(parts)))
    stream.flush()
    stream.close()


def selected_fields(owner, tokens):
    if owner is None:
        return {}
    try:
        names = sorted(set(dir(owner)))
    except Exception:
        return {}
    result = {}
    for name in names:
        lower = name.lower()
        if not any(token in lower for token in tokens):
            continue
        try:
            value = getattr(owner, name)
        except Exception:
            continue
        if callable(value):
            continue
        result[name] = safe_repr(value, 220)
        if len(result) >= MAX_FIELDS:
            break
    return result


def object_dict(owner, tokens):
    data = get(owner, "__dict__", None)
    if not isinstance(data, dict):
        return {}
    result = {}
    for name in sorted(data.keys(), key=lambda item: safe_repr(item, 80)):
        text = safe_repr(name, 80)
        if not any(token in text.lower() for token in tokens):
            continue
        try:
            value = data[name]
        except Exception:
            continue
        result[text] = (desc(value) if not isinstance(
            value, (bool, int, long, float, str, unicode, tuple, list, dict))
                        else safe_repr(value, 240))
        if len(result) >= MAX_FIELDS:
            break
    return result


def model_state(model):
    if model is None:
        return {"value": "None"}
    result = {"value": desc(model), "position": safe_repr(position(model), 180)}
    for name in (
            "valid", "visible", "lod_visible", "alpha", "scene_flag",
            "scale", "file_path", "resource", "action", "currentAction",
            "current_action", "animation", "anim", "playing"):
        value = get(model, name, None)
        if value is not None and not callable(value):
            result[name] = safe_repr(value, 240)
    result["animSurface"] = selected_fields(
        model, ("anim", "action", "play", "frame", "time", "speed"))
    return result


def transform_state(value):
    transform = get(value, "transform", None)
    if transform is None and value is not None:
        transform = value
    parent = get(transform, "parent", None)
    return {
        "value": desc(value), "transform": desc(transform),
        "position": safe_repr(position(value), 180),
        "rotation": safe_repr(rotation(value), 180),
        "localPosition": safe_repr(get(transform, "localPosition", None), 180),
        "localRotation": safe_repr(get(transform, "localRotation", None), 180),
        "parent": desc(parent), "parentName": get(parent, "name", None),
        "parentSocket": get(parent, "socketName", get(parent, "socket", None)),
        "parentPosition": safe_repr(position(parent), 180),
        "parentRotation": safe_repr(rotation(parent), 180),
    }


def render_state(value):
    renderer = component(value, "MeshRenderer")
    mesh_filter = component(value, "AutoMeshFilter")
    weapon_appear = component(value, "WeaponFPAppear")
    model = get(mesh_filter, "underlyingModel", None)
    if model is None:
        model = get(weapon_appear, "underlyingModel", None)
    if model is None:
        model = get(value, "underlyingModel", None)
    return {
        "transform": transform_state(value),
        "activeSelf": get(value, "activeSelf", None),
        "activeHierarchy": get(value, "activeInHierarchy", None),
        "layer": get(value, "layer", None),
        "renderer": desc(renderer),
        "rendererEnabled": get(renderer, "enabled", None),
        "rendererFields": selected_fields(
            renderer, ("enable", "visible", "layer", "flag", "queue", "mask")),
        "meshFilter": desc(mesh_filter),
        "meshEnabled": get(mesh_filter, "enabled", None),
        "weaponAppear": desc(weapon_appear),
        "weaponAppearEnabled": get(weapon_appear, "enabled", None),
        "weaponMask": get(weapon_appear, "_invisibleFlag", None),
        "model": model_state(model),
    }


def write_weapon_core(label, value):
    transform = get(value, "transform", None)
    parent = get(transform, "parent", None)
    socket_parent = get(parent, "parent", None)
    renderer = component(value, "MeshRenderer")
    mesh_filter = component(value, "AutoMeshFilter")
    weapon_appear = component(value, "WeaponFPAppear")
    model = get(mesh_filter, "underlyingModel", None)
    if model is None:
        model = get(weapon_appear, "underlyingModel", None)
    write(
        "WEAPON_CORE", label=label, value=desc(value),
        position=position(value), rotation=rotation(value),
        localPosition=get(transform, "localPosition", None),
        localRotation=get(transform, "localRotation", None),
        parent=desc(parent), parentName=get(parent, "name", None),
        parentSocket=get(parent, "socketName", get(parent, "socket", None)),
        parentPosition=position(parent), parentRotation=rotation(parent),
        parentLocalPosition=get(parent, "localPosition", None),
        parentLocalRotation=get(parent, "localRotation", None),
        socketParent=desc(socket_parent),
        socketParentName=get(socket_parent, "name", None),
        socketParentPosition=position(socket_parent),
        renderer=desc(renderer), rendererEnabled=get(renderer, "enabled", None),
        meshFilter=desc(mesh_filter), meshEnabled=get(mesh_filter, "enabled", None),
        weaponAppear=desc(weapon_appear),
        weaponAppearEnabled=get(weapon_appear, "enabled", None),
        weaponVisible=get(weapon_appear, "isVisible", None),
        weaponMask=get(weapon_appear, "_invisibleFlag", None),
        model=desc(model), modelPosition=position(model),
        modelValid=get(model, "valid", None), modelVisible=get(model, "visible", None),
        modelLodVisible=get(model, "lod_visible", None),
        modelAlpha=get(model, "alpha", None),
        modelSceneFlag=get(model, "scene_flag", None),
        modelFile=get(model, "file_path", None),
        modelAnim=get(model, "cur_anim_name", None),
        modelAnimTime=get(model, "anim_time", None),
        modelPlaying=get(model, "is_playing", None))


def clock(globals_module):
    result = {"pid": os.getpid()}
    pump = get(globals_module, "_flow_pump_st", None)
    if isinstance(pump, dict):
        for name in ("n", "last_pump_time", "frame_dt"):
            if name in pump:
                result["pump.%s" % name] = pump[name]
    try:
        from libclaudia import Time
        for name in ("time", "realtimeSinceStartup", "deltaTime", "frameCount"):
            value = get(Time, name, None)
            if value is not None and not callable(value):
                result["Time.%s" % name] = value
    except Exception:
        pass
    return result


def animation_owner(label, owner):
    write(
        "ANIMATION_OWNER", label=label, value=desc(owner),
        enabled=get(owner, "enabled", None),
        fields=object_dict(
            owner, ("anim", "model", "state", "tree", "node", "action",
                    "select", "enable", "current", "velocity", "pose")),
        surface=selected_fields(
            owner, ("anim", "model", "state", "tree", "node", "action",
                    "select", "enable", "current", "velocity", "pose")))


def weapon_objects(appear):
    result = []
    seen = set()
    for name in (
            "weapon_obj", "prevWeaponObj", "back_weapon0_obj",
            "back_weapon1_obj", "back_weapon3_obj", "back_weapon4_obj",
            "back_weapon5_obj"):
        value = get(appear, name, None)
        if value is None or id(value) in seen:
            continue
        seen.add(id(value))
        result.append((name, value))
    data = get(appear, "__dict__", None)
    if isinstance(data, dict):
        for name in sorted(data):
            if "weapon" not in str(name).lower():
                continue
            value = data.get(name)
            if value is None or id(value) in seen or get(value, "transform", None) is None:
                continue
            seen.add(id(value))
            result.append((str(name), value))
            if len(result) >= 20:
                break
    return result


def run():
    import BigWorld
    import Globals
    from libclaudia.Classes import GameObject

    graph = get(Globals, "_wj_native_player_weapon_graph", None)
    if not isinstance(graph, dict):
        graph = {}
    player = BigWorld.player()
    player_go = graph.get("playerGO") or GameObject.Find("Player")
    appear = graph.get("appear") or component(player_go, "PlayerFPAppear")
    tpp = component(player_go, "TPPAppear")
    fpp = component(player_go, "FPPAppear")
    root_mesh = component(player_go, "AutoMeshFilter")
    root_renderer = component(player_go, "MeshRenderer")
    native_model = get(root_mesh, "underlyingModel", None)
    mc = get(Globals, "_ow_mc", None)
    collision = get(mc, "character", None)
    fallback = get(mc, "model", None)

    write("CLOCK", values=clock(Globals), entities=len(BigWorld.entities))
    write(
        "ROOT_RENDER", player=desc(player), playerGO=desc(player_go),
        playerPosition=position(player), collision=desc(collision),
        collisionPosition=position(collision), root=transform_state(player_go),
        appear=desc(appear), appearEnabled=get(appear, "enabled", None),
        appearVisible=get(appear, "isVisible", None),
        appearMask=get(appear, "_invisibleFlag", None),
        appearIsFps=get(appear, "isFps", None),
        tpp=desc(tpp), tppEnabled=get(tpp, "enabled", None),
        fpp=desc(fpp), fppEnabled=get(fpp, "enabled", None),
        mesh=desc(root_mesh), meshEnabled=get(root_mesh, "enabled", None),
        renderer=desc(root_renderer), rendererEnabled=get(root_renderer, "enabled", None),
        nativeModel=model_state(native_model),
        fallback=desc(fallback), fallbackModel=model_state(fallback))

    animation_owner("PlayerFPAppear", appear)
    animation_owner("TPPAppear", tpp)
    animation_owner("FPPAppear", fpp)
    for label, owner in (
            ("appear.animMgr", get(appear, "animMgr", None)),
            ("tpp.animMgr", get(tpp, "animMgr", None)),
            ("fpp.animMgr", get(fpp, "animMgr", None)),
            ("mc.anim", get(mc, "_anim", None))):
        if owner is not None:
            animation_owner(label, owner)

    selected_slot = get(player, "dtsCurWeapon", None)
    bag = graph.get("bag")
    manager = graph.get("manager")
    write(
        "SELECTION", selectedSlot=selected_slot,
        bag=desc(bag), bagSlot=get(bag, "_cur_slot_idx", None),
        manager=desc(manager), managerWeapon=desc(get(manager, "_weapon_obj", None)),
        appearWeapon=desc(get(appear, "weapon_obj", None)),
        appearRail=desc(get(appear, "curRailInst", None)))

    for label, value in weapon_objects(appear):
        write("WEAPON_OBJECT", label=label, state=render_state(value))
        write_weapon_core(label, value)

    scene = get(mc, "scn", None)
    active_camera = get(scene, "active_camera", None)
    battle_camera = get(mc, "camera", None)
    write(
        "CAMERA_RENDER", activeCamera=desc(active_camera),
        activeCameraPosition=position(active_camera),
        activeFields=selected_fields(
            active_camera, ("mask", "layer", "flag", "cull", "render", "scene")),
        battleCamera=desc(battle_camera),
        sameCamera=active_camera is battle_camera)
    write("DONE", behaviorChanged=False)


try:
    run()
except Exception as exc:
    try:
        write("FATAL", error=repr(exc),
              trace=traceback.format_exc().replace("\n", " | "))
    except Exception:
        pass
