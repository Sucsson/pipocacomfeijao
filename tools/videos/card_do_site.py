"""Fotografa cards do acervo pelo PRÓPRIO site (modo escuro, card reorganizado de 29/12/2026, 21:50), para usar nos vídeos.
uso: python3 card_do_site.py catalogo.json pasta_saida      (catalogo.json: saída de linhaCatalogo, ver /docs/videos-instagram.md)
Mistério: título coberto pelo ingresso "???" e, quando a curiosidade entrega o filme, card sem ela (sinopse maior, regra do site)."""
import asyncio, functools, http.server, json, os, socketserver, sys, threading
from playwright.async_api import async_playwright
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = {  # vídeo: (filme, mistério?, esconde a curiosidade?)
 '1': ('Reality (2012)', 0, 0), '2': ('Alquimia das Almas (2022)', 1, 1), '3': ('Coherence (2013)', 1, 0), '4': ('Berberian Sound Studio (2012)', 0, 0),
 '5': ('Vidas em Jogo (The Game, 1997)', 1, 1), '6': ('Tokyo Sonata (2008)', 0, 0), '8': ('A Vida em Preto e Branco (Pleasantville, 1998)', 1, 1), '7': ('100', 0, 0), '9': ('A Onda (2008)', 0, 0), '10': ('Mais Estranho que a Ficção (2006)', 1, 1),
 '11': ('Toni Erdmann (2016)', 1, 0)}   # vídeo 11: o catálogo entra com a sinopse sem o nome do filme   # 7 = card trancado do 100 Years (fora do acervo), mesma medida
CUR = {  # "Você sabia?" dos filmes em mistério: fato conferido que não entrega o título (29/12/2026)
 '2': 'O roteiro foi escrito a quatro mãos, por duas irmãs.',
 '10': 'Os personagens têm sobrenomes de matemáticos, cientistas e artistas famosos.',
 '11': 'A diretora se inspirou no próprio pai, que pregava peças com uma dentadura falsa.',
 '5': 'O roteiro foi vendido em 1991 e levou seis anos para chegar às telas.',
 '7': 'Mil convidados ganharam ingressos de metal para deixar de herança aos descendentes.',
 '9': 'Na Alemanha, mais de dois milhões de pessoas foram ao cinema para ver este filme.',
 '8': 'Quase todas as imagens foram tratadas digitalmente, para a cor surgir aos poucos. Na época, isso era raro em Hollywood.'}
CSS = '''*,*::before,*::after{animation:none!important;transition:none!important}
.tkmist{display:inline-block;position:relative;padding:3px 24px;margin:-4px 0 -3px;background:#f0c43c;color:#1a120e;font:800 22px/1.2 "Barlow Condensed",Barlow,sans-serif;letter-spacing:3px;border-radius:7px;
-webkit-mask:radial-gradient(circle 7px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 7px at 100% 50%,#0000 98%,#000) right/51% 100% no-repeat}'''
async def main(cat, out):
    D = json.load(open(cat)); os.makedirs(out, exist_ok=True)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=os.path.join(RAIZ, 'public'))); threading.Thread(target=s.serve_forever, daemon=True).start()
    U = f'http://127.0.0.1:{s.server_address[1]}/'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 412, 'height': 900}, device_scale_factor=3, color_scheme='dark', reduced_motion='reduce')
        async def rota(r):
            u = r.request.url
            if '/api/' in u: return await r.fulfill(status=404, content_type='application/json', body='{}')
            if '/app.js' in u: return await r.fulfill(content_type='text/javascript', body=open(os.path.join(RAIZ, 'public/app.js')).read() + ';window.__x=(c)=>eval(c);')   # app.js é módulo: só aqui abre as funções dele
            return await (r.continue_() if u.startswith(U) else r.abort())
        await pg.route('**/*', rota); await pg.add_init_script("try{localStorage.setItem('pcf:tema','dark')}catch(e){}"); await pg.goto(U); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(1500)
        ev = lambda f, a: pg.evaluate('([f,a])=>window.__x("("+f+")")(a)', [f, a])
        r = await ev('''async (cat) => { document.documentElement.style.colorScheme='dark'; SESSION={access_token:'x',user:{id:'v',email:'v@v'}}; ME={loggedIn:true,active:true,admin:false}; D=cat;
          NB=await fetch('/nomes-br.json').then(r=>r.json()); try{initFilters()}catch(e){} setMode(); render(); await document.fonts.ready; ACV=''; acervoAltura(true);
          await new Promise(r=>setTimeout(r,800)); const li=list.querySelector(':scope>ul>li'); return [list.style.cssText, li&&li.getBoundingClientRect().width, li&&li.getBoundingClientRect().height, document.documentElement.dataset.theme||'']; }''', D)
        print(r)
        for n, (t, m, x) in F.items():
            if os.environ.get('SO', n) != n: continue
            await ev('''([t,m,x,q0])=>{ const sete=t==='100', d=D.find(q=>q[0]===(sete?'Coherence (2013)':t)).slice(); if(x){d[19]='.';d[27]=q0;if(d[20])d[20]={...d[20],cu:'',di:''};}
              const u=list.querySelector(':scope>ul'); u.innerHTML=item(d,true); const li=u.firstElementChild; li.style.contentVisibility='visible';
              if(m){ const T=li.querySelector('.t'); T.innerHTML='<span class="tkmist">???</span>'; const o=li.querySelector('.tor'); if(o)o.remove(); const v=li.querySelector('.gfr>.nvd'); if(v){const z=document.createElement('span'); z.className='selos'; v.replaceWith(); z.append(v); li.querySelector('.gfr').append(z);} }
              if(sete){ const S=(q,h)=>{const e=li.querySelector(q); if(e) e.innerHTML=h; return e}; const T=li.querySelector('.t'); T.innerHTML=T.innerHTML.replace(/Coer[^<(]*|Coherence ?/,'100 Anos ').replace('2013','2115'); const o=li.querySelector('.tor'); if(o)o.remove(); S('.fwhy','Trancado até 2115'); S('.fic','<rect class="fl" x="14" y="28" width="36" height="28" rx="5"/><rect class="ln" x="14" y="28" width="36" height="28" rx="5"/><path class="ln" d="M22 28v-8a10 10 0 0 1 20 0v8M32 40v7"/>'); S('.gn b','?'); li.querySelectorAll('.gb i').forEach(i=>i.className=''); S('.sy','Sinopse trancada junto no cofre.'); S('.m','Robert Rodriguez · Título original: 100 Years'); const L=li.querySelector('.lit'); if(L)L.innerHTML=L.querySelector('.tag').outerHTML+q0; }
              document.querySelectorAll('body *').forEach(e=>{ if(!li.contains(e)&&!e.contains(li)&&(getComputedStyle(e).position==='fixed'||e.matches('header,#bar,dialog'))) e.style.setProperty('opacity','0','important'); }); }''', [t, m, x, CUR.get(n, '')])
            await pg.wait_for_timeout(250); L = pg.locator('#list>ul>li').first; await L.scroll_into_view_if_needed()
            K = pg.locator('.tkmist'); await L.screenshot(path=f'{out}/{n}.png'); q = await L.bounding_box(); k = await K.bounding_box() if m else None; k and print('ingresso ??? em px 3x:', [round(3 * v) for v in (k['x'] - q['x'], k['y'] - q['y'], k['x'] - q['x'] + k['width'], k['y'] - q['y'] + k['height'])]); print(n, await L.bounding_box(), (await L.inner_text()).replace('\n', ' | ')[:260])
        await b.close()
asyncio.run(main(*sys.argv[1:3]))
