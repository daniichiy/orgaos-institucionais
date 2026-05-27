"""
Fase H: geração de notas Obsidian bidirecionais para secretarias do governo MS.
Lê SQLite → produz markdown estruturado para cada secretaria + índice geral.
"""
import json
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

from loguru import logger

ROOT = Path(__file__).parent.parent.parent
DB_PATH = ROOT / "data" / "institucional.db"
VAULT_EXPORT_PATH = ROOT / "vault_export" / "10-conhecimento" / "secretarias"

TODAY = date.today().isoformat()


# ---------------------------------------------------------------------------
# Consultas SQLite
# ---------------------------------------------------------------------------

def _load_secretarias(db_path: Path) -> list[dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM secretaria WHERE ativa = 1 ORDER BY sigla"
    ).fetchall()
    secretarias = []
    for r in rows:
        d = dict(r)
        d["competencias"] = json.loads(d["competencias"] or "[]")
        unidades = conn.execute(
            "SELECT nome_unidade, tipo, nivel_hierarquico FROM estrutura_interna "
            "WHERE secretaria_id = ? ORDER BY tipo, nome_unidade",
            (d["id"],),
        ).fetchall()
        d["estrutura_interna"] = [dict(u) for u in unidades]
        secretarias.append(d)
    conn.close()
    return secretarias


# ---------------------------------------------------------------------------
# Formatadores de nota
# ---------------------------------------------------------------------------

def _frontmatter(s: dict) -> str:
    secretario = s.get("secretario") or ""
    tags = ["governo-ms", "xvia", "secretaria"]
    return f"""---
tipo: secretaria-estadual
sigla: {s['sigla']}
nome: "{s['nome']}"
secretario: "{secretario}"
url_site: {s.get('url_site') or ''}
url_institucional: {s.get('url_institucional') or ''}
design_system: {s.get('design_system') or 0}
tags: {json.dumps(tags, ensure_ascii=False)}
projeto: xvia
data_scraped: {TODAY}
---"""


def _missao_section(s: dict) -> str:
    if not s.get("missao"):
        return "\n## Missão\n\n> Dado não disponível — página institucional sem a rota `/a-secretaria/` padrão.\n"
    return f"\n## Missão\n\n{s['missao']}\n"


def _competencias_section(s: dict) -> str:
    comps = s.get("competencias") or []
    if not comps:
        return "\n## Competências\n\n> Dados não disponíveis.\n"
    items = "\n".join(f"- {c}" for c in comps)
    return f"\n## Competências\n\n{items}\n"


def _estrutura_section(s: dict) -> str:
    unidades = s.get("estrutura_interna") or []
    if not unidades:
        return "\n## Estrutura Interna\n\n> Unidades internas não mapeadas.\n"
    linhas = ["| Unidade | Tipo |", "|---------|------|"]
    for u in unidades:
        nome = u["nome_unidade"].replace("|", "-")
        tipo = u.get("tipo") or "—"
        linhas.append(f"| {nome} | {tipo} |")
    tabela = "\n".join(linhas)
    return f"\n## Estrutura Interna\n\n{tabela}\n"


def build_note(s: dict) -> str:
    sigla = s["sigla"]
    nome = s["nome"]
    secretario = s.get("secretario") or "—"
    url_site = s.get("url_site") or ""
    url_inst = s.get("url_institucional") or ""

    header = f"# {sigla} — {nome}\n\n**Secretário(a):** {secretario}\n"
    if url_site:
        header += f"**Site:** [{url_site}]({url_site})\n"

    return "\n".join([
        _frontmatter(s),
        "",
        header,
        _missao_section(s),
        _competencias_section(s),
        _estrutura_section(s),
        "## Referências",
        "",
        "- [[index-secretarias]]",
        "- [[10-conhecimento/setdig/estrutura-organizacional|Estrutura Organizacional MS]]",
        *(
            [f"- [Página Institucional]({url_inst})"]
            if url_inst else []
        ),
        "",
    ])


def build_index(secretarias: list[dict]) -> str:
    header = f"""---
tipo: indice
tags: [governo-ms, xvia, secretaria, moc]
projeto: xvia
data_atualizado: {TODAY}
---

# Secretarias do Governo do Estado de Mato Grosso do Sul

> Mapeamento institucional — XVia / SETDIG
> Fonte: Decreto Nº 16.165/2023 | Dados extraídos em {TODAY}

"""
    linhas = ["| Sigla | Nome | Secretário(a) | Missão | Competências |",
              "|-------|------|---------------|--------|--------------|"]
    for s in sorted(secretarias, key=lambda x: x["sigla"]):
        sigla = s["sigla"]
        nome = s["nome"]
        sec = s.get("secretario") or "—"
        missao = "✓" if s.get("missao") else "✗"
        n_comp = len(s.get("competencias") or [])
        linhas.append(f"| [[{sigla}\\|{sigla}]] | {nome} | {sec} | {missao} | {n_comp} |")

    return header + "\n".join(linhas) + "\n\n## Referências\n\n- [[10-conhecimento/setdig/estrutura-organizacional|Estrutura Organizacional]]\n"


# ---------------------------------------------------------------------------
# Export local (artefatos intermediários)
# ---------------------------------------------------------------------------

def export_local(db_path: Path = DB_PATH, export_path: Path = VAULT_EXPORT_PATH) -> list[dict]:
    secretarias = _load_secretarias(db_path)
    export_path.mkdir(parents=True, exist_ok=True)

    for s in secretarias:
        note = build_note(s)
        (export_path / f"{s['sigla']}.md").write_text(note, encoding="utf-8")

    index = build_index(secretarias)
    (export_path / "index-secretarias.md").write_text(index, encoding="utf-8")

    logger.success(f"Export local: {len(secretarias)} notas + índice → {export_path}")
    return secretarias


if __name__ == "__main__":
    export_local()
