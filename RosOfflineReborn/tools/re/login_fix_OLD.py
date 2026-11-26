# -*- coding: utf-8 -*-
# Runs INSIDE the live 32-bit ros.exe (injected via inject_old.py).
# Purpose: bypass the SDK-channel gate that makes PLAY do nothing offline, and drive the
# client's login straight to our fake loginApp at 127.0.0.1:20013.
import gc
import os
import sys
import time
import traceback
import types
def _get_tools_dir():
    import os
    target = r"D:\Game\RosOfflineReborn\tools"
    if os.path.exists(target):
        return target
    if '__file__' in globals() and __file__:
        d = os.path.dirname(os.path.abspath(__file__))
        if os.path.basename(d).lower() in ('re', 'servers'):
            return os.path.dirname(d)
        return d
    cwd = os.path.abspath(os.getcwd())
    if os.path.basename(cwd).lower() == 'ros':
        return os.path.normpath(os.path.join(cwd, '..', 'tools'))
    if os.path.exists(os.path.join(cwd, 'tools')):
        return os.path.join(cwd, 'tools')
    return target

_TOOLS_DIR = _get_tools_dir()
LOG = os.path.join(_TOOLS_DIR, 'servers', 'logs', 'LOGIN_FIX_OLD.txt')
USERNAME = os.environ.get('ROS_USERNAME', 'RoSGuest')
SERVER_NAME = os.environ.get('ROS_SERVER_NAME', 'local')
LOGIN_IP = '127.0.0.1'
LOGIN_PORT = '20013'
GROUP_ID = '10001'
PLAY_THROTTLE = 0.75
PLAY_PATCH_VERSION = 2
CLIENT_FALLBACK_DELAY = float(os.environ.get('ROS_CLIENT_FALLBACK_DELAY', '15'))
CLIENT_FALLBACK_MODE = os.environ.get('ROS_CLIENT_FALLBACK', '').strip().lower()
CLIENT_FALLBACK_SELECT = os.path.join(_TOOLS_DIR, 'cc_show.py')
CLIENT_FALLBACK_UIMAIN = os.path.join(_TOOLS_DIR, 'cc_mainlobby.py')


def log(m):
    try:
        f = open(LOG, 'a'); f.write(str(m) + '\n'); f.close()
    except Exception:
        pass


# === OFFLINE CHANNEL STUB + BUILD STAMP =====================================
# Root cause of "stuck at logging in": offline, the native SDK object
# Globals.channel is None, so channel_login.onLoginByServerSauth (set_prop_str)
# and onLoadCharacter (set_user_info) raise and ABORT login before enterHall.
# Install a no-op stub so those calls succeed and login can COMPLETE.
# The BUILD-STAMP line proves from the runtime log that THIS fresh copy ran.
def _ros_install_channel_stub():
    try:
        import Globals as _G
    except Exception:
        log('channel stub: no Globals module')
        return
    _ch = getattr(_G, 'channel', None)
    if _ch is not None and not getattr(_ch, '_ros_offline_stub', False):
        log('=== BUILD-STAMP LOGIN-STAGE5-20260718-A === real Globals.channel present, left as-is')
        return

    class _OfflineChannelStub(object):
        _ros_offline_stub = True
        name = ''
        distribution_channel = ''
        sdk_version = ''

        def get_prop_str(self, *a, **k):
            return ''

        def get_prop_int(self, *a, **k):
            return 0

        def has_feature(self, *a, **k):
            return False

        def has_permission(self, *a, **k):
            return False

        def get_auth_type(self, *a, **k):
            return 0

        def set_prop_str(self, *a, **k):
            return None

        def set_prop_int(self, *a, **k):
            return None

        def set_user_info(self, *a, **k):
            return None

        def game_login_success(self, *a, **k):
            return None

        def __getattr__(self, k):
            return lambda *a, **kk: ''

    _G.channel = _OfflineChannelStub()
    log('=== BUILD-STAMP LOGIN-STAGE5-20260718-A === installed Globals.channel offline stub')


try:
    _ros_install_channel_stub()
except Exception:
    log('channel stub install error:\n' + traceback.format_exc())
# ===========================================================================


def seed_channel_info(reason='startup'):
    try:
        import Globals
        import client_utils as CU
        try:
            string_types = (basestring,)
        except NameError:
            string_types = (str,)
        ci = getattr(Globals, 'channelInfo', None)
        if not isinstance(ci, dict):
            ci = {}
            Globals.channelInfo = ci
        enum = getattr(CU, 'ChannelLoginInfoEnum', None)
        enum_values = {}
        if enum is not None:
            for name in dir(enum):
                if name.startswith('__'):
                    continue
                try:
                    value = getattr(enum, name)
                except Exception:
                    continue
                if isinstance(value, string_types):
                    enum_values[name] = value
        defaults = {
            'UID': '10001',
            'SESSION': 'localsession',
            'PLATFORM': 'pc',
            'DEVICE_ID': 'localdevice',
            'UDID': 'localudid',
            'CHANNEL': 'local',
            'APP_CHANNEL': 'local',
            'PAY_CHANNEL': 'local',
            'SDKVERSION': '1.0',
            'TIME_STAMP': '0',
            'SAUTH_JSON': '{}',
            'LOGIN_TYPE': '0',
            'APPID': '1',
            'DIST_SRC': 'local',
            'EXT_INFO': '{}',
        }
        for name, value in enum_values.items():
            if value not in ci:
                ci[value] = defaults.get(name, 'local')
        ci.setdefault('UIN', '10001')
        try:
            Globals.playerUID = ci.get('UIN', '10001')
            Globals.lastPlayerUID = ci.get('UIN', '10001')
        except Exception:
            pass
        try:
            CU.getChannelInfo()
            log('seeded channelInfo for native player flow (%s): keys=%d' % (reason, len(ci)))
        except Exception as e:
            log('seeded channelInfo but getChannelInfo still raised (%s): %r keys=%r' % (
                reason, e, sorted(ci.keys())))
        return True
    except Exception:
        log('seed_channel_info error (%s):\n%s' % (reason, traceback.format_exc()))
        return False


class _RosCallableBool(int):
    def __new__(cls, value):
        return int.__new__(cls, 1 if value else 0)

    def __call__(self, *args, **kwargs):
        return bool(int(self))


class _RosPackage(object):
    def __init__(self):
        self.itemList = []
        self.layoutInfo = []
        self._packageCapacity = 0

    def __len__(self):
        return 0

    def __iter__(self):
        return iter(())

    def __nonzero__(self):
        return False

    def __bool__(self):
        return False

    def getPermanentItemCnt(self, *args, **kwargs):
        return 0

    def getItemCnt(self, *args, **kwargs):
        return 0

    def getItemList(self, *args, **kwargs):
        return []

    def getAllItems(self, *args, **kwargs):
        return []

    def getItems(self, *args, **kwargs):
        return []

    def getItem(self, *args, **kwargs):
        return None

    def __getattr__(self, name):
        if name.startswith(('get', 'has', 'is', 'can')):
            return lambda *args, **kwargs: 0
        return {}


class _RosAttrBag(object):
    def __init__(self, **fields):
        self.__dict__.update(fields)

    def __getitem__(self, key):
        return getattr(self, key)

    def get(self, key, default=None):
        return getattr(self, key, default)

    def __contains__(self, key):
        return hasattr(self, key)

    def keys(self):
        return self.__dict__.keys()

    def items(self):
        return self.__dict__.items()

    def iteritems(self):
        return iter(self.__dict__.items())

    def copy(self):
        return dict(self.__dict__)


def _child_base_client_property():
    return _RosAttrBag(
        huiliuLastOnlineTimeInReturn=0,
        huiliuIsReturnState=False,
        huiliuOldPlayerReturnVersion=0,
        huiliuLoginAwardLevel=0,
        huiliuReturnStateStartTime=0,
        huiliuLoginAwardGetTime=0,
        package2=_RosPackage(),
        allowFirstDownloadFPSMode=False,
        isPauseDownloadingFPSMode=False,
        huiliuOldPlayerTaskProgress=0,
        huiliuOldPlayerTaskData={},
        huiliuProgressAwardInfo=[],
        huiliuOldPlayerTaskGetData={},
        huiliuHadStateOnce=0,
        itemConvertTimes={},
        timeRangePayAwardInfo={},
        dataRedHint=0,
        portrait='',
    )


