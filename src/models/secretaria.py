"""Modelos Pydantic para dados brutos extraídos do scraping de /a-secretaria/."""
from typing import Optional
from pydantic import BaseModel, field_validator


class UnidadeInterna(BaseModel):
    nome_unidade: str
    tipo: Optional[str] = None       # secretaria-executiva | superintendencia | subsecretaria | coordenadoria | colegiado | orgao
    nivel_hierarquico: int = 1
    sigla_unidade: Optional[str] = None
    url: Optional[str] = None


class SecretariaRaw(BaseModel):
    id: int
    sigla: str
    nome: str
    url_site: str
    url_institucional: str
    secretario: Optional[str] = None
    missao: Optional[str] = None
    competencias: list[str] = []
    estrutura_interna: list[UnidadeInterna] = []
    scraping_ok: bool = False
    http_status: Optional[int] = None
    erro: Optional[str] = None

    @field_validator("competencias", mode="before")
    @classmethod
    def limpar_competencias(cls, v):
        if isinstance(v, list):
            return [c.strip() for c in v if c and c.strip()]
        return v
