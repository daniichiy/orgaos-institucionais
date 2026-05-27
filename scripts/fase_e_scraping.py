"""
Fase E: scraping em lote de todas as secretarias com url_institucional.
Lê data/mapa_orgaos.json → chama scrape_secretaria para cada →
salva data/scraping_results.json + registra em scraping_log do SQLite.

Execução: python scripts/fase_e_scraping.py
"""
import json
import sys
import time
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.extract.web_scraper import scrape_secretaria
from src.load.sqlite_loader import log_scraping, DB_PATH
from src.models.secretaria import SecretariaRaw

MAPA_PATH = ROOT / "data" / "mapa_orgaos.json"
RESULTS_PATH = ROOT / "data" / "scraping_results.json"
DELAY = 0.4   # segundos entre requisições — respeita os servidores


# ---------------------------------------------------------------------------
# Persistência intermediária
# ---------------------------------------------------------------------------

def _salvar_resultados(results: list[SecretariaRaw]) -> None:
    payload = [r.model_dump() for r in results]
    RESULTS_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _registrar_log(result: SecretariaRaw) -> None:
    log_scraping(
        db_path=DB_PATH,
        secretaria_id=result.id,
        url=result.url_institucional,
        status_code=result.http_status,
        sucesso=result.scraping_ok,
        erro=result.erro,
    )


# ---------------------------------------------------------------------------
# Resumo final
# ---------------------------------------------------------------------------

def _imprimir_resumo(results: list[SecretariaRaw]) -> dict:
    total = len(results)
    ok = sum(1 for r in results if r.scraping_ok)
    sem_url = sum(1 for r in results if not r.url_institucional)
    com_secretario = sum(1 for r in results if r.secretario)
    com_missao = sum(1 for r in results if r.missao)
    com_comp = sum(1 for r in results if r.competencias)
    erros = [r for r in results if not r.scraping_ok and r.url_institucional]

    logger.info("─" * 60)
    logger.info(f"RESUMO — Fase E")
    logger.info(f"  Total órgãos  : {total}")
    logger.info(f"  Scraping OK   : {ok}/{total - sem_url} com URL")
    logger.info(f"  Sem URL       : {sem_url}")
    logger.info(f"  Com secretário: {com_secretario} ({com_secretario*100//total}%)")
    logger.info(f"  Com missão    : {com_missao} ({com_missao*100//total}%)")
    logger.info(f"  Com competências: {com_comp}")
    if erros:
        logger.warning(f"  Falhas ({len(erros)}):")
        for r in erros:
            logger.warning(f"    [{r.sigla}] {r.erro}")
    logger.info("─" * 60)

    return {
        "total": total, "ok": ok, "sem_url": sem_url,
        "com_secretario": com_secretario, "com_missao": com_missao,
    }


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def run() -> list[SecretariaRaw]:
    orgaos: list[dict] = json.loads(MAPA_PATH.read_text(encoding="utf-8"))

    com_url = [o for o in orgaos if o.get("url_institucional")]
    sem_url = [o for o in orgaos if not o.get("url_institucional")]

    logger.info(f"Fase E: {len(com_url)} órgãos com URL | {len(sem_url)} sem URL (pulados)")

    results: list[SecretariaRaw] = []

    # Órgãos sem URL → registrar sem tentar scraping
    for o in sem_url:
        r = SecretariaRaw(
            id=o["id"], sigla=o["sigla"], nome=o["nome"],
            url_site=o.get("url_site") or "",
            url_institucional="",
            erro="sem url_institucional",
        )
        results.append(r)
        _registrar_log(r)

    # Scraping em lote
    for i, orgao in enumerate(com_url, 1):
        sigla = orgao["sigla"]
        logger.info(f"[{i:2}/{len(com_url)}] {sigla} → {orgao['url_institucional']}")

        result = scrape_secretaria(orgao)
        results.append(result)
        _registrar_log(result)

        # Salvar progresso incremental a cada 5 órgãos
        if i % 5 == 0:
            _salvar_resultados(results)

        if i < len(com_url):
            time.sleep(DELAY)

    _salvar_resultados(results)
    stats = _imprimir_resumo(results)

    if stats["com_secretario"] < 10:
        logger.error("Menos de 10 secretários extraídos — revisar seletores.")
        sys.exit(1)

    logger.success(f"scraping_results.json salvo → {RESULTS_PATH}")
    return results


if __name__ == "__main__":
    run()