def _missing_attr(obj, name, missing):
    try:
        return getattr(obj, name)
    except Exception:
        return missing


def seed_athlete_role_defaults(player, reason='athlete'):
    """Fill server-owned Athlete fields the OLD client expects before its own code runs.

    This is not a UI fallback: the object remains the native PlayerAthlete created by
    createBasePlayer. Values are written only when the stream left the attribute absent.
    """
    if player is None:
        return False
    missing = object()
    try:
        if type(player).__name__ != 'PlayerAthlete':
            return False
    except Exception:
        return False
    try:
        gid = int(os.environ.get('ROS_PLAYER_GID', '10001'), 0)
    except Exception:
        gid = 10001
    try:
        host_id = int(os.environ.get('ROS_ATHLETE_HOST_ID', '4708287'), 0)
    except Exception:
        host_id = 0
    try:
        character_type = int(os.environ.get('ROS_BASE_CHARACTER_TYPE', '10002'), 0)
    except Exception:
        character_type = 10002
    dts_show_model_path = 'character/dataosha_male/male.gim'
    dts_show_dress_info = [1101, 2101, 4101, 5101]
    try:
        from shared import legacyProperties as _LP
        _cd = _LP.getCharactersData(character_type)
        dts_show_model_path = getattr(_cd, 'dts_show_model_path', '') or dts_show_model_path
        _dsi = getattr(_cd, 'dtsShowDressInfo', None)
        if _dsi:
            dts_show_dress_info = list(_dsi)
    except Exception as e:
        log('[athlete-seed character table fallback: %r]' % (e,))
    nick = os.environ.get('ROS_PLAYER_NICK', 'Survivor') or 'Survivor'
    player_name = os.environ.get('ROS_PLAYER_NAME', nick) or nick

    try:
        import const
    except Exception:
        const = None
    try:
        match_none = const.BattleMatchState.NONE if const is not None else 0
    except Exception:
        match_none = 0
    try:
        team_type = const.GameEnterType.RANKED if const is not None else 4
    except Exception:
        team_type = 4
    try:
        map_id = const.BATTLE_GROUND_MAP_ID if const is not None else 0
    except Exception:
        map_id = 0
    try:
        map_group = const.DtsMapBaseType.MAP_4K if const is not None else 1
    except Exception:
        map_group = 1

    role = (
        ('hostID', host_id),
        ('gid', gid),
        ('playerName', player_name),
        ('baseNickname', nick),
        ('nickName', nick),
        ('nickname', nick),
        ('name', nick),
        ('level', 1),
        ('baseLevel', 1),
        ('exp', 0),
        ('force', 0),
        ('dtsLevel', 1),
        ('dtsExp', 0),
        ('score', 0),
        ('maxScore', 0),
        ('headFrameTag', 0),
        ('baseCharacterType', character_type),
        ('identifyTagID', 0),
        ('freshManState', False),
        ('finishedDtsTraining', 1),
        ('enterGameCountRecord', 0),
        ('realNameAuthed', True),
        ('isTourist', False),
        ('isMobileAccount', 0),
        ('msToken', ''),
        ('msTicket', ''),
        ('msHttpAP', ['127.0.0.1', 80, False]),
        ('chatMsgBuffer', []),
        ('n_ignored', 0),
        ('bigSpeakerNum', 0),
        ('gp', 0),
        ('sp', 0),
        ('freeYuanbao', 0),
        ('payYuanbao', 0),
        ('yuanbao', 0),
        ('currencyList', []),
        ('freezedCurrencyIDs', []),
        ('isFreezeYuanbao', False),
        ('everyDayShare', 0),
        ('creditScore', 0),
        ('isInFormedTeam', _RosCallableBool(False)),
        ('hallTeamData', {}),
        ('hallTeamLeaderGID', 0),
        ('hallTeamMemberPosition', {}),
        ('hallTeamInvitation', {}),
        ('hallTeamType', team_type),
        ('hallTeamSize', 1),
        ('hallTeamMapGroup', map_group),
        ('hallTeamReady', False),
        ('isEnteringHallTeam', False),
        ('occupation', 0),
        ('selectedHero', 0),
        ('candidateHeros', []),
        ('canMatchHuoCheZhan', False),
        ('canMatchBigMap', False),
        ('canMatchFPSMode', False),
        ('canMatchNextGen', False),
        ('canMatchOccupation', False),
        ('guideModePanelVisible', False),
        ('matchingState', match_none),
        ('matchingStartTime', 0),
        ('matchingAuto', True),
        ('matchingRandom', False),
        ('matchingRandomSize', 0),
        ('matchingSubMode', None),
        ('matchTargetTime', 0),
        ('matchingCommander', False),
        ('matchingMapID', map_id),
        ('openRankedGame', True),
        ('canMatchLimitGameTypes', set()),
        ('gameTypeGoingToStart', 0),
        ('timeStampGameTypeStart', 0),
        ('airWarOpen', False),
        ('timerRefreshMSToken', 0),
        ('rankRecord', {}),
        ('score', 0),
        ('maxScore', 0),
        ('historyPayedYuanbao', 0),
        ('historyPayGoodsIDs', []),
        ('instantExchangedCurrency', {}),
        ('dtsAppearancePackage', _RosPackage()),
        ('dtsWearableAppearanceList', []),
        ('dtsBodyAppearanceList', []),
        ('dtsAppearanceGender', 1),
        ('dtsAppearanceEthnicity', 0),
        ('dtsDyeingAppearanceList', []),
        ('dtsWeaponAppearanceList', []),
        ('dtsBattlegroundPropAppearanceList', []),
        ('dtsVehicleAppearanceList', []),
        ('dtsShowWearableAppearanceList', []),
        ('dtsShowBodyAppearanceList', []),
        ('dtsShowDyeingAppearanceList', []),
        ('dtsShowWeaponAppearanceList', []),
        ('dtsShowBattlegroundPropAppearanceList', []),
        ('dtsShowVehicleAppearanceList', []),
        ('dtsTagAppearanceList', []),
        ('dtsShowTagAppearanceList', []),
        ('newActivityRedPointInfo', {}),
        ('dailyActivity', 0),
        ('dailyActivityRewardState', []),
        ('weeklyActivity', 0),
        ('weeklyActivityRewardState', []),
        ('activityProgress', []),
        ('activityState', []),
        ('customControlSchemeDicts', {}),
        ('shareMallGoodCntDictDay', {}),
        ('shareMallGoodCntDictWeek', {}),
        ('shareMallGoodCntDictForEver', {}),
        ('purchasedWelfare', []),
        ('nationalityInfo', []),
        ('courseFavoriteList', []),
        ('limitPackageBuyTimes', {}),
        ('halfMonthPackageBuyTimes', {}),
        ('videoAdvertisementInfo', []),
        ('springGameInviteAwardList', []),
        ('childBaseClientPropertyList', [_child_base_client_property()]),
        ('equipmentCultivateState', False),
        ('chatBubbleTag', 0),
        ('enableCommanderMode', False),
        ('availableMallGoodsDict', {}),
        ('recordMallGoods', {}),
        ('clothMallSortInfo', {}),
        ('giftMallSortInfo', {}),
        ('clientBuyTimes', {}),
        ('weaponAppearanceSortInfo', {}),
        ('treasureMallOpenState', 0),
        ('availSupplementDict', {}),
        ('weekendAwardReceivedRecord', {}),
        ('weekendBuySupplementCntDict', {}),
        ('supplementWatchAdData', {}),
        ('lastPayCurrencyID', 0),
        ('dtsStarDiamondCanUseHalfYuanbao', False),
        ('redBadgeInfo', {}),
        ('processedRedPoints', []),
        ('newFunctionGuideRecord', {}),
        ('giftCount', 0),
        ('timerUsePropGottenDict', {}),
        ('mallDefaultUIContent', ''),
        ('readGMRedhintMsg', 1),
        ('filePickerToken', ''),
        ('tantanSex', 0),
        ('tantanPicCount', 0),
        ('friendNum', 0),
        ('onLineFriend', {}),
        ('payedPartnerInviters', []),
        ('payedPartnerInvitees', []),
        ('dtsNameplateAppearance', ''),
        ('dts_show_model_path', dts_show_model_path),
        ('dtsShowDressInfo', dts_show_dress_info),
    )

    replace_if_blank = set(('hostID', 'gid', 'playerName', 'baseNickname'))
    replace_always = set(('rankRecord', 'score', 'maxScore', 'payYuanbao',
                          'historyPayedYuanbao', 'historyPayGoodsIDs',
                          'instantExchangedCurrency'))
    changed = []
    for key, value in role:
        current = _missing_attr(player, key, missing)
        should_set = current is missing
        if _env_true('ROS_REPAIR_ATHLETE_VALUES') and key in replace_always:
            should_set = True
        if not should_set and key in replace_if_blank:
            try:
                should_set = current in (None, '', 0)
            except Exception:
                should_set = False
        if should_set:
            try:
                setattr(player, key, value)
                changed.append(key)
            except Exception as e:
                log('[athlete-seed set %s failed: %r]' % (key, e))
    try:
        player._ros_old_athlete_seeded = True
    except Exception:
        pass
    if changed or not getattr(sys, '_ros_old_athlete_seed_logged', False):
        sys._ros_old_athlete_seed_logged = True
        log('[athlete-seed %s] changed=%d keys=%r state=%s' % (
            reason, len(changed), changed[:24], player_state_line()))
    return True


