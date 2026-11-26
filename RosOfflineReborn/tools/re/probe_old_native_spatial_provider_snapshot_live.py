# -*- coding: utf-8 -*-
"""One-shot, read-only OLD-client spatial ownership census.

This probe only reads existing objects.  It does not create a CharacterObject,
call Transform.Bind, add components, invoke movement methods, or write any
runtime property.
"""
from __future__ import print_function

import gc
import os
import time
import traceback


LOG_PATH = (r"D:\Game\RosOfflineReborn\tools\logs"
            r"\OLD_NATIVE_SPATIAL_PROVIDER_SNAPSHOT.log")
MAX_VALUE = 720
MAX_NAMES = 48
MAX_REFS = 16
MAX_ENTITIES = 128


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
        return safe_repr(value, 160)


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


def component(owner, name):
    try:
        getter = getattr(owner, "GetComponent", None)
        if callable(getter):
            return getter(name)
    except Exception:
        pass
    return None


def class_component(owner, name):
    """Bypass any instance-level GetComponent compatibility wrapper."""
    if owner is None:
        return None
    try:
        getter = getattr(type(owner), "GetComponent", None)
        if callable(getter):
            return getter(owner, name)
    except Exception:
        pass
    return None


def relevant_names(owner, tokens):
    if owner is None:
        return []
    try:
        names = dir(owner)
    except Exception:
        return []
    result = []
    for name in names:
        lower = name.lower()
        if any(token in lower for token in tokens):
            result.append(name)
    return sorted(set(result))[:MAX_NAMES]


def selected_values(owner, names):
    values = []
    if owner is None:
        return values
    try:
        available = set(dir(owner))
    except Exception:
        available = set()
    for name in names:
        if name not in available:
            continue
        value = get(owner, name, "<read-error>")
        values.append("%s=%s" % (name, desc(value) if callable(value)
                                  else safe_repr(value, 180)))
    return values


def filtered_dict(owner, tokens):
    try:
        data = getattr(owner, "__dict__", None)
    except Exception:
        data = None
    if not isinstance(data, dict):
        return "unavailable"
    rows = []
    for key in sorted(data.keys(), key=lambda value: safe_repr(value, 80)):
        name = safe_repr(key, 80)
        lower = name.lower()
        if any(token in lower for token in tokens):
            try:
                value = data[key]
            except Exception:
                value = "<read-error>"
            rows.append("%s=%s" % (name, desc(value) if not isinstance(
                value, (bool, int, long, float, str, unicode, tuple, list, dict))
                else safe_repr(value, 180)))
        if len(rows) >= MAX_NAMES:
            break
    return ";".join(rows)


def write(stream, category, **fields):
    parts = [category]
    for key in sorted(fields):
        parts.append("%s=%s" % (key, safe_repr(fields[key], MAX_VALUE)))
    stream.write(" ".join(parts) + "\n")
    stream.flush()


def tick_snapshot(globals_module):
    values = {}
    state = get(globals_module, "_flow_pump_st", None)
    if isinstance(state, dict):
        for name in ("n", "last_pump_time", "last_t", "frame_dt"):
            if name in state:
                values["pump.%s" % name] = state[name]
    try:
        from libclaudia import Time
        for name in ("frameCount", "frame_count", "frame", "time",
                     "realtimeSinceStartup", "deltaTime"):
            value = get(Time, name, None)
            if value is not None and not callable(value):
                values["Time.%s" % name] = value
    except Exception:
        pass
    return values


def entity_items(bigworld):
    registry = get(bigworld, "entities", None)
    try:
        iterator = registry.iteritems()
    except Exception:
        try:
            iterator = iter(registry.items())
        except Exception:
            return registry, []
    rows = []
    for key, value in iterator:
        rows.append((key, value))
        if len(rows) >= MAX_ENTITIES:
            break
    return registry, rows


