#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SNE safe — Inicializador de banco de dados SQLite

Cria um banco de dados local (sne_safe.db) com todas as tabelas necessárias
para o site SNE safe funcionar, populando com dados iniciais (seed).

Uso:
    python criar_banco_sqlite.py

Requisitos: apenas a biblioteca padrão do Python (sqlite3).
"""

import sqlite3
import os
import hashlib
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sne_safe.db')

SCHEMA = """
-- Usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id              TEXT PRIMARY KEY,
    nome            TEXT NOT NULL,
    email           TEXT UNIQUE NOT NULL,
    senha           TEXT NOT NULL,
    tipo            TEXT NOT NULL DEFAULT 'trabalhador',
    funcao          TEXT,
    obra            TEXT,
    telefone        TEXT,
    matricula       TEXT,
    turno           TEXT,
    bio             TEXT,
    sangue          TEXT,
    alergias        TEXT,
    emerg_nome      TEXT,
    emerg_tel       TEXT,
    tam_bota        TEXT,
    tam_luva        TEXT,
    tam_unif        TEXT,
    cor_perfil      TEXT DEFAULT '#a855f7',
    foto            TEXT,
    criado_em       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    email_verificado INTEGER DEFAULT 0,
    email_codigo    TEXT
);
CREATE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios(email);
CREATE INDEX IF NOT EXISTS idx_usuarios_tipo ON usuarios(tipo);
CREATE INDEX IF NOT EXISTS idx_usuarios_obra ON usuarios(obra);