def _env_true(name):
    return os.environ.get(name, '').lower() in ('1', 'true', 'yes', 'on')


def minimalize_old_uimain(reason='post-enterHall'):
    """Keep the old-client UIMain baseline clean without importing the ROS2-only helper stack."""
    try:
        import Globals, BigWorld
        ui = getattr(Globals, 'uiMgr', None)
        if ui is None:
            return False
        for nm in ('UISelectCharacter', 'UIChatMsgTemplates', 'UIVoiceTip', 'UIDtsChat',
                   'UIAnnounce', 'UIMainActionAndEmoji', 'UILoading', 'UILoadingPanel',
                   'UILoadingScene', 'UIBattleGroundsMatchTimer', 'UIBattleGroundsTeam'):
            for meth in ('leave_ui', 'destroy_ui'):
                try: getattr(ui, meth)(nm)
                except Exception: pass
        try:
            p = BigWorld.player()
            if p is not None:
                # Explicit solo contract for the old client's native UIMain gates.
                for key, value in (('isInFormedTeam', False), ('hallTeamData', {}),
                                   ('hallTeamLeaderGID', 0), ('matchingState', 0)):
                    try:
                        if not hasattr(p, key): setattr(p, key, value)
                    except Exception: pass
        except Exception: pass
        log('[old-uimain minimalized %s] active=%r' % (reason, active_ui_names()))
        return True
    except Exception:
        log('[old-uimain minimalize ERR %s]\n%s' % (reason, traceback.format_exc()))
        return False



def drive_athlete_enter_hall(reason='athlete'):
    if _env_true('ROS_NO_DRIVE_ENTERHALL'):
        log('[athlete-enterHall skipped by ROS_NO_DRIVE_ENTERHALL] %s' % reason)
        return False
    if getattr(sys, '_ros_old_enterhall_called', False):
        return False
    try:
        if 'UIMain' in active_ui_names() or 'UIR2Main' in active_ui_names():
            log('[athlete-enterHall skipped: hall UI already active] %s' % player_state_line())
            return True
    except Exception:
        pass
    try:
        import BigWorld
        player = BigWorld.player()
    except Exception:
        log('[athlete-enterHall no BigWorld player]\n' + traceback.format_exc())
        return False
    if player is None or type(player).__name__ != 'PlayerAthlete':
        log('[athlete-enterHall skipped: player=%r reason=%s]' % (
            type(player).__name__ if player is not None else None, reason))
        return False
    seed_athlete_role_defaults(player, 'before-enterHall/%s' % reason)
    enter_hall = getattr(player, 'enterHall', None)
    if not callable(enter_hall):
        log('[athlete-enterHall skipped: enterHall missing] %s' % player_state_line())
        return False
    try:
        host_id = int(getattr(player, 'hostID', 0) or 0)
    except Exception:
        host_id = 0
    try:
        sys._ros_old_enterhall_called = True
        log('[athlete-enterHall CALL] enterHall(%r, False) reason=%s state=%s' % (
            host_id, reason, player_state_line()))
        enter_hall(host_id, False)
        log('[athlete-enterHall OK] %s' % player_state_line())
        try:
            import BigWorld
            for delay in (0.5, 1.5, 3.0):
                BigWorld.callback(delay, lambda d=delay: minimalize_old_uimain('after-enterHall-%.1f' % d))
        except Exception:
            minimalize_old_uimain('after-enterHall-immediate')
        return True
    except Exception:
        log('[athlete-enterHall RAISE]\n' + traceback.format_exc())
        return False


