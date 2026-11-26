# -*- coding: utf-8 -*-
"""Read-only runtime disassembly of the shipped ClientTeammate factory call."""
import dis
import inspect
import sys
import time
import traceback


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_CREATE_CLIENT_TEAMMATE_DIS.log")


def write(message):
    try:
        stream = open(LOG, "a")
        stream.write(message)
        if not message.endswith("\n"):
            stream.write("\n")
        stream.close()
    except Exception:
        pass


try:
    stream = open(LOG, "w")
    stream.write("OLD_CREATE_CLIENT_TEAMMATE_DIS OLD_ONLY=1 READ_ONLY=1\n")
    stream.close()
    module = __import__("entities.iBattleGround", fromlist=["iBattleGround"])
    owner = getattr(module, "iBattleGround")
    function = getattr(owner, "_createClientTeammate")
    write("FUNCTION %r args=%r\n" %
          (function, inspect.getargspec(function)))
    try:
        from cStringIO import StringIO
    except Exception:
        from StringIO import StringIO
    old_stdout = sys.stdout
    output = StringIO()
    try:
        sys.stdout = output
        dis.dis(function)
    finally:
        sys.stdout = old_stdout
    write(output.getvalue())
except Exception as exc:
    write("FATAL %r trace=%s\n" %
          (exc, traceback.format_exc().replace("\n", " | ")))
