# Plano de Implementação — XVia: Mapeamento Institucional do Governo MS

**Projeto:** XVia — Órgãos Institucionais  
**Equipe:** SETDIG / Secretaria-Executiva de Transformação Digital  
**Atualizado em:** 2026-05-27  
**Repositório:** `C:\Users\dichiy.SEGOV\Desktop\SETDIG\projeto xvia\orgaos-institucionais`

---

## 1. Contexto e Objetivo

O projeto mapeia o escopo institucional de cada secretaria do governo do estado de Mato Grosso do Sul: quem é o secretário, qual é a missão, quais são as competências e como se organiza internamente.

Os dados alimentam:
- Notas bidirecionais no Obsidian (base de conhecimento pessoal da analista)
- Banco SQLite consultável para análise e relatórios
- Diagrama Mermaid do organograma oficial

**Decreto de referência:** Nº 16.165, de 25 de abril de 2023  
**Leis base:** Lei nº 6.035/2022 e Lei nº 6.042/2023

---

## 2. Fontes de Dados

| Fonte | Descrição | Campos-chave |
|-------|-----------|--------------|
| `organograma.pdf` | Estrutura hierárquica oficial (Diário Oficial n. 11.140) | Hierarquia visual em PDF |
| `data/Orgaos.csv` | 49 órgãos cadastrados | id, sigla, nome, ativo |
| `data/Site.csv` | 97 sites/portais | id, nome, url, orgaoId, ativo, designSystem |
| `{url}/a-secretaria/` | Páginas institucionais dos sites | secretário, missão, competências, estrutura |

**Resultado do cruzamento (Fase B):**
- 47 órgãos ativos no Orgaos.csv
- 38 com site mapeado (url_institucional disponível)
- 9 sem site no cadastro: ESCOLAGOV, FUNSAU, CGP, MSGAS, UEMS, FUNDTUR, FERTELEDUCATIVAMS, SANESUL, SUGESP

**Resultado do scraping ampliado (Fase E + E2):**
- 43/47 órgãos com scraping_ok=True
- 70% com secretário | 62% com missão | 57% com competências
- 397 unidades internas mapeadas
- Falhas: FUNSAU (sem URL), FERTELEDUCATIVAMS (sem URL), AGESUL (HTTP 404), UEMS (SSL error)

---

## 3. Arquitetura do Pipeline

```
organograma.pdf ─┐
Orgaos.csv      ─┤─► EXTRACT ─► TRANSFORM ─► LOAD ─► SQLite + Obsidian
Site.csv        ─┘                                         │
/a-secretaria/  ──────────────────────────────────────────►┘
```

### Fases e dependências

```
[A] pdf_parser.py             → hierarquia_raw.json               (independente)
[B] csv_loader.py             → mapa_orgaos.json                  (independente)
[C] sqlite_loader.py          → schema + seed                     (depende A+B)
[D] inspect_pages.py          → page_structure.md + validação     (depende B)
[E] scrape_orgs.py            → scraping_results.json             (depende B+D)
[E2] scrape_alternate_routes.py → scraping_results.json (complemento) (depende E)
[F] load_scraped_data.py      → upsert dados + estrutura_interna  (depende C+E)
[G] mermaid_builder.py        → organograma.md                    (depende A)
[H] export_vault_notes.py     → notas no vault                    (depende F)
```

---

## 4. Status das Fases

| Fase | Descrição | Status | Artefatos Gerados |
|------|-----------|--------|-------------------|
| **A** | Extração do organograma.pdf | ✅ Concluída | `data/hierarquia_raw.json`, `docs/pdf_extraction_notes.md` |
| **B** | Cruzamento Orgaos.csv + Site.csv | ✅ Concluída | `data/mapa_orgaos.json` |
| **C** | Schema SQLite + seed | ✅ Concluída | `data/institucional.db` (47 registros) |
| **D** | Inspeção de 3 URLs /a-secretaria/ | ✅ Concluída | `docs/page_structure.md` |
| **E** | Scraping em lote (38 URLs) | ✅ Concluída | `data/scraping_results.json` (14 OK / 24 HTTP 404 / 9 sem URL) |
| **E2** | Scraping URLs alternativas (30 órgãos) | ✅ Concluída | `data/scraping_results.json` (43 OK / 4 sem dados / total 47) |
| **F** | Carga no SQLite (upsert + log) | ✅ Concluída | `data/institucional.db` (43 atualizados, 397 unidades internas) |
| **G** | Diagrama Mermaid | ✅ Concluída | `docs/organograma.md` (72 nós, 71 arestas) |
| **H** | Notas Obsidian bidirecionais | ✅ Concluída | vault: `10-conhecimento/secretarias/` (47 notas + índice) |