def install_entity_lifecycle_probe():
    if getattr(sys, '_ros_old_entity_probe_installed', False):
        return
    sys._ros_old_entity_probe_installed = True
    log('installing entity lifecycle probe')
    try:
        old_hook = getattr(sys, 'excepthook', None)

        def probe_excepthook(et, ev, tb):
            try:
                log('[entity-probe EXCEPTHOOK] ' + ''.join(traceback.format_exception(et, ev, tb)))
            except Exception:
                pass
            if old_hook is not None:
                try:
                    return old_hook(et, ev, tb)
                except Exception:
                    pass

        sys.excepthook = probe_excepthook
    except Exception:
        log('entity-probe excepthook install failed:\n' + traceback.format_exc())

    def cur_player_name():
        try:
            import BigWorld
            p = BigWorld.player()
            return type(p).__name__ if p is not None else None
        except Exception:
            return '?'

    def wrap_method(cls, name, tag):
        try:
            orig = getattr(cls, name, None)
            if orig is None or getattr(orig, '_ros_old_entity_probe', False):
                return

            def attr_snapshot(obj, tag):
                if tag == 'Account':
                    keys = ('isMobileAccount', 'playerName', 'baseNickname', 'gid')
                elif tag == 'Athlete':
                    keys = ('hostID', 'msToken', 'msTicket', 'baseCharacterType',
                            'baseLevel', 'processedRedPoints', 'redBadgeInfo')
                else:
                    return ''
                try:
                    return ' attrs=%r' % dict((k, getattr(obj, k, '<missing>')) for k in keys)
                except Exception:
                    return ' attrs=<err>'

            def wrapped(self, *args, **kwargs):
                log('[entity-probe ENTER %s.%s] self=%r id=%r player=%r args=%r' % (
                    tag, name, self, getattr(self, 'id', getattr(self, 'entityID', '?')),
                    cur_player_name(), args))
                try:
                    if tag == 'Athlete' and name == 'onBecomePlayer':
                        seed_athlete_role_defaults(self, 'before-onBecomePlayer')
                    result = orig(self, *args, **kwargs)
                    log('[entity-probe OK %s.%s] player=%r%s' % (
                        tag, name, cur_player_name(), attr_snapshot(self, tag)))
                    if tag == 'Athlete' and name == 'onBecomePlayer':
                        try:
                            import BigWorld
                            BigWorld.callback(0.5, lambda: drive_athlete_enter_hall('after-onBecomePlayer'))
                        except Exception:
                            drive_athlete_enter_hall('after-onBecomePlayer')
                    return result
                except Exception as e:
                    log('[entity-probe RAISE %s.%s: %r]%s\n%s' % (
                        tag, name, e, attr_snapshot(self, tag), traceback.format_exc()))
                    raise

            wrapped._ros_old_entity_probe = True
            setattr(cls, name, wrapped)
            log('[entity-probe wrapped %s.%s]' % (tag, name))
        except Exception:
            log('[entity-probe wrap failed %s.%s]\n%s' % (tag, name, traceback.format_exc()))

    common_entity_methods = ('__init__', 'onBecomePlayer', 'onBecomeNonPlayer',
                             'onChannelLogin', 'onLogin', 'showSelectCharacter',
                             'enterHall', 'changeToLogin', 'onCreateCharacter')
    avatar_entity_methods = common_entity_methods + (
        'loadMap', 'enterWorld', 'onEnterWorld', 'onTransferSpace',
        'afterEnterSpace', 'beforeLoadMap', 'onKickOff')

    for mod_names, cls_name, tag, methods in (
            (('LoginProxy', 'entities.LoginProxy'), 'PlayerLoginProxy', 'LoginProxy',
             common_entity_methods),
            (('Account', 'entities.Account'), 'PlayerAccount', 'Account',
             common_entity_methods),
            (('Athlete', 'entities.Athlete'), 'PlayerAthlete', 'Athlete',
             common_entity_methods),
            (('Avatar', 'entities.Avatar'), 'PlayerAvatar', 'Avatar',
             avatar_entity_methods)):
        mod = None
        for mod_name in mod_names:
            try:
                mod = __import__(mod_name, fromlist=[cls_name])
                break
            except Exception as e:
                log('[entity-probe import %s failed: %r]' % (mod_name, e))
        if mod is None:
            continue
        cls = getattr(mod, cls_name, None)
        log('[entity-probe module %r cls %s=%r]' % (getattr(mod, '__name__', mod), cls_name, cls))
        if cls is None:
            continue
        for meth in methods:
            wrap_method(cls, meth, tag)

    try:
        import helpers.ConnectMonitor as CM
        cls = getattr(CM, 'ConnectMonitor', None)
        if cls is not None:
            for meth in ('connectLoginHostCallback', 'on_connected', 'on_disconnected',
                         'backToLogin', 'showLogOffUI', 'tryReconnect', 'reconnect',
                         'reset'):
                wrap_method(cls, meth, 'ConnectMonitor')
    except Exception:
        log('[entity-probe ConnectMonitor wrap failed]\n' + traceback.format_exc())

    try:
        import BigWorld

        def sample(n=0):
            try:
                line = player_state_line()
                log('[entity-probe sample #%02d] %s' % (n, line))
            except Exception:
                log('[entity-probe sample failed]\n' + traceback.format_exc())
            if n < 60:
                try:
                    BigWorld.callback(0.5, lambda: sample(n + 1))
                except Exception:
                    pass

        BigWorld.callback(0.2, sample)
        log('[entity-probe sampler scheduled]')
    except Exception:
        log('[entity-probe sampler install failed]\n' + traceback.format_exc())


def state():
    st = getattr(sys, '_ros_old_loginfix_state', None)
    if st is None:
        st = {
            'raw_startLogin': None,
            'raw_doLoginGame': None,
            'raw_onLoginBtnTouch': None,
            'orig_login_callback': None,
            'last_play': 0.0,
            'last_ui_feedback': 0.0,
            'connect_count': 0,
            'bound_instances': {},
            'version': PLAY_PATCH_VERSION,
        }
        sys._ros_old_loginfix_state = st
    if st.get('version') != PLAY_PATCH_VERSION:
        st['bound_instances'] = {}
        st['version'] = PLAY_PATCH_VERSION
    return st


def make_bound(func, inst, cls):
    try:
        return types.MethodType(func, inst, cls)
    except TypeError:
        return types.MethodType(func, inst)


def enable_quick_login_gate():
    try:
        import Globals
        old = getattr(Globals, 'useQuickLogin', None)
        if old is not True:
            Globals.useQuickLogin = True
            log('set Globals.useQuickLogin=True (old=%r) so cached old Play handler reaches startLogin' % old)
        return True
    except Exception:
        log('enable_quick_login_gate error:\n' + traceback.format_exc())
        return False


def _force_fast_server_quality(inst):
    """Replace the observed server-row quality label without changing server identity."""
    if inst is None:
        return 0
    changed = [0]
    seen = set()

    def visit(obj, path, depth):
        if obj is None or depth > 5 or id(obj) in seen:
            return
        seen.add(id(obj))
        try:
            if hasattr(obj, 'setString'):
                current = None
                if hasattr(obj, 'getString'):
                    current = obj.getString()
                elif hasattr(obj, 'string'):
                    current = obj.string
                if current in ('Quite Good', 'Quite\\nGood', u'Quite Good', u'Quite\\nGood'):
                    obj.setString('Fast')
                    changed[0] += 1
                    log('[server-quality] %s: %r -> Fast' % (path, current))
                    return
        except Exception:
            pass
        try:
            attrs = getattr(obj, '__dict__', {})
            for name, value in attrs.items():
                visit(value, '%s.%s' % (path, name), depth + 1)
        except Exception:
            pass
        try:
            if isinstance(obj, (list, tuple)):
                for n, value in enumerate(obj):
                    visit(value, '%s[%d]' % (path, n), depth + 1)
            elif isinstance(obj, dict):
                for name, value in obj.items():
                    visit(value, '%s[%r]' % (path, name), depth + 1)
        except Exception:
            pass

    visit(inst, repr(inst), 0)
    return changed[0]


def _force_fast_server_quality_all():
    """Apply the compatibility text fix to all loaded login/server-list UI instances."""
    total = 0
    targets = []
    for module_name, class_name in (
            ('ui.UILogin', 'UILogin'),
            ('ui.UIServerList', 'UIServerList')):
        mod = sys.modules.get(module_name)
        cls = getattr(mod, class_name, None) if mod is not None else None
        if cls is not None:
            targets.append((module_name, cls))
    try:
        for module_name, mod in list(sys.modules.items()):
            if module_name.endswith(('UILogin', 'UIServerList')):
                cls = getattr(mod, module_name.rsplit('.', 1)[-1], None)
                if cls is not None and all(cls is not old for _, old in targets):
                    targets.append((module_name, cls))
    except Exception:
        pass
    for module_name, cls in targets:
        try:
            for obj in gc.get_objects():
                try:
                    if isinstance(obj, cls):
                        total += _force_fast_server_quality(obj)
                except Exception:
                    pass
        except Exception:
            pass
    return total


def force_local_defaults(inst):
    if inst is None:
        return
    # PROBLEM-001: server-quality label/color is drawn by setServerStateSpotAndText(numberSt).
    # The exact int for "Fast"+green lives in encrypted script.npk (BLK-001), so it is found by
    # experiment: set ROS_QUALITY_STATE to 0/1/3/... and see which renders "Fast"+green vs. the
    # original. 2 was the old hardcoded value and renders "Quite Good" (not green). Default 0.
    try:
        _quality_st = int(os.environ.get('ROS_QUALITY_STATE', '0'))
    except Exception:
        _quality_st = 0
    for name, value in (
            ('defaultServerName', SERVER_NAME),
            ('defaultServerIP', LOGIN_IP),
            ('defaultServerPort', LOGIN_PORT),
            ('defaultGroupId', GROUP_ID),
            ('defaultNumberSt', _quality_st),
            ('defaultZoneName', SERVER_NAME)):
        try:
            setattr(inst, name, value)
        except Exception:
            pass
    try:
        txt = getattr(inst, 'server_name_txt', None)
        if txt is not None and hasattr(txt, 'setString'):
            txt.setString(SERVER_NAME)
    except Exception:
        pass
    try:
        set_state = getattr(inst, 'setServerStateSpotAndText', None)
        if callable(set_state):
            set_state(_quality_st)
    except Exception:
        pass
    _force_fast_server_quality(inst)


