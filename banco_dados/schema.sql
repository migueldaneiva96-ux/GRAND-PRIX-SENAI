-- ============================================================================
-- SNE safe — Banco de dados (PostgreSQL)
-- Gestão de EPIs em canteiros de obras
-- ============================================================================
-- Este arquivo cria todas as tabelas necessárias para o site SNE safe funcionar
-- com um banco de dados real, substituindo o armazenamento em localStorage.
-- ============================================================================

-- Habilitar extensão UUID (opcional, para IDs mais seguros)
-- CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ----------------------------------------------------------------------------
-- 1. USUÁRIOS (trabalhadores e almoxarifes)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id              TEXT PRIMARY KEY,
    nome            TEXT NOT NULL,
    email           TEXT UNIQUE NOT NULL,
    senha           TEXT NOT NULL,
    tipo            TEXT NOT NULL CHECK (tipo IN ('trabalhador', 'almoxarife')) DEFAULT 'trabalhador',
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

-- ----------------------------------------------------------------------------
-- 2. CANTEIROS DE OBRA
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sites (
    id      TEXT PRIMARY KEY,
    nome    TEXT NOT NULL,
    adesao  INTEGER DEFAULT 0,
    alerta  BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_sites_nome ON sites(nome);

-- ----------------------------------------------------------------------------
-- 3. CATÁLOGO DE EPIs
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS epis (
    id        TEXT PRIMARY KEY,
    nome      TEXT NOT NULL,
    categoria TEXT NOT NULL,
    emoji     TEXT DEFAULT '🦺',
    uso       TEXT,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_epis_categoria ON epis(categoria);

-- ----------------------------------------------------------------------------
-- 4. ESTOQUE FÍSICO DO ALMOXARIFADO (quantidade disponível por EPI)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS estoque_fisico (
    epi_id     TEXT PRIMARY KEY REFERENCES epis(id) ON DELETE CASCADE,
    quantidade INTEGER NOT NULL DEFAULT 0,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 5. LOGS / CHECKLISTS DIÁRIOS (adesão de EPI por usuário por dia)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS logs (
    id       TEXT PRIMARY KEY,
    user_id  TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    data     TEXT NOT NULL, -- formato YYYY-MM-DD
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_logs_user_data ON logs(user_id, data);
CREATE INDEX IF NOT EXISTS idx_logs_data ON logs(data);

-- Junção: log <-> epis (quais EPIs estao marcados no checklist daquele dia)
CREATE TABLE IF NOT EXISTS log_epis (
    log_id  TEXT NOT NULL REFERENCES logs(id) ON DELETE CASCADE,
    epi_id  TEXT NOT NULL REFERENCES epis(id) ON DELETE CASCADE,
    PRIMARY KEY (log_id, epi_id)
);

CREATE INDEX IF NOT EXISTS idx_log_epis_epi ON log_epis(epi_id);

-- ----------------------------------------------------------------------------
-- 6. ESTOQUE DE EPIs EM USO (retirados por trabalhadores)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS estoque (
    id         TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    epi_id     TEXT NOT NULL REFERENCES epis(id) ON DELETE CASCADE,
    data_pegou TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status     TEXT NOT NULL DEFAULT 'Em uso' CHECK (status IN ('Em uso', 'Devolvido', 'Vencido')),
    UNIQUE (user_id, epi_id)
);

CREATE INDEX IF NOT EXISTS idx_estoque_user ON estoque(user_id);
CREATE INDEX IF NOT EXISTS idx_estoque_epi ON estoque(epi_id);

-- ----------------------------------------------------------------------------
-- 7. MENSAGENS (chat entre trabalhador e almoxarife)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mensagens (
    id       TEXT PRIMARY KEY,
    de       TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    para     TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    texto    TEXT NOT NULL,
    data     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    lido     BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_mensagens_de_para ON mensagens(de, para);
CREATE INDEX IF NOT EXISTS idx_mensagens_data ON mensagens(data);

-- ----------------------------------------------------------------------------
-- 8. IDEIAS E SOLUCOES (sugestoes dos usuarios)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ideias (
    id         TEXT PRIMARY KEY,
    user_id    TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo     TEXT NOT NULL,
    descricao  TEXT NOT NULL,
    categoria  TEXT NOT NULL,
    obra       TEXT,
    anonimo    BOOLEAN DEFAULT FALSE,
    data       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status     TEXT NOT NULL DEFAULT 'nova' CHECK (status IN ('nova', 'analise', 'aprovada', 'implementada'))
);

CREATE INDEX IF NOT EXISTS idx_ideias_user ON ideias(user_id);
CREATE INDEX IF NOT EXISTS idx_ideias_status ON ideias(status);
CREATE INDEX IF NOT EXISTS idx_ideias_categoria ON ideias(categoria);
CREATE INDEX IF NOT EXISTS idx_ideias_data ON ideias(data);

-- Junção: ideia <-> votos (quem apoiou cada ideia)
CREATE TABLE IF NOT EXISTS ideia_votos (
    ideia_id  TEXT NOT NULL REFERENCES ideias(id) ON DELETE CASCADE,
    user_id   TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ideia_id, user_id)
);

CREATE INDEX IF NOT EXISTS idx_ideia_votos_user ON ideia_votos(user_id);

-- ----------------------------------------------------------------------------
-- 9. INCIDENTES (relatos de seguranca)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS incidentes (
    id        TEXT PRIMARY KEY,
    user_id   TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo      TEXT NOT NULL,
    descricao TEXT NOT NULL,
    gravidade TEXT NOT NULL CHECK (gravidade IN ('Baixa', 'Media', 'Alta')),
    data      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_incidentes_user ON incidentes(user_id);
CREATE INDEX IF NOT EXISTS idx_incidentes_data ON incidentes(data);
CREATE INDEX IF NOT EXISTS idx_incidentes_gravidade ON incidentes(gravidade);

-- ----------------------------------------------------------------------------
-- 10. SOLICITACOES DE RETIRADA DE EPI
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS solicitacoes (
    id             TEXT PRIMARY KEY,
    user_id        TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    epi_id         TEXT REFERENCES epis(id) ON DELETE SET NULL,
    epi_nome       TEXT,
    motivo         TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'pendente' CHECK (status IN ('pendente', 'aprovado', 'negado', 'entregue')),
    data           TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_aprovacao TIMESTAMP,
    data_negacao   TIMESTAMP,
    data_entrega   TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_solicitacoes_user ON solicitacoes(user_id);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_status ON solicitacoes(status);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_epi ON solicitacoes(epi_id);
CREATE INDEX IF NOT EXISTS idx_solicitacoes_data ON solicitacoes(data);

-- ----------------------------------------------------------------------------
-- 11. VERIFICACOES DE EPI (fotos e analise IA)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS verificacoes (
    id          TEXT PRIMARY KEY,
    user_id     TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    nome        TEXT NOT NULL,
    obra        TEXT,
    data        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    epis        JSONB NOT NULL DEFAULT '[]'::jsonb,       -- ids dos EPIs usados
    fotos       JSONB NOT NULL DEFAULT '[]'::jsonb,       -- URLs/base64 das fotos
    obs         TEXT,
    ia          JSONB,                                     -- resultado da analise de IA
    status      TEXT NOT NULL DEFAULT 'pendente' CHECK (status IN ('pendente', 'aprovada', 'reprovada')),
    revisor     TEXT REFERENCES usuarios(id) ON DELETE SET NULL,
    nota        TEXT,
    revisado_em TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_verificacoes_user ON verificacoes(user_id);
CREATE INDEX IF NOT EXISTS idx_verificacoes_status ON verificacoes(status);
CREATE INDEX IF NOT EXISTS idx_verificacoes_data ON verificacoes(data);

-- ----------------------------------------------------------------------------
-- FIM DO SCHEMA
-- ============================================================================

COMMENT ON TABLE usuarios IS 'Usuários do sistema: trabalhadores e almoxarifes';
COMMENT ON TABLE sites IS 'Canteiros de obra cadastrados na rede';
COMMENT ON TABLE epis IS 'Catálogo de Equipamentos de Proteção Individual';
COMMENT ON TABLE estoque_fisico IS 'Quantidade física disponível no almoxarifado por EPI';
COMMENT ON TABLE logs IS 'Checklists diários de adesão aos EPIs';
COMMENT ON TABLE log_epis IS 'Qual EPI foi marcado em qual checklist';
COMMENT ON TABLE estoque IS 'EPIs atualmente em uso por cada trabalhador';
COMMENT ON TABLE mensagens IS 'Mensagens do chat entre trabalhador e almoxarife';
COMMENT ON TABLE ideias IS 'Ideias e sugestões de melhoria enviadas pelos usuários';
COMMENT ON TABLE ideia_votos IS 'Apoios (votos) das ideias';
COMMENT ON TABLE incidentes IS 'Relatos de incidentes de segurança';
COMMENT ON TABLE solicitacoes IS 'Solicitações de retirada de EPI dos trabalhadores';
COMMENT ON TABLE verificacoes IS 'Verificações de uso de EPI com fotos e análise de IA';
