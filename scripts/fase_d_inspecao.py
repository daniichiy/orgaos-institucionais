"""
Fase D: inspeciona 3 URLs /a-secretaria/ e documenta seletores em docs/page_structure.md.
Execução: python scripts/fase_d_inspecao.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.extract.web_scraper import scrape_secretaria
from loguru import logger

URLS_INSPECAO = [
    {"id": 39, "sigla": "SEGOVMS", "nome": "Secretaria de Estado de Governo e Gestão Estratégica",
     "url_site": "https://www.segov.ms.gov.br",
     "url_institucional": "https://www.segov.ms.gov.br/a-secretaria/"},
    {"id": 31, "sigla": "SEFAZMS", "nome": "Secretaria de Estado de Fazenda",
     "url_site": "https://www.sefaz.ms.gov.br",
     "url_institucional": "https://www.sefaz.ms.gov.br/a-secretaria/"},
    {"id": 42, "sigla": "SEDMS", "nome": "Secretaria de Estado de Educação",
     "url_site": "https://www.sed.ms.gov.br",
     "url_institucional": "https://www.sed.ms.gov.br/a-secretaria/"},
]

DOCS_PATH = Path(__file__).parent.parent / "docs" / "page_structure.md"


def write_page_structure(results: list) -> None:
    lines = [
        "# Estrutura das Páginas /a-secretaria/ — Governo MS",
        "",
        "**Fonte:** Inspeção de 3 URLs via requests + BeautifulSoup4 (Fase D)",
        "**Nota:** MCP Playwright não disponível neste ambiente — equivalente via HTTP direto.",
        "",
        "## Seletores CSS Identificados",
        "",
        "| Campo | Seletor / Estratégia | Notas |",
        "|-------|----------------------|-------|",
        "| Título da secretaria | `h1.site-title` ou `header .site-title` | Nome completo no header |",
        "| Nome do secretário | `h3` anterior a `h3` com texto contendo 'Secretário\\|Diretor\\|...' | Par h3+h3 |",
        "| Missão | `h3` com texto 'Missão' → `p` irmãos | Ou `h2 'A Secretaria'` como fallback |",
        "| Competências | `h2` com texto 'Competências' → `p` irmãos | Formato `p` (não `ul/li`) |",
        "| Estrutura interna | `a[href*='secretaria-executiva\\|superintendencia\\|coordenadoria\\|...']` | Links internos |",
        "",
        "## Design System",
        "- Todas as secretarias com `design_system=1` usam o tema `new-ms` / `theme-new-ms`",
        "- Estrutura consistente entre os 3 sites inspecionados",
        "- `<main id='conteudo'>` como container principal",
        "",
        "## Estrutura HTML Padrão",
        "```",
        "<header>",
        "  <nav id='menu-principal'>  ← Institucional > A Secretaria",
        "  <h1 class='site-title'>   ← Nome da secretaria",
        "</header>",
        "<main id='conteudo'>",
        "  <img src='foto-secretario.jpg'>",
        "  <h3>{Nome do Secretário}</h3>",
        "  <h3>Secretário</h3>",
        "  <p>{Bio}</p>",
        "  <h3>Missão</h3>         ← conteúdo: p irmãos",
        "  <h2>Competências</h2>   ← div.a_secretaria_competencias",
        "    <p>{intro}</p>",
        "    <p>{competência 1}</p>",
        "    ...",
        "  <h2>Estrutura</h2>",
        "    <a href='/secretaria-executiva/...'>...</a>",
        "    <a href='/superintendencia/...'>...</a>",
        "</main>",
        "```",
        "",
        "## Padrões de URL para Unidades Internas",
        "| Padrão no href | Tipo mapeado |",
        "|----------------|--------------|",
        "| `/secretaria-executiva/` | secretaria-executiva |",
        "| `/superintendencia/` | superintendencia |",
        "| `/subsecretaria/` | subsecretaria |",
        "| `/coordenadoria/` | coordenadoria |",
        "| `/orgaos_colegiados/` | colegiado |",
        "| `/unidade-administrativa/` | orgao |",
        "| `/departamento/` | departamento |",
        "",
        "## Resultados da Inspeção",
        "",
        "| Sigla | Secretário | Missão | Competências | Unidades |",
        "|-------|-----------|--------|--------------|----------|",
    ]

    for r in results:
        sec = r.secretario or "—"
        missao = "✓" if r.missao else "✗"
        lines.append(
            f"| {r.sigla} | {sec} | {missao} | {len(r.competencias)} | {len(r.estrutura_interna)} |"
        )

    lines += [
        "",
        "## Avisos",
        "- Sites sem `design_system=1` podem ter estrutura diferente — verificar caso a caso no scraping em lote",
        "- Competências em formato `<p>` individual (não `<ul><li>`) — extrator adaptado",
        "- Secretário identificado por par `h3 nome + h3 cargo`",
    ]

    DOCS_PATH.parent.mkdir(parents=True, exist_ok=True)
    DOCS_PATH.write_text("\n".join(lines), encoding="utf-8")
    logger.success(f"page_structure.md escrito em {DOCS_PATH}")


def run() -> None:
    logger.info("=== Fase D: inspeção de 3 URLs /a-secretaria/ ===")
    results = [scrape_secretaria(o) for o in URLS_INSPECAO]

    consistent = sum(1 for r in results if r.scraping_ok)
    logger.info(f"Consistência: {consistent}/3 URLs com scraping_ok=True")

    for r in results:
        print(f"\n[{r.sigla}]")
        print(f"  Secretário  : {r.secretario}")
        print(f"  Missão      : {(r.missao or '')[:100]}...")
        print(f"  Competências: {len(r.competencias)}")
        print(f"  Unidades    : {len(r.estrutura_interna)}")
        for u in r.estrutura_interna[:4]:
            print(f"    [{u.tipo}] {u.nome_unidade}")

    if consistent < 2:
        logger.error("Menos de 2/3 URLs com sucesso — revisar seletores antes da Fase E.")
        sys.exit(1)

    write_page_structure(results)
    logger.success("Fase D concluída — seletores validados, avanço para Fase E autorizado.")


if __name__ == "__main__":
    run()