def force_login_ui_feedback(reason, inst=None):
    st = state()
    now = time.time()
    if now - st.get('last_ui_feedback', 0.0) < 1.0:
        return
    st['last_ui_feedback'] = now
    try:
        if inst is None:
            mod = find_uilogin_module()
            if mod is not None:
                inst = find_uilogin_instance(mod.UILogin)
        force_local_defaults(inst)
        if st.get('play_clicked', False):
            try:
                import Globals
                mgr = getattr(Globals, 'uiMgr', None)
                if mgr is not None and hasattr(mgr, 'enter_ui'):
                    mgr.enter_ui('UILoginLoop')
                    log('entered UILoginLoop for UI feedback (%s)' % reason)
            except Exception:
                log('UILoginLoop feedback failed (%s):\n%s' % (reason, traceback.format_exc()))
    except Exception:
        log('force_login_ui_feedback error:\n' + traceback.format_exc())


def active_ui_names():
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is None:
            return []
        for nm in ('____all_ui__', '_UIMgr__all_ui', 'all_ui'):
            v = getattr(mgr, nm, None)
            if v is not None:
                try:
                    return list(v)
                except Exception:
                    try:
                        return list(v.keys())
                    except Exception:
                        return []
    except Exception:
        pass
    return []


def real_player_present():
    try:
        import BigWorld
        p = BigWorld.player()
        pname = type(p).__name__ if p is not None else None
        # PlayerAccount/PlayerLoginProxy are login-stage entities, not a world avatar.
        # They must not suppress the diagnostic UI route while no PlayerAvatar exists.
        if pname in ('PlayerAccount', 'PlayerLoginProxy'):
            return False
        if p is None or getattr(p, '_cc_stub', False):
            return False
        if (pname == 'PlayerAvatar' and
                not bool(getattr(p, 'inWorld', False)) and
                getattr(p, 'spaceID', 0) in (None, 0)):
            # A valid base-only Avatar is the compatibility spatial owner, but
            # it has not entered a world and must not suppress the offline
            # client-selection UI.
            return False
        return True
    except Exception:
        return False


def client_fallback_disabled():
    return os.environ.get('ROS_NO_CLIENT_FALLBACK', '').lower() in ('1', 'true', 'yes', 'on')


def dismiss_all_login_uis():
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is not None:
            login_uis = (
                'UILogin', 'UILoginLoop', 'UIServerList',
                'UIFollowonFacebook', 'UILanguageBtn', 'UIFxOpenGeneralTypeTwo',
                'UILoading', 'UILoadingPanel'
            )
            for nm in login_uis:
                try:
                    if hasattr(mgr, 'leave_ui'):
                        mgr.leave_ui(nm)
                except Exception:
                    pass
                try:
                    if hasattr(mgr, 'destroy_ui'):
                        mgr.destroy_ui(nm)
                except Exception:
                    pass
    except Exception:
        pass
    try:
        mod = find_uilogin_module()
        if mod is not None:
            for inst in iter_uilogin_instances(mod.UILogin):
                try:
                    if hasattr(inst, 'close') and callable(inst.close):
                        inst.close()
                except Exception:
                    pass
                try:
                    if hasattr(inst, 'setVisible') and callable(inst.setVisible):
                        inst.setVisible(False)
                except Exception:
                    pass
                try:
                    p = getattr(inst, 'panel', None)
                    if p is not None and hasattr(p, 'setVisible'):
                        p.setVisible(False)
                except Exception:
                    pass
    except Exception:
        pass


def run_client_fallback(reason):
    if client_fallback_disabled():
        log('[client-fallback skipped: disabled] reason=%s' % reason)
        return False
    if getattr(sys, '_ros_old_client_fallback_running', False):
        log('[client-fallback skipped: already running] reason=%s' % reason)
        return False
    if real_player_present():
        log('[client-fallback skipped: real player present] %s' % player_state_line())
        return False
    active = active_ui_names()
    if 'UISelectCharacter' in active or 'UIMain' in active:
        log('[client-fallback skipped: target UI already active] active=%r' % active)
        return False
    sys._ros_old_client_fallback_running = True
    sys._ros_old_client_fallback = True
    dismiss_all_login_uis()
    target_mode = CLIENT_FALLBACK_MODE
    if not target_mode:
        try:
            import json
            sess_path = r"D:\Server\ROS\data\current_session.json"
            if os.path.exists(sess_path):
                with open(sess_path, 'r') as _sf:
                    _sdata = json.loads(_sf.read().strip() or '{}')
                target_mode = _sdata.get('fallback_mode', '').strip().lower()
        except Exception:
            pass
    if not target_mode:
        try:
            import json
            for _p in (r"D:\Game\RosOfflineReborn\Documents\user_info.txt",
                      r"D:\Game\RosOfflineReborn\ros\Documents\user_info.txt"):
                if os.path.exists(_p):
                    with open(_p, 'r') as _uf:
                        _udata = json.loads(_uf.read().strip() or '{}')
                    if _udata.get('playerNickname', '').strip():
                        target_mode = 'uimain'
                        break
        except Exception:
            pass
    if not target_mode:
        target_mode = 'select'

    path = CLIENT_FALLBACK_UIMAIN if target_mode == 'uimain' else CLIENT_FALLBACK_SELECT
    log('[client-fallback start] reason=%s mode=%s path=%s state=%s' % (
        reason, target_mode, path, player_state_line()))
    try:
        execfile(path, {})
        log('[client-fallback dispatched] active=%r' % active_ui_names())
        return True
    except Exception:
        log('[client-fallback ERROR]\n' + traceback.format_exc())
        sys._ros_old_client_fallback_running = False
        return False


def install_client_fallback_hooks():
    if getattr(sys, '_ros_old_client_fallback_hooks', False):
        return
    sys._ros_old_client_fallback_hooks = True

    def wrap(cls, name):
        orig = getattr(cls, name, None)
        if orig is None or getattr(orig, '_ros_old_fallback_hook', False):
            return

        def wrapped(self, *args, **kwargs):
            st = state()
            if st.get('play_clicked', False):
                if getattr(sys, '_ros_old_client_fallback', False) or name in ('on_disconnected', 'backToLogin', 'tryReconnect', 'reconnect'):
                    if not real_player_present():
                        run_client_fallback('ConnectMonitor.%s args=%r' % (name, args))
                        log('[client-fallback suppress ConnectMonitor.%s]' % name)
                        return None
            return orig(self, *args, **kwargs)

        wrapped._ros_old_fallback_hook = True
        setattr(cls, name, wrapped)
        log('[client-fallback wrapped ConnectMonitor.%s]' % name)

    try:
        import helpers.ConnectMonitor as CM
        cls = getattr(CM, 'ConnectMonitor', None)
        if cls is not None:
            for name in ('on_disconnected', 'backToLogin', 'showLogOffUI', 'tryReconnect',
                         'reconnect'):
                wrap(cls, name)
    except Exception:
        log('[client-fallback hook install failed]\n' + traceback.format_exc())


def channel_login_module():
    for name in ('helpers.channel.channel_login', 'channel_login'):
        mod = sys.modules.get(name)
        if mod is None:
            try:
                mod = __import__(name, fromlist=['login_callback'])
            except Exception:
                mod = None
        if mod is not None and hasattr(mod, 'login_callback'):
            return mod
    return None


def ok_code(mod):
    enum = getattr(mod, 'ChannelLoginRetEnum', None)
    return getattr(enum, 'OK', 0) if enum is not None else 0


