# Task 2: sezione Telefoni in regia, codice e QR oscurati
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
FAKE="""window.FAKE={peers:[]};window.Peer=class{constructor(id){this.id=id;this.h={};FAKE.peers.push(this);setTimeout(()=>this.h.open&&this.h.open(id),0)}on(e,f){this.h[e]=f}destroy(){}};
window.qrcode=function(){let d='';return {addData(x){d=x},make(){},createSvgTag(){return '<svg data-qr="'+d+'"></svg>'},createDataURL(){return 'data:image/gif;base64,R0lGODlhAQABAAAAACw='}}};"""
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.add_init_script(FAKE)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg.goto('file://'+F);pg.wait_for_timeout(500)
    pg.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];save();if(homeOn)showHome(false);openRegia()");pg.wait_for_timeout(200)
    pg.click('[data-acc="room"]');pg.wait_for_timeout(200)
    ok(pg.locator('[data-act="roomOpen"]').count()==1,'pulsante per aprire la stanza')
    pg.click('[data-act="roomOpen"]');pg.wait_for_timeout(300)
    code=pg.evaluate("ROOM.code")
    box=pg.locator('.roomcode')
    ok(box.count()==1 and code in box.inner_text(),'codice presente in regia')
    ok('blur' in (box.get_attribute('class') or ''),'codice sfocato di default')
    ok(pg.locator('.roomqr.blur').count()==1,'QR sfocato di default')
    ok(pg.locator('#roomqr:not([hidden])').count()==0,'nessun QR sullo schermo di gioco')
    pg.click('.roomcode');pg.wait_for_timeout(100)
    ok('blur' not in (pg.locator('.roomcode').get_attribute('class') or ''),'clic: codice visibile')
    ok(pg.evaluate("roomPeekUntil-Date.now()")>13000,'si ri-sfoca dopo 15 secondi')
    ok(pg.locator('.roomqr svg[data-qr$="gioca.html#%s"]'%code).count()==1,'QR punta a gioca.html#codice')
    pg.check('#room-stage');pg.wait_for_timeout(200)
    ok(pg.locator('#roomqr:not([hidden]) .rq').count()==1,'QR sullo schermo solo con l\'opzione attiva')
    pg.uncheck('#room-stage');pg.wait_for_timeout(200)
    ok(pg.locator('#roomqr:not([hidden])').count()==0,'QR tolto dallo schermo')
    pg.check('#room-lock');pg.wait_for_timeout(100)
    ok(pg.evaluate("ROOM.locked"),'chiudi gli ingressi')
    ok(pg.locator('.roomp').count()==4,'elenco dei 4 giocatori con stato')
    # regia separata riceve lo stato della stanza
    with pg.expect_popup() as pi: pg.evaluate("closeRegia();openPopout()")
    rg=pi.value;rg.on('pageerror',lambda e:errs.append('R:'+str(e)));rg.wait_for_timeout(900)
    if rg.locator('.roomcode').count()==0: rg.click('[data-acc="room"]');rg.wait_for_timeout(300)
    ok(rg.locator('.roomcode').count()==1 and code in rg.locator('.roomcode').inner_text(),'regia separata: codice presente')
    rg.click('[data-act="roomClose"]');rg.wait_for_timeout(400)
    ok(not pg.evaluate("ROOM.open"),'chiusa dalla regia separata')
    b.close()
print('errori JS:',errs);print('TOTALE FAIL:',fails+len(errs));sys.exit(1 if fails or errs else 0)
