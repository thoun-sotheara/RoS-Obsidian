#!/usr/bin/env python3
"""
baseapp_force_old.py -- keep the old 32-bit client's baseApp channel filter valid.

The old client reaches baseApp but its EncryptionFilter is uninitialised:
  valid=0, keyLen=0, EncryptionFilter::recv returns 0xfffffffd

This helper keeps a Frida session alive and, on EncryptionFilter::recv, forces the
filter to use tools/servers/bfctx.bin. The baseApp server must encrypt with the
same schedule (`ROS_BASEAPP_KEY_MODE=bfctx`).

Usage:
  python tools\\re\\baseapp_force_old.py [seconds=300]
"""
import sys
import time
from pathlib import Path

import frida


ROOT = Path(__file__).resolve().parents[2]
BFCTX = ROOT / "tools" / "servers" / "bfctx.bin"


SECS = int(sys.argv[1]) if len(sys.argv) > 1 else 300
BFHEX = BFCTX.read_bytes().hex()

JS = r"""
var ros = Process.findModuleByName('ros.exe') || Process.enumerateModules()[0];
var B = ros.base;
function u8(h) {
  var a = new Uint8Array(h.length / 2);
  for (var i = 0; i < a.length; i++) a[i] = parseInt(h.substr(i * 2, 2), 16);
  return a;
}
var FORCED = u8('__BFHEX__');
var forced = 0;
send('[baseapp-force] RUN-MARKER LOGIN-STAGE5-20260718-A');
var announced = false;
var IDS = [0x01000001, 0x01000002, 0x01000003];

function forceFilter(ctx, tag) {
  try {
    var f = ctx.ecx;
    var sched = f.add(0x28).readPointer();
    f.add(0x20).writeU32(4);     // key length; diagnostic, validity is the real gate
    f.add(0x24).writeU8(1);      // EncryptionFilter valid flag in this 32-bit build
    sched.writeByteArray(FORCED.buffer);
    forced++;
    if (!announced) {
      announced = true;
      send('[baseapp-force] forced filter=' + f + ' sched=' + sched + ' at ' + tag);
    }
  } catch (e) {
    send('[baseapp-force] force error at ' + tag + ': ' + e);
  }
}

function scanIds(p, label) {
  try {
    if (!p || p.isNull()) return;
    var hits = [];
    for (var off = 0; off < 0x1800; off += 4) {
      var v;
      try { v = p.add(off).readU32(); } catch (e) { continue; }
      for (var i = 0; i < IDS.length; i++) {
        if (v === IDS[i]) hits.push('+0x' + off.toString(16) + '=0x' + v.toString(16));
      }
    }
    if (hits.length) send('[baseapp-force] scan ' + label + ' ' + p + ' hits ' + hits.join(', '));
    else send('[baseapp-force] scan ' + label + ' ' + p + ' no pushed-eid hits');
  } catch (e) {
    send('[baseapp-force] scan ' + label + ' error: ' + e);
  }
}

function readStdString(s) {
  try {
    if (!s || s.isNull()) return '<null>';
    var len = s.add(0x10).readU32();
    var cap = s.add(0x14).readU32();
    if (len > 512) return '<len-too-large ' + len + '>';
    var data = cap >= 0x10 ? s.readPointer() : s;
    if (!data || data.isNull()) return '<null-data>';
    return data.readUtf8String(len);
  } catch (e) {
    return '<std-string-read-error ' + e + '>';
  }
}

Interceptor.attach(B.add(0x176ce0), {
  onEnter:function() { forceFilter(this.context, 'EncryptionFilter::recv'); },
  onLeave:function(r) {
    var v = r.toInt32() >>> 0;
    if (v !== 0) send('[baseapp-force] EncryptionFilter::recv drop ret=0x' + v.toString(16));
  }
});

Interceptor.attach(B.add(0x148550), {
  onEnter:function() { send('[baseapp-force] baseApp bare-u32 reply reader reached'); }
});
Interceptor.attach(B.add(0x148020), {
  onEnter:function() { send('[baseapp-force] baseApp reply consumer reached'); }
});
Interceptor.attach(B.add(0x147a80), {
  onEnter:function() { send('[baseapp-force] ServerConnection::logOnComplete entered'); }
});
Interceptor.attach(B.add(0x13e940), {
  onEnter:function() { send('[baseapp-force] ServerConnection::authenticate entered'); }
});
Interceptor.attach(B.add(0x144c40), {
  onEnter:function() {
    this._sc = this.context.ecx;
    send('[baseapp-force] ServerConnection::createBasePlayer entered sc=' + this._sc);
  },
  onLeave:function(r) {
    send('[baseapp-force] ServerConnection::createBasePlayer ret=' + r);
    scanIds(this._sc, 'ServerConnection after createBasePlayer');
  }
});
Interceptor.attach(B.add(0x144c7c), {
  onEnter:function() {
    try {
      var id = this.context.ebx.add(0xf8).readU32();
      var type = this.context.esi.toInt32() & 0xffff;
      send('[baseapp-force] createBasePlayer decoded id=0x' + id.toString(16) + ' type=0x' + type.toString(16));
    } catch (e) {
      send('[baseapp-force] createBasePlayer decode log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x10a1a0), {
  onEnter:function() {
    try {
      this._clientApp = this.context.ecx;
      var id = this.context.esp.add(4).readU32();
      var type = this.context.esp.add(8).readU16();
      this._id = id;
      this._type = type;
      send('[baseapp-force] ClientApp::onBasePlayerCreate entered clientApp=' + this._clientApp + ' id=0x' + id.toString(16) + ' type=0x' + type.toString(16));
    } catch (e) {
      send('[baseapp-force] onBasePlayerCreate entry log error: ' + e);
    }
  },
  onLeave:function(r) {
    try {
      var id = this._id || 0;
      var type = this._type || 0;
      send('[baseapp-force] ClientApp::onBasePlayerCreate leave id=0x' + id.toString(16) + ' type=0x' + type.toString(16) + ' ret=' + r);
      scanIds(this._clientApp, 'ClientApp after onBasePlayerCreate type=0x' + type.toString(16));
    } catch (e) {
      send('[baseapp-force] onBasePlayerCreate leave log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x10a1da), {
  onEnter:function() {
    try {
      var id = this.context.ebp.add(-0x18).readU32();
      var type = this.context.esi.toInt32() & 0xffff;
      send('[baseapp-force] ClientApp::onBasePlayerCreate BAD TYPE id=0x' + id.toString(16) + ' type=0x' + type.toString(16));
    } catch (e) {
      send('[baseapp-force] onBasePlayerCreate bad-type log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x14e4d0), {
  onEnter:function() {
    try {
      this._etype = this.context.ecx;
      this._id = this.context.esp.add(4).readU32();
      send('[baseapp-force] EntityType::newEntity entered etype=' + this._etype + ' id=0x' + this._id.toString(16));
    } catch (e) {
      send('[baseapp-force] EntityType::newEntity entry log error: ' + e);
    }
  },
  onLeave:function(r) {
    try {
      send('[baseapp-force] EntityType::newEntity leave id=0x' + (this._id || 0).toString(16) + ' entity=' + r);
    } catch (e) {
      send('[baseapp-force] EntityType::newEntity leave log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x14e6a0), {
  onEnter:function() {
    try {
      this._etype = this.context.ecx;
      send('[baseapp-force] EntityType::pPlayerClass entered etype=' + this._etype);
    } catch (e) {
      send('[baseapp-force] pPlayerClass entry log error: ' + e);
    }
  },
  onLeave:function(r) {
    try {
      send('[baseapp-force] EntityType::pPlayerClass leave etype=' + this._etype + ' ret=' + r);
    } catch (e) {
      send('[baseapp-force] pPlayerClass leave log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x14e7a7), {
  onEnter:function() {
    try {
      var key = readStdString(this.context.ebp.add(-0x28));
      send('[baseapp-force] EntityType::pPlayerClass miss key=' + key);
    } catch (e) {
      send('[baseapp-force] pPlayerClass miss log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x14e7c0), {
  onEnter:function() {
    try {
      var key = readStdString(this.context.ebp.add(-0x28));
      send('[baseapp-force] EntityType::pPlayerClass hit key=' + key + ' playerClass=' + this.context.esi);
    } catch (e) {
      send('[baseapp-force] pPlayerClass hit log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x159790), {
  onEnter:function() {
    try {
      this._entity = this.context.ecx;
      send('[baseapp-force] Entity::makePlayer entered entity=' + this._entity);
    } catch (e) {
      send('[baseapp-force] Entity::makePlayer entry log error: ' + e);
    }
  },
  onLeave:function(r) {
    try {
      send('[baseapp-force] Entity::makePlayer leave entity=' + this._entity + ' ret=0x' + (r.toInt32() & 0xff).toString(16));
    } catch (e) {
      send('[baseapp-force] Entity::makePlayer leave log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x15de60), {
  onEnter:function(args) {
    try {
      this._mgr = this.context.ecx;
      this._entity = this.context.esp.add(4).readPointer();
      var desc = ptr(0);
      var eid = 0;
      try { desc = this._entity.add(8).readPointer(); } catch (e) {}
      try { eid = this._entity.add(0xc).readU32(); } catch (e) {}
      send('[baseapp-force] PlayerManager::setPlayer entered mgr=' + this._mgr + ' entity=' + this._entity + ' desc=' + desc + ' eid=0x' + eid.toString(16));
    } catch (e) {
      send('[baseapp-force] setPlayer entry log error: ' + e);
    }
  },
  onLeave:function(r) {
    try {
      send('[baseapp-force] PlayerManager::setPlayer leave entity=' + this._entity + ' ret=0x' + (r.toInt32() & 0xff).toString(16));
    } catch (e) {
      send('[baseapp-force] setPlayer leave log error: ' + e);
    }
  }
});
Interceptor.attach(B.add(0x15de9d), {
  onEnter:function() {
    send('[baseapp-force] PlayerManager::setPlayer reject branch: entity description is NOT player-capable');
  }
});
Interceptor.attach(B.add(0x15df14), {
  onEnter:function() {
    send('[baseapp-force] PlayerManager::setPlayer reject branch: new entity missing or not player-capable');
  }
});
Interceptor.attach(B.add(0x15df0d), {
  onEnter:function() {
    send('[baseapp-force] PlayerManager::setPlayer about to call Entity::makePlayer');
  }
});
Interceptor.attach(B.add(0x1597a5), {
  onEnter:function() {
    send('[baseapp-force] Entity::makePlayer cannot-make-player branch reached');
  }
});
Interceptor.attach(B.add(0x159802), {
  onEnter:function() {
    try {
      send('[baseapp-force] Player::onBecomePlayer native call site reached entity=' + this.context.esi);
    } catch (e) {
      send('[baseapp-force] Player::onBecomePlayer call-site log error: ' + e);
    }
  }
});

setInterval(function() {
  send('[baseapp-force] heartbeat forced=' + forced);
}, 5000);

send('[baseapp-force] armed base=' + B + ' bfctx=' + FORCED.length + ' bytes');
""".replace("__BFHEX__", BFHEX)


def main():
    deadline = time.time() + SECS
    session = None
    while time.time() < deadline:
        try:
            session = frida.attach("ros.exe")
            break
        except Exception as e:
            print("[baseapp-force] waiting for ros.exe: %s" % e, flush=True)
            time.sleep(1)
    if session is None:
        print("[baseapp-force] ros.exe not found before timeout", flush=True)
        return 1

    script = session.create_script(JS)
    script.on("message", lambda m, d: print(m.get("payload", m), flush=True))
    script.load()
    print("[baseapp-force] live for %ds" % SECS, flush=True)
    try:
        time.sleep(SECS)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