def drive_local_login(reason='manual'):
    st = state()
    st['connect_count'] = st.get('connect_count', 0) + 1
    force_login_ui_feedback(reason)
    try:
        import helpers.ConnectMonitor as CMmod
        cm = CMmod.ConnectMonitor.getInstance()
        log('PLAY/LOGIN drive #%d (%s): ConnectMonitor=%r' % (st['connect_count'], reason, cm))
        try:
            cm.setLoginHostInfo(USERNAME, '', SERVER_NAME, LOGIN_IP, LOGIN_PORT, GROUP_ID)
            log('setLoginHostInfo(6-arg) OK')
        except TypeError as e:
            log('6-arg failed (%s); using 5-arg' % e)
            cm.setLoginHostInfo(USERNAME, SERVER_NAME, LOGIN_IP, LOGIN_PORT, GROUP_ID)
            log('setLoginHostInfo(5-arg) OK')
        log('after set: ip=%r port=%r rec=%r' % (
            getattr(cm, 'ip', '?'), getattr(cm, 'port', '?'), getattr(cm, 'loginHostRecord', '?')))
        cm.connectLoginHost()
        log('connectLoginHost() CALLED from %s -> BigWorld.logOn should dial %s:%s' % (
            reason, LOGIN_IP, LOGIN_PORT))
    except Exception:
        log('drive_local_login error:\n' + traceback.format_exc())


def poll_server_quality(tick=0):
    try:
        changed = _force_fast_server_quality_all()
        if changed:
            log('[server-quality] updated=%d' % changed)
    except Exception:
        log('[server-quality] poll error:\n' + traceback.format_exc())
    if tick < 30:
        try:
            BigWorld.callback(1.0, lambda: poll_server_quality(tick + 1))
        except Exception:
            pass


def start_server_quality_poll():
    if getattr(sys, '_ros_old_server_quality_poll_started', False):
        return
    sys._ros_old_server_quality_poll_started = True
    poll_server_quality(0)


def schedule_drive(reason, delay=0.2):
    try:
        import BigWorld
        BigWorld.callback(delay, lambda: drive_local_login(reason))
    except Exception:
        drive_local_login(reason)


def find_uilogin_module():
    mod = sys.modules.get('ui.UILogin')
    if mod is None:
        try:
            mod = __import__('ui.UILogin', fromlist=['UILogin'])
        except Exception:
            mod = None
    if mod is not None and hasattr(mod, 'UILogin'):
        return mod
    return None


def find_uilogin_instance(UIL):
    for obj in gc.get_objects():
        try:
            if isinstance(obj, UIL):
                return obj
        except Exception:
            pass
    return None


def iter_uilogin_instances(UIL):
    seen = {}
    for obj in gc.get_objects():
        try:
            if isinstance(obj, UIL) and id(obj) not in seen:
                seen[id(obj)] = obj
                yield obj
        except Exception:
            pass


def patched_startLogin(self, *args, **kwargs):
    return play_initiate(self, 'startLogin')


def patched_doLoginGame(self, *args, **kwargs):
    return play_initiate(self, 'doLoginGame')


def patched_onLoginBtnTouch(self, *args, **kwargs):
    return play_initiate(self, 'onLoginBtnTouch')


patched_startLogin._ros_old_play_fix = True
patched_doLoginGame._ros_old_play_fix = True
patched_onLoginBtnTouch._ros_old_play_fix = True


def prepare_uilogin_instance(inst, UIL, reason='install'):
    if inst is None:
        return False
    st = state()
    force_local_defaults(inst)
    key = id(inst)
    already = st.get('bound_instances', {}).get(key)
    if already == PLAY_PATCH_VERSION:
        return True
    try:
        if st.get('raw_startLogin') is not None:
            inst.startLogin = make_bound(patched_startLogin, inst, UIL)
        if st.get('raw_doLoginGame') is not None:
            inst.doLoginGame = make_bound(patched_doLoginGame, inst, UIL)
        if st.get('raw_onLoginBtnTouch') is not None:
            inst.onLoginBtnTouch = make_bound(patched_onLoginBtnTouch, inst, UIL)
        log('bound patched Play methods onto UILogin instance %r (%s)' % (inst, reason))
    except Exception:
        log('instance method bind failed (%s):\n%s' % (reason, traceback.format_exc()))
    try:
        add = getattr(inst, '_add_btn_binder', None)
        if callable(add):
            add()
            log('rebuilt live UILogin WidgetTouchBinding via _add_btn_binder (%s)' % reason)
    except Exception:
        log('UILogin _add_btn_binder rebind failed (%s):\n%s' % (reason, traceback.format_exc()))
    try:
        st.setdefault('bound_instances', {})[key] = PLAY_PATCH_VERSION
    except Exception:
        pass
    return True


def play_initiate(self, reason):
    st = state()
    now = time.time()
    if now - st.get('last_play', 0.0) < PLAY_THROTTLE:
        log('PLAY click ignored (%s): throttled' % reason)
        return
    st['last_play'] = now
    st['play_clicked'] = True
    log('PLAY click captured via %s -> forcing local login' % reason)
    enable_quick_login_gate()
    force_login_ui_feedback('PLAY/%s' % reason, self)
    force_local_defaults(self)

    raw = st.get('raw_startLogin')
    if raw is not None:
        try:
            raw(self)
            log('raw UILogin.startLogin ran for side effects')
        except Exception:
            log('raw UILogin.startLogin error ignored:\n' + traceback.format_exc())

    schedule_drive('PLAY/%s' % reason, 0.2)
    try:
        import BigWorld
        BigWorld.callback(1.0, lambda: run_client_fallback('PLAY-fast-advance'))
    except Exception:
        pass


def install_play_patch():
    mod = find_uilogin_module()
    if mod is None:
        return False
    UIL = mod.UILogin
    st = state()
    enable_quick_login_gate()

    for name, key in (
            ('startLogin', 'raw_startLogin'),
            ('doLoginGame', 'raw_doLoginGame'),
            ('onLoginBtnTouch', 'raw_onLoginBtnTouch')):
        cur = getattr(UIL, name, None)
        if st.get(key) is None and cur is not None and not getattr(cur, '_ros_old_play_fix', False):
            st[key] = getattr(cur, 'im_func', cur)

    if st.get('raw_startLogin') is not None:
        UIL.startLogin = patched_startLogin
    if st.get('raw_doLoginGame') is not None:
        UIL.doLoginGame = patched_doLoginGame
    if st.get('raw_onLoginBtnTouch') is not None:
        UIL.onLoginBtnTouch = patched_onLoginBtnTouch

    old_ver = getattr(UIL, '_ros_old_play_patch_version', None)
    UIL._ros_old_play_patched = True
    UIL._ros_old_play_patch_version = PLAY_PATCH_VERSION
    if old_ver != PLAY_PATCH_VERSION:
        log('patched UILogin Play path v%d: class methods + quick-login gate + live rebind' % PLAY_PATCH_VERSION)
    else:
        log('UILogin Play path v%d already patched' % PLAY_PATCH_VERSION)

    count = 0
    for inst in iter_uilogin_instances(UIL):
        count += 1
        prepare_uilogin_instance(inst, UIL, 'install')
    log('UILogin instances rebound=%d' % count)
    return True


def install_channel_login_patch():
    mod = channel_login_module()
    if mod is None:
        return False
    st = state()
    if st.get('orig_login_callback') is None or getattr(mod.login_callback, '_ros_old_fix', False) is False:
        if getattr(mod.login_callback, '_ros_old_fix', False):
            return True
        st['orig_login_callback'] = mod.login_callback
        OK = ok_code(mod)

        def patched_login_callback(code, *args, **kwargs):
            try:
                if code == OK:
                    return st['orig_login_callback'](code, *args, **kwargs)
                log('channel_login.login_callback(%r) swallowed for offline' % (code,))
                if st.get('play_clicked', False):
                    try:
                        st['orig_login_callback'](OK)
                    except Exception:
                        log('orig login_callback(OK) failed; continuing to direct connect:\n' + traceback.format_exc())
                    schedule_drive('login_callback/%r' % (code,), 0.1)
                else:
                    log('login_callback(%r) swallowed; staying at login screen waiting for user click' % (code,))
                return
            except Exception:
                log('patched login_callback error:\n' + traceback.format_exc())

        patched_login_callback._ros_old_fix = True
        mod.login_callback = patched_login_callback
        try:
            import social
            social.get_channel().login_callback = patched_login_callback
        except Exception:
            pass
        log('patched channel_login.login_callback for offline CANCEL->local login')
    return True


