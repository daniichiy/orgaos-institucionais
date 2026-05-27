"""
Fase B: lê Orgaos.csv + Site.csv, faz JOIN por orgaoId, filtra ativo=1
e exporta data/mapa_orgaos.json com url_institucional calculada.
"""
import json
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
from loguru import logger

ROOT = Path(__file__).parent.parent.parent
DATA_DIR = ROOT / "data"
ORGAOS_CSV = DATA_DIR / "Orgaos.csv"
SITES_CSV = DATA_DIR / "Site.csv"
OUTPUT_JSON = DATA_DIR / "mapa_orgaos.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _url_depth(url: str) -> int:
    """Número de segmentos de path — menor = mais raiz."""
    parsed = urlparse(str(url))
    return len([p for p in parsed.path.split("/") if p])


def _url_institucional(url: str) -> str | None:
    if not url or pd.isna(url):
        return None
    parsed = urlparse(str(url).rstrip("/"))
    base = f"{parsed.scheme}://{parsed.netloc}"
    return f"{base}/a-secretaria/"


# ---------------------------------------------------------------------------
# Carregamento
# ---------------------------------------------------------------------------

def load_orgaos() -> pd.DataFrame:
    df = pd.read_csv(ORGAOS_CSV)
    df = df[df["ativo"] == 1].copy()
    logger.info(f"Órgãos ativos: {len(df)}")
    return df


def load_sites() -> pd.DataFrame:
    df = pd.read_csv(SITES_CSV)
    df = df[df["ativo"] == 1].copy()
    logger.info(f"Sites ativos: {len(df)}")
    return df


# ---------------------------------------------------------------------------
# Seleção do site principal por órgão
# ---------------------------------------------------------------------------

def _sigla_in_url(url: str, sigla: str) -> bool:
    """True se a sigla do órgão aparece no hostname da URL."""
    if not url or pd.isna(url) or not sigla:
        return False
    host = urlparse(str(url)).netloc.lower()
    return sigla.lower() in host


def select_primary_sites(sites: pd.DataFrame, sigla_map: dict[int, str]) -> pd.DataFrame:
    """
    Para cada orgaoId mantém apenas o site principal.
    Prioridade: sigla no hostname > designSystem=1 > menor profundidade > menor id.
    """
    df = sites.copy()
    df["_depth"] = df["url"].apply(_url_depth)
    df["_ds"] = df["designSystem"].fillna(0).astype(int)
    df["_sigla_match"] = df.apply(
        lambda r: int(_sigla_in_url(r["url"], sigla_map.get(int(r["orgaoId"]), ""))),
        axis=1,
    )

    primary = (
        df.sort_values(
            ["orgaoId", "_sigla_match", "_ds", "_depth", "id"],
            ascending=[True, False, False, True, True],
        )
        .drop_duplicates(subset="orgaoId", keep="first")
        .drop(columns=["_depth", "_ds", "_sigla_match"])
    )
    logger.info(f"Sites primários selecionados: {len(primary)}")
    return primary


# ---------------------------------------------------------------------------
# JOIN
# ---------------------------------------------------------------------------

def join_orgaos_sites(orgaos: pd.DataFrame, sites: pd.DataFrame) -> pd.DataFrame:
    sigla_map = orgaos.set_index("id")["sigla"].to_dict()
    primary = select_primary_sites(sites, sigla_map)

    cols_site = ["id", "nome", "url", "orgaoId", "designSystem", "matomoIdSite"]
    merged = orgaos.merge(
        primary[cols_site],
        left_on="id",
        right_on="orgaoId",
        how="left",
        suffixes=("_orgao", "_site"),
    )

    merged["url_institucional"] = merged["url"].apply(_url_institucional)

    sem_site = merged["url"].isna().sum()
    logger.info(f"Resultado JOIN: {len(merged)} órgãos ({sem_site} sem site cadastrado)")
    return merged


# ---------------------------------------------------------------------------
# Exportação
# ---------------------------------------------------------------------------

def _row_to_dict(row: pd.Series) -> dict:
    def safe_int(v):
        return int(v) if pd.notna(v) else None

    return {
        "id": int(row["id_orgao"]),
        "sigla": row["sigla"],
        "nome": row["nome_orgao"],
        "url_site": row["url"] if pd.notna(row["url"]) else None,
        "url_institucional": row["url_institucional"],
        "design_system": safe_int(row.get("designSystem")),
        "matomo_id": safe_int(row.get("matomoIdSite")),
    }


def export_mapa(df: pd.DataFrame, output: Path = OUTPUT_JSON) -> list[dict]:
    records = [_row_to_dict(row) for _, row in df.iterrows()]
    output.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    com_url = sum(1 for r in records if r["url_site"])
    com_inst = sum(1 for r in records if r["url_institucional"])
    logger.success(
        f"mapa_orgaos.json → {len(records)} órgãos | "
        f"{com_url} com site | {com_inst} com url_institucional"
    )
    return records


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def run() -> list[dict]:
    orgaos = load_orgaos()
    sites = load_sites()
    merged = join_orgaos_sites(orgaos, sites)
    return export_mapa(merged)


if __name__ == "__main__":
    run()
