# Chiamata "Ultimo!": sempre disponibile, solo a squadre complete e prima di svelare; si fa ricliccando il nome sul tabellone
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
    pg.evaluate("store.setup.players=['Luca','Sara','Marco','Giulia'];store.setup.mode='classic';store.setup.callLast=false;store.settings.intro=false;save();run('newGame');if(homeOn)showHome(false)");pg.wait_for_timeout(300)
    pg.evaluate("openRegia&&openRegia()");pg.wait_for_timeout(200)
    ok(pg.locator('#callLast').count()==0,'nessuna casella "Chiamata" nelle impostazioni')
    pg.evaluate("closeRegia&&closeRegia()")
    first=pg.evaluate("(()=>{const r=R();const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim();return i})()")
    pg.evaluate("CMD.setCall(R().picks[0].pi,R().picks[0].ci)")
    ok(not any(pg.evaluate("R().calls||[]")),'durante la scelta non si chiama')
    ok(pg.locator('[data-callpick]').count()==0,'durante la scelta i nomi presi non sono cliccabili per la chiamata')
    pg.evaluate("(()=>{const r=R();while(r.picks.length<r.schedule.length){const i=r.chars.findIndex((c,i)=>!r.picks.some(p=>p.ci===i));CMD.pick(i);if(busy)cancelAnim()}})();if(homeOn)showHome(false)");pg.wait_for_timeout(400)
    ok('chiamate' in pg.locator('.status').inner_text().lower(),'stato: chiamate aperte')
    n=pg.locator('[data-callpick]').count()
    ok(n==pg.evaluate("R().picks.length"),'a squadre complete tutti i nomi presi si ricliccano: '+str(n))
    q=pg.evaluate("R().picks[0]")
    pg.locator(f'[data-callpick][data-ci="{q["ci"]}"]').click();pg.wait_for_timeout(200)
    ok(pg.evaluate(f"R().calls[{q['pi']}]")==q['ci'],'clic sul nome: chiamata per chi lo ha preso')
    ok('Ultimo?' in pg.locator('.team').nth(q['pi']).inner_text() or pg.locator('.team .cl').count()==1,'segnata nel riquadro del giocatore')
    q2=pg.evaluate(f"R().picks.filter(x=>x.pi==={q['pi']})[1]")
    pg.locator(f'[data-callpick][data-ci="{q2["ci"]}"]').click();pg.wait_for_timeout(200)
    ok(pg.evaluate(f"R().calls[{q['pi']}]")==q2['ci'],'clic su un altro suo nome: la chiamata si sposta')
    pg.locator(f'[data-callpick][data-ci="{q2["ci"]}"]').click();pg.wait_for_timeout(200)
    ok(pg.evaluate(f"R().calls[{q['pi']}]") is None,'riclic sullo stesso nome: chiamata tolta')
    pg.locator(f'[data-callpick][data-ci="{q2["ci"]}"]').click();pg.wait_for_timeout(200)
    pg.evaluate("advance();if(busy)cancelAnim()");pg.wait_for_timeout(300)
    pg.evaluate(f"CMD.setCall({q['pi']},null)")
    ok(pg.evaluate(f"R().calls[{q['pi']}]")==q2['ci'] and pg.locator('[data-callpick]').count()==0,'dopo l\'inizio della rivelazione non si cambia più')
    b.close()
print('errori JS:',errs)
print('TOTALE FAIL:',fails+len(errs))
sys.exit(1 if fails or errs else 0)
