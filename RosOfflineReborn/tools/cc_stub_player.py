# -*- coding: utf-8 -*-
# cc_stub_player.py -- THE single unified PlayerAthlete-shaped BigWorld.player() stub (Phase 1 lynchpin).
#
# WHY (PHASE0_FINDINGS.md "CROSS-CUTTING FACT"): offline BigWorld.player() is None -- the ONE gap that blocks
# BOTH the genuine create command (UISelectCharacter.onEnterGameBtnTouch derefs player().base.createCharacter)
# AND the genuine lobby (UIMain self-gates on isinstance(BigWorld.player(), PlayerAthlete) and on_enter derefs
# player.isInFormedTeam / hallTeamData / matchingState / gid). A SINGLE accurate Athlete-shaped stub installed
# as BigWorld.player() unblocks both with otherwise-unmodified game code.
#
# DESIGN (the point of Phase 1 -- satisfy the GAME'S OWN code, do not neuter it):
#   * The stub PASSES isinstance(stub, PlayerAthlete) -- via a narrow metaclass __instancecheck__ net -- so the
#     ~6 genuine `player` property gates (`p=BigWorld.player(); return p if isinstance(p,PlayerAthlete) else None`)
#     return the stub NATURALLY. No hand-patching of the gates.
#   * Schema-accurate seed values per KB_06_player_athlete_entity.md + the genuine getter bytecode:
#       - SOLO team state: isInFormedTeam=False, hallTeamData={}, hallTeamLeaderGID=0, occupation=0.
#       - isInTeam() is a METHOD (the genuine UIModes/UIMain getters call `player.isInTeam()` -- a bool attr
#         here was the live `'bool' object is not callable` crash in UIModes.members_num).
#       - getCharacterType() is a METHOD returning baseCharacterType (10002) -- _display_self calls it.
#       - display fields seeded as the RIGHT TYPES (strings as strings, numbers as numbers) so native widget
#         setString/setVisible calls don't get a benign _NULL.
#   * Anything unmapped -> a benign catch-all _NULL (callable / falsy / 0 / '' / empty-iterable) so a stray
#     deref never crashes the genuine code.
#   * .base / .cell are no-op mailboxes (fire-and-forget RPCs return None). cc_create overrides
#     stub.base.createCharacter on the installed instance to drive the genuine onCreateCharacterSuccess.
#
# Py2, in-game. Imported/execfile'd by cc_create.py and cc_mainlobby.py. Idempotent.

import sys
import os
import re
import time
def _get_tools_dir():
    if '__file__' in globals() and __file__:
        d = os.path.dirname(os.path.abspath(__file__))
        if os.path.basename(d).lower() in ('re', 'servers'):
            return os.path.dirname(d)
        return d
    for cand in (r"D:\Game\RosOfflineReborn\tools", r"D:\Server\ROS\tools"):
        if os.path.exists(cand):
            return cand
    cwd = os.path.abspath(os.getcwd())
    if os.path.basename(cwd).lower() == 'ros':
        return os.path.normpath(os.path.join(cwd, '..', 'tools'))
    if os.path.exists(os.path.join(cwd, 'tools')):
        return os.path.join(cwd, 'tools')
    return cwd

_TOOLS_DIR = _get_tools_dir()
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)
from offline_store import store_rules

_LOG = os.path.join(_TOOLS_DIR, 'servers', 'logs', 'CC_STUB.txt')
_RAW_DTS_PROP_FILES = (
    'a2f095a2_1416.bin',  # data_dts_hall_prop costume/body/decorations
    '8f4932f0_1228.bin',  # data_dts_hall_prop battleground/other props
    '190f0c0a_226.bin',   # data_dts_hall_prop weapon appearances
    'b8749560_1597.bin',  # data_dts_hall_prop vehicle appearances
)
_DTS_PROP_TYPE_ALIASES = {
    'WearableApperanceType': 'WearableAppearanceType',
}


def _w(s):
    try:
        f = open(_LOG, "a"); f.write(str(s) + "\n"); f.close()
    except Exception:
        pass


# ============================ benign catch-all value ============================
class _Null(object):
    """Universal benign value: callable (swallows RPCs), falsy, int/float-like 0, empty-iterable, string-like
    '', arithmetic-safe, any attribute/index -> another _Null. Covers unknown attrs AND display formatting so
    UIMain's label/number code does not crash on a missing field."""
    def __call__(self, *a, **k):   return _NULL
    def __getattr__(self, n):      return _NULL
    def __getitem__(self, k):      return _NULL
    def __setitem__(self, k, v):   return None
    def __iter__(self):            return iter(())
    def __len__(self):             return 0
    def __int__(self):             return 0
    def __float__(self):           return 0.0
    def __index__(self):           return 0
    def __nonzero__(self):         return False
    def __contains__(self, o):     return False
    def __add__(self, o):          return o
    def __radd__(self, o):         return o
    def __sub__(self, o):          return o
    def __rsub__(self, o):         return o
    def __mul__(self, o):          return 0
    def __rmul__(self, o):         return 0
    def __mod__(self, o):          return u''
    # bitwise (the lobby reads red-hint/flag fields as bitmasks: `player.dataRedHint & UI_RED_HINT_*` in
    # UIMain.on_enter:1507 -> a benign _NULL must behave like 0 here, not raise 'unsupported operand &').
    def __and__(self, o):          return 0
    def __rand__(self, o):         return 0
    def __or__(self, o):           return o
    def __ror__(self, o):          return o
    def __xor__(self, o):          return o
    def __rxor__(self, o):         return o
    def __invert__(self):          return 0
    def __lshift__(self, o):       return 0
    def __rlshift__(self, o):      return 0
    def __rshift__(self, o):       return 0
    def __rrshift__(self, o):      return 0
    def __eq__(self, o):
        # NOTE: must NOT put _NULL in the membership tuple -- comparing _NULL against a foreign object whose
        # __eq__ returns NotImplemented makes Python try the reflected `_NULL == o`, which re-enters this method
        # via `o == _NULL` inside the tuple -> infinite recursion ('maximum recursion depth exceeded in cmp',
        # which aborted UIMain.on_enter -> chat/companions never entered). Use identity + an isinstance check.
        if o is self or isinstance(o, _Null):
            return True
        return o in (0, None, '', False)
    def __ne__(self, o):           return not self.__eq__(o)
    def __lt__(self, o):           return True
    def __le__(self, o):           return True
    def __gt__(self, o):           return False
    def __ge__(self, o):           return False
    def __hash__(self):            return 0
    def __str__(self):             return ''
    def __unicode__(self):         return u''
    def __repr__(self):            return '<null>'
_NULL = _Null()


class _Mailbox(object):
    """Fake .base / .cell mailbox. Known offline lobby RPCs echo the matching client push; unknown RPCs no-op.
    cc_create replaces .createCharacter on the installed instance to drive the genuine success path."""
    def __init__(self, owner=None, kind='base'):
        self._owner = owner
        self._kind = kind

    def __getattr__(self, n):
        def _rpc(*a, **k):
            try:
                if self._kind == 'base' and self._owner is not None:
                    return _handle_base_rpc(self._owner, n, *a, **k)
            except Exception as e:
                _w("[stub mailbox %s.%s ERR %r]" % (self._kind, n, e))
            return None
        return _rpc


class _CBool(object):
    """A boolean that is ALSO callable -- the genuine lobby reads some Athlete flags BOTH ways: as an attribute
    (`if player.isInFormedTeam`, UIModes.isInTeam) AND as a method (`player.isInFormedTeam()`, live-confirmed in
    UIMain._init_ui_visibilities:3065 + _setLeaderIcon:3186 -> 'bool' object is not callable). _CBool satisfies
    both: falsy/truthy in boolean context, returns its value when called, and bool()/int() coerce correctly."""
    def __init__(self, v):       self._v = bool(v)
    def __call__(self, *a, **k): return self._v
    def __nonzero__(self):       return self._v
    def __bool__(self):          return self._v
    def __int__(self):           return int(self._v)
    def __index__(self):         return int(self._v)
    def __eq__(self, o):         return bool(self._v) == bool(o) if isinstance(o, (bool, int, _CBool)) else NotImplemented
    def __ne__(self, o):         r = self.__eq__(o); return r if r is NotImplemented else (not r)
    def __hash__(self):          return hash(self._v)
    def __repr__(self):          return repr(self._v)


class _RosPackage(object):
    """Full-featured package object tracking items, counts, appearances, and repertory data."""
    def __init__(self, owned_items=None):
        self._counts = {}
        if isinstance(owned_items, dict):
            for k, v in owned_items.items():
                try: self._counts[int(k)] = max(0, int(v))
                except Exception: self._counts[k] = max(0, int(v))
        elif isinstance(owned_items, (list, tuple, set)):
            for item in owned_items:
                if isinstance(item, dict):
                    iid = item.get('id') or item.get('ID') or item.get('prop_id')
                    cnt = item.get('cnt') or item.get('count') or 1
                    if iid is not None:
                        try: self._counts[int(iid)] = self._counts.get(int(iid), 0) + int(cnt)
                        except Exception: self._counts[iid] = self._counts.get(iid, 0) + int(cnt)
                elif item is not None:
                    try: self._counts[int(item)] = self._counts.get(int(item), 0) + 1
                    except Exception: self._counts[item] = self._counts.get(item, 0) + 1
        self._sync_item_list()

    def _sync_item_list(self):
        self._owned_ids = set([k for k, v in self._counts.items() if v > 0])
        self.itemList = [{'id': k, 'cnt': v} for k, v in sorted(self._counts.items()) if v > 0]
        self.layoutInfo = []
        self._packageCapacity = max(100, len(self.itemList))

    def __len__(self):           return len(self.itemList)
    def __iter__(self):          return iter(self.itemList)
    def __nonzero__(self):       return bool(self.itemList)
    def __bool__(self):          return bool(self.itemList)

    def set_owned_ids(self, owned_ids):
        if isinstance(owned_ids, dict):
            self._counts = {}
            for k, v in owned_ids.items():
                try: self._counts[int(k)] = max(0, int(v))
                except Exception: self._counts[k] = max(0, int(v))
        elif isinstance(owned_ids, (list, tuple, set)):
            self._counts = {}
            for item in owned_ids:
                if item is not None:
                    try: self._counts[int(item)] = 1
                    except Exception: self._counts[item] = 1
        self._sync_item_list()

    def add_item(self, item_id, count=1):
        if item_id is None:
            return
        try: item_id = int(item_id)
        except Exception: pass
        self._counts[item_id] = self._counts.get(item_id, 0) + max(1, int(count))
        self._sync_item_list()

    def consume_item(self, item_id, count=1):
        if item_id is None:
            return 0
        try: item_id = int(item_id)
        except Exception: pass
        cur = self._counts.get(item_id, 0)
        c = max(1, int(count))
        new_cnt = max(0, cur - c)
        if new_cnt <= 0:
            if item_id in self._counts:
                del self._counts[item_id]
        else:
            self._counts[item_id] = new_cnt
        self._sync_item_list()
        return min(cur, c)

    def _item_id(self, args):
        if not args:
            return None
        try:
            return int(args[0])
        except Exception:
            return args[0]

    def getPermanentItemCnt(self, *a, **k): return self.getItemCnt(*a, **k)
    def getItemCnt(self, *a, **k):
        item_id = self._item_id(a)
        if item_id is None:
            return 0
        return self._counts.get(item_id, 0)

    def getItemList(self, *a, **k):         return list(self.itemList)
    def getAllItems(self, *a, **k):         return list(self.itemList)
    def getItems(self, *a, **k):            return list(self.itemList)
    def getItem(self, *a, **k):
        item_id = self._item_id(a)
        if item_id is not None and self._counts.get(item_id, 0) > 0:
            return {'id': item_id, 'cnt': self._counts[item_id]}
        return None
    def iterItemList(self, *a, **k):        return iter(self.itemList)

    def __getattr__(self, name):
        if name.startswith(('get', 'has', 'is', 'can')):
            return lambda *a, **k: 0
        return {}


def _user_info():
    """Read the offline character info cc_create wrote (Application.persistentDataPath/user_info.txt)."""
    import os, json
    info = {}
    try:
        m = sys.modules.get('ui.UISelectCharacter')
        App = getattr(m, 'Application', None) if m is not None else None
        base = getattr(App, 'persistentDataPath', None) if App is not None else None
        cand = []
        if base:
            cand.append(os.path.join(base, 'user_info.txt'))
        cand.append(r"D:\Game\Mirae Labs Launcher\resources\common\ROS Legacy\Documents\user_info.txt")
        cand.append(r"D:\Game\RosOfflineReborn\ros\Documents\user_info.txt")
        cand.append(r"D:\Game\RosOfflineReborn\Documents\user_info.txt")
        for p in cand:
            try:
                if p and os.path.exists(p):
                    txt = open(p, 'r').read().strip()
                    if txt:
                        info = json.loads(txt)
                        if info: break
            except Exception:
                pass
    except Exception:
        pass
    if not info:
        acc_file = _server_account_file()
        if acc_file and os.path.exists(acc_file):
            try:
                with open(acc_file, 'r') as af:
                    acc_data = json.loads(af.read().strip() or '{}')
                last_user = acc_data.get('last_logged_in', 'embege')
                if 'accounts' in acc_data and last_user in acc_data['accounts']:
                    info = acc_data['accounts'][last_user].get('user_info', {})
            except Exception:
                pass
    return info or {}


def _server_account_file():
    server_dir = os.environ.get('ROS_SERVER_DIR')
    if not server_dir:
        return None
    return os.path.join(server_dir, 'data', 'accounts.json')


def _none_match_state():
    """const.BattleMatchState.NONE if importable, else 0 (the genuine 'not matching' value)."""
    try:
        import const
        return const.BattleMatchState.NONE
    except Exception:
        return 0


def _default_map_group():
    """const.DtsMapBaseType.MAP_4K if importable, else 0 -- the genuine solo default (UIModes.mapGroup falls
    back to MAP_4K). Seeding a valid value avoids the KeyError(<null>) in UIModes._set_map."""
    try:
        import const
        return const.DtsMapBaseType.MAP_4K
    except Exception:
        return 0


