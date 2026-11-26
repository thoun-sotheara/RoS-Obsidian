# -*- coding: utf-8 -*-
import traceback

LOG = r'D:/Game/RosOfflineReborn/tools/servers/logs/ATHLETE_ATTR_PROBE.txt'


def log(s):
    try:
        f = open(LOG, 'a')
        f.write(str(s) + '\n')
        f.close()
    except Exception:
        pass


try:
    import BigWorld
    p = BigWorld.player()
    log('player=%r type=%r id=%r' % (p, type(p).__name__ if p is not None else None,
                                    getattr(p, 'id', getattr(p, 'entityID', None))))
    keys = (
        'playerUUID', 'playerName', 'baseNickname', 'gid',
        'lastBindMonth', 'canMatchBigMap', 'occupation', 'isMuzzled',
        'encBindedPhoneNumber', 'hasGetMonthlyAward', 'hasBindPhone',
        'firstTimeBind', 'mobileAccountLastAwardMonth', 'telNoInviteInfo',
        'canMatchFPSMode',
        'historyPayedYuanbao', 'rankRecord', 'score', 'maxScore',
        'currencyList', 'gp', 'sp', 'freeYuanbao', 'payYuanbao',
        'dtsAppearancePackage', 'dtsWearableAppearanceList', 'dtsAppearanceGender',
        'newActivityRedPointInfo', 'dailyActivity', 'customControlSchemeDicts',
        'shareMallGoodCntDictDay', 'purchasedWelfare', 'limitPackageBuyTimes',
        'springGameInviteAwardList', 'childBaseClientPropertyList',
        'equipmentCultivateState', 'headFrameTag', 'chatBubbleTag',
        'enableCommanderMode', 'msToken', 'msTicket', 'hostID', 'msHttpAP',
        'freshManState', 'finishedDtsTraining', 'baseCharacterType', 'baseLevel',
        'processedRedPoints', 'redBadgeInfo')
    for k in keys:
        try:
            v = getattr(p, k)
            log('%s=%r type=%s' % (k, v, type(v).__name__))
        except Exception as e:
            log('%s=<missing %r>' % (k, e))
except Exception:
    log('ERROR\n' + traceback.format_exc())
