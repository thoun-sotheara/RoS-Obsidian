#!/usr/bin/env python3
"""
latency_responder.py  --  answers the client's server-quality PING probe.

WHY THIS EXISTS
---------------
The Select Server screen shows a quality word ("Fast" / "Quite Good" / ...) and a
colored indicator. That word and color are NOT stored text -- the client computes
them from a live UDP latency probe:

    serverline field [10] "udp" -> ServerLatencyTest.getUdpInfo   (see stub_server.py:636)
    default value = 127.0.0.1:9999                                (see stub_server.py:651)

Nothing in the project was listening on UDP 9999, so the probe timed out and the
client displayed a DEGRADED rating (e.g. "Quite Good") with no green indicator.

This process listens on UDP 9999 and immediately echoes each probe back to the
sender. On localhost the round-trip is ~0 ms, so the client measures the fastest
band and shows "Fast" + green ON ITS OWN -- the faithful behavior, not a hack.

It also HEX-LOGS every probe to logs/LATENCY.txt. If a plain echo turns out not to
be enough (i.e. it still isn't green), that log shows the exact probe bytes the
client sends, so the correct reply shape can be read from real data instead of
guessed. One change, one test.

RUN
---
    python tools\\servers\\latency_responder.py            (binds 0.0.0.0:9999)
    python tools\\servers\\latency_responder.py 9999       (explicit port)

Leave it running, then launch the client. No admin needed (high UDP port).
"""
import os
import sys
import socket
import time
import datetime

HOST = "0.0.0.0"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9999

HERE = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(HERE, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG = os.path.join(LOG_DIR, "LATENCY.txt")


def log(msg):
    line = "%s  %s" % (datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3], msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8", errors="replace") as f:
            f.write(line + "\n")
    except Exception:
        pass


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except Exception:
        pass
    s.bind((HOST, PORT))
    log("[latency] listening UDP %s:%d -- echoing probes so Select Server rates this server 'Fast' (green)" % (HOST, PORT))
    log("[latency] logging every probe below; if it still isn't green, these bytes reveal the exact reply the client expects.")
    count = 0
    while True:
        try:
            data, addr = s.recvfrom(4096)
        except KeyboardInterrupt:
            log("[latency] stopped by user")
            break
        except Exception as e:
            log("[latency] recv error: %s" % e)
            time.sleep(0.2)
            continue
        count += 1
        # Echo the probe straight back -> client measures the localhost round-trip (~0 ms).
        try:
            s.sendto(data, addr)
            reply = "echoed %dB" % len(data)
        except Exception as e:
            reply = "ECHO FAILED: %s" % e
        log("[latency] #%d probe from %s:%d  %dB  hex=%s  -> %s"
            % (count, addr[0], addr[1], len(data), data.hex(), reply))


if __name__ == "__main__":
    main()
