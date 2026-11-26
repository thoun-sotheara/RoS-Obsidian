# -*- coding: utf-8 -*-
"""Invoke cc_mainlobby's already-installed OLD offline match driver once."""
import time
import traceback

import Globals


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_OFFLINE_BATTLE_DRIVER.log")


def write(message):
    try:
        stream = open(LOG, "a")
        stream.write("%.6f %s\n" % (time.time(), message))
        stream.close()
    except Exception:
        pass


try:
    drive = getattr(Globals, "_ros_drive_match", None)
    write("CALL driver=%r" % bool(callable(drive)))
    if not callable(drive):
        raise RuntimeError("Globals._ros_drive_match is unavailable")
    result = drive()
    write("RESULT %r" % (result,))
except Exception as exc:
    write("FATAL %r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
