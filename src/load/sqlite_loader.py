"""
Fase C/F: cria o schema SQLite, semeia dados base de mapa_orgaos.json
e expõe funções de INSERT/UPDATE para os dados de scraping.
"""
import json
import sqlite3
from pathlib import Path
from typing import Any

from loguru import logger

ROOT = Path(__file__).parent.parent.parent
DB_PATH = ROOT / "data" / "institucional.db"
SCHEMA_PATH = ROOT / "src" / "models" / "schema.sql"
MAPA_PATH = ROOT / "data" / "mapa_orgaos.json"


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

def create_schema(db_path: Path = DB_PATH) -> None:
    ddl = SCHEMA_PATH.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(ddl)
    logger.info(f"Schema aplicado em {db_path.name}")


# ---------------------------------------------------------------------------
# Seed — dados base de mapa_orgaos.json (Fase B)
# ---------------------------------------------------------------------------

def seed_secretarias(
    db_path: Path = DB_PATH,
    mapa_path: Path = MAPA_PATH,
) -> int:
    orgaos: list[dict] = json.loads(mapa_path.read_text(encoding="utf-8"))

    rows = [
        (
            o["id"],
            o["sigla"],
            o["nome"],
            o.get("url_site"),
            o.get("url_institucional"),
            o.get("design_system") or 0,
            o.get("matomo_id"),
        )
        for o in orgaos
    ]

    sql = """
        INSERT INTO secretaria (id, sigla, nome, url_site, url_institucional,
                                design_system, matomo_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            sigla             = excluded.sigla,
            nome              = excluded.nome,
            url_site          = excluded.url_site,
            url_institucional = excluded.url_institucional,
            design_system     = excluded.design_system,
            matomo_id         = excluded.matomo_id,
            atualizado_em     = datetime('now')
    """
    with sqlite3.connect(db_path) as conn:
        conn.executemany(sql, rows)

    logger.success(f"Seed: {len(rows)} secretarias inseridas/atualizadas")
    return len(rows)


# ---------------------------------------------------------------------------
# Upsert de dados de scraping (Fase F)
# ---------------------------------------------------------------------------

def upsert_scraping_data(db_path: Path, orgao_id: int, data: dict[str, Any]) -> None:
    """Atualiza secretario, missao e competencias após scraping."""
    sql = """
        UPDATE secretaria
        SET secretario    = ?,
            missao        = ?,
            competencias  = ?,
            atualizado_em = datetime('now')
        WHERE id = ?
    """
    competencias_json = json.dumps(data.get("competencias", []), ensure_ascii=False)
    with sqlite3.connect(db_path) as conn:
        conn.execute(sql, (
            data.get("secretario"),
            data.get("missao"),
            competencias_json,
            orgao_id,
        ))


# ---------------------------------------------------------------------------
# Estrutura interna (Fase F)
# ---------------------------------------------------------------------------

def insert_estrutura_interna(
    db_path: Path,
    secretaria_id: int,
    unidades: list[dict[str, Any]],
) -> None:
    sql = """
        INSERT INTO estrutura_interna
            (secretaria_id, nome_unidade, tipo, nivel_hierarquico, sigla_unidade)
        VALUES (?, ?, ?, ?, ?)
    """
    rows = [
        (
            secretaria_id,
            u.get("nome_unidade", ""),
            u.get("tipo"),
            u.get("nivel_hierarquico", 1),
            u.get("sigla_unidade"),
        )
        for u in unidades
        if u.get("nome_unidade")
    ]
    if not rows:
        return
    with sqlite3.connect(db_path) as conn:
        conn.executemany(sql, rows)


# ---------------------------------------------------------------------------
# Log de scraping (Fases D/E)
# ---------------------------------------------------------------------------

def log_scraping(
    db_path: Path,
    secretaria_id: int | None,
    url: str,
    status_code: int | None,
    sucesso: bool,
    erro: str | None = None,
) -> None:
    sql = """
        INSERT INTO scraping_log (secretaria_id, url, status_code, sucesso, erro)
        VALUES (?, ?, ?, ?, ?)
    """
    with sqlite3.connect(db_path) as conn:
        conn.execute(sql, (secretaria_id, url, status_code, int(sucesso), erro))


# ---------------------------------------------------------------------------
# Validação pós-carga
# ---------------------------------------------------------------------------

def validate(db_path: Path = DB_PATH) -> dict[str, Any]:
    sql = """
        SELECT
            COUNT(*)                                                    AS total,
            SUM(CASE WHEN secretario  IS NOT NULL THEN 1 ELSE 0 END)   AS com_secretario,
            SUM(CASE WHEN missao      IS NOT NULL THEN 1 ELSE 0 END)   AS com_missao,
            SUM(CASE WHEN url_site    IS NOT NULL THEN 1 ELSE 0 END)   AS com_url,
            SUM(CASE WHEN design_system = 1       THEN 1 ELSE 0 END)   AS com_design_system
        FROM secretaria
    """
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(sql).fetchone()
        result = dict(row)

    total = result["total"] or 1
    result["pct_secretario"] = round(result["com_secretario"] * 100 / total, 1)
    result["pct_missao"] = round(result["com_missao"] * 100 / total, 1)

    logger.info(
        f"Validação SQLite | total={result['total']} | "
        f"secretario={result['pct_secretario']}% | "
        f"missao={result['pct_missao']}% | "
        f"com_url={result['com_url']}"
    )
    return result


# ---------------------------------------------------------------------------
# Entrypoint (Fase C: schema + seed)
# ---------------------------------------------------------------------------

def run() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    create_schema()
    seed_secretarias()
    stats = validate()

    if stats["total"] < 10:
        raise RuntimeError(
            f"Seed abaixo do esperado: {stats['total']} registros. "
            "Verifique mapa_orgaos.json antes de avançar para a Fase E."
        )

    logger.success("Fase C concluída — schema criado e seed aplicado.")


if __name__ == "__main__":
    run()
