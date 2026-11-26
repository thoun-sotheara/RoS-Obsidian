# One comprehensive capture of the whole login-reply path.
import frida, time, json, base64, sys
try:
    session = frida.attach("ros.exe")
except Exception as e:
    print("attach failed (client down?):", e); sys.exit(1)
payload=("import helpers.ConnectMonitor as C\n"
 "cm=C.ConnectMonitor.getInstance()\n"
 "cm.setLoginHostInfo('RoSGuest','local','127.0.0.1','20013','0')\n"
 "cm.connectLoginHost()\n")
runner="import base64\nexec(base64.b64decode(%s))\n"%json.dumps(base64.b64encode(payload.encode()).decode())
JS=r"""
var base=Process.enumerateModules()[0].base;
function hex(p,n){ return Array.from(new Uint8Array(p.readByteArray(n))).map(function(x){return('0'+x.toString(16)).slice(-2);}).join(''); }
// recvfrom
var wsm=Process.findModuleByName('ws2_32.dll')||Process.findModuleByName('WS2_32.dll');
var rf=wsm?wsm.findExportByName('recvfrom'):null;
if(rf) Interceptor.attach(rf,{onEnter:function(a){this.b=a[1];},onLeave:function(r){
  try{var n=r.toInt32(); if(n>0&&n<=64){var h=hex(this.b,Math.min(n,48)); if(h.indexOf('0000ff')===0) send({t:'RECV',n:n,hex:h});}}catch(e){}
}});
// parser entry (0x148190) + record read (0x14823b) + magic check (0x148278)
Interceptor.attach(base.add(0x148190),{onEnter:function(){ send({t:'PARSER_ENTER'}); }});
Interceptor.attach(base.add(0x14823b),{onEnter:function(){ try{ send({t:'RECORD', hex:hex(this.context.eax,28)}); }catch(e){ send({t:'RECORD_ERR',e:String(e)}); } }});
Interceptor.attach(base.add(0x148278),{onEnter:function(){ try{ send({t:'MAGIC_CMP', eax:this.context.eax.toString(16), ecx:this.context.ecx.toString(16)}); }catch(e){} }});
// drive one login
var EVAL=base.add(0xec52b0),PyRun=new NativeFunction(base.add(0xeab280),'int',['pointer','pointer'],'mscdecl');
var RUNNER=%s,fired=false,inP=false;
Interceptor.attach(EVAL,{onEnter:function(){ if(fired||inP)return; fired=true;inP=true;
  try{PyRun(Memory.allocUtf8String(RUNNER),ptr(0));send({t:'DRIVEN'});}catch(e){} inP=false; }});
send({t:'ARMED'});
"""%json.dumps(runner)
sc=session.create_script(JS); out=[]
sc.on('message',lambda m,d:out.append(m)); sc.load(); time.sleep(12); session.detach()
order=[]
for m in out:
    p=m.get('payload',m)
    if isinstance(p,dict) and 't' in p: order.append(p)
print("=== reply-path event sequence ===")
for p in order:
    t=p['t']
    if t=='RECORD':
        h=p['hex']
        print("  RECORD(decrypted): %s" % h)
        print("    -> ip=%d.%d.%d.%d port=%d  key@16=%s  magic@20=%s (want 1698ef32)" % (
            int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),int(h[6:8],16),
            int(h[8:10],16)*256+int(h[10:12],16), h[32:40], h[40:48]))
    else:
        print("  %s %s" % (t, {k:v for k,v in p.items() if k!='t'}))
