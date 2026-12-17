# Pulsante "Copia link per gli amici" nella sezione Telefoni
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
FAKE="""window.FAKE={peers:[]};window.Peer=class{constructor(id){this.id=id;this.h={};FAKE.peers.push(this);setTimeout(()=>this.h.open&&this.h.open(id),0)}on(e,f){this.h[e]=f}destroy(){}};
window.qrcode=function(){let d='';return {addData(x){d=x},make(){},createSvgTag(){return '<svg data-qr="'+d+'"></svg>'}}};
window.COPIED=null;const _ec=document.execCommand.bind(document);document.execCommand=function(c){if(c==='copy'){const a=document.activeElement;window.COPIED=a&&a.value;return true}return _ec.apply(document,arguments)};"""
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.add_init_script(FAKE)
    ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+F);pg.wait_for_timeout(500)
    pg.evaluate("store.setup.players=['Luca','Sara'];save();if(homeOn)showHome(false);openRegia()");pg.wait_for_timeout(200)
    pg.click('[data-acc="room"]');pg.wait_for_timeout(150)
    ok(pg.locator('[data-act="roomCopy"]').count()==0,'stanza chiusa: niente link da copiare')
    pg.click('[data-act="roomOpen"]');pg.wait_for_timeout(300)
    code=pg.evaluate("ROOM.code")
    ok(pg.locator('[data-act="roomCopy"]').count()==1,'stanza aperta: pulsante Copia link')
    pg.click('[data-act="roomCopy"]');pg.wait_for_timeout(300)
    c=pg.evaluate("COPIED")
    ok(c and c.endswith('/gioca.html#'+code),'copiato il link di gioca.html con il codice: '+str(c))
    ok('copiato' in pg.locator('[data-act="roomCopy"]').inner_text().lower(),'il pulsante conferma "Link copiato"')
    ok('blur' in (pg.locator('.roomcode').get_attribute('class') or ''),'il codice resta sfocato')
    b.close()
print('errori JS:',errs);print('TOTALE FAIL:',fails+len(errs));sys.exit(1 if fails or errs else 0)
