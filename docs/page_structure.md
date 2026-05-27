# Estrutura das Páginas /a-secretaria/ — Governo MS

**Fonte:** Inspeção de 3 URLs via requests + BeautifulSoup4 (Fase D)
**Nota:** MCP Playwright não disponível neste ambiente — equivalente via HTTP direto.

## Seletores CSS Identificados

| Campo | Seletor / Estratégia | Notas |
|-------|----------------------|-------|
| Título da secretaria | `h1.site-title` ou `header .site-title` | Nome completo no header |
| Nome do secretário | `h3` anterior a `h3` com texto contendo 'Secretário\|Diretor\|...' | Par h3+h3 |
| Missão | `h3` com texto 'Missão' → `p` irmãos | Ou `h2 'A Secretaria'` como fallback |
| Competências | `h2` com texto 'Competências' → `p` irmãos | Formato `p` (não `ul/li`) |
| Estrutura interna | `a[href*='secretaria-executiva\|superintendencia\|coordenadoria\|...']` | Links internos |

## Design System
- Todas as secretarias com `design_system=1` usam o tema `new-ms` / `theme-new-ms`
- Estrutura consistente entre os 3 sites inspecionados
- `<main id='conteudo'>` como container principal

## Estrutura HTML Padrão
```
<header>
  <nav id='menu-principal'>  ← Institucional > A Secretaria
  <h1 class='site-title'>   ← Nome da secretaria
</header>
<main id='conteudo'>
  <img src='foto-secretario.jpg'>
  <h3>{Nome do Secretário}</h3>
  <h3>Secretário</h3>
  <p>{Bio}</p>
  <h3>Missão</h3>         ← conteúdo: p irmãos
  <h2>Competências</h2>   ← div.a_secretaria_competencias
    <p>{intro}</p>
    <p>{competência 1}</p>
    ...
  <h2>Estrutura</h2>
    <a href='/secretaria-executiva/...'>...</a>
    <a href='/superintendencia/...'>...</a>
</main>
```

## Padrões de URL para Unidades Internas
| Padrão no href | Tipo mapeado |
|----------------|--------------|
| `/secretaria-executiva/` | secretaria-executiva |
| `/superintendencia/` | superintendencia |
| `/subsecretaria/` | subsecretaria |
| `/coordenadoria/` | coordenadoria |
| `/orgaos_colegiados/` | colegiado |
| `/unidade-administrativa/` | orgao |
| `/departamento/` | departamento |

## Resultados da Inspeção

| Sigla | Secretário | Missão | Competências | Unidades |
|-------|-----------|--------|--------------|----------|
| SEGOVMS | Rodrigo Perez Ramos | ✓ | 6 | 9 |
| SEFAZMS | Flávio César Mendes de Oliveira | ✓ | 7 | 17 |
| SEDMS | Hélio Queiroz Daher | ✓ | 7 | 20 |

## Avisos
- Sites sem `design_system=1` podem ter estrutura diferente — verificar caso a caso no scraping em lote
- Competências em formato `<p>` individual (não `<ul><li>`) — extrator adaptado
- Secretário identificado por par `h3 nome + h3 cargo`