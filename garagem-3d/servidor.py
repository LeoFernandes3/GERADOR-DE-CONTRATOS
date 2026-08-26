#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GARAGEM 3D (G3D) — Servidor de precificação e orçamentos.

Backend em Python puro: NÃO precisa instalar nada além do próprio Python.
Guarda os dados em um banco SQLite (arquivo garagem3d.db, nesta mesma pasta)
e entrega a interface web em http://localhost:8000

Para ligar:      python servidor.py
Para desligar:   feche a janela ou aperte Ctrl + C
"""

import json
import os
import re
import shutil
import sqlite3
import sys
import time
import uuid
import webbrowser
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PASTA = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(PASTA, 'garagem3d.db')
INTERFACE = os.path.join(PASTA, 'GaragemG3D.html')
PORTA = int(os.environ.get('PORTA', '8000'))
VERSAO = '1.0'
LIMITE_CORPO = 8 * 1024 * 1024          # 8 MB (a logo vai embutida na configuração)


# =====================================================================
# BANCO DE DADOS
# =====================================================================
ESQUEMA = """
CREATE TABLE IF NOT EXISTS config (
    chave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS impressoras (
    id         TEXT PRIMARY KEY,
    nome       TEXT NOT NULL,
    tipo       TEXT NOT NULL CHECK (tipo IN ('fdm','resina')),
    custo_hora REAL NOT NULL DEFAULT 0,
    potencia   REAL NOT NULL DEFAULT 0,
    valor      REAL NOT NULL DEFAULT 0,
    vida       REAL NOT NULL DEFAULT 0,
    obs        TEXT NOT NULL DEFAULT '',
    criado_em  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS materiais (
    id        TEXT PRIMARY KEY,
    nome      TEXT NOT NULL,
    tipo      TEXT NOT NULL CHECK (tipo IN ('fdm','resina')),
    marca     TEXT NOT NULL DEFAULT '',
    preco     REAL NOT NULL DEFAULT 0,
    obs       TEXT NOT NULL DEFAULT '',
    criado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS orcamentos (
    id           TEXT PRIMARY KEY,
    numero       INTEGER NOT NULL UNIQUE,
    cliente      TEXT NOT NULL DEFAULT '',
    contato      TEXT NOT NULL DEFAULT '',
    data         TEXT NOT NULL,
    prazo        TEXT NOT NULL DEFAULT '',
    obs          TEXT NOT NULL DEFAULT '',
    status       TEXT NOT NULL DEFAULT 'rascunho'
                 CHECK (status IN ('rascunho','enviado','aprovado','recusado')),
    desconto     REAL NOT NULL DEFAULT 0,
    criado_em    TEXT NOT NULL,
    atualizado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS itens (
    id           TEXT PRIMARY KEY,
    orcamento_id TEXT NOT NULL REFERENCES orcamentos(id) ON DELETE CASCADE,
    ordem        INTEGER NOT NULL DEFAULT 0,
    nome         TEXT NOT NULL DEFAULT '',
    tipo         TEXT NOT NULL DEFAULT 'fdm',
    qtd          REAL NOT NULL DEFAULT 1,
    unitario     REAL NOT NULL DEFAULT 0,
    custo_unit   REAL NOT NULL DEFAULT 0,
    detalhe      TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_itens_orc ON itens(orcamento_id);
CREATE INDEX IF NOT EXISTS idx_orc_status ON orcamentos(status);
"""


def conectar():
    con = sqlite3.connect(BANCO, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    con.execute('PRAGMA journal_mode = WAL')
    return con


def agora():
    return datetime.now().isoformat(timespec='seconds')


def hoje():
    return date.today().isoformat()


def novo_id():
    return uuid.uuid4().hex[:12]


def numero(v, padrao=0.0):
    """Aceita 1,50 / 1.50 / 'R$ 1,50' / None e devolve float."""
    if isinstance(v, (int, float)):
        return float(v)
    if v is None:
        return padrao
    t = str(v).strip().replace('R$', '').replace(' ', '')
    if not t:
        return padrao
    if ',' in t and '.' in t:
        t = t.replace('.', '').replace(',', '.')
    elif ',' in t:
        t = t.replace(',', '.')
    try:
        return float(t)
    except ValueError:
        return padrao


def texto(v):
    return '' if v is None else str(v).strip()


# =====================================================================
# CONFIGURAÇÃO E DADOS DE EXEMPLO
# =====================================================================
CONFIG_PADRAO = {
    'empresa': 'Garagem 3D',
    'cnpj': '', 'responsavel': '', 'logo': '',
    'telefone': '(11) 90000-0000',
    'email': 'contato@garagem3d.com.br',
    'kwh': 0.95, 'maoObraHora': 45, 'margem': 60, 'imposto': 6, 'falha': 8,
    'prazo': '7 dias úteis', 'validade': 15,
    'pagamento': '50% na aprovação e 50% na entrega. PIX, cartão ou boleto.',
}
CAMPOS_NUMERICOS = ('kwh', 'maoObraHora', 'margem', 'imposto', 'falha', 'validade')

IMPRESSORAS_EXEMPLO = [
    ('Creality Ender 3 V3', 'fdm', 1.20, 350, 1800, 3000, 'Uso geral, peças médias'),
    ('Bambu Lab A1', 'fdm', 2.00, 300, 3600, 3000, 'Alta velocidade e multicor'),
    ('Elegoo Mars 5 Ultra', 'resina', 1.50, 60, 2200, 2000, 'Miniaturas e alta definição'),
    ('Anycubic Photon M5s', 'resina', 1.80, 70, 2700, 2000, 'Peças maiores em resina'),
]
MATERIAIS_EXEMPLO = [
    ('PLA Branco', 'fdm', '3D Fila', 120, ''),
    ('PLA+ Preto', 'fdm', 'Voolt3D', 145, 'Mais resistente'),
    ('PETG Transparente', 'fdm', 'National3D', 160, 'Peças técnicas'),
    ('ABS Cinza', 'fdm', '3D Lab', 135, ''),
    ('TPU Flexível 95A', 'fdm', 'Sethi3D', 210, 'Impressão lenta'),
    ('Resina Standard Cinza', 'resina', 'Anycubic', 190, ''),
    ('Resina ABS-Like Branca', 'resina', 'Elegoo', 240, 'Mais resistente a impacto'),
    ('Resina Water Washable', 'resina', 'Creality', 220, 'Lavagem com água'),
]


def semear(con):
    """Popula o banco vazio com os cadastros e orçamentos de demonstração."""
    for chave, valor in CONFIG_PADRAO.items():
        con.execute('INSERT OR REPLACE INTO config (chave, valor) VALUES (?,?)',
                    (chave, json.dumps(valor)))

    ids_imp, ids_mat = {}, {}
    for nome, tipo, ch, pot, val, vida, obs in IMPRESSORAS_EXEMPLO:
        i = novo_id()
        ids_imp[nome] = i
        con.execute("""INSERT INTO impressoras (id,nome,tipo,custo_hora,potencia,valor,vida,obs,criado_em)
                       VALUES (?,?,?,?,?,?,?,?,?)""", (i, nome, tipo, ch, pot, val, vida, obs, agora()))
    for nome, tipo, marca, preco, obs in MATERIAIS_EXEMPLO:
        i = novo_id()
        ids_mat[nome] = i
        con.execute("""INSERT INTO materiais (id,nome,tipo,marca,preco,obs,criado_em)
                       VALUES (?,?,?,?,?,?,?)""", (i, nome, tipo, marca, preco, obs, agora()))

    def dia(delta):
        return (date.today() + timedelta(days=delta)).isoformat()

    exemplos = [
        (1001, 'Ana Paula Souza', '(11) 97777-1234', dia(-6), '5 dias úteis', 'aprovado', 0,
         'Peças pintadas manualmente. Entrega no escritório da cliente.',
         [('Miniatura personalizada 8 cm', 'resina', 12, 41.90, 15.13,
           {'material': 'Resina ABS-Like Branca', 'impressora': 'Elegoo Mars 5 Ultra',
            'consumo': 28, 'horas': 3.5, 'margem': 60, 'imposto': 6})]),
        (1002, 'Mecânica Ferraz Ltda', 'compras@ferraz.com.br', dia(-2), '10 dias úteis', 'enviado', 20,
         'Protótipo funcional em PETG. Tolerância de ±0,2 mm.',
         [('Suporte de sensor', 'fdm', 30, 18.40, 6.80,
           {'material': 'PETG Transparente', 'impressora': 'Bambu Lab A1',
            'consumo': 22, 'horas': 1.2, 'margem': 60, 'imposto': 6}),
          ('Gabarito de montagem', 'fdm', 4, 96.00, 35.50,
           {'material': 'ABS Cinza', 'impressora': 'Creality Ender 3 V3',
            'consumo': 180, 'horas': 9, 'margem': 60, 'imposto': 6})]),
        (1003, 'Escola Criativa', '(11) 3333-2020', hoje(), '15 dias úteis', 'rascunho', 0,
         'Kit didático para aulas de robótica.',
         [('Engrenagem educativa', 'fdm', 60, 9.70, 3.55,
           {'material': 'PLA Branco', 'impressora': 'Creality Ender 3 V3',
            'consumo': 14, 'horas': 0.6, 'margem': 60, 'imposto': 6})]),
    ]
    for num, cli, cont, dt, prazo, status, desc, obs, itens in exemplos:
        oid = novo_id()
        con.execute("""INSERT INTO orcamentos
                       (id,numero,cliente,contato,data,prazo,obs,status,desconto,criado_em,atualizado_em)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (oid, num, cli, cont, dt, prazo, obs, status, desc, agora(), agora()))
        for ordem, (nome, tipo, qtd, unit, custo, det) in enumerate(itens):
            con.execute("""INSERT INTO itens (id,orcamento_id,ordem,nome,tipo,qtd,unitario,custo_unit,detalhe)
                           VALUES (?,?,?,?,?,?,?,?,?)""",
                        (novo_id(), oid, ordem, nome, tipo, qtd, unit, custo, json.dumps(det, ensure_ascii=False)))
    con.commit()


def preparar_banco():
    novo = not os.path.exists(BANCO)
    con = conectar()
    con.executescript(ESQUEMA)
    con.commit()
    if con.execute('SELECT COUNT(*) FROM config').fetchone()[0] == 0:
        semear(con)
        print('  Banco criado com os dados de exemplo.')
    elif novo:
        con.commit()
    con.close()


# =====================================================================
# LEITURA / ESCRITA DOS RECURSOS
# =====================================================================
def ler_config(con):
    cfg = dict(CONFIG_PADRAO)
    for linha in con.execute('SELECT chave, valor FROM config'):
        try:
            cfg[linha['chave']] = json.loads(linha['valor'])
        except (ValueError, TypeError):
            cfg[linha['chave']] = linha['valor']
    return cfg


def gravar_config(con, dados):
    cfg = ler_config(con)
    for chave, valor in (dados or {}).items():
        if chave in CAMPOS_NUMERICOS:
            valor = numero(valor)
        elif isinstance(valor, str):
            valor = valor.strip()
        cfg[chave] = valor
        con.execute('INSERT OR REPLACE INTO config (chave, valor) VALUES (?,?)',
                    (chave, json.dumps(valor, ensure_ascii=False)))
    con.commit()
    return cfg


def impressora_json(l):
    return {'id': l['id'], 'nome': l['nome'], 'tipo': l['tipo'], 'custoHora': l['custo_hora'],
            'potencia': l['potencia'], 'valor': l['valor'], 'vida': l['vida'], 'obs': l['obs']}


def material_json(l):
    return {'id': l['id'], 'nome': l['nome'], 'tipo': l['tipo'], 'marca': l['marca'],
            'preco': l['preco'], 'obs': l['obs']}


def ler_impressoras(con):
    return [impressora_json(l) for l in
            con.execute('SELECT * FROM impressoras ORDER BY tipo, nome')]


def ler_materiais(con):
    return [material_json(l) for l in
            con.execute('SELECT * FROM materiais ORDER BY tipo, nome')]


def tipo_valido(v):
    return v if v in ('fdm', 'resina') else 'fdm'


def gravar_impressora(con, ident, d):
    dados = (texto(d.get('nome')) or 'Sem nome', tipo_valido(d.get('tipo')),
             numero(d.get('custoHora')), numero(d.get('potencia')),
             numero(d.get('valor')), numero(d.get('vida')), texto(d.get('obs')))
    if ident:
        con.execute("""UPDATE impressoras SET nome=?,tipo=?,custo_hora=?,potencia=?,valor=?,vida=?,obs=?
                       WHERE id=?""", dados + (ident,))
    else:
        ident = texto(d.get('id')) or novo_id()
        con.execute("""INSERT INTO impressoras (nome,tipo,custo_hora,potencia,valor,vida,obs,id,criado_em)
                       VALUES (?,?,?,?,?,?,?,?,?)""", dados + (ident, agora()))
    con.commit()
    return impressora_json(con.execute('SELECT * FROM impressoras WHERE id=?', (ident,)).fetchone())


def gravar_material(con, ident, d):
    dados = (texto(d.get('nome')) or 'Sem nome', tipo_valido(d.get('tipo')),
             texto(d.get('marca')), numero(d.get('preco')), texto(d.get('obs')))
    if ident:
        con.execute('UPDATE materiais SET nome=?,tipo=?,marca=?,preco=?,obs=? WHERE id=?',
                    dados + (ident,))
    else:
        ident = texto(d.get('id')) or novo_id()
        con.execute("""INSERT INTO materiais (nome,tipo,marca,preco,obs,id,criado_em)
                       VALUES (?,?,?,?,?,?,?)""", dados + (ident, agora()))
    con.commit()
    return material_json(con.execute('SELECT * FROM materiais WHERE id=?', (ident,)).fetchone())


def orcamento_json(con, linha):
    itens = []
    for i in con.execute('SELECT * FROM itens WHERE orcamento_id=? ORDER BY ordem', (linha['id'],)):
        try:
            detalhe = json.loads(i['detalhe'])
        except (ValueError, TypeError):
            detalhe = {}
        itens.append({'id': i['id'], 'nome': i['nome'], 'tipo': i['tipo'], 'qtd': i['qtd'],
                      'unitario': i['unitario'], 'custoUnit': i['custo_unit'], 'detalhe': detalhe})
    return {'id': linha['id'], 'numero': linha['numero'], 'cliente': linha['cliente'],
            'contato': linha['contato'], 'data': linha['data'], 'prazo': linha['prazo'],
            'obs': linha['obs'], 'status': linha['status'], 'desconto': linha['desconto'],
            'criadoEm': linha['criado_em'], 'atualizadoEm': linha['atualizado_em'], 'itens': itens}


def ler_orcamentos(con):
    return [orcamento_json(con, l) for l in
            con.execute('SELECT * FROM orcamentos ORDER BY numero DESC')]


def buscar_orcamento(con, ident):
    l = con.execute('SELECT * FROM orcamentos WHERE id=?', (ident,)).fetchone()
    return orcamento_json(con, l) if l else None


def proximo_numero(con):
    maximo = con.execute('SELECT MAX(numero) FROM orcamentos').fetchone()[0]
    return max(1000, maximo or 1000) + 1


def status_valido(v):
    return v if v in ('rascunho', 'enviado', 'aprovado', 'recusado') else 'rascunho'


def gravar_itens(con, orc_id, itens):
    con.execute('DELETE FROM itens WHERE orcamento_id=?', (orc_id,))
    for ordem, it in enumerate(itens or []):
        con.execute("""INSERT INTO itens (id,orcamento_id,ordem,nome,tipo,qtd,unitario,custo_unit,detalhe)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (texto(it.get('id')) or novo_id(), orc_id, ordem,
                     texto(it.get('nome')), tipo_valido(it.get('tipo')),
                     max(1.0, numero(it.get('qtd'), 1)), numero(it.get('unitario')),
                     numero(it.get('custoUnit')),
                     json.dumps(it.get('detalhe') or {}, ensure_ascii=False)))


def criar_orcamento(con, d):
    ident = texto(d.get('id')) or novo_id()
    num = int(numero(d.get('numero'))) or proximo_numero(con)
    if con.execute('SELECT 1 FROM orcamentos WHERE numero=?', (num,)).fetchone():
        num = proximo_numero(con)
    con.execute("""INSERT INTO orcamentos
                   (id,numero,cliente,contato,data,prazo,obs,status,desconto,criado_em,atualizado_em)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (ident, num, texto(d.get('cliente')), texto(d.get('contato')),
                 texto(d.get('data')) or hoje(), texto(d.get('prazo')), texto(d.get('obs')),
                 status_valido(d.get('status')), numero(d.get('desconto')), agora(), agora()))
    gravar_itens(con, ident, d.get('itens'))
    con.commit()
    return buscar_orcamento(con, ident)


def atualizar_orcamento(con, ident, d):
    if not con.execute('SELECT 1 FROM orcamentos WHERE id=?', (ident,)).fetchone():
        return None
    con.execute("""UPDATE orcamentos SET cliente=?,contato=?,data=?,prazo=?,obs=?,status=?,
                   desconto=?,atualizado_em=? WHERE id=?""",
                (texto(d.get('cliente')), texto(d.get('contato')), texto(d.get('data')) or hoje(),
                 texto(d.get('prazo')), texto(d.get('obs')), status_valido(d.get('status')),
                 numero(d.get('desconto')), agora(), ident))
    gravar_itens(con, ident, d.get('itens'))
    con.commit()
    return buscar_orcamento(con, ident)


def duplicar_orcamento(con, ident):
    base = buscar_orcamento(con, ident)
    if not base:
        return None
    base['id'] = novo_id()
    base['numero'] = proximo_numero(con)
    base['data'] = hoje()
    base['status'] = 'rascunho'
    for it in base['itens']:
        it['id'] = novo_id()
    return criar_orcamento(con, base)


def ler_tudo(con):
    return {'config': ler_config(con), 'impressoras': ler_impressoras(con),
            'materiais': ler_materiais(con), 'orcamentos': ler_orcamentos(con)}


def limpar_tudo(con):
    for tabela in ('itens', 'orcamentos', 'materiais', 'impressoras', 'config'):
        con.execute('DELETE FROM ' + tabela)
    con.commit()


def restaurar(con, dados):
    """Substitui todo o conteúdo do banco por um backup enviado pela interface."""
    if not isinstance(dados, dict) or 'config' not in dados:
        raise ValueError('Arquivo de backup inválido.')
    if os.path.exists(BANCO):                      # segurança: guarda o banco anterior
        shutil.copy2(BANCO, BANCO + '.antes-da-restauracao')
    limpar_tudo(con)
    gravar_config(con, dados.get('config') or {})
    for i in dados.get('impressoras') or []:
        gravar_impressora(con, None, i)
    for m in dados.get('materiais') or []:
        gravar_material(con, None, m)
    for o in dados.get('orcamentos') or []:
        criar_orcamento(con, o)
    con.commit()
    return ler_tudo(con)


# =====================================================================
# MOTOR DE CÁLCULO
# Espelha exatamente a conta feita na tela (interface em JavaScript).
# =====================================================================
def calcular(e):
    qtd = max(1, int(round(numero(e.get('qtd'), 1) or 1)))

    consumo = numero(e.get('consumo'))
    consumo_total = consumo if e.get('consumoModo') == 'total' else consumo * qtd
    custo_material = (consumo_total / 1000.0) * numero(e.get('precoMaterial'))

    horas_unit = numero(e.get('tempoH')) + numero(e.get('tempoM')) / 60.0
    horas = horas_unit if e.get('tempoModo') == 'total' else horas_unit * qtd

    custo_energia = (numero(e.get('potencia')) / 1000.0) * horas * numero(e.get('kwh'))
    custo_maquina = horas * numero(e.get('custoHora'))
    custo_mao_obra = numero(e.get('maoObraH')) * numero(e.get('maoObraValor'))
    custo_extra = numero(e.get('adicionais'))

    subtotal = custo_material + custo_energia + custo_maquina + custo_mao_obra + custo_extra
    p_falha = min(max(numero(e.get('falha')), 0.0), 90.0) / 100.0
    perdas = subtotal * p_falha

    custo_producao = subtotal + perdas
    p_imposto = min(max(numero(e.get('imposto')), 0.0), 90.0) / 100.0
    p_margem = max(numero(e.get('margem')), 0.0) / 100.0

    # O preço embute a margem sobre o custo e ainda cobre os impostos que
    # incidem sobre o próprio valor de venda.
    preco_total = custo_producao * (1 + p_margem) / (1 - p_imposto)
    imposto_valor = preco_total * p_imposto
    lucro = preco_total - custo_producao - imposto_valor

    return {
        'qtd': qtd, 'horasTotais': horas, 'consumoTotal': consumo_total,
        'custos': {'material': custo_material, 'energia': custo_energia, 'maquina': custo_maquina,
                   'maoObra': custo_mao_obra, 'extra': custo_extra, 'perdas': perdas},
        'custoProducao': custo_producao, 'custoUnitario': custo_producao / qtd,
        'impostoValor': imposto_valor, 'precoTotal': preco_total,
        'precoUnitario': preco_total / qtd, 'lucro': lucro, 'lucroUnitario': lucro / qtd,
        'margemLiquida': (lucro / preco_total * 100.0) if preco_total > 0 else 0.0,
    }


def totais_orcamento(o):
    bruto = sum(numero(i.get('qtd')) * numero(i.get('unitario')) for i in o.get('itens', []))
    custo = sum(numero(i.get('qtd')) * numero(i.get('custoUnit')) for i in o.get('itens', []))
    desconto = min(numero(o.get('desconto')), bruto)
    return {'bruto': bruto, 'desconto': desconto, 'total': bruto - desconto,
            'custo': custo, 'lucro': bruto - desconto - custo}


def resumo(con):
    orcs = ler_orcamentos(con)
    contagem = {'rascunho': 0, 'enviado': 0, 'aprovado': 0, 'recusado': 0}
    aprovado = aberto = lucro = 0.0
    for o in orcs:
        t = totais_orcamento(o)
        contagem[o['status']] = contagem.get(o['status'], 0) + 1
        if o['status'] == 'aprovado':
            aprovado += t['total']
            lucro += t['lucro']
        elif o['status'] in ('enviado', 'rascunho'):
            aberto += t['total']
    fechados = contagem['aprovado']
    return {
        'orcamentos': len(orcs), 'porStatus': contagem,
        'vendasAprovadas': round(aprovado, 2), 'emAberto': round(aberto, 2),
        'lucroEstimado': round(lucro, 2),
        'ticketMedio': round(aprovado / fechados, 2) if fechados else 0.0,
        'impressoras': con.execute('SELECT COUNT(*) FROM impressoras').fetchone()[0],
        'materiais': con.execute('SELECT COUNT(*) FROM materiais').fetchone()[0],
    }


# =====================================================================
# SERVIDOR HTTP
# =====================================================================
ROTAS = [
    ('GET',    r'^/api/saude$'),
    ('GET',    r'^/api/dados$'),
    ('GET',    r'^/api/config$'),
    ('PUT',    r'^/api/config$'),
    ('GET',    r'^/api/(impressoras|materiais|orcamentos)$'),
    ('POST',   r'^/api/(impressoras|materiais|orcamentos)$'),
    ('GET',    r'^/api/(impressoras|materiais|orcamentos)/([\w-]+)$'),
    ('PUT',    r'^/api/(impressoras|materiais|orcamentos)/([\w-]+)$'),
    ('DELETE', r'^/api/(impressoras|materiais|orcamentos)/([\w-]+)$'),
    ('POST',   r'^/api/orcamentos/([\w-]+)/duplicar$'),
    ('POST',   r'^/api/calcular$'),
    ('GET',    r'^/api/resumo$'),
    ('GET',    r'^/api/backup$'),
    ('POST',   r'^/api/restaurar$'),
    ('POST',   r'^/api/recomecar$'),
]


class ErroHTTP(Exception):
    def __init__(self, codigo, mensagem):
        super().__init__(mensagem)
        self.codigo = codigo
        self.mensagem = mensagem


class Manipulador(BaseHTTPRequestHandler):
    server_version = 'GaragemG3D/' + VERSAO
    protocol_version = 'HTTP/1.1'

    # ---------- utilidades de resposta ----------
    def responder(self, codigo, corpo=b'', tipo='application/json; charset=utf-8'):
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(corpo)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        if self.command != 'HEAD' and corpo:
            self.wfile.write(corpo)

    def json(self, dados, codigo=200):
        self.responder(codigo, json.dumps(dados, ensure_ascii=False).encode('utf-8'))

    def erro(self, codigo, mensagem):
        self.responder(codigo, json.dumps({'erro': mensagem}, ensure_ascii=False).encode('utf-8'))

    def corpo_json(self):
        tamanho = int(self.headers.get('Content-Length') or 0)
        if tamanho <= 0:
            return {}
        if tamanho > LIMITE_CORPO:
            raise ErroHTTP(413, 'Conteúdo grande demais.')
        try:
            return json.loads(self.rfile.read(tamanho).decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            raise ErroHTTP(400, 'JSON inválido.')

    def log_message(self, formato, *args):     # log enxuto, em português
        if self.path.startswith('/api/') or self.path in ('/', '/index.html'):
            print('  %s %s' % (self.command, self.path))

    # ---------- verbos ----------
    def do_GET(self):
        self.atender('GET')

    def do_HEAD(self):
        self.atender('GET')

    def do_POST(self):
        self.atender('POST')

    def do_PUT(self):
        self.atender('PUT')

    def do_DELETE(self):
        self.atender('DELETE')

    def atender(self, metodo):
        caminho = self.path.split('?')[0].rstrip('/') or '/'
        try:
            if not caminho.startswith('/api'):
                return self.arquivo(caminho)
            for verbo, padrao in ROTAS:
                m = re.match(padrao, caminho)
                if m and verbo == metodo:
                    return self.api(caminho, metodo, m)
            if any(re.match(p, caminho) for _, p in ROTAS):
                raise ErroHTTP(405, 'Método não permitido para este endereço.')
            raise ErroHTTP(404, 'Endereço não encontrado.')
        except ErroHTTP as e:
            self.erro(e.codigo, e.mensagem)
        except Exception as e:                              # nunca derruba o servidor
            import traceback
            traceback.print_exc()
            self.erro(500, 'Erro interno: %s' % e)

    # ---------- interface web ----------
    def arquivo(self, caminho):
        if caminho in ('/', '/index.html'):
            if not os.path.exists(INTERFACE):
                raise ErroHTTP(404, 'Arquivo GaragemG3D.html não encontrado na pasta do servidor.')
            with open(INTERFACE, 'rb') as f:
                return self.responder(200, f.read(), 'text/html; charset=utf-8')
        if caminho == '/favicon.ico':
            return self.responder(204)
        raise ErroHTTP(404, 'Arquivo não encontrado.')

    # ---------- API ----------
    def api(self, caminho, metodo, m):
        con = conectar()
        try:
            grupos = m.groups()
            recurso = grupos[0] if grupos else None
            ident = grupos[1] if len(grupos) > 1 else None

            if caminho == '/api/saude':
                return self.json({'ok': True, 'versao': VERSAO, 'banco': os.path.basename(BANCO)})
            if caminho == '/api/dados':
                return self.json(ler_tudo(con))
            if caminho == '/api/resumo':
                return self.json(resumo(con))
            if caminho == '/api/backup':
                return self.json(ler_tudo(con))
            if caminho == '/api/calcular':
                return self.json(calcular(self.corpo_json()))
            if caminho == '/api/restaurar':
                try:
                    return self.json(restaurar(con, self.corpo_json()))
                except ValueError as e:
                    raise ErroHTTP(400, str(e))
            if caminho == '/api/recomecar':
                limpar_tudo(con)
                semear(con)
                return self.json(ler_tudo(con))
            if caminho == '/api/config':
                if metodo == 'GET':
                    return self.json(ler_config(con))
                return self.json(gravar_config(con, self.corpo_json()))
            if caminho.endswith('/duplicar'):
                novo = duplicar_orcamento(con, m.group(1))
                if not novo:
                    raise ErroHTTP(404, 'Orçamento não encontrado.')
                return self.json(novo, 201)

            leitores = {'impressoras': ler_impressoras, 'materiais': ler_materiais,
                        'orcamentos': ler_orcamentos}

            if metodo == 'GET' and ident is None:
                return self.json(leitores[recurso](con))

            if metodo == 'GET':
                if recurso == 'orcamentos':
                    achado = buscar_orcamento(con, ident)
                else:
                    tabela = con.execute('SELECT * FROM %s WHERE id=?' % recurso, (ident,)).fetchone()
                    achado = (impressora_json if recurso == 'impressoras' else material_json)(tabela) if tabela else None
                if not achado:
                    raise ErroHTTP(404, 'Registro não encontrado.')
                return self.json(achado)

            if metodo == 'DELETE':
                cur = con.execute('DELETE FROM %s WHERE id=?' % recurso, (ident,))
                con.commit()
                if cur.rowcount == 0:
                    raise ErroHTTP(404, 'Registro não encontrado.')
                return self.responder(204)

            dados = self.corpo_json()
            if recurso == 'orcamentos':
                if metodo == 'POST':
                    return self.json(criar_orcamento(con, dados), 201)
                atualizado = atualizar_orcamento(con, ident, dados)
                if not atualizado:
                    raise ErroHTTP(404, 'Orçamento não encontrado.')
                return self.json(atualizado)

            gravador = gravar_impressora if recurso == 'impressoras' else gravar_material
            if metodo == 'POST':
                return self.json(gravador(con, None, dados), 201)
            if not con.execute('SELECT 1 FROM %s WHERE id=?' % recurso, (ident,)).fetchone():
                raise ErroHTTP(404, 'Registro não encontrado.')
            return self.json(gravador(con, ident, dados))
        finally:
            con.close()


def principal():
    abrir = '--sem-navegador' not in sys.argv
    print('')
    print('  ===========================================')
    print('   GARAGEM 3D  ·  Precificação e Orçamentos')
    print('  ===========================================')
    print('  Preparando o banco de dados...')
    preparar_banco()

    porta = PORTA
    servidor = None
    for tentativa in range(10):                 # se a porta estiver ocupada, tenta a seguinte
        try:
            servidor = ThreadingHTTPServer(('0.0.0.0', porta), Manipulador)
            break
        except OSError:
            porta += 1
    if servidor is None:
        print('  Não foi possível abrir nenhuma porta livre. Feche outros programas e tente de novo.')
        return 1

    endereco = 'http://localhost:%d' % porta
    print('  Banco: %s' % BANCO)
    print('')
    print('  ABRA NO NAVEGADOR:  %s' % endereco)
    print('  (para usar em outro aparelho da mesma rede, troque "localhost" pelo IP deste computador)')
    print('')
    print('  Para desligar, aperte Ctrl + C ou feche esta janela.')
    print('  -------------------------------------------')
    if abrir:
        try:
            webbrowser.open(endereco)
        except Exception:
            pass
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print('\n  Servidor desligado. Até logo!')
    finally:
        servidor.server_close()
    return 0


if __name__ == '__main__':
    sys.exit(principal())