def _default_team_type():
    """const.GameEnterType.RANKED (=4) if importable, else 4 -- the genuine iHallTeam.onCreate default
    hallTeamType (LOBBY_08 §3a). Drives the MODE label the lobby shows in _set_type/_set_mode."""
    try:
        import const
        return const.GameEnterType.RANKED
    except Exception:
        return 4


def _battle_ground_map_id():
    """const.BATTLE_GROUND_MAP_ID if importable, else 0 -- the genuine matchingMapID default
    (iHallTeam.onCreate). Read by UIModes.refreshYuanbaoBattleShow -> maps_utils.isMapHuoCheZhan."""
    try:
        import const
        return const.BATTLE_GROUND_MAP_ID
    except Exception:
        return 0


def _obj_get(obj, names, default=None):
    for name in names:
        try:
            if isinstance(obj, dict) and name in obj:
                return obj.get(name)
        except Exception:
            pass
        try:
            val = getattr(obj, name)
            if val is not None:
                return val
        except Exception:
            pass
    return default


def _as_int(v, default=0):
    try:
        return int(v)
    except Exception:
        return default


def _server_time():
    try:
        import client_utils
        return int(client_utils.getServerSysTime())
    except Exception:
        try:
            return int(time.time())
        except Exception:
            return 0


def _reward_state_value(name, default):
    try:
        import const
        return getattr(const.RewardState, name)
    except Exception:
        return default


def _activity_data_id(kind):
    try:
        import const
        if kind == 'weekly':
            return const.WEEKLY_ACTIVITY_DATA_ID
        return const.DAILY_ACTIVITY_DATA_ID
    except Exception:
        return 1 if kind == 'weekly' else 2


def _activity_reward_data(kind):
    try:
        import properties
        return properties.getActivityRewardData(_activity_data_id(kind))
    except Exception:
        return None


def _activity_reward_entries(kind):
    data = _activity_reward_data(kind)
    reward = _obj_get(data, ('reward', 'REWARD'), None)
    try:
        return list(reward or [])
    except Exception:
        return []


def _reward_entry_goal(entry):
    entry = _obj_get(entry, ('value',), entry)
    return _as_int(_obj_get(entry, ('goal', 'GOAL'), 0), 0)


def _reward_entry_prop(entry):
    entry = _obj_get(entry, ('value',), entry)
    return _as_int(_obj_get(entry, ('prop', 'ts_prop', 'id', 'ID'), 0), 0)


def _max_reward_goal(kind, default):
    goals = [_reward_entry_goal(e) for e in _activity_reward_entries(kind)]
    goals = [g for g in goals if g > 0]
    return max(goals) if goals else default


def _activity_reward_item(kind, index=0):
    entries = _activity_reward_entries(kind)
    if entries:
        if index < 0 or index >= len(entries):
            index = 0
        prop = _reward_entry_prop(entries[index])
        if prop:
            return [prop]
    return [400109] if kind == 'weekly' else [400104]


def _daily_activity_rows():
    try:
        import properties
        rows = properties.iterDailyActivityData()
    except Exception:
        rows = []
    try:
        iterator = rows.iteritems()
    except Exception:
        iterator = rows
    out = []
    try:
        for entry in iterator:
            key, row = None, entry
            try:
                if isinstance(entry, tuple) and len(entry) == 2:
                    key, row = entry
            except Exception:
                pass
            row_value = _obj_get(row, ('value',), row)
            idx = _obj_get(row_value, ('id', 'ID'), key)
            idx = _as_int(idx, _as_int(key, 0))
            out.append((idx, row_value))
    except Exception:
        pass
    return out


def _daily_activity_row_count(row, default=1):
    return max(1, _as_int(_obj_get(row, ('count', 'COUNT'), default), default))


def _daily_activity_row_reward(row, default=5):
    return max(0, _as_int(_obj_get(row, ('reward_activity', 'rewardActivity'), default), default))


def _ensure_list(value, length, fill):
    try:
        out = list(value or [])
    except Exception:
        out = []
    while len(out) < length:
        out.append(fill)
    return out


def _set_indexed_list(player, attr, index, value, fill=None):
    if index < 0:
        index = 0
    if fill is None:
        fill = _reward_state_value('UnmetNeeds', 0)
    cur = _ensure_list(getattr(player, attr, []), index + 1, fill)
    cur[index] = value
    try:
        setattr(player, attr, cur)
    except Exception:
        pass
    return cur


def _ui_manager():
    try:
        import Globals
        return getattr(Globals, 'uiMgr', None)
    except Exception:
        return None


def _active_ui_names():
    mgr = _ui_manager()
    try:
        return list(getattr(mgr, '____all_ui__', []))
    except Exception:
        return []


def _get_ui(name):
    mgr = _ui_manager()
    if mgr is None:
        return None
    try:
        return getattr(mgr, name, None)
    except Exception:
        return None


def _call_ui(name, method, *args):
    inst = _get_ui(name)
    fn = getattr(inst, method, None) if inst is not None else None
    if callable(fn):
        try:
            fn(*args)
            return True
        except Exception as e:
            _w("[stub ui %s.%s ERR %r]" % (name, method, e))
    return False


def _send_uimain(message, *args):
    inst = _get_ui('UIMain')
    if inst is None:
        return False
    sm = getattr(inst, 'SendMessage', None)
    if callable(sm):
        try:
            sm(message, *args)
            return True
        except TypeError:
            try:
                sm(message, args[0] if args else None)
                return True
            except Exception as e:
                _w("[stub UIMain.SendMessage %s ERR %r]" % (message, e))
        except Exception as e:
            _w("[stub UIMain.SendMessage %s ERR %r]" % (message, e))
    fn = getattr(inst, message, None)
    if callable(fn):
        try:
            fn(*args)
            return True
        except Exception as e:
            _w("[stub UIMain.%s ERR %r]" % (message, e))
    return False


def _normalise_item_ids(items):
    if items is None:
        return []
    if isinstance(items, (int, long)) if sys.version_info[0] < 3 else isinstance(items, int):
        return [int(items)]
    try:
        raw = list(items)
    except Exception:
        raw = [items]
    out = []
    for item in raw:
        try:
            item = int(item)
        except Exception:
            continue
        if item:
            out.append(item)
    return out


def _enter_item_display(items, reason):
    item_ids = _normalise_item_ids(items)
    if not item_ids:
        return False
    try:
        __import__('ui.UIItemDisplay', fromlist=['UIItemDisplay'])
    except Exception as e:
        _w("[stub UIItemDisplay import skip %r]" % (e,))
    mgr = _ui_manager()
    if mgr is None or not hasattr(mgr, 'enter_ui'):
        return False
    args = {'itemIDs': item_ids, 'isBGShow': 3}
    try:
        mgr.enter_ui('UIItemDisplay', args)
        _w("[stub UIItemDisplay reward reason=%s items=%r]" % (reason, item_ids))
        return True
    except Exception as e:
        _w("[stub UIItemDisplay enter ERR reason=%s items=%r err=%r]" % (reason, item_ids, e))
        return False


def _free_chest_period(default=3600):
    try:
        import tables
        import const
        data = tables.getDtsTreasureChest(const.FREE_TREASURE_CHEST_ID)
        period = _as_int(_obj_get(data, ('Period', 'period'), default), default)
        return max(1, period)
    except Exception:
        return default


def _free_chest_limit(default=5):
    try:
        import tables
        import const
        data = tables.getDtsTreasureChest(const.FREE_TREASURE_CHEST_ID)
        limit = _as_int(_obj_get(data, ('NumLimit', 'numLimit'), default), default)
        return max(1, limit)
    except Exception:
        return default


def _seed_free_chest_state(player, force=False):
    now = _server_time()
    start = now - _free_chest_period() - 5
    try:
        cur = getattr(player, 'start_timings', None)
    except Exception:
        cur = None
    if force or not cur:
        try:
            player.start_timings = [start]
            player.startTimings = [start]
        except Exception:
            pass
    try:
        if force or getattr(player, 'numFreeChestOpenedToday', None) in (None, _NULL):
            player.numFreeChestOpenedToday = 0
    except Exception:
        player.numFreeChestOpenedToday = 0
    try:
        if force or getattr(player, 'lastOpenFreeChest', None) in (None, _NULL):
            player.lastOpenFreeChest = 0
    except Exception:
        player.lastOpenFreeChest = 0


def _seed_daily_activity_state(player, force=False):
    unmet = _reward_state_value('UnmetNeeds', 0)
    met = _reward_state_value('MetNeeds', 1)
    daily_entries = _activity_reward_entries('daily')
    weekly_entries = _activity_reward_entries('weekly')
    daily_len = max(1, len(daily_entries))
    weekly_len = max(1, len(weekly_entries))
    if force or not getattr(player, 'dailyActivityRewardState', None):
        player.dailyActivityRewardState = [met] * daily_len
    if force or not getattr(player, 'weeklyActivityRewardState', None):
        player.weeklyActivityRewardState = [met] * weekly_len
    try:
        if force or _as_int(getattr(player, 'dailyActivity', 0), 0) <= 0:
            player.dailyActivity = _max_reward_goal('daily', 120)
    except Exception:
        player.dailyActivity = _max_reward_goal('daily', 120)
    try:
        if force or _as_int(getattr(player, 'weeklyActivity', 0), 0) <= 0:
            player.weeklyActivity = _max_reward_goal('weekly', 600)
    except Exception:
        player.weeklyActivity = _max_reward_goal('weekly', 600)

    rows = _daily_activity_rows()
    if rows:
        max_idx = max([idx for idx, _row in rows] + [0])
        progress = _ensure_list(getattr(player, 'activityProgress', []), max_idx + 1, 0)
        states = _ensure_list(getattr(player, 'activityState', []), max_idx + 1, unmet)
        if force or not getattr(player, 'activityProgress', None):
            for idx, row in rows:
                progress[idx] = _daily_activity_row_count(row, 1)
            player.activityProgress = progress
        if force or not getattr(player, 'activityState', None):
            for idx, _row in rows:
                states[idx] = met
            player.activityState = states
    else:
        if force or not getattr(player, 'activityProgress', None):
            player.activityProgress = []
        if force or not getattr(player, 'activityState', None):
            player.activityState = []


def _seed_offline_feature_state(player, force=False):
    _seed_free_chest_state(player, force=force)
    _seed_daily_activity_state(player, force=force)
    _attach_offline_feature_methods(player)
    try:
        player.base = _rewire_mailbox(player, getattr(player, 'base', None), 'base')
        player.cell = _rewire_mailbox(player, getattr(player, 'cell', None), 'cell')
    except Exception:
        pass
    _w("[stub seeded freebox/daily force=%s free_opened=%r daily=%r weekly=%r states=%d/%d/%d]"
       % (force, getattr(player, 'numFreeChestOpenedToday', None),
          getattr(player, 'dailyActivity', None), getattr(player, 'weeklyActivity', None),
          len(getattr(player, 'dailyActivityRewardState', []) or []),
          len(getattr(player, 'weeklyActivityRewardState', []) or []),
          len(getattr(player, 'activityState', []) or [])))


def _rewire_mailbox(player, box, kind):
    if box is not None and isinstance(box, _Mailbox):
        try:
            box._owner = player
            box._kind = kind
            return box
        except Exception:
            pass
    new_box = _Mailbox(player, kind)
    try:
        old_attrs = getattr(box, '__dict__', {}) or {}
        for key, value in old_attrs.items():
            if not str(key).startswith('_'):
                setattr(new_box, key, value)
    except Exception:
        pass
    return new_box


def _player_has_daily_activity_reward(player):
    met = _reward_state_value('MetNeeds', 1)
    for attr in ('activityState', 'dailyActivityRewardState', 'weeklyActivityRewardState'):
        try:
            for state in list(getattr(player, attr, []) or []):
                if state == met:
                    return True
        except Exception:
            pass
    return False


def _sync_daily_activity(player, value):
    player.dailyActivity = _as_int(value, 0)
    _call_ui('UIDailyActivity', 'onSyncDailyActivity', player.dailyActivity)
    _send_uimain('updateDailyActivityProgress', player.dailyActivity)


def _sync_weekly_activity(player, value):
    player.weeklyActivity = _as_int(value, 0)
    _call_ui('UIDailyActivity', 'onSyncWeeklyActivity', player.weeklyActivity)


def _sync_daily_reward_states(player, states):
    player.dailyActivityRewardState = list(states or [])
    _call_ui('UIDailyActivity', '_update_daily_states', player.dailyActivityRewardState)
    _send_uimain('updateActivityRewardState', _player_has_daily_activity_reward(player))


def _sync_weekly_reward_states(player, states):
    player.weeklyActivityRewardState = list(states or [])
    _call_ui('UIDailyActivity', '_update_weekly_states', player.weeklyActivityRewardState)
    _send_uimain('updateActivityRewardState', _player_has_daily_activity_reward(player))


def _sync_single_daily_reward_state(player, index, state):
    states = _set_indexed_list(player, 'dailyActivityRewardState', index, state)
    _call_ui('UIDailyActivity', '_update_single_daily_state', index, state)
    _send_uimain('updateActivityRewardState', _player_has_daily_activity_reward(player))
    return states


def _sync_single_weekly_reward_state(player, index, state):
    states = _set_indexed_list(player, 'weeklyActivityRewardState', index, state)
    _call_ui('UIDailyActivity', '_update_single_weekly_state', index, state)
    _send_uimain('updateActivityRewardState', _player_has_daily_activity_reward(player))
    return states


def _sync_activity_progress(player, progress):
    player.activityProgress = list(progress or [])
    _call_ui('UIDailyActivity', 'onSyncActivityProgress', player.activityProgress)


def _sync_single_activity_progress(player, index, count):
    progress = _set_indexed_list(player, 'activityProgress', index, _as_int(count, 0), 0)
    _call_ui('UIDailyActivity', 'onSyncSingleActivityProgress', index, _as_int(count, 0))
    return progress


def _sync_activity_state(player, states):
    player.activityState = list(states or [])
    _call_ui('UIDailyActivity', 'onSyncActivityState', player.activityState)
    _send_uimain('updateActivityRewardState', _player_has_daily_activity_reward(player))


