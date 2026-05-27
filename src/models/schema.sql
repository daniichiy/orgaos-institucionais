-- Schema: Pipeline de Inteligência Institucional — Governo MS
-- Fonte: Decreto 16.165/2023 + Orgaos.csv + Site.csv + scraping /a-secretaria/

CREATE TABLE IF NOT EXISTS secretaria (
    id                INTEGER PRIMARY KEY,   -- id do Orgaos.csv
    sigla             TEXT    NOT NULL,
    nome              TEXT    NOT NULL,
    url_site          TEXT,
    url_institucional TEXT,
    design_system     INTEGER DEFAULT 0,     -- 1 = usa design system gov MS
    matomo_id         INTEGER,
    secretario        TEXT,                  -- preenchido pelo scraping
    missao            TEXT,                  -- preenchido pelo scraping
    competencias      TEXT,                  -- JSON array; preenchido pelo scraping
    ativa             INTEGER DEFAULT 1,
    criado_em         TEXT    DEFAULT (datetime('now')),
    atualizado_em     TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS estrutura_interna (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    secretaria_id      INTEGER NOT NULL REFERENCES secretaria(id) ON DELETE CASCADE,
    nome_unidade       TEXT    NOT NULL,
    tipo               TEXT,                 -- 'secretaria-executiva' | 'subsecretaria' | 'agencia' | 'fundacao' | 'outro'
    nivel_hierarquico  INTEGER,              -- 1 = direto, 2 = sub-unidade, etc.
    sigla_unidade      TEXT
);

CREATE TABLE IF NOT EXISTS scraping_log (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    secretaria_id  INTEGER REFERENCES secretaria(id),
    url            TEXT,
    timestamp      TEXT    DEFAULT (datetime('now')),
    status_code    INTEGER,
    sucesso        INTEGER DEFAULT 0,        -- 0 = falha, 1 = sucesso
    erro           TEXT
);

-- Índices de suporte às consultas mais frequentes
CREATE INDEX IF NOT EXISTS idx_secretaria_sigla   ON secretaria(sigla);
CREATE INDEX IF NOT EXISTS idx_estrutura_sec_id   ON estrutura_interna(secretaria_id);
CREATE INDEX IF NOT EXISTS idx_log_sec_id         ON scraping_log(secretaria_id);
CREATE INDEX IF NOT EXISTS idx_log_sucesso        ON scraping_log(sucesso);
