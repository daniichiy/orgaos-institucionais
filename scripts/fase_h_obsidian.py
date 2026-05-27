"""
Fase H: geração e exportação local das notas Obsidian de secretarias.
Lê institucional.db → gera markdown estruturado → salva em vault_export/.

As notas são enviadas ao vault via MCP obsidian (Claude Code).
Execução: python scripts/fase_h_obsidian.py

Para reenviar ao vault, use o MCP obsidian_append_content com o conteúdo
de cada arquivo em vault_export/10-conhecimento/secretarias/.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.load.obsidian_writer import export_local
from loguru import logger


def run() -> None:
    logger.info("Fase H: gerando notas Obsidian a partir do SQLite...")
    secretarias = export_local()
    export_path = ROOT / "vault_export" / "10-conhecimento" / "secretarias"
    arquivos = list(export_path.glob("*.md"))
    logger.info(f"  {len(arquivos)} arquivos gerados em {export_path}")
    logger.info("  Envie ao vault via MCP: obsidian_append_content para cada arquivo.")
    logger.success("Fase H concluída — export local pronto.")


if __name__ == "__main__":
    run()
