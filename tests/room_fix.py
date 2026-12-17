# Correzioni dalla revisione finale: codice occupato dopo ricarica, posto liberato, turno durante l'effetto BombPick
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
FAKE="""
window.FAKE={peers:[],busy:0};
window.Peer=class{constructor(id){this.id=id;this.h={};FAKE.peers.push(this);
  setTimeout(()=>{if(FAKE.busy>0){FAKE.busy--;this.h.error&&this.h.error({type:'unavailable-id'})}else this.h.open&&this.h.open(id)},0)}
  on(e,f){this.h[e]=f}destroy(){this.dead=true}};
window.mkConn=function(id){const c={peer:id,open:true,out:[],h:{},send(m){this.out.push(JSON.parse(JSON.stringify(m)))},on(e,f){this.h[e]=f},close(){this.open=false;this.closed=true;this.h.close&&this.h.close()}};
  const p=FAKE.peers[FAKE.peers.length-1];p.h.connection(c);return c};
window.say=(c,m)=>c.h.data(m);
window.last=(c,t)=>c.out.filter(m=>!t||m.t===t).slice(-1)[0];
"""
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1920,'height':1080});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg.add_init_script(FAKE)
    pg.goto('file://'+F);pg.wait_for_timeout(600)
    pg.evaluate("store.setup.players=['Luca','Sara','Marco'];store.setup.mode='bomb';store.settings.intro=false;save();run('newGame');if(homeOn)showHome(false)")
    # 1) codice ancora occupato sul server dopo una ricarica: riprova da solo con lo stesso codice
    pg.evaluate("ROOM.retryMs=50;FAKE.busy=3;roomOpen('ABCDEF')");pg.wait_for_timeout(700)
    ok(pg.evaluate("ROOM.code")=='ABCDEF' and pg.evaluate("ROOM.status")=='Stanza aperta' and not pg.evaluate("ROOM.err"),'codice occupato: riprova e riapre la stessa stanza')
    # 2) posto liberato: chi aspetta vede il posto libero
    pg.evaluate("window.A=mkConn('pa');say(A,{t:'hello',token:'tA'});say(A,{t:'claim',pi:0});window.C=mkConn('pc');say(C,{t:'hello',token:'tC'})")
    ok(pg.evaluate("last(C,'welcome').players[0].taken")==True,'C vede Luca occupato')
    pg.evaluate("roomFree(0)")
    ok(pg.evaluate("last(C,'welcome').players[0].taken")==False,'dopo "Libera posto" C vede Luca libero')
    pg.evaluate("say(A,{t:'claim',pi:0})")
    ok(pg.evaluate("ROOM.seats.tA")!=0,'il telefono appena liberato non si riprende subito il posto')
    pg.evaluate("say(C,{t:'claim',pi:0})")
    ok(pg.evaluate("ROOM.seats.tC")==0,'C prende il posto di Luca')
    pg.evaluate("window.D=mkConn('pd');say(D,{t:'hello',token:'tD'})")
    ok(pg.evaluate("last(D,'welcome').players[0].taken")==True,'D vede Luca occupato')
    pg.evaluate("C.close()")
    ok(pg.evaluate("last(D,'welcome').players[0].taken")==False,'telefono di Luca scollegato: D lo vede libero')
    # 3) BombPick: durante suspense ed effetto nessuno ha il turno; poi arriva l'aggiornamento
    pg.evaluate("say(D,{t:'claim',pi:0});window.E=mkConn('pe');say(E,{t:'hello',token:'tE'});say(E,{t:'claim',pi:1});window.F2=mkConn('pf');say(F2,{t:'hello',token:'tF'});say(F2,{t:'claim',pi:2})")
    t=pg.evaluate("curPicker(G(),R())");conn=['D','E','F2'][t]
    pg.evaluate(f"say({conn},{{t:'act',a:'pick',s:0}})");pg.wait_for_timeout(250)
    ok(pg.evaluate("last(D,'view').v.wait")==True,'la vista dice che si sta svelando una scelta')
    ok(pg.evaluate("!!R().pending||fxOn()") and all(pg.evaluate(f"last({c},'view').v.turn")==-1 for c in ['D','E','F2']),'durante la suspense nessun telefono ha il turno')
    pg.evaluate("resolveSus()");pg.wait_for_timeout(250)
    ok(pg.evaluate("fxOn()") and all(pg.evaluate(f"last({c},'view').v.turn")==-1 for c in ['D','E','F2']),'durante "Giusta!/BOOM!" nessun telefono ha il turno')
    pg.wait_for_timeout(3300)
    nt=pg.evaluate("curPicker(G(),R())")
    ok(not pg.evaluate("fxOn()") and pg.evaluate(f"last({['D','E','F2'][nt]},'view').v.turn")==nt,'finito l\'effetto il prossimo telefono riceve il turno')
    b.close()
print('errori JS:',errs)
print('TOTALE FAIL:',fails+len(errs))
sys.exit(1 if fails or errs else 0)
