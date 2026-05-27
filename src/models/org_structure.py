"""
Estrutura organizacional do Poder Executivo do MS conforme
Decreto Nº 16.165, de 25 de abril de 2023 (Leis 6.035/2022 e 6.042/2023).
Nota: sigla CASACIVIL (CSV) = SECC (Decreto); FADEB (CSV) = FADEB/MS (Decreto).
"""


def _u(nome: str, sigla: str | None = None, vinculados: list | None = None) -> dict:
    return {"nome": nome, "sigla": sigla, "vinculados": vinculados or []}


HIERARQUIA: dict = {
    "fonte": "Decreto Nº 16.165, de 25 de abril de 2023",
    "lei": "Lei nº 6.035/2022 e Lei nº 6.042/2023",
    "hierarquia": _u(
        nome="GOVERNADORIA DO ESTADO",
        sigla=None,
        vinculados=[
            _u("Gabinete do Governador"),
            _u("Gabinete do Vice-Governador"),
            _u("Conselho de Estado"),
            _u("Secretaria de Estado de Governo e Gestão Estratégica", "SEGOV", [
                _u("Conselho de Governança"),
                _u("Assessoria Especial dos Conselhos e Consórcios"),
                _u("Escritório Estadual de Parcerias Estratégicas", "EPE"),
                _u("Escritório Estadual de Relações Internacionais"),
                _u("Consultoria Legislativa", "CONLEG"),
                _u("Coordenadoria Estadual de Proteção e Defesa Civil"),
                _u("Secretaria-Executiva de Comunicação", "SECOM"),
                _u("Secretaria-Executiva de Transformação Digital", "SETDIG"),
                _u("Secretaria-Executiva de Gestão Estratégica e Municipalismo"),
                _u("Secretaria-Executiva de Gestão Política - Interior"),
                _u("Secretaria-Executiva de Gestão Política - Capital"),
                _u("Escritório de Relações Institucionais e Políticas no Distrito Federal"),
                _u("Casa Militar"),
                _u("Cerimonial"),
                _u("Agência Estadual de Regulação de Serviços Públicos", "AGEMS"),
                _u("Fundação Estadual Jornalista Luiz Chagas de Rádio e TV Educativa", "FERTEL"),
                _u("Conselho Gestor do Programa Estadual de Parcerias", "PROP-MS"),
                _u("Conselho de Desenvolvimento e Integração Sul", "CODESUL"),
                _u("Fundação Escola de Governo de Mato Grosso do Sul", "ESCOLAGOV"),
                _u("Agência de Previdência Social de Mato Grosso do Sul", "AGEPREV"),
            ]),
            _u("Secretaria de Estado da Casa Civil", "CASACIVIL"),  # Decreto usa "SECC"
            _u("Controladoria-Geral do Estado", "CGE"),
            _u("Secretaria de Estado de Fazenda", "SEFAZ"),
            _u("Secretaria de Estado de Administração", "SAD"),
            _u("Procuradoria-Geral do Estado", "PGE"),
            _u("Secretaria de Estado de Educação", "SED", [
                _u("Fundação de Apoio e Desenvolvimento à Educação Básica", "FADEB"),
                _u("Fundação de Apoio ao Desenvolvimento do Ensino, Ciência e Tecnologia", "FUNDECT"),
                _u("Universidade Estadual de Mato Grosso do Sul", "UEMS"),
            ]),
            _u("Secretaria de Estado de Saúde", "SES", [
                _u("Fundação Serviços de Saúde de Mato Grosso do Sul", "FUNSAU"),
                _u("Hospital Regional de Mato Grosso do Sul", "HRMS"),
                _u("Secretaria-Executiva de Saúde"),
            ]),
            _u("Secretaria de Estado de Justiça e Segurança Pública", "SEJUSP", [
                _u("Polícia Militar de Mato Grosso do Sul", "PMMS"),
                _u("Polícia Civil de Mato Grosso do Sul", "PCMS"),
                _u("Agência Estadual de Administração do Sistema Penitenciário", "AGEPEN"),
                _u("Departamento Estadual de Trânsito de Mato Grosso do Sul", "DETRAN"),
                _u("Corpo de Bombeiros Militar de Mato Grosso do Sul", "CBMMS"),
                _u("Secretaria-Executiva de Segurança Pública"),
                _u("Coordenadoria-Geral de Perícias", "CGP"),
            ]),
            _u("Secretaria de Estado de Assistência Social e dos Direitos Humanos", "SEAD", [
                _u("Secretaria-Executiva de Assistência Social"),
                _u("Secretaria-Executiva de Direitos Humanos"),
                _u("Secretaria-Executiva de Orientação e Defesa do Consumidor", "PROCON"),
                _u("Fundação do Trabalho de Mato Grosso do Sul", "FUNTRAB"),
            ]),
            _u("Secretaria de Estado de Turismo, Esporte, Cultura e Cidadania", "SETESCC", [
                _u("Fundação de Cultura de Mato Grosso do Sul", "FCMS"),
                _u("Fundação de Desporto e Lazer de Mato Grosso do Sul", "FUNDESPORTE"),
                _u("Fundação de Turismo de Mato Grosso do Sul", "FUNDTUR"),
                _u("Junta Comercial do Estado de Mato Grosso do Sul", "JUCEMS"),
                _u("Agência Estadual de Metrologia", "AEM"),
            ]),
            _u("Secretaria de Estado de Meio Ambiente, Desenvolvimento, Ciência, Tecnologia e Inovação", "SEMADESC", [
                _u("Secretaria-Executiva de Meio Ambiente"),
                _u("Secretaria-Executiva de Agricultura Familiar, Povos Originários e Comunidades Tradicionais"),
                _u("Secretaria-Executiva de Qualificação Profissional e Trabalho"),
                _u("Instituto de Meio Ambiente de Mato Grosso do Sul", "IMASUL"),
                _u("Agência de Desenvolvimento Agrário e Extensão Rural", "AGRAER"),
                _u("Agência Estadual de Defesa Sanitária Animal e Vegetal", "IAGRO"),
                _u("Fundação de Cultura de Mato Grosso do Sul", "FCMS"),
                _u("Companhia de Gás do Estado de Mato Grosso do Sul", "MSGÁS"),
                _u("Empresa de Gestão de Recursos Minerais", "MS-MINERAL"),
                _u("Consórcio Interestadual sobre o Clima - Brasil Verde", "BRV"),
            ]),
            _u("Secretaria de Estado de Infraestrutura e Logística", "SEILOG", [
                _u("Agência Estadual de Gestão de Empreendimentos", "AGESUL"),
                _u("Agência de Habitação Popular de Mato Grosso do Sul", "AGEHAB"),
                _u("Empresa de Saneamento de Mato Grosso do Sul", "SANESUL"),
            ]),
        ],
    ),
}
