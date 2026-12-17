# Copertina automatica delle liste scritte a mano (Wikipedia simulata)
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
FAKE="""
window.WIKI_ASK=[];const _f=window.fetch;
window.fetch=async function(u,o){u=String(u);if(/wikipedia\\.org\\/w\\/api\\.php/.test(u)){
  const tt=decodeURIComponent((u.split('titles=')[1]||'').split('&')[0].replace(/\\+/g,' ')).split('|');WIKI_ASK.push(tt);
  const pages=tt.filter(t=>!t.startsWith('Nessuna')).map(t=>({title:t,thumbnail:{source:'https://img.test/'+encodeURIComponent(t)+'.jpg'}}));
  return new Response(JSON.stringify({query:{pages}}),{status:200,headers:{'Content-Type':'application/json'}})}
  return _f.apply(this,arguments)};
"""
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.add_init_script(FAKE)
    import base64
    PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==')
    ctx.route(lambda u:not u.startswith('file:'),lambda r:r.fulfill(status=200,content_type='image/png',body=PNG) if 'img.test' in r.request.url else r.abort())
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+F);pg.wait_for_timeout(600)
    pg.evaluate("""run('themeUpsert',{id:'hand1',title:'Più forti di One Piece',text:'Monkey D. Luffy,Rufy,One Piece\\nRoronoa Zoro,Zoro,One Piece\\nNami\\nSanji',quiet:true});
                 run('themeUpsert',{id:'hand2',title:'Nessunaimmagine',text:'Nessunaimmagine\\nNessunaimmagine2',quiet:true})""")
    pg.evaluate("if(homeOn)showHome(false);showBrowse(true);BR.tab='mine';brPaintGrid();document.getElementById('br-tabs').innerHTML=brTabsHTML()");pg.wait_for_timeout(800)
    t=pg.evaluate("themeById('hand1')")
    ok(t.get('cover','').startswith('https://img.test/One%20Piece'),'copertina presa dall’universo della lista: '+str(t.get('cover')))
    src=pg.locator('[data-bt="hand1"] img').get_attribute('src') or ''
    ok('One%20Piece' in src,'la scheda mostra la copertina')
    ok(not pg.evaluate("themeById('hand2').cover"),'lista senza immagini: nessuna copertina, resta l’icona')
    n=len(pg.evaluate("WIKI_ASK"))
    pg.evaluate("brPaintGrid()");pg.wait_for_timeout(300)
    ok(len(pg.evaluate("WIKI_ASK"))==n,'non la cerca di nuovo a ogni ridisegno')
    pg.click('[data-bt="hand1"]');pg.wait_for_timeout(300)
    ok('One%20Piece' in (pg.locator('.br-pside img').get_attribute('src') or ''),'il dettaglio mostra la copertina')
    pg.click('[data-bact="cnext"]');pg.wait_for_timeout(500)
    c2=pg.evaluate("themeById('hand1').cover")
    ok(c2 and 'One%20Piece' not in c2,'"Cambia immagine" ne prende un’altra: '+str(c2))
    pg.click('[data-bact="coff"]');pg.wait_for_timeout(300)
    ok(pg.evaluate("[themeById('hand1').cover,themeById('hand1').coverOff]")==['',True],'"Togli immagine" la toglie')
    pg.evaluate("brPaintGrid()");pg.wait_for_timeout(500)
    ok(not pg.evaluate("themeById('hand1').cover"),'tolta resta tolta (non la rimette da sola)')
    ok(pg.locator('[data-bact="cnext"]').inner_text().lower().find('metti')>=0,'pulsante "Metti un’immagine"')
    pg.click('[data-bact="cnext"]');pg.wait_for_timeout(400)
    ok(bool(pg.evaluate("themeById('hand1').cover")) and not pg.evaluate("themeById('hand1').coverOff"),'si può rimettere')
    pg.reload();pg.wait_for_timeout(600)
    ok(bool(pg.evaluate("themeById('hand1').cover")),'la copertina resta salvata dopo la ricarica')
    pg.evaluate("if(homeOn)showHome(false);showBrowse(false);openRegia()");pg.click('[data-tab="temi"]');pg.wait_for_timeout(300)
    ok(pg.locator('[data-csel-theme="hand1"] .lart img').count()==1,'anche nella scheda Liste della regia')
    b.close()
print('errori JS:',errs);print('TOTALE FAIL:',fails+len(errs));sys.exit(1 if fails or errs else 0)
