#!/usr/bin/env python3
"""Pacote de auditoria do Agente 10 e portão de versão final. (Sem dependências.)
  montar   --id ID --entrega "o que é" --material A B … --criterios C D … [--falta "texto" …]
  conferir --id ID                      material e repositório intactos? parecer escrito?
  registrar --id ID --arquivo NOME --resultado R   grava em docs/auditorias/registro.json (R da escala do protocolo)
  portao   --sha HASH | --arquivo CAMINHO          sai com erro se esse arquivo exato não tiver parecer favorável"""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys
RAIZ = '/home/claude/critico'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
REG = os.path.join(REPO, 'docs/auditorias/registro.json')
ESCALA = ['EXCELENTE', 'APROVADO', 'APROVADO COM RESSALVAS', 'REPROVADO', 'INSUFICIENTE PARA AVALIAÇÃO']
SUSPEITO = re.compile(r'\b(aprovad[oa] com ressalvas|reprovad[oa]|parecer d|auditoria d|corrigid[oa]s?|vers[ãa]o final|agente 09|v\d{1,2}\b)', re.I)

HISTORICO = re.compile(r'\b(parecer d[eo] (agente|v[ií]deo)|corrigid[oa]s?|v\d{1,2}\b)', re.I)   # nos critérios, a escala de notas é permitida

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def estado_repo():   # commit + alterações, para acusar gravação no repositório durante a auditoria
    g = lambda *c: subprocess.run(["git", "-C", REPO, *c], capture_output=True, text=True, check=True).stdout
    return hashlib.sha256((g("rev-parse", "HEAD") + g("status", "--porcelain") + g("diff", "HEAD")).encode()).hexdigest()
def texto(p): return p.lower().endswith(('.md', '.txt', '.json', '.py', '.html', '.csv'))

def montar(a):
    if not re.fullmatch(r'[a-z0-9-]+', a.id): sys.exit('id: só minúsculas, números e hífen')
    pac = f'{RAIZ}/{a.id}'
    if os.path.exists(pac): sys.exit(f'{pac} já existe: cada auditoria usa um id novo')
    liberados = []
    for p in a.material + a.criterios:
        filtro = HISTORICO if p in a.criterios else SUSPEITO
        achou = [f'{n}: {l.strip()[:140]}' for n, l in enumerate(open(p, errors='replace'), 1) if filtro.search(l)] if texto(p) else []
        if re.search(r'parecer|mudanc|auditoria|direcao-sonora|STATUS', os.path.basename(p), re.I): achou.append('nome de arquivo de parecer/mudanças/status')
        if achou and a.liberar_termos: liberados.append(f'{os.path.basename(p)} ({len(achou)} linha(s))'); continue
        if achou: sys.exit(f'RECUSADO {p}: parece trazer conclusão ou histórico do executor:\n  ' + '\n  '.join(achou[:8]))
    linhas = []
    if liberados: print('filtro liberado em:', ', '.join(liberados))
    for sub, lst in (('material', a.material), ('criterios', a.criterios)):
        os.makedirs(f'{pac}/{sub}')
        for p in lst:
            d = f'{pac}/{sub}/{os.path.basename(p)}'
            if os.path.exists(d): sys.exit(f'nome repetido: {d}')
            shutil.copyfile(p, d); linhas.append(f'{sha(d)}  {sub}/{os.path.basename(p)}')
    os.makedirs(f'{pac}/saida')
    open(f'{pac}/PEDIDO.md', 'w').write(f'# Pedido ao Agente 10 · {a.id}\n\nEntrega a auditar: {a.entrega}\n\n'
        + 'Material e critérios (SHA-256):\n' + ''.join(f'- `{l}`\n' for l in linhas)
        + ('\nMaterial que NÃO está disponível:\n' + ''.join(f'- {f}\n' for f in a.falta) if a.falta else '')
        + (f'\nFiltro de histórico liberado em: {", ".join(liberados)}. Motivo: {a.liberar_termos}\n' if liberados else '')
        + f'\nEscreva o parecer em `{pac}/saida/parecer.md`.\n')
    linhas.append(f'{sha(pac + "/PEDIDO.md")}  PEDIDO.md')
    open(f'{pac}/MANIFESTO.sha256', 'w').write('\n'.join(linhas) + '\n')
    open(f'{RAIZ}/{a.id}.repo', 'w').write(estado_repo()); print('pacote:', pac)
def conferir(a):
    pac = f'{RAIZ}/{a.id}'; ruim = []
    for l in open(f'{pac}/MANIFESTO.sha256'):
        h, n = l.rstrip('\n').split('  ', 1)
        if not os.path.isfile(f'{pac}/{n}') or sha(f'{pac}/{n}') != h: ruim.append(n)
    if ruim: sys.exit('MATERIAL ALTERADO: ' + ', '.join(ruim))
    if open(f'{RAIZ}/{a.id}.repo').read() != estado_repo(): sys.exit('REPOSITÓRIO ALTERADO desde a montagem: parecer anulado (conferir antes de mexer no repositório)')
    if not os.path.isfile(f'{pac}/saida/parecer.md'): sys.exit('sem parecer em saida/parecer.md')
    n = sum(1 for _ in open(f'{pac}.log', errors='replace')) if os.path.isfile(f'{pac}.log') else 0
    print(f'material e repositório intactos; parecer presente; {n} comando(s) na caixa' + ('' if n else ' — ATENÇÃO: nenhum uso da caixa registrado'))
def registrar(a):
    if a.resultado not in ESCALA: sys.exit('resultado fora da escala: ' + ' · '.join(ESCALA))
    pac = f'{RAIZ}/{a.id}'; conferir(a)
    if a.resultado not in open(f'{pac}/saida/parecer.md').read(): sys.exit('esse resultado não aparece no parecer')
    r = json.load(open(REG)) if os.path.exists(REG) else []
    if any(x['id'] == a.id for x in r): sys.exit('id já registrado')
    r.append(dict(id=a.id, data=datetime.date.today().isoformat(), arquivo=a.arquivo, sha256=sha(f'{pac}/material/{a.arquivo}'), resultado=a.resultado))
    json.dump(r, open(REG, 'w'), ensure_ascii=False, indent=1); print('registrado')
def portao(a):
    h = a.sha or sha(a.arquivo); r = [x for x in (json.load(open(REG)) if os.path.exists(REG) else []) if x['sha256'] == h]
    if r and r[-1]['resultado'] in ESCALA[:3]: print(f"LIBERADO: {r[-1]['id']} · {r[-1]['resultado']}"); return
    sys.exit(f"BLOQUEADO: {h[:12]}… " + (f"último parecer: {r[-1]['resultado']}" if r else 'não tem parecer do Agente 10. Não pode ser chamado de final.'))

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='c', required=True)
    m = s.add_parser('montar'); m.add_argument('--id', required=True); m.add_argument('--entrega', required=True)
    m.add_argument('--material', nargs='+', required=True); m.add_argument('--criterios', nargs='+', required=True); m.add_argument('--falta', nargs='*', default=[]); m.add_argument('--liberar-termos', default='', help='motivo; só quando a própria entrega fala de agentes e pareceres (fica escrito no pedido)')
    c = s.add_parser('conferir'); c.add_argument('--id', required=True)
    g = s.add_parser('registrar'); [g.add_argument(x, required=True) for x in ('--id', '--arquivo', '--resultado')]
    o = s.add_parser('portao'); x = o.add_mutually_exclusive_group(required=True); x.add_argument('--sha'); x.add_argument('--arquivo')
    a = p.parse_args(); globals()[a.c](a)
