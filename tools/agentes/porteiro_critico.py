#!/usr/bin/env python3
"""Porteiro do Agente 10 (hook PreToolUse do arquivo do agente). Recebe a chamada em JSON e nega (saída 2) o que fugir do pacote ativo.
Bash: só  caixa_critico.sh <pacote ativo> '<comando>'  (aspas simples; aspa interna como '\\'').
Read/Grep/Glob: só dentro do pacote ativo. WebFetch: nega os endereços do próprio projeto (repositório e páginas têm pareceres e versões)."""
import json, os, re, sys
RAIZ = '/home/claude/critico'
CAIXA = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'caixa_critico.sh')

def nega(m): print('PORTEIRO: ' + m, file=sys.stderr); sys.exit(2)
def avaliar(d, pac):
    t = d.get('tool_name', ''); i = d.get('tool_input') or {}
    if t == 'Bash':
        if i.get('run_in_background'): return 'sem execução em segundo plano.'
        ok = re.fullmatch(re.escape(CAIXA) + ' ' + re.escape(pac) + r" '(?:[^']|'\\'')*'\s*", i.get('command', ''))
        return None if ok else f"rode assim: {CAIXA} {pac} 'seu comando'"
    if t in ('Read', 'Grep', 'Glob'):
        alvo = i.get('file_path') or i.get('path') or ''
        if not alvo.startswith('/'): return f'use caminho completo dentro de {pac}'
        r = os.path.realpath(alvo)
        padrao = (i.get('pattern') or '') if t == 'Glob' else ''
        if padrao.startswith('/') or '..' in padrao: return 'padrão fora do pacote.'
        return None if r == pac or r.startswith(pac + '/') else f'leitura só dentro de {pac}'
    if t in ('WebFetch', 'WebSearch'):
        alvo = (i.get('url') or i.get('query') or '').lower()
        ruim = ('sucsson', 'claude.ai', 'claudeusercontent')
        return 'endereço do próprio projeto: contém pareceres anteriores.' if any(x in alvo for x in ruim) else None
    if t == 'SubagentHandback': return None
    return f'ferramenta {t} não autorizada para o Crítico.'

if __name__ == '__main__':
    try:
        d = json.load(sys.stdin); pac = os.path.realpath(open(RAIZ + '/ATIVO').read().strip())
        if not pac.startswith(RAIZ + '/') or not os.path.isfile(pac + '/MANIFESTO.sha256'): nega('não há pacote ativo válido.')
        m = avaliar(d, pac)
    except SystemExit: raise
    except Exception as e: nega(f'erro ({type(e).__name__}); por segurança, negado.')
    if m: nega(m)
