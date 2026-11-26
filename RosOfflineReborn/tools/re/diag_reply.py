# Gentle reply diagnostic: hook recvfrom (is the reply received?) + the record-parser function
# entry (does it fire?), then do ONE login re-dial. Run when the client is at the login screen.
import frida, time, json, base64, sys
session = frida.attach("ros.exe")
payload = ("import helpers.ConnectMonitor as C\n"
           "cm=C.ConnectMonitor.getInstance()\n"
           "cm.setLoginHostInfo('RoSGuest','local','127.0.0.1','20013','0')\n"
           "cm.connectLoginHost()\n")
runner = "import base64\nexec(base64.b64decode(%s))\n" % json.dumps(base64.b64encode(payload.encode()).decode())
JS = r"""
var base = Process.enumerateModules()[0].base;
// 1) recvfrom -> did we get the 44-byte reply?
var wsm = Process.findModuleByName('ws2_32.dll') || Process.findModuleByName('WS2_32.dll');
var rf = wsm ? wsm.findExportByName('recvfrom') : null;
if (!rf) send({t:'no_recvfrom'});
if (rf) Interceptor.attach(rf, { onEnter:function(a){this.b=a[1];}, onLeave:function(r){
  try{var n=r.toInt32(); if(n>0&&n<=64){var by=Array.from(new Uint8Array(this.b.readByteArray(Math.min(n,48))));
    send({t:'recv',n:n,hex:by.map(function(x){return('0'+x.toString(16)).slice(-2);}).join('')});}}catch(e){}
}});
// 2) find the record-parser function entry: walk back from 0x14823b to prologue 55 8b ec after c3/cc
var rr = base.add(0x14823b), ent=null;
for (var k=1;k<0x1200;k++){ var p=rr.sub(k);
  try{ if(p.readU8()===0x55 && p.add(1).readU16()===0xec8b){ var pv=p.sub(1).readU8();
    if(pv===0xc3||pv===0xcc||pv===0x90){ent=p;break;} } }catch(e){break;} }
if (ent){ send({t:'parser_entry', addr: ent.sub(base).toString()});
  Interceptor.attach(ent,{onEnter:function(){ send({t:'PARSER_FIRED'});}}); }
else send({t:'no_parser_entry'});
// 3) one gentle re-dial
var EVAL=base.add(0xec52b0), PyRun=new NativeFunction(base.add(0xeab280),'int',['pointer','pointer'],'mscdecl');
var RUNNER=%s, fired=false,inP=false;
Interceptor.attach(EVAL,{onEnter:function(){ if(fired||inP)return; fired=true;inP=true;
  try{PyRun(Memory.allocUtf8String(RUNNER),ptr(0));send({t:'redialed'});}catch(e){send({t:'err',e:String(e)});} inP=false; }});
send({t:'armed'});
""" % json.dumps(runner)
sc=session.create_script(JS); out=[]
sc.on('message', lambda m,d: out.append(m)); sc.load(); time.sleep(4); session.detach()
seen=set()
for m in out:
    p=m.get('payload',m)
    if isinstance(p,dict):
        t=p.get('t')
        if t=='recv':
            our = "  <<< FROM LOGINAPP" if p['hex'].startswith('0000ff') else ""
            print("  RECVFROM n=%d: %s%s"%(p['n'],p['hex'],our))
        elif t not in seen or t=='recv':
            seen.add(t); print("  ",p)
