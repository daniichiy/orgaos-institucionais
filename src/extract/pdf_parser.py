"""
Fase A: extrai e valida a hierarquia organizacional do organograma.pdf.
Usa pdfplumber para extrair texto + tabelas; valida siglas encontradas no PDF
contra a estrutura definida em src/models/org_structure.py.
Exporta data/hierarquia_raw.json e docs/pdf_extraction_notes.md.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import pdfplumber
from loguru import logger

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.models.org_structure import HIERARQUIA

ROOT = Path(__file__).parent.parent.parent
PDF_PATH = ROOT / "organograma.pdf"
OUTPUT_JSON = ROOT / "data" / "hierarquia_raw.json"
NOTES_PATH = ROOT / "docs" / "pdf_extraction_notes.md"

SIGLA_RE = re.compile(r"\(([A-Z][A-Za-z0-9\-/]+)\)")
HEADER_KEYWORDS = {"Diário", "ANEXO", "ESTRUTURA", "Leis", "autenticidade"}
Y_FOOTER = 550

# Normaliza siglas do Decreto para siglas do CSV (Orgaos.csv)
SIGLA_ALIASES: dict[str, str] = {
    "FADEB/MS": "FADEB",
    "SECC": "CASACIVIL",
}


# ---------------------------------------------------------------------------
# Extração do PDF
# ---------------------------------------------------------------------------

def _clean(text: str) -> str:
    """Remove artefatos de espaçamento de fontes ornamentadas do pdfplumber."""
    text = re.sub(r"(?<=[A-Za-záéíóúãâêô])\s(?=[a-záéíóúãâêô])", "", text)
    return " ".join(text.split())


def extract_text(page) -> str:
    raw = page.extract_text() or ""
    lines = [
        ln for ln in raw.splitlines()
        if ln.strip() and not any(kw in ln for kw in HEADER_KEYWORDS)
    ]
    return "\n".join(lines)


def extract_units_from_tables(page) -> list[dict]:
    """Extrai unidades das tabelas do PDF (estrutura mais limpa que texto corrido)."""
    units = []
    for table in page.extract_tables():
        for row in table:
            for cell in row:
                if not cell:
                    continue
                cell_clean = _clean(cell.replace("\n", " "))
                sigla_match = SIGLA_RE.search(cell_clean)
                nome = SIGLA_RE.sub("", cell_clean).strip().rstrip(",").strip()
                if nome:
                    units.append({
                        "nome": nome,
                        "sigla": sigla_match.group(1) if sigla_match else None,
                    })
    return units


# ---------------------------------------------------------------------------
# Validação
# ---------------------------------------------------------------------------

def _collect_siglas(node: dict, acc: set[str]) -> None:
    if node.get("sigla"):
        acc.add(node["sigla"].upper())
    for child in node.get("vinculados", []):
        _collect_siglas(child, acc)


def validate(hierarchy: dict, text: str) -> list[str]:
    """Cruza siglas encontradas no PDF vs siglas na hierarquia construída."""
    found = {
        SIGLA_ALIASES.get(s.upper(), s.upper())
        for s in SIGLA_RE.findall(text)
    }
    mapped: set[str] = set()
    _collect_siglas(hierarchy["hierarquia"], mapped)

    unmapped = found - mapped
    warnings = []
    if unmapped:
        warnings.append(f"Siglas no PDF sem mapeamento: {sorted(unmapped)}")
    return warnings


# ---------------------------------------------------------------------------
# Exportação de notas de extração
# ---------------------------------------------------------------------------

def write_notes(warnings: list[str], units: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Notas de Extração — organograma.pdf",
        "",
        "**Fonte:** Decreto Nº 16.165, de 25 de abril de 2023",
        "",
        "## Método",
        "- Texto via `pdfplumber.extract_text()`",
        "- Hierarquia em `src/models/org_structure.py` (Y-bands + tabelas)",
        "- Siglas por regex `\\([A-Z][A-Za-z0-9\\-/]+\\)`",
        "",
        "## Avisos de Validação",
    ]
    if warnings:
        for w in warnings:
            lines.append(f"- ⚠️ {w}")
    else:
        lines.append("- ✅ Todas as siglas do PDF mapeadas.")
    lines += [
        "",
        "## Unidades Extraídas das Tabelas",
        "| Nome | Sigla |",
        "|------|-------|",
    ]
    for u in units:
        lines.append(f"| {u['nome']} | {u['sigla'] or '—'} |")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def run() -> dict:
    if not PDF_PATH.exists():
        logger.error(f"PDF não encontrado: {PDF_PATH}")
        return {}

    with pdfplumber.open(PDF_PATH) as pdf:
        page = pdf.pages[0]
        text = extract_text(page)
        units = extract_units_from_tables(page)

    warnings = validate(HIERARQUIA, text)

    OUTPUT_JSON.write_text(
        json.dumps(HIERARQUIA, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_notes(warnings, units, NOTES_PATH)

    logger.success(
        f"hierarquia_raw.json exportado | {len(units)} unidades nas tabelas | "
        f"{len(warnings)} avisos"
    )
    for w in warnings:
        logger.warning(w)

    return HIERARQUIA


if __name__ == "__main__":
    run()
