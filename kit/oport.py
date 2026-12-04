#!/usr/bin/env python3
"""Junta as oportunidades novas de uma rodada ao arquivo do painel.

Uso:
  python3 kit/oport.py --agente Caio --antigo /tmp/antigo.json --novas /tmp/novas.json --saida /tmp/caio.json

- antigo: o arquivo que está hoje no painel ({"rows": [...], "meta": [...]}). Se não existir, começa vazio.
- novas: lista JSON de oportunidades desta rodada (veja kit/OPORTUNIDADES.md, "Formato de cada oportunidade").
- saida: o arquivo novo, para enviar ao painel com upload_asset.

O script valida cada oportunidade, descarta repetidas, mantém só os últimos 45 dias (no máximo 150),
preenche id, agente e encontrado_em, e escreve o meta "Última rodada" e "Nesta rodada".
Termina com código 1 se alguma oportunidade nova for inválida (nada é escrito).
"""
import argparse, datetime as dt, hashlib, json, os, re, sys, unicodedata

TZ = dt.timezone(dt.timedelta(hours=-3))  # America/Maceio, sem horário de verão
COLS = ['id', 'agente', 'encontrado_em', 'tipo', 'nome', 'onde', 'sinal', 'link', 'contato', 'mensagem', 'responsavel']
ATENDENTES = ['Ryan', 'Gustavo']  # quem envia a abordagem; o script divide por igual
TIPOS = {'Caio': {'Empresa'}, 'Nina': {'Empresa'}, 'Duda': {'Comentário', 'Pedido público'}}
LIMITES = {'nome': 120, 'onde': 120, 'sinal': 400, 'link': 500, 'contato': 160, 'mensagem': 1200}
CPF = re.compile(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b')
CNPJ = re.compile(r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b')
PROIBIDO_NA_MSG = [re.compile(p, re.I) for p in [r'R\$\s*\d', r'\b3\.?500\b', r'parcel']]


def chave(texto):
    t = unicodedata.normalize('NFKD', str(texto or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '', t)


def erro(msgs):
    for m in msgs:
        print('ERRO:', m, file=sys.stderr)
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--agente', required=True, choices=sorted(TIPOS))
    ap.add_argument('--antigo', required=True)
    ap.add_argument('--novas', required=True)
    ap.add_argument('--saida', required=True)
    ap.add_argument('--obs', default='', help='observação curta da rodada (opcional)')
    a = ap.parse_args()

    agora = dt.datetime.now(TZ).replace(microsecond=0)
    antigo = {'rows': []}
    if os.path.exists(a.antigo) and os.path.getsize(a.antigo) > 0:
        antigo = json.load(open(a.antigo, encoding='utf-8'))
    velhas = [r for r in antigo.get('rows', []) if isinstance(r, dict)]
    novas = json.load(open(a.novas, encoding='utf-8'))
    if isinstance(novas, dict):
        novas = novas.get('rows', [])
    if not isinstance(novas, list):
        erro(['novas precisa ser uma lista JSON'])

    def chaves(r):
        # comentários repetem nome (mesma pessoa) e link (mesmo post): só o id identifica
        ks = {'id:' + str(r.get('id') or '')} if r.get('id') else set()
        if r.get('tipo') == 'Comentário':
            return ks
        if r.get('tipo') == 'Empresa':
            # uma mesma matéria pode citar várias empresas: só o nome identifica
            if r.get('nome'):
                ks.add('nome:' + chave(r.get('nome')))
            return ks
        if r.get('link'):
            ks.add('link:' + chave(r.get('link')))
        return ks

    vistos = set()
    for r in velhas:
        vistos |= chaves(r)

    problemas, aceitas, repetidas = [], [], 0
    for i, r in enumerate(novas):
        if not isinstance(r, dict):
            problemas.append(f'novas[{i}] não é um objeto'); continue
        r = {c: str(r.get(c) or '').strip() for c in COLS}
        r['agente'] = a.agente
        nome = r['nome'] or f'novas[{i}]'
        if r['tipo'] not in TIPOS[a.agente]:
            problemas.append(f'{nome}: tipo "{r["tipo"]}" não serve para {a.agente} (use {sorted(TIPOS[a.agente])})')
        for c in ('nome', 'sinal', 'link', 'mensagem'):
            if not r[c]:
                problemas.append(f'{nome}: falta "{c}"')
        if r['link'] and not re.match(r'^https://', r['link']):
            problemas.append(f'{nome}: o link precisa começar com https://')
        for c, n in LIMITES.items():
            if len(r[c]) > n:
                problemas.append(f'{nome}: "{c}" passou de {n} caracteres')
        tudo = ' '.join(r.values())
        if CPF.search(tudo) and not CNPJ.search(tudo):
            problemas.append(f'{nome}: parece ter um CPF; dados pessoais não entram no painel')
        if any(p.search(r['mensagem']) for p in PROIBIDO_NA_MSG):
            problemas.append(f'{nome}: a mensagem fala de preço ou parcelamento; o preço da ARCO não vai na abordagem')
        if not r['id']:
            r['id'] = a.agente.lower() + '-' + hashlib.sha1((r['nome'] + r['link']).encode()).hexdigest()[:10]
        if r['tipo'] == 'Comentário' and not r['id'].startswith('ig-'):
            problemas.append(f'{nome}: comentário precisa do id "ig-<comment_id>"')
        ks = chaves(r)
        if ks & vistos:
            repetidas += 1; continue
        vistos |= ks
        r['encontrado_em'] = agora.isoformat()
        aceitas.append(r)
    if problemas:
        erro(problemas)

    corte = agora - dt.timedelta(days=45)
    def recente(r):
        try:
            return dt.datetime.fromisoformat(r.get('encontrado_em', '')) >= corte
        except ValueError:
            return False
    linhas = aceitas + [{c: str(r.get(c) or '') for c in COLS} for r in velhas if recente(r)]
    linhas.sort(key=lambda r: r['encontrado_em'], reverse=True)
    linhas = linhas[:150]

    # atendente: quem ainda não tem recebe quem estiver com menos oportunidades, e a mensagem sai assinada por ele
    carga = {a: sum(1 for r in linhas if r['responsavel'] == a) for a in ATENDENTES}
    for r in sorted(linhas, key=lambda r: r['encontrado_em']):
        if r['responsavel'] in ATENDENTES:
            continue
        at = min(ATENDENTES, key=lambda x: (carga[x], ATENDENTES.index(x)))
        carga[at] += 1
        r['responsavel'] = at
        r['mensagem'] = re.sub(r'\bSou o GB\b', f'Sou o {at}', r['mensagem'])
        r['mensagem'] = re.sub(r'\bGB · ARCO\b', f'{at} · ARCO', r['mensagem'])

    n = len(aceitas)
    resumo = 'Nada novo' if n == 0 else ('1 nova' if n == 1 else f'{n} novas')
    meta = [{'label': 'Última rodada', 'value': agora.isoformat()}, {'label': 'Nesta rodada', 'value': resumo}]
    if a.obs:
        meta.append({'label': 'Observação', 'value': a.obs[:200]})
    json.dump({'rows': linhas, 'meta': meta}, open(a.saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{resumo} · {repetidas} repetida(s) descartada(s) · {len(linhas)} no arquivo · {a.saida}')


if __name__ == '__main__':
    main()
