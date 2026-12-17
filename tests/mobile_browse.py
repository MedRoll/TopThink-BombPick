# Sfoglia liste e regia su telefono, con i motori di Chrome (chromium), Safari (webkit) e Firefox
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
ENG=sys.argv[2].split(',') if len(sys.argv)>2 else ['chromium','webkit','firefox']
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    for en in ENG:
        try: b=getattr(p,en).launch()
        except Exception as e: print('SKIP',en,str(e)[:80]);continue
        for nm,vp in [('verticale',{'width':390,'height':844}),('orizzontale',{'width':844,'height':390})]:
            opts=dict(viewport=vp,has_touch=True)
            if en!='firefox': opts['is_mobile']=True
            ctx=b.new_context(**opts);ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
            pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.goto('file://'+F);pg.wait_for_timeout(1200)
            coarse=pg.evaluate("matchMedia('(pointer:coarse)').matches")
            t=f'{en} {nm}'
            ok(pg.evaluate("document.documentElement.scrollWidth")<=vp['width'],t+': pagina larga quanto lo schermo')
            pg.evaluate("showBrowse(true)");pg.wait_for_timeout(500)
            if coarse:
                ok(pg.evaluate("document.documentElement.classList.contains('br-fluid')"),t+': sfoglia liste in versione telefono')
                r=pg.evaluate("(()=>{const e=document.getElementById('browse').getBoundingClientRect();return [Math.round(e.width),Math.round(e.height)]})()")
                ok(r==[vp['width'],vp['height']],t+f': a tutto schermo {r}')
                fs=pg.evaluate("parseFloat(getComputedStyle(document.getElementById('br-q')).fontSize)")
                ok(fs>=16,t+f': ricerca con testo >=16px (niente zoom su iPhone) {fs}')
                pg.fill('#br-q','anime');pg.wait_for_timeout(400)
                ok(pg.locator('.br-card:not(.br-add)').count()>0,t+': la ricerca trova liste')
                pg.fill('#br-q','');pg.wait_for_timeout(300)
                pg.locator('.br-new').first.tap();pg.wait_for_timeout(400)
                ok(pg.locator('.br-ed textarea').first.is_visible(),t+': editor "Crea lista" visibile')
                pg.locator('.br-pmain input').first.fill('Prova '+en)
                pg.locator('.br-ed textarea').first.fill('Uno\nDue\nTre\nQuattro\nCinque')
                btn=pg.locator('.br-acts .br-b').first
                box=btn.bounding_box()
                ok(box and box['y']+box['height']<=vp['height']+1 and box['x']>=0,t+': pulsante Salva dentro lo schermo')
                btn.tap();pg.wait_for_timeout(500)
                ok(any(x['title']=='Prova '+en for x in pg.evaluate("store.themes")),t+': lista salvata')
                pg.evaluate("document.querySelector('.br-panel>.br-x').click()");pg.wait_for_timeout(300)
                pg.evaluate("document.querySelector('.br-x[data-bact]')&&document.querySelector('.br-x[data-bact]').click();showBrowse(false)");pg.wait_for_timeout(300)
            else:
                print('INFO',t,': puntatore non "coarse" in questa simulazione, salto la parte touch')
            pg.evaluate("if(homeOn)showHome(false);openRegia()");pg.wait_for_timeout(300)
            dw=pg.evaluate("document.getElementById('drawer').getBoundingClientRect().width")
            ok(dw<=vp['width']+1,t+f': regia dentro lo schermo ({round(dw)})')
            ok(not errs,t+': nessun errore JS '+str(errs[:2]))
        b.close()
print('TOTALE FAIL:',fails);sys.exit(1 if fails else 0)
