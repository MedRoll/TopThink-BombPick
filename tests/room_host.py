# Task 1: stanza lato host con un finto PeerJS
import sys,json,re
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
FAKE="""
window.FAKE={peers:[]};
window.Peer=class{constructor(id){this.id=id;this.h={};FAKE.peers.push(this);setTimeout(()=>this.h.open&&this.h.open(id),0)}on(e,f){this.h[e]=f}destroy(){this.dead=true}};
window.mkConn=function(id){const c={peer:id,open:true,out:[],h:{},send(m){this.out.push(JSON.parse(JSON.stringify(m)))},on(e,f){this.h[e]=f},close(){this.open=false;this.closed=true;this.h.close&&this.h.close()}};
  const p=FAKE.peers[FAKE.peers.length-1];p.h.connection(c);c.h.open&&c.h.open();return c};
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
    pg.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];store.setup.mode='classic';store.setup.callLast=true;store.setup.guessPos=true;store.settings.intro=false;save();run('newGame');if(homeOn)showHome(false)")
    pg.evaluate("roomOpen()");pg.wait_for_timeout(100)
    code=pg.evaluate("ROOM.code")
    ok(pg.evaluate("ROOM.open") and re.fullmatch(r'[A-HJ-NP-Z2-9]{6}',code or '') is not None,'stanza aperta con codice di 6 caratteri: '+str(code))
    ok(pg.evaluate("FAKE.peers.slice(-1)[0].id")=='topthink-'+code,'peer id topthink-<codice>')
    pg.evaluate("window.A=mkConn('pa');say(A,{t:'hello',token:'tA'});window.B=mkConn('pb');say(B,{t:'hello',token:'tB'})")
    w=pg.evaluate("last(A,'welcome')")
    ok(w and [x['name'] for x in w['players']]==['Luca','Sara','Marco','Giulia'] and w['you'] is None,'welcome con i giocatori, nessun posto ancora')
    pg.evaluate("say(A,{t:'claim',pi:0});say(B,{t:'claim',pi:1})")
    ok(pg.evaluate("last(A,'view')&&last(A,'view').v.me")==0,'A è Luca e riceve la sua vista')
    pg.evaluate("window.C=mkConn('pc');say(C,{t:'hello',token:'tC'});say(C,{t:'claim',pi:0})")
    ok(pg.evaluate("last(C,'denied')&&last(C,'denied').why")=='occupato','secondo telefono sul posto di Luca: occupato')
    turn=pg.evaluate("curPicker(G(),R())")
    other='B' if turn==0 else 'A'; mine='A' if turn==0 else 'B'
    n0=pg.evaluate("R().picks.length")
    pg.evaluate(f"say({other},{{t:'act',a:'pick',s:0}})")
    ok(pg.evaluate("R().picks.length")==n0 and pg.evaluate(f"last({other},'denied').why")=='turno','scelta fuori turno rifiutata')
    pg.evaluate(f"say({mine},{{t:'act',a:'pick',s:3}})")
    ok(pg.evaluate("R().picks.length")==n0+1 and pg.evaluate("R().picks.slice(-1)[0].ci===R().board[3]&&R().picks.slice(-1)[0].pi===%d"%turn),'scelta nel turno: slot 3 → nome giusto')
    pg.evaluate(f"say({mine},{{t:'act',a:'pick',s:3}})")
    ok(pg.evaluate("R().picks.length")==n0+1,'casella già presa: nessun cambio')
    pg.wait_for_timeout(300)
    v=pg.evaluate(f"last({mine},'view').v")
    raw=json.dumps(v)
    import re as _re
    keys=set(_re.findall(r'"([A-Za-z_]+)":',raw))
    ok('ci' not in keys and not any('rank' in k.lower() for k in keys),'la vista non contiene indici di classifica')
    names=pg.evaluate("R().board.map(ci=>R().chars[ci])")
    ok([x['name'] for x in v['board']]==names,'nomi nell\'ordine del tabellone (non della classifica)')
    ok(v['board'][3]['state']=='taken' and v['board'][3]['by']==turn,'slot 3 preso dal giocatore giusto')
    # chiamata e previsione
    pg.evaluate(f"say({mine},{{t:'act',a:'call',s:3}})")
    ok(pg.evaluate("(R().calls||[])[%d]"%turn) is None,'chiamata durante la scelta rifiutata')
    pg.evaluate("(()=>{const r=R();while(r.picks.length<r.schedule.length){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})()")
    pg.evaluate(f"say({mine},{{t:'act',a:'call',s:3}})")
    ok(pg.evaluate("(R().calls||[])[%d]===R().board[3]"%turn),'chiamata Ultimo! dal telefono a squadre complete')
    pg.evaluate(f"say({mine},{{t:'act',a:'guess',s:3,pos:5}})")
    ok(pg.evaluate("JSON.stringify((R().guesses||[])[%d])"%turn)==json.dumps({'ci':pg.evaluate("R().board[3]"),'pos':5}).replace(' ',''),'previsione dal telefono')
    pg.wait_for_timeout(300)
    vo=pg.evaluate(f"last({other},'view').v")
    ok(vo.get('guess') is None,'la previsione non arriva agli altri')
    # stanza chiusa
    pg.evaluate("roomLock(true)")
    pg.evaluate("window.D=mkConn('pd');say(D,{t:'hello',token:'tD'})")
    ok(pg.evaluate("last(D,'denied')&&last(D,'denied').why")=='chiusa','stanza chiusa: telefono nuovo rifiutato')
    pg.evaluate("window.A2=mkConn('pa2');say(A2,{t:'hello',token:'tA'})")
    ok(pg.evaluate("last(A2,'welcome')&&last(A2,'welcome').you")==0,'stanza chiusa: Luca rientra con il suo token')
    # BombPick: niente bombe nascoste
    pg.evaluate("roomLock(false);store.setup.mode='bomb';save();run('newGame');if(homeOn)showHome(false)");pg.wait_for_timeout(400)
    vb=pg.evaluate("roomSyncNow();last(A2,'view').v")
    ok(vb['mode']=='bomb' and all(x['state']=='free' for x in vb['board']) and 'bomb' not in json.dumps(vb['board']),'BombPick: nessuna bomba rivelata nella vista')
    # PC ricaricato: stessa stanza e posti
    pg.reload();pg.wait_for_timeout(800)
    ok(pg.evaluate("ROOM.open&&ROOM.code")==code and pg.evaluate("FAKE.peers.slice(-1)[0].id")=='topthink-'+code,'dopo ricarica la stanza si riapre con lo stesso codice')
    pg.evaluate("window.A3=mkConn('pa3');say(A3,{t:'hello',token:'tA'})")
    ok(pg.evaluate("last(A3,'welcome')&&last(A3,'welcome').you")==0,'dopo ricarica Luca rientra da solo')
    pg.evaluate("roomNewCode()");pg.wait_for_timeout(100)
    ok(pg.evaluate("ROOM.code")!=code and pg.evaluate("A3.closed"),'nuovo codice: tutti fuori')
    b.close()
print('errori JS:',errs)
print('TOTALE FAIL:',fails+len(errs))
sys.exit(1 if fails or errs else 0)
