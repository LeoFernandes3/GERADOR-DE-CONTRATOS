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
import urllib.parse
import uuid
import webbrowser
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PASTA = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(PASTA, 'garagem3d.db')
def achar_interface():
    """A interface pode estar ao lado do servidor ou uma pasta acima
    (é o caso quando o site também é publicado na web, com ela na raiz)."""
    for caminho in (os.path.join(PASTA, 'GaragemG3D.html'),
                    os.path.join(PASTA, 'index.html'),
                    os.path.join(os.path.dirname(PASTA), 'index.html'),
                    os.path.join(os.path.dirname(PASTA), 'GaragemG3D.html')):
        if os.path.exists(caminho):
            return caminho
    return os.path.join(PASTA, 'GaragemG3D.html')


INTERFACE = achar_interface()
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

-- ------------------------------------------------------------------
-- Clientes, pedidos, fluxo de caixa e estoque
-- ------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS clientes (
    id        TEXT PRIMARY KEY,
    nome      TEXT NOT NULL,
    telefone  TEXT NOT NULL DEFAULT '',
    email     TEXT NOT NULL DEFAULT '',
    documento TEXT NOT NULL DEFAULT '',
    endereco  TEXT NOT NULL DEFAULT '',
    obs       TEXT NOT NULL DEFAULT '',
    criado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pedidos (
    id            TEXT PRIMARY KEY,
    numero        INTEGER NOT NULL UNIQUE,
    cliente_id    TEXT REFERENCES clientes(id) ON DELETE SET NULL,
    data          TEXT NOT NULL,
    entrega       TEXT NOT NULL DEFAULT '',
    status        TEXT NOT NULL DEFAULT 'afazer'
                  CHECK (status IN ('afazer','imprimindo','pronto','entregue','cancelado')),
    desconto      REAL NOT NULL DEFAULT 0,
    obs           TEXT NOT NULL DEFAULT '',
    criado_em     TEXT NOT NULL,
    atualizado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pedido_itens (
    id          TEXT PRIMARY KEY,
    pedido_id   TEXT NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
    ordem       INTEGER NOT NULL DEFAULT 0,
    nome        TEXT NOT NULL DEFAULT '',
    tipo        TEXT NOT NULL DEFAULT 'fdm',
    qtd         REAL NOT NULL DEFAULT 1,
    unitario    REAL NOT NULL DEFAULT 0,
    custo_unit  REAL NOT NULL DEFAULT 0,
    material_id TEXT REFERENCES materiais(id) ON DELETE SET NULL,
    consumo     REAL NOT NULL DEFAULT 0,   -- gramas (FDM) ou ml (resina), por unidade
    horas       REAL NOT NULL DEFAULT 0    -- tempo de impressao por unidade
);
CREATE TABLE IF NOT EXISTS despesas_fixas (
    id        TEXT PRIMARY KEY,
    descricao TEXT NOT NULL,
    categoria TEXT NOT NULL DEFAULT 'Outros',
    valor     REAL NOT NULL DEFAULT 0,
    dia       INTEGER NOT NULL DEFAULT 5,
    ativa     INTEGER NOT NULL DEFAULT 1,
    inicio    TEXT NOT NULL DEFAULT '',
    criado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lancamentos (
    id          TEXT PRIMARY KEY,
    tipo        TEXT NOT NULL CHECK (tipo IN ('entrada','saida')),
    data        TEXT NOT NULL,
    valor       REAL NOT NULL DEFAULT 0,
    categoria   TEXT NOT NULL DEFAULT '',
    descricao   TEXT NOT NULL DEFAULT '',
    forma       TEXT NOT NULL DEFAULT '',
    pedido_id   TEXT REFERENCES pedidos(id) ON DELETE CASCADE,
    material_id TEXT REFERENCES materiais(id) ON DELETE SET NULL,
    quantidade  REAL NOT NULL DEFAULT 0,   -- kg ou L, quando e compra de material
    criado_em   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS estoque_mov (
    id            TEXT PRIMARY KEY,
    material_id   TEXT NOT NULL REFERENCES materiais(id) ON DELETE CASCADE,
    data          TEXT NOT NULL,
    tipo          TEXT NOT NULL CHECK (tipo IN ('entrada','saida','ajuste')),
    quantidade    REAL NOT NULL DEFAULT 0,  -- sempre em kg (FDM) ou L (resina)
    motivo        TEXT NOT NULL DEFAULT '',
    pedido_id     TEXT REFERENCES pedidos(id) ON DELETE CASCADE,
    lancamento_id TEXT REFERENCES lancamentos(id) ON DELETE CASCADE,
    criado_em     TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pitens_ped   ON pedido_itens(pedido_id);
CREATE INDEX IF NOT EXISTS idx_ped_status   ON pedidos(status);
CREATE INDEX IF NOT EXISTS idx_ped_cliente  ON pedidos(cliente_id);
CREATE INDEX IF NOT EXISTS idx_lanc_data    ON lancamentos(data);
CREATE INDEX IF NOT EXISTS idx_lanc_pedido  ON lancamentos(pedido_id);
CREATE INDEX IF NOT EXISTS idx_mov_material ON estoque_mov(material_id);
CREATE INDEX IF NOT EXISTS idx_mov_pedido   ON estoque_mov(pedido_id);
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
    'empresa': 'Garagem 3D Studio',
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

    # ---------- clientes, pedidos, caixa e estoque de demonstração ----------
    clientes = {}
    for nome, tel, mail, doc in [
            ('Ana Paula Souza', '(11) 97777-1234', 'ana.souza@email.com', ''),
            ('Mecânica Ferraz Ltda', '(11) 3232-8080', 'compras@ferraz.com.br', '12.345.678/0001-90'),
            ('Escola Criativa', '(11) 3333-2020', 'contato@escolacriativa.com.br', ''),
            ('Auto Peças Silva', '(11) 95555-4444', '', '')]:
        cid = novo_id()
        clientes[nome] = cid
        con.execute("""INSERT INTO clientes (id,nome,telefone,email,documento,endereco,obs,criado_em)
                       VALUES (?,?,?,?,?,'','',?)""", (cid, nome, tel, mail, doc, agora()))

    # liga os orçamentos de exemplo às fichas recém-criadas
    for nome, cid in clientes.items():
        con.execute('UPDATE orcamentos SET cliente_id=? WHERE cliente=?', (cid, nome))

    # estoque inicial comprado
    compras = [('PLA Branco', 3.0, 360.0, -25), ('PLA+ Preto', 2.0, 290.0, -25),
               ('PETG Transparente', 1.0, 160.0, -18), ('ABS Cinza', 1.0, 135.0, -18),
               ('Resina Standard Cinza', 2.0, 380.0, -20), ('Resina ABS-Like Branca', 1.0, 240.0, -12)]
    for nome, qtd, valor, quando in compras:
        mid = ids_mat.get(nome)
        if not mid:
            continue
        data = dia(quando)
        lanc = novo_id()
        con.execute("""INSERT INTO lancamentos
                       (id,tipo,data,valor,categoria,descricao,forma,pedido_id,material_id,
                        quantidade,criado_em,fixa_id,competencia)
                       VALUES (?,'saida',?,?,'Material',?,'PIX',NULL,?,?,?,NULL,NULL)""",
                    (lanc, data, valor, 'Compra de %s' % nome, mid, qtd, agora()))
        con.execute("""INSERT INTO estoque_mov
                       (id,material_id,data,tipo,quantidade,motivo,pedido_id,lancamento_id,criado_em)
                       VALUES (?,?,?,'entrada',?,'Compra',NULL,?,?)""",
                    (novo_id(), mid, data, qtd, lanc, agora()))
        con.execute('UPDATE materiais SET minimo=? WHERE id=?',
                    (0.5 if nome.startswith('Resina') else 1.0, mid))

    # pedidos já vendidos
    pedidos_exemplo = [
        (101, 'Ana Paula Souza', dia(-12), dia(-5), 'entregue', 0,
         'Miniaturas pintadas à mão. Entregue no escritório.',
         [('Miniatura personalizada 8 cm', 'resina', 'Resina ABS-Like Branca', 12, 41.90, 15.13, 28, 3.5)],
         [(dia(-12), 251.40, 'PIX'), (dia(-5), 251.40, 'PIX')]),
        (102, 'Mecânica Ferraz Ltda', dia(-6), dia(2), 'imprimindo', 30,
         'Protótipo funcional. Tolerância de ±0,2 mm.',
         [('Suporte de sensor', 'fdm', 'PETG Transparente', 30, 18.40, 6.80, 22, 1.2),
          ('Gabarito de montagem', 'fdm', 'ABS Cinza', 4, 96.00, 35.50, 180, 9)],
         [(dia(-6), 450.00, 'Transferência')]),
        (103, 'Auto Peças Silva', dia(-2), dia(5), 'afazer', 0,
         'Peças em vermelho, com acabamento lixado.',
         [('Suporte de farol auxiliar', 'fdm', 'PLA+ Preto', 6, 49.33, 18.90, 64, 2.67)],
         []),
    ]
    for num, cliente, data, entrega, status, desconto, obs, itens, pagos in pedidos_exemplo:
        pid = novo_id()
        con.execute("""INSERT INTO pedidos
                       (id,numero,cliente_id,data,entrega,status,desconto,obs,criado_em,atualizado_em)
                       VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (pid, num, clientes.get(cliente), data, entrega, status, desconto, obs,
                     agora(), agora()))
        for ordem, (nome, tipo, material, qtd, unit, custo, consumo, horas) in enumerate(itens):
            con.execute("""INSERT INTO pedido_itens
                           (id,pedido_id,ordem,nome,tipo,qtd,unitario,custo_unit,material_id,consumo,horas)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                        (novo_id(), pid, ordem, nome, tipo, qtd, unit, custo,
                         ids_mat.get(material), consumo, horas))
            if status in ('imprimindo', 'pronto', 'entregue') and ids_mat.get(material):
                con.execute("""INSERT INTO estoque_mov
                               (id,material_id,data,tipo,quantidade,motivo,pedido_id,lancamento_id,criado_em)
                               VALUES (?,?,?,'saida',?,?,?,NULL,?)""",
                            (novo_id(), ids_mat[material], data, consumo * qtd / 1000.0,
                             'Pedido #%d' % num, pid, agora()))
        for quando, valor, forma in pagos:
            con.execute("""INSERT INTO lancamentos
                           (id,tipo,data,valor,categoria,descricao,forma,pedido_id,material_id,
                            quantidade,criado_em,fixa_id,competencia)
                           VALUES (?,'entrada',?,?,'Venda',?,?,?,NULL,0,?,NULL,NULL)""",
                        (novo_id(), quando, valor, 'Pedido #%d — %s' % (num, cliente), forma,
                         pid, agora()))

    # algumas despesas do dia a dia e uma conta fixa
    for quando, valor, categoria, descricao in [
            (dia(-20), 180.00, 'Energia', 'Conta de luz'),
            (dia(-15), 90.00, 'Manutenção', 'Bicos e correias de reposição'),
            (dia(-8), 120.00, 'Marketing', 'Impulsionamento no Instagram')]:
        con.execute("""INSERT INTO lancamentos
                       (id,tipo,data,valor,categoria,descricao,forma,pedido_id,material_id,
                        quantidade,criado_em,fixa_id,competencia)
                       VALUES (?,'saida',?,?,?,?,'',NULL,NULL,0,?,NULL,NULL)""",
                    (novo_id(), quando, valor, categoria, descricao, agora()))

    fixa = novo_id()
    con.execute("""INSERT INTO despesas_fixas (id,descricao,categoria,valor,dia,ativa,inicio,criado_em)
                   VALUES (?,'Internet da oficina','Outros',129.90,10,1,?,?)""",
                (fixa, dia(-60)[:7], agora()))
    con.commit()



COLUNAS_NOVAS = [
    ('materiais', 'minimo', 'REAL NOT NULL DEFAULT 0'),
    ('orcamentos', 'cliente_id', 'TEXT'),
    ('lancamentos', 'fixa_id', 'TEXT'),
    ('lancamentos', 'competencia', 'TEXT'),
    ('pedido_itens', 'impressora_id', 'TEXT'),
    ('pedidos', 'orcamento_id', 'TEXT'),
]


def migrar(con):
    """Prepara bancos criados por versoes anteriores. Seguro de repetir."""
    for tabela, coluna, tipo in COLUNAS_NOVAS:
        existentes = [c['name'] for c in con.execute('PRAGMA table_info(%s)' % tabela)]
        if coluna not in existentes:
            con.execute('ALTER TABLE %s ADD COLUMN %s %s' % (tabela, coluna, tipo))
            print('  Banco atualizado: %s.%s' % (tabela, coluna))
    # Cada despesa fixa so pode gerar um lancamento por mes.
    con.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_lanc_fixa '
                'ON lancamentos(fixa_id, competencia) WHERE fixa_id IS NOT NULL')

    # Cada nome de cliente ja digitado nos orcamentos ganha uma ficha propria.
    criados = 0
    for linha in con.execute("""SELECT DISTINCT cliente, contato FROM orcamentos
                                WHERE cliente_id IS NULL AND TRIM(cliente) <> ''""").fetchall():
        nome = linha['cliente'].strip()
        antes = con.execute('SELECT 1 FROM clientes WHERE LOWER(nome)=LOWER(?)', (nome,)).fetchone()
        cid = achar_ou_criar_cliente(con, nome, linha['contato'])
        criados += 0 if antes else 1
        con.execute("""UPDATE orcamentos SET cliente_id=?
                       WHERE cliente_id IS NULL AND LOWER(cliente)=LOWER(?)""", (cid, nome))
    if criados:
        print('  %d ficha(s) de cliente criada(s) a partir dos orcamentos.' % criados)
    con.commit()


def preparar_banco():
    con = conectar()
    con.executescript(ESQUEMA)
    con.commit()
    migrar(con)
    if con.execute('SELECT COUNT(*) FROM config').fetchone()[0] == 0:
        semear(con)
        print('  Banco criado com os dados de exemplo.')
    migrar(con)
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
    chaves = linha.keys()
    return {'id': linha['id'], 'numero': linha['numero'], 'cliente': linha['cliente'],
            'clienteId': linha['cliente_id'] if 'cliente_id' in chaves else None,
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
    # O nome digitado no orçamento vira ficha de cliente na hora.
    cid = texto(d.get('clienteId')) or achar_ou_criar_cliente(con, d.get('cliente'), d.get('contato'))
    con.execute("""INSERT INTO orcamentos
                   (id,numero,cliente,contato,data,prazo,obs,status,desconto,criado_em,atualizado_em,cliente_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (ident, num, texto(d.get('cliente')), texto(d.get('contato')),
                 texto(d.get('data')) or hoje(), texto(d.get('prazo')), texto(d.get('obs')),
                 status_valido(d.get('status')), numero(d.get('desconto')), agora(), agora(), cid))
    gravar_itens(con, ident, d.get('itens'))
    con.commit()
    return buscar_orcamento(con, ident)


def atualizar_orcamento(con, ident, d):
    if not con.execute('SELECT 1 FROM orcamentos WHERE id=?', (ident,)).fetchone():
        return None
    cid = texto(d.get('clienteId')) or achar_ou_criar_cliente(con, d.get('cliente'), d.get('contato'))
    con.execute("""UPDATE orcamentos SET cliente=?,contato=?,data=?,prazo=?,obs=?,status=?,
                   desconto=?,atualizado_em=?,cliente_id=? WHERE id=?""",
                (texto(d.get('cliente')), texto(d.get('contato')), texto(d.get('data')) or hoje(),
                 texto(d.get('prazo')), texto(d.get('obs')), status_valido(d.get('status')),
                 numero(d.get('desconto')), agora(), cid, ident))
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


# =====================================================================
# CLIENTES
# =====================================================================
def cliente_json(l):
    return {'id': l['id'], 'nome': l['nome'], 'telefone': l['telefone'], 'email': l['email'],
            'documento': l['documento'], 'endereco': l['endereco'], 'obs': l['obs'],
            'criadoEm': l['criado_em']}


def ler_clientes(con):
    return [cliente_json(l) for l in con.execute('SELECT * FROM clientes ORDER BY nome COLLATE NOCASE')]


def gravar_cliente(con, ident, d):
    dados = (texto(d.get('nome')) or 'Sem nome', texto(d.get('telefone')), texto(d.get('email')),
             texto(d.get('documento')), texto(d.get('endereco')), texto(d.get('obs')))
    if ident:
        con.execute("""UPDATE clientes SET nome=?,telefone=?,email=?,documento=?,endereco=?,obs=?
                       WHERE id=?""", dados + (ident,))
    else:
        ident = texto(d.get('id')) or novo_id()
        con.execute("""INSERT INTO clientes (nome,telefone,email,documento,endereco,obs,id,criado_em)
                       VALUES (?,?,?,?,?,?,?,?)""", dados + (ident, agora()))
    con.commit()
    return cliente_json(con.execute('SELECT * FROM clientes WHERE id=?', (ident,)).fetchone())


def achar_ou_criar_cliente(con, nome, contato=''):
    """Devolve o id do cliente com esse nome, criando a ficha se ainda não existir."""
    nome = texto(nome)
    if not nome:
        return None
    achado = con.execute('SELECT id FROM clientes WHERE LOWER(nome)=LOWER(?)', (nome,)).fetchone()
    if achado:
        return achado['id']
    contato = texto(contato)
    email = contato if '@' in contato else ''
    telefone = '' if '@' in contato else contato
    return gravar_cliente(con, None, {'nome': nome, 'telefone': telefone, 'email': email})['id']


def historico_cliente(con, ident):
    """Tudo o que este cliente movimentou: pedidos, orçamentos e quanto ainda deve."""
    cli = con.execute('SELECT * FROM clientes WHERE id=?', (ident,)).fetchone()
    if not cli:
        return None
    pedidos = [pedido_json(con, l) for l in
               con.execute('SELECT * FROM pedidos WHERE cliente_id=? ORDER BY numero DESC', (ident,))]
    orcamentos = [orcamento_json(con, l) for l in
                  con.execute('SELECT * FROM orcamentos WHERE cliente_id=? ORDER BY numero DESC', (ident,))]
    validos = [p for p in pedidos if p['status'] != 'cancelado']
    comprado = sum(p['total'] for p in validos)
    pago = sum(p['pago'] for p in validos)
    return {'cliente': cliente_json(cli), 'pedidos': pedidos, 'orcamentos': orcamentos,
            'totais': {'pedidos': len(validos), 'comprado': round(comprado, 2),
                       'pago': round(pago, 2), 'aReceber': round(comprado - pago, 2),
                       'ultimaCompra': validos[0]['data'] if validos else ''}}


# =====================================================================
# ESTOQUE DE MATERIAL
# A quantidade fica sempre em kg (FDM) ou litro (resina) — a mesma
# unidade do preço do material. O saldo é somado a partir dos
# movimentos, nunca guardado solto, para nunca desencontrar.
# =====================================================================
def saldos_estoque(con):
    saldos = {}
    for l in con.execute("""SELECT material_id,
                                   SUM(CASE tipo WHEN 'saida' THEN -quantidade ELSE quantidade END) AS saldo
                            FROM estoque_mov GROUP BY material_id"""):
        saldos[l['material_id']] = round(l['saldo'] or 0, 4)
    return saldos


def ler_estoque(con):
    """Saldo, mínimo e situação de cada material cadastrado."""
    saldos = saldos_estoque(con)
    lista = []
    for m in con.execute('SELECT * FROM materiais ORDER BY tipo, nome'):
        saldo = saldos.get(m['id'], 0.0)
        minimo = (m['minimo'] if 'minimo' in m.keys() else 0.0) or 0.0
        lista.append({'materialId': m['id'], 'nome': m['nome'], 'tipo': m['tipo'],
                      'unidade': 'kg' if m['tipo'] == 'fdm' else 'L',
                      'saldo': saldo, 'minimo': minimo, 'preco': m['preco'],
                      'valorEmEstoque': round(saldo * m['preco'], 2),
                      'repor': bool(minimo) and saldo <= minimo})
    return lista


def ler_movimentos(con, limite=300):
    return [{'id': l['id'], 'materialId': l['material_id'], 'data': l['data'], 'tipo': l['tipo'],
             'quantidade': l['quantidade'], 'motivo': l['motivo'], 'pedidoId': l['pedido_id'],
             'lancamentoId': l['lancamento_id']}
            for l in con.execute("""SELECT * FROM estoque_mov
                                    ORDER BY data DESC, criado_em DESC LIMIT ?""", (limite,))]


def movimentar_estoque(con, material_id, tipo, quantidade, motivo,
                       pedido_id=None, lancamento_id=None, data=None):
    if not material_id or quantidade <= 0:
        return None
    ident = novo_id()
    con.execute("""INSERT INTO estoque_mov
                   (id,material_id,data,tipo,quantidade,motivo,pedido_id,lancamento_id,criado_em)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (ident, material_id, data or hoje(), tipo, quantidade, motivo,
                 pedido_id, lancamento_id, agora()))
    return ident


def ajustar_estoque(con, d):
    """Correção manual do saldo, para bater com a contagem da prateleira."""
    material_id = texto(d.get('materialId'))
    if not con.execute('SELECT 1 FROM materiais WHERE id=?', (material_id,)).fetchone():
        raise ValueError('Material não encontrado.')
    diferenca = round(numero(d.get('saldo')) - saldos_estoque(con).get(material_id, 0.0), 4)
    if diferenca:
        movimentar_estoque(con, material_id, 'ajuste' if diferenca > 0 else 'saida',
                           abs(diferenca), texto(d.get('motivo')) or 'Ajuste de saldo',
                           data=texto(d.get('data')) or hoje())
        con.commit()
    return ler_estoque(con)


# A baixa do material só acontece quando o pedido saiu de "a fazer".
# Se voltar para "a fazer" ou for cancelado, a baixa é desfeita.
# Os movimentos do pedido são refeitos do zero a cada gravação, então
# editar o pedido nunca desconta duas vezes.
STATUS_CONSOME = ('imprimindo', 'pronto', 'entregue')


def sincronizar_estoque_pedido(con, pedido_id):
    linha = con.execute('SELECT * FROM pedidos WHERE id=?', (pedido_id,)).fetchone()
    if not linha:
        return
    con.execute('DELETE FROM estoque_mov WHERE pedido_id=?', (pedido_id,))
    if linha['status'] in STATUS_CONSOME:
        for it in con.execute('SELECT * FROM pedido_itens WHERE pedido_id=?', (pedido_id,)):
            gasto = numero(it['consumo']) * numero(it['qtd'])          # g ou ml no total
            if it['material_id'] and gasto > 0:
                movimentar_estoque(con, it['material_id'], 'saida', gasto / 1000.0,
                                   'Pedido #%d' % linha['numero'], pedido_id=pedido_id,
                                   data=linha['data'])
    con.commit()


# =====================================================================
# PEDIDOS
# O pedido é o que foi realmente vendido e produzido — diferente do
# orçamento, que é só a proposta.
# =====================================================================
STATUS_PEDIDO = ('afazer', 'imprimindo', 'pronto', 'entregue', 'cancelado')


def status_pedido_valido(v):
    return v if v in STATUS_PEDIDO else 'afazer'


def pedido_json(con, linha):
    itens, bruto, custo = [], 0.0, 0.0
    gasto = {}
    for i in con.execute('SELECT * FROM pedido_itens WHERE pedido_id=? ORDER BY ordem', (linha['id'],)):
        bruto += numero(i['qtd']) * numero(i['unitario'])
        custo += numero(i['qtd']) * numero(i['custo_unit'])
        consumo_total = numero(i['consumo']) * numero(i['qtd'])
        if i['material_id'] and consumo_total > 0:
            gasto[i['material_id']] = round(gasto.get(i['material_id'], 0) + consumo_total, 2)
        chaves_item = i.keys()
        itens.append({'id': i['id'], 'nome': i['nome'], 'tipo': i['tipo'], 'qtd': i['qtd'],
                      'unitario': i['unitario'], 'custoUnit': i['custo_unit'],
                      'materialId': i['material_id'], 'consumo': i['consumo'], 'horas': i['horas'],
                      'impressoraId': i['impressora_id'] if 'impressora_id' in chaves_item else None})
    pagamentos = [{'id': l['id'], 'data': l['data'], 'valor': l['valor'],
                   'forma': l['forma'], 'descricao': l['descricao']}
                  for l in con.execute("""SELECT * FROM lancamentos
                                          WHERE pedido_id=? AND tipo='entrada'
                                          ORDER BY data, criado_em""", (linha['id'],))]
    material_gasto = []
    for mid, quantidade in gasto.items():
        m = con.execute('SELECT nome, tipo FROM materiais WHERE id=?', (mid,)).fetchone()
        material_gasto.append({'materialId': mid, 'nome': m['nome'] if m else 'Material removido',
                               'unidade': 'g' if (m and m['tipo'] == 'fdm') else 'ml',
                               'quantidade': round(quantidade, 2)})
    material_gasto.sort(key=lambda x: x['nome'])

    desconto = min(numero(linha['desconto']), bruto)
    total = bruto - desconto
    pago = sum(numero(p['valor']) for p in pagamentos)
    cliente = con.execute('SELECT * FROM clientes WHERE id=?', (linha['cliente_id'],)).fetchone() \
        if linha['cliente_id'] else None
    return {'id': linha['id'], 'numero': linha['numero'], 'clienteId': linha['cliente_id'],
            'cliente': cliente['nome'] if cliente else '',
            'contato': (cliente['telefone'] or cliente['email']) if cliente else '',
            'orcamentoId': linha['orcamento_id'] if 'orcamento_id' in linha.keys() else None,
            'data': linha['data'], 'entrega': linha['entrega'], 'status': linha['status'],
            'desconto': desconto, 'obs': linha['obs'], 'itens': itens, 'pagamentos': pagamentos,
            'materialGasto': material_gasto,
            'bruto': round(bruto, 2), 'total': round(total, 2), 'custo': round(custo, 2),
            'pago': round(pago, 2), 'aReceber': round(total - pago, 2) + 0.0,
            'lucro': round(total - custo, 2),
            'horas': round(sum(numero(i['horas']) * numero(i['qtd']) for i in itens), 2),
            'criadoEm': linha['criado_em'], 'atualizadoEm': linha['atualizado_em']}


def ler_pedidos(con):
    return [pedido_json(con, l) for l in con.execute('SELECT * FROM pedidos ORDER BY numero DESC')]


def buscar_pedido(con, ident):
    l = con.execute('SELECT * FROM pedidos WHERE id=?', (ident,)).fetchone()
    return pedido_json(con, l) if l else None


def proximo_pedido(con):
    maximo = con.execute('SELECT MAX(numero) FROM pedidos').fetchone()[0]
    return max(100, maximo or 100) + 1


def gravar_itens_pedido(con, pedido_id, itens):
    con.execute('DELETE FROM pedido_itens WHERE pedido_id=?', (pedido_id,))
    for ordem, it in enumerate(itens or []):
        material_id = texto(it.get('materialId')) or None
        if material_id and not con.execute('SELECT 1 FROM materiais WHERE id=?', (material_id,)).fetchone():
            material_id = None
        impressora_id = texto(it.get('impressoraId')) or None
        if impressora_id and not con.execute('SELECT 1 FROM impressoras WHERE id=?',
                                             (impressora_id,)).fetchone():
            impressora_id = None
        con.execute("""INSERT INTO pedido_itens
                       (id,pedido_id,ordem,nome,tipo,qtd,unitario,custo_unit,material_id,consumo,horas,
                        impressora_id)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (texto(it.get('id')) or novo_id(), pedido_id, ordem,
                     texto(it.get('nome')), tipo_valido(it.get('tipo')),
                     max(1.0, numero(it.get('qtd'), 1)), numero(it.get('unitario')),
                     numero(it.get('custoUnit')), material_id,
                     numero(it.get('consumo')), numero(it.get('horas')), impressora_id))


def cliente_do_pedido(con, d):
    """Aceita um cliente já cadastrado ou abre a ficha na hora, pelo nome digitado."""
    cid = texto(d.get('clienteId')) or None
    if cid and con.execute('SELECT 1 FROM clientes WHERE id=?', (cid,)).fetchone():
        return cid
    return achar_ou_criar_cliente(con, d.get('cliente'), d.get('contato'))


def criar_pedido(con, d):
    ident = texto(d.get('id')) or novo_id()
    num = int(numero(d.get('numero'))) or proximo_pedido(con)
    if con.execute('SELECT 1 FROM pedidos WHERE numero=?', (num,)).fetchone():
        num = proximo_pedido(con)
    orc = texto(d.get('orcamentoId')) or None
    if orc and not con.execute('SELECT 1 FROM orcamentos WHERE id=?', (orc,)).fetchone():
        orc = None
    con.execute("""INSERT INTO pedidos
                   (id,numero,cliente_id,data,entrega,status,desconto,obs,criado_em,atualizado_em,
                    orcamento_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (ident, num, cliente_do_pedido(con, d), texto(d.get('data')) or hoje(),
                 texto(d.get('entrega')), status_pedido_valido(d.get('status')),
                 numero(d.get('desconto')), texto(d.get('obs')), agora(), agora(), orc))
    gravar_itens_pedido(con, ident, d.get('itens'))
    con.commit()
    sincronizar_estoque_pedido(con, ident)
    return buscar_pedido(con, ident)


def atualizar_pedido(con, ident, d):
    if not con.execute('SELECT 1 FROM pedidos WHERE id=?', (ident,)).fetchone():
        return None
    con.execute("""UPDATE pedidos SET cliente_id=?,data=?,entrega=?,status=?,desconto=?,obs=?,
                   atualizado_em=? WHERE id=?""",
                (cliente_do_pedido(con, d), texto(d.get('data')) or hoje(), texto(d.get('entrega')),
                 status_pedido_valido(d.get('status')), numero(d.get('desconto')),
                 texto(d.get('obs')), agora(), ident))
    if 'itens' in d:
        gravar_itens_pedido(con, ident, d.get('itens'))
    con.commit()
    sincronizar_estoque_pedido(con, ident)
    return buscar_pedido(con, ident)


def registrar_pagamento(con, pedido_id, d):
    """Recebimento de um pedido: entra no caixa e abate o que falta receber."""
    pedido = buscar_pedido(con, pedido_id)
    if not pedido:
        return None
    valor = numero(d.get('valor'))
    if valor <= 0:
        raise ValueError('Informe o valor recebido.')
    gravar_lancamento(con, None, {
        'tipo': 'entrada', 'data': texto(d.get('data')) or hoje(), 'valor': valor,
        'categoria': 'Venda', 'forma': texto(d.get('forma')), 'pedidoId': pedido_id,
        'descricao': texto(d.get('descricao')) or
                     ('Pedido #%d — %s' % (pedido['numero'], pedido['cliente'] or 'cliente'))})
    return buscar_pedido(con, pedido_id)


# =====================================================================
# FLUXO DE CAIXA
# =====================================================================
CATEGORIAS_SAIDA = ('Material', 'Energia', 'Manutenção', 'Equipamento', 'Aluguel',
                    'Marketing', 'Impostos', 'Transporte', 'Outros')
CATEGORIAS_ENTRADA = ('Venda', 'Outros')


def lancamento_json(l):
    chaves = l.keys()
    return {'id': l['id'], 'tipo': l['tipo'], 'data': l['data'], 'valor': l['valor'],
            'categoria': l['categoria'], 'descricao': l['descricao'], 'forma': l['forma'],
            'pedidoId': l['pedido_id'], 'materialId': l['material_id'],
            'quantidade': l['quantidade'],
            'fixaId': l['fixa_id'] if 'fixa_id' in chaves else None,
            'competencia': l['competencia'] if 'competencia' in chaves else None,
            'criadoEm': l['criado_em']}


def ler_lancamentos(con, mes=None):
    if mes:
        linhas = con.execute("""SELECT * FROM lancamentos WHERE substr(data,1,7)=?
                                ORDER BY data DESC, criado_em DESC""", (mes,))
    else:
        linhas = con.execute('SELECT * FROM lancamentos ORDER BY data DESC, criado_em DESC')
    return [lancamento_json(l) for l in linhas]


def gravar_lancamento(con, ident, d):
    tipo = 'entrada' if d.get('tipo') == 'entrada' else 'saida'
    pedido_id = texto(d.get('pedidoId')) or None
    if pedido_id and not con.execute('SELECT 1 FROM pedidos WHERE id=?', (pedido_id,)).fetchone():
        pedido_id = None
    material_id = texto(d.get('materialId')) or None
    if material_id and not con.execute('SELECT 1 FROM materiais WHERE id=?', (material_id,)).fetchone():
        material_id = None
    dados = (tipo, texto(d.get('data')) or hoje(), abs(numero(d.get('valor'))),
             texto(d.get('categoria')) or ('Venda' if tipo == 'entrada' else 'Outros'),
             texto(d.get('descricao')), texto(d.get('forma')),
             pedido_id, material_id, numero(d.get('quantidade')))
    if ident:
        con.execute("""UPDATE lancamentos SET tipo=?,data=?,valor=?,categoria=?,descricao=?,
                       forma=?,pedido_id=?,material_id=?,quantidade=? WHERE id=?""", dados + (ident,))
    else:
        ident = texto(d.get('id')) or novo_id()
        con.execute("""INSERT INTO lancamentos
                       (tipo,data,valor,categoria,descricao,forma,pedido_id,material_id,quantidade,
                        id,criado_em,fixa_id,competencia)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    dados + (ident, agora(), texto(d.get('fixaId')) or None,
                             texto(d.get('competencia')) or None))
    con.commit()
    return lancamento_json(con.execute('SELECT * FROM lancamentos WHERE id=?', (ident,)).fetchone())


def qtd_simples(v):
    return ('%.3f' % v).rstrip('0').rstrip('.').replace('.', ',')


def comprar_material(con, d):
    """Compra de filamento ou resina: sai do caixa e entra no estoque."""
    material_id = texto(d.get('materialId'))
    material = con.execute('SELECT * FROM materiais WHERE id=?', (material_id,)).fetchone()
    if not material:
        raise ValueError('Escolha um material cadastrado.')
    quantidade = numero(d.get('quantidade'))
    valor = numero(d.get('valor'))
    if quantidade <= 0:
        raise ValueError('Informe a quantidade comprada.')
    unidade = 'kg' if material['tipo'] == 'fdm' else 'L'
    data = texto(d.get('data')) or hoje()

    lanc = gravar_lancamento(con, None, {
        'tipo': 'saida', 'data': data, 'valor': valor, 'categoria': 'Material',
        'forma': texto(d.get('forma')), 'materialId': material_id, 'quantidade': quantidade,
        'descricao': texto(d.get('descricao')) or
                     ('Compra de %s %s de %s' % (qtd_simples(quantidade), unidade, material['nome']))})
    movimentar_estoque(con, material_id, 'entrada', quantidade, 'Compra',
                       lancamento_id=lanc['id'], data=data)

    # Opcional: passa a usar o preço desta compra nas próximas precificações.
    if d.get('atualizarPreco') and valor > 0:
        con.execute('UPDATE materiais SET preco=? WHERE id=?',
                    (round(valor / quantidade, 2), material_id))
    con.commit()
    return {'lancamento': lanc, 'estoque': ler_estoque(con), 'materiais': ler_materiais(con)}


# ---------------------------------------------------------------------
# Despesas fixas: lançadas sozinhas, uma vez por mês
# ---------------------------------------------------------------------
def fixa_json(l):
    return {'id': l['id'], 'descricao': l['descricao'], 'categoria': l['categoria'],
            'valor': l['valor'], 'dia': l['dia'], 'ativa': bool(l['ativa']),
            'inicio': l['inicio'], 'criadoEm': l['criado_em']}


def ler_fixas(con):
    return [fixa_json(l) for l in
            con.execute('SELECT * FROM despesas_fixas ORDER BY ativa DESC, descricao')]


def gravar_fixa(con, ident, d, gerar=True):
    dia = int(numero(d.get('dia'), 5)) or 5
    dados = (texto(d.get('descricao')) or 'Despesa fixa',
             texto(d.get('categoria')) or 'Outros', numero(d.get('valor')),
             min(max(dia, 1), 28), 1 if d.get('ativa', True) else 0,
             (texto(d.get('inicio')) or hoje())[:7])
    if ident:
        con.execute("""UPDATE despesas_fixas SET descricao=?,categoria=?,valor=?,dia=?,ativa=?,inicio=?
                       WHERE id=?""", dados + (ident,))
    else:
        ident = texto(d.get('id')) or novo_id()
        con.execute("""INSERT INTO despesas_fixas (descricao,categoria,valor,dia,ativa,inicio,id,criado_em)
                       VALUES (?,?,?,?,?,?,?,?)""", dados + (ident, agora()))
    con.commit()
    if gerar:
        gerar_fixas(con)
    return fixa_json(con.execute('SELECT * FROM despesas_fixas WHERE id=?', (ident,)).fetchone())


def meses_ate_hoje(inicio, limite=36):
    """Lista de competências AAAA-MM entre o início e o mês atual."""
    hoje_mes = hoje()[:7]
    try:
        ano, mes = int(inicio[:4]), int(inicio[5:7])
    except (ValueError, IndexError):
        return [hoje_mes]
    saida = []
    while len(saida) < limite:
        comp = '%04d-%02d' % (ano, mes)
        saida.append(comp)
        if comp >= hoje_mes:
            break
        mes += 1
        if mes > 12:
            mes, ano = 1, ano + 1
    return [c for c in saida if c <= hoje_mes]


def gerar_fixas(con):
    """Cria os lançamentos das despesas fixas que ainda faltam, sem repetir."""
    criados = 0
    for f in con.execute('SELECT * FROM despesas_fixas WHERE ativa=1'):
        for comp in meses_ate_hoje(f['inicio'] or f['criado_em'][:7]):
            ja = con.execute('SELECT 1 FROM lancamentos WHERE fixa_id=? AND competencia=?',
                             (f['id'], comp)).fetchone()
            if ja:
                continue
            dia = min(max(int(f['dia'] or 5), 1), 28)
            con.execute("""INSERT INTO lancamentos
                           (id,tipo,data,valor,categoria,descricao,forma,pedido_id,material_id,
                            quantidade,criado_em,fixa_id,competencia)
                           VALUES (?,'saida',?,?,?,?,'',NULL,NULL,0,?,?,?)""",
                        (novo_id(), '%s-%02d' % (comp, dia), f['valor'], f['categoria'],
                         f['descricao'], agora(), f['id'], comp))
            criados += 1
    if criados:
        con.commit()
    return criados


def caixa(con, mes=None):
    """Resumo do dinheiro: entrou, saiu, saldo, a receber e divisão por categoria."""
    gerar_fixas(con)
    lancs = ler_lancamentos(con, mes)
    entradas = sum(l['valor'] for l in lancs if l['tipo'] == 'entrada')
    saidas = sum(l['valor'] for l in lancs if l['tipo'] == 'saida')

    por_categoria = {}
    for l in lancs:
        if l['tipo'] == 'saida':
            nome = l['categoria'] or 'Outros'
            por_categoria[nome] = round(por_categoria.get(nome, 0) + l['valor'], 2)

    geral = {l['tipo']: (l['s'] or 0) for l in
             con.execute('SELECT tipo, SUM(valor) AS s FROM lancamentos GROUP BY tipo')}
    a_receber = sum(p['aReceber'] for p in ler_pedidos(con)
                    if p['status'] != 'cancelado' and p['aReceber'] > 0)

    return {'mes': mes or 'todos', 'entradas': round(entradas, 2), 'saidas': round(saidas, 2),
            'saldo': round(entradas - saidas, 2),
            'saldoGeral': round(geral.get('entrada', 0) - geral.get('saida', 0), 2),
            'aReceber': round(a_receber, 2), 'porCategoria': por_categoria,
            'lancamentos': lancs,
            'categorias': {'saida': list(CATEGORIAS_SAIDA), 'entrada': list(CATEGORIAS_ENTRADA)}}


def ler_tudo(con):
    gerar_fixas(con)
    return {'config': ler_config(con), 'impressoras': ler_impressoras(con),
            'materiais': ler_materiais(con), 'orcamentos': ler_orcamentos(con),
            'clientes': ler_clientes(con), 'pedidos': ler_pedidos(con),
            'lancamentos': ler_lancamentos(con), 'despesasFixas': ler_fixas(con),
            'estoque': ler_estoque(con), 'movimentos': ler_movimentos(con)}


def limpar_tudo(con):
    for tabela in ('estoque_mov', 'lancamentos', 'despesas_fixas', 'pedido_itens', 'pedidos',
                   'itens', 'orcamentos', 'clientes', 'materiais', 'impressoras', 'config'):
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
    for c in dados.get('clientes') or []:
        gravar_cliente(con, None, c)
    for o in dados.get('orcamentos') or []:
        criar_orcamento(con, o)
    for pedido in dados.get('pedidos') or []:
        criar_pedido(con, pedido)
    # As fixas entram sem gerar nada: os lançamentos que elas já produziram
    # vêm no próprio backup, logo abaixo.
    for f in dados.get('despesasFixas') or []:
        gravar_fixa(con, None, f, gerar=False)
    for l in dados.get('lancamentos') or []:
        gravar_lancamento(con, None, l)
    # Movimentos de pedido são refeitos sozinhos ao gravar o pedido;
    # aqui entram só as compras e os ajustes manuais.
    for mov in dados.get('movimentos') or []:
        if not texto(mov.get('pedidoId')):
            movimentar_estoque(con, texto(mov.get('materialId')), mov.get('tipo') or 'entrada',
                               numero(mov.get('quantidade')), texto(mov.get('motivo')) or 'Backup',
                               data=texto(mov.get('data')))
    con.commit()
    gerar_fixas(con)            # completa os meses que faltarem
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
    """Números do painel: orçamentos, pedidos, caixa e estoque."""
    gerar_fixas(con)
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

    pedidos = ler_pedidos(con)
    por_status = {s: 0 for s in STATUS_PEDIDO}
    vendido = recebido = a_receber = lucro_pedidos = 0.0
    for p in pedidos:
        por_status[p['status']] = por_status.get(p['status'], 0) + 1
        if p['status'] != 'cancelado':
            vendido += p['total']
            recebido += p['pago']
            a_receber += max(p['aReceber'], 0)
            lucro_pedidos += p['lucro']
    em_producao = por_status.get('afazer', 0) + por_status.get('imprimindo', 0)

    mes = hoje()[:7]
    c = caixa(con, mes)
    repor = [e for e in ler_estoque(con) if e['repor']]

    return {
        'orcamentos': len(orcs), 'porStatus': contagem,
        'vendasAprovadas': round(aprovado, 2), 'emAberto': round(aberto, 2),
        'lucroEstimado': round(lucro, 2),
        'ticketMedio': round(aprovado / fechados, 2) if fechados else 0.0,
        'impressoras': con.execute('SELECT COUNT(*) FROM impressoras').fetchone()[0],
        'materiais': con.execute('SELECT COUNT(*) FROM materiais').fetchone()[0],
        'clientes': con.execute('SELECT COUNT(*) FROM clientes').fetchone()[0],
        'pedidos': {'total': len(pedidos), 'porStatus': por_status, 'emProducao': em_producao,
                    'vendido': round(vendido, 2), 'recebido': round(recebido, 2),
                    'aReceber': round(a_receber, 2), 'lucro': round(lucro_pedidos, 2),
                    'ticketMedio': round(vendido / max(1, len(pedidos) - por_status.get('cancelado', 0)), 2)
                    if len(pedidos) - por_status.get('cancelado', 0) > 0 else 0.0},
        'caixa': {'mes': mes, 'entradas': c['entradas'], 'saidas': c['saidas'],
                  'saldo': c['saldo'], 'saldoGeral': c['saldoGeral'],
                  'aReceber': c['aReceber'], 'porCategoria': c['porCategoria']},
        'estoqueRepor': repor,
    }


# =====================================================================
# SERVIDOR HTTP
# =====================================================================
RECURSOS = r'(impressoras|materiais|orcamentos|clientes|pedidos|lancamentos|despesasfixas)'

ROTAS = [
    ('GET',    r'^/api/saude$'),
    ('GET',    r'^/api/dados$'),
    ('GET',    r'^/api/config$'),
    ('PUT',    r'^/api/config$'),
    ('GET',    r'^/api/' + RECURSOS + r'$'),
    ('POST',   r'^/api/' + RECURSOS + r'$'),
    ('GET',    r'^/api/' + RECURSOS + r'/([\w-]+)$'),
    ('PUT',    r'^/api/' + RECURSOS + r'/([\w-]+)$'),
    ('DELETE', r'^/api/' + RECURSOS + r'/([\w-]+)$'),
    ('POST',   r'^/api/orcamentos/([\w-]+)/duplicar$'),
    ('GET',    r'^/api/clientes/([\w-]+)/historico$'),
    ('POST',   r'^/api/pedidos/([\w-]+)/pagamentos$'),
    ('GET',    r'^/api/estoque$'),
    ('POST',   r'^/api/estoque/ajuste$'),
    ('GET',    r'^/api/movimentos$'),
    ('POST',   r'^/api/compras$'),
    ('GET',    r'^/api/caixa$'),
    ('POST',   r'^/api/calcular$'),
    ('GET',    r'^/api/resumo$'),
    ('GET',    r'^/api/backup$'),
    ('POST',   r'^/api/restaurar$'),
    ('POST',   r'^/api/recomecar$'),
]

# Cada recurso simples: como listar, como gravar e em que tabela mora.
TABELAS = {'impressoras': 'impressoras', 'materiais': 'materiais', 'orcamentos': 'orcamentos',
           'clientes': 'clientes', 'pedidos': 'pedidos', 'lancamentos': 'lancamentos',
           'despesasfixas': 'despesas_fixas'}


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
            arquivo = INTERFACE if os.path.exists(INTERFACE) else achar_interface()
            if not os.path.exists(arquivo):
                raise ErroHTTP(404, 'Interface não encontrada. Deixe o GaragemG3D.html '
                                    '(ou index.html) na pasta do servidor.')
            with open(arquivo, 'rb') as f:
                return self.responder(200, f.read(), 'text/html; charset=utf-8')
        if caminho == '/favicon.ico':
            return self.responder(204)
        raise ErroHTTP(404, 'Arquivo não encontrado.')

    # ---------- API ----------
    def parametros(self):
        partes = self.path.split('?', 1)
        return dict(urllib.parse.parse_qsl(partes[1])) if len(partes) > 1 else {}

    def api(self, caminho, metodo, m):
        con = conectar()
        try:
            grupos = m.groups()
            recurso = grupos[0] if grupos and grupos[0] in TABELAS else None
            ident = grupos[1] if len(grupos) > 1 else None
            params = self.parametros()

            # ----- rotas de leitura geral -----
            if caminho == '/api/saude':
                return self.json({'ok': True, 'versao': VERSAO, 'banco': os.path.basename(BANCO)})
            if caminho == '/api/dados' or caminho == '/api/backup':
                return self.json(ler_tudo(con))
            if caminho == '/api/resumo':
                return self.json(resumo(con))
            if caminho == '/api/caixa':
                return self.json(caixa(con, params.get('mes') or None))
            if caminho == '/api/estoque' and metodo == 'GET':
                return self.json(ler_estoque(con))
            if caminho == '/api/movimentos':
                return self.json(ler_movimentos(con))
            if caminho == '/api/calcular':
                return self.json(calcular(self.corpo_json()))

            # ----- ações -----
            if caminho == '/api/estoque/ajuste':
                try:
                    return self.json(ajustar_estoque(con, self.corpo_json()))
                except ValueError as e:
                    raise ErroHTTP(400, str(e))
            if caminho == '/api/compras':
                try:
                    return self.json(comprar_material(con, self.corpo_json()), 201)
                except ValueError as e:
                    raise ErroHTTP(400, str(e))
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
            if caminho.endswith('/historico'):
                achado = historico_cliente(con, m.group(1))
                if not achado:
                    raise ErroHTTP(404, 'Cliente não encontrado.')
                return self.json(achado)
            if caminho.endswith('/pagamentos'):
                try:
                    pago = registrar_pagamento(con, m.group(1), self.corpo_json())
                except ValueError as e:
                    raise ErroHTTP(400, str(e))
                if not pago:
                    raise ErroHTTP(404, 'Pedido não encontrado.')
                return self.json(pago, 201)

            # ----- recursos com lista / criação / edição / exclusão -----
            leitores = {'impressoras': ler_impressoras, 'materiais': ler_materiais,
                        'orcamentos': ler_orcamentos, 'clientes': ler_clientes,
                        'pedidos': ler_pedidos, 'lancamentos': ler_lancamentos,
                        'despesasfixas': ler_fixas}

            if metodo == 'GET' and ident is None:
                return self.json(leitores[recurso](con))

            if metodo == 'GET':
                achado = self.um(con, recurso, ident)
                if not achado:
                    raise ErroHTTP(404, 'Registro não encontrado.')
                return self.json(achado)

            if metodo == 'DELETE':
                cur = con.execute('DELETE FROM %s WHERE id=?' % TABELAS[recurso], (ident,))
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

            if recurso == 'pedidos':
                if metodo == 'POST':
                    return self.json(criar_pedido(con, dados), 201)
                atualizado = atualizar_pedido(con, ident, dados)
                if not atualizado:
                    raise ErroHTTP(404, 'Pedido não encontrado.')
                return self.json(atualizado)

            gravadores = {'impressoras': gravar_impressora, 'materiais': gravar_material,
                          'clientes': gravar_cliente, 'lancamentos': gravar_lancamento,
                          'despesasfixas': gravar_fixa}
            gravador = gravadores[recurso]
            if metodo == 'POST':
                return self.json(gravador(con, None, dados), 201)
            if not con.execute('SELECT 1 FROM %s WHERE id=?' % TABELAS[recurso], (ident,)).fetchone():
                raise ErroHTTP(404, 'Registro não encontrado.')
            return self.json(gravador(con, ident, dados))
        finally:
            con.close()

    def um(self, con, recurso, ident):
        """Busca um único registro, já no formato que a tela usa."""
        if recurso == 'orcamentos':
            return buscar_orcamento(con, ident)
        if recurso == 'pedidos':
            return buscar_pedido(con, ident)
        linha = con.execute('SELECT * FROM %s WHERE id=?' % TABELAS[recurso], (ident,)).fetchone()
        if not linha:
            return None
        conversores = {'impressoras': impressora_json, 'materiais': material_json,
                       'clientes': cliente_json, 'lancamentos': lancamento_json,
                       'despesasfixas': fixa_json}
        return conversores[recurso](linha)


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
