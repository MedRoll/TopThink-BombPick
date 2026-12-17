# Task 3: telefono (gioca.html) + PC con finto PeerJS, servito su localhost
import sys,subprocess,time,os
from playwright.sync_api import sync_playwright
ROOT='/home/claude/topthink-bombpick';PORT=8766
srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
FAKE=open(ROOT+'/tests/fakepeer.js').read()
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
try:
  with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.add_init_script(FAKE)
    ctx.route(lambda u:'localhost' not in u,lambda r:r.abort())
    pc=ctx.new_page();errs=[];pc.on('pageerror',lambda e:errs.append('PC:'+str(e)))
    pc.goto(f'http://localhost:{PORT}/index.html');pc.wait_for_timeout(600)
    pc.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];store.setup.mode='classic';store.setup.guessPos=true;store.setup.callLast=true;store.settings.intro=false;save();run('newGame');if(homeOn)showHome(false);roomOpen()");pc.wait_for_timeout(300)
    code=pc.evaluate("ROOM.code")
    ph=ctx.new_page();ph.set_viewport_size({'width':390,'height':844});ph.on('pageerror',lambda e:errs.append('TEL:'+str(e)))
    ph.goto(f'http://localhost:{PORT}/gioca.html#{code}');ph.wait_for_timeout(900)
    ok(ph.locator('[data-seat]').count()==4,'il telefono vede i 4 giocatori')
    ph.click('[data-seat="1"]');ph.wait_for_timeout(500)
    ok(pc.evaluate("[...ROOM.peers.values()].some(x=>x.pi===1)"),'Sara è collegata dal telefono')
    ph.screenshot(path='/tmp/ph1.png')
    # il PC sceglie per gli altri finché tocca a Sara
    pc.evaluate("(()=>{const g=G(),r=R();while(curPicker(g,r)!==1){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})()");pc.wait_for_timeout(500)
    ok(ph.locator('.me-turn').count()==1,'sul telefono: Tocca a te')
    free=ph.locator('[data-s].free').first;s=int(free.get_attribute('data-s'))
    free.click();ph.wait_for_timeout(500)
    ok(pc.evaluate(f"(()=>{{const q=R().picks.slice(-1)[0];return q.pi===1&&q.ci===R().board[{s}]}})()"),'la casella toccata è la scelta di Sara sul PC')
    ph.screenshot(path='/tmp/ph2.png')
    ok(ph.locator('[data-call]').count()==0,'durante la scelta il telefono non mostra la chiamata')
    # fine scelta: chiamata e previsione
    pc.evaluate("(()=>{const r=R();while(r.picks.length<r.schedule.length){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})()");pc.wait_for_timeout(500)
    ph.click('[data-call="%d"]'%s);ph.wait_for_timeout(400)
    ok(pc.evaluate(f"(R().calls||[])[1]===R().board[{s}]"),'chiamata Ultimo! dal telefono a squadre complete')
    ok(ph.locator('#g-sel').count()==1,'sul telefono compare Indovina la posizione')
    ph.select_option('#g-sel',str(s));ph.fill('#g-pos','4');ph.click('#g-send');ph.wait_for_timeout(400)
    ok(pc.evaluate(f"JSON.stringify((R().guesses||[])[1])")=='{"ci":%d,"pos":4}'%pc.evaluate(f"R().board[{s}]"),'previsione segreta inviata dal telefono')
    ph.screenshot(path='/tmp/ph3.png')
    # il PC ricarica: il telefono rientra da solo
    pc.reload();pc.wait_for_timeout(17000)
    ok(pc.evaluate("[...ROOM.peers.values()].some(x=>x.pi===1)"),'dopo ricarica del PC Sara rientra da sola')
    # stanza chiusa: telefono nuovo
    pc.evaluate("roomLock(true)");ctx2=b.new_context();ctx2.add_init_script(FAKE);ctx2.route(lambda u:'localhost' not in u,lambda r:r.abort())
    ph2=ctx2.new_page();ph2.goto(f'http://localhost:{PORT}/gioca.html#{code}');ph2.wait_for_timeout(900)
    # contesti diversi non condividono BroadcastChannel: il telefono nuovo va aperto nello stesso contesto con un token diverso
    ph3=ctx.new_page();ph3.add_init_script("localStorage.setItem('tt-phone-token','nuovo-'+Math.random())")
    ph3.goto(f'http://localhost:{PORT}/gioca.html#{code}');ph3.wait_for_timeout(900)
    ok('chiusa' in ph3.locator('body').inner_text().lower(),'stanza chiusa: il telefono nuovo vede il messaggio')
    # codice sbagliato
    ph4=ctx.new_page();ph4.goto(f'http://localhost:{PORT}/gioca.html#ZZZZZZ');ph4.wait_for_timeout(1500)
    ok('non trovata' in ph4.locator('body').inner_text().lower(),'codice sbagliato: stanza non trovata')
    b.close()
    print('errori JS:',errs);fails+=len(errs)
finally:
    srv.terminate()
print('TOTALE FAIL:',fails);sys.exit(1 if fails else 0)
