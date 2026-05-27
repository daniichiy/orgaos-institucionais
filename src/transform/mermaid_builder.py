"""
Fase G: gera diagrama Mermaid do organograma oficial (Decreto 16.165/2023).
Lê data/hierarquia_raw.json → escreve docs/organograma.md
"""
import json
import re
import sys
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).parent.parent.parent
HIERARQUIA_PATH = ROOT / "data" / "hierarquia_raw.json"
OUTPUT_PATH = ROOT / "docs" / "organograma.md"


def _sanitize(text: str) -> str:
    """Remove aspas e caracteres que quebram sintaxe Mermaid."""
    text = text.replace('"', "'").replace("[", "(").replace("]", ")")
    return re.sub(r"[^\w\s\-_().,;:/çãõáéíóúàâêôüÇÃÕÁÉÍÓÚÀÂÊÔÜ]", "", text).strip()


def _node_id(nome: str, sigla: str | None, counter: list[int]) -> str:
    """Gera ID único para o nó Mermaid."""
    counter[0] += 1
    base = sigla if sigla else f"N{counter[0]}"
    return re.sub(r"[^A-Za-z0-9_]", "_", base)


def _build_lines(
    node: dict,
    parent_id: str | None,
    counter: list[int],
    lines: list[str],
) -> str:
    """Recursivamente gera definições e arestas Mermaid. Retorna node_id."""
    sigla = node.get("sigla")
    nome = _sanitize(node.get("nome", ""))
    nid = _node_id(nome, sigla, counter)

    label = f"{sigla} — {nome}" if sigla else nome
    label = label[:80]  # trunca labels muito longos

    lines.append(f'    {nid}["{label}"]')

    if parent_id:
        lines.append(f"    {parent_id} --> {nid}")

    for filho in node.get("vinculados", []):
        _build_lines(filho, nid, counter, lines)

    return nid


def build_mermaid(hierarquia_path: Path = HIERARQUIA_PATH) -> str:
    data = json.loads(hierarquia_path.read_text(encoding="utf-8"))
    raiz = data["hierarquia"]

    lines: list[str] = ["graph TD"]
    counter = [0]
    _build_lines(raiz, None, counter, lines)

    return "\n".join(lines)


def run(
    hierarquia_path: Path = HIERARQUIA_PATH,
    output_path: Path = OUTPUT_PATH,
) -> None:
    logger.info("Fase G: gerando diagrama Mermaid do organograma...")

    mermaid = build_mermaid(hierarquia_path)
    node_count = mermaid.count("[\"")
    edge_count = mermaid.count(" --> ")
    logger.info(f"  Nós: {node_count} | Arestas: {edge_count}")

    data = json.loads(hierarquia_path.read_text(encoding="utf-8"))

    content = f"""# Organograma do Governo do Estado de Mato Grosso do Sul

**Fonte:** {data.get('fonte', 'Decreto Nº 16.165/2023')}
**Leis de referência:** {data.get('lei', 'Lei nº 6.035/2022 e Lei nº 6.042/2023')}
**Gerado automaticamente por:** `src/transform/mermaid_builder.py`

```mermaid
{mermaid}
```

## Legenda

- Nós sem sigla representam unidades internas (assessorias, secretarias-executivas, conselhos)
- Hierarquia derivada do Decreto de estrutura organizacional — não inclui subunidades internas das secretarias
- Para estrutura interna de cada secretaria, consulte a tabela `estrutura_interna` no SQLite
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    logger.success(f"organograma.md gerado → {output_path}")


if __name__ == "__main__":
    run()
