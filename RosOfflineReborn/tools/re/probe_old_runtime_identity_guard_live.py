# -*- coding: utf-8 -*-
"""Read-only identity census for guarded OLD-client diagnostics."""
import os
import struct
import sys
import time
import traceback


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_RUNTIME_IDENTITY_GUARD.log")


def write(message):
    try:
        stream = open(LOG, "a")
        stream.write("%.6f %s\n" % (time.time(), message))
        stream.close()
    except Exception:
        pass


try:
    stream = open(LOG, "w")
    stream.write("OLD_RUNTIME_IDENTITY_GUARD READ_ONLY=1\n")
    stream.close()
    write("BASE pid=%r pointerBytes=%r sysExecutable=%r cwd=%r argv=%r" %
          (os.getpid(), struct.calcsize("P"),
           getattr(sys, "executable", None), os.getcwd(),
           getattr(sys, "argv", None)))
    try:
        import ctypes
        wide = ctypes.create_unicode_buffer(1024)
        wide_result = ctypes.windll.kernel32.GetModuleFileNameW(
            None, wide, len(wide))
        narrow = ctypes.create_string_buffer(1024)
        narrow_result = ctypes.windll.kernel32.GetModuleFileNameA(
            None, narrow, len(narrow))
        write("CTYPES wideResult=%r wide=%r narrowResult=%r narrow=%r" %
              (wide_result, wide.value, narrow_result, narrow.value))
    except Exception as exc:
        write("CTYPES_FATAL %r trace=%s" %
              (exc, traceback.format_exc().replace("\n", " | ")))
except Exception as exc:
    write("FATAL %r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
