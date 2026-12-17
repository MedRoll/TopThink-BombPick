# Chiamata "Ultimo!" e Indovina la posizione: spente di base, si accendono dalle Regole (anche a partita in corso)
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1920,'height':1080});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg.goto('file://'+F);pg.wait_for_timeout(600)
    ok(pg.evaluate("!store.setup.callLast&&!store.setup.guessPos"),'prima apertura: entrambe spente')
    pg.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];store.setup.mode='classic';store.settings.intro=false;save();run('newGame')");pg.wait_for_timeout(5500)
    pg.evaluate("(()=>{const r=R();while(r.picks.length<r.schedule.length){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})();if(homeOn)showHome(false)");pg.wait_for_timeout(300)
    ok(pg.locator('[data-callpick]').count()==0 and pg.locator('[data-gopen]').count()==0,'spente: niente chiamata né 🔮 sul tabellone')
    ok('chiamate' not in pg.locator('.status').inner_text().lower() and 'previsioni' not in pg.locator('.status').inner_text().lower(),'spente: la scritta in alto dice solo Squadre complete')
    q=pg.evaluate("R().picks[0]")
    pg.evaluate(f"CMD.setCall({q['pi']},{q['ci']});CMD.setGuess({q['pi']},{q['ci']},3)")
    ok(not any(pg.evaluate("R().calls||[]")) and not any(pg.evaluate("R().guesses||[]")),'spente: i comandi non fanno nulla')
    v=pg.evaluate("phoneView(0)")
    ok(v['rules']=={'callLast':False,'guessPos':False} and not v['canCall'] and not v['canGuess'],'spente: il telefono non le mostra')
    ok(pg.locator('.ctalow').count()==0 and pg.locator('.cta').count()==1,'spente: "Svela la classifica" resta al centro come prima')
    pg.evaluate("openRegia()");pg.click('[data-tab="opzioni"]');pg.click('[data-osub="regole"]');pg.wait_for_timeout(200)
    ok(pg.locator('#callLast').count()==1 and not pg.locator('#callLast').is_checked() and pg.locator('#guessPos').count()==1 and not pg.locator('#guessPos').is_checked(),'Regole: due caselle, spente')
    pg.check('#callLast');pg.wait_for_timeout(200)
    pg.evaluate("closeRegia()");pg.wait_for_timeout(200)
    ok(pg.locator('[data-callpick]').count()>0 and pg.locator('[data-gopen]').count()==0,'accesa la chiamata a partita in corso: nomi cliccabili, 🔮 ancora spenta')
    pg.evaluate("openRegia()");pg.click('[data-tab="opzioni"]');pg.click('[data-osub="regole"]');pg.check('#guessPos');pg.evaluate("closeRegia()");pg.wait_for_timeout(200)
    ok(pg.locator('[data-gopen]').count()>0,'accesa la previsione: compare 🔮')
    ok(pg.evaluate("store.setup.callLast&&store.setup.guessPos"),'restano accese per le prossime partite')
    pg.evaluate("openRegia()");pg.click('[data-tab="opzioni"]');pg.click('[data-osub="regole"]');pg.uncheck('#callLast');pg.uncheck('#guessPos');pg.evaluate("closeRegia()");pg.wait_for_timeout(200)
    ok(pg.locator('[data-callpick]').count()==0 and pg.locator('[data-gopen]').count()==0,'rispente: spariscono di nuovo')
    b.close()
print('errori JS:',errs);print('TOTALE FAIL:',fails+len(errs));sys.exit(1 if fails or errs else 0)
