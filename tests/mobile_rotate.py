# Telefono: verticale -> orizzontale -> verticale non deve rimpicciolire la pagina (gioco, sfoglia liste, regia)
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
P={'width':390,'height':844};L={'width':844,'height':390}
with sync_playwright() as p:
    b=p.chromium.launch()
    for scen in ['iniziale','partita','sfoglia','regia']:
        ctx=b.new_context(viewport=P,is_mobile=True,has_touch=True);ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
        pg=ctx.new_page();pg.goto('file://'+F);pg.wait_for_timeout(1000)
        if scen=='partita':pg.evaluate("store.settings.intro=false;save();run('newGame')");pg.wait_for_timeout(5000);pg.evaluate("if(homeOn)showHome(false)")
        if scen=='sfoglia':pg.evaluate("showBrowse(true)")
        if scen=='regia':pg.evaluate("openRegia()")
        pg.wait_for_timeout(300)
        for k in range(5):
            pg.set_viewport_size(L);pg.wait_for_timeout(400);pg.set_viewport_size(P);pg.wait_for_timeout(900)
        v=pg.evaluate("[innerWidth,visualViewport.scale,document.documentElement.scrollWidth]")
        ok(v[0]==390 and abs(v[1]-1)<0.01 and v[2]<=390,f'{scen}: dopo 5 rotazioni la pagina è ancora larga 390 e senza zoom {v}')
        bd=pg.evaluate("(()=>{const b=document.body.getBoundingClientRect(),h=document.documentElement;document.body.scrollLeft=300;return [Math.round(b.width),Math.round(b.height),h.scrollWidth,h.scrollHeight,document.body.scrollLeft]})()")
        ok(bd==[390,844,390,844,0],f'{scen}: sfondo grande quanto lo schermo e niente da scorrere {bd}')
        if scen in('iniziale','partita'):
            r=pg.evaluate("(()=>{const s=document.getElementById('stage').getBoundingClientRect();return [Math.round(s.left),Math.round(s.width)]})()")
            ok(r==[0,390],f'{scen}: il gioco occupa tutta la larghezza {r}')
        ctx.close()
    b.close()
print('TOTALE FAIL:',fails);sys.exit(1 if fails else 0)
