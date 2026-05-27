"""
Fase F: upsert de dados de scraping no SQLite.
Lê scraping_results.json → atualiza secretario/missao/competencias
e insere estrutura_interna para cada órgão com scraping_ok=True.

Execução: python scripts/fase_f_carga_sqlite.py
"""
import json
import sqlite3
import sys
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.load.sqlite_loader import (
    DB_PATH,
    upsert_scraping_data,
    insert_estrutura_interna,
    validate,
)

RESULTS_PATH = ROOT / "data" / "scraping_results.json"


def _limpar_estrutura_interna(db_path: Path) -> None:
    """Remove registros anteriores antes do upsert completo."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM estrutura_interna")
    logger.info("estrutura_interna limpa para reinserção completa")


def run() -> None:
    resultados: list[dict] = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    com_dados = [r for r in resultados if r.get("scraping_ok")]
    sem_dados = [r for r in resultados if not r.get("scraping_ok")]

    logger.info(f"Fase F: {len(com_dados)} com dados | {len(sem_dados)} sem dados")

    _limpar_estrutura_interna(DB_PATH)

    atualizados = 0
    unidades_inseridas = 0

    for r in com_dados:
        upsert_scraping_data(DB_PATH, r["id"], r)
        atualizados += 1

        unidades = r.get("estrutura_interna") or []
        if unidades:
            insert_estrutura_interna(DB_PATH, r["id"], unidades)
            unidades_inseridas += len(unidades)

    logger.info(f"  Secretarias atualizadas  : {atualizados}")
    logger.info(f"  Unidades internas salvas : {unidades_inseridas}")

    stats = validate(DB_PATH)
    logger.info(
        f"  Validação final | total={stats['total']} | "
        f"secretario={stats['pct_secretario']}% | missao={stats['pct_missao']}%"
    )

    with sqlite3.connect(DB_PATH) as conn:
        n_unidades = conn.execute("SELECT COUNT(*) FROM estrutura_interna").fetchone()[0]
        n_logs = conn.execute("SELECT COUNT(*) FROM scraping_log").fetchone()[0]
    logger.info(f"  estrutura_interna: {n_unidades} registros | scraping_log: {n_logs} entradas")

    logger.success("Fase F concluída — SQLite atualizado com dados de scraping.")


if __name__ == "__main__":
    run()
