import pandas as pd
import streamlit as st
import requests
import unicodedata

from comum import carregar_dados, caminho_dados

URL_API_RESUMO = "http://127.0.0.1:8000/resumo"

def normalizar_nome(nome):
    return unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().upper().strip()


@st.cache_data(ttl=86400)
def buscar_municipios_ibge(uf):
    url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf}/municipios"
    resposta = requests.get(url, timeout=10)
    resposta.raise_for_status()
    return {normalizar_nome(m["nome"]): m["id"] for m in resposta.json()}

st.title("Análise interativa dos acidentes")

try:
    dados = carregar_dados(caminho_dados)

    # Mantém os dados enviados durante as interações do usuário.
    if "dados_adicionais" not in st.session_state:
        st.session_state.dados_adicionais = pd.DataFrame(columns=dados.columns)

    st.subheader("Adicionar dados por arquivo CSV")

    arquivo_enviado = st.file_uploader("Selecione um CSV com a mesma estrutura da base de acidentes.", type="csv")

    if arquivo_enviado is not None:
        try:
            novos_dados = pd.read_csv(
                arquivo_enviado,
                sep=None,
                engine="python",
                encoding="utf-8-sig",
                dtype=dados.dtypes.to_dict(),
            )

            colunas_ausentes = [coluna for coluna in dados.columns if coluna not in novos_dados.columns]

            if colunas_ausentes:
                st.error(f"Colunas ausentes no arquivo: {', '.join(colunas_ausentes)}")
            elif st.button("Adicionar dados à análise"):
                novos_dados = novos_dados[dados.columns]
                st.session_state.dados_adicionais = pd.concat(
                    [st.session_state.dados_adicionais, novos_dados],
                    ignore_index=True
                ).drop_duplicates()

                st.success(f"{len(novos_dados)} registros foram carregados para a sessão.")

        except Exception as erro:
            st.error(f"Não foi possível ler o arquivo: {erro}")

    dados_completos = pd.concat(
        [dados, st.session_state.dados_adicionais],
        ignore_index=True
    ).drop_duplicates()

    st.caption(f"Registros adicionais nesta sessão: {len(st.session_state.dados_adicionais)}")

    if not st.session_state.dados_adicionais.empty:
        if st.button("Remover dados enviados"):
            st.session_state.dados_adicionais = pd.DataFrame(columns=dados.columns)
            st.rerun()

    # Prepara as opções disponíveis para cada filtro.
    opcoes_uf = sorted(dados_completos["uf"].dropna().astype(str).unique())
    opcoes_classificacao = sorted(dados_completos["classificacao_acidente"].dropna().astype(str).unique())
    opcoes_fase_dia = sorted(dados_completos["fase_dia"].dropna().astype(str).unique())
    opcoes_ano = sorted(dados_completos["ano"].dropna().unique())
    anos_selecionados = st.multiselect("Ano", opcoes_ano)

    coluna_filtro1, coluna_filtro2, coluna_filtro3 = st.columns(3)

    with coluna_filtro1:
        ufs_selecionadas = st.multiselect("Estado", opcoes_uf)

    with coluna_filtro2:
        classificacoes_selecionadas = st.multiselect("Classificação", opcoes_classificacao)

    with coluna_filtro3:
        fases_selecionadas = st.multiselect("Fase do dia", opcoes_fase_dia)

    st.caption("Quando nenhuma opção é selecionada, todos os registros são apresentados.")

    dados_filtrados = dados_completos.copy()

    if anos_selecionados:
        dados_filtrados = dados_filtrados[dados_filtrados["ano"].isin(anos_selecionados)]

    # Aplica somente os filtros que possuem opções selecionadas.
    if ufs_selecionadas:
        dados_filtrados = dados_filtrados[dados_filtrados["uf"].astype(str).isin(ufs_selecionadas)]

    opcoes_municipio = sorted(dados_filtrados["municipio"].dropna().unique())
    municipios_selecionados = st.multiselect("Município", opcoes_municipio)

    if municipios_selecionados:
        dados_filtrados = dados_filtrados[
            dados_filtrados["municipio"].isin(municipios_selecionados)
        ]

    if len(ufs_selecionadas) == 1 and len(municipios_selecionados) == 1:
        try:
            cadastro = buscar_municipios_ibge(ufs_selecionadas[0])
            codigo = cadastro.get(normalizar_nome(municipios_selecionados[0]))
            st.caption(f"Código IBGE: {codigo}" if codigo else "Município não localizado no IBGE.")
        except requests.RequestException:
            st.caption("IBGE indisponível. Os filtros da PRF continuam ativos.")

    rodovias = pd.to_numeric(dados_filtrados["br"], errors="coerce")
    opcoes_br = sorted(rodovias.dropna().unique())
    brs_selecionadas = st.multiselect(
        "Rodovia", opcoes_br, format_func=lambda br: f"BR-{int(br):03d}"
    )

    if brs_selecionadas:
        dados_filtrados = dados_filtrados[rodovias.isin(brs_selecionadas)]
    
    if classificacoes_selecionadas:
        dados_filtrados = dados_filtrados[
            dados_filtrados["classificacao_acidente"].astype(str).isin(classificacoes_selecionadas)
        ]

    if fases_selecionadas:
        dados_filtrados = dados_filtrados[
            dados_filtrados["fase_dia"].astype(str).isin(fases_selecionadas)
        ]

    total_acidentes = len(dados_filtrados)
    total_mortos = int(pd.to_numeric(dados_filtrados["mortos"], errors="coerce").fillna(0).sum())
    total_feridos = int(pd.to_numeric(dados_filtrados["feridos"], errors="coerce").fillna(0).sum())

    coluna1, coluna2, coluna3 = st.columns(3)

    coluna1.metric("Acidentes encontrados", total_acidentes)
    coluna2.metric("Mortos encontrados", total_mortos)
    coluna3.metric("Feridos encontrados", total_feridos)

    resumo_anual = dados_filtrados.groupby("ano", as_index=False).agg(
        acidentes=("id", "size"),
        mortos=("mortos", "sum"),
        feridos=("feridos", "sum"),
    )
    st.subheader("Acidentes e vítimas por ano")
    st.dataframe(resumo_anual, hide_index=True)

    vitimas = dados_filtrados[["mortos", "feridos"]].apply(pd.to_numeric, errors="coerce")
    fases = dados_filtrados["fase_dia"].fillna("Não informado")
    resumo_fase = vitimas.groupby(fases).agg(
        acidentes=("mortos", "size"),
        mortos=("mortos", "sum"),
        feridos=("feridos", "sum"),
    ).sort_values("mortos", ascending=False)

    resumo_fase.loc["Total"] = resumo_fase.sum()
    st.subheader("Acidentes e vítimas por fase do dia")
    st.dataframe(resumo_fase)

    st.subheader("Tipos de acidente mais frequentes")
    tipos = dados_filtrados["tipo_acidente"].fillna("Não informado")
    contagem = tipos.value_counts().head(10).rename("Acidentes")
    st.bar_chart(contagem, horizontal=True, sort=False)

    tipo_escolhido = st.selectbox(
        "Investigar causas de um tipo de acidente",
        contagem.index.tolist(),
    )
    if tipo_escolhido:
        causas = dados_filtrados.loc[tipos.eq(tipo_escolhido), "causa_acidente"]
        ranking = causas.fillna("Não informado").value_counts().head(10)
        st.subheader("Causas mais registradas nesse tipo de acidente")
        st.bar_chart(ranking.rename("Acidentes"), horizontal=True, sort=False)

    st.subheader("Localização dos acidentes do recorte")
    if st.toggle("Mostrar mapa"):
        pontos = dados_filtrados[["latitude", "longitude"]].apply(pd.to_numeric, errors="coerce")
        pontos = pontos[pontos["latitude"].between(-90, 90) & pontos["longitude"].between(-180, 180)]
        if pontos.empty:
            st.info("Nenhuma coordenada válida neste recorte.")
        else:
            amostra = pontos.sample(5000, random_state=42) if len(pontos) > 5000 else pontos
            st.caption(f"Exibindo {len(amostra)} de {len(pontos)} registros com coordenadas válidas.")
            st.map(amostra)

    # Organiza os valores ausentes antes de contar os registros.
    estados_registrados = dados_filtrados["uf"].astype("string").fillna("Não informado").str.strip()
    fases_registradas = dados_filtrados["fase_dia"].astype("string").fillna("Não informado").str.strip()

    estados_registrados = estados_registrados.replace("", "Não informado")
    fases_registradas = fases_registradas.replace("", "Não informado")

    acidentes_por_estado = {
        estado: int(total)
        for estado, total in estados_registrados.value_counts().items()
    }

    acidentes_por_fase_dia = {
        fase: int(total)
        for fase, total in fases_registradas.value_counts().items()
    }

    if total_acidentes > 0:
        st.subheader("Acidentes por fase do dia")

        dados_grafico = pd.DataFrame({
            "fase_dia": list(acidentes_por_fase_dia.keys()),
            "acidentes": list(acidentes_por_fase_dia.values())
        })

        st.bar_chart(dados_grafico, x="fase_dia", y="acidentes")
        st.caption("Distribuição dos acidentes nos registros filtrados.")

    st.caption(
        "Resumo gerado com base nos registros disponíveis e filtros selecionados. "
        "O texto pode conter erros; confira os indicadores apresentados."
    )

    dados_resumo = {
        "estado": list(ufs_selecionadas),
        "classificacao": list(classificacoes_selecionadas),
        "fase_dia": list(fases_selecionadas),
        "acidentes": total_acidentes,
        "mortos": total_mortos,
        "feridos": total_feridos,
        "acidentes_por_estado": acidentes_por_estado,
        "acidentes_por_fase_dia": acidentes_por_fase_dia,
        "ano": [int(ano) for ano in anos_selecionados],
        "municipio": list(municipios_selecionados),
        "rodovia": [f"BR-{int(br):03d}" for br in brs_selecionadas]
    }

    # Guarda o resumo durante a sessão enquanto os dados forem os mesmos.
    if "resumo_ia_acidentes" not in st.session_state:
        st.session_state.resumo_ia_acidentes = None

    if st.session_state.resumo_ia_acidentes is not None:
        if st.session_state.resumo_ia_acidentes["dados"] != dados_resumo:
            st.session_state.resumo_ia_acidentes = None

    if total_acidentes > 0 and st.button("Gerar resumo com IA"):
        st.session_state.resumo_ia_acidentes = None

        try:
            with st.spinner("Gerando resumo. Isso pode levar alguns segundos..."):
                resposta = requests.post(
                    URL_API_RESUMO,
                    json=dados_resumo,
                    timeout=(5, 120)
                )

                resposta.raise_for_status()
                resultado = resposta.json()

            if not isinstance(resultado, dict) or not isinstance(resultado.get("resumo"), str):
                raise ValueError("Resposta da API em formato inesperado.")

            if not resultado["resumo"].strip():
                raise ValueError("A API retornou um resumo vazio.")

            st.session_state.resumo_ia_acidentes = {
                "dados": dados_resumo,
                "texto": resultado["resumo"]
            }

        except requests.Timeout:
            st.error(
                "A API demorou para responder. O processamento pode continuar "
                "no servidor; aguarde antes de tentar novamente."
            )

        except requests.ConnectionError:
            st.error("Não foi possível conectar à API. Verifique se ela está em execução.")

        except requests.HTTPError as erro:
            codigo = erro.response.status_code if erro.response is not None else "desconhecido"

            if codigo == 503:
                st.error("O modelo local está indisponível. Verifique o terminal da API.")
            elif codigo == 422:
                st.error("A API recusou os dados. Confira os filtros e indicadores.")
            else:
                st.error(f"Não foi possível gerar o resumo. Código HTTP: {codigo}.")

        except ValueError:
            st.error("A API retornou uma resposta em formato inesperado.")

        except requests.RequestException:
            st.error("Ocorreu um erro na comunicação com a API.")

    if st.session_state.resumo_ia_acidentes is not None:
        with st.expander("Ver resposta da IA — experimental"):
            st.warning("O texto pode conter erros ou contradições. Confira os dados calculados.")
            st.write(st.session_state.resumo_ia_acidentes["texto"])

    if dados_filtrados.empty:
        st.warning("Nenhum acidente foi encontrado com os filtros selecionados.")
    else:
        st.dataframe(
            dados_filtrados.head(500),
            width="stretch",
            hide_index=True
        )

        # Prepara os registros filtrados para download em CSV.
        csv_filtrado = dados_filtrados.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            label="Baixar dados filtrados em CSV",
            data=csv_filtrado,
            file_name="acidentes_filtrados.csv",
            mime="text/csv"
        )

        st.caption(f"{total_acidentes:,} acidentes correspondem aos filtros. A tabela mostra até 500.")

except FileNotFoundError:
    st.error("O arquivo amostra_acidentes.csv não foi encontrado.")