-- Canterios de obra
CREATE TABLE IF NOT EXISTS sites (
    id      TEXT PRIMARY KEY,
    nome    TEXT NOT NULL,
    adesao  INTEGER DEFAULT 0,
    alerta  INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_sites_nome ON sites(nome);

-- Catalogo de EPIs
CREATE TABLE IF NOT EXISTS epis (
    id        TEXT PRIMARY KEY,
    nome      TEXT NOT NULL,
    categoria TEXT NOT NULL,
    emoji     TEXT DEFAULT '🦺',
    uso       TEXT,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_epis_categoria ON epis(categoria);

-- Estoque fisico do almoxarifado
CREATE TABLE IF NOT EXISTS estoque_fisico (
    epi_id     TEXT PRIMARY KEY REFERENCES epis(id) ON DELETE CASCADE,
    quantidade INTEGER NOT NULL DEFAULT 0,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Logs / checklists diarios
CREATE TABLE IF NOT EXISTS logs (
    id         TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    data       TEXT NOT NULL,
    criado_em  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_logs_user_data ON logs(user_id, data);
CREATE INDEX IF NOT EXISTS idx_logs_data ON logs(data);

CREATE TABLE IF NOT EXISTS log_epis (
    log_id  TEXT NOT NULL REFERENCES logs(id) ON DELETE CASCADE,
    epi_id  TEXT NOT NULL REFERENCES epis(id) ON DELETE CASCADE,
    PRIMARY KEY (log_id, epi_id)
);
CREATE INDEX IF NOT EXISTS idx_log_epis_epi ON log_epis(epi_id);

-- Estoque de EPIs em uso
CREATE TABLE IF NOT EXISTS estoque (
    id         TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    epi_id     TEXT NOT NULL REFERENCES epis(id) ON DELETE CASCADE,
    data_pegou TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status     TEXT NOT NULL DEFAULT 'Em uso',
    UNIQUE (user_id, epi_id)
);
CREATE INDEX IF NOT EXISTS idx_estoque_user ON estoque(user_id);
CREATE INDEX IF NOT EXISTS idx_estoque_epi ON estoque(epi_id);

-- Mensagens (chat)
CREATE TABLE IF NOT EXISTS mensagens (
    id       TEXT PRIMARY KEY,
    de       TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    para     TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    texto    TEXT NOT NULL,
    data     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    lido     INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_mensagens_de_para ON mensagens(de, para);
CREATE INDEX IF NOT EXISTS idx_mensagens_data ON mensagens(data);

-- Ideias e solucoes
CREATE TABLE IF NOT EXISTS ideias (
    id         TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo     TEXT NOT NULL,
    descricao  TEXT NOT NULL,
    categoria  TEXT NOT NULL,
    obra       TEXT,
    anonimo    INTEGER DEFAULT 0,
    data       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status     TEXT NOT NULL DEFAULT 'nova'
);
CREATE INDEX IF NOT EXISTS idx_ideias_user ON ideias(user_id);
CREATE INDEX IF NOT EXISTS idx_ideias_status ON ideias(status);
CREATE INDEX IF NOT EXISTS idx_ideias_categoria ON ideias(categoria);
CREATE INDEX IF NOT EXISTS idx_ideias_data ON ideias(data);

CREATE TABLE IF NOT EXISTS ideia_votos (
    ideia_id  TEXT NOT NULL REFERENCES ideias(id) ON DELETE CASCADE,
    user_id   TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ideia_id, user_id)
);
CREATE INDEX IF NOT EXISTS idx_ideia_votos_user ON ideia_votos(user_id);

-- Incidentes
CREATE TABLE IF NOT EXISTS incidentes (
    id        TEXT PRIMARY KEY,
    user_id   TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo      TEXT NOT NULL,
    descricao TEXT NOT NULL,
    gravidade TEXT NOT NULL,
    data      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_incidentes_user ON incidentes(user_id);
CREATE INDEX IF NOT EXISTS idx_incidentes_data ON incidentes(data);
CREATE INDEX IF NOT EXISTS idx_incidentes_gravidade ON incidentes(gravidade);

-- Solicitacoes de retirada de EPI
CREATE TABLE IF NOT EXISTS solicitacoes (
    id             TEXT PRIMARY KEY,
    user_id        TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    epi_id         TEXT REFERENCES epis(id) ON DELETE SET NULL,
    epi_nome       TEXT,
    motivo         TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'pendente',
    data           TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_aprovacao TIMESTAMP,
    data_negacao   TIMESTAMP,
    data_entrega   TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_user ON solicitacoes(user_id);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_status ON solicitacoes(status);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_epi ON solicitacoes(epi_id);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_data ON solicitacoes(data);

-- Verificacoes de EPI com fotos
CREATE TABLE IF NOT EXISTS verificacoes (
    id          TEXT PRIMARY KEY,
    user_id     TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    nome        TEXT NOT NULL,
    obra        TEXT,
    data        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    epis        TEXT NOT NULL DEFAULT '[]',
    fotos       TEXT NOT NULL DEFAULT '[]',
    obs         TEXT,
    ia          TEXT,
    status      TEXT NOT NULL DEFAULT 'pendente',
    revisor     TEXT REFERENCES usuarios(id) ON DELETE SET NULL,
    nota        TEXT,
    revisado_em TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_verificacoes_user ON verificacoes(user_id);
CREATE INDEX IF NOT EXISTS idx_verificacoes_status ON verificacoes(status);
CREATE INDEX IF NOT EXISTS idx_verificacoes_data ON verificacoes(data);
"""

SEED_SITES = [
    ('s1', 'Obra Central - Setor A', 87, 0),
    ('s2', 'Residencial Verde - Setor B', 62, 1),
    ('s3', 'Comercial Sul - Setor C', 91, 0),
    ('s4', 'Ponte Norte - Setor D', 48, 1),
    ('s5', 'Galpão Logístico - Setor E', 74, 0),
]

SEED_EPIS = [
    ('capacete', 'Capacete de segurança', 'cabeca', '🪖', 'Protege contra impactos, objetos caindo e choques elétricos.'),
    ('oculos', 'Óculos de proteção', 'olhos', '👓', 'Protege os olhos contra partículas, poeira e respingos.'),
    ('prot-ouvido', 'Protetor auricular', 'ouvido', '🎧', 'Reduz exposição a ruídos acima de 85 dB.'),
    ('mascara', 'Máscara / Respirador', 'respiratorio', '😷', 'Protege vias respiratórias contra poeira e vapores.'),
    ('luvas', 'Luvas de proteção', 'maos', '🧤', 'Protege mãos contra cortes e produtos químicos.'),
    ('botas', 'Botas de segurança', 'pes', '🥾', 'Protege pés contra quedas e perfurações.'),
    ('cinto', 'Cinto de segurança', 'quedas', '⛓️', 'Indispensável para trabalho acima de 2 metros.'),
    ('facial', 'Protetor facial', 'olhos', '🛡️', 'Protege o rosto contra respingos e partículas.'),
]

SEED_ESTOQUE_FISICO = [
    ('capacete', 50),
    ('oculos', 60),
    ('prot-ouvido', 40),
    ('mascara', 45),
    ('luvas', 70),
    ('botas', 35),
    ('cinto', 25),
    ('facial', 30),
]

def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

SEED_USUARIOS = [
    ('u1', 'João Silva', 'joao@obra.com', hash_senha('123456'), 'trabalhador', 'Pedreiro', 'Obra Central - Setor A', '(11) 99999-0001', 'MAT-001', 'Manhã', datetime.now().isoformat()),
    ('u2', 'Maria Santos', 'maria@obra.com', hash_senha('123456'), 'trabalhador', 'Servente', 'Residencial Verde - Setor B', '(11) 99999-0002', 'MAT-002', 'Tarde', datetime.now().isoformat()),
    ('u3', 'Carlos Oliveira', 'carlos@obra.com', hash_senha('123456'), 'almoxarife', 'Encarregado', 'Obra Central - Setor A', '(11) 99999-0003', 'MAT-003', 'Manhã', datetime.now().isoformat()),
    ('u4', 'Ana Pereira', 'ana@obra.com', hash_senha('123456'), 'trabalhador', 'Eletricista', 'Ponte Norte - Setor D', '(11) 99999-0004', 'MAT-004', 'Noite', datetime.now().isoformat()),
    ('u5', 'Roberto Lima', 'roberto@obra.com', hash_senha('123456'), 'almoxarife', 'Almoxarife', 'Comercial Sul - Setor C', '(11) 99999-0005', 'MAT-005', 'Integral', datetime.now().isoformat()),
]


def criar_banco(resetar=False):
    if os.path.exists(DB_PATH) and not resetar:
        print(f"Banco já existe em: {DB_PATH}")
        print("Use --reset para recriar do zero.")
        return

    if os.path.exists(DB_PATH) and resetar:
        os.remove(DB_PATH)
        print("Banco anterior removido.")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Executar schema
    for stmt in SCHEMA.strip().split(';'):
        stmt = stmt.strip()
        if stmt:
            cur.execute(stmt)
    conn.commit()
    print("Tabelas criadas com sucesso.")

    # Inserir seeds (ignorar se já existirem)
    cur.executemany(
        "INSERT OR IGNORE INTO sites (id, nome, adesao, alerta) VALUES (?, ?, ?, ?)",
        SEED_SITES,
    )
    cur.executemany(
        "INSERT OR IGNORE INTO epis (id, nome, categoria, emoji, uso) VALUES (?, ?, ?, ?, ?)",
        SEED_EPIS,
    )
    cur.executemany(
        "INSERT OR REPLACE INTO estoque_fisico (epi_id, quantidade) VALUES (?, ?)",
        SEED_ESTOQUE_FISICO,
    )
    cur.executemany(
        """INSERT OR IGNORE INTO usuarios
           (id, nome, email, senha, tipo, funcao, obra, telefone, matricula, turno, criado_em)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        SEED_USUARIOS,
    )
    conn.commit()
    conn.close()

    print(f"Banco de dados criado em: {DB_PATH}")
    print("\nUsuários de teste (senha: 123456):")
    print("  joao@obra.com     (trabalhador)")
    print("  maria@obra.com    (trabalhador)")
    print("  carlos@obra.com   (almoxarife)")
    print("  ana@obra.com      (trabalhador)")
    print("  roberto@obra.com  (almoxarife)")


if __name__ == '__main__':
    import sys
    resetar = '--reset' in sys.argv
    criar_banco(resetar=resetar)
