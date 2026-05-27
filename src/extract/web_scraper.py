"""
Fase D/E: scraping das páginas /a-secretaria/ via requests + BeautifulSoup4.
(MCP Playwright não disponível neste ambiente — implementação equivalente.)
Extrai: secretário, missão, competências, estrutura interna.
"""
import re
import sys
import time
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup, Tag
from loguru import logger

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.models.secretaria import SecretariaRaw, UnidadeInterna

TIMEOUT = 15
MAX_RETRIES = 3
BACKOFF = 2.0

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; XVia-Scraper/1.0; SETDIG/MS)",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "pt-BR,pt;q=0.9",
}

# Padrões de URL → tipo da unidade interna
UNIT_PATTERNS: list[tuple[str, str]] = [
    ("secretaria-executiva",  "secretaria-executiva"),
    ("superintendencia",      "superintendencia"),
    ("subsecretaria",         "subsecretaria"),
    ("coordenadoria",         "coordenadoria"),
    ("orgaos_colegiados",     "colegiado"),
    ("unidade-administrativa","orgao"),
    ("departamento",          "departamento"),
    ("agencia",               "agencia"),
]

CARGO_WORDS = re.compile(
    r"secret[áa]ri[oa]|diretor|presidente|procurador|controlador|"
    r"delegado|comandante|superintendente|coordenador",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

def _fetch(url: str) -> tuple[Optional[requests.Response], Optional[str]]:
    """Busca URL com retry exponencial. Retorna (response, erro)."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            resp.raise_for_status()
            return resp, None
        except requests.HTTPError as e:
            return None, f"HTTP {e.response.status_code}"
        except requests.RequestException as e:
            if attempt == MAX_RETRIES:
                return None, str(e)
            time.sleep(BACKOFF ** attempt)
    return None, "max retries"


# ---------------------------------------------------------------------------
# Parsers de conteúdo
# ---------------------------------------------------------------------------

def _soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def _siblings_until_next_h2(tag: Tag) -> list[Tag]:
    """Coleta irmãos após `tag` até o próximo h2."""
    result = []
    for sibling in tag.next_siblings:
        if not isinstance(sibling, Tag):
            continue
        if sibling.name == "h2":
            break
        result.append(sibling)
    return result


def extract_secretario(soup: BeautifulSoup) -> Optional[str]:
    """
    Padrão: <h3>Nome</h3><h3>Secretário</h3>
    Encontra o h3 imediatamente anterior a um h3 com cargo.
    """
    h3s = soup.find_all("h3")
    for i, tag in enumerate(h3s):
        text = tag.get_text(strip=True)
        if CARGO_WORDS.search(text) and i > 0:
            nome = h3s[i - 1].get_text(strip=True)
            if nome and not CARGO_WORDS.search(nome):
                return nome
    # Fallback: primeiro h3 que não seja cargo nem heading de seção
    secao_re = re.compile(r"^(miss[aã]o|competências|estrutura|a secret|serviço)", re.IGNORECASE)
    for tag in h3s:
        text = tag.get_text(strip=True)
        if text and not CARGO_WORDS.search(text) and not secao_re.match(text):
            return text
    return None


def _find_heading(soup: BeautifulSoup, pattern: str, prefer: str = "h2") -> Optional[Tag]:
    """
    Localiza heading cujo texto contenha `pattern`.
    Prefere `prefer` (h2 ou h3) — evita itens de navegação lateral.
    """
    rx = re.compile(pattern, re.IGNORECASE)
    fallback = "h3" if prefer == "h2" else "h2"
    for tag in soup.find_all(prefer):
        if rx.search(tag.get_text(strip=True)):
            return tag
    for tag in soup.find_all(fallback):
        if rx.search(tag.get_text(strip=True)):
            return tag
    return None


def extract_missao(soup: BeautifulSoup) -> Optional[str]:
    # "Missão" aparece como h3 no conteúdo; "A Secretaria" como h2 alternativo
    h2 = _find_heading(soup, r"miss[aã]o", prefer="h3") or _find_heading(soup, r"a secret", prefer="h2")
    if not h2:
        return None
    paragraphs = [
        s.get_text(" ", strip=True)
        for s in _siblings_until_next_h2(h2)
        if isinstance(s, Tag) and s.name in ("p", "div") and s.get_text(strip=True)
    ]
    return " ".join(paragraphs) or None


INTRO_RE = re.compile(r"competências\s+estabelecidas|artigo\s+\d+|lei\s+n[oº°]", re.IGNORECASE)


def extract_competencias(soup: BeautifulSoup) -> list[str]:
    # h2 "Competências" tem o conteúdo real; h3 é item de navegação — preferir h2
    h2 = _find_heading(soup, r"competências", prefer="h2")
    if not h2:
        return []
    items: list[str] = []
    for sibling in _siblings_until_next_h2(h2):
        if not isinstance(sibling, Tag):
            continue
        if sibling.name in ("ul", "ol"):
            # Formato ul/li
            items += [li.get_text(" ", strip=True) for li in sibling.find_all("li")]
        elif sibling.name in ("p", "li"):
            text = sibling.get_text(" ", strip=True)
            # Pula intro ("estabelecidas no artigo X") e referências legais
            if text and not INTRO_RE.search(text):
                items.append(text)
    return [c for c in items if c]


def _unit_tipo(href: str) -> str:
    for pattern, tipo in UNIT_PATTERNS:
        if pattern in href:
            return tipo
    return "outro"


def extract_estrutura(soup: BeautifulSoup, base_url: str) -> list[UnidadeInterna]:
    unidades: list[UnidadeInterna] = []
    seen: set[str] = set()

    for a in soup.find_all("a", href=True):
        href: str = a["href"]
        # Só links internos que apontem para sub-unidades
        if not any(p in href for p, _ in UNIT_PATTERNS):
            continue
        nome = a.get_text(strip=True)
        if not nome or nome in seen or len(nome) < 5:
            continue
        seen.add(nome)
        tipo = _unit_tipo(href)
        url_full = href if href.startswith("http") else base_url.rstrip("/") + href
        unidades.append(UnidadeInterna(
            nome_unidade=nome,
            tipo=tipo,
            nivel_hierarquico=1,
            url=url_full,
        ))
    return unidades


# ---------------------------------------------------------------------------
# Scraping de uma secretaria
# ---------------------------------------------------------------------------

def scrape_secretaria(orgao: dict) -> SecretariaRaw:
    """Acessa /a-secretaria/ e extrai dados institucionais."""
    url = orgao.get("url_institucional") or ""
    sigla = orgao.get("sigla", "")

    base = SecretariaRaw(
        id=orgao["id"],
        sigla=sigla,
        nome=orgao["nome"],
        url_site=orgao.get("url_site") or "",
        url_institucional=url,
    )

    if not url:
        base.erro = "sem url_institucional"
        logger.warning(f"{sigla}: sem url_institucional — pulado")
        return base

    resp, erro = _fetch(url)

    if erro or resp is None:
        base.erro = erro
        base.http_status = getattr(resp, "status_code", None)
        logger.warning(f"{sigla}: {erro}")
        return base

    base.http_status = resp.status_code
    soup = _soup(resp.text)

    base.secretario = extract_secretario(soup)
    base.missao = extract_missao(soup)
    base.competencias = extract_competencias(soup)
    base.estrutura_interna = extract_estrutura(soup, orgao.get("url_site") or "")
    base.scraping_ok = True

    logger.info(
        f"{sigla}: secretario={'✓' if base.secretario else '✗'} | "
        f"missao={'✓' if base.missao else '✗'} | "
        f"competencias={len(base.competencias)} | "
        f"unidades={len(base.estrutura_interna)}"
    )
    return base


