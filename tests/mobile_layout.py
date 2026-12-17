# Il gioco principale su telefono: la pagina non si allarga oltre lo schermo
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch()
    for nm,vp in [('verticale',{'width':390,'height':844}),('orizzontale',{'width':844,'height':390})]:
        ctx=b.new_context(viewport=vp,is_mobile=True,has_touch=True);ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
        pg=ctx.new_page();pg.goto('file://'+F);pg.wait_for_timeout(1200)
        w=pg.evaluate("[innerWidth,document.documentElement.scrollWidth]")
        ok(w==[vp['width'],vp['width']],f'{nm}: larghezza pagina = schermo {w}')
        st=pg.evaluate("(()=>{const r=document.getElementById('home').getBoundingClientRect();return [r.left>=-1,r.right<=innerWidth+1]})()")
        ok(all(st),f'{nm}: schermata iniziale dentro lo schermo')
        rot=pg.evaluate("!document.getElementById('rotate').hidden")
        ok(rot==(nm=='verticale'),f'{nm}: avviso "gira il telefono" {"visibile" if rot else "nascosto"}')
    b.close()
print('TOTALE FAIL:',fails);sys.exit(1 if fails else 0)