---

## 5. Estrutura do Repositório

```
orgaos-institucionais/
│
├── data/
│   ├── Orgaos.csv               # fonte — 49 órgãos
│   ├── Site.csv                 # fonte — 97 sites
│   ├── mapa_orgaos.json         # gerado (Fase B) — 47 órgãos com URL
│   ├── hierarquia_raw.json      # gerado (Fase A) — estrutura do Decreto 16.165
│   ├── institucional.db         # gerado (Fase C) — SQLite
│   └── scraping_results.json    # gerado (Fase E) — dados brutos
│
├── docs/
│   ├── pdf_extraction_notes.md  # gerado (Fase A) — notas de extração
│   ├── page_structure.md        # gerado (Fase D) — seletores CSS
│   └── organograma.md           # pendente (Fase G) — Mermaid
│
├── scripts/
│   ├── inspect_pages.py         # executa inspeção + documenta seletores
│   ├── scrape_orgs.py           # executa scraping em lote (rota /a-secretaria/)
│   ├── scrape_alternate_routes.py # scraping de URLs alternativas (autarquias, fundações)
│   ├── load_scraped_data.py     # upsert scraping_results.json → SQLite
│   └── export_vault_notes.py   # exporta notas Obsidian localmente
│
├── src/
│   ├── extract/
│   │   ├── csv_loader.py        # Fase B — 148 linhas
│   │   ├── pdf_parser.py        # Fase A — 167 linhas
│   │   └── web_scraper.py       # Fases D/E — 239 linhas
│   ├── transform/
│   │   └── mermaid_builder.py   # Fase G — pendente
│   ├── load/
│   │   ├── sqlite_loader.py     # Fases C/F — 199 linhas
│   │   └── obsidian_writer.py   # Fase H — pendente
│   └── models/
│       ├── org_structure.py     # Hierarquia do Decreto — 100 linhas
│       ├── schema.sql           # DDL SQLite
│       └── secretaria.py        # Pydantic models — 29 linhas
│
├── organograma.pdf              # fonte original
├── requirements.txt
└── plano.md                     # este arquivo
```

---

## 6. Schema SQLite

### Tabela `secretaria`
| Coluna | Tipo | Fonte |
|--------|------|-------|
| id | INTEGER PK | Orgaos.csv |
| sigla | TEXT | Orgaos.csv |
| nome | TEXT | Orgaos.csv |
| url_site | TEXT | Site.csv |
| url_institucional | TEXT | Calculado (url + /a-secretaria/) |
| design_system | INTEGER | Site.csv |
| matomo_id | INTEGER | Site.csv |
| secretario | TEXT | Scraping |
| missao | TEXT | Scraping |
| competencias | TEXT | Scraping (JSON array) |
| ativa | INTEGER | default 1 |

### Tabela `estrutura_interna`
Unidades vinculadas a cada secretaria (superintendências, coordenadorias, secretarias-executivas).

### Tabela `scraping_log`
Registro de todas as tentativas (sucesso e falha), com status HTTP e mensagem de erro.

---

## 7. Decisões Técnicas

| Decisão | Escolha | Motivo |
|---------|---------|--------|
| Scraping | `requests` + `BeautifulSoup4` | MCP Playwright não disponível no ambiente |
| PDF | `pdfplumber` + estrutura hardcoded | PDF é organograma visual; hierarquia derivada do Decreto |
| Hierarquia PDF | `src/models/org_structure.py` separado | SRP — parser não mistura extração com dados |
| Heading preferência | h2 > h3 para competências | h3 é item de navegação lateral; h2 tem o conteúdo real |
| Competências | `p` individual (não `ul/li`) | Formato real identificado na inspeção |
| Site primário | sigla no hostname > designSystem > profundidade URL > id | Evita mapear subprojetos (ex: evento SECOM) como site principal |
| Normalização sigla | SECC → CASACIVIL, FADEB/MS → FADEB | Alinhar Decreto com Orgaos.csv |