def _sync_single_activity_state(player, index, state):
    states = _set_indexed_list(player, 'activityState', index, state)
    progress = getattr(player, 'activityProgress', [])
    count = 0
    try:
        count = progress[index]
    except Exception:
        pass
    _call_ui('UIDailyActivity', 'onSyncSingleActivityState', index, count, state)
    _send_uimain('updateActivityRewardState', _player_has_daily_activity_reward(player))
    return states


def _sync_start_timings(player, timestamps):
    if isinstance(timestamps, (list, tuple)):
        vals = [_as_int(v, 0) for v in timestamps if _as_int(v, 0) > 0]
    else:
        vals = [_as_int(timestamps, 0)]
    if not vals:
        vals = [_server_time()]
    player.start_timings = list(vals)
    player.startTimings = list(vals)
    _send_uimain('onSyncStartTime', vals[-1])


def _sync_num_free_chest(player, count):
    player.numFreeChestOpenedToday = max(0, _as_int(count, 0))
    _send_uimain('onSyncNumFreeChest', player.numFreeChestOpenedToday)


def _open_free_treasure_chest_callback(player, items):
    item_ids = _normalise_item_ids(items)
    before = 'UIItemDisplay' in _active_ui_names()
    _send_uimain('onOpenFreeTreasureChest', item_ids)
    after = 'UIItemDisplay' in _active_ui_names()
    if not before and not after:
        _enter_item_display(item_ids, 'free_treasure_chest')


def _daily_activity_reward_callback(player, items, reason):
    _enter_item_display(items, reason)


def _extract_index(args, kwargs, default=0):
    if kwargs:
        for key in ('index', 'idx', 'activityID', 'activityId'):
            if key in kwargs:
                return max(0, _as_int(kwargs.get(key), default))
    first = args[0] if args else default
    try:
        if isinstance(first, dict):
            return max(0, _as_int(first.get('index', first.get('id', default)), default))
    except Exception:
        pass
    try:
        getter = getattr(first, 'get', None)
        if callable(getter):
            return max(0, _as_int(getter('index', getter('id', default)), default))
    except Exception:
        pass
    return max(0, _as_int(first, default))


def _base_open_free_treasure_chest(player, boosted=False):
    now = _server_time()
    limit = _free_chest_limit()
    opened = _as_int(getattr(player, 'numFreeChestOpenedToday', 0), 0)
    if opened >= limit:
        _w("[stub FreeBox open ignored limit opened=%s limit=%s]" % (opened, limit))
        return None
    _sync_num_free_chest(player, opened + 1)
    player.lastOpenFreeChest = now
    _sync_start_timings(player, [now])
    _open_free_treasure_chest_callback(player, _activity_reward_item('daily', 0))
    _w("[stub FreeBox opened boosted=%s count=%s]" % (boosted, opened + 1))
    return None


def _base_get_daily_activity_reward(player, *args, **kwargs):
    index = _extract_index(args, kwargs, 0)
    got = _reward_state_value('GotReward', 2)
    _sync_single_daily_reward_state(player, index, got)
    _daily_activity_reward_callback(player, _activity_reward_item('daily', index), 'daily_activity_box')
    _w("[stub daily activity box claimed index=%s]" % index)
    return None


def _base_get_weekly_activity_reward(player, *args, **kwargs):
    index = _extract_index(args, kwargs, 0)
    got = _reward_state_value('GotReward', 2)
    _sync_single_weekly_reward_state(player, index, got)
    _daily_activity_reward_callback(player, _activity_reward_item('weekly', index), 'weekly_activity_box')
    _w("[stub weekly activity box claimed index=%s]" % index)
    return None


def _base_get_activity_reward(player, *args, **kwargs):
    index = _extract_index(args, kwargs, 0)
    got = _reward_state_value('GotReward', 2)
    rows = dict(_daily_activity_rows())
    row = rows.get(index, {})
    count = _daily_activity_row_count(row, 1)
    reward_activity = _daily_activity_row_reward(row, 5)
    _sync_single_activity_progress(player, index, count)
    _sync_single_activity_state(player, index, got)
    _sync_daily_activity(player, _as_int(getattr(player, 'dailyActivity', 0), 0) + reward_activity)
    _sync_weekly_activity(player, _as_int(getattr(player, 'weeklyActivity', 0), 0) + reward_activity)
    _w("[stub activity mission claimed index=%s activity=%s]" % (index, reward_activity))
    return None


def _persist_account_inventory(player):
    """Save player's owned items, appearance, and currency to user_info.txt and accounts.json."""
    try:
        cand_paths = [
            r"D:\Game\Mirae Labs Launcher\resources\common\ROS Legacy\Documents\user_info.txt",
            r"D:\Game\RosOfflineReborn\Documents\user_info.txt",
            r"D:\Game\RosOfflineReborn\ros\Documents\user_info.txt",
        ]
        try:
            m = sys.modules.get('ui.UISelectCharacter')
            App = getattr(m, 'Application', None) if m is not None else None
            base = getattr(App, 'persistentDataPath', None) if App is not None else None
            if base:
                cand_paths.insert(0, os.path.join(base, 'user_info.txt'))
        except Exception:
            pass

        info = {}
        for p in cand_paths:
            if os.path.exists(p):
                try:
                    with open(p, 'r') as f:
                        info = json.loads(f.read().strip() or '{}')
                    if info: break
                except Exception:
                    pass

        username = info.get('playerAccount') or getattr(player, 'playerName', None) or 'embege'
        
        owned_appearances = store_rules.normalize_ids(
            getattr(player, '_ros_cosmetics_owned', []))
        if not hasattr(player, '_ros_cosmetics_owned'):
            for seq in (getattr(player, 'dtsWearableAppearanceList', []),
                        getattr(player, 'dtsBodyAppearanceList', []),
                        getattr(player, 'dtsDyeingAppearanceList', []),
                        getattr(player, 'dtsWeaponAppearanceList', []),
                        getattr(player, 'dtsVehicleAppearanceList', []),
                        getattr(player, 'dtsBattlegroundPropAppearanceList', []),
                        getattr(player, 'dtsTagAppearanceList', [])):
                owned_appearances.extend(store_rules.normalize_ids(seq))

        owned_appearances = store_rules.normalize_ids(owned_appearances)
        for attr in ('dtsWearableAppearanceList', 'dtsDyeingAppearanceList',
                     'dtsWeaponAppearanceList',
                     'dtsVehicleAppearanceList', 'dtsBodyAppearanceList',
                     'dtsBattlegroundPropAppearanceList', 'dtsTagAppearanceList',
                     'dtsShowWearableAppearanceList', 'dtsShowWeaponAppearanceList',
                     'dtsShowVehicleAppearanceList', 'dtsShowBodyAppearanceList',
                     'dtsShowBattlegroundPropAppearanceList', 'dtsShowDyeingAppearanceList',
                     'dtsShowTagAppearanceList'):
            info[attr] = store_rules.filter_owned(
                getattr(player, attr, []), owned_appearances)

        info['dtsAppearanceGender'] = getattr(player, 'dtsAppearanceGender', 1)
        info['gender'] = getattr(player, 'gender', 1)
        info['baseCharacterType'] = getattr(player, 'baseCharacterType', 10002)
        info['characterType'] = getattr(player, 'characterType', 10002)
        info['dts_show_model_path'] = getattr(player, 'dts_show_model_path', '')
        info['dtsShowDressInfo'] = list(getattr(player, 'dtsShowDressInfo', []))

        info['_cc_show_weapon_by_gun'] = dict(getattr(player, '_cc_show_weapon_by_gun', {}) or {})
        info['_cc_show_vehicle_by_land'] = dict(getattr(player, '_cc_show_vehicle_by_land', {}) or {})

        info['owned_appearances'] = sorted(set(owned_appearances))
        
        if hasattr(player, 'repertoryPackage') and hasattr(player.repertoryPackage, '_counts'):
            info['repertory_counts'] = {str(k): v for k, v in player.repertoryPackage._counts.items() if v > 0}
            
        info['recordMallGoods'] = getattr(player, 'recordMallGoods', {})
        info['clientBuyTimes'] = getattr(player, 'clientBuyTimes', {})
        info['gp'] = getattr(player, 'gp', 999999)
        info['yuanbao'] = getattr(player, 'yuanbao', 999999)
        info['payYuanbao'] = getattr(player, 'payYuanbao', 999999)

        for p in cand_paths:
            try:
                d = os.path.dirname(p)
                if not os.path.exists(d): os.makedirs(d)
                with open(p, 'w') as f:
                    json.dump(info, f)
            except Exception:
                pass

        acc_file = _server_account_file()
        if acc_file and os.path.exists(acc_file):
            try:
                with open(acc_file, 'r') as af:
                    acc_data = json.loads(af.read().strip() or '{}')
                u_key = str(username).strip().lower()
                if 'accounts' in acc_data and u_key in acc_data['accounts']:
                    acc_data['accounts'][u_key]['user_info'] = info
                    with open(acc_file, 'w') as af:
                        json.dump(acc_data, af, indent=2)
                    _w("[SAVE] Synced inventory directly to server account %s" % u_key)
            except Exception as e:
                _w("[SAVE] Server account sync failed for %s: %r" % (username, e))
        else:
            _w("[SAVE] Server account file unavailable; user_info.txt remains the sync source")
        _w("[SAVE] Successfully saved account inventory and currency for %s" % username)
    except Exception as e:
        _w("[SAVE ERR] %r" % e)


def _looks_prop_type(prop_id):
    try:
        aid = int(prop_id)
    except Exception:
        aid = prop_id
    try:
        du = __import__('dts_appearance_utils', fromlist=['*'])
        fn = getattr(du, 'getDtsAppearanceType', None)
        if callable(fn):
            res = fn(aid)
            if res: return str(res)
    except Exception:
        pass
    try:
        import properties
        row = properties.getDtsHallPropData(aid)
        if row:
            pt = getattr(row, 'PROP_TYPE', None) or getattr(row, 'prop_type', None)
            if isinstance(pt, dict):
                return pt.get('type') or ''
            if hasattr(pt, 'type'):
                return getattr(pt, 'type', '')
    except Exception:
        pass
    for mod in ('shared.legacyProperties', 'legacyProperties'):
        try:
            lp = __import__(mod, fromlist=['*'])
            row = lp.getDtsHallPropData(aid)
            if row:
                pt = getattr(row, 'PROP_TYPE', None) or getattr(row, 'prop_type', None)
                if isinstance(pt, dict):
                    return pt.get('type') or ''
                if hasattr(pt, 'type'):
                    return getattr(pt, 'type', '')
        except Exception:
            pass
    return ''


def _looks_wearable_slot(appearance_id):
    try:
        aid = int(appearance_id)
    except Exception:
        aid = appearance_id
    try:
        du = __import__('dts_appearance_utils', fromlist=['*'])
        for fn_name in ('getWearableAppearanceSlot', 'getWearableSlot', 'getWearableAppearanceType'):
            fn = getattr(du, fn_name, None)
            if callable(fn):
                s = fn(aid)
                if s is not None: return s
    except Exception:
        pass
    try:
        import properties
        row = properties.getDtsHallPropData(aid)
        if row:
            pt = getattr(row, 'PROP_TYPE', None)
            val = getattr(pt, 'value', None) if hasattr(pt, 'value') else (pt.get('value') if isinstance(pt, dict) else None)
            if val:
                s = getattr(val, 'SLOT', None) or getattr(val, 'slot', None) or (val.get('SLOT') if isinstance(val, dict) else None)
                if s is not None: return s
    except Exception:
        pass
    return None


def _looks_weapon_gun_id(appearance_id):
    try:
        aid = int(appearance_id)
    except Exception:
        aid = appearance_id
    try:
        du = __import__('dts_appearance_utils', fromlist=['*'])
        fn = getattr(du, 'getDtsWeaponAppearanceGunID', None) or getattr(du, 'getWeaponAppearanceGunID', None)
        if callable(fn):
            return fn(aid)
    except Exception:
        pass
    return None


def _looks_vehicle_land_id(appearance_id):
    try:
        aid = int(appearance_id)
    except Exception:
        aid = appearance_id
    try:
        du = __import__('dts_appearance_utils', fromlist=['*'])
        fn = getattr(du, 'getVehicleAppearanceLandVehicleID', None) or getattr(du, 'getLandVehicleAppearanceID', None)
        if callable(fn):
            return fn(aid)
    except Exception:
        pass
    return None


def _notify_looks_ui_updated(player, typ=None):
    try:
        _send_uimain('onUpdateDtsShowWearableAppearanceList', list(getattr(player, 'dtsShowWearableAppearanceList', [])))
        _send_uimain('onUpdateDtsShowWeaponAppearanceList', list(getattr(player, 'dtsShowWeaponAppearanceList', [])))
        _send_uimain('onUpdateDtsShowVehicleAppearanceList', list(getattr(player, 'dtsShowVehicleAppearanceList', [])))
    except Exception:
        pass

    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is not None:
            for ui_name in ('UIDtsAppearanceCostume', 'UIDtsAppearanceRole', 'UIDtsAppearanceWeapon',
                            'UIDtsAppearanceVehicle', 'UIDtsAppearanceOthers', 'UIDtsAppearanceMall',
                            'UIDtsAppearanceRepertory', 'DtsRepertoryMiscPanel', 'UIPackage', 'UIMain'):
                inst = getattr(mgr, ui_name, None)
                if inst is not None:
                    for cb in ('onUpdateDtsShowWearableAppearanceList', 'onUpdateDtsShowWeaponAppearanceList',
                               'onUpdateDtsShowVehicleAppearanceList', 'onUpdateDtsShowBattlegroundPropAppearanceList',
                               'onUpdateDtsShowBodyAppearanceList', '_refreshCurrentAppearanceList',
                               'refreshAppearanceList', '_refreshWidgetVisible', 'refreshPackage',
                               'refreshList', 'onSyncRepertoryPackage', 'initCoinPanel', 'updateMoney', 'resetMainModel', '_display_self'):
                        fn = getattr(inst, cb, None)
                        if callable(fn):
                            try:
                                fn()
                            except TypeError:
                                try:
                                    if 'Wearable' in cb:
                                        fn(list(getattr(player, 'dtsShowWearableAppearanceList', [])))
                                    elif 'Weapon' in cb:
                                        fn(list(getattr(player, 'dtsShowWeaponAppearanceList', [])))
                                    elif 'Vehicle' in cb:
                                        fn(list(getattr(player, 'dtsShowVehicleAppearanceList', [])))
                                    elif 'Battleground' in cb:
                                        fn(list(getattr(player, 'dtsShowBattlegroundPropAppearanceList', [])))
                                    elif 'Body' in cb:
                                        fn(list(getattr(player, 'dtsShowBodyAppearanceList', [])))
                                    else:
                                        fn()
                                except Exception:
                                    pass
                            except Exception:
                                pass
    except Exception as e:
        _w("[LOOKS NOTIFY ERR] %r" % (e,))


