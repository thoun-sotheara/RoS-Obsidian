#!/usr/bin/env python3
"""
trace_baseapp_reply_old.py -- 32-bit old-client baseApp reply trace.

This is intentionally read-only except for logs. It attaches to ros.exe, traces Winsock
send/receive calls for the fake loginApp/baseApp ports, prints the ros.exe stack frames
as RVAs, and can drive one fresh login with the already-proven login_fix_OLD.py payload.

Usage:
  python tools\\re\\trace_baseapp_reply_old.py [seconds=35] [--no-drive] [--login-hooks] [--deep-hooks]

Output:
  tools\\servers\\logs\\BASEAPP_TRACE_OLD.txt
"""
import base64
import json
import sys
import time
from pathlib import Path

import frida


ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "tools" / "servers" / "logs" / "BASEAPP_TRACE_OLD.txt"
LOGIN_FIX = ROOT / "tools" / "re" / "login_fix_OLD.py"


def parse_args(argv):
    secs = 35
    drive = True
    login_hooks = False
    deep_hooks = False
    for arg in argv[1:]:
        if arg == "--no-drive":
            drive = False
        elif arg == "--login-hooks":
            login_hooks = True
        elif arg == "--deep-hooks":
            deep_hooks = True
        else:
            secs = int(arg)
    return secs, drive, login_hooks, deep_hooks


def make_runner():
    payload = "execfile(%r)\n" % str(LOGIN_FIX).replace("\\", "/")
    b64 = base64.b64encode(payload.encode("utf-8")).decode("ascii")
    return "import base64\nexec(base64.b64decode(%s))\n" % json.dumps(b64)


