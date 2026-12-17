# 6 liste di base e partita da 6 round con queste liste, in ordine
import sys,json
from playwright.sync_api import sync_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/topthink-bombpick/index.html'
T=['Taglie più alte di One Piece','Pokémon più amati in Giappone','Migliori giochi di carte di sempre','Ragazze più belle su Twitch','Pokémon con più apparizioni ai Superquattro nella Kaizo','Migliori giochi da tavola']
fails=0
def ok(c,m):
    global fails
    print(('OK  ' if c else 'FAIL')+' '+m)
    if not c: fails+=1
def rounds(pg): return pg.evaluate("(()=>{const g=G();return {n:g.numRounds,t:g.themeIds.map(id=>themeById(id).title),cur:g.cur,first:R().title}})()")
with sync_playwright() as p:
    b=p.chromium.launch()
    # 1) prima apertura
    ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('file://'+F);pg.wait_for_timeout(800)
    r=rounds(pg)
    ok(r['n']==6 and r['t']==T and r['first']==T[0],'prima apertura: partita da 6 round con le 6 liste in ordine')
    op=pg.evaluate("parseEntries(themeById('seed-op-taglie').text)")
    ok([e['full'] for e in op][:3]==['Nico Robin','Charlotte Snack','Portgas D. Ace'] and op[0]['short']=='Robin' and op[0]['uni']=='One Piece','One Piece: ordine, nomi corti e universo')
    ok(pg.evaluate("themeById('seed-op-taglie').vals['Nico Robin']")=='930 milioni di Berry','One Piece: taglia mostrata alla rivelazione')
    ok(all(pg.evaluate(f"countChars(themeById('{i}').text)")==16 for i in ['seed-op-taglie','seed-poke-giappone','seed-giochi-carte','seed-twitch','seed-poke-kaizo','seed-giochi-tavola']),'16 nomi in ogni lista')
    ok(pg.evaluate("store.themes.some(t=>t.title==='Neutrale puro')"),'le liste di prima restano')
    ok(not errs,'nessun errore JS '+str(errs[:2]))
    ctx.close()
    # 2) chi ha già il gioco, partita non iniziata
    old={'themes':[{'id':'a1','title':'Vecchia','text':'\n'.join('N%d'%i for i in range(16)),'src':''}],'settings':{},'setup':{'players':['Luca','Sara','Marco','Giulia'],'numRounds':3,'themeIds':['a1','a1','a1']},'game':None}
    ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    ctx.add_init_script("if(!localStorage.getItem('x')){localStorage.setItem('x','1');localStorage.setItem('toptier.v1',%s)}"%json.dumps(json.dumps(old)))
    pg=ctx.new_page();pg.goto('file://'+F);pg.wait_for_timeout(800)
    r=rounds(pg)
    ok(r['n']==6 and r['t']==T,'già installato: partita preparata con le 6 liste')
    ok(pg.evaluate("G().players.map(p=>p.name).join()")=='Luca,Sara,Marco,Giulia','già installato: giocatori invariati')
    ok(pg.evaluate("store.themes.some(t=>t.title==='Vecchia')"),'già installato: le sue liste restano')
    pg.evaluate("run('themeDel','seed-twitch')");pg.reload();pg.wait_for_timeout(800)
    ok(not pg.evaluate("store.themes.some(t=>t.id==='seed-twitch')"),'una lista eliminata non ricompare alla ricarica')
    ctx.close()
    # 3) partita a metà: non si tocca
    ctx=b.new_context(viewport={'width':1920,'height':1080});ctx.route(lambda u:not u.startswith('file:'),lambda r:r.abort())
    pg=ctx.new_page();pg.goto('file://'+F);pg.wait_for_timeout(800)
    pg.evaluate("run('themeUpsert',{id:'a1',title:'Vecchia',text:Array.from({length:16},(_,i)=>'N'+i).join('\\n'),quiet:true});store.setup.numRounds=3;store.setup.themeIds=['a1','a1','a1'];store.settings.intro=false;save();startGame();G().intro=false;CMD.pick(R().board[0]);if(busy)cancelAnim();delete store.seed6;save()")
    pg.reload();pg.wait_for_timeout(2500)
    ok(pg.evaluate("R().title")=='Vecchia' and pg.evaluate("R().picks.length")==1,'partita a metà: resta com\u2019era')
    ok(pg.evaluate("store.setup.numRounds")==6 and pg.evaluate("store.setup.themeIds.length")==6,'partita a metà: la prossima Nuova partita usa le 6 liste')
    pg.evaluate("CMD.newGame()");pg.wait_for_timeout(300)
    ok(rounds(pg)['t']==T,'Nuova partita: 6 round con le liste nuove')
    ctx.close();b.close()
print('TOTALE FAIL:',fails);sys.exit(1 if fails else 0)