def _store_reject(action, reason):
    message = "%s rejected: %s" % (action, reason)
    _w("[STORE] %s" % message)
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        show_tip = getattr(mgr, 'showGlobalTip', None) if mgr is not None else None
        if callable(show_tip):
            show_tip(message)
    except Exception as e:
        _w("[STORE] Could not display rejection: %r" % (e,))
    return False


def _base_equip_appearance(player, appearance_id):
    if appearance_id is None:
        return _store_reject("Equip", "appearance id is missing")
    try:
        aid = int(appearance_id)
    except Exception:
        return _store_reject("Equip", "appearance id is invalid")
    try:
        store_rules.require_owned(
            aid, getattr(player, '_ros_cosmetics_owned', []))
    except store_rules.StoreRuleError as e:
        return _store_reject("Equip", str(e))
    _w("[EQUIP APPEARANCE] aid=%r" % (aid,))

    if hasattr(player, 'dtsAppearancePackage') and player.dtsAppearancePackage is not None:
        player.dtsAppearancePackage.add_item(aid, 1)

    typ = _looks_prop_type(aid)
    _w("[EQUIP APPEARANCE] aid=%r typ=%r" % (aid, typ))

    if typ in ('WeaponAppearanceType',) or (typ == '' and _looks_weapon_gun_id(aid) is not None):
        gun_id = _looks_weapon_gun_id(aid)
        if not hasattr(player, '_cc_show_weapon_by_gun') or not isinstance(player._cc_show_weapon_by_gun, dict):
            player._cc_show_weapon_by_gun = {}
        if gun_id is not None:
            player._cc_show_weapon_by_gun[gun_id] = aid
        if not hasattr(player, 'dtsShowWeaponAppearanceList') or not isinstance(player.dtsShowWeaponAppearanceList, list):
            player.dtsShowWeaponAppearanceList = []
        if aid not in player.dtsShowWeaponAppearanceList:
            player.dtsShowWeaponAppearanceList.append(aid)
        if not hasattr(player, 'dtsWeaponAppearanceList') or not isinstance(player.dtsWeaponAppearanceList, list):
            player.dtsWeaponAppearanceList = []
        if aid not in player.dtsWeaponAppearanceList:
            player.dtsWeaponAppearanceList.append(aid)

    elif typ in ('VehicleAppearanceType',) or (typ == '' and _looks_vehicle_land_id(aid) is not None):
        land_id = _looks_vehicle_land_id(aid)
        if not hasattr(player, '_cc_show_vehicle_by_land') or not isinstance(player._cc_show_vehicle_by_land, dict):
            player._cc_show_vehicle_by_land = {}
        if land_id is not None:
            player._cc_show_vehicle_by_land[land_id] = aid
        if not hasattr(player, 'dtsShowVehicleAppearanceList') or not isinstance(player.dtsShowVehicleAppearanceList, list):
            player.dtsShowVehicleAppearanceList = []
        if aid not in player.dtsShowVehicleAppearanceList:
            player.dtsShowVehicleAppearanceList.append(aid)
        if not hasattr(player, 'dtsVehicleAppearanceList') or not isinstance(player.dtsVehicleAppearanceList, list):
            player.dtsVehicleAppearanceList = []
        if aid not in player.dtsVehicleAppearanceList:
            player.dtsVehicleAppearanceList.append(aid)

    elif typ in ('BobyAppearanceType', 'BodyAppearanceType'):
        player.dtsShowBodyAppearanceList = [aid]
        if not hasattr(player, 'dtsBodyAppearanceList') or not isinstance(player.dtsBodyAppearanceList, list):
            player.dtsBodyAppearanceList = []
        if aid not in player.dtsBodyAppearanceList:
            player.dtsBodyAppearanceList.append(aid)
        player.baseCharacterType = aid

    elif typ in ('BattleGroundPropAppearanceType', 'DecorationAppearanceType', 'HeadAppearanceType', 'HeadFrameAppearanceType', 'BubbleAppearanceType'):
        if not hasattr(player, 'dtsShowBattlegroundPropAppearanceList') or not isinstance(player.dtsShowBattlegroundPropAppearanceList, list):
            player.dtsShowBattlegroundPropAppearanceList = []
        if aid not in player.dtsShowBattlegroundPropAppearanceList:
            player.dtsShowBattlegroundPropAppearanceList.append(aid)
        if not hasattr(player, 'dtsBattlegroundPropAppearanceList') or not isinstance(player.dtsBattlegroundPropAppearanceList, list):
            player.dtsBattlegroundPropAppearanceList = []
        if aid not in player.dtsBattlegroundPropAppearanceList:
            player.dtsBattlegroundPropAppearanceList.append(aid)

    else:
        slot = _looks_wearable_slot(aid)
        if not hasattr(player, 'dtsShowWearableAppearanceList') or not isinstance(player.dtsShowWearableAppearanceList, list):
            player.dtsShowWearableAppearanceList = []
        if not hasattr(player, 'dtsWearableAppearanceList') or not isinstance(player.dtsWearableAppearanceList, list):
            player.dtsWearableAppearanceList = []

        if slot is not None:
            to_remove = []
            for existing_id in list(player.dtsShowWearableAppearanceList):
                if existing_id != aid and _looks_wearable_slot(existing_id) == slot:
                    to_remove.append(existing_id)
            for rm in to_remove:
                try: player.dtsShowWearableAppearanceList.remove(rm)
                except Exception: pass

        if aid not in player.dtsShowWearableAppearanceList:
            player.dtsShowWearableAppearanceList.append(aid)
        if aid not in player.dtsWearableAppearanceList:
            player.dtsWearableAppearanceList.append(aid)

    for cb_name in ('onEquipAppearanceSuccess', 'onEquipAppearance', 'onTryOnAppearance'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try: cb(0, aid)
            except Exception:
                try: cb(aid)
                except Exception: pass

    _notify_looks_ui_updated(player, typ)
    _persist_account_inventory(player)
    return True


def _base_unload_appearance(player, appearance_id):
    if appearance_id is None:
        return False
    try:
        aid = int(appearance_id)
    except Exception:
        aid = appearance_id
    _w("[UNLOAD APPEARANCE] aid=%r" % (aid,))

    for attr in ('dtsShowWearableAppearanceList', 'dtsShowWeaponAppearanceList',
                 'dtsShowVehicleAppearanceList', 'dtsShowBattlegroundPropAppearanceList',
                 'dtsShowBodyAppearanceList', 'dtsShowDyeingAppearanceList',
                 'dtsShowTagAppearanceList'):
        seq = getattr(player, attr, None)
        if isinstance(seq, list) and aid in seq:
            try: seq.remove(aid)
            except Exception: pass

    if hasattr(player, '_cc_show_weapon_by_gun') and isinstance(player._cc_show_weapon_by_gun, dict):
        for k, v in list(player._cc_show_weapon_by_gun.items()):
            if v == aid:
                del player._cc_show_weapon_by_gun[k]
    if hasattr(player, '_cc_show_vehicle_by_land') and isinstance(player._cc_show_vehicle_by_land, dict):
        for k, v in list(player._cc_show_vehicle_by_land.items()):
            if v == aid:
                del player._cc_show_vehicle_by_land[k]

    for cb_name in ('onUnloadAppearanceSuccess', 'onUnloadAppearance', 'onTryOffAppearance'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try: cb(0, aid)
            except Exception:
                try: cb(aid)
                except Exception: pass

    _notify_looks_ui_updated(player)
    _persist_account_inventory(player)
    return True


def _base_cancel_try_on_all(player):
    _w("[CANCEL TRY ON ALL]")
    _notify_looks_ui_updated(player)
    return True


def _base_operate_prop_use(player, prop_id, count=1):
    _w("[PROP USE] prop_id=%r count=%r" % (prop_id, count))
    if prop_id is None:
        return False
    try:
        pid = int(prop_id)
    except Exception:
        pid = prop_id
    try:
        cnt = max(1, int(count))
    except Exception:
        cnt = 1

    if hasattr(player, 'repertoryPackage') and player.repertoryPackage is not None:
        player.repertoryPackage.consume_item(pid, cnt)

    granted_items = _resolve_mall_good_items(pid)
    _w("[PROP USE] Unpacked items for prop %r: %r" % (pid, granted_items))

    for item in granted_items:
        try: item_int = int(item)
        except Exception: item_int = item
        
        if hasattr(player, 'dtsAppearancePackage') and player.dtsAppearancePackage is not None:
            player.dtsAppearancePackage.add_item(item_int, 1)
        if hasattr(player, 'dtsWearableAppearanceList') and isinstance(player.dtsWearableAppearanceList, list):
            if item_int not in player.dtsWearableAppearanceList:
                player.dtsWearableAppearanceList.append(item_int)

    for cb_name in ('onOperatePropSuccess', 'onOperateProp', 'onUsePropSuccess', 'onUseProp'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try: cb(0, pid, cnt)
            except Exception:
                try: cb(pid, cnt)
                except Exception: pass

    if granted_items:
        _enter_item_display(granted_items, 'prop_use')

    _notify_looks_ui_updated(player)
    _persist_account_inventory(player)
    return True


def _base_operate_prop_sell(player, prop_id, count=1):
    _w("[PROP SELL] prop_id=%r count=%r" % (prop_id, count))
    if prop_id is None:
        return False
    try:
        pid = int(prop_id)
    except Exception:
        pid = prop_id
    try:
        cnt = max(1, int(count))
    except Exception:
        cnt = 1

    if hasattr(player, 'repertoryPackage') and player.repertoryPackage is not None:
        player.repertoryPackage.consume_item(pid, cnt)

    gold_gain = 500 * cnt
    player.gp = getattr(player, 'gp', 999999) + gold_gain

    for cb_name in ('onOperatePropSuccess', 'onOperateProp', 'onSellPropSuccess', 'onSellProp'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try: cb(0, pid, cnt)
            except Exception:
                try: cb(pid, cnt)
                except Exception: pass

    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is not None:
            tip_fn = getattr(mgr, 'showSystemTip', None) or getattr(mgr, 'systemTip', None)
            if callable(tip_fn):
                try: tip_fn(u"Sold %d item(s)! +%d Gold" % (cnt, gold_gain))
                except Exception: pass
    except Exception:
        pass

    _notify_looks_ui_updated(player)
    _persist_account_inventory(player)
    return True


def _base_operate_prop_decompose(player, appearance_ids, count=1):
    _w("[PROP DECOMPOSE] ids=%r count=%r" % (appearance_ids, count))
    crystals = 100
    player.sp = getattr(player, 'sp', 999999) + crystals
    for cb_name in ('onOperatePropSuccess', 'onOperateProp', 'onDecomposeAppearanceSuccess'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try: cb(0, appearance_ids, count)
            except Exception: pass
    _notify_looks_ui_updated(player)
    _persist_account_inventory(player)
    return True


def _unpack_giftbag_prop_list(prop_id, seen=None):
    if seen is None:
        seen = set()
    try:
        pid = int(prop_id)
    except Exception:
        pid = prop_id
    if pid in seen:
        return []
    seen.add(pid)
    
    sub_ids = []
    # 1. Try game properties
    for mod in ('properties', 'shared.legacyProperties', 'legacyProperties', 'common.properties'):
        try:
            lp = __import__(mod, fromlist=['*'])
            getter = getattr(lp, 'getDtsHallPropData', None) or getattr(lp, 'getPropData', None)
            if callable(getter):
                row = getter(pid)
                if row:
                    pt = getattr(row, 'PROP_TYPE', None) or getattr(row, 'prop_type', None)
                    val = getattr(pt, 'value', None) if hasattr(pt, 'value') else (pt.get('value') if isinstance(pt, dict) else None)
                    if val:
                        pl = getattr(val, 'PROP_LIST', None) or getattr(val, 'prop_list', None) or (val.get('PROP_LIST') if isinstance(val, dict) else None)
                        if pl:
                            for it in pl:
                                if isinstance(it, (int, long)): sub_ids.append(int(it))
                                elif isinstance(it, dict): sub_ids.append(it.get('id') or it.get('ID'))
                        dpl = getattr(val, 'DISPLAY_PROP_LIST', None) or (val.get('DISPLAY_PROP_LIST') if isinstance(val, dict) else None)
                        if dpl:
                            for it in dpl:
                                if isinstance(it, (int, long)): sub_ids.append(int(it))
                                elif isinstance(it, dict): sub_ids.append(it.get('id') or it.get('ID'))
                    if sub_ids:
                        break
        except Exception:
            pass

    # 2. Try raw bin fallback scan for GiftBag
    if not sub_ids:
        try:
            list_dir = os.path.join(_TOOLS_DIR, 're', 'list')
            path = os.path.join(list_dir, 'f1cd9ce4_2120.bin')
            if os.path.exists(path):
                with open(path, 'r') as f:
                    text = f.read(5000000)
                m = re.search(r'\b%d\s*:\s*\{.*?\'PROP_LIST\'\s*:\s*\[(.*?)\]' % pid, text, re.S)
                if m:
                    for num in re.findall(r'\d+', m.group(1)):
                        sub_ids.append(int(num))
        except Exception:
            pass

    out = []
    for sid in sub_ids:
        try: sid_int = int(sid)
        except Exception: sid_int = sid
        if sid_int not in out:
            out.append(sid_int)
        for child in _unpack_giftbag_prop_list(sid_int, seen):
            if child not in out:
                out.append(child)
    return out


def _resolve_mall_good_items(good_id):
    items = []
    for mod in ('mall_utils', 'common.mall_utils'):
        try:
            mm = __import__(mod, fromlist=['*'])
            fn = getattr(mm, 'getMallGoodItems', None) or getattr(mm, 'getMallGoodItemsList', None)
            if callable(fn):
                res = fn(good_id)
                if res:
                    for r in res:
                        if isinstance(r, dict):
                            val = r.get('id') or r.get('ID') or r.get('prop_id') or r.get('appearance_id')
                            if val: items.append(val)
                        elif isinstance(r, (int, long)):
                            items.append(int(r))
            pid_fn = getattr(mm, 'getMallGoodItemPropID', None) or getattr(mm, 'getMallGoodPropID', None)
            if callable(pid_fn):
                p = pid_fn(good_id)
                if p: items.append(int(p))
            app_fn = getattr(mm, 'getMallGoodItemDisplayAppearanceID', None) or getattr(mm, 'getMallGoodItemAppearanceID', None)
            if callable(app_fn):
                a = app_fn(good_id)
                if a: items.append(int(a))
            if items:
                break
        except Exception:
            pass

    if not items:
        for mod in ('properties', 'shared.legacyProperties', 'legacyProperties', 'common.properties'):
            try:
                lp = __import__(mod, fromlist=['*'])
                for getter in ('getMallData', 'getMallGoodsData', 'getMallClothData', 'getDtsMallData'):
                    fn = getattr(lp, getter, None)
                    if callable(fn):
                        try:
                            d = fn(good_id)
                            if d:
                                p = getattr(d, 'prop_id', None) or getattr(d, 'appearance_id', None) or getattr(d, 'item_id', None)
                                if p: items.append(int(p))
                                itms = getattr(d, 'items', None) or getattr(d, 'ITEMS', None)
                                if itms:
                                    for it in itms:
                                        if isinstance(it, dict): items.append(it.get('id') or it.get('ID'))
                                        elif isinstance(it, (int, long)): items.append(int(it))
                                break
                        except Exception:
                            pass
                if items:
                    break
            except Exception:
                pass

    if not items:
        try: items = [int(good_id)]
        except Exception: items = [good_id]

    out = []
    for it in items:
        if it is not None:
            try: val = int(it)
            except Exception: val = it
            if val not in out:
                out.append(val)
            # Expand GiftBag children
            for child in _unpack_giftbag_prop_list(val):
                if child not in out:
                    out.append(child)
    return out or [int(good_id)]


def _base_set_dts_appearance_gender(player, gender=2):
    try:
        g = int(gender)
    except Exception:
        g = 2
    if g not in (1, 2):
        g = 2
    _w("[GENDER SWITCH] Switching gender to %d" % g)
    
    player.dtsAppearanceGender = g
    player.gender = g
    player.GENDER = g
    
    if g == 2: # Female
        player.baseCharacterType = 10001
        player.characterType = 10001
        player.dts_show_model_path = 'character/dataosha_female/female.gim'
        player.dtsShowDressInfo = [1201, 2201, 4201, 5201]
        _female_dress = {
            'HAIR': 1201, 'HEAD': 2201, 'BODY': 4201, 'ARM': 5201, 'LEG': 5201,
            'hair': 1201, 'head': 2201, 'body': 4201, 'arm': 5201, 'leg': 5201,
        }
        if hasattr(player, 'characterInfo') and isinstance(player.characterInfo, dict):
            player.characterInfo.update({
                'characterType': 10001, 'baseCharacterType': 10001,
                'GENDER': 2, 'gender': 2,
                'dts_model_path': player.dts_show_model_path,
                'model_path': player.dts_show_model_path,
                'dts_show_model_path': player.dts_show_model_path,
                'show_model_path': player.dts_show_model_path,
                'hittest_model': 'character/dataosha_female/female_hit.gim',
                'dtsShowDressInfo': list(player.dtsShowDressInfo),
                'dtsDressInfo': list(player.dtsShowDressInfo),
                'dressInfo': _female_dress, 'DRESS_INFO': _female_dress,
                'dress_info': _female_dress,
            })
    else: # Male
        player.baseCharacterType = 10002
        player.characterType = 10002
        player.dts_show_model_path = 'character/dataosha_male/male.gim'
        player.dtsShowDressInfo = [1101, 2101, 4101, 5101]
        _male_dress = {
            'HAIR': 1101, 'HEAD': 2101, 'BODY': 4101, 'ARM': 5101, 'LEG': 5101,
            'hair': 1101, 'head': 2101, 'body': 4101, 'arm': 5101, 'leg': 5101,
        }
        if hasattr(player, 'characterInfo') and isinstance(player.characterInfo, dict):
            player.characterInfo.update({
                'characterType': 10002, 'baseCharacterType': 10002,
                'GENDER': 1, 'gender': 1,
                'dts_model_path': player.dts_show_model_path,
                'model_path': player.dts_show_model_path,
                'dts_show_model_path': player.dts_show_model_path,
                'show_model_path': player.dts_show_model_path,
                'hittest_model': 'character/dataosha_male/male_hit.gim',
                'dtsShowDressInfo': list(player.dtsShowDressInfo),
                'dtsDressInfo': list(player.dtsShowDressInfo),
                'dressInfo': _male_dress, 'DRESS_INFO': _male_dress,
                'dress_info': _male_dress,
            })

    for cb_name in ('onSetDtsAppearanceGenderSuccess', 'onSetDtsAppearanceGender',
                   'onUpdateDtsAppearanceGender', 'onSyncDtsAppearanceGender',
                   'onTeammateUpdateGender'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try: cb(0, g)
            except Exception:
                try: cb(g)
                except Exception: pass

    try:
        hs = getattr(player, 'hallScene', None)
        if hs is not None and hasattr(hs, 'createDressModelAsync'):
            dress = list(player.dtsShowDressInfo)
            mpath = player.dts_show_model_path
            def _on_model_loaded(m):
                try:
                    hs.model = m
                    hs.modelVisible = True
                except Exception:
                    pass
            hs.createDressModelAsync(mpath, dress, _on_model_loaded)
    except Exception as e:
        _w("[GENDER 3D MODEL ERR] %r" % e)

    _notify_looks_ui_updated(player)
    
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is not None:
            for ui_name in ('UIDtsAppearanceCostume', 'UIDtsAppearanceRole', 'UIDtsAppearanceWeapon',
                            'UIDtsAppearanceVehicle', 'UIDtsAppearanceOthers', 'UIMain'):
                inst = getattr(mgr, ui_name, None)
                if inst is not None:
                    go = getattr(inst, 'gameObject', None)
                    for comp_name in ('DtsAppearanceLeftPanelModel', 'DtsAppearanceLeftPanelItemModel',
                                      'DtsAppearanceRightPanelPattern1', 'DtsAppearanceRightPanelPattern2'):
                        comp = None
                        try:
                            comp = getattr(go, 'GetComponent', lambda n: None)(comp_name) if go else None
                        except Exception:
                            pass
                        if comp:
                            for fn_name in ('onGenderChanged', 'onUpdateDtsAppearanceGender',
                                           '_refreshGenderSelection', 'updateAppearances',
                                           '_generateSortedCotegaryAndFill', 'resetModel'):
                                fn = getattr(comp, fn_name, None)
                                if callable(fn):
                                    try: fn(g)
                                    except TypeError:
                                        try: fn()
                                        except Exception: pass
                                    except Exception: pass

            costume_inst = getattr(mgr, 'UIDtsAppearanceCostume', None)
            if costume_inst is not None:
                try:
                    import cc_mainlobby
                    cdata = cc_mainlobby._looks_costume_data('UIDtsAppearanceCostume')
                    cgo = getattr(costume_inst, 'gameObject', None)
                    if cgo:
                        ccomp = getattr(cgo, 'GetComponent', lambda n: None)('DtsAppearanceRightPanelPattern1')
                        if ccomp:
                            setattr(ccomp, 'allAppearances', cdata)
                            setattr(ccomp, 'hasAllTab', True)
                            fn = getattr(ccomp, 'updateAppearances', None)
                            if callable(fn):
                                try: fn('UIDtsAppearanceCostume', cdata)
                                except Exception: pass
                            gen = getattr(ccomp, '_generateSortedCotegaryAndFill', None)
                            if callable(gen):
                                try: gen()
                                except Exception: pass
                except Exception as e2:
                    _w("[GENDER REFRESH COSTUME DATA ERR] %r" % e2)
    except Exception as e:
        _w("[GENDER NOTIFY ERR] %r" % e)

    _persist_account_inventory(player)
    return True


def _store_currency_location(player, currency_type):
    try:
        import const
        currency_enum = getattr(const, 'MallCurrencyType', None)
    except Exception:
        currency_enum = None

    for enum_name, attr_name in (('GP', 'gp'), ('YUANBAO', 'yuanbao'),
                                 ('PAY_YUANBAO', 'payYuanbao')):
        enum_value = getattr(currency_enum, enum_name, None) if currency_enum else None
        if enum_value is not None and currency_type == enum_value:
            balance = getattr(player, attr_name, None)
            if balance is None:
                raise store_rules.StoreRuleError("Currency balance is unavailable")
            return 'attribute', attr_name, balance

    for entry in getattr(player, 'currencyList', []) or []:
        if getattr(entry, 'id', None) == currency_type:
            balance = getattr(entry, 'num', None)
            if balance is not None:
                return 'entry', entry, balance
    raise store_rules.StoreRuleError("Unsupported store currency")


def _store_add_owned_appearance(player, appearance_id):
    typ = _looks_prop_type(appearance_id)
    attr_by_type = {
        'WearableAppearanceType': 'dtsWearableAppearanceList',
        'WearableApperanceType': 'dtsWearableAppearanceList',
        'BobyAppearanceType': 'dtsBodyAppearanceList',
        'BodyAppearanceType': 'dtsBodyAppearanceList',
        'DyeingAppearanceType': 'dtsDyeingAppearanceList',
        'WeaponAppearanceType': 'dtsWeaponAppearanceList',
        'BattleGroundPropAppearanceType': 'dtsBattlegroundPropAppearanceList',
        'DecorationAppearanceType': 'dtsBattlegroundPropAppearanceList',
        'VehicleAppearanceType': 'dtsVehicleAppearanceList',
        'HeadAppearanceType': 'dtsBattlegroundPropAppearanceList',
        'HeadFrameAppearanceType': 'dtsBattlegroundPropAppearanceList',
        'BubbleAppearanceType': 'dtsBattlegroundPropAppearanceList',
    }
    attr = attr_by_type.get(typ)
    if attr is None:
        return

    appearance_id = int(appearance_id)
    owned = set(store_rules.normalize_ids(
        getattr(player, '_ros_cosmetics_owned', [])))
    owned.add(appearance_id)
    player._ros_cosmetics_owned = owned
    values = getattr(player, attr, None)
    if not isinstance(values, list):
        values = []
        setattr(player, attr, values)
    if appearance_id not in values:
        values.append(appearance_id)
    if typ in ('HeadAppearanceType', 'HeadFrameAppearanceType',
               'BubbleAppearanceType'):
        tag_values = getattr(player, 'dtsTagAppearanceList', None)
        if not isinstance(tag_values, list):
            tag_values = []
            player.dtsTagAppearanceList = tag_values
        if appearance_id not in tag_values:
            tag_values.append(appearance_id)


def _base_buy_mall_goods(player, goods_id, count=1, *args, **kwargs):
    _w("[SHOP BUY] _base_buy_mall_goods called: goods_id=%r count=%r args=%r" % (goods_id, count, args))
    if getattr(player, '_ros_buying_lock', False):
        return _store_reject("Purchase", "a purchase is already being processed")
    setattr(player, '_ros_buying_lock', True)
    try:
        try:
            goods_id = int(goods_id)
        except (TypeError, ValueError, OverflowError):
            return _store_reject("Purchase", "goods id is invalid")

        mall_module = None
        available_goods = None
        price = None
        currency_type = None
        for mod in ('mall_utils', 'common.mall_utils'):
            try:
                candidate = __import__(mod, fromlist=['*'])
                available_fn = getattr(candidate, 'getAvailableMallGoodsDictByTime', None)
                price_fn = getattr(candidate, 'getMallGoodItemPrice', None)
                currency_fn = getattr(candidate, 'getMallGoodItemCurrencyID', None)
                if not (callable(available_fn) and callable(price_fn) and
                        callable(currency_fn)):
                    continue
                candidate_goods = available_fn()
                if not isinstance(candidate_goods, dict):
                    continue
                candidate_price = price_fn(goods_id)
                candidate_currency = currency_fn(goods_id)
                if candidate_price is None or candidate_currency is None:
                    continue
                mall_module = candidate
                available_goods = candidate_goods
                price = candidate_price
                currency_type = candidate_currency
                break
            except Exception as e:
                _w("[SHOP BUY] Catalog lookup via %s failed: %r" % (mod, e))

        if mall_module is None:
            return _store_reject("Purchase", "the item catalog or price is unavailable")

        try:
            location_kind, location, balance = _store_currency_location(
                player, currency_type)
            goods_id, count, total_cost, remaining = store_rules.purchase_plan(
                goods_id, count, available_goods, price, balance)
        except store_rules.StoreRuleError as e:
            return _store_reject("Purchase", str(e))

        prop_ids = _resolve_mall_good_items(goods_id)
        _w("[SHOP BUY] Resolved items for goods_id %r: %r" % (goods_id, prop_ids))
        try:
            if location_kind == 'attribute':
                setattr(player, location, remaining)
            else:
                location.num = remaining
        except Exception as e:
            return _store_reject("Purchase", "could not update currency: %s" % e)

        if not hasattr(player, 'recordMallGoods') or not isinstance(player.recordMallGoods, dict):
            player.recordMallGoods = {}
        player.recordMallGoods[goods_id] = player.recordMallGoods.get(goods_id, 0) + count

        if not hasattr(player, 'clientBuyTimes') or not isinstance(player.clientBuyTimes, dict):
            player.clientBuyTimes = {}
        player.clientBuyTimes[goods_id] = player.clientBuyTimes.get(goods_id, 0) + count

        for prop_int in prop_ids:
            try:
                _store_add_owned_appearance(player, prop_int)
            except (TypeError, ValueError):
                pass
            if hasattr(player, 'dtsAppearancePackage') and player.dtsAppearancePackage is not None:
                player.dtsAppearancePackage.add_item(prop_int, count)
            if hasattr(player, 'repertoryPackage') and player.repertoryPackage is not None:
                player.repertoryPackage.add_item(prop_int, count)

        if hasattr(player, 'repertoryPackage') and player.repertoryPackage is not None:
            player.repertoryPackage.add_item(goods_id, count)

        _w("[SHOP BUY] Purchased goods_id=%r count=%r cost=%r currency=%r"
           % (goods_id, count, total_cost, currency_type))
        for cb_name in ('onBuyMallGoodsSuccess', 'onBuyMallGoods', 'onBuyMallGoodSuccess',
                       'onBuyMallGood', 'onBuyGoodSuccess', 'onBuyGoodsSuccess'):
            cb = getattr(player, cb_name, None)
            if callable(cb):
                try: cb(0, goods_id, count)
                except Exception:
                    try: cb(goods_id, count)
                    except Exception: pass

        _notify_looks_ui_updated(player)
        _persist_account_inventory(player)

        try:
            import Globals
            mgr = getattr(Globals, 'uiMgr', None)
            if mgr is not None:
                for ui_name in ('UIMall', 'UIMallCloth', 'UIDtsAppearanceMall', 'UIMain'):
                    inst = getattr(mgr, ui_name, None)
                    if inst is not None:
                        c_fn = getattr(inst, 'initCoinPanel', None) or getattr(inst, 'onCurrencyChanged', None) or getattr(inst, 'updateMoney', None)
                        if callable(c_fn):
                            try: c_fn()
                            except Exception: pass

                        p_fn = getattr(inst, '_refreshBuyBtnPurchaseLimit', None)
                        if callable(p_fn):
                            try: p_fn()
                            except Exception: pass

                if prop_ids:
                    _enter_item_display(prop_ids, 'mall_buy')
                else:
                    tip_fn = getattr(mgr, 'showSystemTip', None) or getattr(mgr, 'systemTip', None) or getattr(mgr, 'showTip', None)
                    if callable(tip_fn):
                        try: tip_fn(u"Purchase successful!")
                        except Exception: pass
        except Exception as e:
            _w("[SHOP BUY] UI update error: %r" % e)

    finally:
        setattr(player, '_ros_buying_lock', False)

    return True


def _base_buy_supplement(player, supplement_id, count=1, *args, **kwargs):
    _w("[SUPPLY BUY] _base_buy_supplement called: id=%r count=%r args=%r" % (supplement_id, count, args))
    try:
        supplement_id = int(supplement_id)
    except Exception:
        pass

    if not hasattr(player, 'weekendBuySupplementCntDict') or not isinstance(player.weekendBuySupplementCntDict, dict):
        player.weekendBuySupplementCntDict = {}
    player.weekendBuySupplementCntDict[supplement_id] = player.weekendBuySupplementCntDict.get(supplement_id, 0) + count

    if hasattr(player, 'repertoryPackage') and player.repertoryPackage is not None:
        player.repertoryPackage.add_item(supplement_id, count)

    _persist_account_inventory(player)

    for cb_name in ('onBuySupplementSuccess', 'onBuySupplement', 'onOpenSupplementSuccess', 'onOpenSupplement'):
        cb = getattr(player, cb_name, None)
        if callable(cb):
            try:
                cb(0, supplement_id, count)
            except Exception:
                try: cb(supplement_id, count)
                except Exception: pass

    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is not None:
            tip_fn = getattr(mgr, 'showSystemTip', None) or getattr(mgr, 'systemTip', None)
            if callable(tip_fn):
                try: tip_fn(u"Supply Opened Successfully!")
                except Exception: pass
    except Exception:
        pass

    return True


def _handle_base_rpc(player, name, *args, **kwargs):
    _w("[RPC CALL] player.base.%s called with args=%r kwargs=%r" % (name, args, kwargs))
    if name == 'openFreeTreasureChest':
        return _base_open_free_treasure_chest(player, boosted=False)
    if name == 'freeBoostAndOpen':
        return _base_open_free_treasure_chest(player, boosted=True)
    if name == 'getDailyActivityReward':
        return _base_get_daily_activity_reward(player, *args, **kwargs)
    if name == 'getWeeklyActivityReward':
        return _base_get_weekly_activity_reward(player, *args, **kwargs)
    if name == 'getActivityReward':
        return _base_get_activity_reward(player, *args, **kwargs)
    if name in ('equipAppearance', 'tryOnAppearance'):
        return _base_equip_appearance(player, args[0] if args else None)
    if name in ('unloadAppearance', 'tryOffAppearance'):
        return _base_unload_appearance(player, args[0] if args else None)
    if name in ('cancelTryOnAllRequest', 'cancelTryOnAll'):
        return _base_cancel_try_on_all(player)
    if name in ('setDtsAppearanceGender', 'changeGender', 'switchGender', 'setGender', 'onTeammateUpdateGender'):
        return _base_set_dts_appearance_gender(player, args[0] if args else 2)
    if name in ('operatePropPermanentUse', 'operatePropTimeLimitUse', 'operatePropUse'):
        return _base_operate_prop_use(player, args[0] if args else None, args[1] if len(args)>1 else 1)
    if name in ('operatePropSell', 'sellProp'):
        return _base_operate_prop_sell(player, args[0] if args else None, args[1] if len(args)>1 else 1)
    if name in ('operatePropDecompose', 'decomposeAppearance'):
        return _base_operate_prop_decompose(player, args[0] if args else None, args[1] if len(args)>1 else 1)
    if any(k in name.lower() for k in ('buymall', 'buygoods', 'buycloth', 'buyitem', 'buydts')):
        goods_id = args[0] if args else 1
        count = args[1] if len(args) > 1 and isinstance(args[1], int) else 1
        return _base_buy_mall_goods(player, goods_id, count, *args, **kwargs)
    if any(k in name.lower() for k in ('buysupplement', 'opensupplement', 'lottery', 'buybox', 'draw')):
        supp_id = args[0] if args else 1
        count = args[1] if len(args) > 1 and isinstance(args[1], int) else 1
        return _base_buy_supplement(player, supp_id, count, *args, **kwargs)
    if 'gender' in name.lower() or 'sex' in name.lower():
        return _base_set_dts_appearance_gender(player, args[0] if args else 2)
    if 'use' in name.lower():
        _w("[RPC USE] %s %r" % (name, args))
        return _base_operate_prop_use(player, args[0] if args else None, args[1] if len(args)>1 else 1)
    return None


def _reset_daily_activity_state(player, *args, **kwargs):
    _seed_daily_activity_state(player, force=True)
    _sync_daily_activity(player, getattr(player, 'dailyActivity', 0))
    _sync_weekly_activity(player, getattr(player, 'weeklyActivity', 0))
    _sync_daily_reward_states(player, getattr(player, 'dailyActivityRewardState', []))
    _sync_weekly_reward_states(player, getattr(player, 'weeklyActivityRewardState', []))
    _sync_activity_progress(player, getattr(player, 'activityProgress', []))
    _sync_activity_state(player, getattr(player, 'activityState', []))
    return None


def _attach_offline_feature_methods(player):
    """Patch callables onto existing old stub instances too; class methods cover new instances."""
    try: player.hasDailyActivityReward = lambda *a, **k: _player_has_daily_activity_reward(player)
    except Exception: pass
    try: player.resetDailyActivityState = lambda *a, **k: _reset_daily_activity_state(player, *a, **k)
    except Exception: pass
    try: player.syncDailyActivity = lambda value, *a, **k: _sync_daily_activity(player, value)
    except Exception: pass
    try: player.syncWeeklyActivity = lambda value, *a, **k: _sync_weekly_activity(player, value)
    except Exception: pass
    try: player.syncDailyActivityRewardState = lambda states, *a, **k: _sync_daily_reward_states(player, states)
    except Exception: pass
    try: player.syncWeeklyActivityRewardState = lambda states, *a, **k: _sync_weekly_reward_states(player, states)
    except Exception: pass
    try: player.syncSingleDailyActivityRewardState = lambda index, state, *a, **k: _sync_single_daily_reward_state(player, _as_int(index, 0), state)
    except Exception: pass
    try: player.syncSingleWeeklyActivityRewardState = lambda index, state, *a, **k: _sync_single_weekly_reward_state(player, _as_int(index, 0), state)
    except Exception: pass
    try: player.syncActivityProgress = lambda progress, *a, **k: _sync_activity_progress(player, progress)
    except Exception: pass
    try: player.syncSingleActivityProgress = lambda index, count, *a, **k: _sync_single_activity_progress(player, _as_int(index, 0), count)
    except Exception: pass
    try: player.syncActivityState = lambda states, *a, **k: _sync_activity_state(player, states)
    except Exception: pass
    try: player.syncSingleActivityState = lambda index, state, *a, **k: _sync_single_activity_state(player, _as_int(index, 0), state)
    except Exception: pass
    try: player.syncStartTimings = lambda timestamps, *a, **k: _sync_start_timings(player, timestamps)
    except Exception: pass
    try: player.syncNumFreeChestOpenedToday = lambda count, *a, **k: _sync_num_free_chest(player, count)
    except Exception: pass
    try: player.onOpenFreeTreasureChest = lambda items, *a, **k: _open_free_treasure_chest_callback(player, items)
    except Exception: pass
    try: player.onGetActivityReward = lambda items, *a, **k: _daily_activity_reward_callback(player, items, 'activity_reward')
    except Exception: pass


def _dts_prop_type(row):
    prop_type = _obj_get(row, ('PROP_TYPE', 'propType', 'prop_type'), None)
    typ = _obj_get(prop_type, ('type', 'TYPE'), None)
    try:
        typ = _DTS_PROP_TYPE_ALIASES.get(typ, typ)
    except Exception:
        pass
    return typ


def _iter_raw_dts_hall_prop_rows():
    out = []
    base = os.path.join(_TOOLS_DIR, 're', 'list')
    row_pat = re.compile(r'(?m)^    (\d+)\s*:\s*\{')
    type_pat = re.compile(r"'PROP_TYPE'\s*:\s*\{.*?'type'\s*:\s*'([^']+)'", re.S)
    for fname in _RAW_DTS_PROP_FILES:
        path = os.path.join(base, fname)
        try:
            f = open(path, 'rb')
            try:
                text = f.read()
            finally:
                f.close()
            if not isinstance(text, str):
                text = text.decode('utf-8', 'ignore')
            matches = list(row_pat.finditer(text))
            for idx, match in enumerate(matches):
                start = match.start()
                end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
                block = text[start:end]
                typ_match = type_pat.search(block)
                if typ_match is None:
                    continue
                try:
                    prop_id = int(match.group(1))
                except Exception:
                    continue
                out.append((prop_id, {'PROP_TYPE': {'type': typ_match.group(1)}}))
        except Exception as e:
            _w("[stub raw DTS fallback skip %s: %r]" % (fname, e))
    return out


def _iter_dts_hall_prop_rows():
    modules = []
    try:
        from shared import legacyProperties as LP
        modules.append(LP)
    except Exception:
        pass
    try:
        import properties as P
        modules.append(P)
    except Exception:
        pass
    for mod in modules:
        for fn_name in ('iterDtsHallPropData', 'iterDtsHallPropDatas'):
            try:
                fn = getattr(mod, fn_name, None)
                if not callable(fn):
                    continue
                rows = fn()
                try:
                    pairs = rows.iteritems()
                except Exception:
                    pairs = None
                out = []
                if pairs is not None:
                    for prop_id, row in pairs:
                        out.append((prop_id, row))
                    return out
                for entry in rows:
                    try:
                        if isinstance(entry, tuple) and len(entry) == 2:
                            out.append((entry[0], entry[1]))
                            continue
                    except Exception:
                        pass
                    prop_id = _obj_get(entry, ('id', 'ID', 'key', 'KEY'), None)
                    if prop_id is not None:
                        out.append((prop_id, entry))
                if out:
                    return out
            except Exception:
                pass
    raw = _iter_raw_dts_hall_prop_rows()
    if raw:
        _w("[stub raw DTS fallback loaded %d rows]" % len(raw))
    return raw


# ============================ the stub ============================
class StubPlayer(object):
    _cc_stub = True

    def __init__(self):
        ui = _user_info()
        # ---- IDENTITY (Athlete own props; KB_06 2.1/2.2) ----
        rid = ui.get('roleID', 0)
        try:
            rid = int(rid)
        except Exception:
            rid = 0
        if rid <= 0:
            rid = 10001                                # gid must be nonzero/positive (it becomes roleID)
        self.gid = rid
        nick = ui.get('playerNickname') or 'Survivor'
        self.baseNickname = nick
        self.playerName = nick
        self.nickName = nick
        self.nickname = nick
        self.name = nick
        self.portrait = ''                             # STRING (avatar key); native setString-safe
        self.baseLevel = 1
        self.level = 1
        self.exp = 0
        self.force = 0
        # ---- DTS LEVEL / RANK (the "23 / 战地之神" badge; LOBBY_06) -- REAL ints so the genuine
        #      UIMain.updateLevel + _init_self_ui setters overwrite the MainScene.csb placeholder.
        #      score=0 -> rank_utils.getRankDict(0) -> section 0 -> pvp_icon_0.png (clean lowest tier).
        self.dtsLevel = 1
        self.dtsExp = 0
        self.score = 0
        self.maxScore = 0
        self.headFrameTag = 0                          # int profile-frame id (0 = none)
        self.baseCharacterType = 10002                 # the chosen career (character_map[1]=10002)
        self.identifyTagID = 0
        self.proficiencyState = -1
        self.freshManState = False
        self.finishedDtsTraining = 1
        self.enterGameCountRecord = 0
        self.realNameAuthed = True
        self.isTourist = False
        self.redBadgeInfo = {}
        self.processedRedPoints = []
        self.newFunctionGuideRecord = {}
        self.oldNicknameList = []
        # NOTE: the deeper on_enter red-hint fields (dataRedHint, hallPortraitHasTip) are deliberately NOT
        # seeded -- several are CALLED as methods (`player.hallPortraitHasTip()`), so a typed attr (e.g. False)
        # breaks with 'bool not callable'. The benign callable-and-bitwise-safe _NULL catch-all handles them
        # correctly as both attr & method; `dataRedHint & UI_RED_HINT_*` is covered by _Null.__and__ -> 0.
        # The CHAT fields below (n_ignored / bigSpeakerNum / chatMsgBuffer) ARE read as plain attributes
        # (UIDtsChat.on_enter: updateRemindOfInvitations(player.n_ignored); refreshBigSpeakerRemainNum ->
        # str(player.bigSpeakerNum); popChatBuffer reads chatMsgBuffer) -> safe to seed as plain values (FIX_03).
        self.chatMsgBuffer = []          # popChatBuffer returns/clears this (typed empty buffer)
        self.n_ignored = 0               # updateRemindOfInvitations -> '0', hides the remind
        self.bigSpeakerNum = 0           # refreshBigSpeakerRemainNum -> '0' not blank (FIX_03 E)
        # ---- CURRENCY (iCurrency; KB_06 3) ----
        self.gp = 999999
        self.sp = 999999
        self.freeYuanbao = 999999
        self.payYuanbao = 999999
        # iCurrency.getCurrencyAmount(YUANBAO) reads the `yuanbao` property DIRECTLY (not free/payYuanbao);
        self.yuanbao = 999999
        self.currencyList = []
        self.freezedCurrencyIDs = []
        self.isFreezeYuanbao = False
        self.everyDayShare = 0
        # ---- TEAM (iHallTeam; KB_06 4) -- CORRECT SOLO VALUES ----
        # isInFormedTeam is read BOTH as an attribute (UIModes.isInTeam) AND called as a method
        # (UIMain._init_ui_visibilities/_setLeaderIcon) -> _CBool satisfies both. Solo = False.
        self.isInFormedTeam = _CBool(False)            # THE decisive 'in a team' flag (solo = False)
        self.hallTeamData = {}                          # {gid: member} -- empty for a clean solo lobby
        self.hallTeamLeaderGID = 0
        self.hallTeamMemberPosition = {}
        self.hallTeamInvitation = {}
        self.hallTeamType = _default_team_type()        # GameEnterType.RANKED -- the genuine solo default
        self.hallTeamSize = 1
        self.hallTeamMapGroup = _default_map_group()    # valid map group (avoids UIModes._set_map KeyError)
        self.hallTeamReady = False
        self.isEnteringHallTeam = False
        self.occupation = 0
        self.selectedHero = 0
        self.candidateHeros = []
        self.canMatchHuoCheZhan = False
        self.canMatchBigMap = False
        self.canMatchFPSMode = False
        self.canMatchNextGen = False
        self.canMatchOccupation = False
        self.guideModePanelVisible = False
        # ---- MATCHING state (read by UIMain.on_enter / is_matching; iHallTeam.onCreate defaults) ----
        self.matchingState = _none_match_state()        # BattleMatchState.NONE -> idle (clean START)
        self.matchingStartTime = 0
        self.matchingAuto = True                         # onCreate default
        self.matchingRandom = False
        self.matchingRandomSize = 0
        self.matchingSubMode = None                      # onCreate default (None, not _NULL)
        self.matchTargetTime = 0
        self.matchingCommander = False
        self.enableCommanderMode = False
        self.matchingMapID = _battle_ground_map_id()     # onCreate default = const.BATTLE_GROUND_MAP_ID
        self.openRankedGame = True
        self.canMatchLimitGameTypes = set()              # onCreate sets a set(); membership-tested in _doGoMatch
        self.gameTypeGoingToStart = 0
        self.timeStampGameTypeStart = 0
        self.airWarOpen = False
        self.creditScore = 0
        # ---- misc display fields the lobby reads ----
        self.giftCount = 0
        self.timerUsePropGottenDict = {}
        self.mallDefaultUIContent = ''                 # STRING (read in _get_ui -> native setString)
        # ---- STORE / MALL fields (LOBBY_01 3g; iMall.enterHall) -- real typed defaults so the mall panel's
        #      field reads return {}/0 (not _NULL). The shelf list itself is filled by the local-config
        #      autofill in cc_mainlobby (_patch_mall_supply_autofill, DEEP_03 U6), not by these. ----
        self.availableMallGoodsDict = {}
        self.recordMallGoods = {}
        self.clothMallSortInfo = {}
        self.giftMallSortInfo = {}
        self.clientBuyTimes = {}
        self.weaponAppearanceSortInfo = {}
        self.treasureMallOpenState = 0                 # const.TreasureMallOpenState.* (0 = not OPEN -> hidden)
        # ---- SUPPLY / SUPPLEMENT fields (LOBBY_02 3b/3c; iSupplement.enterHall) ----
        self.availSupplementDict = {}                  # iSupplement.enterHall cache (empty offline)
        self.weekendAwardReceivedRecord = {}
        self.weekendBuySupplementCntDict = {}
        self.supplementWatchAdData = {}
        self.lastPayCurrencyID = 0
        self.dtsStarDiamondCanUseHalfYuanbao = False
        self.hostID = 0                                # Steam gate: 0 not in STEAM_HOST_ID_LIST -> skipped
        self.friendNum = 0
        self.onLineFriend = {}
        self.payedPartnerInviters = []
        self.payedPartnerInvitees = []
        self.dtsNameplateAppearance = ''
        # CHARACTER (item 3): connect to the GAME'S OWN character data (NOT a hardcoded/guessed model). The
        # genuine UIMain._display_self uses player.dts_show_model_path + player.dtsShowDressInfo (falling back to
        # legacyProperties.getCharactersData(getCharacterType()) defaults) -> scene.createDressModelAsync. Seed
        # the stub's show-model + show-dress from the genuine character-data table so the genuine pipeline has the
        # correct inputs. (It still needs a real hallScene to actually render -- see cc_mainlobby _seed_hallscene;
        # offline that is scene-blocked, so this is the data half of the genuine connection.)
        self.dtsAppearancePackage = _RosPackage()
        self.dtsAppearanceGender = 1
        self.dtsAppearanceEthnicity = 0
        self.dtsWearableAppearanceList = []
        self.dtsBodyAppearanceList = []
        self.dtsDyeingAppearanceList = []
        self.dtsWeaponAppearanceList = []
        self.dtsBattlegroundPropAppearanceList = []
        self.dtsVehicleAppearanceList = []
        self.dtsShowWearableAppearanceList = []
        self.dtsShowBodyAppearanceList = []
        self.dtsShowDyeingAppearanceList = []
        self.dtsShowWeaponAppearanceList = []
        self.dtsShowBattlegroundPropAppearanceList = []
        self.dtsShowVehicleAppearanceList = []
        self.dtsTagAppearanceList = []
        self.dtsShowTagAppearanceList = []
        self.repertoryPackage = _RosPackage()
        self._cc_remake_appearance_ids = []
        self._ros_cosmetics_owned = set()
        self.isLastExchangeValid = _CBool(False)
        self.isFirstTimeRemake = _CBool(False)
        self.characterType = 10002
        self.gender = 1
        self.GENDER = 1
        self.dts_show_model_path = 'character/dataosha_male/male.gim'
        self.dtsShowDressInfo = [1101, 2101, 4101, 5101]
        _male_dress = {
            'HAIR': 1101, 'HEAD': 2101, 'BODY': 4101, 'ARM': 5101, 'LEG': 5101,
            'hair': 1101, 'head': 2101, 'body': 4101, 'arm': 5101, 'leg': 5101,
        }
        self.characterInfo = {
            'characterType': 10002, 'baseCharacterType': 10002,
            'GENDER': 1, 'gender': 1,
            'dts_model_path': self.dts_show_model_path,
            'model_path': self.dts_show_model_path,
            'dts_show_model_path': self.dts_show_model_path,
            'show_model_path': self.dts_show_model_path,
            'hittest_model': 'character/dataosha_male/male_hit.gim',
            'dtsShowDressInfo': list(self.dtsShowDressInfo),
            'dtsDressInfo': list(self.dtsShowDressInfo),
            'dressInfo': _male_dress, 'DRESS_INFO': _male_dress,
            'dress_info': _male_dress,
            'model_scale': (1.0, 1.0, 1.0),
        }
        try:
            from shared import legacyProperties as _LP
            _cd = _LP.getCharactersData(self.baseCharacterType)
            _model = getattr(_cd, 'dts_show_model_path', '') or ''
            if 'character/dataosha_male/' in str(_model).replace('\\', '/'):
                self.dts_show_model_path = _model
                self.characterInfo['dts_model_path'] = self.dts_show_model_path
                self.characterInfo['model_path'] = self.dts_show_model_path
                self.characterInfo['dts_show_model_path'] = self.dts_show_model_path
                self.characterInfo['show_model_path'] = self.dts_show_model_path
                self.characterInfo['hittest_model'] = 'character/dataosha_male/male_hit.gim'
            _w("[stub connected genuine character data: model=%r dress=%r]"
               % (self.dts_show_model_path, self.dtsShowDressInfo))
        except Exception as _e:
            _w("[stub genuine character-data connect skip %r]" % (_e,))
        self._seed_dts_appearance_lists()
        # ---- restore persistent account items & inventory ----
        try:
            u_info = _user_info()
            if u_info:
                saved_owned = u_info.get('owned_appearances', [])
                owned_ids = store_rules.normalize_ids(saved_owned)
                self._ros_cosmetics_owned = set(owned_ids)
                self.dtsAppearancePackage.set_owned_ids(owned_ids)

                saved_wearables = u_info.get('dtsWearableAppearanceList')
                if saved_wearables is None:
                    saved_wearables = owned_ids
                self.dtsWearableAppearanceList = store_rules.filter_owned(
                    saved_wearables, owned_ids)

                for attr in ('dtsDyeingAppearanceList', 'dtsBodyAppearanceList',
                             'dtsWeaponAppearanceList', 'dtsVehicleAppearanceList',
                             'dtsBattlegroundPropAppearanceList', 'dtsTagAppearanceList',
                             'dtsShowWearableAppearanceList', 'dtsShowWeaponAppearanceList',
                             'dtsShowVehicleAppearanceList', 'dtsShowBodyAppearanceList',
                             'dtsShowBattlegroundPropAppearanceList', 'dtsShowDyeingAppearanceList',
                             'dtsShowTagAppearanceList'):
                    if attr in u_info and isinstance(u_info[attr], (list, tuple)):
                        setattr(self, attr, store_rules.filter_owned(
                            u_info[attr], owned_ids))

                if '_cc_show_weapon_by_gun' in u_info and isinstance(u_info['_cc_show_weapon_by_gun'], dict):
                    self._cc_show_weapon_by_gun = {
                        int(k): int(v) for k, v in u_info['_cc_show_weapon_by_gun'].items()
                        if str(k).isdigit() and str(v).isdigit() and int(v) in self._ros_cosmetics_owned}
                if '_cc_show_vehicle_by_land' in u_info and isinstance(u_info['_cc_show_vehicle_by_land'], dict):
                    self._cc_show_vehicle_by_land = {
                        int(k): int(v) for k, v in u_info['_cc_show_vehicle_by_land'].items()
                        if str(k).isdigit() and str(v).isdigit() and int(v) in self._ros_cosmetics_owned}

                rep_counts = u_info.get('repertory_counts') or {}
                if isinstance(rep_counts, dict) and rep_counts:
                    self.repertoryPackage = _RosPackage(rep_counts)
                elif 'recordMallGoods' in u_info and isinstance(u_info['recordMallGoods'], dict):
                    self.repertoryPackage = _RosPackage(u_info['recordMallGoods'])

                if 'recordMallGoods' in u_info and isinstance(u_info['recordMallGoods'], dict):
                    self.recordMallGoods.update(u_info['recordMallGoods'])
                if 'clientBuyTimes' in u_info and isinstance(u_info['clientBuyTimes'], dict):
                    self.clientBuyTimes.update(u_info['clientBuyTimes'])
                if 'gp' in u_info and u_info['gp'] is not None:
                    self.gp = int(u_info['gp'])
                if 'yuanbao' in u_info and u_info['yuanbao'] is not None:
                    self.yuanbao = int(u_info['yuanbao'])
                if 'payYuanbao' in u_info and u_info['payYuanbao'] is not None:
                    self.payYuanbao = int(u_info['payYuanbao'])

                saved_gender = u_info.get('dtsAppearanceGender') or u_info.get('gender')
                if saved_gender == 2 or u_info.get('baseCharacterType') == 10001 or u_info.get('characterType') == 10001:
                    _base_set_dts_appearance_gender(self, 2)
        except Exception as e:
            _w("[stub restore inventory ERR %r]" % e)
        # ---- offline reward state + mailboxes ----
        _seed_offline_feature_state(self, force=True)

    def _seed_dts_appearance_lists(self):
        self._cc_remake_appearance_ids = []
        self.dtsAppearancePackage.set_owned_ids([])
        _w("[stub] catalog appearances are no longer treated as owned items")

    # --- methods the genuine getters CALL (must be real callables) ---
    def isInTeam(self):
        # UIModes/UIMain getters do `player.isInTeam()`; solo -> False
        return bool(self.isInFormedTeam)

    def getCharacterType(self):
        # _display_self does legacyProperties.getCharactersData()[player.getCharacterType()]
        return getattr(self, 'characterType', getattr(self, 'baseCharacterType', 10002))

    def getBaseCharacterType(self, *a, **k):
        return getattr(self, 'baseCharacterType', 10002)

    def getDtsAppearanceGender(self, *a, **k):
        return getattr(self, 'dtsAppearanceGender', 1)

    def getGender(self, *a, **k):
        return getattr(self, 'gender', 1)

    def getSex(self, *a, **k):
        return getattr(self, 'gender', 1)

    def setDtsAppearanceGender(self, gender=2, *a, **k):
        return _base_set_dts_appearance_gender(self, gender)

    def changeGender(self, gender=2, *a, **k):
        return _base_set_dts_appearance_gender(self, gender)

    def switchGender(self, gender=2, *a, **k):
        return _base_set_dts_appearance_gender(self, gender)

    def setGender(self, gender=2, *a, **k):
        return _base_set_dts_appearance_gender(self, gender)

    def getCurrencyAmount(self, currencyID, *a, **k):
        try:
            import const
            if currencyID == const.MallCurrencyType.GP:
                return self.gp
            if currencyID == const.MallCurrencyType.YUANBAO:
                return self.yuanbao
            if currencyID == const.MallCurrencyType.PAY_YUANBAO:
                return self.payYuanbao
        except Exception:
            pass
        for c in self.currencyList:
            try:
                if getattr(c, 'id', None) == currencyID:
                    return getattr(c, 'num', 0)
            except Exception:
                pass
        return 0

    def _getCurrencyAmount(self, currencyID, *a, **k):
        return self.getCurrencyAmount(currencyID, *a, **k)

    def hasEnoughCurrency(self, *a, **k):
        currency_id = k.get('currencyID', k.get('currency_id'))
        amount = k.get('amount', k.get('need'))
        if currency_id is None and len(a) > 0:
            currency_id = a[0]
        if amount is None and len(a) > 1:
            amount = a[1]
        try:
            unused_kind, unused_location, balance = _store_currency_location(
                self, currency_id)
        except store_rules.StoreRuleError:
            return False
        return store_rules.can_afford(amount, balance)

    def onBuyMallGood(self, *a, **k):
        return None

    def onBuyMallGoodSuccess(self, *a, **k):
        return None

    def onBuyMallGoods(self, *a, **k):
        return None

    def onBuyMallGoodsSuccess(self, *a, **k):
        return None

    def onBuyGood(self, *a, **k):
        return None

    def onBuyGoodSuccess(self, *a, **k):
        return None

    def onBuyGoods(self, *a, **k):
        return None

    def onBuyGoodsSuccess(self, *a, **k):
        return None

    def getItemCnt(self, *a, **k):
        return self.repertoryPackage.getItemCnt(*a, **k)

    def getItemDefaultInfo(self, *a, **k):
        return {}

    def monthPayRebateCountDonwFun(self, *a, **k):
        return '00d00h'

    def getNextTotalExp(self, *a, **k):
        return 100

    def isOpenMatchOccupation(self, *a, **k):
        return False

    def getOpenMaintenanceFightTipFlag(self, *a, **k):
        return False

    # --- DTS appearance / Looks read-only accessors ---
    def getDtsAppearanceCnt(self, appearanceID=None, *a, **k):
        try:
            return self.dtsAppearancePackage.getItemCnt(appearanceID)
        except Exception:
            return 0

    def getDtsAppearanceAllItems(self, *a, **k):
        try:
            return self.dtsAppearancePackage.getAllItems()
        except Exception:
            return []

    def getDtsAppearanceChecked(self, appearanceID=None, *a, **k):
        return self.isAppearanceEquiped(appearanceID, *a, **k)

    def getDtsAppearanceItemCnt(self, appearanceID=None, *a, **k):
        return self.getDtsAppearanceCnt(appearanceID)

    def getPermanentDtsAppearanceItemCnt(self, appearanceID=None, *a, **k):
        return self.getDtsAppearanceCnt(appearanceID)

    def getDtsAppearanceItemCntWithTimeLimit(self, appearanceID=None, *a, **k):
        return self.getDtsAppearanceCnt(appearanceID)

    def isAppearanceShow(self, appearanceID=None, *a, **k):
        return True

    def isAppearanceEquiped(self, appearanceID=None, *a, **k):
        if appearanceID is None:
            return False
        try:
            aid = int(appearanceID)
        except Exception:
            aid = appearanceID
        for attr in ('dtsShowWearableAppearanceList', 'dtsShowWeaponAppearanceList',
                     'dtsShowVehicleAppearanceList', 'dtsShowBattlegroundPropAppearanceList',
                     'dtsShowBodyAppearanceList', 'dtsShowDyeingAppearanceList',
                     'dtsShowTagAppearanceList'):
            try:
                seq = getattr(self, attr, [])
                if isinstance(seq, (list, tuple, set)) and aid in seq:
                    return True
                if isinstance(seq, dict) and aid in seq.values():
                    return True
            except Exception:
                pass
        return False

    def getSameSlotShowAppearance(self, appearanceID=None, *a, **k):
        if appearanceID is None:
            return None
        try:
            aid = int(appearanceID)
        except Exception:
            aid = appearanceID
        slot = _looks_wearable_slot(aid)
        if slot is not None:
            for cur_id in getattr(self, 'dtsShowWearableAppearanceList', []):
                if cur_id != aid and _looks_wearable_slot(cur_id) == slot:
                    return cur_id
        return None

    def getDtsWearableAppearanceList(self, *a, **k):
        return list(self.dtsWearableAppearanceList)

    def getDtsBodyAppearanceList(self, *a, **k):
        return list(self.dtsBodyAppearanceList)

    def getDtsBobyAppearanceList(self, *a, **k):
        return list(self.dtsBodyAppearanceList)

    def getDtsDyeingAppearanceList(self, *a, **k):
        return list(self.dtsDyeingAppearanceList)

    def getDtsWeaponAppearanceList(self, *a, **k):
        return list(self.dtsWeaponAppearanceList)

    def getDtsBattlegroundPropAppearanceList(self, *a, **k):
        return list(self.dtsBattlegroundPropAppearanceList)

    def getDtsBattleGroundPropAppearanceList(self, *a, **k):
        return list(self.dtsBattlegroundPropAppearanceList)

    def getDtsVehicleAppearanceList(self, *a, **k):
        return list(self.dtsVehicleAppearanceList)

    def getDtsTagAppearanceList(self, *a, **k):
        return list(self.dtsTagAppearanceList)

    def getDtsShowWearableAppearanceList(self, *a, **k):
        return list(self.dtsShowWearableAppearanceList)

    def getDtsShowBodyAppearanceList(self, *a, **k):
        return list(self.dtsShowBodyAppearanceList)

    def getDtsShowBobyAppearanceList(self, *a, **k):
        return list(self.dtsShowBodyAppearanceList)

    def getDtsShowDyeingAppearanceList(self, *a, **k):
        return list(self.dtsShowDyeingAppearanceList)

    def getDtsShowWeaponAppearanceList(self, *a, **k):
        return list(self.dtsShowWeaponAppearanceList)

    def getDtsShowBattlegroundPropAppearanceList(self, *a, **k):
        return list(self.dtsShowBattlegroundPropAppearanceList)

    def getDtsShowBattleGroundPropAppearanceList(self, *a, **k):
        return list(self.dtsShowBattlegroundPropAppearanceList)

    def getDtsShowVehicleAppearanceList(self, *a, **k):
        return list(self.dtsShowVehicleAppearanceList)

    def getDtsShowTagAppearanceList(self, *a, **k):
        return list(self.dtsShowTagAppearanceList)

    def getDtsAllAppearanceList(self, *a, **k):
        out = []
        for seq in (self.dtsWearableAppearanceList, self.dtsBodyAppearanceList,
                    self.dtsDyeingAppearanceList, self.dtsWeaponAppearanceList,
                    self.dtsBattlegroundPropAppearanceList, self.dtsVehicleAppearanceList,
                    self.dtsTagAppearanceList):
            try:
                out.extend(list(seq))
            except Exception:
                pass
        return out

    def getShowWeaponAppearanceIDByGunID(self, gunID, *a, **k):
        try:
            gid = int(gunID)
            mapping = getattr(self, '_cc_show_weapon_by_gun', {}) or {}
            if gid in mapping:
                return mapping[gid]
        except Exception:
            pass
        return 0

    def getShowVehicleAppearanceIDByLandVehicleID(self, landVehicleID, *a, **k):
        try:
            lid = int(landVehicleID)
            mapping = getattr(self, '_cc_show_vehicle_by_land', {}) or {}
            if lid in mapping:
                return mapping[lid]
        except Exception:
            pass
        return 0

    def getDtsAppearanceItemCntByType(self, *a, **k):
        return 0

    def getRepertoryPackageItemCnt(self, propID=None, *a, **k):
        if propID is None:
            return 0
        try:
            return self.repertoryPackage.getItemCnt(propID)
        except Exception:
            return 0

    def hasDecomposedAppearance(self, *a, **k):
        return False

    def getDecomposeAppearance(self, *a, **k):
        return []

    def canShareWeapon(self, *a, **k):
        return False

    def canShareCostume(self, *a, **k):
        return False

    def isDtsAppearanceCultivateRuleCompleted(self, *a, **k):
        return False

    def isLastExchangeValid(self, *a, **k):
        return False

    def getAllDtsAppearanceCanRemake(self, *a, **k):
        return list(self._cc_remake_appearance_ids)

    def changeHallTeamType(self, *a, **k):
        return None

    # --- CHAT real callables (don't lean on _NULL); UIDtsChat.on_enter/sendMessage call these (FIX_03 3a) ---
    def getNationalFlag(self, *a, **k):
        # iChat/UIDtsChat read it for {'Flag': ...}; offline -> no flag
        return ''

    def popChatBuffer(self, *a, **k):
        # genuine returns + clears chatMsgBuffer; offline starts empty
        b = self.chatMsgBuffer
        self.chatMsgBuffer = []
        return b

    # --- FreeBox / Daily Mission server-push shaped methods ---
    def hasDailyActivityReward(self, *a, **k):
        return _player_has_daily_activity_reward(self)

    def resetDailyActivityState(self, *a, **k):
        return _reset_daily_activity_state(self, *a, **k)

    def syncDailyActivity(self, value, *a, **k):
        return _sync_daily_activity(self, value)

    def syncWeeklyActivity(self, value, *a, **k):
        return _sync_weekly_activity(self, value)

    def syncDailyActivityRewardState(self, states, *a, **k):
        return _sync_daily_reward_states(self, states)

    def syncWeeklyActivityRewardState(self, states, *a, **k):
        return _sync_weekly_reward_states(self, states)

    def syncSingleDailyActivityRewardState(self, index, state, *a, **k):
        return _sync_single_daily_reward_state(self, _as_int(index, 0), state)

    def syncSingleWeeklyActivityRewardState(self, index, state, *a, **k):
        return _sync_single_weekly_reward_state(self, _as_int(index, 0), state)

    def syncActivityProgress(self, progress, *a, **k):
        return _sync_activity_progress(self, progress)

    def syncSingleActivityProgress(self, index, count, *a, **k):
        return _sync_single_activity_progress(self, _as_int(index, 0), count)

    def syncActivityState(self, states, *a, **k):
        return _sync_activity_state(self, states)

    def syncSingleActivityState(self, index, state, *a, **k):
        return _sync_single_activity_state(self, _as_int(index, 0), state)

    def syncStartTimings(self, timestamps, *a, **k):
        return _sync_start_timings(self, timestamps)

    def syncNumFreeChestOpenedToday(self, count, *a, **k):
        return _sync_num_free_chest(self, count)

    def onOpenFreeTreasureChest(self, items, *a, **k):
        return _open_free_treasure_chest_callback(self, items)

    def onGetActivityReward(self, items, *a, **k):
        return _daily_activity_reward_callback(self, items, 'activity_reward')

    def __getattr__(self, n):
        # diagnostic: record accessed-but-unmapped attr names (capped) so a boot reveals what to seed next.
        try:
            acc = sys._ros_stub_acc
        except Exception:
            acc = sys._ros_stub_acc = []
        if len(acc) < 600 and n not in acc:
            acc.append(n)
        return _NULL


# ============================ isinstance net (subclass-equivalent registration) ============================
def register_isinstance(stub_cls=StubPlayer):
    """Make isinstance(<our stub>, PlayerAthlete) return True so the genuine `player` property gates return the
    stub instead of None -- the Phase-1-correct way (vs hand-neutering 6 gates). NARROW: True only for our own
    stub instances; every other check delegates to the original. Idempotent."""
    try:
        Ath = __import__('Athlete', fromlist=['PlayerAthlete'])
        PA = getattr(Ath, 'PlayerAthlete', None)
        if PA is None:
            _w("[isinstance net: PlayerAthlete not importable]"); return False
        meta = type(PA)
        if getattr(meta, '_cc_ic', False):
            return True
        orig = meta.__dict__.get('__instancecheck__', None)

        def _ic(cls, inst):
            try:
                if cls is PA and getattr(inst, '_cc_stub', False):
                    return True
            except Exception:
                pass
            if orig is not None:
                return orig(cls, inst)
            return type.__instancecheck__(cls, inst)
        try:
            meta.__instancecheck__ = _ic
            meta._cc_ic = True
            _w("[isinstance net installed on metaclass %r (stub passes isinstance PlayerAthlete)]" % (meta,))
            return True
        except Exception as e:
            _w("[isinstance net set ERR %r]" % e)
            return False
    except Exception as e:
        _w("[isinstance net install ERR %r]" % e)
        return False


def install(force=False, register=True):
    """Install the stub as BigWorld.player() IFF there is no genuine player (offline player() is None). When
    `register` (default), also registers the isinstance net so the genuine `player` gates return the stub -- the
    lobby needs this; the create command does NOT (it just derefs player().base.createCharacter), so cc_create
    passes register=False to avoid perturbing create-screen code that assumes player() is None. Idempotent."""
    import BigWorld
    if register:
        register_isinstance()
    cur = None
    try:
        cur = BigWorld.player()
    except Exception:
        cur = None
    if cur is not None and getattr(cur, '_cc_stub', False) and not force:
        try:
            _seed_offline_feature_state(cur, force=False)
        except Exception as e:
            _w("[stub existing feature rewire ERR %r]" % (e,))
        return cur                                     # already our stub
    if cur is not None and not getattr(cur, '_cc_stub', False) and not force:
        _w("[stub: genuine BigWorld.player() present (%r) -> NOT overriding]" % (cur,))
        return cur
    stub = StubPlayer()
    try:
        _seed_offline_feature_state(stub, force=False)
    except Exception as e:
        _w("[stub feature rewire post-init ERR %r]" % (e,))
    try:
        BigWorld.player = (lambda _p=stub: (lambda: _p))()
        _w("[stub installed: gid=%s name=%r isInFormedTeam=%s hallTeamData=%r]"
           % (stub.gid, stub.playerName, stub.isInFormedTeam, stub.hallTeamData))
    except Exception as e:
        _w("[stub install ERR %r]" % e)
    return stub


def get():
    """Return the currently-installed stub (or install one)."""
    import BigWorld
    try:
        cur = BigWorld.player()
        if cur is not None and getattr(cur, '_cc_stub', False):
            return cur
    except Exception:
        pass
    return install()


def current():
    """Compatibility alias used by battle/reveal bootstrap code."""
    return get()
