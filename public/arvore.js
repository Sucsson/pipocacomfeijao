// 02/01/2027 (André): A Árvore das Descobertas, na área do assinante (#arvore e #arvore/<vídeo>). Carregada só quando alguém abre a seção.
// Os dados vêm de /api/arvore (só assinante). Os cards são os do próprio acervo (item(), em app.js). Desenho: docs/arvore-das-descobertas.md.
const CSS = `
html.amode{overflow:hidden}html.amode :is(.chatfab,.chathide,.chatshow,.totop){display:none!important}
#arv{position:fixed;inset:0;z-index:900;overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;color-scheme:dark;background:#120e0b;color:#f6ead2;font:16px/1.45 Inter,system-ui,sans-serif;-webkit-overflow-scrolling:touch}
#arv *{box-sizing:border-box}#arv :is(h2,h3,p){margin:0;color:inherit}#arv button{font:inherit;color:inherit;cursor:pointer}#arv :is(button,a):focus-visible{outline:3px solid #fff;outline-offset:3px}
.av-top{position:sticky;top:0;z-index:9}.av-pel{height:13px;background:repeating-linear-gradient(90deg,#f6ead2 0 10px,#0000 10px 23px) 6px 50%/100% 7px no-repeat #0b0706}
.av-fx{display:flex;align-items:center;gap:6px;height:52px;padding:0 14px;background:linear-gradient(#3f5524,#24331a);border-bottom:2px solid #f2c038}.av-fx img{width:50px;height:50px;align-self:flex-end;margin-left:-4px}
.av-fx p{font:italic 800 clamp(21px,6vw,28px)/1 var(--cond)!important;text-transform:uppercase;white-space:nowrap;text-shadow:0 1px 4px #0008}.av-fx i{color:#f2c038}.av-fx p svg{width:.82em;height:.82em;vertical-align:-.08em}
.av-bt{margin-left:auto;border:1.5px solid #f6ead299;border-radius:22px;background:none;padding:9px 15px;min-height:40px;font-size:15px!important;line-height:1!important;white-space:nowrap}
.av-cab{text-align:center;padding:24px 18px 0;position:relative;z-index:3}#arv .av-cab h2{font:800 clamp(40px,11.4vw,70px)/.94 var(--cond);letter-spacing:0;text-transform:uppercase;text-wrap:balance}.av-cab p{color:#e6d9bd;font-size:clamp(15.5px,4.1vw,18px);margin-top:10px!important;text-wrap:balance}.av-cab p b{color:#f2c038}
.av-pal{position:relative;max-width:1320px;margin:6px auto 0}.av-pal>svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.av-pal:before{content:"";position:absolute;inset:-60px 0 -60px;background:radial-gradient(50% 46% at 50% 44%,#3d4a1f66,#2a2a1230 60%,#0000)}
.av-nd{position:absolute;z-index:2;transform:translate(-50%,0);width:var(--w);text-align:center;background:none;border:0;padding:0}.av-fr{display:block;position:relative;width:var(--d);height:var(--d);margin:auto}.av-fr:before{content:"";position:absolute;inset:-9px;border-radius:50%;background:radial-gradient(#f2c03855,#f2c03800 70%)}
.av-fr b{position:absolute;inset:0;border-radius:50%;border:3px solid #f2c038;background-color:#241d10;box-shadow:inset 0 -8px 18px #0008,0 6px 18px #000a;transition:transform .2s}.av-nd:hover .av-fr b,.av-nd:focus-visible .av-fr b{transform:scale(1.07)}
.av-tt{display:block;font:800 clamp(15px,3.95vw,20px)/1.04 var(--cond);margin-top:9px;text-wrap:balance;text-shadow:0 0 6px #120e0b,0 0 6px #120e0b,0 0 10px #120e0b,0 0 14px #120e0b}
.av-fo{position:absolute;left:50%;top:50%;width:calc(var(--d)*.34);height:calc(var(--d)*.22);border-radius:100% 0 100% 0;transform-origin:0 50%;transform:rotate(var(--a)) translateX(calc(var(--d)*.49)) skewX(-6deg);background:linear-gradient(160deg,color-mix(in srgb,var(--c),#fff 22%),var(--c))}.av-fo.q{background:#1a150f;border:2px solid #f2c038}
.av-gl{position:absolute;z-index:2;transform:translate(-50%,-50%);font:italic 800 clamp(19px,5vw,25px)/1 var(--cond);color:#f2c038;white-space:nowrap;background:radial-gradient(closest-side,#15120c 62%,#15120c00);padding:9px 24px}
.av-b1{position:absolute;z-index:3;transform:translateY(-50%);max-width:140px;text-align:right;font:italic 800 clamp(20px,5.3vw,25px)/1 var(--cond);color:#f2c038;text-wrap:balance}.av-b2{position:absolute;z-index:3;transform:translateY(-50%);width:136px;text-align:left;font-size:13.5px;line-height:1.3;text-wrap:balance}@media(min-width:860px){.av-b1{max-width:none}.av-b2{width:210px;font-size:16px}}
.av-an{animation:avan 7s ease-in-out infinite}@keyframes avan{0%{stroke-dasharray:0 1;opacity:1}70%,86%{stroke-dasharray:1 0;opacity:1}100%{stroke-dasharray:1 0;opacity:0}}.av-mu{animation:avmu 7s ease-in-out infinite}@keyframes avmu{0%{transform:scale(.45)}45%{transform:scale(.9) rotate(-4deg)}75%,86%{transform:scale(1.12) rotate(3deg)}100%{transform:scale(.45)}}
.av-fam{max-width:560px;margin:auto;padding:22px 16px 80px}.av-volta{display:inline-flex;align-items:center;gap:8px;min-height:44px;margin-left:auto;border:2px solid #f2c038!important;border-radius:24px;background:#120e0b!important;padding:0 16px 0 11px!important;font:800 18px/1 var(--cond)!important;color:#f2c038!important;text-transform:uppercase}.av-volta svg{width:19px;height:19px}
.av-raiz{border-radius:18px;overflow:hidden;border:3px solid #f2c038;background:#1a130c}.av-raiz img{width:100%;height:auto;aspect-ratio:7/5;object-fit:cover;display:block;border-bottom:2px dotted #7d6b49}
.av-raiz>div{padding:13px 18px 17px}.av-raiz i{display:block;font:italic 800 21px/1 var(--cond);color:#f2c038}#arv .av-raiz h2{font:800 clamp(36px,10vw,46px)/.96 var(--cond);letter-spacing:0;text-transform:uppercase;margin-top:6px;text-wrap:balance}.av-ig{display:inline-flex;align-items:center;min-height:44px;margin-top:12px;background:#f2c038;color:#1b130b!important;border-radius:22px;padding:0 18px;font:800 18px/1 var(--cond);text-decoration:none}
.av-li{width:3px;height:34px;margin:auto;background:#f2c038}.av-li.o{background:repeating-linear-gradient(0deg,#8d7a58 0 3px,transparent 3px 10px)}
.av-liga{text-align:center;padding:12px 10px;font:800 27px/1.05 var(--cond)!important;text-wrap:balance}.av-liga small{display:block;font:15px/1.35 Inter,system-ui,sans-serif;color:#d9ccb2;margin-bottom:5px}
.av-per{text-align:center;font-size:18px;padding:10px 0}.av-gal{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;position:relative}.av-gal:before{content:"";position:absolute;left:16.6%;right:16.6%;top:0;height:3px;background:#f2c038}.av-gal button{border:0;background:none;padding:18px 0 0;position:relative;text-align:center;font:800 23px/1 var(--cond)!important;text-transform:uppercase;color:#cdbd9f!important}.av-gal button:before{content:"";position:absolute;left:calc(50% - 1.5px);top:0;height:18px;width:3px;background:#f2c038}.av-gal img{width:min(27vw,128px);height:min(27vw,128px);border-radius:50%;object-fit:cover;border:3px solid #7d6b49;display:block;margin:0 auto 9px;filter:saturate(.6) brightness(.75)}.av-gal [aria-expanded=true]{color:#f2c038!important}.av-gal [aria-expanded=true] img{border-color:#f2c038;filter:none}
#arv .avc{list-style:none;margin:0 auto;padding:0;width:min(100%,372px);display:block}#arv .avc>li{margin:0;padding-bottom:20px;content-visibility:visible;text-align:left}#arv .avc>li>.pcfsig{margin-top:16px!important}#arv:focus,#arv h2:focus{outline:0}.av-cab p span{display:inline-block}
.av-mis{display:block;width:min(100%,372px);margin:auto;border:2px dashed #f2c038;border-radius:12px;background:#1a150f;padding:30px 20px;text-align:center;font-size:17px!important}.av-mis b{display:block;font:800 46px/1 var(--cond);color:#f2c038;margin-bottom:6px}
.av-cits{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:14px;text-align:left}.av-cit{background:#2b2118;border:1px solid #5a4726;border-radius:12px;overflow:hidden;padding-bottom:14px}@media(max-width:520px){.av-cit:last-child:nth-child(odd){grid-column:1/-1}}.av-cit>div{height:56px;display:flex;align-items:center;padding:0 12px;border-bottom:2px dotted #120e0b;font:800 16px/1 var(--cond);letter-spacing:.5px;text-transform:uppercase;color:#f0dca6}#arv .av-cit h3{font:800 21px/1.05 var(--cond);letter-spacing:0;text-transform:none;padding:12px 12px 0;text-wrap:balance}.av-cit h3 small{font-weight:400;color:#cdbd9f;font-size:.85em}#arv .av-cit p{padding:7px 12px 0;font-size:14.5px;line-height:1.4}#arv .av-cit .cm{font-size:13px;color:#cdbd9f;padding-top:4px}
.av-dg{text-align:center;padding:14px 8px 0;font-size:17px}.av-dg b{display:block;font:italic 800 27px/1.05 var(--cond);color:#f2c038;margin-top:3px}.av-irm{display:flex;gap:14px;justify-content:center;margin-top:18px}.av-irm button{width:44%;max-width:190px;border:0;background:none;padding:0;text-align:center;font:800 20px/1 var(--cond)!important}.av-irm span{display:block;width:104px;height:104px;border-radius:50%;border:3px solid #f2c038;margin:0 auto 10px}
.av-vira{animation:avvi .6s cubic-bezier(.2,.9,.3,1) both}@keyframes avvi{from{transform:perspective(900px) rotateY(88deg)}to{transform:perspective(900px) rotateY(0)}}.av-msg{text-align:center;padding:90px 24px;font-size:18px}.av-msg .av-bt{display:block;margin:20px auto 0}
@media(prefers-reduced-motion:reduce){#arv *{animation:none!important;transition:none!important}}`;
const V = '20270102i', IMG = (k) => `/arvore/${k}.webp?v=${V}`;
const REEL = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="18" fill="currentColor"/><circle cx="20" cy="20" r="3.4" fill="#1d2a13"/><circle cx="20" cy="9.500" r="5" fill="#1d2a13"/><circle cx="20" cy="30.500" r="5" fill="#1d2a13"/><circle cx="9.500" cy="20" r="5" fill="#1d2a13"/><circle cx="30.500" cy="20" r="5" fill="#1d2a13"/></svg>';
const SETA = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4L6 10l6 6"/></svg>';
const FOLHA = 'M0 0C8 -13 26 -13 36 0C26 9 9 9 0 0Z';