def run():
    stream = open(LOG_PATH, "w")
    stream.write("OLD_NATIVE_SPATIAL_PROVIDER_SNAPSHOT OLD_ONLY=1 READ_ONLY=1\n")
    try:
        import BigWorld
        import Globals
        from libclaudia.Classes import GameObject

        wall_time = time.time()
        player = BigWorld.player()
        graph = get(Globals, "_wj_native_player_weapon_graph", None)
        if not isinstance(graph, dict):
            graph = {}
        graph_go = graph.get("playerGO")
        named_go = GameObject.Find("Player")
        globals_go = get(Globals, "player", None)
        entity_go = get(player, "gameObject", None)
        player_go = graph_go or named_go or globals_go or entity_go
        transform = get(player_go, "transform", None)
        entity_transform = get(player, "transform", None)
        behaviour = (graph.get("entityBehaviour") or
                     component(player_go, "PlayerAvatarBehaviour"))
        appear = graph.get("appear") or component(player_go, "PlayerFPAppear")
        mc = get(Globals, "_ow_mc", None)
        active_collision = get(mc, "character", None)
        fallback_model = get(mc, "model", None)

        write(stream, "CLOCK", pid=os.getpid(), wallTime=wall_time,
              ticks=tick_snapshot(Globals))
        write(
            stream, "ROOT_IDENTITIES", player=desc(player),
            playerType=type(player).__name__ if player is not None else None,
            playerModule=type(player).__module__ if player is not None else None,
            playerIsStub=bool(get(player, "_cc_stub", False)),
            playerID=get(player, "id", None), playerPosition=position(player),
            playerDirectPosition=get(player, "position", None),
            playerTransform=desc(entity_transform),
            playerTransformPosition=position(entity_transform),
            playerTransformIsRoot=entity_transform is transform,
            playerDict=filtered_dict(
                player, ("id", "pos", "transform", "gameobject", "entity")),
            graphReady=graph.get("ready"), graphGO=desc(graph_go),
            namedGO=desc(named_go), globalsGO=desc(globals_go),
            entityGO=desc(entity_go), resolvedGO=desc(player_go),
            allSame=(graph_go is named_go is globals_go is entity_go is player_go),
            rootPosition=position(player_go), rootParent=desc(get(transform, "parent", None)),
            rootLocalPosition=get(transform, "localPosition", None),
            rootEntity=desc(get(player_go, "entity", None)),
            behaviour=desc(behaviour), behaviourEntity=desc(get(behaviour, "entity", None)))

        provider_tokens = ("bind", "provider", "entity", "character",
                           "object", "parent", "position", "offset")
        provider_candidates = (
            "binding", "bindingObject", "boundObject", "provider", "_provider",
            "object", "_object", "entity", "character", "target", "parent",
            "position", "localPosition", "Bind")
        try:
            raw_refs = gc.get_referents(transform)[:MAX_REFS]
            refs = [desc(value) for value in raw_refs]
        except Exception as exc:
            raw_refs = []
            refs = ["error=%r" % (exc,)]
        write(stream, "ROOT_TRANSFORM_SURFACE", transform=desc(transform),
              relevantNames=relevant_names(transform, provider_tokens),
              selected=selected_values(transform, provider_candidates),
              filteredDict=filtered_dict(transform, provider_tokens), referents=refs)
        native_transform = None
        for value in raw_refs:
            if (type(value).__module__ == "__builtin__" and
                    type(value).__name__ == "Transform"):
                native_transform = value
                break
        try:
            native_refs = [desc(value) for value in
                           gc.get_referents(native_transform)[:MAX_REFS]]
        except Exception as exc:
            native_refs = ["error=%r" % (exc,)]
        write(stream, "ROOT_NATIVE_TRANSFORM_SURFACE",
              nativeTransform=desc(native_transform),
              relevantNames=relevant_names(native_transform, provider_tokens),
              selected=selected_values(native_transform, provider_candidates),
              filteredDict=filtered_dict(native_transform, provider_tokens),
              referents=native_refs)

        provider_classes = []
        try:
            transform_module = __import__(
                "libclaudia.Classes.Transform", fromlist=["Transform"])
            for class_name in ("Transform", "EntityObject", "CharacterObject"):
                cls = get(transform_module, class_name, None)
                provider_classes.append({
                    "name": class_name, "value": desc(cls),
                    "surface": relevant_names(cls, provider_tokens)})
        except Exception as exc:
            provider_classes.append({"importError": repr(exc)})
        write(stream, "PROVIDER_CLASSES", classes=provider_classes,
              constructed=False, bindCalled=False)

        registry, entities = entity_items(BigWorld)
        try:
            registry_len = len(registry)
        except Exception:
            registry_len = None
        try:
            avatar_module = __import__("entities.Avatar", fromlist=["PlayerAvatar"])
            avatar_class = get(avatar_module, "PlayerAvatar", None)
        except Exception:
            avatar_class = None
        entity_rows = []
        live_avatars = []
        for key, entity in entities:
            try:
                is_avatar = avatar_class is not None and isinstance(entity, avatar_class)
            except Exception:
                is_avatar = False
            if is_avatar or type(entity).__name__ == "PlayerAvatar":
                live_avatars.append(desc(entity))
            entity_rows.append({
                "key": key, "value": desc(entity), "type": type(entity).__name__,
                "module": type(entity).__module__, "isPlayer": entity is player,
                "isPlayerAvatar": is_avatar,
                "id": get(entity, "id", None), "position": position(entity),
                "gameObject": desc(get(entity, "gameObject", None))})
        write(stream, "ENTITY_REGISTRY", registry=desc(registry),
              registryLength=registry_len, inspected=len(entities),
              avatarClass=desc(avatar_class), livePlayerAvatars=live_avatars,
              rows=entity_rows)

        try:
            physics_class = get(__import__(
                "helpers.PhysicsAdapter", fromlist=["PhysicsAdapter"]),
                "PhysicsAdapter", None)
        except Exception:
            physics_class = None
        try:
            move_class = get(__import__(
                "helpers.move_unit", fromlist=["MoveUnit"]), "MoveUnit", None)
        except Exception:
            move_class = None
        physics_component = component(player_go, "PhysicsAdapter")
        raw_physics_component = class_component(player_go, "PhysicsAdapter")
        globals_physics = get(Globals, "physicsAdapter", None)
        move_component = component(player_go, "MoveUnit")
        raw_move_component = class_component(player_go, "MoveUnit")
        graph_move = graph.get("moveUnit")
        appear_move = get(appear, "moveUnit", None)
        move = move_component or graph_move or appear_move
        move_collision = get(move, "character", None)
        original_move = None
        for candidate in (raw_move_component, graph_move, appear_move):
            try:
                if move_class is not None and isinstance(candidate, move_class):
                    original_move = candidate
                    break
            except Exception:
                pass
        original_move_collision = get(original_move, "character", None)
        write(
            stream, "COMPONENT_RELATIONSHIPS",
            physicsClass=desc(physics_class), moveClass=desc(move_class),
            physicsComponent=desc(physics_component),
            rawPhysicsComponent=desc(raw_physics_component),
            globalsPhysics=desc(globals_physics),
            samePhysics=physics_component is not None and physics_component is globals_physics,
            physicsComponentOriginal=(physics_class is not None and isinstance(
                raw_physics_component, physics_class)),
            globalsPhysicsOriginal=(physics_class is not None and isinstance(
                globals_physics, physics_class)),
            physicsGO=desc(get(physics_component, "gameObject", None)),
            physicsSurface=filtered_dict(
                globals_physics,
                ("scene", "player", "entity", "character", "move", "owner", "quer")),
            moveComponent=desc(move_component), rawMoveComponent=desc(raw_move_component),
            graphMove=desc(graph_move),
            appearMove=desc(appear_move), resolvedMove=desc(move),
            sameMove=(move_component is graph_move is appear_move) if move is not None else False,
            moveLookupOriginal=(move_class is not None and isinstance(move_component, move_class)),
            rawMoveOriginal=(move_class is not None and isinstance(raw_move_component, move_class)),
            originalMove=desc(original_move),
            moveGO=desc(get(move, "gameObject", None)),
            moveEntity=desc(get(get(move, "gameObject", None), "entity", None)),
            moveCharacter=desc(move_collision),
            moveCharacterPosition=position(move_collision),
            originalMoveCharacter=desc(original_move_collision),
            originalMoveCharacterPosition=position(original_move_collision),
            moveChInScene=get(move, "chInScene", None),
            moveActive=get(move, "_active", None),
            moveEnableMove=get(move, "_enableMove", None),
            moveDict=filtered_dict(
                move, ("scene", "player", "entity", "character", "move", "active")),
            appear=desc(appear), appearCharacter=desc(get(appear, "character", None)),
            appearChacter=desc(get(appear, "chacter", None)))

        collision_tokens = ("bind", "position", "character", "callback",
                            "scene", "group", "filter", "ground", "velocity")
        write(
            stream, "ACTIVE_COLLISION",
            battleCharacter=desc(mc), activeCollision=desc(active_collision),
            battleCharacterEntity=desc(get(mc, "entity", None)),
            battleCharacterID=get(mc, "id", None),
            movementOwnership={
                "nativeFallbackPhysics": get(mc, "_wj_native_physics", None),
                "offlineVerticalOwner": get(mc, "_offline_vertical_owner", None),
                "offlineHorizontalOwner": get(mc, "_offline_horizontal_owner", None),
                "active": get(mc, "_active", None),
                "externalHeld": get(mc, "_external_held", None)},
            collisionPosition=position(active_collision),
            collisionBindingEntityID=get(active_collision, "bindingEntityID", None),
            collisionBindingOffset=get(active_collision, "bindingOffset", None),
            collisionGroup=get(active_collision, "group", None),
            collisionFilter=get(active_collision, "filter", None),
            collisionVerticalVelocity=get(active_collision, "verticalVelocity", None),
            collisionSurface=relevant_names(active_collision, collision_tokens),
            collisionDict=filtered_dict(active_collision, collision_tokens),
            lookupMoveRefsActiveCollision=(move_collision is not None and
                                           move_collision is active_collision),
            originalMoveOwnsActiveCollision=(original_move_collision is not None and
                                             original_move_collision is active_collision),
            playerIDMatchesBinding=(get(player, "id", None) is not None and
                                    get(player, "id", None) ==
                                    get(active_collision, "bindingEntityID", None)),
            playerPosition=position(player), rootPosition=position(player_go),
            fallbackModel=desc(fallback_model), fallbackPosition=position(fallback_model),
            battleCharacterPositions=filtered_dict(mc, ("pos", "character", "collision")))

        weapon_go = get(appear, "weapon_obj", None)
        weapon_transform = get(weapon_go, "transform", None)
        hp_hand = get(weapon_transform, "parent", None)
        player_mesh = component(player_go, "AutoMeshFilter")
        weapon_mesh = component(weapon_go, "AutoMeshFilter")
        player_model = get(player_mesh, "underlyingModel", None)
        weapon_model = get(weapon_mesh, "underlyingModel", None)
        write(
            stream, "PRESENTATION_SPATIAL",
            playerRoot=desc(player_go), playerRootPosition=position(player_go),
            playerModel=desc(player_model), playerModelPosition=position(player_model),
            appear=desc(appear), weapon=desc(weapon_go),
            weaponPosition=position(weapon_go),
            weaponLocalPosition=get(weapon_transform, "localPosition", None),
            hpHand=desc(hp_hand), hpHandPosition=position(hp_hand),
            hpHandName=get(hp_hand, "name", None),
            hpHandSocket=get(hp_hand, "socketName", get(hp_hand, "socket", None)),
            weaponParentIsHPHand=(hp_hand is not None and
                                  get(hp_hand, "name", None) == "HP_hand"),
            weaponModel=desc(weapon_model), weaponModelPosition=position(weapon_model))
        write(stream, "DONE", behaviorChanged=False, samples=1)
    except Exception as exc:
        write(stream, "FATAL", error=repr(exc),
              trace=traceback.format_exc().replace("\n", " | "))
    finally:
        stream.close()


run()
