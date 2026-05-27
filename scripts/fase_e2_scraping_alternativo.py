"""
Fase E2: scraping das URLs alternativas dos órgãos que retornaram 404 na Fase E.
Autarquias, fundações, agências e corpos militares usam rotas diferentes de /a-secretaria/.

Execução: python scripts/fase_e2_scraping_alternativo.py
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

RESULTS_PATH = ROOT / "data" / "scraping_results.json"
MAPA_PATH = ROOT / "data" / "mapa_orgaos.json"
DELAY = 0.4

# URLs alternativas fornecidas pela analista — órgãos não-secretaria usam rotas próprias
URLS_ALTERNATIVAS: dict[str, str] = {
    "FADEB":        "https://www.fadeb.ms.gov.br/a-fundacao/",
    "CBMMS":        "https://www.bombeiros.ms.gov.br/historico/missao/",
    "AEM":          "https://www.aem.ms.gov.br/a-agencia/",
    "PGEMS":        "https://www.pge.ms.gov.br/a-procuradoria-geral/",
    "FUNDECT":      "https://www.fundect.ms.gov.br/institucional/sobre/",
    "AGEHAB":       "https://www.agehab.ms.gov.br/a-agencia/",
    "PCMS":         "https://www.pc.ms.gov.br/a-delegacia-geral/",
    "FCMS":         "https://www.fundacaodecultura.ms.gov.br/a-fundacao/",
    "AGEPEN":       "https://www.agepen.ms.gov.br/a-agencia/",
    "FUNDESPORTE":  "https://www.fundesporte.ms.gov.br/quem-somos/a-fundacao/",
    "FUNTRAB":      "https://www.funtrab.ms.gov.br/a-fundacao/",
    "CGEMS":        "https://www.cge.ms.gov.br/a-controladoria-geral/",
    "JUCEMS":       "https://www.jucems.ms.gov.br/a-jucems/",
    "DETRAN":       "https://www.detran.ms.gov.br/o-departamento/",
    "AGEMS":        "https://www.agems.ms.gov.br/a-agencia/",
    "AGEPREV":      "https://www.ageprev.ms.gov.br/institucional/organograma/",
    "PMMS":         "https://www.pm.ms.gov.br/historico/",
    "AGRAER":       "https://www.agraer.ms.gov.br/a-agencia/",
    "IAGRO":        "https://www.iagro.ms.gov.br/a-agencia/",
    "IMASUL":       "https://www.imasul.ms.gov.br/o-instituto/",
    "HRMS":         "https://www.hospitalregional.ms.gov.br/missao/",
    "SECOM":        "https://www.segov.ms.gov.br/unidade-administrativa/secretaria-executiva-de-comunicacao/",
    "ACADEPOL":     "https://www.pc.ms.gov.br/unidade-administrativa/academia-de-policia-civil/",
    "ESCOLAGOV":    "https://www.escolagov.ms.gov.br/institucional/apresentacao/",
    "CGP":          "https://www.cgp.sejusp.ms.gov.br/a-coordenadoria-geral/",
    "MSGAS":        "https://msgas.com.br/a-empresa/",
    "UEMS":         "https://www.uems.br/reitoria/reitoria/Historia-Missao",
    "FUNDTUR":      "https://www.turismo.ms.gov.br/institucional/fundacao-de-turismo-de-ms/",
    "SANESUL":      "https://www.sanesul.ms.gov.br/institucional",
    "SUGESP":       "https://www.sed.ms.gov.br/unidade-administrativa/superintendencia-de-gestao-de-pessoas/",
    # Sem URL: AGESUL, FUNSAU, FERTELEDUCATIVAMS
}


def _carregar_mapa() -> dict[str, dict]:
    """Retorna mapa sigla → registro do mapa_orgaos.json."""
    orgaos = json.loads(MAPA_PATH.read_text(encoding="utf-8"))
    return {o["sigla"]: o for o in orgaos}


def _carregar_resultados() -> dict[str, dict]:
    """Retorna mapa sigla → registro atual de scraping_results.json."""
    dados = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    return {r["sigla"]: r for r in dados}


def _salvar_resultados(resultados_por_sigla: dict[str, dict]) -> None:
    payload = list(resultados_por_sigla.values())
    RESULTS_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def run() -> None:
    mapa = _carregar_mapa()
    resultados = _carregar_resultados()

    alvos = list(URLS_ALTERNATIVAS.items())
    logger.info(f"Fase E2: {len(alvos)} órgãos com URLs alternativas")

    sucesso = 0
    falha = 0

    for i, (sigla, nova_url) in enumerate(alvos, 1):
        if sigla not in mapa:
            logger.warning(f"[{i:2}/{len(alvos)}] {sigla}: não encontrado em mapa_orgaos.json — pulando")
            continue

        orgao = dict(mapa[sigla])
        orgao["url_institucional"] = nova_url

        logger.info(f"[{i:2}/{len(alvos)}] {sigla} → {nova_url}")

        result: SecretariaRaw = scrape_secretaria(orgao)

        log_scraping(
            db_path=DB_PATH,
            secretaria_id=result.id,
            url=nova_url,
            status_code=result.http_status,
            sucesso=result.scraping_ok,
            erro=result.erro,
        )

        resultados[sigla] = result.model_dump()

        if result.scraping_ok:
            sucesso += 1
        else:
            falha += 1
            logger.warning(f"  Falha: {result.erro}")

        if i % 5 == 0:
            _salvar_resultados(resultados)

        if i < len(alvos):
            time.sleep(DELAY)

    _salvar_resultados(resultados)

    total_ok = sum(1 for r in resultados.values() if r["scraping_ok"])
    logger.info("─" * 60)
    logger.info("RESUMO — Fase E2")
    logger.info(f"  Processados   : {len(alvos)}")
    logger.info(f"  OK nesta fase : {sucesso}")
    logger.info(f"  Falha         : {falha}")
    logger.info(f"  Total OK geral: {total_ok}/{len(resultados)}")
    logger.info("─" * 60)
    logger.success(f"scraping_results.json atualizado → {RESULTS_PATH}")


if __name__ == "__main__":
    run()
