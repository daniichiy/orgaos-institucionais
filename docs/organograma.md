# Organograma Governamental

```mermaid
graph TD
    %% Núcleo Central
    Gov[GOVERNADORIA DO ESTADO] --> GabGov[Gabinete do Governador]
    Gov --> GabVice[Gabinete do Vice-Governador]

    GabGov --> ConsEst[Conselho de Estado]
    GabGov --> PGE[Procuradoria-Geral do Estado - PGE]

    %% Agrupamento de Secretarias para organização visual
    Gov --> Secs[SECRETARIAS DE ESTADO]

    %% Nível 1: Secretarias
    Secs --> SEGOV[SEGOV - Governo e Gestão Estratégica]
    Secs --> SECC[SECC - Casa Civil]
    Secs --> SEILOG[SEILOG - Infraestrutura e Logística]
    Secs --> SEFAZ[SEFAZ - Fazenda]
    Secs --> SAD[SAD - Administração]
    Secs --> CGE[CGE - Controladoria-Geral]
    Secs --> SED[SED - Educação]
    Secs --> SES[SES - Saúde]
    Secs --> SEAD[SEAD - Assistência Social e Direitos Humanos]
    Secs --> SEJUSP[SEJUSP - Justiça e Segurança Pública]
    Secs --> SETESCC[SETESCC - Turismo, Esporte, Cultura e Cidadania]
    Secs --> SEMADESC[SEMADESC - Meio Ambiente, Desenv., Ciência, Tec. e Inovação]

    %% Detalhamento SEGOV (Foco no "Estamos aqui!")
    SEGOV --> SETD[Secretaria Executiva de Transformação Digital]
    style SETD fill:#fff2cc,stroke:#d6b656,stroke-width:2px
    style Aqui fill:#f8cecc,stroke:#b85450,stroke-width:2px

    SEGOV --> AGEMS[AGEMS]
    SEGOV --> EPE[EPE]
    SEGOV --> FERTEL[FERTEL]
    SEGOV --> SECOM[SECOM]

    %% Detalhamento SEILOG
    SEILOG --> AGESUL[AGESUL]
    SEILOG --> AGEHAB[AGEHAB]
    SEILOG --> SANESUL[SANESUL]

    %% Detalhamento Educação e Saúde
    SED --> FADEBMS[FADEBMS]
    SED --> UEMS[UEMS]
    SES --> FUNSAU[FUNSAU]
    SES --> HRMS[HRMS]

    %% Detalhamento Segurança Pública (SEJUSP)
    SEJUSP --> PMMS[PMMS]
    SEJUSP --> PCMS[PCMS]
    SEJUSP --> CBMMS[CBMMS]
    SEJUSP --> DETRAN[DETRAN]
    SEJUSP --> AGEPEN[AGEPEN]

    %% Detalhamento Cultura/Esporte (SETESCC)
    SETESCC --> FCMS[FCMS]
    SETESCC --> FUNDESPORTE[FUNDESPORTE]

    %% Detalhamento Meio Ambiente/Desenvolvimento (SEMADESC)
    SEMADESC --> IMASUL[IMASUL]
    SEMADESC --> AGRAER[AGRAER]
    SEMADESC --> FUNDECT[FUNDECT]
    SEMADESC --> JUCEMS[JUCEMS]
```