def reassert_play_patch(tick=0):
    try:
        play_ok = install_play_patch()
        cb_ok = install_channel_login_patch()
        if tick in (0, 1, 3, 10, 30) or (play_ok and cb_ok and tick < 3):
            log('play patch reassert #%d: ui=%r channel=%r' % (tick, play_ok, cb_ok))
    except Exception:
        log('play patch reassert error:\n' + traceback.format_exc())
    if tick < 90:
        try:
            import BigWorld
            BigWorld.callback(1.0, lambda: reassert_play_patch(tick + 1))
        except Exception:
            pass


def neutralize_uid_watchdog():
    """Disable the offline ChannelHelper UID timer that can call player.changeToLogin()."""
    installed = False
    for name in ('helpers.channel.channel_helper', 'channel_helper'):
        mod = sys.modules.get(name)
        if mod is None:
            try:
                mod = __import__(name, fromlist=['ChannelHelper'])
            except Exception:
                mod = None
        if mod is None or not hasattr(mod, 'ChannelHelper'):
            continue
        CH = mod.ChannelHelper

        def kill_uidtimer():
            try:
                import Globals
                t = getattr(Globals, 'playerUIDCheckTimer', None)
                if t is not None:
                    try:
                        mod.Timer.delTimer(t)
                    except Exception:
                        try:
                            import BigWorld
                            BigWorld.delTimer(t)
                        except Exception:
                            pass
                    Globals.playerUIDCheckTimer = None
            except Exception:
                pass

        if not getattr(CH, '_ros_old_uidcheck_neutralized', False):
            def noop_uidcheck(cls):
                kill_uidtimer()

            CH.onCheckPlayerUID = classmethod(noop_uidcheck)

            old_ols = getattr(CH, 'onLoginSucceed', None)
            if old_ols is not None and not getattr(CH, '_ros_old_ols_wrapped', False):
                old_ols_func = getattr(old_ols, 'im_func', getattr(old_ols, '__func__', old_ols))

                def wrapped_ols(cls, *args, **kwargs):
                    try:
                        result = old_ols_func(cls, *args, **kwargs)
                    finally:
                        try:
                            import BigWorld
                            BigWorld.callback(0.0, kill_uidtimer)
                        except Exception:
                            kill_uidtimer()
                    return result

                CH.onLoginSucceed = classmethod(wrapped_ols)
                CH._ros_old_ols_wrapped = True

            CH._ros_old_uidcheck_neutralized = True
            log('NEUTRALIZED ChannelHelper.onCheckPlayerUID + wrapped onLoginSucceed')
        kill_uidtimer()
        installed = True
    return installed


def reassert_uid_watchdog_patch(tick=0):
    try:
        neutralize_uid_watchdog()
    except Exception:
        log('uid watchdog neutralize error:\n' + traceback.format_exc())
    if tick < 30:
        try:
            import BigWorld
            BigWorld.callback(1.0, lambda: reassert_uid_watchdog_patch(tick + 1))
        except Exception:
            pass


def player_state_line():
    try:
        import BigWorld
        try:
            import Globals
        except Exception:
            Globals = None
        p = BigWorld.player()
        if p is None:
            pname = 'None'
            pid = '?'
            puid = '?'
        else:
            pname = getattr(getattr(p, '__class__', None), '__name__', type(p).__name__)
            pid = getattr(p, 'id', getattr(p, 'entityID', '?'))
            puid = getattr(p, 'playerUID', getattr(p, 'uid', '?'))
        athlete_props = ''
        if pname == 'PlayerAthlete' and p is not None:
            try:
                athlete_props = ' athleteProps=%r' % {
                    'hostID': getattr(p, 'hostID', '<missing>'),
                    'baseCharacterType': getattr(p, 'baseCharacterType', '<missing>'),
                    'baseLevel': getattr(p, 'baseLevel', '<missing>'),
                    'redBadgeInfo': getattr(p, 'redBadgeInfo', '<missing>'),
                    'processedRedPoints': getattr(p, 'processedRedPoints', '<missing>'),
                }
            except Exception:
                athlete_props = ' athleteProps=<err>'
        ents = getattr(BigWorld, 'entities', None)
        try:
            ent_count = len(ents)
        except Exception:
            ent_count = '?'
        is_hall = getattr(Globals, 'isInHall', '?') if Globals is not None else '?'
        uid_timer = getattr(Globals, 'playerUIDCheckTimer', '?') if Globals is not None else '?'
        gc_counts = {}
        try:
            for obj in gc.get_objects():
                cn = getattr(getattr(obj, '__class__', None), '__name__', '')
                if cn in ('PlayerLoginProxy', 'LoginProxy', 'PlayerAccount', 'Account',
                          'PlayerAthlete', 'Athlete', 'PlayerAvatar', 'Avatar'):
                    gc_counts[cn] = gc_counts.get(cn, 0) + 1
        except Exception:
            gc_counts = {'err': 1}
        active_ui = '?'
        if Globals is not None:
            try:
                mgr = getattr(Globals, 'uiMgr', None)
                if mgr is not None:
                    for nm in ('____all_ui__', '_UIMgr__all_ui', 'all_ui'):
                        v = getattr(mgr, nm, None)
                        if v is not None:
                            try:
                                active_ui = list(v)
                            except Exception:
                                active_ui = repr(v)[:160]
                            break
            except Exception:
                active_ui = '<ui-err>'
        return 'player=%s id=%r playerUID=%r%s entities=%r isInHall=%r uidTimer=%r gc=%r ui=%r' % (
            pname, pid, puid, athlete_props, ent_count, is_hall, uid_timer, gc_counts, active_ui)
    except Exception as e:
        return 'player poll error: %s' % e


def poll_player_state(tick=0):
    try:
        line = player_state_line()
        present = real_player_present()
        st = state()
        play_clicked = bool(st.get('play_clicked', False))
        log('[stage04-player-decision #%02d] play=%r threshold=%r present=%r type=%s' % (
            tick, play_clicked, tick >= CLIENT_FALLBACK_DELAY, present,
            line.split(' ', 1)[0] if line else '?'))
        last = getattr(sys, '_ros_old_player_poll_last', None)
        if line != last or tick in (0, 5, 10, 12, 13, 20, 30, 45):
            log('[stage04-player #%02d] %s' % (tick, line))
            sys._ros_old_player_poll_last = line
        if play_clicked and tick >= CLIENT_FALLBACK_DELAY and not present:
            run_client_fallback(
                'stage04 player has no world at tick %s' % tick)
    except Exception:
        log('player poll exception:\n' + traceback.format_exc())
    if tick < 45:
        try:
            import BigWorld
            BigWorld.callback(1.0, lambda: poll_player_state(tick + 1))
        except Exception:
            pass


def start_player_poll():
    if getattr(sys, '_ros_old_player_poll_started', False):
        return
    sys._ros_old_player_poll_started = True
    poll_player_state(0)


def install_map_data_fix(tick=0):
    # PROBLEM-004 / G4: offline, the client's data_map table has no entry for map 20, so
    # shared.legacyProperties.getMapData(20) returns None and Avatar.loadMap crashes at
    # maps_utils.getScenePath(None).RESOURCE_PATH. Patch the accessor to return the HallMap
    # for id 20. Field values quoted from the decompiled scene table (tools/re/063db1b3.py data[20]).
    try:
        from shared import legacyProperties as LP
    except Exception:
        LP = None
    if LP is not None:
        try:
            cur = getattr(LP, 'getMapData', None)
            if cur is not None and not getattr(cur, '_ros_old_mapdata_fix', False):
                _orig = cur

                class _HallMapData(object):
                    RESOURCE_PATH = 'scene/hall'
                    LEVEL_PATH = 'data_level_20.py'
                    NAME = u'大厅场景'
                    DETOUR_RANGE = 0
                    SHARE_INFO = {}
                    BGM_PATH = []
                    AUDIO_EVENT_PATH = ''
                    PRE_LOAD_ASSET = []

                    def get(self, k, d=None):
                        return getattr(self, k, d)

                    def __getitem__(self, k):
                        return getattr(self, k)

                _hall = _HallMapData()

                def getMapData(mapID, *a, **k):
                    try:
                        md = _orig(mapID, *a, **k)
                    except Exception:
                        md = None
                    try:
                        is20 = (int(mapID) == 20)
                    except Exception:
                        is20 = False
                    if md is None and is20:
                        return _hall
                    return md
                getMapData._ros_old_mapdata_fix = True
                LP.getMapData = getMapData
                log('[map-data-fix] BUILD-STAMP patched shared.legacyProperties.getMapData -> HallMap(20)=scene/hall')
        except Exception:
            log('[map-data-fix] error:\n' + traceback.format_exc())
    if tick < 20:
        try:
            import BigWorld
            BigWorld.callback(1.0, lambda: install_map_data_fix(tick + 1))
        except Exception:
            pass


