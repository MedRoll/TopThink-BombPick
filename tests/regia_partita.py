# Scheda Partita riorganizzata: In onda / Prepara, Squadre con 📣 e 🔮, sezioni chiuse con riassunto
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1920,'height':1080})
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg.goto('file://'+F);pg.wait_for_timeout(500)
    pg.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];store.setup.mode='classic';store.setup.jolly=true;store.setup.callLast=true;store.setup.guessPos=true;store.settings.intro=false;save();run('newGame')");pg.wait_for_timeout(5500)
    pg.evaluate("if(homeOn)showHome(false);openRegia()");pg.wait_for_timeout(300)
    ok(pg.locator('[data-gsub="live"][aria-selected="true"]').count()==1,'partita in corso: si apre "In onda"')
    ok(pg.locator('#drawer [data-act="new"]').count()==0,'Nuova partita non è in vista')
    ok(pg.locator('[data-act="next"]').count()==0,'durante la scelta niente pulsante avanti')
    ok(pg.locator('.trow').count()==4,'Squadre: una riga per giocatore')
    pg.evaluate("(()=>{const r=R();while(r.picks.length<r.schedule.length){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})()");pg.wait_for_timeout(300)
    pg.evaluate("renderRegia()")
    q=pg.evaluate("R().picks.find(x=>x.pi===2)")
    pg.click(f'[data-tsel="2:{q["ci"]}"]');pg.wait_for_timeout(150)
    ok(pg.locator('.tmenu').count()==1,'tocco un nome: si apre il menu')
    pg.click('[data-act="tcall"]');pg.wait_for_timeout(150)
    ok(pg.evaluate("R().calls[2]")==q['ci'],'📣 chiamata dalla regia')
    pg.click(f'[data-tsel="2:{q["ci"]}"]');pg.click('[data-tpos="4"]');pg.wait_for_timeout(150)
    ok(pg.evaluate("JSON.stringify(R().guesses[2])")=='{"ci":%d,"pos":4}'%q['ci'],'🔮 posizione dalla regia')
    ok('🔮4' in pg.locator('.trow').nth(2).inner_text().replace(' ',''),'la regia vede il numero della previsione')
    pg.click('[data-act="livemenu"]');pg.wait_for_timeout(100)
    ok(pg.locator('.livemenu [data-act="new"]').count()==1,'⋯ mostra Nuova partita')
    ok('svela la classifica' in pg.locator('[data-act="next"]').inner_text().lower(),'pulsante principale: Svela la classifica')
    pg.click('[data-act="next"]');pg.wait_for_timeout(300)
    ok(pg.evaluate("G().phase")=='reveal','il pulsante fa partire la rivelazione')
    pg.click('[data-gsub="prep"]');pg.wait_for_timeout(150)
    ok(pg.locator('.acc').count()==5 and pg.locator('.accb').count()==0,'Prepara: 5 sezioni chiuse')
    ok('4' in pg.locator('[data-acc="players"] .accsum').inner_text(),'riassunto giocatori')
    pg.click('[data-acc="players"]');pg.wait_for_timeout(150)
    ok(pg.locator('[data-act="add"]').count()==1,'aperta: si modificano i giocatori')
    pg.click('[data-acc="players"]');pg.wait_for_timeout(150)
    ok(pg.locator('[data-act="add"]').count()==0,'richiusa')
    # regia separata
    with pg.expect_popup() as pi: pg.evaluate("closeRegia();openPopout()")
    rg=pi.value;rg.on('pageerror',lambda e:errs.append('R:'+str(e)));rg.wait_for_timeout(900)
    ok(rg.locator('[data-gsub]').count()==2,'regia separata: sotto-schede presenti')
    rg.click('[data-gsub="live"]');rg.wait_for_timeout(200)
    ok(rg.locator('.trow').count()==4,'regia separata: Squadre')
    rg.click('[data-act="undo"]');rg.wait_for_timeout(400)
    ok(pg.evaluate("G().phase")=='draft','regia separata: Annulla funziona')
    b.close()
print('errori JS:',errs);print('TOTALE FAIL:',fails+len(errs));sys.exit(1 if fails or errs else 0)
