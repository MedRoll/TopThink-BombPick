# Indovina la posizione: sempre disponibile, dal tabellone a squadre complete (pulsante 🔮 sul nome e griglia di posizioni)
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
    pg.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];store.setup.mode='classic';store.setup.guessPos=true;store.setup.callLast=true;store.settings.intro=false;save();run('newGame')");pg.wait_for_timeout(6000)
    pg.evaluate("(()=>{const r=R();const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()})()")
    pg.evaluate("CMD.setGuess(R().picks[0].pi,R().picks[0].ci,3)")
    ok(not any(pg.evaluate("R().guesses||[]")),'durante la scelta niente previsioni')
    ok(pg.locator('[data-gopen]').count()==0,'durante la scelta nessun pulsante 🔮')
    pg.evaluate("(()=>{const r=R();while(r.picks.length<r.schedule.length){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})();if(homeOn)showHome(false)");pg.wait_for_timeout(400)
    ok(pg.locator('[data-gopen]').count()==pg.evaluate("R().picks.length"),'a squadre complete ogni nome preso ha il pulsante 🔮')
    q=pg.evaluate("R().picks[0]");L=pg.evaluate("R().chars.length")
    pg.locator(f'[data-gopen="{q["ci"]}"]').click();pg.wait_for_timeout(300)
    ok(pg.locator('.gpick').count()==1 and pg.locator('[data-gpos]').count()==L,'si apre la griglia con tutte le posizioni: '+str(L))
    ok(pg.evaluate(f"(R().calls||[])[{q['pi']}]") is None,'aprire 🔮 non fa la chiamata')
    pg.locator('[data-gpos="5"]').click();pg.wait_for_timeout(300)
    ok(pg.evaluate(f"JSON.stringify(R().guesses[{q['pi']}])")=='{"ci":%d,"pos":5}'%q['ci'],'posizione 5 salvata per chi ha preso il nome')
    ok(pg.locator('.gpick').count()==0,'la griglia si chiude dopo la scelta')
    ok(pg.locator('.team .gs').count()==1 and '5' not in pg.locator('.team .gs').inner_text(),'nel riquadro del giocatore c\'è 🔮 senza numero')
    q2=pg.evaluate(f"R().picks.filter(x=>x.pi==={q['pi']})[1]")
    pg.locator(f'[data-gopen="{q2["ci"]}"]').click();pg.wait_for_timeout(200)
    pg.locator('[data-gpos="2"]').click();pg.wait_for_timeout(200)
    ok(pg.evaluate(f"R().guesses[{q['pi']}].ci")==q2['ci'],'una previsione a testa: la nuova sostituisce la vecchia')
    pg.locator(f'[data-gopen="{q2["ci"]}"]').click();pg.wait_for_timeout(200)
    pg.locator('[data-gclear]').click();pg.wait_for_timeout(200)
    ok(pg.evaluate(f"R().guesses[{q['pi']}]") is None,'"Togli" cancella la previsione')
    pg.locator(f'[data-gopen="{q2["ci"]}"]').click();pg.wait_for_timeout(200)
    pg.keyboard.press('Escape');pg.wait_for_timeout(200)
    ok(pg.locator('.gpick').count()==0 and not pg.evaluate("regiaOpen"),'Esc chiude la griglia (senza aprire la regia)')
    b.close()
print('errori JS:',errs)
print('TOTALE FAIL:',fails+len(errs))
sys.exit(1 if fails or errs else 0)