# PROBLEM-004 strip-and-rebuild: top-level UIMain 2D anchor groups (hidden by hideAll, re-shown
# one at a time via ROS_UIMAIN_SHOW). Source-verified from ui/UIMain.py (_show_all anchors).
_UIMAIN_ANCHORS = {
    'left':        'middle_left',      # store / looks / rank / friends / free box / daily / commander
    'upperright':  'upper_right',      # welfare / events / share / invite / leave-team / settings / assistant
    'upperleft':   'upper_left',       # profile / quest
    'middleright': 'middle_right',
    'chat':        'bottom_left',      # chat bar / mic
    'bottommid':   'bottom_middle',
    'goldbattle':  'bottom_right',
    'team':        'team',             # squad player cards
    'match':       'anchorAutoMatch',  # auto / random match toggles
}


def install_uimain_strip(tick=0):
    # Hide the whole UIMain 2D overlay (keep the 3D character), then re-show only the anchor
    # groups named in env ROS_UIMAIN_SHOW (comma list). Empty = character + scene only.
    # Tokens: left, upperright, upperleft, middleright, chat, bottommid, goldbattle, team, match,
    #         topbar, quiz. Uses the client's own hideAll (exclude_main_model=True).
    try:
        import os
        import Globals
        try:
            ui = Globals.uiMgr.get_ui_by_name('UIMain')
        except Exception:
            ui = None
        if ui is not None:
            try:
                ui.hideAll(False)  # hide 2D overlay AND the 3D character model (exclude_main_model=False)
            except Exception:
                log('[uimain-strip] hideAll error:\n' + traceback.format_exc())
            try:
                _mgr = Globals.uiMgr
                _cont = None
                for _cn in ('____all_ui__', '_UIMgr__all_ui', 'all_ui'):
                    _cont = getattr(_mgr, _cn, None)
                    if _cont is not None:
                        break
                if isinstance(_cont, dict):
                    _vals = list(_cont.values())
                elif isinstance(_cont, (list, tuple)):
                    _vals = list(_cont)
                else:
                    _vals = []
                _objs = []
                for _v in _vals:
                    if isinstance(_v, (list, tuple)):
                        _objs.extend(_v)
                    else:
                        _objs.append(_v)
                for _uobj in _objs:
                    try:
                        if _uobj is ui:
                            continue
                        _un = getattr(getattr(_uobj, '__class__', None), '__name__', '')
                        if _un in ('UIMain', 'UILoading'):
                            continue
                        if hasattr(_uobj, 'setVisible'):
                            _uobj.setVisible(False)
                    except Exception:
                        pass
            except Exception:
                log('[uimain-strip] hide-all-ui error:\n' + traceback.format_exc())
            try:
                import gc as _gc
                _found = []
                for _o in _gc.get_objects():
                    try:
                        _cn = getattr(getattr(_o, '__class__', None), '__name__', '')
                        if _cn.startswith('UI') and hasattr(_o, 'setVisible') and _o is not ui:
                            if _cn not in ('UIMain', 'UILoading'):
                                _o.setVisible(False)
                            if _cn not in _found:
                                _found.append(_cn)
                    except Exception:
                        pass
                if not getattr(ui, '_ros_uimain_diag', False):
                    ui._ros_uimain_diag = True
                    log('[uimain-strip] UI classes seen (hidden all but UIMain/UILoading): %r' % (sorted(_found),))
            except Exception:
                pass
            _show = [t.strip() for t in os.environ.get('ROS_UIMAIN_SHOW', '').split(',') if t.strip()]
            for _tok in _show:
                try:
                    if _tok == 'topbar':
                        _w = ui.get_widget_by_path('topbar-bg')
                    elif _tok == 'quiz':
                        _w = getattr(getattr(ui, 'g89na_main', None), 'widget', None)
                    else:
                        _attr = _UIMAIN_ANCHORS.get(_tok)
                        _w = getattr(ui, _attr, None) if _attr else None
                    if _w is not None:
                        _w.setVisible(True)
                except Exception:
                    pass
            if not getattr(ui, '_ros_uimain_stripped', False):
                ui._ros_uimain_stripped = True
                log('[uimain-strip] BUILD-STAMP stripped UIMain; showing=%r' % (_show,))
    except Exception:
        log('[uimain-strip] error:\n' + traceback.format_exc())
    if tick < 300:
        try:
            import BigWorld
            BigWorld.callback(1.0, lambda: install_uimain_strip(tick + 1))
        except Exception:
            pass


def install_channel_stub():
    # ROOT FIX: offline the native SDK object Globals.channel is None; channel_login's
    # onLoginByServerSauth (set_prop_str, channel_login.py:315) and onLoadCharacter
    # (set_user_info, :344) dereference it and abort login BEFORE enterHall. Install a no-op
    # stub so login completes -> Athlete -> enterHall -> UIMain. A stub is safe: everything
    # after those calls is pure SDK bookkeeping; the hall-entry code is in the callers after.
    try:
        import Globals
        ch = getattr(Globals, 'channel', None)
        if ch is not None and not getattr(ch, '_ros_offline_stub', False):
            return  # a real SDK object exists; do not overwrite

        class _OfflineChannelStub(object):
            _ros_offline_stub = True
            name = ''
            distribution_channel = ''
            sdk_version = ''

            def get_prop_str(self, *a, **k):
                return ''

            def get_prop_int(self, *a, **k):
                return 0

            def has_feature(self, *a, **k):
                return False

            def has_permission(self, *a, **k):
                return False

            def get_auth_type(self, *a, **k):
                return 0

            def set_prop_str(self, *a, **k):
                return None

            def set_prop_int(self, *a, **k):
                return None

            def set_user_info(self, *a, **k):
                return None

            def game_login_success(self, *a, **k):
                return None

            def __getattr__(self, k):
                return lambda *a, **k: ''

        Globals.channel = _OfflineChannelStub()
        log('[channel-stub] installed Globals.channel offline stub')
    except Exception:
        log('[channel-stub] error:\n' + traceback.format_exc())


try:
    import time as _t
    _stamp = _t.strftime('%H:%M:%S')
except Exception:
    _stamp = '?'
log('=== login_fix_OLD injected === BUILD-STAMP PROBLEM-005-DIAG-SELECT-20260718-A ===')
try:
    # ROOT FIX first: stub Globals.channel so channel_login completes (else login aborts before
    # enterHall). Then the clean hall path: Account -> giveClientTo(Athlete) -> onBecomePlayer hook
    # seeds role + schedules enterHall -> HallScene -> UIMain. Battle-path props removed; enterHall
    # enabled (ROS_NO_DRIVE_ENTERHALL=0); baseApp stage 3 (not 4=Avatar).
    install_channel_stub()
    seed_channel_info('inject-start')
    install_entity_lifecycle_probe()
    reassert_uid_watchdog_patch()
    reassert_play_patch()
    install_client_fallback_hooks()
    start_player_poll()
    log('[problem-005] login_fix_OLD ready; waiting for user to click PLAY (mode=%s)' % (
        CLIENT_FALLBACK_MODE,))
except Exception:
    log('ERROR:\n' + traceback.format_exc())
log('=== login_fix_OLD done ===')