---

## 8. Dados Coletados (Fase D — amostra)

| Secretaria | Secretário | Competências | Unidades Internas |
|------------|-----------|--------------|-------------------|
| SEGOVMS | Rodrigo Perez Ramos | 6 | 9 |
| SEFAZMS | Flávio César Mendes de Oliveira | 7 | 17 |
| SEDMS | Hélio Queiroz Daher | 7 | 20 | ✅ |
| SEJUSP | Antônio Carlos Videira | 7 | 16 | ✅ |
| CASACIVIL | Eduardo Riedel Jr. | 8 | 4 | ✅ |
| SEMADESC | Jaime Verruck | 7 | 6 | ✅ |
| SEAD | Patrícia Sene | 7 | 20 | ✅ |
| SEC | Eduardo Terabe | 4 | 19 | ✅ |
| SAD | Frederico Felini | 8 | 8 | ✅ |
| SETESC | Marcelo Miranda Jr. | 6 | 3 | ✅ |
| SEILOG | Luís Roberto Martins | 6 | 5 | ✅ |
| SEL | — | 5 | 5 | ✅ |
| SES | Flávio Moura | 0 | 20 | ✅ (sem competências) |
| SETDIG | Robson Alencar | 0 | 1 | ✅ (estrutura diferente) |
| 24 órgãos | — | — | — | ❌ HTTP 404 |
| 9 órgãos | — | — | — | ⏭ Sem URL cadastrada |

**Descoberta crítica:** 63% das URLs `/a-secretaria/` retornam 404 — a rota não é padrão para autarquias, fundações e corpos especializados. Apenas secretarias de estado usam a convenção `/a-secretaria/` de forma consistente.

---

## 9. Hierarquia Organizacional (Decreto 16.165/2023)

```
GOVERNADORIA DO ESTADO
├── Gabinete do Governador
├── Gabinete do Vice-Governador
├── Conselho de Estado
├── SEGOV — Secretaria de Estado de Governo e Gestão Estratégica
│   ├── SECOM — Secretaria-Executiva de Comunicação
│   ├── SETDIG — Secretaria-Executiva de Transformação Digital
│   ├── AGEMS — Agência de Regulação de Serviços Públicos
│   ├── ESCOLAGOV — Fundação Escola de Governo
│   ├── AGEPREV — Agência de Previdência Social
│   └── ... (20 unidades)
├── CASACIVIL — Secretaria de Estado da Casa Civil
├── CGE — Controladoria-Geral do Estado
├── SEFAZ — Secretaria de Estado de Fazenda
├── SAD — Secretaria de Estado de Administração
├── PGE — Procuradoria-Geral do Estado
├── SED — Secretaria de Estado de Educação
├── SES — Secretaria de Estado de Saúde
├── SEJUSP — Secretaria de Estado de Justiça e Segurança Pública
├── SEAD — Secretaria de Estado de Assistência Social e Direitos Humanos
├── SETESCC — Secretaria de Estado de Turismo, Esporte, Cultura e Cidadania
├── SEMADESC — Secretaria de Estado de Meio Ambiente, Desenvolvimento, C&T
└── SEILOG — Secretaria de Estado de Infraestrutura e Logística
```

---

## 10. Próximos Passos

**Pipeline completo.** Todas as fases (A–H) concluídas em 2026-05-27.

Melhorias opcionais:
- Corrigir extração de secretário para PMMS, MSGAS, SECOM (dado incorreto extraído)
- Resolver SSL da UEMS (certificado inválido) para obter dados
- Buscar URL institucional para AGESUL (HTTP 404 em ambas as tentativas)
- Configurar atualização periódica do scraping (dados mudam com trocas de secretários)

---

## 11. Notas de Qualidade de Dados

- **SECOM (id=58):** mapeado para "Corrida dos Poderes" (evento com designSystem=1) — verificar manualmente; `url_institucional` incorreta
- **9 órgãos sem site:** scraping não será tentado; `secretario`, `missao`, `competencias` ficarão NULL
- **Sites sem design_system:** podem ter estrutura HTML diferente — scraping tratará erros graciosamente
- **Competências:** formato `<p>` individual (não `<ul><li>`) — validado em 3 sites