JS = r"""
var ros = Process.findModuleByName('ros.exe') || Process.enumerateModules()[0];
var base = ros.base;
var end = ros.base.add(ros.size);
var DRIVE = __DRIVE__;
var LOGIN_HOOKS = __LOGIN_HOOKS__;
var DEEP_HOOKS = __DEEP_HOOKS__;
var RUNNER = __RUNNER__;
var deepInstalled = false;

function inRos(p) {
  try { return p.compare(base) >= 0 && p.compare(end) < 0; } catch (e) { return false; }
}

function sym(p) {
  try {
    if (inRos(p)) return 'ros+0x' + p.sub(base).toString(16);
    return DebugSymbol.fromAddress(p).toString();
  } catch (e) {
    return p.toString();
  }
}

function bt(ctx) {
  var frames = [];
  try { frames = Thread.backtrace(ctx, Backtracer.ACCURATE); }
  catch (e) {
    try { frames = Thread.backtrace(ctx, Backtracer.FUZZY); }
    catch (e2) { frames = []; }
  }
  return frames.slice(0, 16).map(sym);
}

function hex(p, n) {
  try {
    var a = new Uint8Array(p.readByteArray(n));
    var out = [];
    for (var i = 0; i < a.length; i++) out.push(('0' + a[i].toString(16)).slice(-2));
    return out.join('');
  } catch (e) {
    return '<hex-error ' + e + '>';
  }
}

function u8(p) { try { return p.readU8(); } catch (e) { return null; } }
function u32(p) { try { return p.readU32(); } catch (e) { return null; } }
function stk(ctx, off) { try { return ctx.esp.add(off).readPointer(); } catch (e) { return ptr(0); } }
function ptrHex(p, n) {
  try {
    if (!p || p.isNull()) return '';
    return hex(p, n);
  } catch (e) {
    return '';
  }
}

function sa(p) {
  try {
    if (!p || p.isNull()) return '';
    var fam = p.readU16();
    if (fam !== 2) return 'family' + fam;
    var port = (p.add(2).readU8() << 8) | p.add(3).readU8();
    var ip = p.add(4).readU8() + '.' + p.add(5).readU8() + '.' + p.add(6).readU8() + '.' + p.add(7).readU8();
    return ip + ':' + port;
  } catch (e) {
    return '?';
  }
}

function emit(o) {
  send(o);
}

function interesting(addr, h, n) {
  if (addr.indexOf(':20013') >= 0 || addr.indexOf(':20015') >= 0) return true;
  if (h.indexOf('0000ff') === 0 || h.indexOf('0100000b00') === 0) return true;
  return n <= 80;
}

function exportByName(name) {
  var mods = ['ws2_32.dll', 'WS2_32.dll'];
  for (var i = 0; i < mods.length; i++) {
    try {
      var m = Process.findModuleByName(mods[i]);
      if (m) {
        var e = m.findExportByName(name);
        if (e) return e;
      }
    } catch (e1) {}
    try {
      var e2 = Module.findExportByName(mods[i], name);
      if (e2) return e2;
    } catch (e2) {}
  }
  return null;
}

function hookSendTo() {
  var p = exportByName('sendto');
  if (!p) { emit({t:'missing_export', name:'sendto'}); return; }
  Interceptor.attach(p, { onEnter:function(a) {
    try {
      var n = a[2].toInt32();
      var addr = sa(a[4]);
      var h = hex(a[1], Math.min(n, 128));
      if (interesting(addr, h, n)) {
        emit({t:'sendto', to:addr, n:n, socket:a[0].toString(), hex:h, bt:bt(this.context)});
      }
      if (addr.indexOf(':20015') >= 0) installDeepHooks('first sendto :20015');
    } catch (e) { emit({t:'sendto_error', e:String(e)}); }
  }});
}

function hookRecvFrom() {
  var p = exportByName('recvfrom');
  if (!p) { emit({t:'missing_export', name:'recvfrom'}); return; }
  Interceptor.attach(p, {
    onEnter:function(a) {
      this.sock = a[0];
      this.buf = a[1];
      this.from = a[4];
    },
    onLeave:function(r) {
      try {
        var n = r.toInt32();
        if (n <= 0) return;
        var addr = sa(this.from);
        var h = hex(this.buf, Math.min(n, 128));
        if (interesting(addr, h, n)) {
          emit({t:'recvfrom', from:addr, n:n, socket:this.sock.toString(), hex:h, bt:bt(this.context)});
        }
        if (addr.indexOf(':20015') >= 0) installDeepHooks('first recvfrom :20015');
      } catch (e) { emit({t:'recvfrom_error', e:String(e)}); }
    }
  });
}

function hookWSARecvFrom() {
  var p = exportByName('WSARecvFrom');
  if (!p) { emit({t:'missing_export', name:'WSARecvFrom'}); return; }
  Interceptor.attach(p, {
    onEnter:function(a) {
      this.sock = a[0];
      this.wsabuf = a[1];
      this.nrec = a[3];
      this.from = a[5];
      this.buf = ptr(0);
      try { this.buf = this.wsabuf.add(Process.pointerSize).readPointer(); } catch (e) {}
    },
    onLeave:function(r) {
      try {
        if (r.toInt32() !== 0) return;
        if (!this.nrec || this.nrec.isNull()) return;
        var n = this.nrec.readU32();
        if (n <= 0 || this.buf.isNull()) return;
        var addr = sa(this.from);
        var h = hex(this.buf, Math.min(n, 128));
        if (interesting(addr, h, n)) {
          emit({t:'WSARecvFrom', from:addr, n:n, socket:this.sock.toString(), hex:h, bt:bt(this.context)});
        }
        if (addr.indexOf(':20015') >= 0) installDeepHooks('first WSARecvFrom :20015');
      } catch (e) { emit({t:'WSARecvFrom_error', e:String(e)}); }
    }
  });
}

function hookWSASendTo() {
  var p = exportByName('WSASendTo');
  if (!p) { emit({t:'missing_export', name:'WSASendTo'}); return; }
  Interceptor.attach(p, { onEnter:function(a) {
    try {
      var wsabuf = a[1];
      var n = wsabuf.readU32();
      var buf = wsabuf.add(Process.pointerSize).readPointer();
      var addr = sa(a[5]);
      var h = hex(buf, Math.min(n, 128));
      if (interesting(addr, h, n)) {
        emit({t:'WSASendTo', to:addr, n:n, socket:a[0].toString(), hex:h, bt:bt(this.context)});
      }
      if (addr.indexOf(':20015') >= 0) installDeepHooks('first WSASendTo :20015');
    } catch (e) { emit({t:'WSASendTo_error', e:String(e)}); }
  }});
}

function hookRva(rva, name) {
  try {
    Interceptor.attach(base.add(rva), { onEnter:function() {
      emit({t:'rva_hit', name:name, rva:'0x' + rva.toString(16), regs:{
        eax:this.context.eax.toString(),
        ebx:this.context.ebx.toString(),
        ecx:this.context.ecx.toString(),
        edx:this.context.edx.toString(),
        esi:this.context.esi.toString(),
        edi:this.context.edi.toString()
      }, bt:bt(this.context)});
    }});
    emit({t:'rva_hooked', name:name, rva:'0x' + rva.toString(16)});
  } catch (e) {
    emit({t:'rva_hook_failed', name:name, rva:'0x' + rva.toString(16), e:String(e)});
  }
}

function hookDeepRva(rva, name, detail) {
  try {
    Interceptor.attach(base.add(rva), {
      onEnter:function() {
        var o = {t:'deep_hit', name:name, rva:'0x' + rva.toString(16),
                 eax:this.context.eax.toString(), ecx:this.context.ecx.toString(),
                 edx:this.context.edx.toString(), esi:this.context.esi.toString(),
                 edi:this.context.edi.toString()};
        try {
          if (detail === 'filter') {
            var f = this.context.ecx;
            o.filter = f.toString();
            o.valid = u8(f.add(0x24));
            o.keyLen = u32(f.add(0x20));
            o.schedule = u32(f.add(0x28));
            o.arg1 = stk(this.context, 4).toString();
            o.arg2 = stk(this.context, 8).toString();
          } else if (detail === 'compress') {
            var c = this.context.ecx;
            o.filter = c.toString();
            o.inner = u32(c.add(8));
            o.mode = u32(c.add(0x80c));
            o.arg1 = stk(this.context, 4).toString();
            o.arg2 = stk(this.context, 8).toString();
          } else if (detail === 'stream') {
            var s = stk(this.context, 4);
            o.arg1 = s.toString();
            o.arg1hex = ptrHex(s, 32);
          } else if (detail === 'replyid') {
            o.stack = ptrHex(this.context.esp, 32);
          }
        } catch (e) {
          o.detail_error = String(e);
        }
        emit(o);
      },
      onLeave:function(retval) {
        if (detail === 'filter' || detail === 'compress' || detail === 'reader' || detail === 'consumer') {
          emit({t:'deep_ret', name:name, rva:'0x' + rva.toString(16), ret:retval.toString()});
        }
      }
    });
    emit({t:'deep_hooked', name:name, rva:'0x' + rva.toString(16)});
  } catch (e) {
    emit({t:'deep_hook_failed', name:name, rva:'0x' + rva.toString(16), e:String(e)});
  }
}

function installDeepHooks(reason) {
  if (!DEEP_HOOKS || deepInstalled) return;
  deepInstalled = true;
  emit({t:'deep_installing', reason:reason});
  hookDeepRva(0x176ce0, 'EncryptionFilter_recv', 'filter');
  hookDeepRva(0x176ce5, 'EncryptionFilter_invalid_filter', 'filter');
  hookDeepRva(0x176d45, 'EncryptionFilter_wastage_check', 'filter');
  hookDeepRva(0x176d70, 'EncryptionFilter_bad_wastage', 'filter');
  hookDeepRva(0x177030, 'CompressionEncryptionFilter_recv', 'compress');
  hookDeepRva(0x12b1e0, 'Nub_processFilteredPacket', 'stream');
  hookDeepRva(0x12b6b7, 'Nub_drop_no_local_channel', 'replyid');
  hookDeepRva(0x12b732, 'Nub_drop_no_ack_footer', 'replyid');
  hookDeepRva(0x12b79f, 'Nub_drop_short_ack_footer', 'replyid');
  hookDeepRva(0x12b8eb, 'Nub_channel_version_branch', 'replyid');
  hookDeepRva(0x12a190, 'Nub_handleMessage', 'stream');
  hookDeepRva(0x12a1a0, 'Nub_handleMessage_marker_check', 'replyid');
  hookDeepRva(0x12a1f4, 'Nub_handleMessage_read_replyid', 'replyid');
  hookDeepRva(0x12a22f, 'Nub_handleMessage_replyid_not_found', 'replyid');
  hookDeepRva(0x12a280, 'Nub_handleMessage_unexpected_source', 'replyid');
  hookDeepRva(0x12a296, 'Nub_handleMessage_success_path', 'replyid');
  hookDeepRva(0x148550, 'BaseApp_reply_reader_bare_u32', 'reader');
  hookDeepRva(0x148020, 'BaseApp_reply_consumer', 'consumer');
  hookDeepRva(0x147a80, 'ServerConnection_logOnComplete', 'replyid');
  hookDeepRva(0x13e940, 'ServerConnection_authenticate', 'replyid');
}

hookSendTo();
hookRecvFrom();
hookWSARecvFrom();
hookWSASendTo();
if (LOGIN_HOOKS) {
  hookRva(0x148190, 'login_reply_parser_entry');
  hookRva(0x14823b, 'login_record_read');
  hookRva(0x148278, 'login_magic_check');
}

if (DEEP_HOOKS) emit({t:'deep_pending', mode:'lazy_after_baseapp'});

if (DRIVE) {
  try {
    var EVAL = base.add(0xec52b0);
    var PyRun = new NativeFunction(base.add(0xeab280), 'int', ['pointer', 'pointer'], 'mscdecl');
    var fired = false, inPayload = false;
    Interceptor.attach(EVAL, { onEnter:function() {
      if (fired || inPayload) return;
      fired = true; inPayload = true;
      try {
        var r = PyRun(Memory.allocUtf8String(RUNNER), ptr(0));
        emit({t:'drive_login_fix', result:r});
      } catch (e) {
        emit({t:'drive_error', e:String(e)});
      }
      inPayload = false;
    }});
    emit({t:'drive_armed', eval:'0xec52b0', pyrun:'0xeab280'});
  } catch (e) {
    emit({t:'drive_arm_failed', e:String(e)});
  }
}

emit({t:'armed', module:ros.name, base:base.toString(), size:ros.size});
"""


def main(argv):
    secs, drive, login_hooks, deep_hooks = parse_args(argv)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("", encoding="utf-8")

    try:
        session = frida.attach("ros.exe")
    except Exception as e:
        print("attach failed (is ros.exe running?): %s" % e)
        return 1

    runner = make_runner() if drive else ""
    js = (JS
          .replace("__DRIVE__", "true" if drive else "false")
          .replace("__LOGIN_HOOKS__", "true" if login_hooks else "false")
          .replace("__DEEP_HOOKS__", "true" if deep_hooks else "false")
          .replace("__RUNNER__", json.dumps(runner)))
    script = session.create_script(js)

    def on_message(message, data):
        payload = message.get("payload", message)
        line = json.dumps(payload, sort_keys=True) if isinstance(payload, dict) else str(payload)
        print(line)
        with LOG.open("a", encoding="utf-8", errors="replace") as f:
            f.write(line + "\n")

    script.on("message", on_message)
    script.load()
    print("trace armed for %ds; log=%s; drive=%s; login_hooks=%s; deep_hooks=%s"
          % (secs, LOG, drive, login_hooks, deep_hooks))
    try:
        time.sleep(secs)
    except KeyboardInterrupt:
        pass
    print("trace complete; log=%s" % LOG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