// c = o que vem do app.js: { api, esc, filme(t), card(d), cor(d), citado(nome), visto(t), descobre(t), rate, salva, bast, track, sai }
export function criaArvore(c) {
  const st = document.createElement('style'); st.textContent = CSS; document.head.append(st);
  const el = document.createElement('section'); el.id = 'arv'; el.hidden = true; el.tabIndex = -1; el.setAttribute('aria-label', 'A Árvore das Descobertas');
  document.body.append(el);
  let D = null, buscando = false, vid = 0, lado = null, rolou = 0, larg = 0;
  const arte = (n, z) => { const v = D.videos[n]; return `background-image:url(${IMG('f' + n)});background-position:${v.p};background-size:${v.z || z || 118}%`; };
  const nome = (n) => D.videos[n].c || D.videos[n].t;
  const fechado = (f) => !!f[3] && !c.visto(f[0]);
  const filmes = (v) => v.f.filter((f) => c.filme(f[0])), cits = (v) => (v.cit || []).map(c.citado).filter(Boolean);
  const topo = '<div class="av-top"><div class="av-pel" aria-hidden="true"></div><div class="av-fx"><img src="/cena/chat-curador.webp?v=3" alt="" width="50" height="50"><p aria-label="Pipoca com Feijão">Pipoca <i>c' + REEL + 'm Feijão</i></p><button type="button" class="av-bt" data-avsai>Catálogo</button></div></div>';

  function desenha() {
    const pal = el.querySelector('.av-pal'); if (!pal) return;
    const W = pal.clientWidth, larga = W >= 860, cx = W / 2, G = D.galhos, d = larga ? Math.min(118, W * 0.1) : Math.min(84, W * 0.205), w = larga ? Math.min(180, W * 0.15) : W * 0.315;
    const A = larga ? 290 : 186, topoY = larga ? 150 : 128, linhas = larga ? Math.ceil(G.length / 2) : G.length, H = topoY + A * linhas + 70, pos = {}, gl = [];
    G.forEach(([, ns], g) => {
      if (larga) { const dir = g % 2, r = g >> 1, X = ns.length > 2 ? [0.085, 0.235, 0.385] : [0.16, 0.335], Y = [0.02, 0.1, 0.2];
        ns.forEach((n, i) => { const k = dir ? ns.length - 1 - i : i; pos[n] = [dir ? W * (1 - X[k]) : W * X[k], topoY + r * A + A * 0.16 + Y[k] * A * 0.55]; });
        gl.push([g, ns.reduce((a, n) => a + pos[n][0], 0) / ns.length, topoY + r * A - 6]); return; }
      const xs = ns.length > 2 ? [0.175, 0.5, 0.825] : [0.27, 0.73], y = topoY + g * A;
      ns.forEach((n, i) => { pos[n] = [W * xs[i], y + 32 + (ns.length > 2 && i === 1 ? -4 : 7)]; }); gl.push([g, cx, y + 6]);
    });
    const r = d / 2, onda = (y) => cx + Math.sin(y / 95) * (larga ? 15 : 9), y0 = topoY - 62, pts = [];
    for (let y = H; y >= y0; y -= 14) { const t = (y - y0) / (H - y0); pts.push([onda(y), y, 2.2 + Math.pow(t, 1.25) * (larga ? 17 : 12) + Math.pow(t, 14) * (larga ? 16 : 11)]); }
    const lado1 = (s) => pts.map((p) => [p[0] + s * p[2], p[1]]), L = [...lado1(-1), ...lado1(1).reverse()].map((p) => p.map((v) => v.toFixed(1)).join(' ')).join('L');
    let ram = '', ex = '', fl = '';
    G.forEach(([, ns]) => { for (const s of [-1, 1]) {
      const l = ns.filter((n) => (s < 0 ? pos[n][0] < cx - 20 : pos[n][0] > cx + 20)).sort((a, b) => Math.abs(pos[a][0] - cx) - Math.abs(pos[b][0] - cx)); if (!l.length) continue;
      const y1 = Math.max(...l.map((n) => pos[n][1])) + r + (larga ? 46 : 58); let x = onda(y1), P = `M${x} ${y1}`, py = y1;
      l.forEach((n, i) => { const X = pos[n][0] - s * (i < l.length - 1 ? 0 : r * 0.6), Y = pos[n][1] + r, m = x + (X - x) * 0.45; P += i ? `C${m} ${py - 4} ${m} ${Y + 4} ${X} ${Y}` : `C${x + s * 26} ${y1 - 26} ${X - s * (larga ? 70 : 42)} ${Y + (larga ? 8 : 2)} ${X} ${Y}`; x = X; py = Y; });
      ram += `<path d="${P}" fill="none" stroke="#3a3c1b" stroke-width="${larga ? 13 : 10}"/><path d="${P}" fill="none" stroke="#8a9a42" stroke-width="${larga ? 5 : 4}"/>`; } });
    G.forEach(([, ns]) => ns.forEach((n) => { const v = D.videos[n], fs = [...filmes(v).map((f) => [c.cor(c.filme(f[0])), fechado(f)]), ...cits(v).map(() => ['#c9b06a', false])], k = fs.length, ab = Math.min(36, 190 / k), fe = fs.filter((x) => x[1]).length;
      ex += `<button type="button" class="av-nd" data-avv="${n}" style="left:${pos[n][0]}px;top:${pos[n][1]}px;--w:${w}px;--d:${d}px" aria-label="${c.esc(v.t)}: ${k} ${k === 1 ? 'filme' : 'filmes'}${fe ? `, ${fe} por descobrir` : ''}"><span class="av-fr">${fs.map(([cor, q], j) => `<i class="av-fo${q ? ' q' : ''}" style="--c:${cor};--a:${(-90 + (j - (k - 1) / 2) * ab + (n % 2 ? 9 : -9)).toFixed(0)}deg"></i>`).join('')}<b style="${arte(n)}"></b></span><span class="av-tt">${c.esc(nome(n))}</span></button>`; }));
    gl.forEach(([g, x, y]) => { ex += `<span class="av-gl" style="left:${x}px;top:${y - 3}px">${c.esc(G[g][0])}</span>`; });
    const fv = (x, y, a, s, cor) => `<path transform="translate(${x} ${y}) rotate(${a}) scale(${s})" d="${FOLHA}" fill="${cor}"/>`;
    for (let i = 0, y = H - 118; y > topoY + 20; y -= larga ? 47 : 61, i++) { const s = i % 2 ? 1 : -1; fl += fv(onda(y) + s * 3, y, s > 0 ? -28 : 208, larga ? 0.95 : 0.62, i % 3 ? '#4f6a2c' : '#647f35'); }
    let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, cp = ['', '', ''], ch = H - 150 - topoY + 70;
    for (let i = 0; i < (larga ? 480 : 400); i++) { const a = rnd() * 6.283, q = Math.sqrt(rnd()), x = cx + Math.cos(a) * q * W * (larga ? 0.49 : 0.53), y = topoY - 20 + ch / 2 + Math.sin(a) * q * ch * 0.52, s = (larga ? 0.5 : 0.36) + rnd() * 0.42, t = rnd() * 6.283, C = Math.cos(t) * s, S = Math.sin(t) * s, p = (u, v) => `${(x + u * C - v * S).toFixed(1)} ${(y + u * S + v * C).toFixed(1)}`; cp[i % 3] += `M${p(0, 0)}C${p(8, -13)} ${p(26, -13)} ${p(36, 0)}C${p(26, 9)} ${p(9, 9)} ${p(0, 0)}Z`; }
    const bx = onda(y0), by = y0 - 7, fo = (a, cor) => `<g transform="translate(${bx} ${y0 + 3}) rotate(${a}) scale(.52)"><path d="${FOLHA}" fill="${cor}"/></g>`;
    const broto = `<circle cx="${bx}" cy="${by}" r="44" fill="url(#avlz)"/><circle cx="${bx}" cy="${by}" r="25" fill="#241d10" stroke="#f2c038" stroke-opacity=".38" stroke-width="2.5" stroke-dasharray="3 5"/><circle class="av-an" cx="${bx}" cy="${by}" r="25" pathLength="1" fill="none" stroke="#f2c038" stroke-width="3" stroke-linecap="round" transform="rotate(90 ${bx} ${by})"/><g class="av-mu" style="transform-origin:${bx}px ${y0 + 13}px"><path d="M${bx} ${y0 + 18}V${y0 + 1}" stroke="#9fbe55" stroke-width="3.400" stroke-linecap="round"/>${fo(-40, '#c2de72')}${fo(220, '#a8c65a')}</g>`;
    let rz = ''; for (const s of [-1, 1]) for (const [k, dx, dy] of [[1, 120, -4], [0.6, 70, 8]]) rz += `<path d="M${onda(H) + s * 8 * k} ${H - 46}C${cx + s * 24} ${H - 12} ${cx + s * dx * 0.5} ${H - 18} ${cx + s * dx} ${H + dy}" fill="none" stroke="#7a5a22" stroke-width="${9 * k}" stroke-linecap="round"/>`;
    pal.style.height = H + 40 + 'px';
    pal.innerHTML = `<svg aria-hidden="true"><defs><linearGradient id="avtg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#7a5a22"/><stop offset=".5" stop-color="#6c7030"/><stop offset="1" stop-color="#8fae4a"/></linearGradient><radialGradient id="avlz"><stop stop-color="#f2c038" stop-opacity=".55"/><stop offset="1" stop-color="#f2c038" stop-opacity="0"/></radialGradient></defs><path d="${cp[0]}" fill="#1d2413"/><path d="${cp[1]}" fill="#242d17"/><path d="${cp[2]}" fill="#2d371b"/>${rz}${ram}<path d="M${L}Z" fill="url(#avtg)"/>${fl}${broto}</svg><span class="av-b1" style="right:${W - bx + 37}px;top:${y0 - 5}px">O próximo vídeo está brotando</span><span class="av-b2" style="left:${bx + 37}px;top:${y0 - 5}px">Você vê os novos frutos antes de todo mundo</span>${ex}`;
    larg = W;
  }
  function arvore() {
    const fe = Object.values(D.videos).flatMap(filmes).filter((f, i, a) => fechado(f) && a.findIndex((x) => x[0] === f[0]) === i).length;
    el.innerHTML = topo + `<div class="av-cab"><h2>A Árvore das Descobertas</h2><p>Cada fruto é uma história que a gente contou. Cada folha, um filme dessa história.</p><p>${fe ? `<b>${fe === 1 ? 'Falta 1 folha' : `Faltam ${fe} folhas`}</b> por descobrir. <span>Toque num fruto.</span>` : '<b>Você descobriu todas as folhas.</b> Toque num fruto para voltar a ele.'}</p></div><div class="av-pal"></div>`;
    desenha();
  }
  const cardHTML = (t) => `<ul class="qcards avc">${c.card(c.filme(t))}</ul>`;
  const passo = (f) => `<div class="av-li"></div><p class="av-liga"><small>${c.esc(f[1])}</small>${c.esc(f[2])}</p><div class="av-li"></div><div data-avcx="${c.esc(f[0])}">${fechado(f) ? `<button type="button" class="av-mis" data-avm="${c.esc(f[0])}"><b>???</b>Toque para descobrir o filme</button>` : cardHTML(f[0])}</div>`;
  function familia(n) {
    const v = D.videos[n], g = D.galhos.find((x) => x[1].includes(n)), ir = g[1].filter((x) => x !== n), L = cits(v), fs = filmes(v);
    const FY = { 2: 12, 3: 22, 4: 12, 5: 10, 6: 6, 7: 72, 8: 44, 9: 66, 10: 14, 11: 46 }, feixe = `background:linear-gradient(90deg,#4a3817 calc(100% - ${n === 9 ? 90 : 156}px),#4a381799 calc(100% - ${n === 9 ? 64 : 105}px),#4a381726) 0 0/auto,url(${IMG('a' + n)}) ${n === 9 ? 'calc(100% + 66px)' : '100%'} ${FY[n] || 30}%/auto 200% no-repeat #4a3817`;
    el.innerHTML = topo.replace(/<button[^]*?<\/button>/, `<button type="button" class="av-volta" data-avarv>${SETA}Árvore</button>`) + `<div class="av-fam"><div class="av-raiz"><img src="${IMG('a' + n)}" width="900" height="643" alt=""><div><i>${c.esc(g[0])}</i><h2 tabindex="-1">${c.esc(v.t)}</h2>${v.ig ? `<a class="av-ig" href="${c.esc(v.ig)}" target="_blank" rel="noopener">Ver o vídeo no Instagram</a>` : ''}</div></div>`
      + (v.lados ? `<div class="av-li" style="height:22px"></div><p class="av-per">Por qual lado você quer seguir?</p><div class="av-li" style="height:22px"></div><div class="av-gal">${v.lados.map((l, i) => `<button type="button" data-avl="${i}" aria-expanded="false" aria-controls="avram"><img src="${IMG(l[0])}" alt="">${c.esc(l[1])}</button>`).join('')}</div><div id="avram" aria-live="polite"></div>` : fs.map(passo).join(''))
      + (L.length ? `<div class="av-li o" style="height:30px"></div><p class="av-liga"><small>A mesma história também passa por</small>${L.length} ${L.length > 1 ? 'filmes' : 'filme'}</p><div class="av-cits">${L.map((x) => `<article class="av-cit"><div style="${feixe}">No vídeo</div><h3>${c.esc(x[0])} <small>(${x[1]})</small></h3><p class="cm">${c.esc(x[3])} · ${c.esc(x[4])}</p><p>${c.esc(x[5])}</p></article>`).join('')}</div>` : '')
      + `<div class="av-li o" style="height:54px"></div><p class="av-dg">No mesmo galho<b>${c.esc(g[0])}</b></p><div class="av-irm">${ir.map((x) => `<button type="button" data-avv="${x}"><span style="${arte(x)}"></span>${c.esc(nome(x))}</button>`).join('')}</div></div>`;
    if (v.lados && lado !== null) abreLado(lado);
  }
  function abreLado(i) { const v = D.videos[vid]; lado = i; el.querySelectorAll('[data-avl]').forEach((b) => b.setAttribute('aria-expanded', String(+b.dataset.avl === i))); const R = el.querySelector('#avram'); R.innerHTML = i === null ? '' : `<p class="av-per">${c.esc(v.lados[i][2])}</p>` + v.lados[i][3].map((t) => v.f.find((f) => f[0] === t)).filter((f) => f && c.filme(f[0])).map(passo).join(''); }
  const refaz = (t, vira) => { el.querySelectorAll('[data-avcx]').forEach((x) => { if (x.dataset.avcx !== t) return; x.innerHTML = cardHTML(t); if (vira) x.firstElementChild.classList.add('av-vira'); }); };

  el.addEventListener('click', (e) => {
    const q = (s) => e.target.closest(s); let b;
    if (q('[data-avsai]') || q('[data-find]')) return c.sai(); // filme citado nos bastidores: abre no catálogo
    if (q('[data-avde]')) return rota(location.hash);
    if (q('[data-avarv]')) { location.hash = '#arvore'; return; }
    if ((b = q('[data-avv]'))) { location.hash = '#arvore/' + b.dataset.avv; return; }
    if ((b = q('[data-avl]'))) { const i = +b.dataset.avl; return abreLado(lado === i ? null : i); }
    if ((b = q('[data-avm]'))) { const t = b.dataset.avm; c.descobre(t); refaz(t, true); const s = el.querySelector('.avc.av-vira .acts button'); if (s) s.focus({ preventScroll: true }); return; }
    if ((b = q('.avc .prb'))) { const x = b.parentElement.querySelector('.prm'); x.hidden = !x.hidden; b.setAttribute('aria-expanded', String(!x.hidden)); return; }
    if ((b = q('.avc .acts button'))) { const t = b.parentElement.dataset.t, v = b.dataset.v;
      if (v === 'bast') { const x = b.closest('li').querySelector('.bst'); x.hidden = !x.hidden; b.setAttribute('aria-expanded', String(!x.hidden)); if (!x.hidden) c.track('bastidores', 0, t); return; }
      if (v === 'salvar') { c.salva(t); refaz(t); } else if (v === 'bom' || v === 'ruim') { c.rate(t, v); refaz(t); } else return;
      const n = [...el.querySelectorAll('.avc .acts')].find((a) => a.dataset.t === t), f = n && n.querySelector(`[data-v="${v}"]`); if (f) f.focus({ preventScroll: true }); }
  });
  addEventListener('keydown', (e) => { if (e.key !== 'Escape' || el.hidden || document.querySelector('dialog[open]')) return; if (vid) location.hash = '#arvore'; else c.sai(); });
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { const p = el.querySelector('.av-pal'); if (!el.hidden && p && p.clientWidth !== larg) desenha(); }, 150); });

  const fecha = () => { el.hidden = true; el.innerHTML = ''; document.documentElement.classList.remove('amode'); vid = 0; lado = null; rolou = 0; };
  async function rota(h) {
    const m = /^#arvore(?:\/(\d{1,3}))?$/.exec(h); if (!m) { if (!el.hidden) fecha(); return; }
    const abriu = el.hidden; el.hidden = false; document.documentElement.classList.add('amode');
    if (!D) {
      if (buscando) return; buscando = true;
      el.innerHTML = topo + '<p class="av-msg">Abrindo a árvore…</p>';
      try { const r = await c.api('/api/arvore'); if (!r.ok) throw new Error(r.status); D = await r.json(); buscando = false; } catch (e) { D = null; buscando = false; el.innerHTML = topo + '<div class="av-msg" role="alert">A árvore não carregou agora.<button type="button" class="av-bt" data-avde>Tentar de novo</button></div>'; return; }
      if (location.hash !== h) return rota(location.hash);
    }
    const n = m[1] && D.videos[m[1]] ? +m[1] : 0, antes = vid; if (!antes && n) rolou = el.scrollTop;
    if (!abriu && n === antes && el.querySelector('.av-cab,.av-fam')) return; // popstate e hashchange chegam juntos
    if (n !== antes) lado = null; vid = n;
    if (n) { familia(n); el.scrollTop = 0; el.querySelector('.av-raiz h2').focus({ preventScroll: true }); }
    else { arvore(); el.scrollTop = rolou; const b = antes && el.querySelector(`.av-nd[data-avv="${antes}"]`); (b || el).focus({ preventScroll: true }); }
    if (abriu || n !== antes) c.track('arvore', n);
  }
  return { rota };
}
