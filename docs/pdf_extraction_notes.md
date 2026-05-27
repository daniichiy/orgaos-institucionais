# Notas de Extração — organograma.pdf

**Fonte:** Decreto Nº 16.165, de 25 de abril de 2023

## Método
- Texto via `pdfplumber.extract_text()`
- Hierarquia em `src/models/org_structure.py` (Y-bands + tabelas)
- Siglas por regex `\([A-Z][A-Za-z0-9\-/]+\)`

## Avisos de Validação
- ✅ Todas as siglas do PDF mapeadas.

## Unidades Extraídas das Tabelas
| Nome | Sigla |
|------|-------|
| Gabinetedo Governador | — |
| Gabinetedo Vice-Governador | — |
| Conselhode Estado | — |
| Conselhode Gover- nança | — |
| Assessoria Especialdos Conselhose Consór- cios | — |
| Escritório Estadualde Parceria Estraté- gicas | EPE |
| Escritório Estadualdes Relações Interna- cionais | — |
| Consultoria Legislativa | Conleg |
| Coorde- nadoria Estadualde Proteçãoe Defesa Civil | — |
| Secretaria- Executivade Comuni- cação | — |
| Secretaria- Executivade Trans- formação Digital | — |
| Secretaria- Executivade Gestão Estratégicae Munici- palismo | — |
| Agência Estadualde Regulaçãode Serviços Públicosde Mato Grossodo Sul | Agems |
| Fundação Estadual Jornalista Luiz Chagasde Rádioe TV Educativade Mato Grossodo Sul | Fertel |
| Casa Militar | — |
| Cerimo- nial | — |
| Secretaria- Executivade Gestão Política - Interior | — |
| Secretaria- Executivade Gestão Política - Capital | — |
| Escritóriode Relações Institu- cionaise Políticasno Distrito Federal | — |
| Conselho Gestorde Parceriasdo Progra- ma Estadualde Parcerias | Prop-MS |
| Conselhode Desenvolvimentoe Integração Sul | Codesul |
| Secretariade Estadode Educação | SED |
| Secretariade Estadode Saúde | SES |
| Fundação Serviçosde Saúdede Mato Grossodo Sul (Funsau | — |
| Hospital Regionalde Mato Grossodo Sul | — |
| Fundaçãode Apoioao Desenvolvimentodo Ensino, Ciênciae Tecnologiado Estadode Mato Grossodo Sul | Fundect |
| Fundaçãodo Trabalhode Mato Grossodo Sul | Funtrab |
| Junta Comercialdo Estadode Mato Grossodo Sul | Jucems |
| Agência Estadualde Metrologia | AEMS |
| Empresade Gestãode Recursos Minerais | MS-Mineral |
| Institutode Meio Ambientede Mato Grossodo Sul | Imasul |
| Companhiade Gásdo Estadode Mato Grossodo Sul (MSGÁS) | — |
| Consórcio Interestadualsobreo Clima - Consórcio Brasil Verde | BRV |
| Agência Estadualde Gestãode Empreendimentos | Agesul |
| Agênciade Habitação Popularde Mato Grossodo Sul | Agehab |
| Secretaria-Executivade Meio Ambiente | — |
| Secretaria-Executivade Agricultura Familiar, de Povos Origináriose Comunidades Tradicionais | — |
| Secretaria-Executivade Qualificação Profissionale Trabalho | — |
| Polícia Civilde Mato Grossodo Sul | PCMS |
| Agência Estadualde Administraçãodo Sistema Penitenciário | Agepen |
| Departamento Estadualde Trânsitode Mato Grossodo Sul | Detran |