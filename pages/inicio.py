import streamlit as st
from comum import caminho_dados, carregar_dados

st.title("🚦 Via Segura")
st.subheader("Análise de acidentes em rodovias federais brasileiras")

st.markdown(
    """
    O Via Segura é um projeto de análise de dados que busca facilitar
    a consulta e a interpretação dos registros de acidentes disponibilizados
    pela Polícia Rodoviária Federal.
    """
)

st.header("Problema de negócio")

st.write(
    """
    Os dados de acidentes em rodovias federais estão divididos em arquivos
    anuais e possuem muitas variáveis. Isso dificulta a identificação de
    padrões por usuários sem conhecimento técnico em análise de dados.
    """
)

st.header("Objetivos do projeto")

st.markdown(
    """
    - Analisar 342.670 acidentes registrados pela PRF em rodovias federais de 2021 a 2025.
    - Facilitar a consulta dos registros por meio de tabelas e gráficos.
    - Reunir notícias sobre segurança viária coletadas da web.
    - Gerar resumos experimentais de acidentes e notícias com uma LLM local.
    """
)

st.header("Qual fase do dia investigar primeiro?")
st.markdown(
    "Na BR-101/RJ, em 2025, **Pleno dia** concentrou o maior número de "
    "acidentes (1.400 de 2.415). Já **Plena Noite** concentrou "
    "**83 das 138 mortes (60,1%)**. Se a prioridade do gestor é prevenir "
    "mortes, ele pode começar investigando os trechos e os tipos de acidente "
    "com vítimas fatais à noite."
)
st.caption("Para reproduzir, abra Acidentes e selecione 2025 → RJ → BR-101.")

st.header("ODS relacionados")

coluna_ods3, coluna_ods11 = st.columns(2)

with coluna_ods3:
    st.subheader("ODS 3 — Saúde e Bem-Estar")
    st.write("Relaciona-se à redução de mortes e lesões provocadas por acidentes de trânsito.")

with coluna_ods11:
    st.subheader("ODS 11 — Cidades e Comunidades Sustentáveis")
    st.write("Relaciona-se ao desenvolvimento de sistemas de transporte mais seguros e sustentáveis.")

st.header("Relação com ESG")

st.write(
    """
    Na dimensão social, o projeto facilita o acesso a informações sobre
    segurança viária e vítimas de acidentes. Na dimensão de governança,
    contribui para a consulta de dados públicos e de notícias sobre
    transparência no trânsito.
    """
)

st.header("Projetos e iniciativas semelhantes")

st.markdown(
    """
    - [Indicadores de Segurança Viária — Infra S.A.](https://paineis.infrasa.gov.br/dashboard/9)  
      Painel que apresenta indicadores e informações relacionadas aos sinistros de trânsito e à segurança viária.

    - [Dados e Dashboards — Observatório Nacional de Segurança Viária](https://www.onsv.org.br/estudos/dados)  
      Reúne estudos, painéis e projetos de análise de dados sobre acidentes, mortalidade e segurança no trânsito.

    - [Projeto Vida no Trânsito — Ministério da Saúde](https://www.gov.br/saude/pt-br/composicao/svsa/vigilancia-de-doencas-cronicas-nao-transmissiveis/vigilancia-de-violencias-e-acidentes/pvt)  
      Iniciativa que utiliza dados e evidências para apoiar o planejamento e a avaliação de ações de prevenção de mortes e lesões no trânsito.
    """
)

st.subheader("ODS 3.6.1 · Mortalidade no trânsito no Brasil")
ods = carregar_dados(caminho_dados.with_name("ods_3_6_1_brasil.csv"))
ods = ods.sort_values("ano").rename(
    columns={"ano": "Ano", "obitos_por_100_mil": "Óbitos por 100 mil habitantes"}
)
ods["Ano"] = ods["Ano"].astype(str)
st.line_chart(ods, x="Ano", y="Óbitos por 100 mil habitantes")
st.caption(
    "A série abrange o Brasil. Os filtros da página Acidentes se aplicam "
    "aos registros da PRF em rodovias federais. "
    "[Fonte · ODS Brasil](https://odsbrasil.gov.br/objetivo3/indicador361)"
)

st.divider()
st.caption("Projeto individual desenvolvido por Matheus Afonso.")